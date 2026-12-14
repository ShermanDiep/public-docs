"""Overlay the independent acceptance tests exactly once on the SearchLab checkout."""
from pathlib import Path
import shutil
from capture import HERE, APP, digest

UI = "UITests/SearchUITests.swift"
ENTRY = "Logic/main.swift"
LIMIT = "Logic/Limit.swift"
WRITABLE = {"Sources/Search.swift", "Sources/Retry.swift", "Sources/SearchApp.swift"}
TEST_FILES = {UI, ENTRY, LIMIT}


def add_checks(app):
    if (app/LIMIT).exists() or any((app/k).read_bytes() != (APP/k).read_bytes() for k in (UI, ENTRY)):
        raise ValueError("The acceptance suite has already been changed")
    (app/LIMIT).write_bytes((HERE/"checks/Limit.swift").read_bytes())
    (app/ENTRY).write_text((app/ENTRY).read_text().replace("checksP1 + checksP3", "checksP1 + checksP3 + checksLimit"))
    with (app/UI).open("ab") as f:
        f.write((HERE/"checks/LimitUI.swift").read_bytes())


def install(app, proposal):
    if proposal not in ("partial", "final"):
        raise ValueError("Unknown proposal")
    for rel in sorted(WRITABLE):
        content = (HERE/"proposals/final"/Path(rel).name).read_text()
        if proposal == "partial" and rel == "Sources/Search.swift":
            old = "retriesRemaining = Self.retryLimit"
            if content.count(old) != 1:
                raise ValueError("Control needs updating")
            content = content.replace(old, "if current?.text != text { " + old + " }")
        (app/rel).write_text(content)
