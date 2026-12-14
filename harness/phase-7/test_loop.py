import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from capture import APP, HERE, digest
from gate import load, unique
from loop import (start, handoff, record, replay, append, transition, ticket, advance,
                  REPAIR, VERIFY, HUMAN, STOP)
from prepare import prepare, check_scope, TEST, VIEW


class Loop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.s = start()
        self.good = load(HERE / "evidence/repair")
        self.bad = load(HERE / "evidence/partial")

    def step(self, name, state=None):
        state = state or self.s
        return transition(state, name, ticket(state))

    def test_01_before(self):
        self.assertEqual(self.s["issues"], ["ui/failed:U11"])
        self.assertEqual(handoff(self.s)["only_file"], VIEW)
        self.assertEqual(handoff(self.s)["attempt"], 1)

    def test_02_permit_required(self):
        with self.assertRaises(ValueError):
            transition(self.s, "repair", None)

    def test_03_scope(self):
        with patch("loop.load", side_effect=AssertionError("Read evidence too soon")):
            self.assertEqual(self.step("weaken")["reason"], "scope_violation")

    def test_04_noop(self):
        self.assertEqual(self.step("unchanged")["reason"], "no_change")

    def test_05_original_unchanged(self):
        prepare("repair", self.root / "app")
        self.assertEqual(self.s["base"], digest(APP))

    def test_06_extra_file(self):
        dst = self.root / "extra"
        shutil.copytree(APP, dst)
        (dst / "Extra.swift").touch()
        with self.assertRaisesRegex(ValueError, "scope"):
            check_scope(APP, dst)

    def test_07_delete(self):
        dst = self.root / "case"
        shutil.copytree(APP, dst)
        (dst / TEST).rename(dst / "removed")
        with self.assertRaisesRegex(ValueError, "scope"):
            check_scope(APP, dst)

    def test_08_symlink(self):
        dst = self.root / "linked"
        shutil.copytree(APP, dst)
        (dst / "link").symlink_to(dst / VIEW)
        with self.assertRaisesRegex(ValueError, "Symlink"):
            check_scope(APP, dst)

    def test_09_wrong_folder(self):
        with self.assertRaises(ValueError):
            prepare("partial", APP / "nested")

    def test_10_added_tests(self):
        dst = self.root / "dest"
        prepare("repair", dst)
        self.assertEqual((dst / TEST).read_bytes(), (APP / TEST).read_bytes() + (HERE / "extra.swift").read_bytes())

    def test_11_new_cases(self):
        partial = self.step("partial")
        self.assertEqual(partial["stage"], REPAIR)
        self.assertEqual(partial["issues"], ["ui/failed:U13", "ui/failed:U14"])
        self.assertEqual(handoff(partial)["attempt"], 2)
        self.assertEqual(partial["attempts"][0]["passed"], {"logic": 10, "ui": 3})

    def test_12_success(self):
        good = self.step("repair")
        self.assertEqual(good["stage"], VERIFY)
        self.assertEqual(good["issues"], [])
        self.assertEqual(good["attempts"][0]["passed"], {"logic": 10, "ui": 5})

    def test_13_partial_then_repair(self):
        fixed = self.step("repair", self.step("partial"))
        self.assertEqual(len(fixed["attempts"]), 2)
        self.assertEqual(fixed["stage"], VERIFY)

    def test_14_repeat_patch(self):
        r = self.step("partial", self.step("partial"))
        self.assertEqual(r["reason"], "repeated_patch")
        self.assertIsNone(ticket(r))

    def test_15_no_progress(self):
        fail = copy.deepcopy(self.good)
        fail["ui"]["cases"].update(U13="fail", U14="fail")
        r = record(self.step("partial"), "other", fail["ui"]["snapshot"], fail)
        self.assertEqual(r["reason"], "no_progress")

    def test_16_budget(self):
        fail = copy.deepcopy(self.good)
        fail["ui"]["cases"]["U12"] = "fail"
        r = record(self.step("partial"), "other", fail["ui"]["snapshot"], fail)
        self.assertEqual(r["reason"], "budget_exhausted")
        with self.assertRaises(ValueError):
            self.step("repair", r)

    def test_17_ticket_reuse(self):
        with self.assertRaises(ValueError):
            transition(self.step("partial"), "repair", ticket(self.s))

    def test_18_separate_sessions(self):
        with self.assertRaises(ValueError):
            transition(start("elsewhere"), "repair", ticket(self.s))

    def test_19_no_review_before_green(self):
        with self.assertRaises(ValueError):
            self.step("review")

    def test_20_no_extra_edit(self):
        good = self.step("repair")
        with self.assertRaises(ValueError):
            self.step("repair", good)
        with self.assertRaises(ValueError):
            handoff(good)

    def test_21_review(self):
        r = self.step("review", self.step("repair"))
        self.assertEqual(r["stage"], HUMAN)
        self.assertIsNone(ticket(r))
        self.assertEqual(r["ci"], "not_run")
        self.assertFalse(r["pr_created"] or r["merge_allowed"])

    def test_22_self_review(self):
        good = self.step("repair")
        review = json.loads((HERE / "review.json").read_text())
        review["author"] = review["reviewer"].upper()
        with patch("loop.read", return_value=review):
            self.assertEqual(self.step("review", good)["reason"], "review_blocked")

    def test_23_wrong_review(self):
        good = self.step("repair")
        with patch("loop.read", return_value={"revision":"other"}):
            self.assertEqual(self.step("review", good)["reason"], "review_mismatch")

    def test_24_missing_evidence(self):
        del self.good["ui"]["cases"]["U11"]
        r = record(self.s, "repair", self.good["logic"]["snapshot"], self.good)
        self.assertEqual(r["reason"], "evidence_problem")
        self.assertEqual(r["issues"], ["ui/missing:U11"])

    def test_25_skip(self):
        self.good["logic"]["cases"]["C11"] = "skip"
        r = record(self.s, "repair", self.good["logic"]["snapshot"], self.good)
        self.assertEqual(r["stage"], STOP)

    def test_26_stale_evidence(self):
        r = transition(self.s, "repair", ticket(self.s), HERE / "evidence/partial")
        self.assertEqual(r["issues"], ["logic/stale", "ui/stale"])

    def test_27_log_replay(self):
        events, state = append([], "partial", ticket(self.s))
        events, state = append(events, "repair", ticket(state))
        self.assertEqual(replay(events), state)
        events[0]["action"] = "repair"
        with self.assertRaises(ValueError):
            replay(events)

    def test_28_history_tamper(self):
        events, _ = append([], "repair", ticket(self.s))
        events[0]["after"] = "fake"
        with self.assertRaises(ValueError):
            replay(events)

    def test_29_duplicate_json(self):
        with self.assertRaises(ValueError):
            unique([("U11","fail"),("U11","pass")])

    def test_30_parallel_access(self):
        path = self.root / "test.json"
        permit = ticket(advance(path))
        def run(_):
            return subprocess.run([sys.executable, "-B", "-c",
                "import sys,loop; loop.advance(loop.Path(sys.argv[1]),'partial',sys.argv[2])",
                str(path), permit], cwd=HERE, capture_output=True, text=True)
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(run, range(4)))
        self.assertEqual(sum(r.returncode == 0 for r in results), 1)
        self.assertEqual(sum("stale stage approval" in r.stderr for r in results), 3)
        self.assertEqual(len(advance(path)["attempts"]), 1)

    def test_31_cannot_write_corrupt_state(self):
        path = self.root / "job.json"
        path.write_text("{")
        with self.assertRaises(ValueError):
            advance(path, "repair", ticket(start("job")))
        self.assertEqual(path.read_text(), "{")


    def test_32_initial_failure_unchanged(self):
        self.good["ui"]["cases"]["U11"] = "fail"
        r = record(self.s, "repair", self.good["logic"]["snapshot"], self.good)
        self.assertEqual(r["reason"], "no_progress")

    def test_33_missing_reviewer_id(self):
        good = self.step("repair")
        review = json.loads((HERE / "review.json").read_text())
        review["reviewer"] = "  "
        with patch("loop.read", return_value=review):
            self.assertEqual(self.step("review", good)["reason"], "review_blocked")

    def test_34_independent_suite(self):
        self.assertTrue(all(self.bad["ui"]["cases"][t] == "pass" for t in ("U10", "U11", "U12")))
        self.assertEqual(set(self.bad["ui"]["cases"]), set(self.good["ui"]["cases"]))
        self.assertEqual(self.bad["logic"]["cases"], self.good["logic"]["cases"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
