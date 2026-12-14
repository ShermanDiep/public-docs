"""Local read-only verification gate for the synthetic SEARCH-08/P1 sample."""
import hashlib
import json
from pathlib import Path

from capture import TARGET, UI_NAMES

LOGIC = {f"C{i}" for i in [1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15, 16]}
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
    inputs = dict(version=1, task="SEARCH-08/P1", snapshot=snapshot,
                  required={k: sorted(v[0]) for k, v in REQUIRED.items()}, reports=reports)
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()


def evaluate(snapshot, reports):
    if not isinstance(reports, dict) or reports.keys() - REQUIRED.keys():
        raise ValueError("Unknown evidence group")
    checks = {k: check_report(k, reports.get(k), snapshot) for k in REQUIRED}
    issues = [kind + "/" + label for kind, result in checks.items() for label in result["issues"]]
    return dict(proof=proof_id(reports, snapshot), issues=issues, checks=checks)


def load(folder):
    return {kind: read(folder / (kind + ".json")) for kind in REQUIRED
            if (folder / (kind + ".json")).is_file()}
