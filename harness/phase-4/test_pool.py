"""Runs without Xcode or CoreSimulator. Uses disposable Git repositories."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch
import json
import subprocess
import sys
import tempfile
import unittest

import pool as p


class PoolTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/"pool"
        p.init(self.root)

    def get(self,t="T1"):
        return p.allocate(self.root,t)

    def change(self,a,s,confirm=True):
        return p.change(self.root,a,s["task"],s["epoch"],confirm)

    def read(self):
        with p.locked(self.root) as d:
            return d

    def race(self,tasks):
        def claim(t):
            output=subprocess.check_output([sys.executable,"-B",str(p.HERE/"pool.py"),"--root",str(self.root),
                                            "acquire",t],text=True)
            return json.loads(output)
        with ThreadPoolExecutor(max_workers=len(tasks)) as ex:
            return list(ex.map(claim,tasks))

    def test_01_lazy(self):
        self.assertEqual(len(list((self.root/"repos/ios").iterdir())),0)
        self.get()
        self.assertEqual(len(list((self.root/"repos/ios").iterdir())),1)

    def test_02_idempotent(self):
        self.assertEqual(self.get(),self.get())
        self.assertEqual(self.read()["queue"],[])

    def test_03_twelve_clients(self):
        results=self.race(["T"+str(n) for n in range(12)])
        self.assertEqual(sum(r["status"]=="waiting" for r in results),7)
        self.assertEqual(len({r["slot"] for r in results if r["status"]=="ready"}),5)
        self.assertEqual(len(set(self.read()["queue"])),7)

    def test_04_same_task(self):
        results=self.race(["T1"]*6)
        self.assertEqual({r["slot"] for r in results},{"ios-01"})
        self.assertEqual(len({r["epoch"] for r in results}),1)
        self.assertEqual(self.get()["status"],"ready")

    def test_05_fifo_retry(self):
        slots=[self.get('T'+str(i)) for i in range(1,6)]
        self.assertEqual(self.get('T6')["position"],1)
        self.assertEqual(self.get('T7')["position"],2)
        self.change("release",slots[1])
        self.assertEqual(self.get('T7')["status"],"waiting")
        self.assertEqual(self.get('T6')["slot"],"ios-02")
        self.assertEqual(self.read()["queue"],["T7"])

    def test_06_cancel_waiter(self):
        for i in range(7):
            self.get("T"+str(i))
        p.change(self.root,"cancel","T5",None,True)
        self.assertEqual(self.read()["queue"],["T6"])

    def test_07_dirty_tracked(self):
        s=self.get()
        f=p.repo(self.root,s["slot"])/"Search.swift"
        f.write_text("// local")
        with self.assertRaisesRegex(ValueError,"Dirty"):
            self.change("release",s)
        self.assertEqual(f.read_text(),"// local")
        self.assertEqual(self.get()["task"],"T1")

    def test_08_new_file(self):
        s=self.get()
        (p.repo(self.root,s["slot"])/"Extra.swift").write_text("extra")
        with self.assertRaisesRegex(ValueError,"Dirty"):
            self.change("release",s)

    def test_09_staged(self):
        s=self.get()
        repo=p.repo(self.root,s["slot"])
        (repo/"Search.swift").write_text("// local")
        p.git(repo,"add","Search.swift")
        with self.assertRaisesRegex(ValueError,"Dirty"):
            self.change("release",s)

    def test_10_preserve_commit(self):
        s=self.get()
        repo=p.repo(self.root,s["slot"])
        p.git(repo,"-c","user.name=Test","-c","user.email=demo@example.invalid","commit","--allow-empty","-qm","Local")
        with self.assertRaisesRegex(ValueError,"Preserve"):
            self.change("release",s)

    def test_11_wrong_branch(self):
        s=self.get()
        p.git(p.repo(self.root,s["slot"]),"switch","-q","main")
        with self.assertRaisesRegex(ValueError,"Branch mismatch"):
            self.change("release",s)

    def test_12_paused(self):
        s=self.get()
        self.change("pause",s)
        self.assertEqual(self.get()["status"],"paused")
        with self.assertRaises(ValueError):
            self.change("release",s)
        self.assertNotEqual(self.get("T2")["slot"],s["slot"])
        self.assertEqual(self.change("resume",s)["slot"],s["slot"])

    def test_13_reuse_directory_isolation(self):
        s=self.get()
        marker=self.root/s["derived"]/"marker"
        marker.write_text("old build")
        self.change("release",s)
        b=self.get("T2")
        self.assertEqual(b["slot"],s["slot"])
        self.assertNotEqual(b["derived"],s["derived"])
        self.assertEqual(marker.read_text(),"old build")
        self.assertFalse((self.root/b["derived"]/"marker").exists())

    def test_14_stale_command_after_move(self):
        old=self.get()
        self.change("release",old)
        self.get("T2")
        current=self.get("T1")
        self.assertNotEqual(current["slot"],old["slot"])
        with self.assertRaisesRegex(ValueError,"Wrong lease"):
            self.change("release",old)

    def test_15_build_lock(self):
        s=self.get()
        with p.locked(self.root) as d:
            d["slots"][s["slot"]]["building"]=True
        with self.assertRaisesRegex(ValueError,"Build still active"):
            self.change("release",s)

    def test_16_sim_release(self):
        a,b,c=self.get(),self.get("T2"),self.get("T3")
        dev=self.change("sim",a)["sim"]
        self.assertNotEqual(self.change("sim",b)["sim"],dev)
        self.assertEqual(self.change("sim",c)["status"],"wait_device")
        with self.assertRaises(ValueError):
            self.change("release",a)
        self.change("unsim",a)
        self.assertEqual(self.change("sim",c)["sim"],dev)

    def test_17_consent(self):
        s=self.get()
        with self.assertRaises(ValueError):
            self.change("release",s,False)

    def test_18_preparation_failure(self):
        with patch.object(p,"prepare",side_effect=ValueError("interrupted")):
            with self.assertRaises(ValueError):
                self.get()
        self.assertEqual(self.get()["status"],"inspect")
        self.assertEqual(self.get("T2")["slot"],"ios-02")

    def test_19_no_overwrite(self):
        with self.assertRaises(ValueError):
            p.init(self.root)
        f=self.root/p.DATA
        f.write_text("{")
        with self.assertRaises(ValueError):
            self.get()
        self.assertEqual(f.read_text(),"{")

    def test_20_ignored_untracked(self):
        s=self.get()
        f=p.repo(self.root,s["slot"])/".DS_Store"
        f.write_text("local")
        with self.assertRaisesRegex(ValueError,"Dirty"):
            self.change("release",s)

    def test_21_free_but_changed(self):
        a=self.get()
        self.change("release",a)
        f=p.repo(self.root,a["slot"])/"Extra.swift"
        f.write_text("// edit outside the CLI")
        with self.assertRaisesRegex(ValueError,"Dirty"):
            self.get("T2")
        self.assertEqual(self.get("T2")["status"],"inspect")
        self.assertTrue(f.exists())

    def test_22_invalid_id(self):
        with self.assertRaises(ValueError):
            self.get("not an id")
        self.assertEqual(self.read()["queue"],[])

if __name__=="__main__":
    unittest.main(verbosity=2)
