"""Every test file of the repository is one `uv run pytest` collects: a new one left out of `testpaths` would never
run."""

from __future__ import annotations

import subprocess
import tomllib
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
ELSEWHERE = ("tests/opencode/", "frontend/")  # run by their own workflows


def left_out(files: list[str], testpaths: list[str]) -> list[str]:
    covered = tuple(path.rstrip("/") + "/" for path in testpaths)
    return [f for f in files if not (f in testpaths or f.startswith(covered) or f.startswith(ELSEWHERE))]


def repository_test_files() -> list[str]:
    """Every test file that Git does not ignore, wherever it is: a test beside the code it tests counts too."""
    argv = ["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard", "*test_*.py"]
    names = subprocess.run(argv, check=True, capture_output=True, text=True).stdout.split("\0")
    return sorted(n for n in names if n and Path(n).name.startswith("test_") and (ROOT / n).is_file())


def listed_paths() -> list[str]:
    settings = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["pytest"]
    return settings["ini_options"]["testpaths"]


def test_every_test_file_is_collected():
    files = repository_test_files()
    assert Path(__file__).relative_to(ROOT).as_posix() in files, "test files are missing, so not everything was checked"
    assert left_out(files, listed_paths()) == [], "add these to testpaths"


def test_every_listed_path_exists():
    """With a missing one, pytest only warns, and may collect from the root instead."""
    assert [path for path in listed_paths() if not (ROOT / path).exists()] == []


@pytest.mark.parametrize(
    ("file", "wrong"),
    [("tests/a/test_x.py", False), ("tests/test_one.py", False), ("tests/opencode/test_y.py", False),
     ("frontend/tests/test_z.py", False), ("tests/test_two.py", True), ("tests/ab/test_x.py", True),
     ("other/tests/test_x.py", True)],
    ids=["in a folder", "named", "run elsewhere", "the site's", "left out", "a longer folder name", "outside tests/"],
)  # fmt: skip
def test_a_file_left_out_is_found(file, wrong):
    assert left_out([file], ["tests/a", "tests/test_one.py"]) == ([file] if wrong else [])
