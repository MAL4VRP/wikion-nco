"""Every Python file of the repository is one ruff reads: a folder left out of `include` passes `ruff check` unread."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
NOT_LINTED = ("frontend/",)  # the site's Python has never been linted: its own change, when someone formats it


def lines_of(*argv: str) -> list[str]:
    return subprocess.run(argv, cwd=ROOT, check=True, capture_output=True, text=True, timeout=120).stdout.split("\n")


def unread(files: list[str], read: set[str]) -> list[str]:
    return [f for f in files if f not in read and not f.startswith(NOT_LINTED)]


def test_every_python_file_is_linted():
    files = lines_of("git", "ls-files", "--cached", "--others", "--exclude-standard", "*.py")
    files = [f for f in files if f and (ROOT / f).is_file()]
    shown = lines_of(sys.executable, "-m", "ruff", "check", "--show-files")
    read = {Path(line).resolve().relative_to(ROOT).as_posix() for line in shown if line}
    assert Path(__file__).relative_to(ROOT).as_posix() in files, "files are missing, so not everything was checked"
    assert unread(files, read) == [], "add these to ruff's include in pyproject.toml"


@pytest.mark.parametrize(
    ("file", "wrong"),
    [("a/read.py", False), ("a/unread.py", True), ("frontend/tools/x.py", False), ("frontend_x/x.py", True)],
    ids=["read", "unread", "the site's", "a longer folder name"],
)
def test_an_unread_file_is_found(file, wrong):
    assert unread([file], {"a/read.py"}) == ([file] if wrong else [])
