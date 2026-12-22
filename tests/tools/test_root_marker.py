"""wikion.yaml marks the repository root: scripts find it by looking upwards, so that moving a file does not change
which folder they work on."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
LINE = 'ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())'
SHELL = ["tests/check_docs.sh", "tools/check_all.sh"]
# Not checked: content/code/ is content and frontend/ stays where it is. This file quotes the patterns.
NOT_CHECKED = ("content/code/", "frontend/", Path(__file__).relative_to(ROOT).as_posix())
# Python's two ways of counting folders, and a shell path that climbs from the script's own folder.
COUNTING = re.compile(r"\bparents\[|\.parent\.parent\b|dirname [^\n]*(?:\$0|BASH_SOURCE)[^\n]*/\.\.")


def scripts() -> dict[str, str]:
    """Every Python and shell script of the repository that Git does not ignore, wherever it is."""
    argv = ["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard", "*.py", "*.sh"]
    names = subprocess.run(argv, check=True, capture_output=True, text=True).stdout.split("\0")
    found = {
        name: (ROOT / name).read_text(encoding="utf-8")
        for name in names
        if name and not name.startswith(NOT_CHECKED) and (ROOT / name).is_file()
    }
    assert len(found) > 10 and set(SHELL) <= set(found), "scripts are missing, so not everything was checked"
    return found


def test_no_script_counts_folders_to_find_a_folder():
    assert [name for name, text in scripts().items() if COUNTING.search(text)] == []


def test_every_root_is_found_by_the_same_line():
    lines = {name: line for name, text in scripts().items() for line in re.findall(r"(?m)^ROOT\s*=.*__file__.*$", text)}
    assert lines, "no script finds the root, so nothing was checked"
    assert {name: line for name, line in lines.items() if line != LINE} == {}


def nested(tmp_path: Path, name: str, text: str) -> tuple[Path, Path]:
    """A script three folders below an inner marker, itself below an outer one: (script, the root it must find)."""
    inner = tmp_path / "outer" / "between" / "inner"
    script = inner / "a" / "b" / "c" / name
    script.parent.mkdir(parents=True)
    script.write_text(text, encoding="utf-8")
    for folder in (tmp_path / "outer", inner):
        (folder / "wikion.yaml").write_text("topic: made-up\n", encoding="utf-8")
    return script, inner.resolve()


def run(argv: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=30)


def test_the_line_finds_the_nearest_marker_from_a_nested_folder(tmp_path):
    script, root = nested(tmp_path, "tool.py", f"from pathlib import Path\n\n{LINE}\nprint(ROOT)\n")
    done = run([sys.executable, str(script)], tmp_path)
    assert done.stdout.strip() == str(root), done.stderr


def test_the_line_fails_without_a_marker(tmp_path):
    script = tmp_path / "tool.py"
    script.write_text(f"from pathlib import Path\n\n{LINE}\nprint(ROOT)\n", encoding="utf-8")
    done = run([sys.executable, str(script)], tmp_path)
    assert done.returncode != 0 and done.stdout == ""


def native(text: str) -> Path:
    """A path as bash prints it: Git Bash on Windows prints /c/Users/..., read as a path on the current drive."""
    drive = re.match(r"/([A-Za-z])/", text) if os.name == "nt" else None
    return Path(f"{drive[1]}:/{text[3:]}" if drive else text).resolve()


def shell_lookup(name: str) -> str:
    lines = re.findall(r"(?m)^ROOT=.*$", (ROOT / name).read_text(encoding="utf-8"))
    assert len(lines) == 1 and "wikion.yaml" in lines[0], name
    return f'#!/usr/bin/env bash\nset -u\n{lines[0]}\necho "$ROOT"\n'


@pytest.mark.parametrize("name", SHELL)
def test_a_shell_script_finds_the_nearest_marker(tmp_path, name):
    script, root = nested(tmp_path, "tool.sh", shell_lookup(name))
    for argv, cwd in [([str(script)], tmp_path), (["tool.sh"], script.parent)]:
        done = run(["bash", *argv], cwd)
        assert native(done.stdout.strip()) == root, done.stderr


@pytest.mark.parametrize("name", SHELL)
def test_a_shell_script_stops_without_a_marker(tmp_path, name):
    script = tmp_path / "tool.sh"
    script.write_text(shell_lookup(name), encoding="utf-8")
    # bash keeps a leading //, where `cd ..` stops without reaching /; a Windows path has no such form
    for path in (str(script),) if os.name == "nt" else (str(script), f"/{script}"):
        done = run(["bash", path], tmp_path)
        assert done.returncode == 1 and done.stdout == "" and "no wikion.yaml" in done.stderr, path
