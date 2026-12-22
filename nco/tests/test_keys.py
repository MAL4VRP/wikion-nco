"""Tests of how nco/tools/build_views.py treats the keys of processed pages that are not method papers: reviews and
benchmarks get a source entry where an idea table cites them, and a link where they are named in code. All made up.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

PAPERS = {"Solver_Author_2021": {"title": "A solver"}}
BENCH, REVIEW = "Bench_Author_2022", "Some_2023_Survey"
TABLE = """---
type: ideas
generated: { by: someone/unknown, at: 2026-12-11T10:00:00+00:00 }
---

| I1 | from [`Bench_Author_2022`](../benchmarks/Bench_Author_2022.md) |
"""


@pytest.fixture
def wiki(tmp_path, monkeypatch):
    for name, key in (("papers", "Solver_Author_2021"), ("reviews", REVIEW), ("benchmarks", BENCH)):
        (tmp_path / name).mkdir(parents=True)
        (tmp_path / name / f"{key}.md").write_text(f'---\ntitle: "{key} title"\n---\n\nOwn name: `{key}`.\n')
    monkeypatch.setattr(bv, "WIKI", tmp_path)
    monkeypatch.setattr(bv, "PAPERS", tmp_path / "papers")
    return tmp_path


@pytest.mark.usefixtures("wiki")
def test_a_cited_benchmark_gets_a_source_entry_and_an_uncited_review_none():
    out = bv.set_sources(TABLE, PAPERS)
    entry = f'  - id: {BENCH}\n    resource: ../benchmarks/{BENCH}.md\n    title: "{BENCH} title"\n'
    assert entry in out and "  - id: Solver_Author_2021\n    resource: ../papers/Solver_Author_2021.md\n" in out
    assert REVIEW not in out
    assert bv.set_sources(out, PAPERS) == out


def test_every_processed_key_named_in_code_is_linked_to_its_own_folder(wiki):
    page = wiki / "problems" / "p.md"
    page.parent.mkdir()
    page.write_text(f"`{BENCH}`, `{REVIEW}`, `papers/Solver_Author_2021.md`, `{BENCH}.md`, `Other_Author_2020`\n")
    assert bv.link_keys(PAPERS) == [page]  # the pages that name only themselves are left alone
    assert page.read_text() == (
        f"[`{BENCH}`](../benchmarks/{BENCH}.md), [`{REVIEW}`](../reviews/{REVIEW}.md), "
        f"[`Solver_Author_2021`](../papers/Solver_Author_2021.md), `{BENCH}.md`, `Other_Author_2020`\n"
    )
    assert bv.link_keys(PAPERS) == []


def test_a_page_links_itself_in_its_frontmatter_only(wiki):
    """The assembly copies frontmatter text to shared pages. Left unlinked there, it would be linked there only after
    the copy, and the next run would add the unlinked text again."""
    page = wiki / "papers" / "Solver_Author_2021.md"
    page.write_text("---\nsummary: as `Solver_Author_2021` says\n---\n\nOwn: `Solver_Author_2021`.\n")
    assert page in bv.link_keys(PAPERS)
    assert page.read_text() == (
        "---\nsummary: as [`Solver_Author_2021`](Solver_Author_2021.md) says\n---\n\nOwn: `Solver_Author_2021`.\n"
    )
    assert bv.link_keys(PAPERS) == []


@pytest.mark.parametrize(
    "text",
    [
        f"```\n`{BENCH}`\n```\n",
        f"<!-- `{BENCH}` -->\n",
        f"`` `{BENCH}` ``\n",
        f"[the model `{BENCH}` here](x.md)\n",
    ],
)
def test_code_comments_and_link_text_are_left_alone(wiki, text):
    page = wiki / "notes.md"
    page.write_text(text)
    assert bv.link_keys(PAPERS) == [] and page.read_text() == text


def test_a_path_with_its_own_folder_is_linked(wiki):
    page = wiki / "notes.md"
    page.write_text(f"`reviews/{REVIEW}.md` `benchmarks/{BENCH}.md`\n")
    bv.link_keys(PAPERS)
    assert page.read_text() == (f"[`{REVIEW}`](reviews/{REVIEW}.md) [`{BENCH}`](benchmarks/{BENCH}.md)\n")
