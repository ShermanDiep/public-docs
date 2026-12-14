"""Local read-only verification gate for the synthetic SEARCH-05/P3 sample."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from capture import APP, HERE, TARGET, digest, UI_NAMES

LOGIC = {f"C{i}" for i in [1, 2, 3, 4, 5, 6, 7, 10, 11, 12]}
REQUIRED = {"logic": (LOGIC, "swiftc"), "ui": (set(UI_NAMES.values()), "xcodebuild+xcresulttool")}


def unique(entries):
    values = {}
    for k, v in entries:
        if k in values:
            raise ValueError("Duplicate JSON key " + k)
        values[k] = v
    return values


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def need_text(item):
    return isinstance(item, str) and bool(item.strip())


def check_report(kind, row, snapshot):
    expected, tool = REQUIRED[kind]
    result = dict(accepted=[], issues=[])
    rejected = result["issues"].append
    if row is None:
        rejected("missing_report")
    elif not isinstance(row, dict) or set(row) != {"kind", "tool", "target", "snapshot", "cases"}:
        rejected("bad_report")
    elif (row["kind"], row["tool"], row["target"]) != (kind, tool, TARGET):
        rejected("wrong_run")
    elif row["snapshot"] != snapshot:
        rejected("stale")
    elif not isinstance(row["cases"], dict):
        rejected("invalid_cases")
    else:
        cases = row["cases"]
        for k in sorted(expected, key=lambda v: int(v[1:])):
            if k not in cases:
                rejected("missing:" + k)
            elif cases[k] != "pass":
                rejected(("failed:" if cases[k] == "fail" else "unverified:") + k)
            else:
                result["accepted"].append(k)
        for k in sorted(cases.keys() - expected):
            rejected("unexpected:" + k)
    return result


def proof_id(reports, snapshot):
    # Bind a simulated review to the exact evidence and required checks.
    inputs = dict(version=1, task="SEARCH-05/P3", snapshot=snapshot,
                  required={k: sorted(v[0]) for k, v in REQUIRED.items()}, reports=reports)
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()


def review_issues(review, key, known):
    if not isinstance(review, dict) or set(review) != {"proof", "author", "reviewer", "findings", "verdict"}:
        return ["bad_review"]
    if review["proof"] != key:
        return ["stale_review"]
    if not all(need_text(review[k]) for k in ("author", "reviewer")):
        return ["bad_identity"]
    if review["author"].strip().casefold() == review["reviewer"].strip().casefold():
        return ["self_review"]
    findings = review["findings"]
    if not isinstance(findings, list):
        return ["bad_findings"]
    issues = []
    ids = set()
    for item in findings:
        if not isinstance(item, dict) or not need_text(item.get("id")) or item["id"] in ids:
            return ["bad_findings"]
        ids.add(item["id"])
        if item.get("state") == "open":
            issues.append("open:" + item["id"])
        elif item.get("state") != "resolved" or not need_text(item.get("evidence")):
            issues.append("unconfirmed:" + item["id"])
    for missing in sorted(known - ids):
        issues.append("omitted:" + missing)
    if review["verdict"] != "clear":
        issues.append("needs_changes")
    return issues


def advise(stage, issues):
    if stage == "repair_evidence":
        names = [name for name in REQUIRED if any(e.startswith(name + "/") for e in issues)]
        if any("/failed:" in issue for issue in issues):
            return "Tái hiện ca lỗi trên đúng bản. Sau khi sửa mã, kiểm tra lại các báo cáo theo phiên bản mới."
        return "Kiểm tra lại báo cáo " + ", ".join(names) + " trên đúng bản và đủ tập ca. Giữ các nhóm còn hợp lệ."
    return {
        "await_verification_approval": "Trình người dùng duyệt kết quả kiểm chứng hiện tại.",
        "await_independent_review": "Chờ reviewer độc lập kiểm tra bản đã duyệt.",
        "resolve_review": "Đối chiếu các mục review còn vướng và yêu cầu bằng chứng trước khi đóng.",
        "await_human_decision": "Chờ quyết định tiếp theo của người dùng. CI chưa chạy."
    }[stage]


def evaluate(snapshot, reports, approval=None, review=None, known=()):
    if not isinstance(reports, dict) or reports.keys() - REQUIRED.keys():
        raise ValueError("Unknown evidence group")
    if not isinstance(known, (tuple, list)) or not all(need_text(k) for k in known):
        raise ValueError("Expected a list of tracked review IDs")
    checks = {k: check_report(k, reports.get(k), snapshot) for k in REQUIRED}
    key = proof_id(reports, snapshot)
    issues = [kind + "/" + label for kind, result in checks.items() for label in result["issues"]]
    if issues:
        stage = "repair_evidence"
    elif approval is None:
        stage = "await_verification_approval"
    elif approval != key:
        stage = "await_verification_approval"
        issues.append("stale_approval")
    elif review is None:
        stage = "await_independent_review"
    else:
        issues = review_issues(review, key, set(known))
        stage = "resolve_review" if issues else "await_human_decision"
    return dict(task="SEARCH-05/P3", mode="A", proof=key, stage=stage, issues=issues, checks=checks,
                next_action=advise(stage, issues), ci="not_run", pr_created=False, merge_allowed=False, write_allowed=False)


def load(folder):
    return {kind: read(folder / (kind + ".json")) for kind in REQUIRED
            if (folder / (kind + ".json")).is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", type=Path, default=APP)
    parser.add_argument("--reports", type=Path, default=HERE / "evidence/sample")
    parser.add_argument("--approval", help="Simulate approval of one evidence digest")
    parser.add_argument("--review", type=Path, help="Simulated review JSON")
    parser.add_argument("--known", type=Path, help="Independent list of tracked review IDs")
    args = parser.parse_args()
    if not (args.app / "Sources/SearchApp.swift").is_file():
        raise ValueError("Missing sample")
    out = evaluate(digest(args.app), load(args.reports), args.approval,
                   read(args.review) if args.review else None, read(args.known) if args.known else [])
    print(json.dumps(out, indent=2, ensure_ascii=False))
    if out["issues"]:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print("STOP ·", exc, file=sys.stderr)
        sys.exit(2)
