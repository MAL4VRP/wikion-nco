"""Tests of nco/tools/code_boxes.py: the `# wiki:` markers tying code to the modular decomposition.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
import re
import textwrap
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("code_boxes", ROOT / "nco" / "tools" / "code_boxes.py")
cb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cb)

CODES = ["M1", "M3.2", "M8"]
GOOD = """
    # wiki: M1
    class Env:
        def mask(self):
            return 1

    # wiki: M3.2
    @staticmethod
    def encoder():
        return 2

    # wiki: M8 none: a standalone solver
    """


def folder(tmp_path: Path, model: str, env: str = "") -> Path:
    d = tmp_path / "Example_Author_2020"
    d.mkdir()
    (d / "model.py").write_text(textwrap.dedent(model), encoding="utf-8")
    if env:
        (d / "env_tsp.py").write_text(textwrap.dedent(env), encoding="utf-8")
    return d


def test_markers_parsed_with_names_and_lines(tmp_path):
    boxes, errors = cb.parse_folder(folder(tmp_path, GOOD), CODES)
    assert errors == []
    assert boxes["M1"] == [{"file": "model.py", "name": "Env", "lines": [3, 5]}]
    assert boxes["M3.2"][0]["name"] == "encoder"  # the marker may sit above the decorators
    assert boxes["M8"] == [{"none": "a standalone solver", "file": "model.py", "line": 12}]


def test_several_boxes_and_methods(tmp_path):
    src = """
    class Policy:
        # wiki: M1, M3.2
        def step(self):
            return 0

    # wiki: M8 none: standalone
    """
    boxes, errors = cb.parse_folder(folder(tmp_path, src), CODES)
    assert errors == [] and boxes["M1"][0]["name"] == boxes["M3.2"][0]["name"] == "Policy.step"


def test_markers_in_several_files(tmp_path):
    env = """
    # wiki: M1
    class TSPEnv:
        pass
    """
    model = """
    # wiki: M3.2
    class Encoder:
        pass

    # wiki: M8 none: standalone
    """
    boxes, errors = cb.parse_folder(folder(tmp_path, model, env), CODES)
    assert errors == [] and boxes["M1"][0]["file"] == "env_tsp.py"


@pytest.mark.parametrize(
    "src, message",
    [
        (GOOD.replace("# wiki: M8 none: a standalone solver", ""), "no `# wiki: M8` marker"),
        (GOOD.replace("# wiki: M3.2", "# wiki: M3.9"), "unknown box ['M3.9']"),
        (GOOD.replace("# wiki: M8 none: a standalone solver", "# wiki: M9 none: x"), "unknown box `M9`"),
        (GOOD.replace("# wiki: M8 none: a standalone solver", "# wiki: M8 none"), "one box per `none` marker"),
        (GOOD.replace("# wiki: M8 none: a standalone solver", "# wiki: M1, M8 none: x"), "one box per `none` marker"),
        (
            GOOD.replace("    # wiki: M1\n    class Env:", "    # wiki: M1\n\n    class Env:"),
            "must sit directly above a class or def",
        ),
        (GOOD + "    # wiki: M1 none: also nothing\n", "box M1 is marked both `none` and on code"),
        (GOOD.replace("# wiki: M3.2", "# wiki:"), "unknown box"),
    ],
)
def test_marker_errors(tmp_path, src, message):
    _, errors = cb.parse_folder(folder(tmp_path, src), CODES)
    assert any(message in e for e in errors), errors


def test_box_codes_follow_the_wiki_table():
    codes = cb.box_codes()
    assert codes[:2] == ["M1", "M2"] and "M3.4" in codes and codes[-1] == "M8"
    header = re.search(r"generated:begin modular-decomposition -->\n([^\n]*)", cb.TABLE.read_text(encoding="utf-8"))
    assert all(f"| {c} " in header.group(1) for c in codes)


def test_every_code_folder_marks_every_box():
    codes = cb.box_codes()
    for d in sorted(
        p for p in (ROOT / "content" / "code").iterdir() if p.is_dir() and not p.name.startswith((".", "__"))
    ):
        boxes, errors = cb.parse_folder(d, codes)
        assert not errors, errors
        assert all(boxes[c] for c in codes), d.name
