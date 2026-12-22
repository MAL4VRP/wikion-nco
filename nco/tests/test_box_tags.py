"""Tests of the box tags of paper pages in nco/tools/build_views.py.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

CODES = ["M1", "M2", "M3.1", "M8"]
PAGE = """---
type: paper
---
# Title

## Problem(s) addressed

<!-- box: M1 -->
The problem, on one line,
and on a second line.

## Architecture

- **First item** without a tag.
<!-- box: M2, M3.1 -->
- **Embedding.** Linear,
  continued here.
  - a nested detail
- **Next item**, not tagged.

<!-- box: M8 -->
| a | b |
|---|---|
| 1 | 2 |

```python
<!-- box: M9 -->
```
"""


def test_tags_found_with_sections_and_extents():
    found, errors = bv.box_tags(PAGE, CODES)
    assert errors == []
    assert found["M1"] == [{"section": "Problem(s) addressed", "lines": [9, 10]}]
    # a list item ends before the next item at its own level, nested lines included
    assert found["M2"] == found["M3.1"] == [{"section": "Architecture", "lines": [16, 18]}]
    assert found["M8"] == [{"section": "Architecture", "lines": [22, 24]}]  # a table is a block too


@pytest.mark.parametrize(
    "page, message",
    [
        ("## A\n<!-- box: M9 -->\ntext\n", "unknown box ['M9']"),
        ("## A\n<!-- box: -->\ntext\n", "unknown box"),
        ("## A\n<!-- box: M1 -->\n\ntext\n", "must sit directly above"),
        ("## A\ntext\n\n<!-- box: M1 -->", "must sit directly above"),
        ("## A\n<!-- box: M1 -->\n## B\ntext\n", "must sit directly above"),
        ("## A\n<!-- box: M1 -->\n<!-- box: M2 -->\ntext\n", "must sit directly above"),
    ],
)
def test_tag_errors(page, message):
    _, errors = bv.box_tags(page, CODES)
    assert any(message in e for e in errors), errors


def test_tags_in_frontmatter_and_code_fences_are_ignored():
    page = "---\nnote: <!-- box: M9 -->\n---\n```\n<!-- box: M9 -->\n```\n"
    assert bv.box_tags(page, CODES) == ({}, [])


def paper(cells, scope="neuro-co"):
    return {"facets": {"scope": scope}, "rows": {"modular-decomposition": [["Construct", *cells]]}}


def test_required_boxes_skip_none_cells_and_m8():
    codes = bv.box_codes()
    cells = ["P", "In", "None stated", "Enc", "Dec", "Ptr", "Out", "None in training", "RL", "Greedy", "Standalone"]
    assert len(cells) == len(codes)
    assert bv.required_boxes(paper(cells), codes) == ["M1", "M2", "M3.2", "M3.3", "M3.4", "M4", "M6", "M7"]


def test_missing_box_fails_on_neuro_co_pages():
    codes = bv.box_codes()
    page = bv.PAPERS / "Example_Author_2020.md"
    text = "## A\n<!-- box: M1 -->\ntext\n"
    fm = paper(["P", "None", "None", "None", "None", "None", "None", "None", "RL", "None", "None"])
    assert bv.required_boxes(fm, codes) == ["M1", "M6"]
    with pytest.raises(SystemExit, match=re.escape("no `<!-- box: ... -->` tag for ['M6']")):
        bv.check_box_tags(page, fm, text)
    bv.check_box_tags(page, paper(["P"] + ["None"] * 10, scope="background"), "")  # background pages are not required


def test_every_neuro_co_page_tags_every_required_box():
    papers = bv.load_papers()  # runs check_box_tags on every page
    codes = bv.box_codes()
    for key, fm in papers.items():
        if "neuro-co" in bv.facet(fm, ("scope",)):
            found, _ = bv.box_tags((bv.PAPERS / f"{key}.md").read_text(encoding="utf-8"), codes)
            assert set(bv.required_boxes(fm, codes)) <= set(found), key
