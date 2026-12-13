"""Run only the lab's Swift fixture. No output files inside the clone."""
from pathlib import Path
import csv, hashlib, json, subprocess, tempfile

ROOT = Path(__file__).resolve().parent
FIX = ROOT / "fixture"
CASES = ["C1","C2","C3","C4","C5","C6"]

def files(repo):
    return [repo/"Sources"/s for s in ("Search.swift","main.swift")]

def digest(repo):
    return hashlib.sha256(b"\0".join(f.read_bytes() for f in files(repo))).hexdigest()

def valid(report):
    return (report.get("target")=="SearchLab" and report.get("method")=="latestRequest"
            and report.get("cases")==dict.fromkeys(CASES, "PASS"))

def run(repo):
    before = digest(repo)
    with tempfile.TemporaryDirectory() as directory:
        exe=Path(directory)/"check"
        subprocess.run(["swiftc","-module-cache-path",str(Path(directory)/"cache"),
                        *map(str,files(repo)),"-o",str(exe)],check=True)
        output=subprocess.check_output([str(exe)],text=True)
    cases={}
    for strategy,key,outcome in csv.reader(output.splitlines()):
        if strategy=="latestRequest":
            if key in cases:
                raise ValueError("Duplicate test ID")
            cases[key]=outcome
    if digest(repo)!=before:
        raise ValueError("Sources changed during verification")
    return {"target":"SearchLab","method":"latestRequest","digest":before,"cases":cases}

if __name__=="__main__":
    report=run(FIX)
    print(json.dumps(report,indent=2))
    raise SystemExit(0 if valid(report) else 1)
