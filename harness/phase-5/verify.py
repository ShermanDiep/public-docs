"""Compile the bundled Swift samples into temporary executables. No UI or network."""
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixture"


def trial(features, suites, tmp):
    sources = {}
    for part in ["base", *features]:
        for file in (FIX / part / "Sources").glob("*.swift"):
            sources[file.name] = file
    tests = [file for suite in suites for file in (FIX / suite / "Tests").glob("*.swift")]
    checks = " + ".join("checks" + suite for suite in suites)
    main = tmp / "main.swift"
    main.write_text("""typealias Check = (inout Search) -> Bool
for (id, check) in CHECKS {
    var s = Search()
    print(id, check(&s) ? "pass" : "fail")
}
""".replace("CHECKS", checks))
    exe = tmp / "sample"
    subprocess.run(["swiftc", "-module-cache-path", tmp / "cache", *sources.values(),
                    *tests, main, "-o", exe], check=True)
    rows = subprocess.check_output([exe], text=True).splitlines()
    results = dict(row.split() for row in rows)
    if len(rows) != len(results):
        raise ValueError("Duplicate Swift test IDs")
    return results


def verify():
    expected = {"P1": set(range(1, 8)), "P2": {8, 9}, "P3": {10, 11, 12}}
    scenarios = [
        ("base", [], ["P1"], {2, 3, 4, 5, 7}),
        ("P1", ["P1"], ["P1"], set()),
        ("P2", ["P2"], ["P2"], set()),
        ("P3", ["P3"], ["P3"], {11}),
        ("P1+P3", ["P1", "P3"], ["P1", "P3"], set()),
        ("P1+P2+P3", list(expected), list(expected), set())
    ]
    report = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, features, suites, failures in scenarios:
            actual = trial(features, suites, Path(tmp))
            wanted = {"C" + str(n): "fail" if n in failures else "pass"
                      for suite in suites for n in expected[suite]}
            if actual != wanted:
                raise ValueError((name, actual, wanted))
            report[name] = actual
    return report


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
