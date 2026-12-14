"""Capture logic or UI results on a private copy of the sample."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import uuid

HERE = Path(__file__).resolve().parent
APP = HERE / "app"
TARGET = "SearchLab/SEARCH-08/P1"
UI_NAMES = {"testU10RetrySuccess": "U10", "testU11IgnoreOldError": "U11",
            "testU12RetryAgainAndClear": "U12", "testU13ErrorWhilePending": "U13",
            "testU14ErrorAfterClear": "U14", "testU15LimitAndReset": "U15",
            "testU16RetrySuccess": "U16"}


def digest(folder):
    entries = {}
    for path in sorted(folder.rglob("*")):
        if path.is_symlink():
            raise ValueError("Use regular files only")
        if path.is_file() and "xcuserdata" not in path.parts and path.name != ".DS_Store":
            entries[path.relative_to(folder).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()


def parse_logic(output):
    cases = {}
    for row in output.splitlines():
        k, value = row.split()
        if k in cases or value not in ("pass", "fail"):
            raise ValueError("Unexpected or duplicate Swift result")
        cases[k] = value
    return cases


def parse_ui(data):
    cases = {}

    def visit(node):
        if node.get("nodeType") == "Test Case":
            method = node["name"].split("(")[0]
            k = UI_NAMES[method]
            if k in cases:
                raise ValueError("Repeated UI test " + k)
            cases[k] = "pass" if node["result"] == "Passed" else "fail"
        for child in node.get("children", []):
            visit(child)

    for root in data["testNodes"]:
        visit(root)
    if set(cases) != set(UI_NAMES.values()):
        raise ValueError("Missing UI test in xcresult")
    return cases


def logic(app, tmp):
    exe = tmp / "run"
    files = [app / "Sources" / f for f in ("Search.swift", "Retry.swift")]
    files += sorted((app / "Logic").glob("*.swift"))
    subprocess.run(["swiftc", "-module-cache-path", tmp / "cache", *files, "-o", exe], check=True)
    return parse_logic(subprocess.check_output([exe], text=True))


def ui(app, tmp, runtime, device):
    env = os.environ.copy()
    env.setdefault("DEVELOPER_DIR", "/Applications/Xcode.app/Contents/Developer")
    prefix = ["xcrun", "simctl"]
    label = "SearchLab-" + uuid.uuid4().hex[:12]
    result = tmp / "result.xcresult"
    sim = subprocess.check_output([*prefix, "create", label, device, runtime], env=env, text=True).strip()
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", sim):
        raise ValueError("Unexpected simulator ID")
    try:
        print("Temporary simulator created", label, flush=True)
        cmd = ["xcodebuild", "test", "-project", "SearchLab.xcodeproj", "-scheme", "SearchLab",
               "-destination", "platform=iOS Simulator,id=" + sim,
               "-parallel-testing-enabled", "NO", "-derivedDataPath", str(tmp / "Build"),
               "-resultBundlePath", str(result)]
        with (tmp / "ui.log").open("w") as log:
            execution = subprocess.run(cmd, env=env, cwd=app, stdout=log, stderr=subprocess.STDOUT,
                                       timeout=420)
        raw = subprocess.check_output(["xcrun", "xcresulttool", "get", "test-results", "tests",
                                       "--path", result], env=env, text=True)
        cases = parse_ui(json.loads(raw))
        if execution.returncode and not (execution.returncode == 65 and "fail" in cases.values()):
            raise ValueError("UI run did not complete successfully")
        return cases
    finally:
        # xcodebuild can already have shut down this temporary simulator.
        subprocess.run([*prefix, "shutdown", sim], env=env, stderr=subprocess.PIPE, check=False)
        subprocess.run([*prefix, "delete", sim], env=env, check=True)
        print("Removed temporary simulator", label, flush=True)


def capture(kind, out, app, runtime="com.apple.CoreSimulator.SimRuntime.iOS-26-4",
            device="com.apple.CoreSimulator.SimDeviceType.iPhone-16"):
    out = out.resolve()
    if out == app or app in out.parents:
        raise ValueError("Put the result outside the app tree")
    out.mkdir(parents=True, exist_ok=False)
    before = digest(app)
    copy = out / "sample"
    shutil.copytree(app, copy)
    if digest(copy) != before:
        raise ValueError("Input changed during copy")
    revision = digest(copy)
    if kind == "ui":
        cases = ui(copy, out, runtime, device)
        tool = "xcodebuild+xcresulttool"
    else:
        cases = logic(copy, out)
        tool = "swiftc"
    if before != digest(app) or revision != digest(copy):
        raise ValueError("Sample changed during run")
    payload = dict(kind=kind, tool=tool, target=TARGET, snapshot=revision, cases=cases)
    (out / "report.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(json.dumps(payload, ensure_ascii=False))
    if "fail" in cases.values():
        raise SystemExit(1)
