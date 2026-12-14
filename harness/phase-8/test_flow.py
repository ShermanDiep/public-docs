"""Offline regression checks. Git clones are real, approvals are simulated."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import flow as f
import gate
import pool
from demo import cli
from stage import add_checks, install


class Contracts(unittest.TestCase):
    def setUp(self):
        self.good = gate.load(f.HERE/"proof/final")
        self.rev = self.good["logic"]["snapshot"]

    def test_01_roles(self):
        writer = f.context("writer")
        self.assertTrue(set(writer["edit"]).isdisjoint(f.context("tester")["edit"]))
        self.assertEqual(f.context("reviewer")["edit"], [])
        self.assertNotIn("tests",writer)

    def test_02_plan(self):
        plan, _ = f.inputs()
        self.assertEqual(plan["waves"], [["P1"]])
        self.assertEqual({c["source"] for c in plan["cards"][0]["criteria"]}, {"S1","S2"})

    def test_03_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp)/"app"
            f.shutil.copytree(f.APP,app)
            add_checks(app)
            reports=gate.load(f.HERE/"proof/red")
            self.assertEqual(gate.check_report("logic",reports["logic"],f.digest(app))["issues"],
                             ["failed:C13","failed:C14","failed:C15"])
            with self.assertRaises(ValueError):
                add_checks(app)

    def test_04_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp)/"app"
            f.shutil.copytree(f.APP,app)
            add_checks(app)
            install(app,"partial")
            r = gate.load(f.HERE/"proof/partial")
            self.assertEqual(gate.check_report("logic",r["logic"],f.digest(app))["issues"],["failed:C15"])
            self.assertNotIn("ui",r)

    def test_05_good(self):
        self.assertEqual(gate.evaluate(self.rev,self.good)["issues"],[])
        self.assertEqual(len(self.good["logic"]["cases"]),14)
        self.assertEqual(len(self.good["ui"]["cases"]),7)

    def test_06_stale_ui(self):
        self.good["ui"]["snapshot"]="old"
        self.assertEqual(gate.evaluate(self.rev,self.good)["issues"],["ui/stale"])

    def test_07_missing_or_skipped(self):
        for value in ["skip", "unknown", False]:
            self.good["ui"]["cases"]["U15"]=value
            with self.assertRaises(ValueError):
                f.verify({"snapshot":self.rev,"attempts":[]},self.good)

    def test_08_no_ui(self):
        del self.good["ui"]
        with self.assertRaisesRegex(ValueError,"evidence"):
            f.verify({"snapshot":self.rev,"attempts":[]},self.good)

    def test_09_budget(self):
        self.good["ui"]["cases"]["U15"]="fail"
        s=dict(snapshot=self.rev,attempts=[dict(issues=["logic/failed:C15"])],candidate="final")
        f.verify(s,self.good)
        self.assertEqual(s["stage"],"escalate")

    def test_10_review_gate(self):
        r=gate.read(f.HERE/"proof/review.json")
        s=dict(snapshot=self.rev,plan=f.inputs()[0]["plan_id"])
        f.inspect_review(s,r)
        self.assertEqual(s["stage"],"draft")
        for field, value in [("snapshot","other"),("plan","old"),("reviewer",r["author"])]:
            with self.assertRaises(ValueError):
                f.inspect_review(s,dict(r,**{field:value}))

    def test_11_review_gap(self):
        r=gate.read(f.HERE/"proof/review.json")
        for changes in [dict(resolved=[]), dict(findings=["R1"]), dict(verdict="changes_requested")]:
            s=dict(snapshot=self.rev,plan=f.inputs()[0]["plan_id"])
            f.inspect_review(s,dict(r,**changes))
            self.assertEqual(s["stage"],"escalate")

    def test_12_unknown_proposal(self):
        with self.assertRaises(ValueError):
            install(Path("unused"),"unapproved")


class Integration(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/"runtime"/"lab"
        pool.init(self.root)
        self.task="SEARCH-08"
        self.d=f.folder(self.root,self.task)
        self.s=f.create(self.root,self.task,"chat1")

    def go(self,action,**kwargs):
        self.s=f.act(self.root,self.task,action,kwargs.pop("actor",self.s["owner"]),self.s["permit"],**kwargs)
        return self.s

    def allocate(self):
        self.go("approve-plan")
        self.go("allocate")
        return f.tree(self.root,self.s["lease"])

    def implement(self,proposal="final"):
        app=self.allocate()
        self.go("implement",proposal=proposal)
        return app

    def test_13_does_not_allocate_before_approval(self):
        with self.assertRaises(ValueError):
            self.go("allocate")
        self.assertEqual(list((self.root/"repos/ios").iterdir()),[])

    def test_14_multiple_tasks(self):
        self.allocate()
        other=f.create(self.root,"SEARCH-08-B","chatB")
        for action in ["approve-plan","allocate"]:
            other=f.act(self.root,other["task"],action,"chatB",other["permit"])
        self.assertNotEqual(other["lease"]["slot"],self.s["lease"]["slot"])
        with self.assertRaises(ValueError):
            f.act(self.root,self.task,"handoff","chat1",other["permit"])

    def test_15_pool_fifo(self):
        for i in range(5):
            pool.allocate(self.root,"DEMO-"+str(i))
        self.go("approve-plan")
        self.assertEqual(self.go("allocate")["queue"],"waiting")
        self.assertEqual(self.go("allocate")["stage"],"allocate")
        with pool.locked(self.root) as data:
            self.assertEqual(data["queue"],[self.task])

    def test_16_wrong_branch(self):
        app=self.allocate()
        pool.git(app.parent,"switch","-q","main")
        with self.assertRaisesRegex(ValueError,"branch"):
            self.go("show")

    def test_17_untracked_file(self):
        path=self.allocate()/"Unrelated.swift"
        path.write_text("// in progress")
        with self.assertRaisesRegex(ValueError,"Local changes"):
            self.go("implement",proposal="final")
        self.assertEqual(path.read_text(),"// in progress")

    def test_18_staged_only(self):
        app=self.implement()
        pool.git(app.parent,"add","app/Logic/Limit.swift")
        with self.assertRaisesRegex(ValueError,"Index"):
            self.go("verify")

    def test_19_protected_test(self):
        app=self.implement()
        path=app/"UITests/SearchUITests.swift"
        path.write_text("// weakened")
        with self.assertRaisesRegex(ValueError,"Local changes"):
            self.go("verify")
        self.assertEqual(path.read_text(),"// weakened")

    def test_20_expired_lease(self):
        self.allocate()
        with pool.locked(self.root) as data:
            slot=data["slots"]["ios-01"]
            slot["epoch"]+=1
            slot["branch"]="lab/SEARCH-08-2"
            slot["derived"]="build/ios-01/run-2"
        with self.assertRaisesRegex(ValueError,"ownership"):
            self.go("show")

    def test_21_bad_checkpoint(self):
        (self.d/"state.json").write_text("{")
        with self.assertRaises(ValueError):
            self.go("approve-plan")
        self.assertEqual((self.d/"state.json").read_text(),"{")

    def test_22_context_drift(self):
        (self.d/"roles.json").write_text("{}")
        with self.assertRaisesRegex(ValueError,"context"):
            self.go("approve-plan")

    def test_23_resume_keeps_budget(self):
        self.implement("partial")
        before=self.go("verify")
        self.assertEqual(before["remaining"],1)
        self.go("handoff")
        fresh=self.go("resume",actor="new")
        for k in ["remaining","lease","attempts","stage","snapshot"]:
            self.assertEqual(before[k],fresh[k])
        self.go("implement",proposal="final")
        self.assertEqual(self.go("verify")["stage"],"review")

    def test_24_repeat_patch(self):
        self.implement("partial")
        self.go("verify")
        self.assertEqual(self.go("implement",proposal="partial")["stage"],"escalate")

    def test_25_approval_replay(self):
        old=self.s["permit"]
        self.go("approve-plan")
        with self.assertRaisesRegex(ValueError,"Stale"):
            f.act(self.root,self.task,"allocate","chat1",old)

    def test_26_parallel_resume(self):
        self.go("handoff")
        key=self.s["permit"]
        def take(i):
            try:
                f.act(self.root,self.task,"resume","chat"+str(i),key)
                return 1
            except ValueError:
                return 0
        with ThreadPoolExecutor(max_workers=5) as ex:
            self.assertEqual(sum(ex.map(take,range(5))),1)

    def test_27_recover(self):
        for name in ["resume","recover"]:
            with self.assertRaises(ValueError):
                self.go(name,actor="other")
        self.go("recover",actor="other",confirmed=True)
        with self.assertRaisesRegex(ValueError,"active"):
            self.go("approve-plan",actor="chat1")

    def test_28_broken_evidence_preserves_budget(self):
        self.implement()
        before=self.s
        with self.assertRaisesRegex(ValueError,"evidence"):
            self.go("verify", reports=f.HERE/"proof/partial")
        self.assertEqual(self.go("show"),before)

    def test_29_archived_result_changed(self):
        self.implement()
        self.go("verify")
        (self.d/(self.s["snapshot"]+".json")).write_text("{}")
        with self.assertRaisesRegex(ValueError,"evidence"):
            self.go("review")

    def test_30_stop_at_draft(self):
        self.implement()
        self.go("verify")
        self.go("review")
        self.go("draft")
        raw=(self.d/"PR.md").read_bytes()
        self.assertFalse(self.s["merge_allowed"] or self.s["published"])
        self.assertEqual(self.s["next"],"stop")
        self.assertEqual(self.s["history"].count("draft"),1)
        with self.assertRaises(ValueError):
            self.go("draft")
        self.assertEqual((self.d/"PR.md").read_bytes(),raw)

    def test_31_interrupted_after_save(self):
        self.implement()
        code="""import os,sys,flow
real=flow.save
def crash(d,s):
    real(d,s)
    os._exit(91)
flow.save=crash
flow.act(flow.Path(sys.argv[1]),'SEARCH-08','verify','chat1',sys.argv[2])"""
        done=subprocess.run([sys.executable,"-B","-c",code,str(self.root),self.s["permit"]],cwd=f.HERE)
        self.assertEqual(done.returncode,91)
        recovered=cli(self.root,"show",self.task)
        self.assertEqual(recovered["stage"],"review")
        self.assertEqual(recovered["history"].count("verify"),1)
        with self.assertRaises(ValueError):
            self.go("verify")

    def test_32_existing_draft_not_overwritten(self):
        self.implement()
        self.go("verify")
        self.go("review")
        path=self.d/"PR.md"
        path.write_text("My own draft")
        with self.assertRaisesRegex(ValueError,"Different draft"):
            self.go("draft")
        self.assertEqual(path.read_text(),"My own draft")


if __name__=="__main__":
    unittest.main(verbosity=2)
