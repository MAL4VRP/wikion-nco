"""Folders that moved into `content/` do not come back at the root (a branch made before the move can bring them).
Until the move is made, `content/` holds nothing and the check has nothing to refuse.

Run with `uv run pytest tests/tools/test_moved_folders.py`.
"""

import subprocess
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
NEW, FOLDERS = "content", ("wiki", "code", "meta")


def came_back(files: list[str]) -> list[str]:
    """The files under a root folder although the same folder is tracked under NEW."""
    moved = {f.split("/")[1] for f in files if f.startswith(f"{NEW}/") and f.count("/") > 1}
    return [f for f in files if "/" in f and f.split("/")[0] in moved & set(FOLDERS)]


def test_no_moved_folder_is_back_at_the_root():
    out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout.decode()
    assert came_back(out.split("\0")) == []


def test_a_file_that_comes_back_is_reported():
    assert came_back(["content/wiki/index.md", "wiki/papers/New.md", "code/A/model.py"]) == ["wiki/papers/New.md"]


def test_nothing_is_refused_before_the_move():
    assert came_back(["wiki/index.md", "code/A/model.py", "content.md"]) == []
