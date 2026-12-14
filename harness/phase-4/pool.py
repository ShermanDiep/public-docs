"""macOS local-only fixture. All Git operations use a lab-only seed repository."""
import argparse, contextlib, fcntl, json, os, platform, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOTS = tuple(f"ios-{n:02d}" for n in range(1,6))
SIM = ("demo-sim-1","demo-sim-2")
DATA = "pool.json"

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def git(repo,*args):
    env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM="1",GIT_OPTIONAL_LOCKS="0",
               GIT_ALLOW_PROTOCOL="file",GIT_TERMINAL_PROMPT="0")
    return subprocess.check_output(["git","-c","core.hooksPath=/dev/null","-C",str(repo),*args],
                                   env=env,text=True).strip()

def dev_env():
    env=os.environ.copy()
    x=Path("/Applications/Xcode.app/Contents/Developer")
    if x.is_dir():
        env.setdefault("DEVELOPER_DIR",str(x))
    return env

def doctor():
    def try_command(*argv):
        try:
            return subprocess.check_output(argv,env=dev_env(),text=True,stderr=subprocess.DEVNULL,timeout=30).strip()
        except (OSError,subprocess.SubprocessError):
            return ""
    g=try_command("git","--version")
    x=try_command("xcodebuild","-version")
    sdk=try_command("xcrun","--sdk","iphonesimulator","--show-sdk-version")
    raw=try_command("xcrun","simctl","list","devices","available","--json")
    devices=None
    if raw:
        ds=json.loads(raw)["devices"]
        devices=sum(len(v) for k,v in ds.items() if ".iOS-" in k)
    return dict(python=platform.python_version(),git=g or None,xcode=x or None,simulator_sdk=sdk or None,
                git_lab=bool(g and (HERE/"fixture/Search.swift").is_file()),
                build_tools_found=bool(x and sdk),available_ios_devices=devices,
                simulator_inventory="unavailable" if devices is None else ("empty" if not devices else "available"))

def repo(root,slot):
    return root/"repos"/"ios"/slot

def check_name(s):
    require(isinstance(s,str) and re.fullmatch("[A-Z][A-Z0-9-]{0,31}",s),"Use a task ID such as SEARCH-01")

def valid(data):
    require(data["schema"]==1 and tuple(sorted(data["slots"]))==SLOTS,"Unknown pool schema or slots")
    tasks=list(data["queue"])
    sims=[]
    for name,slot in data["slots"].items():
        require(slot["status"] in ("free","preparing","ready","paused","inspect"),"Invalid state")
        require(isinstance(slot["epoch"],int) and slot["epoch"]>=0,"Invalid lease")
        if slot["status"]=="free":
            require(slot["task"] is None and set(slot)=={"task","epoch","status"},"Invalid free slot")
            continue
        tasks.append(slot["task"])
        require(slot["branch"]==f"lab/{slot['task']}-{slot['epoch']}", "Invalid branch mapping")
        require(slot["derived"]==f"build/{name}/run-{slot['epoch']}", "Invalid DerivedData path")
        if slot.get("sim"):
            require(slot["status"]=="ready" and slot["sim"] in SIM,"Bad simulator reservation")
            sims.append(slot["sim"])
        require(not slot.get("building") or slot["status"]=="ready","Invalid build lease")
    for t in tasks:
        check_name(t)
    require(len(tasks)==len(set(tasks)) and len(sims)==len(set(sims)),"Duplicated allocation")
    require(re.fullmatch("[a-f0-9]{40,64}",data["base"]),"Invalid base")

def save(root,data):
    valid(data)
    with tempfile.NamedTemporaryFile("w",dir=root,delete=False,prefix=".writing-") as f:
        json.dump(data,f,indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name,root/DATA)
    fd=os.open(root,os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)

@contextlib.contextmanager
def locked(root):
    with (root/"pool.lock").open("r+") as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        d=json.loads((root/DATA).read_text())
        valid(d)
        previous=json.dumps(d)
        yield d
        if json.dumps(d)!=previous:
            save(root,d)

def idle(epoch=0):
    return dict(task=None,epoch=epoch,status="free")

def init(root):
    require(not root.exists(),"Use a new lab directory")
    root.mkdir()
    (root/"pool.lock").touch()
    (root/"repos/ios").mkdir(parents=True)
    src=root/"seed"
    shutil.copytree(HERE/"fixture",src)
    git(src,"init","-q","-b","main")
    git(src,"add",".")
    git(src,"-c","user.name=Lab","-c","user.email=lab@example.invalid","commit","-qm","Local SearchLab")
    d=dict(schema=1,base=git(src,"rev-parse","HEAD"),queue=[],slots={n:idle() for n in SLOTS})
    save(root,d)
    return d

def locate(d,task):
    for name,s in d["slots"].items():
        if s["task"]==task:
            return name,s
    return None,None

def clean(folder,root):
    require((folder/".git").is_dir() and not folder.is_symlink(),"Unexpected clone")
    require(git(folder,"remote","get-url","origin")==str(root/"seed"),"Wrong origin")
    require(not git(folder,"status","--porcelain","--untracked-files=all","--ignored"),"Dirty clone, keep its files")
    for marker in ["MERGE_HEAD","CHERRY_PICK_HEAD","REVERT_HEAD","rebase-apply","rebase-merge","index.lock"]:
        require(not (folder/".git"/marker).exists(),"Git operation in progress")

def prepare(root,name,ticket,base):
    folder=repo(root,name)
    if not folder.exists():
        git(root,"clone","-q","--no-hardlinks",str(root/"seed"),str(folder))
    clean(folder,root)
    require(git(folder,"rev-parse","HEAD")==base,"Unexpected HEAD on reusable clone")
    git(folder,"switch","-q","-c",ticket["branch"],base)
    clean(folder,root)
    require(git(folder,"branch","--show-current")==ticket["branch"],"Wrong branch after checkout")
    (root/ticket["derived"]).mkdir(parents=True,exist_ok=False)

def allocate(root,task):
    check_name(task)
    with locked(root) as d:
        name,s=locate(d,task)
        if s:
            return dict(slot=name,**s)
        if task not in d["queue"]:
            d["queue"].append(task)
        free=[n for n in SLOTS if d["slots"][n]["status"]=="free"]
        if not free or d["queue"][0]!=task:
            return dict(status="waiting",position=d["queue"].index(task)+1)
        name=free[0]
        epoch=max(r["epoch"] for r in d["slots"].values())+1
        s=dict(task=d["queue"].pop(0),epoch=epoch,status="preparing",
               branch=f"lab/{task}-{epoch}",derived=f"build/{name}/run-{epoch}",
               sim=None,building=False)
        d["slots"][name]=s
        base=d["base"]
    # Reserve first. Slow Git work never holds the pool lock.
    try:
        prepare(root,name,s,base)
    except Exception:
        with locked(root) as d:
            current=d["slots"][name]
            if current==s:
                current["status"]="inspect"
        raise
    with locked(root) as d:
        require(d["slots"][name]==s,"Reservation changed")
        s["status"]="ready"
        d["slots"][name]=s
        return dict(slot=name,**s)

def own(d,task,epoch):
    name,s=locate(d,task)
    require(s and s["epoch"]==epoch and s["status"] in ("ready","paused"),"Wrong lease or task not ready")
    return name,s

def ready_clone(root,d,name,s):
    folder=repo(root,name)
    clean(folder,root)
    require(git(folder,"branch","--show-current")==s["branch"],"Branch mismatch")
    require(git(folder,"rev-parse","HEAD")==d["base"],"Preserve new commits for manual handoff")
    return folder

def change(root,action,task,epoch,confirmed=False):
    check_name(task)
    with locked(root) as d:
        if action=="cancel":
            require(task in d["queue"] and confirmed,"Confirm cancellation of a waiting task")
            d["queue"].remove(task)
            return dict(cancelled=task)
        name,s=own(d,task,epoch)
        require(not s["building"],"Build still active")
        if action=="release":
            require(confirmed and s["status"]=="ready" and not s["sim"],"Confirm idle writers and release simulator first")
            ready_clone(root,d,name,s)
            d["slots"][name]=idle(epoch)
            return dict(freed=name,next_waiter=next(iter(d["queue"]),None))
        if action=="pause":
            require(s["status"]=="ready" and not s["sim"],"Release simulator before pause")
            s["status"]="paused"
        elif action=="resume":
            require(s["status"]=="paused","Expected a paused task")
            require(git(repo(root,name),"branch","--show-current")==s["branch"],"Inspect branch before resume")
            s["status"]="ready"
        elif action=="sim":
            require(s["status"]=="ready","Task paused")
            if not s["sim"]:
                used={r.get("sim") for r in d["slots"].values()}
                s["sim"]=next((dev for dev in SIM if dev not in used),None)
            if not s["sim"]:
                return dict(status="wait_device",slot=name)
        elif action=="unsim":
            require(s["sim"] and confirmed,"Confirm simulator work stopped")
            s["sim"]=None
        else:
            raise ValueError("Unknown action")
        return dict(slot=name,**s)

def build(root,task,epoch):
    check_name(task)
    with locked(root) as d:
        name,s=own(d,task,epoch)
        require(s["status"]=="ready" and not s["building"],"Busy")
        folder=ready_clone(root,d,name,s)
        target=root/s["derived"]
        require(target.is_dir(),"Missing build directory")
        s["building"]=True
    log=target/"build.log"
    binary=target/"Build/Products/Debug-iphonesimulator/libSearchLab.a"
    try:
        cmd=["xcodebuild","-project","SearchLab.xcodeproj","-scheme","SearchLab",
             "-configuration","Debug","-destination","generic/platform=iOS Simulator",
             "-derivedDataPath",str(target),"CODE_SIGNING_ALLOWED=NO","build"]
        with log.open("w") as f:
            subprocess.run(cmd,cwd=folder,env=dev_env(),stdout=f,stderr=subprocess.STDOUT,check=True)
        require(binary.is_file() and binary.stat().st_size,"Missing library")
        with locked(root) as d:
            _,s=own(d,task,epoch)
            ready_clone(root,d,name,s)
        return dict(task=task,slot=name,artifact=str(binary.relative_to(root)),build="passed")
    finally:
        with locked(root) as d:
            _,s=own(d,task,epoch)
            s["building"]=False

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=HERE/"runtime")
    ap.add_argument("action",choices="doctor init status acquire cancel pause resume sim unsim build release".split())
    ap.add_argument("task",nargs="?")
    ap.add_argument("--epoch",type=int)
    ap.add_argument("--confirmed",action="store_true")
    args=ap.parse_args()
    root=args.root.resolve()
    a=args.action
    if a=="doctor":
        out=doctor()
    elif a=="init":
        out=init(root)
    elif a=="status":
        with locked(root) as out:
            pass
    elif a=="acquire":
        out=allocate(root,args.task)
    elif a=="build":
        out=build(root,args.task,args.epoch)
    else:
        out=change(root,a,args.task,args.epoch,args.confirmed)
    print(json.dumps(out,indent=2))

if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,TypeError,AttributeError,KeyError,IndexError,subprocess.SubprocessError) as exc:
        print("STOP ·",exc,file=sys.stderr)
        sys.exit(2)
