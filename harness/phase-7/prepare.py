"""Create a private candidate tree and add two independent tests after the scope check."""
from pathlib import Path
import shutil
from capture import HERE, APP, digest

VIEW = "Sources/SearchApp.swift"
TEST = "UITests/SearchUITests.swift"


def manifest(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Invalid tree")
    files = {}
    for p in root.rglob("*"):
        if p.is_symlink():
            raise ValueError("Symlinks are outside scope")
        if p.is_file():
            files[p.relative_to(root).as_posix()] = p.read_bytes()
    return files


def check_scope(original, candidate):
    before, after = manifest(original), manifest(candidate)
    changed = {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}
    if changed - {VIEW} or VIEW not in after or not after[VIEW].strip():
        raise ValueError("scope_violation")
    if not changed:
        raise ValueError("no_change")


def prepare(name, dest):
    if name not in ("partial", "repair", "weaken", "unchanged"):
        raise ValueError("Unknown sample")
    source = HERE / "samples" / name / "SearchApp.swift"
    if source.is_symlink():
        raise ValueError("Unexpected symlink")
    dest = Path(dest)
    if dest.resolve().is_relative_to(APP.resolve()):
        raise ValueError("Keep the baseline intact")
    manifest(APP)
    shutil.copytree(APP, dest)
    if name == "weaken":
        # Deliberate negative control, only in the disposable candidate.
        f = dest / TEST
        f.write_text(f.read_text().replace('XCTAssertEqual(app.buttons["Retry"].exists, retry)', '// removed'))
    elif name != "unchanged":
        (dest / VIEW).write_bytes(source.read_bytes())
    check_scope(APP, dest)
    with (dest / TEST).open("ab") as tests:
        tests.write((HERE / "extra.swift").read_bytes())
    return digest(dest)
