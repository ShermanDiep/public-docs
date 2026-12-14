"""Regression tests for the gate, including real sample reports and simulated reviews."""
from pathlib import Path
import shutil
import tempfile
import unittest

from capture import APP, UI_NAMES, digest, parse_logic, parse_ui
from demo import example_review, samples, walkthrough
from gate import evaluate, load, unique


class Gate(unittest.TestCase):
    def setUp(self):
        self.data = load(Path(__file__).resolve().parent / "evidence/sample")
        self.rev = digest(APP)
        self.key = self.run_gate()["proof"]
        self.review = example_review(self.key)

    def run_gate(self, **kw):
        return evaluate(self.rev, self.data, **kw)

    def reviewed(self, known=()):
        return self.run_gate(approval=self.key, review=self.review, known=known)

    def test_01_green_is_not_approval(self):
        r = self.run_gate()
        self.assertEqual(r["stage"], "await_verification_approval")
        self.assertEqual(r["issues"], [])
        self.assertEqual(len(r["checks"]["logic"]["accepted"]), 10)
        self.assertEqual(len(r["checks"]["ui"]["accepted"]), 3)

    def test_02_missing_c11(self):
        del self.data["logic"]["cases"]["C11"]
        r = self.reviewed()
        self.assertEqual(r["issues"], ["logic/missing:C11"])
        self.assertEqual(len(r["checks"]["ui"]["accepted"]), 3)

    def test_03_skip_is_not_pass(self):
        self.data["ui"]["cases"]["U11"] = "skipped"
        self.assertIn("ui/unverified:U11", self.reviewed()["issues"])

    def test_04_empty(self):
        self.data.clear()
        self.assertEqual(self.run_gate()["issues"], ["logic/missing_report", "ui/missing_report"])

    def test_05_fake_ui(self):
        self.data["ui"] = self.data["logic"]
        self.assertEqual(self.run_gate()["issues"], ["ui/wrong_run"])

    def test_06_wrong_target(self):
        self.data["logic"]["target"] = "P2"
        self.assertEqual(self.run_gate()["issues"], ["logic/wrong_run"])

    def test_07_old_result(self):
        self.data["ui"]["snapshot"] = "old"
        self.assertEqual(self.reviewed()["issues"], ["ui/stale"])

    def test_08_test_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / "copy"
            shutil.copytree(APP, app)
            (app / "UITests/SearchUITests.swift").write_text("// new")
            self.rev = digest(app)
            self.assertEqual(self.reviewed()["issues"], ["logic/stale", "ui/stale"])

    def test_09_extra_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / "copy"
            shutil.copytree(APP, app)
            (app / "new.swift").write_text("// untracked")
            self.assertNotEqual(self.rev, digest(app))

    def test_10_wrong_case_set(self):
        self.data["ui"]["cases"]["U13"] = "pass"
        self.assertEqual(self.run_gate()["issues"], ["ui/unexpected:U13"])

    def test_11_wrong_type(self):
        self.data["logic"]["cases"] = []
        self.assertIn("logic/invalid_cases", self.run_gate()["issues"])

    def test_12_missing_report_field(self):
        del self.data["logic"]["target"]
        self.assertEqual(self.run_gate()["issues"], ["logic/bad_report"])

    def test_13_duplicate_json(self):
        with self.assertRaises(ValueError):
            unique([("C1", "fail"), ("C1", "pass")])

    def test_14_repeated_logic_result(self):
        with self.assertRaises(ValueError):
            parse_logic("C1 fail\nC1 pass")

    def test_15_skip_ui(self):
        rows = [dict(nodeType="Test Case", name=k+"()", result="Skipped") for k in UI_NAMES]
        self.assertEqual(set(parse_ui({"testNodes":rows}).values()), {"fail"})

    def test_16_empty_ui(self):
        with self.assertRaises(ValueError):
            parse_ui({"testNodes":[]})

    def test_17_duplicate_ui(self):
        row = dict(nodeType="Test Case", name="testU10RetrySuccess()", result="Passed")
        with self.assertRaisesRegex(ValueError, "Repeated"):
            parse_ui({"testNodes":[row,row]})

    def test_18_changed_evidence(self):
        self.data["logic"]["cases"]["C1"] = "fail"
        self.assertNotEqual(self.key, self.run_gate()["proof"])
        self.assertEqual(self.reviewed()["stage"], "repair_evidence")

    def test_19_review_cannot_approve(self):
        self.assertEqual(self.run_gate(review=self.review)["stage"], "await_verification_approval")

    def test_20_stale_approval(self):
        self.assertEqual(self.run_gate(approval="old")["issues"], ["stale_approval"])

    def test_21_requires_review(self):
        self.assertEqual(self.run_gate(approval=self.key)["stage"], "await_independent_review")

    def test_22_wrong_reviewer(self):
        self.review["reviewer"] = " WRITER-DEMO "
        self.assertEqual(self.reviewed()["issues"], ["self_review"])

    def test_23_stale_review(self):
        self.review["proof"] = "old"
        self.assertEqual(self.reviewed()["issues"], ["stale_review"])

    def test_24_open(self):
        self.review["findings"] = [dict(id="R1", state="open")]
        self.assertEqual(self.reviewed()["issues"], ["open:R1"])

    def test_25_dropped_review(self):
        self.assertEqual(self.reviewed(["R1"])["issues"], ["omitted:R1"])

    def test_26_no_evidence(self):
        self.review["findings"] = [dict(id="R1", state="resolved", evidence="  ")]
        self.assertEqual(self.reviewed()["issues"], ["unconfirmed:R1"])

    def test_27_duplicate_finding(self):
        self.review["findings"] = [dict(id="R1", state="open")]*2
        self.assertEqual(self.reviewed()["issues"], ["bad_findings"])

    def test_28_review_verdict(self):
        self.review["verdict"] = "needs_changes"
        self.assertEqual(self.reviewed()["stage"], "resolve_review")

    def test_29_human_gate(self):
        r = self.reviewed()
        self.assertEqual(r["stage"], "await_human_decision")
        self.assertEqual(r["ci"], "not_run")
        self.assertFalse(r["merge_allowed"] or r["write_allowed"] or r["pr_created"])

    def test_30_control(self):
        _, _, bug, broken = samples()
        r = evaluate(bug, broken)
        self.assertEqual(r["issues"], ["ui/failed:U11"])
        self.assertEqual(len(r["checks"]["logic"]["accepted"]), 10)

    def test_31_walkthrough(self):
        rows = walkthrough()
        self.assertEqual([x["result"]["stage"] for x in rows], ["repair_evidence"]*4 + [
            "await_verification_approval", "await_independent_review", "resolve_review", "await_human_decision"])
        self.assertTrue(all(not x["result"]["merge_allowed"] for x in rows))

    def test_32_unknown_claim(self):
        self.data["ui_passed"] = True
        with self.assertRaises(ValueError):
            self.run_gate()


if __name__ == "__main__":
    unittest.main(verbosity=2)
