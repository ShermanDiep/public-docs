"""All tests operate on disposable, local Git clones with no external remote."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import phase3 as p

A, B = p.TASKS
CHILD = """
import os,sys
from pathlib import Path
import phase3 as p
real=p.os.replace
def interrupt(src,dest):
    if sys.argv[2]=='after':
        real(src,dest)
    os._exit(73)
p.os.replace=interrupt
p.invoke(Path(sys.argv[1]),'SEARCH-01','note','chat1',1,1,'checkpoint two')
"""

class Resume(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.storage=tempfile.TemporaryDirectory()
        cls.pristine=Path(cls.storage.name)/"pristine"
        p.init(cls.pristine)
    @classmethod
    def tearDownClass(cls):
        cls.storage.cleanup()
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'sessions'
        p.shutil.copytree(self.pristine,self.root)
        self.repo=self.root/"ios-01"
        self.file=self.repo/"Sources/Search.swift"
        self.folder=self.root/"runs"/A
        self.state=self.folder/"checkpoint.json"
    def command(self,*args):
        return subprocess.run([sys.executable,"-B",str(p.ROOT/"phase3.py"),"--root",
            str(self.root),*args],cwd=self.root,capture_output=True,text=True)
    def see(self,task=A):
        result=self.command("show",task)
        self.assertEqual(result.returncode,0,result.stderr)
        return json.loads(result.stdout)
    def call(self,action,session="chat1",rev=1,epoch=1,**kw):
        return p.invoke(self.root,A,action,session,rev,epoch,**kw)
    def test_01_fresh_process_read_only(self):
        old=self.state.read_bytes()
        s=self.see()
        self.assertEqual(s["next"],"wait_approval")
        self.assertEqual(s["access"],"read_only")
        self.assertIn("C5",s["note"])
        self.assertEqual(old,self.state.read_bytes())
    def test_02_five_sessions(self):
        for k in range(1,5):
            r=self.see()
            self.call("handoff",f"chat{k}",r["rev"],k)
            reply=self.command("resume",A,"--session",f"chat{k+1}","--rev",str(r["rev"]+1))
            self.assertEqual(reply.returncode,0,reply.stderr)
        s=self.see()
        self.assertEqual((s['epoch'],s['owner'],s['rev'],s['gate_effective']),(5,'chat5',9,'pending'))
    def test_03_no_takeover(self):
        with self.assertRaisesRegex(ValueError,'Writer still'):
            self.call("resume","other")
    def test_04_handoff_race(self):
        self.call("handoff")
        def claim(i):
            return self.command("resume",A,"--session","new"+str(i),"--rev","2")
        with ThreadPoolExecutor(max_workers=8) as ex:
            out=list(ex.map(claim,range(8)))
        winners=[i for i,r in enumerate(out) if r.returncode==0]
        self.assertEqual(len(winners),1)
        self.assertEqual(sum('Stale revision' in r.stderr for r in out),7)
        self.assertEqual(self.see()["owner"],"new"+str(winners[0]))
    def test_05_stale_owner(self):
        self.call("handoff")
        self.call("resume","chat3",2)
        with self.assertRaisesRegex(ValueError,'epoch mismatch'):
            self.call("note","chat1",3,note="reject")
    def test_06_reused_session_id(self):
        self.call("handoff")
        self.call("resume","chat1",2)
        with self.assertRaisesRegex(ValueError,'epoch mismatch'):
            self.call("note","chat1",3,1,note="reject")
    def test_07_duplicate_request(self):
        self.call("note",note="saved")
        with self.assertRaisesRegex(ValueError,'Stale revision'):
            self.call("note",note="duplicate")
        self.assertEqual(self.see()['note'],"saved")
    def test_08_resume_after_interruption(self):
        with self.assertRaisesRegex(ValueError,'Confirm old'):
            self.call("recover","new")
        s=self.call("recover","new",confirmed=True)
        self.assertEqual((s["owner"],s["epoch"],s['next']),('new',2,'wait_approval'))
    def test_09_dirty_working_copy(self):
        start=self.see()
        self.file.write_text(self.file.read_text()+"\n// edit\n")
        s=self.see()
        self.assertEqual(s["current"]["head"],start["current"]["head"])
        self.assertEqual(s["next"],"reverify")
        self.assertTrue(s['changed_since_checkpoint'])
        self.call('handoff')
        t=self.call('resume','new',2)
        self.assertEqual(t['next'],'reverify')
        self.assertIn('// edit',self.file.read_text())
    def test_10_untracked(self):
        (self.repo/"New.swift").write_text("// note")
        self.assertEqual(self.see()['next'],'reverify')
    def test_11_index_diff_only(self):
        old=self.file.read_text()
        self.file.write_text(old+"\n// staged")
        p.git(self.repo,'add','Sources/Search.swift')
        self.file.write_text(old)
        s=self.see()
        self.assertIn('index',s['changes_since_check'])
        self.assertNotIn('work',s['changes_since_check'])
    def test_12_branch_changed(self):
        p.git(self.repo,'switch','-q','main')
        self.assertEqual(self.see()['next'],'inspect_branch')
        with self.assertRaises(ValueError):
            self.call("approve",confirmed=True)
    def test_13_spec_changed(self):
        (self.folder/"spec.md").write_text('r3')
        self.assertEqual(self.see()['next'],'reconfirm_spec')
        with self.assertRaises(ValueError):
            self.call("approve",confirmed=True)
    def test_14_approval_needs_confirmation(self):
        with self.assertRaises(ValueError):
            self.call("approve")
        self.assertEqual(self.call("approve",confirmed=True)['next'],'ready_for_review')
        with self.assertRaises(ValueError):
            self.call("approve",rev=2,confirmed=True)
    def test_15_approval_invalidated(self):
        self.call("approve",confirmed=True)
        self.file.write_text('changed')
        self.assertEqual(self.see()['gate_effective'],'invalidated')
        with self.assertRaises(ValueError):
            self.call("verify",rev=2)
    def test_16_parallel_tasks(self):
        def edit(i):
            return self.command("note",[A,B][i],"--rev","1","--epoch","1","--session",
                                "chat"+str(i+1),"--note","note"+str(i))
        with ThreadPoolExecutor(max_workers=2) as ex:
            for r in ex.map(edit,[0,1]): self.assertEqual(r.returncode,0,r.stderr)
        self.file.write_text('only A')
        self.assertEqual(self.see()["note"],"note0")
        self.assertEqual(self.see(B)["note"],"note1")
        self.assertEqual(self.see(B)["next"],"wait_approval")
    def crash(self,when):
        r=subprocess.run([sys.executable,"-B","-c",CHILD,str(self.root),when],cwd=p.ROOT)
        self.assertEqual(r.returncode,73)
        return self.see()
    def test_17_crash_before_replace(self):
        s=self.crash('before')
        self.assertEqual(s['rev'],1)
        self.assertIn("C5",s["note"])
        self.call('note',note="continued")
    def test_18_crash_after_replace(self):
        s=self.crash('after')
        self.assertEqual((s["rev"],s["note"]),(2,'checkpoint two'))
        with self.assertRaisesRegex(ValueError,"Stale revision"):
            self.call('note',note="duplicate")
    def test_19_corrupt_checkpoint(self):
        self.state.write_text("{")
        self.assertEqual(self.command("show",A).returncode,2)
        self.assertEqual(self.state.read_text(),"{")
    def test_20_incomplete_evidence(self):
        saved=json.loads(self.state.read_text())
        del saved['report']['cases']['C5']
        self.state.write_text(json.dumps(saved))
        self.assertEqual(self.see()["next"],"reverify")
        with self.assertRaises(ValueError):
            self.call("approve",confirmed=True)
    def test_21_wrong_task(self):
        self.assertEqual(self.command("show","SEARCH-99").returncode,2)
        self.assertEqual(self.see()["rev"],1)
    def test_22_init_twice(self):
        with self.assertRaises(ValueError):
            p.init(self.root)
        self.assertEqual(self.see()["rev"],1)

    def test_23_untracked_blocks_narrow_rerun(self):
        (self.repo/"NotInBuild.swift").write_text("// additional logic")
        with self.assertRaisesRegex(ValueError,"Outside demo"):
            self.call("verify")
        self.assertEqual(self.see()["rev"],1)
    def test_24_changed_branch_history(self):
        p.git(self.repo,"-c","user.name=Demo","-c","user.email=demo@example.invalid",
              "commit","-q","--allow-empty","-m","new head")
        s=self.see()
        self.assertEqual(s["next"],"reverify")
        self.assertIn("head",s["changes_since_check"])
        with self.assertRaisesRegex(ValueError,"Outside demo"):
            self.call("verify")

if __name__=="__main__":
    unittest.main(verbosity=2)
