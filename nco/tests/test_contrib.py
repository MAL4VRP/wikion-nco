"""Tests of the optional `contrib` facet of a paper page (nco/tools/build_views.py, `check_contrib`).

Readers filter papers by method or library. A paper page counts as a method; `contrib: [library]` adds the tag that
benchmark pages carry by hand. Pages without the facet must keep their tags as they were.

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

PAGE = ROOT / "content" / "wiki" / "papers" / "Example_Author_2020.md"  # never read or written; only names the page


def fm(**facets) -> dict:
    return {"facets": {"scope": "neuro-co", **facets}}


def test_library_facet_gives_the_benchmark_tag():
    bv.check_contrib(PAGE, fm(contrib=["library"]))
    assert bv.derived_tags(fm(contrib=["library"])) == ["paper", "scope/neuro-co", "contrib/library"]


def test_page_without_the_facet_gets_no_tag():
    bv.check_contrib(PAGE, fm())
    assert bv.derived_tags(fm()) == ["paper", "scope/neuro-co"]


@pytest.mark.parametrize(
    "value, message",
    [
        ("library", "must be a list"),
        ([], "must be a list"),
        (None, "must be a list"),
        (["method"], "must be a list"),
        (["library", "library"], "twice"),
    ],
)
def test_bad_values_are_refused(value, message: str):
    with pytest.raises(SystemExit, match=message):
        bv.check_contrib(PAGE, fm(contrib=value))


@pytest.mark.parametrize(
    "page",
    [
        {"contrib": ["library"], "facets": {}},
        {"contribution": ["library"], "facets": {}},
        {"facets": {"contribution": ["library"]}},
    ],
)
def test_misplaced_or_misspelt_key_is_refused(page: dict):
    with pytest.raises(SystemExit, match="facets.contrib"):
        bv.check_contrib(PAGE, page)


def test_loading_the_papers_runs_the_check(monkeypatch: pytest.MonkeyPatch):
    seen = []
    monkeypatch.setattr(bv, "check_contrib", lambda path, _fm: seen.append(path.stem))
    papers = bv.load_papers()
    assert seen == list(papers)
