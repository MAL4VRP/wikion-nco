"""Every repository path that a file under `content/code/` names exists: nothing runs a comment, so after a rule, a
tool or a page moves, a comment can go on naming the old place.

Only the `.py`, `.json` and `.md` files are read. A path is one that starts at a top folder of this repository: relative
paths, bare file names and section names are not checked. One with a placeholder (`<key>`, `*`, `{key}`) is skipped. A
file of another repository, for example the authors', is not read as ours when its path starts with that repository's
name (`owner/repository/tools/train.py`)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
TEXT = (".py", ".json", ".md")  # anything else may be binary, for example .DS_Store or downloaded weights
PATH = re.compile(r"(?<![\w./<-])(?:assets|content|core|docs|frontend|meta|nco|tests|tools|wiki|code)/[\w./<>*{}-]*")


def missing(text: str, root: Path) -> list[str]:
    # A sentence can end right after a path.
    paths = {found.rstrip(".-") for found in PATH.findall(text)}
    return sorted(p for p in paths if not set("<>*{}") & set(p) and not (root / p).exists())


def readable(names: list[str], root: Path) -> list[Path]:
    return [root / name for name in names if name.endswith(TEXT) and (root / name).is_file()]


def test_every_path_named_in_code_exists():
    argv = ["git", "ls-files", "--cached", "--others", "--exclude-standard", "content/code"]
    listed = subprocess.run(argv, cwd=ROOT, check=True, capture_output=True, text=True, timeout=120).stdout
    files = readable(listed.splitlines(), ROOT)
    code = ROOT / "content" / "code"
    folders = {script.parent.name for script in code.glob("*/*.py")}
    unread = folders - {f.relative_to(code).parts[0] for f in files}
    assert folders and not unread, f"no file listed for {sorted(unread)}, so not everything was checked"
    wrong = {f.relative_to(ROOT).as_posix(): missing(f.read_text(encoding="utf-8"), ROOT) for f in files}
    wrong = {name: paths for name, paths in wrong.items() if paths}
    assert not wrong, (
        f"no such path in this repository: {wrong}. Name the file where it is now; before a path in another "
        "repository, write that repository's name (owner/repository/tools/train.py)."
    )


@pytest.mark.parametrize(
    ("text", "found"),
    [
        ("see tools/there.py and tools/ for it.", []),
        ("see tools/gone.py now", ["tools/gone.py"]),
        ("(docs/gone.md, Section; tools/gone.py)", ["docs/gone.md", "tools/gone.py"]),
        ("the page is content/wiki/gone.md.", ["content/wiki/gone.md"]),
        ("tests/gone.py::test_x", ["tests/gone.py"]),
        ("content/code/<key>/train.py, content/wiki/*.md and content/meta/{key}.json", []),
        ("owner/repository/tools/gone.py, my-tools/gone.py and problems/gone.py", []),
    ],
    ids=["there", "gone", "two", "end of a sentence", "a test's name", "placeholders", "other repositories"],
)
def test_a_missing_path_is_found(tmp_path, text, found):
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "there.py").write_text("x = 1\n", encoding="utf-8")
    assert missing(text, tmp_path) == found


def test_only_text_files_are_read(tmp_path):
    names = ["a.py", "a.json", "a.md", ".DS_Store", "weights.pkl", "gone.py"]
    for name in names[:-1]:
        (tmp_path / name).write_bytes(b"\xff")
    assert readable(names, tmp_path) == [tmp_path / "a.py", tmp_path / "a.json", tmp_path / "a.md"]
