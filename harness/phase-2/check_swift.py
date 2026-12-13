"""Chỉ chạy hai file Swift của lab. In bằng chứng ra stdout. Không sửa task."""
from pathlib import Path
import hashlib, json, subprocess, tempfile

ROOT = Path(__file__).resolve().parent
FILES = [ROOT / "app/Search/Sources" / f for f in ("Search.swift", "main.swift")]
CASES = ["C1", "C2", "C3", "C4", "C5", "C6"]

def fingerprint():
    return hashlib.sha256(b"\0".join(f.read_bytes() for f in FILES)).hexdigest()

def run():
    before = fingerprint()
    with tempfile.TemporaryDirectory() as t:
        exe = Path(t) / 'demo'
        subprocess.run(["swiftc", "-module-cache-path", str(Path(t)/'cache'), *map(str, FILES), "-o", str(exe)], check=True)
        lines = subprocess.check_output([str(exe)], text=True).splitlines()
    results = {}
    for line in lines:
        method, test, outcome = line.split(',')
        if method != 'latestRequest':
            continue
        if test in results:
            raise ValueError('Trùng kết quả test')
        results[test] = outcome
    if before != fingerprint():
        raise ValueError('Nguồn đã đổi trong khi chạy')
    print(json.dumps(dict(target="SearchLab", method='latestRequest', digest=before,
                          cases=results), indent=2))
    if set(results) != set(CASES) or set(results.values()) != {'PASS'}:
        raise SystemExit(1)

if __name__ == '__main__':
    run()
