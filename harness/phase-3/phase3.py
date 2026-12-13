"""Local study of two fixed task/clone bindings. No network or publication."""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import verify

ROOT = Path(__file__).resolve().parent
TASKS = {"SEARCH-01": "ios-01", "SEARCH-02": "ios-02"}
FIX = verify.FIX
def require(ok, why):
    if not ok:
        raise ValueError(why)

def git(repo, *args):
    env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_OPTIONAL_LOCKS="0",
               GIT_ALLOW_PROTOCOL="file",GIT_TERMINAL_PROMPT="0")
    return subprocess.check_output(["git","-c","core.hooksPath=/dev/null","-C",str(repo),*args],env=env)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def snapshot(repo):
    # Fixture has only ordinary files, no submodules or generated assets.
    branch=git(repo,"branch","--show-current").decode().strip()
    head=git(repo,"rev-parse","HEAD").decode().strip()
    stage=git(repo,"ls-files","--stage","-z")
    paths=git(repo,"ls-files","--cached","--others","--exclude-standard","-z").split(b"\0")
    contents=[]
    for p in sorted(set(paths)-{b""}):
        f=repo/os.fsdecode(p)
        require(not f.is_symlink(),"Unexpected symbolic link in fixture")
        contents.append([p.hex(),sha(f.read_bytes()) if f.is_file() else None])
    return dict(branch=branch, head=head, index=sha(stage),
                work=sha(json.dumps(contents).encode()), source=verify.digest(repo),
                dirty=bool(git(repo,"status","--porcelain=v1","-z","--untracked-files=all")))

def save(folder,state):
    # The lock is a separate, stable file. An orphan temporary file is never a checkpoint.
    with tempfile.NamedTemporaryFile("w",encoding="utf-8",dir=folder,delete=False,prefix=".writing-") as f:
        json.dump(state,f,ensure_ascii=False,indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name,folder/"checkpoint.json")
    d=os.open(folder,os.O_RDONLY)
    try:
        os.fsync(d)
    finally:
        os.close(d)

def init(root):
    require(not root.exists(),"Workspace already exists. Choose a new empty path.")
    root.mkdir()
    origin=root/"seed"
    (origin/"Sources").mkdir(parents=True)
    for src in verify.files(FIX):
        shutil.copy2(src,origin/"Sources"/src.name)
    git(origin,"init","-q","-b","main")
    git(origin,"add","Sources")
    git(origin,"-c","user.name=Lab","-c","user.email=lab@example.invalid",
        "commit","-q","-m","Synthetic search demo")
    report=json.loads((FIX/"evidence.json").read_text())
    require(verify.valid(report) and report["digest"]==verify.digest(origin),"Fixture report mismatch")
    for number,(task,clone) in enumerate(TASKS.items(),1):
        folder=root/"runs"/task
        folder.mkdir(parents=True)
        (folder/"task.lock").touch()
        repo=root/clone
        git(root,"clone","--no-hardlinks","-q",str(origin),clone)
        git(repo,"switch","-q","-c","demo/"+task)
        spec=(FIX/"requirement.md").read_text().replace("SEARCH-01",task)
        (folder/"spec.md").write_text(spec)
        snap=snapshot(repo)
        save(folder,dict(schema=1,task=task,clone=clone,mode="A",rev=1,owner="chat"+str(number),
             epoch=1,spec=sha(spec.encode()),gate="pending",note="C5 · Giữ A₃ khi A₁ về muộn.",
             verified=snap,report=report,observed=snap,
             blocker="Chưa kiểm tra UI. Chỉ có bằng chứng logic Swift.",
             events=[{"rev":1,"action":"init","session":"chat"+str(number)}]))
    return {"tasks":TASKS,"workspace":str(root)}

@contextlib.contextmanager
def locked(root,task):
    require(task in TASKS,"Unknown task")
    folder=root/"runs"/task
    repo=root/TASKS[task]
    with (folder/"task.lock").open("r+") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        state=json.loads((folder/"checkpoint.json").read_text(encoding="utf-8"))
        require(state["schema"]==1 and state["mode"]=="A" and state["task"]==task
                and state["clone"]==TASKS[task] and state["gate"] in ("pending","approved")
                and type(state["rev"]) is int and state["rev"]>=1 and state["events"][-1]["rev"]==state["rev"]
                and type(state["epoch"]) is int and state["epoch"]>=1
                and (state["owner"] is None or isinstance(state["owner"],str)), "Checkpoint mismatch")
        require((repo/".git").is_dir(),"Missing clone")
        yield folder,repo,state

def view(folder,repo,s):
    now=snapshot(repo)
    spec_ok=sha((folder/"spec.md").read_bytes())==s["spec"]
    branch_ok=now["branch"]=="demo/"+s["task"]
    changed=[k for k in now if now[k]!=s["verified"][k]]
    evidence_ok=verify.valid(s["report"]) and now["source"]==s["report"]["digest"] and not changed
    if not branch_ok:
        next_step="inspect_branch"
    elif not spec_ok:
        next_step="reconfirm_spec"
    elif not evidence_ok:
        next_step="reverify"
    elif s["gate"]=="pending":
        next_step="wait_approval"
    else:
        next_step="ready_for_review"
    return dict(task=s["task"], clone=s["clone"], mode=s["mode"],owner=s["owner"],epoch=s["epoch"],
                rev=s["rev"],gate_recorded=s["gate"],gate_effective=s["gate"] if next_step in
                ("wait_approval","ready_for_review") else "invalidated",
                note=s["note"],blocker=s["blocker"],spec_ok=spec_ok,current=now,
                last_verified_head=s["verified"]["head"],changes_since_check=changed,
                changed_since_checkpoint=now!=s["observed"],cases=s["report"]["cases"],
                next=next_step,access="read_only")

def invoke(root,task,action,session="",rev=0,epoch=0,note="",confirmed=False):
    with locked(root,task) as (folder,repo,s):
        info=view(folder,repo,s)
        if action=="show":
            return info
        require(bool(re.fullmatch(r'[A-Za-z0-9_-]{1,40}',session)),"Invalid session")
        require(rev==s["rev"],"Stale revision. Read current state first.")
        if action in ("resume","recover"):
            require(info["next"] not in ("inspect_branch","reconfirm_spec"),"Reconcile scope first")
            if action=="recover":
                require(s["owner"] is not None and confirmed and s["owner"]!=session,
                        "Confirm old writer stopped and use a new session")
            else:
                require(s["owner"] is None,"Writer still assigned. Handoff first.")
            s["owner"]=session
            s["epoch"]+=1
        else:
            require(session==s["owner"] and epoch==s["epoch"],"Writer or epoch mismatch")
            if action=="handoff":
                s["owner"]=None
            elif action=="note":
                require(note.strip() and len(note)<=400,"Expected short handoff note")
                s["note"]=note
            elif action=="approve":
                require(confirmed and info["next"]=="wait_approval","Manual approval unavailable")
                s["gate"]="approved"
            elif action=="verify":
                require(info["next"] not in ("inspect_branch","reconfirm_spec"),"Reconcile scope first")
                # Only run trusted, unmodified example sources.
                require(info["current"]["source"]==verify.digest(FIX) and not info["current"]["dirty"]
                        and info["current"]["head"]==s["verified"]["head"],
                        "Outside demo fixture. Keep all edits and reconcile scope before running.")
                report=verify.run(repo)
                require(snapshot(repo)==info["current"] and sha((folder/"spec.md").read_bytes())==s["spec"],
                        "Code or spec changed during verification")
                s["verified"]=info["current"]
                s["report"]=report
                s["gate"]="pending"
            else:
                raise ValueError("Unknown action")
        if info["next"] in ("reverify","inspect_branch","reconfirm_spec"):
            s["gate"]="pending"
        s["observed"]=info["current"]
        s["rev"]+=1
        s["events"].append(dict(rev=s["rev"],action=action,session=session))
        save(folder,s)
        return view(folder,repo,s)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=ROOT/"runtime")
    ap.add_argument("action",choices=("init","show","note","handoff","resume","recover","verify","approve"))
    ap.add_argument("task",nargs="?")
    ap.add_argument("--session",default="")
    ap.add_argument("--rev",type=int,default=0)
    ap.add_argument("--epoch",type=int,default=0)
    ap.add_argument("--note",default="")
    ap.add_argument("--confirmed",action="store_true",help="Manual confirmation in this simulation only")
    args=vars(ap.parse_args())
    try:
        args["root"]=args["root"].resolve()
        out=init(args["root"]) if args["action"]=="init" else invoke(**args)
        print(json.dumps(out,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,IndexError,AttributeError,OSError,subprocess.CalledProcessError) as exc:
        print("STOP · "+str(exc),file=sys.stderr)
        sys.exit(2)
if __name__=="__main__":
    main()
