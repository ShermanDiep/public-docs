from audit import audit
import hashlib
import unittest
import planner as p


class Planner(unittest.TestCase):
    def setUp(self):
        self.raw = (p.HERE / "spec.md").read_bytes()
        self.draft = p.read(p.HERE / "draft.json")
        self.ac = self.draft["criteria"]
        self.answers = p.read(p.HERE / "decisions.json")

    def run_plan(self, **kw):
        return p.plan(self.raw, self.draft, **kw)

    def reject(self, match, **kw):
        with self.assertRaisesRegex(ValueError, match):
            self.run_plan(**kw)

    def test_01_groups(self):
        result = self.run_plan()
        self.assertEqual(result["waves"], [["P1", "P2"], ["P3"]])
        self.assertEqual([[a["id"] for a in c["criteria"]] for c in result["cards"]],
                         [["A1", "A2"], ["A3"], ["A4", "A5"]])
        self.assertEqual(result["cards"][2]["after"], ["P1"])

    def test_02_plan_snapshot(self):
        self.assertEqual(p.brief(self.run_plan()) + "\n", (p.HERE / "PLAN.md").read_text())

    def test_03_unit_ids_and_paths(self):
        swift = p.read(p.HERE / "swift-results.json")
        for c in self.run_plan()["cards"]:
            files = {str(f.relative_to(p.HERE / "fixture" / c["id"]))
                     for f in (p.HERE / "fixture" / c["id"]).rglob("*.swift")}
            self.assertEqual(set(c["files"]), files)
            self.assertEqual({t for a in c["criteria"] for t in a["tests"]}, set(swift[c["id"]]))
        self.assertEqual(swift["P3"]["C11"], "fail")
        self.assertEqual(swift["P1+P3"]["C11"], "pass")

    def test_04_approved_not_permission(self):
        r = self.run_plan(approved=self.run_plan()["plan_id"])
        self.assertEqual([c["status"] for c in r["cards"]], ["request_start", "request_start", "question"])
        self.assertFalse(r["write_allowed"] or r["ui_verified"])

    def test_05_merged(self):
        args = dict(answers=self.answers, approved=self.run_plan(answers=self.answers)["plan_id"])
        self.assertEqual(self.run_plan(**args)["cards"][2]["status"], "dependency")
        r = self.run_plan(**args, merged=["P1"])
        self.assertEqual(r["cards"][2]["status"], "request_start")
        self.assertFalse(r["write_allowed"])

    def test_06_stale_spec(self):
        self.raw += b"\n[S5] More\n"
        self.reject("Spec changed")

    def test_07_new_source_without_ac(self):
        self.raw += b"\n[S5] More\n"
        self.draft["source_sha256"] = hashlib.sha256(self.raw).hexdigest()
        self.reject("Uncovered")

    def test_08_dropped_id(self):
        self.raw += b"new requirement"
        self.reject("S ID")

    def test_09_cycle(self):
        self.ac[0]["after"] = {"A4": "Cycle"}
        self.reject("cycle")

    def test_10_cycle_after_grouping(self):
        self.ac[1]["after"] = {"A5": "Loop across two PRs"}
        self.reject("cycle")

    def test_11_unknown_dep(self):
        self.ac[2]["after"] = {"A9": "Unknown"}
        self.reject("Unknown dependency")

    def test_12_unexplained_dep(self):
        self.ac[3]["after"]["A1"] = " "
        self.reject("Explain")

    def test_13_shared_test_file(self):
        self.ac[2]["files"][1] = "Tests/latest.swift"
        self.reject("Overlapping")

    def test_14_bad_path(self):
        self.ac[1]["files"][1] = "Tests/../x.swift"
        self.reject("Unexpected path")

    def test_15_no_test(self):
        self.ac[0]["tests"] = {}
        self.reject("Missing unit")

    def test_16_missing_manual_check(self):
        self.ac[0]["manual"] = " "
        self.reject("incomplete")

    def test_17_duplicate_case(self):
        self.ac[0]["tests"]["C8"] = "other"
        self.reject("Bad test")

    def test_18_unmapped_question(self):
        self.ac[4]["needs"] = []
        self.reject("Unmapped")

    def test_19_replan_after_decision(self):
        self.reject("Stale", approved=self.run_plan()["plan_id"], answers=self.answers)

    def test_20_different_answer(self):
        self.reject("Redraft", answers={"Q1": "Send twice"})

    def test_21_plan_changed(self):
        key = self.run_plan()["plan_id"]
        self.ac[1]["manual"] += " Updated"
        self.reject("Stale", approved=key)

    def test_22_wrong_merge_order(self):
        self.reject("predecessor", approved=self.run_plan()["plan_id"], merged=["P3"])

    def test_23_question_unresolved(self):
        self.reject("Unanswered", approved=self.run_plan()["plan_id"], merged=["P1", "P3"])

    def test_24_cannot_merge_without_approval(self):
        self.reject("Approval required", merged=["P2"])

    def test_25_transitive_grouping(self):
        self.ac[0]["files"].append("Sources/Shared.swift")
        self.ac[2]["files"].append("Sources/Shared.swift")
        self.assertEqual(self.run_plan()["waves"], [["P1"], ["P2"]])

    def test_26_small_request(self):
        self.raw = b"[S3] Empty result\n"
        self.draft.update(source_sha256=hashlib.sha256(self.raw).hexdigest(),
                          criteria=[self.ac[2]], questions={})
        self.assertEqual(self.run_plan()["waves"], [["P1"]])

    def test_27_duplicate_json(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            p.unique([("Q1", "yes"), ("Q1", "no")])

    def test_28_missing_retry_edge(self):
        self.ac[3]["after"] = {}
        # Structurally valid, behaviorally wrong. The Swift counterexample is essential.
        self.assertEqual(self.run_plan()["waves"], [["P1", "P2", "P3"]])
        self.assertEqual(p.read(p.HERE / "swift-results.json")["P3"]["C11"], "fail")


    def test_29_reject_missing_dependency_from_evidence(self):
        self.ac[3]["after"] = {}
        with self.assertRaisesRegex(ValueError, "Failed P3 · C11"):
            audit(self.run_plan(), p.read(p.HERE / "swift-results.json"))

    def test_30_reject_missing_result(self):
        evidence = p.read(p.HERE / "swift-results.json")
        del evidence["P1+P3"]["C11"]
        with self.assertRaisesRegex(ValueError, "Case set"):
            audit(self.run_plan(), evidence)

    def test_31_combination(self):
        rows = audit(self.run_plan(), p.read(p.HERE / "swift-results.json"))
        self.assertEqual(rows["P3"], {"combination": "P1+P3", "passed": 10})

    def test_32_missing_combination(self):
        self.ac[2]["after"] = {"A1": "Extra"}
        with self.assertRaisesRegex(ValueError, "Missing Swift run"):
            audit(self.run_plan(), p.read(p.HERE / "swift-results.json"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
