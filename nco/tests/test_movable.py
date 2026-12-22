"""Tests of the build's check that a paper page could be moved down to a listed entry (nco/rules/wiki-structure.md 4.8).

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)
_ex = importlib.util.spec_from_file_location("export_listed", ROOT / "nco" / "tools" / "export_listed.py")
ex = importlib.util.module_from_spec(_ex)
_ex.loader.exec_module(ex)

PAGE = ROOT / "content" / "wiki" / "papers" / "Example_Author_2021.md"  # never read or written; only names the page
FM = {
    "title": "A made-up solver (Example et al., 2021)",
    "generated": {"by": "claude-code/claude-sonnet-5-5", "at": "2026-12-19T10:00:00+00:00"},
    "sources": [{"id": "arxiv", "resource": "https://arxiv.org/abs/2101.00001", "title": "arXiv:2101.00001v3"}],
    "facets": {
        "scope": "neuro-co",
        "domains": ["routing"],
        "problems": ["tsp"],
        "solver": {
            "role": ["construct"],
            "learner": ["task-model"],
            "learned_output": ["node-or-edge-choice"],
            "composition": ["standalone"],
            "generality": ["single-problem"],
            "generation": "autoregressive",
        },
        "components": {
            "embedding": ["linear-projection"],
            "encoder": ["self-attention"],
            "decoder": ["context-node"],
            "decision-head": ["dot-product-pointer"],
            "feasibility": ["mask"],
        },
    },
    "described_in": {"tsp": "Sec. 2"},
}


def page(**change) -> dict:
    fm = copy.deepcopy(FM)
    fm.update(change)
    return fm


def test_a_page_that_could_be_moved_down_passes():
    bv.check_movable(PAGE, page())


def test_the_entry_the_check_tries_is_the_one_the_export_drafts():
    fm = page()
    drafted = ex.draft_entry(PAGE.stem, fm)
    assert drafted["described_in"] == {"tsp": "Sec. 2"} and drafted["checked"] == {"by": ex.TODO, "at": ex.TODO}
    assert ex.todos(drafted) == ["checked.by", "checked.at"]


@pytest.mark.parametrize(
    "fm, message",
    [
        (page(described_in={}), "needs its sections"),
        (page(described_in={"tsp": ""}), "needs its sections"),
        (page(described_in={"tsp": "Sec. 2", "cvrp": "Sec. 3"}), "could not be moved down"),
        (page(described_in=["tsp"]), "maps each problem"),
        (page(sources=[{"resource": "https://example.org/paper", "title": "a paper"}]), "needs an arXiv version"),
        (
            page(sources=[{"resource": "https://arxiv.org/abs/2101.00001", "title": "arXiv:2101.00001"}]),
            "needs an arXiv version",
        ),
    ],
)
def test_a_page_that_could_not_be_moved_down_fails(fm: dict, message: str):
    with pytest.raises(SystemExit, match=message):
        bv.check_movable(PAGE, fm)


def test_a_problem_missing_from_described_in_and_a_refused_facet_value_fail():
    fm = page()
    fm["facets"]["problems"] = ["tsp", "cvrp"]
    with pytest.raises(SystemExit, match="could not be moved down"):
        bv.check_movable(PAGE, fm)
    fm = page()
    fm["facets"]["solver"]["role"] = ["no-such-role"]
    with pytest.raises(SystemExit, match="could not be moved down"):
        bv.check_movable(PAGE, fm)


def test_two_versions_of_the_source_fail():
    fm = page(sources=[{"resource": "https://arxiv.org/abs/2101.00001v2", "title": "arXiv:2101.00001v3"}])
    with pytest.raises(SystemExit, match="needs an arXiv version"):
        bv.check_movable(PAGE, fm)


@pytest.mark.parametrize(
    "fm",
    [
        page(title=None),
        page(sources="https://arxiv.org/abs/2101.00001v3"),
        page(sources=["https://arxiv.org/abs/2101.00001v3"]),
        page(facets=None),
    ],
)
def test_a_damaged_page_gets_a_message_not_a_traceback(fm: dict):
    with pytest.raises(SystemExit):
        bv.check_movable(PAGE, fm)


@pytest.mark.parametrize("generated", [{"by": "x/y", "at": "yesterday"}, "2026-12-19"])
def test_a_damaged_generated_gets_a_message_where_the_date_decides(generated):
    fm = page(generated=generated)
    del fm["described_in"]
    with pytest.raises(SystemExit, match="`generated` is"):
        bv.check_movable(PAGE, fm)


def test_a_key_with_no_year_gets_a_message():
    with pytest.raises(SystemExit, match="ends in a year"):
        bv.check_movable(ROOT / "content" / "wiki" / "papers" / "Example_Author_Unknown.md", page())


def test_the_day_the_rule_starts_and_a_missing_generated():
    def day(at: str) -> dict:
        return page(generated={"by": "claude-code/x", "at": at})

    for at, passes in (("2026-12-17T23:59:59+00:00", True), ("2026-12-18T00:00:00+00:00", False)):
        fm = day(at)
        del fm["described_in"]
        if passes:
            bv.check_movable(PAGE, fm)
        else:
            with pytest.raises(SystemExit, match="needs `described_in`"):
                bv.check_movable(PAGE, fm)
    undated = page()
    del undated["generated"], undated["described_in"]
    bv.check_movable(PAGE, undated)


def test_a_section_that_starts_like_a_todo_is_a_section():
    bv.check_movable(PAGE, page(described_in={"tsp": "Todorov and Lee, Sec. 2"}))
    with pytest.raises(SystemExit, match="needs its sections"):
        bv.check_movable(PAGE, page(described_in={"tsp": "TODO: section?"}))


def test_a_new_page_with_no_problems_still_needs_described_in():
    fm = page()
    fm["facets"]["problems"] = []
    del fm["described_in"]
    with pytest.raises(SystemExit, match="needs `described_in`"):
        bv.check_movable(PAGE, fm)


def test_a_problem_the_wiki_has_no_page_for_fails():
    fm = page(described_in={"no-such-problem": "Sec. 2"})
    fm["facets"]["problems"] = ["no-such-problem"]
    with pytest.raises(SystemExit, match="could not be moved down"):
        bv.check_movable(PAGE, fm)


def test_a_new_page_without_described_in_fails_and_an_old_one_is_left_alone():
    new = page()
    del new["described_in"]
    with pytest.raises(SystemExit, match="needs `described_in`"):
        bv.check_movable(PAGE, new)
    old = page(generated={"by": "claude-code/claude-sonnet-5-5", "at": "2026-12-13T01:52:09+00:00"})
    del old["described_in"]
    old["sources"] = []  # an old page is not asked for anything, whatever it holds
    bv.check_movable(PAGE, old)


def test_an_old_page_that_has_described_in_is_checked():
    old = page(
        generated={"by": "claude-code/claude-sonnet-5-5", "at": "2026-12-13T01:52:09+00:00"}, described_in={"tsp": ""}
    )
    with pytest.raises(SystemExit, match="needs its sections"):
        bv.check_movable(PAGE, old)


def test_the_build_refuses_such_a_page(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """The check runs when the pages are loaded."""
    text = (ROOT / "content" / "wiki" / "papers" / "RLOPTW_Gama_2021.md").read_text(encoding="utf-8")
    monkeypatch.setattr(bv, "ROOT", tmp_path)
    monkeypatch.setattr(bv, "PAPERS", tmp_path)
    (tmp_path / "Example_Author_2020.md").write_text(
        text.replace('\ndescribed_in: {optw: "Sec. 2"}\n', "\ndescribed_in: {}\n", 1), encoding="utf-8"
    )
    with pytest.raises(SystemExit, match="could not be moved down|needs"):
        bv.load_papers()


def test_the_pages_of_this_wiki_keep_passing():
    assert bv.load_papers()
