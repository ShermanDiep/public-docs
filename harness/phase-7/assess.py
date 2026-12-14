"""Verify a fresh pair of runs without changing the bundled reports or session."""
import argparse
import json
from pathlib import Path
import tempfile

from capture import digest
from gate import read
from loop import start, record, VERIFY
from prepare import prepare


def assess(name, logic, ui):
    with tempfile.TemporaryDirectory() as temp:
        expected = prepare(name, Path(temp) / "expected")
    reports = {}
    for kind, directory in (("logic", logic), ("ui", ui)):
        if digest(directory / "candidate") != expected or digest(directory / "run/sample") != expected:
            raise ValueError("Candidate no longer matches the run")
        reports[kind] = read(directory / "run/report.json")
    return record(start(), name, expected, reports)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("sample", choices=("partial", "repair"))
    ap.add_argument("logic", type=Path)
    ap.add_argument("ui", type=Path)
    args = ap.parse_args()
    try:
        state = assess(args.sample, args.logic, args.ui)
    except (ValueError, KeyError, TypeError, OSError) as error:
        ap.error(str(error))
    print(json.dumps(state, ensure_ascii=False, indent=2))
    if state["stage"] != VERIFY:
        raise SystemExit(1)
