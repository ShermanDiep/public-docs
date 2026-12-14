"""Check a proposed split against known Swift combinations for SEARCH-05."""
import json
import sys

from planner import HERE, plan, read, require


def audit(result, report):
    cards = {c["id"]: c for c in result["cards"]}
    require(result["task"] == "SEARCH-05" and set(cards) == {"P1", "P2", "P3"},
            "This evidence only covers the bundled fixture")
    rows = {}
    for name, card in cards.items():
        needed = {name}
        while True:
            expanded = needed.union(*(cards[n]["after"] for n in needed))
            if expanded == needed:
                break
            needed = expanded
        key = "+".join(sorted(needed))
        require(key in report, "Missing Swift run for " + key)
        expected = {t for n in needed for a in cards[n]["criteria"] for t in a["tests"]}
        require(set(report[key]) == expected, "Case set mismatch for " + key)
        failed = sorted(t for t, value in report[key].items() if value != "pass")
        require(not failed, "Failed " + key + " · " + ", ".join(failed))
        rows[name] = {"combination": key, "passed": len(expected)}
    expected = {t for c in cards.values() for a in c["criteria"] for t in a["tests"]}
    require(report["P1+P2+P3"] == dict.fromkeys(expected, "pass"), "Incomplete integrated checks")
    return rows


if __name__ == "__main__":
    try:
        draft = read(HERE / "draft.json")
        raw = (HERE / "spec.md").read_bytes()
        observed = read(HERE / "swift-results.json")
        result = plan(raw, draft, read(HERE / "decisions.json"))
        print(json.dumps(audit(result, observed), indent=2))
        draft["criteria"][3]["after"] = {}
        try:
            audit(plan(raw, draft, read(HERE / "decisions.json")), observed)
        except ValueError as e:
            require(str(e) == "Failed P3 · C11", "Unexpected negative control")
            print("Rejected missing dependency as expected ·", e)
        else:
            raise ValueError("Negative control did not fail")
    except (ValueError, KeyError, OSError) as exc:
        sys.exit("STOP · " + str(exc))
