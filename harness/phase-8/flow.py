"""Offline integration lab. Each CLI invocation reads one durable task checkpoint."""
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
import uuid

import gate
import planner
import pool
from stage import HERE, APP, WRITABLE, TEST_FILES, add_checks, install, digest
from pool import require

DEFAULT = HERE / "runtime"
BUDGET = 2
NEXT = {
    "plan": "approve-plan", "allocate": "allocate", "implementation": "implement",
    "repair": "implement", "verification": "verify", "review": "review",
    "draft": "draft", "decision": "stop", "escalate": "stop"
}


def sha(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def inputs():
    src = HERE / "input"
    plan = planner.plan((src/"spec.md").read_bytes(), planner.read(src/"draft.json"))
    require(len(plan["cards"]) == 1 and plan["cards"][0]["status"] == "plan_review", "Reassess plan")
    require(set(plan["cards"][0]["files"]) == WRITABLE | TEST_FILES, "Unexpected scope")
    return plan, sha([digest(src), digest(APP), digest(HERE/"checks"),
                      digest(HERE/"proposals"), BUDGET, sorted(gate.LOGIC), sorted(gate.UI_NAMES)])


def context(role):
    plan, _ = inputs()
    card = plan["cards"][0]
    require(role in ("writer","tester","reviewer"), "Unknown role")
    result = dict(task=plan["task"], pr=card["id"], goals=[c["behavior"] for c in card["criteria"]],
                  constraints=(HERE/"input/constraints.md").read_text().strip())
    if role == "writer":
        result.update(edit=sorted(WRITABLE), read=["input/spec.md","input/request.md"])
    elif role == "tester":
        result.update(edit=sorted(TEST_FILES), tests=[c["tests"] for c in card["criteria"]],
                      ui=[c["manual"] for c in card["criteria"]])
    else:
        result.update(edit=[], inspect=card["files"], risks=[c["review"] for c in card["criteria"]])
    return result


def atomic(path, data):
    with tempfile.NamedTemporaryFile("wb", dir=path.parent, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def encode(s):
    return (json.dumps(s, ensure_ascii=False, indent=2)+"\n").encode()


def folder(root, task):
    pool.check_name(task)
    return root/"tasks"/task


@contextlib.contextmanager
def locked(directory):
    with (directory/"lock").open("a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def save(directory, state):
    atomic(directory/"state.json", encode({"state":state, "checksum":sha(state)}))


def read_state(directory):
    row = gate.read(directory/"state.json")
    require(sha(row["state"]) == row["checksum"], "Invalid checkpoint")
    return row["state"]


def permit(s):
    return sha(s)


def tree(root, lease):
    return pool.repo(root, lease["slot"])/"app"


def manifest(app):
    require(app.is_dir() and not app.is_symlink(), "Bad app folder")
    result = {}
    for p in sorted(app.rglob("*")):
        require(not p.is_symlink(), "Symlink in app")
        if p.is_file():
            result[p.relative_to(app).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def check_repo(root, s):
    lease = s["lease"]
    app = tree(root, lease)
    clone = app.parent
    with pool.locked(root) as data:
        name, active = pool.locate(data, s["task"])
        require(name == lease["slot"] and active["epoch"] == lease["epoch"] and
                active["branch"] == lease["branch"] and active["status"] == "ready" and
                not active["building"] and data["base"] == lease["head"], "Clone ownership mismatch")
    require(not clone.is_symlink() and (clone/".git").is_dir(), "Missing Git clone")
    require(pool.git(clone, "remote","get-url","origin") == str(root/"seed"), "Wrong origin")
    require(pool.git(clone, "branch","--show-current") == lease["branch"], "Wrong branch")
    require(pool.git(clone, "rev-parse","HEAD") == lease["head"], "HEAD changed")
    require(not pool.git(clone, "diff","--cached","--name-only"), "Index changed")
    require(not pool.git(clone,"diff","--summary").strip(), "File mode or tracked paths changed")
    require({p.name for p in clone.iterdir()} == {".git","app"}, "Unexpected file outside app")
    require(manifest(app) == s["manifest"], "Local changes differ from checkpoint")
    return app


def validate(root, directory, s):
    plan, key = inputs()
    require(key == s["inputs"] and s["plan"] == plan["plan_id"], "Inputs changed")
    require(s["task"] == directory.name, "Wrong task")
    require(gate.read(directory/"plan.json") == plan, "Saved plan changed")
    roles = {r:context(r) for r in ("writer","tester","reviewer")}
    require(gate.read(directory/"roles.json") == roles, "Role context changed")
    for a in s["attempts"]:
        reports = gate.read(directory/(a["revision"]+".json"))
        if a["passed"]["ui"] is None:
            reports = {"logic":reports.get("logic")}
        require(gate.proof_id(reports,a["revision"]) == a["proof"], "Stored evidence changed")
    if s["lease"]:
        app = check_repo(root, s)
        require(digest(app) == s["snapshot"], "Snapshot changed")
    if s["review"]:
        require(s["review"] == sha(gate.read(HERE/"proof/review.json")), "Review changed")
    if s["draft"]:
        require((directory/"PR.md").read_bytes() == draft(s).encode(), "Draft changed")


def public(s):
    ready = s["owner"] is not None
    nxt = NEXT[s["stage"]] if ready else "resume"
    return dict(task=s["task"], owner=s["owner"], rev=s["rev"], session_epoch=s["epoch"],
                stage=s["stage"], next=nxt, lease=s["lease"], remaining=BUDGET-len(s["attempts"]),
                snapshot=s["snapshot"], attempts=s["attempts"], history=s["history"],
                decision=s["decision"], permit=permit(s) if nxt!="stop" else None,
                ci="not_run", published=False, merge_allowed=False)


def create(root, task, actor):
    require((root/"pool.json").is_file(), "Initialize a new lab first")
    require(re.fullmatch(r"[a-zA-Z0-9_-]{1,36}", actor or ""), "Invalid session")
    plan, key = inputs()
    directory = folder(root, task)
    directory.mkdir(parents=True, exist_ok=False)
    s = dict(task=task, session_id=uuid.uuid4().hex, stage="plan", owner=actor, epoch=1, rev=1,
             inputs=key, plan=plan["plan_id"], lease=None, snapshot=None, manifest=None,
             attempts=[], history=["start"], decision=None, review=None, draft=False)
    atomic(directory/"plan.json",encode(plan))
    atomic(directory/"roles.json",encode({r:context(r) for r in ("writer","tester","reviewer")}))
    save(directory, s)
    return public(s)


def lease_clone(root, s):
    claim = pool.allocate(root,s["task"])
    if claim["status"] == "waiting":
        return "waiting"
    require(claim["status"] == "ready", "Inspect clone before use")
    lease = {k:claim[k] for k in ("slot","epoch","branch")}
    with pool.locked(root) as table:
        lease["head"] = table["base"]
    s.update(lease=lease, snapshot=digest(APP), manifest=manifest(APP))
    check_repo(root,s)
    s["stage"] = "implementation"
    return "allocated"


def apply_candidate(root, s, name):
    require(name in ("partial","final"), "Missing sample")
    require(len(s["attempts"]) < BUDGET, "Budget exhausted")
    app = check_repo(root,s)
    with tempfile.TemporaryDirectory() as tmp:
        staged = Path(tmp)/"app"
        shutil.copytree(APP, staged)
        add_checks(staged)
        install(staged, name)
        before = manifest(APP)
        target = manifest(staged)
        changes = {k for k in before.keys() | target.keys() if before.get(k) != target.get(k)}
        require(changes == WRITABLE | TEST_FILES, "Wrong change set")
        revision = digest(staged)
        if any(a["revision"] == revision for a in s["attempts"]):
            s.update(stage="escalate",decision="repeated_patch")
            return
        for k in sorted(changes):
            if s["attempts"] and k in TEST_FILES:
                require((app/k).read_bytes() == (staged/k).read_bytes(), "Protected test changed")
                continue
            atomic(app/k, (staged/k).read_bytes())
        require(manifest(app)==manifest(staged), "Candidate changed during write")
        s.update(manifest=manifest(staged), snapshot=revision, stage="verification", candidate=name)


def verify(s, reports):
    rev = s["snapshot"]
    # Stop at logic failures. Missing UI never counts as a pass.
    logic = gate.check_report("logic", reports.get("logic"), rev)
    if logic["issues"]:
        issues = ["logic/"+i for i in logic["issues"]]
        proof = gate.proof_id({"logic":reports.get("logic")}, rev)
        passed = {"logic":len(logic["accepted"]), "ui":None}
    else:
        result = gate.evaluate(rev, reports)
        issues, proof = result["issues"], result["proof"]
        passed = {k:len(check["accepted"]) for k,check in result["checks"].items()}
    require(all("/failed:" in issue for issue in issues), "Missing, stale or incomplete evidence")
    item = dict(candidate=s["candidate"], revision=rev, proof=proof, passed=passed, issues=issues)
    previous = s["attempts"][-1] if s["attempts"] else None
    s["attempts"].append(item)
    if not issues:
        s["stage"] = "review"
    elif len(s["attempts"]) >= BUDGET or (previous and previous["issues"] == issues):
        s.update(stage="escalate",decision="budget_or_no_progress")
    else:
        s["stage"] = "repair"


def inspect_review(s, report):
    require(report["snapshot"] == s["snapshot"] and report["plan"] == s["plan"], "Stale review")
    require(all(isinstance(report[k], str) and report[k].strip() for k in ("reviewer","author"))
            and report["reviewer"].strip().casefold() != report["author"].strip().casefold(), "Reviewer mismatch")
    s["review"] = sha(report)
    resolved = {row.get("id") for row in report.get("resolved", []) if row.get("confirmation","").strip()}
    if report["verdict"] != "clear" or report["findings"] != [] or "R1" not in resolved:
        s.update(stage="escalate", decision="review_blocked")
    else:
        s["stage"] = "draft"


def draft(s):
    a = s["attempts"][-1]
    return f"""# [SEARCH-08] Giới hạn hai lần thử lại cho mỗi lượt tìm

**Bản nháp cục bộ · Chờ người dùng duyệt · Chưa tạo PR**

## Hành vi

- Mỗi lần tìm chủ động có hai lần thử lại, kể cả khi tìm cùng từ khóa.
- Chỉ trừ lượt khi một yêu cầu thử lại thực sự được tạo. Không hiện Retry khi đang tải.
- Nếu lần thử thứ hai vẫn lỗi, giữ trạng thái Error và hiện Limit reached. Lần thử cuối vẫn có thể thành công.
- Clear trở về Idle. Phản hồi cũ không thay đổi trạng thái của lượt tìm mới.

## Phạm vi và review

Search.swift quản lý ngân sách và ID yêu cầu. Retry.swift quyết định trạng thái hiển thị. SearchApp.swift hiển thị thông báo. Giữ nguyên bộ đếm chẩn đoán tích lũy. Bổ sung bốn ca logic và hai ca UI, giữ các ca cũ.

## Kiểm chứng

- Swift đạt {a['passed']['logic']}/14. Kiểm tra C15 khi tìm lại cùng từ khóa và nhận lỗi cũ.
- XCUITest đạt {a['passed']['ui']}/7 trên app mẫu với phản hồi giả lập. U15 kiểm tra hết lượt và tìm lại. U16 kiểm tra thành công ở lần thử cuối.
- Reviewer độc lập đã đọc lại diff sau khi bổ sung kiểm tra R1 về cảnh báo hết lượt quá sớm. CI, dịch vụ thật và thiết bị vật lý chưa được kiểm tra.
- Bản nguồn `{s['snapshot']}`
- Bằng chứng `{a['proof']}`

## Cách kiểm tra thủ công

Chọn Search A rồi Failure. Lặp Retry và Failure hai lần. Kiểm tra Retry biến mất và Limit reached xuất hiện. Tìm A lại rồi gây lỗi, xác nhận có thể thử lại. Lặp với lần thử cuối trả về Success và xác nhận Found A.
"""


def act(root, task, action="show", actor=None, token=None, proposal=None, reports=None, confirmed=False):
    root = Path(root).resolve()
    d = folder(root, task)
    with locked(d):
        s = read_state(d)
        validate(root,d,s)
        if action == "show":
            return public(s)
        require(token == permit(s), "Stale approval or revision")
        require(re.fullmatch(r"[a-zA-Z0-9_-]{1,36}", actor or ""), "Invalid session")
        if action in ("resume","recover"):
            require((action == "resume" and s["owner"] is None) or
                    (action == "recover" and confirmed and s["owner"] is not None), "Owner still active or not confirmed")
            s.update(owner=actor,epoch=s["epoch"]+1)
        else:
            require(actor == s["owner"], "Not the active session")
            if action == "handoff":
                s["owner"] = None
            else:
                require(action == NEXT[s["stage"]] and action != "stop", "Wrong stage")
                if action == "approve-plan":
                    s["stage"] = "allocate"
                elif action == "allocate":
                    if lease_clone(root,s) == "waiting":
                        return dict(public(s), queue="waiting")
                elif action == "implement":
                    apply_candidate(root,s,proposal)
                elif action == "verify":
                    source = Path(reports) if reports else HERE/"proof"/s["candidate"]
                    data = gate.load(source)
                    verify(s, data)
                    path = d/(s["snapshot"]+".json")
                    if not path.exists():
                        atomic(path,encode(data))
                    require(gate.read(path)==data, "Conflicting archived evidence")
                elif action == "review":
                    inspect_review(s,gate.read(HERE/"proof/review.json"))
                elif action == "draft":
                    content = draft(s).encode()
                    path = d/"PR.md"
                    if not path.exists():
                        atomic(path,content)
                    require(path.read_bytes()==content, "Different draft already exists")
                    s.update(draft=True,stage="decision",decision="await_user")
        s["rev"]+=1
        s["history"].append(action)
        save(d,s)
        return public(s)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action")
    p.add_argument("task", nargs="?", default="SEARCH-08")
    p.add_argument("--root", type=Path, default=DEFAULT)
    p.add_argument("--session")
    p.add_argument("--permit")
    p.add_argument("--proposal", choices=["partial","final"])
    p.add_argument("--reports", type=Path)
    p.add_argument("--confirmed", action="store_true")
    args=p.parse_args()
    root=args.root.resolve()
    try:
        if args.action=="init":
            result=pool.init(root)
        elif args.action=="start":
            result=create(root,args.task,args.session)
        else:
            result=act(root,args.task,args.action,args.session,args.permit,args.proposal,args.reports,args.confirmed)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,TypeError,KeyError,AttributeError,OSError,subprocess.SubprocessError) as error:
        print("STOP ·",error,file=sys.stderr)
        sys.exit(2)
