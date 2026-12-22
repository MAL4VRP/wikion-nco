"""Every script that the workflows, the check settings and the rules name by path exists: a command that names a moved
script fails only when someone runs it, and some run only on `main`."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
# What names a script by its path from the root. History and the
# wiki are not here: they may name what was there when they were written.
NAMING = (
    ".github/workflows/*.yml",
    "tools/*.sh",
    "tests/*.sh",
    "core/tools/*.sh",
    "nco/tools/*.sh",
    "tools/opencode-template/**/*.md",
    "frontend/tools/*.py",
    "frontend/tools/*.sh",
    "AGENTS.md",
    "docs/ARCHITECTURE.md",
    "tests/README.md",
    "core/**/*.md",
    "nco/**/*.md",
)
SCRIPT = re.compile(r"(?<![\w./<-])(?:code|content|core|frontend|nco|tests|tools)/[\w./-]*\.(?:py|sh|mjs)(?![\w-])")


def missing(text: str, root: Path) -> list[str]:
    return sorted({path for path in SCRIPT.findall(text) if not (root / path).is_file()})


def test_every_named_script_exists():
    files = sorted({f for pattern in NAMING for f in ROOT.glob(pattern) if f.is_file()})
    assert len(files) > 20, "files are missing, so not everything was checked"
    wrong = {f.relative_to(ROOT).as_posix(): missing(f.read_text(encoding="utf-8"), ROOT) for f in files}
    assert {name: paths for name, paths in wrong.items() if paths} == {}


@pytest.mark.parametrize(
    ("text", "found"),
    [
        ("run `tools/there.py` now", []),
        ("run `tools/gone.py` now", ["tools/gone.py"]),
        ('{"argv": ["bash", "tests/gone.sh"]}', ["tests/gone.sh"]),
        ("tests/gone.py::test_x", ["tests/gone.py"]),
        ("run `content/code/X/gone.py`", ["content/code/X/gone.py"]),
        ("content/code/<key>/train.py and ../tools/gone.py", []),
        ("my-tools/gone.py, tools/gone.pyc", []),
    ],
    ids=[
        "there",
        "gone",
        "in a command",
        "a test's name",
        "a script of a paper",
        "a placeholder and a relative link",
        "other names",
    ],
)
def test_a_missing_script_is_found(tmp_path, text, found):
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "there.py").write_text("x = 1\n", encoding="utf-8")
    assert missing(text, tmp_path) == found
