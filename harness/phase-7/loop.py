"""Mode A. Replay an approved stage with local candidates and independent evidence."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

from capture import HERE, APP, digest
from gate import evaluate, load, read, check_report
from prepare import prepare, VIEW

MAX_ATTEMPTS = 2
REPAIR = "await_repair_approval"
VERIFY = "await_verification_approval"
HUMAN = "await_human_decision"
STOP = "escalate"


def identifier(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def start(session="sample"):
    rev = digest(APP)
    old = load(HERE / "evidence")
    # Phase 6 had three UI tests. U13/14 are new and required on every repair.
    if check_report("logic", old["logic"], rev)["issues"] or (
        old["ui"] != dict(kind="ui", target="SearchLab/P1+P3", tool="xcodebuild+xcresulttool",
                          snapshot=rev, cases={"U10":"pass", "U11":"fail", "U12":"pass"})):
        raise ValueError("Baseline mismatch")
    return dict(task="SEARCH-05/P3", session=session, mode="A", stage=REPAIR, base=rev, issues=["ui/failed:U11"],
                attempts=[], proof=identifier(old), review=None, ci="not_run",
                merge_allowed=False, pr_created=False)


def ticket(state):
    if state["stage"] not in (REPAIR, VERIFY):
        return None
    return identifier(dict(state=state, budget=MAX_ATTEMPTS, scope=VIEW,
                           suite=hashlib.sha256((HERE / "extra.swift").read_bytes()).hexdigest()))


def handoff(state):
    if state["stage"] != REPAIR:
        raise ValueError("No repair authorized at this stage")
    return dict(task=state["task"], attempt=len(state["attempts"])+1, baseline=state["base"],
                failures=state["issues"], previous=[a.get("candidate") for a in state["attempts"]],
                only_file=VIEW, goal="Chỉ hiện Retry khi lần tìm hiện tại lỗi. Giữ nguyên thao tác giả lập.",
                stop="Dừng nếu phải sửa test, project, model hoặc mở rộng phạm vi.")


def record(state, name, revision, reports):
    result = evaluate(revision, reports)
    issues = result["issues"]
    attempt = dict(candidate=name, revision=revision, proof=result["proof"], issues=issues,
                   passed={k: len(v["accepted"]) for k,v in result["checks"].items()})
    past = state["attempts"]
    new = dict(state, attempts=past+[attempt], proof=result["proof"], issues=issues)
    if any(r["revision"] == revision for r in past):
        return dict(new, stage=STOP, reason="repeated_patch")
    if not issues:
        return dict(new, stage=VERIFY)
    if any("/failed:" not in issue for issue in issues):
        return dict(new, stage=STOP, reason="evidence_problem")
    if state["issues"] == issues:
        return dict(new, stage=STOP, reason="no_progress")
    if len(new["attempts"]) >= MAX_ATTEMPTS:
        return dict(new, stage=STOP, reason="budget_exhausted")
    return dict(new, stage=REPAIR)


def transition(state, name, approval, folder=None):
    if not approval or approval != ticket(state):
        raise ValueError("Missing or stale stage approval")
    if digest(APP) != state["base"]:
        raise ValueError("Baseline changed")
    if state["stage"] == VERIFY:
        if name != "review":
            raise ValueError("Expected review")
        last = state["attempts"][-1]
        review = read(HERE / "review.json")
        if review.get("revision") != last["revision"] or review.get("file") != VIEW:
            return dict(state, stage=STOP, reason="review_mismatch")
        # The reviewer examined the diff independently. Bind that assessment to
        # its revision, without implying that the reviewer ran the tests.
        if not all(isinstance(review.get(k), str) and review[k].strip() for k in ("author", "reviewer")) or (
            review["author"].casefold().strip() == review["reviewer"].casefold().strip()
            or review.get("verdict") != "clear" or review.get("findings") != []):
            return dict(state, stage=STOP, reason="review_blocked")
        return dict(state, stage=HUMAN, review=review["verdict"])
    if state["stage"] != REPAIR or len(state["attempts"]) >= MAX_ATTEMPTS:
        raise ValueError("No attempt remaining")
    with tempfile.TemporaryDirectory() as tmp:
        try:
            rev = prepare(name, Path(tmp) / "candidate")
        except ValueError as error:
            if str(error) in ("scope_violation", "no_change"):
                return dict(state, stage=STOP, reason=str(error), rejected=name)
            raise
        reports = load(folder if folder else HERE / "evidence" / name)
        return record(state, name, rev, reports)


def replay(events, session="sample"):
    state = start(session)
    for e in events:
        if e["before"] != ticket(state):
            raise ValueError("Stale history")
        state = transition(state, e["action"], e["before"])
        if e["after"] != identifier(state):
            raise ValueError("History or inputs changed")
    return state


def append(events, name, approval, session="sample"):
    current = replay(events, session)
    updated = transition(current, name, approval)
    event = dict(before=approval, action=name, after=identifier(updated))
    return events+[event], updated


def advance(path, name=None, permit=None):
    # Local locking, read/check/write as one transaction. No builds under lock.
    import fcntl
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        events = read(path) if path.exists() else []
        if not isinstance(events, list):
            raise ValueError("Invalid history")
        if name is None:
            return replay(events, path.stem)
        events, state = append(events, name, permit, path.stem)
        with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as out:
            json.dump(events, out, indent=2)
            out.flush()
            os.fsync(out.fileno())
        os.replace(out.name, path)
        return state


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["show","partial","repair","unchanged","weaken","review"])
    p.add_argument("--permit", help="Simulate one manual approval of the current stage")
    p.add_argument("--session", default="sample")
    args = p.parse_args()
    if not args.session.isascii() or not args.session.isalnum():
        p.error("Use an alphanumeric session name")
    try:
        state = advance(HERE / "runtime" / (args.session+".json"),
                        None if args.action == "show" else args.action, args.permit)
        view = dict(state, permit=ticket(state))
        if state["stage"] == REPAIR:
            view["handoff"] = handoff(state)
        print(json.dumps(view, ensure_ascii=False, indent=2))
        if state["stage"] == STOP:
            raise SystemExit(1)
    except (ValueError, KeyError, TypeError, OSError) as error:
        p.error(str(error))
