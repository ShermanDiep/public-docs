"""macOS local-only fixture. All Git operations use a lab-only seed repository."""
import contextlib, fcntl, json, os, re, shutil, subprocess, tempfile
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
    require(not root.resolve().is_relative_to(HERE/'app'), 'Keep the source fixture intact')
    root.mkdir(parents=True)
    (root/"pool.lock").touch()
    (root/"repos/ios").mkdir(parents=True)
    src=root/"seed"
    src.mkdir()
    shutil.copytree(HERE/"app",src/"app")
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

