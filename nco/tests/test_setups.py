"""Tests of `results_setups` in nco/tools/build_views.py (nco/rules/wiki-structure.md 4.1): a paper defines each setup
it reports on, the build refuses papers that define one differently, and the block `setups-<problem>` writes the
headings, texts and tables of `## Results by setup`, so that the page has no hand-written number. All made up.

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

ONE, TWO = "One_Author_2020", "Two_Author_2021"
COLUMNS = ["Method / inference", "n=100", "n=200", "Reproduction", "Source"]
SETUP = {
    "title": "random instances, 100 and 200 nodes",
    "text": "Instances are drawn at random.\n\nA cell is the mean length.",
    "columns": COLUMNS,
    "ranking": {"label": "TSP, random", "columns": ["n=100", "n=200"], "metric": "value", "better": "lower"},
}


def row(label="Model, greedy", a=10.0, b=20.0):
    return {
        "cells": [label, "Table 1"],
        "reported": {
            "metric": "length",
            "decimals": {"value": 1},
            "values": {"n=100": {"value": a}, "n=200": {"value": b}},
        },
        "reproduction": {"status": "not-run"},
    }


def paper(*views, setup=SETUP, **rows):
    fm = {"facets": {"problems": ["tsp"]}, "rows": {v: [row(**rows)] for v in views}}
    fm["results_setups"] = {v: copy.deepcopy(setup) for v in views}
    return fm


@pytest.fixture
def wiki(tmp_path, monkeypatch):
    monkeypatch.setattr(bv, "ROOT", tmp_path)
    monkeypatch.setattr(bv, "WIKI", tmp_path / "wiki")
    monkeypatch.setattr(bv, "PAPERS", tmp_path / "wiki" / "papers")
    (tmp_path / "wiki" / "problems" / "routing").mkdir(parents=True)
    return tmp_path / "wiki" / "problems" / "routing" / "tsp.md"


def page_with(text: str, wiki: Path) -> Path:
    wiki.write_text(text)
    return wiki


BLOCK = "## Results by setup\n\n<!-- generated:begin setups-tsp -->\n<!-- generated:end setups-tsp -->\n"


# ------------------------------------------------------------------------------------------------ the block
def test_the_block_writes_the_intro_then_each_setup_in_order(wiki):
    papers = {ONE: paper("results-tsp-2", "results-tsp-1"), TWO: paper("results-tsp-1", a=11.0)}
    markdown, keys = bv.setups_view("setups-tsp", papers, wiki)
    assert markdown.startswith(bv.RESULTS_INTRO + "\n\n### Setup A: random instances, 100 and 200 nodes\n\n")
    assert markdown.index("### Setup A:") < markdown.index("### Setup B:")
    assert "Instances are drawn at random.\n\nA cell is the mean length.\n\n| Paper | Method / inference |" in markdown
    first = markdown.split("### Setup B:")[0]
    assert (
        f"[`{ONE}`](" in first and f"[`{TWO}`](" in first and first.index(ONE) < first.index(TWO)
    )  # by year, then key
    assert "10.0" in first and "11.0" in first and "| Reproduction | Source |" in first
    assert keys == [ONE, TWO, ONE]


def test_a_problem_without_a_paper_says_so(wiki):
    assert bv.setups_view("setups-tsp", {}, wiki) == (bv.NO_RESULTS, [])
    assert bv.setups_view("setups-tsp", {ONE: paper("results-cvrp-1")}, wiki) == (bv.NO_RESULTS, [])


def test_the_block_belongs_on_its_own_problem_page(wiki):
    with pytest.raises(SystemExit, match="belongs on the page cvrp.md"):
        bv.setups_view("setups-cvrp", {}, wiki)


def test_the_page_is_written_from_the_block_and_the_next_build_changes_nothing(wiki):
    papers = {ONE: paper("results-tsp-1")}
    text = page_with(BLOCK, wiki).read_text()
    new = bv.render_blocks(wiki, text, papers)
    assert "### Setup A: random instances" in new and "no results" not in new.lower()
    assert bv.render_blocks(wiki, new, papers) == new
    assert bv.render_blocks(wiki, text, {}).count(bv.NO_RESULTS) == 1


def test_moving_the_last_paper_away_leaves_the_page_valid(wiki):
    """The page holds no digit and no table of its own: with no paper it is the heading, the block and its one line."""
    text = page_with(BLOCK, wiki).read_text()
    with_paper = bv.render_blocks(wiki, text, {ONE: paper("results-tsp-1")})
    without = bv.render_blocks(wiki, with_paper, {})
    assert without == bv.render_blocks(wiki, text, {})
    assert bv.NO_RESULTS in without and "|" not in without


# ------------------------------------------------------------------------------------------------ the definitions
def test_papers_that_define_a_setup_alike_agree_whatever_the_whitespace_inside_a_paragraph():
    other = paper("results-tsp-1")
    other["results_setups"]["results-tsp-1"]["text"] = (
        "Instances  are drawn\n at random.\n\n\nA cell is the  mean length. "
    )
    assert list(bv.all_setups({ONE: paper("results-tsp-1"), TWO: other})) == ["tsp"]


def test_a_paragraph_break_is_a_difference_and_the_text_is_printed_in_one_form(wiki):
    other = paper("results-tsp-1")
    other["results_setups"]["results-tsp-1"]["text"] = "Instances are drawn at random. A cell is the mean length."
    with pytest.raises(SystemExit, match="differs from the definition"):
        bv.all_setups({ONE: paper("results-tsp-1"), TWO: other})
    messy = paper("results-tsp-1")
    messy["results_setups"]["results-tsp-1"]["text"] = (
        "Instances  are drawn\n at random.\n\n\nA cell is the mean length. "
    )
    markdown, _ = bv.setups_view("setups-tsp", {ONE: messy}, wiki)
    assert "Instances are drawn at random.\n\nA cell is the mean length.\n\n|" in markdown


def test_a_null_ranking_is_no_ranking():
    plain, null = paper("results-tsp-1"), paper("results-tsp-1")
    del plain["results_setups"]["results-tsp-1"]["ranking"]
    null["results_setups"]["results-tsp-1"]["ranking"] = None
    assert list(bv.all_setups({ONE: plain, TWO: null})) == ["tsp"]


def test_setups_come_in_numeric_order_and_a_number_has_one_form(wiki):
    papers = {ONE: paper("results-tsp-10", "results-tsp-2", "results-tsp-1")}
    markdown, _ = bv.setups_view("setups-tsp", papers, wiki)
    assert [h for h in ("Setup A:", "Setup B:", "Setup J:") if h in markdown] == ["Setup A:", "Setup B:", "Setup J:"]
    assert markdown.index("Setup A:") < markdown.index("Setup B:") < markdown.index("Setup J:")
    for name in ("results-tsp-01", "results-tsp-0"):
        fm = paper("results-tsp-1")
        fm["results_setups"] = {name: fm["results_setups"]["results-tsp-1"]}
        fm["rows"] = {name: fm["rows"]["results-tsp-1"]}
        with pytest.raises(SystemExit, match="results-<problem>-<n>"):
            bv.all_setups({ONE: fm})


def test_papers_that_define_a_setup_differently_are_refused():
    other = paper("results-tsp-1")
    other["results_setups"]["results-tsp-1"]["title"] = "another title"
    with pytest.raises(
        SystemExit, match=rf"{TWO}\.md `results_setups: results-tsp-1` differs from the definition in {ONE}"
    ):
        bv.all_setups({ONE: paper("results-tsp-1"), TWO: other})


def test_rows_need_a_definition_and_a_definition_needs_rows():
    fm = paper("results-tsp-1")
    del fm["results_setups"]["results-tsp-1"]
    with pytest.raises(SystemExit, match="with no `results_setups` entry"):
        bv.all_setups({ONE: fm})
    fm = paper("results-tsp-1")
    fm["results_setups"]["results-tsp-2"] = SETUP
    with pytest.raises(SystemExit, match="with no `rows`"):
        bv.all_setups({ONE: fm})


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d.pop("title"), "a mapping with title, text, columns"),
        (lambda d: d.update(extra=1), "a mapping with title, text, columns"),
        (lambda d: d.update(title="a | b"), "`title` is one line"),
        (lambda d: d.update(title="a\nb"), "`title` is one line"),
        (lambda d: d.update(title="a\u2028b"), "`title` is one line"),
        (lambda d: d.update(title="a <!-- b"), "`title` is one line"),
        (lambda d: d.update(title="a](b)"), "`title` is one line"),
        (lambda d: d.update(text=" "), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a <!-- b --> c"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n## Papers\n\nb"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n- item"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n| x | y |"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n```\ncode\n```"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a [^note] b"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n[^x]: note"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="see [the page](../x.md)"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="generated: x"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n> quote"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n1. one"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n~~~\ncode\n~~~"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n---"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n<div>x</div>"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a\n\n<script>x</script>"), "`text` is plain paragraphs"),
        (lambda d: d.update(text="a --> b"), "`text` is plain paragraphs"),
        (lambda d: d.update(columns=["Method / inference", "n=100"]), "`columns` follows `Paper`"),
        (lambda d: d.update(columns=["Paper", *COLUMNS]), "`columns` follows `Paper`"),
        (lambda d: d.update(columns=["Reproduction", "Source", "n=100"]), "`columns` follows `Paper`"),
        (lambda d: d.update(columns=["Method / inference", "Reproduction", "Source"]), "`columns` follows `Paper`"),
        (lambda d: d.update(columns=["Method / inference", "n=100", "Source"]), "`columns` follows `Paper`"),
        (lambda d: d.update(columns=["n=100", "Reproduction", "Source"]), "`columns` follows `Paper`"),
        (lambda d: d.update(columns=["Method / inference", "n=100", "Source", "Reproduction"]), "`columns` follows"),
        (lambda d: d.update(columns=["n=100", "Method / inference", "Reproduction", "Source"]), "`columns` follows"),
        (
            lambda d: d.update(columns=["Method / inference", "n=100", "Reproduction", "n=200", "Source"]),
            "`columns` follows",
        ),
        (lambda d: d.update(columns=COLUMNS + ["n=100"]), "distinct"),
        (lambda d: d.update(columns=["Method / inference", "a<!--b", "Reproduction", "Source"]), "one-line"),
        (lambda d: d.update(columns="n=100"), "list of distinct"),
        (lambda d: d["ranking"].update(columns=["n=300"]), "`ranking` is"),
        (lambda d: d["ranking"].update(columns=[]), "`ranking` is"),
        (lambda d: d["ranking"].update(metric="best"), "`ranking` is"),
        (lambda d: d["ranking"].update(better="up"), "`ranking` is"),
        (lambda d: d["ranking"].pop("label"), "`ranking` is"),
        (lambda d: d["ranking"].update(label="a\nb"), "`ranking` is"),
        (lambda d: d["ranking"].update(label="[x](y) z"), "`ranking` is"),
        (lambda d: d["ranking"].update(label="<!-- generated:end setups-tsp -->"), "`ranking` is"),
        (lambda d: d["ranking"].update(columns=["Source"]), "`ranking` is"),
    ],
)
def test_a_malformed_definition_is_refused(change, message):
    fm = paper("results-tsp-1")
    change(fm["results_setups"]["results-tsp-1"])
    with pytest.raises(SystemExit, match=message):
        bv.all_setups({ONE: fm})


def test_a_setup_view_has_the_form_results_problem_number():
    fm = paper("results-tsp-1")
    fm["results_setups"]["results-tsp"] = fm["results_setups"].pop("results-tsp-1")
    fm["rows"]["results-tsp"] = fm["rows"].pop("results-tsp-1")
    with pytest.raises(SystemExit, match="results-<problem>-<n>"):
        bv.all_setups({ONE: fm})


def test_the_ranking_is_optional():
    fm = paper("results-tsp-1")
    del fm["results_setups"]["results-tsp-1"]["ranking"]
    assert bv.all_setups({ONE: fm})["tsp"][0].get("ranking") is None


def test_setup_letters_run_from_a_and_then_use_the_number():
    assert [bv.setup_letter(n) for n in (1, 2, 26, 27)] == ["A", "B", "Z", "27"]


# ------------------------------------------------------------------------------------------------ ranking and rendering
def test_the_ranking_reads_its_spec_from_the_setups(wiki):
    page_with(BLOCK, wiki)
    ranking = bv.WIKI / "performance" / "ranking.md"
    ranking.parent.mkdir()
    papers = {ONE: paper("results-tsp-1", a=10.0, b=21.0), TWO: paper("results-tsp-1", a=9.0, b=22.0)}
    tables = bv.ranking_tables(papers, ranking)
    assert [(col, best) for _link, col, _spec, best, _single in tables] == [
        ("n=100", {ONE: 10.0, TWO: 9.0}),
        ("n=200", {ONE: 21.0, TWO: 22.0}),
    ]
    assert tables[0][0] == "[TSP, random](../problems/routing/tsp.md#results-by-setup)"
    no_ranking = copy.deepcopy(papers)
    for fm in no_ranking.values():
        del fm["results_setups"]["results-tsp-1"]["ranking"]
    assert bv.ranking_tables(no_ranking, ranking) == []


def test_a_ranking_is_listed_only_once_two_models_share_a_column(wiki):
    page_with(BLOCK, wiki)
    ranking = bv.WIKI / "performance" / "ranking.md"
    ranking.parent.mkdir()
    one = {ONE: paper("results-tsp-1", a=10.0, b=21.0)}
    assert bv.ranking_setups(one, ranking) == (bv.NOTHING_SHARED, [])
    one[ONE]["facets"] = {"scope": "neuro-co"}
    markdown, keys = bv.ranking_global(one, ranking)
    assert markdown.startswith(bv.NOTHING_SHARED) and f"[`{ONE}`](../papers/{ONE}.md)" in markdown and keys == [ONE]
    both = one | {TWO: paper("results-tsp-1", a=9.0, b=22.0)}
    markdown, keys = bv.ranking_setups(both, ranking)
    assert keys == sorted([ONE, TWO])
    assert len(markdown.splitlines()) == 4  # the header, the rule and one row per shared column
    both[TWO] = paper("results-tsp-1", a=9.0)  # only the first column is shared now
    del both[TWO]["rows"]["results-tsp-1"][0]["reported"]["values"]["n=200"]
    both[ONE]["rows"]["results-tsp-1"][0]["single"] = True
    markdown, keys = bv.ranking_setups(both, ranking)
    assert len(markdown.splitlines()) == 3
    assert markdown.splitlines()[2].endswith("| — |"), "a single model is not ranked, in either column"


def test_a_results_view_with_no_setups_block_is_not_rendered_anywhere(wiki):
    page_with("# Page\n", wiki)
    with pytest.raises(SystemExit, match="rows for views that no page renders"):
        bv.check_rendered_views({ONE: paper("results-tsp-1")})
    page_with(BLOCK, wiki)
    bv.check_rendered_views({ONE: paper("results-tsp-1")})


def test_wrapped_lines_that_look_like_markdown_and_math_with_an_angle_pass():
    fm = paper("results-tsp-1")
    d = fm["results_setups"]["results-tsp-1"]
    d["text"] = "Instances from 2020\n- sampled at random, as in\n2021. Costs are $x<y$ and n<100.\n\nSecond paragraph."
    d["title"] = "random instances, n<100 and n=200"
    bv.all_setups({ONE: fm})


def test_the_stored_definition_is_the_compared_one():
    one, two = paper("results-tsp-1"), paper("results-tsp-1")
    two["results_setups"]["results-tsp-1"]["title"] = "random instances,   100 and 200 nodes"
    two["results_setups"]["results-tsp-1"]["title"] = SETUP["title"].replace(", ", ",   ")
    setup = bv.all_setups({TWO: two, ONE: one})["tsp"][0]
    assert setup["title"] == SETUP["title"] and setup["text"] == bv.setup_text(SETUP["text"])


EMPTY_PAGE = """# TSP

<!-- generated:begin problem-tsp -->
<!-- generated:end problem-tsp -->

## Results by setup

<!-- generated:begin setups-tsp -->
<!-- generated:end setups-tsp -->
"""


def test_an_empty_problem_page_renders_its_header_and_a_line_and_is_stable(wiki):
    page = page_with(EMPTY_PAGE, wiki)
    empty = bv.render_blocks(page, EMPTY_PAGE, {})
    assert "\n".join(bv.PROBLEM_HEADER) in empty
    assert bv.NO_RESULTS in empty
    assert bv.render_blocks(page, empty, {}) == empty
    reporting = paper("results-tsp-1")
    reporting["facets"]["problems"] = ["atsp"]  # reports on a setup of this page, models another problem
    other = bv.render_blocks(page, empty, {ONE: reporting})
    assert bv.render_blocks(page, other, {}) == empty  # moving the last paper away restores the empty page


def test_the_problem_block_of_another_page_name_keeps_its_hand_written_header(wiki):
    text = "# X\n\n<!-- generated:begin problem-other -->\n| Paper | Own |\n|---|---|\n"
    text += "<!-- generated:end problem-other -->\n"
    page = page_with(text, wiki)
    out = bv.render_blocks(page, text, {})
    assert "| Paper | Own |" in out and "Formulation" not in out


def test_a_list_with_no_paper_says_papers_in_the_plural():
    markdown, _ = bv.listed_view("described-problem-tsp", {}, {}, Path("tsp.md"))
    assert "Listed from 0 papers (0 with a page, 0 without)" in markdown


def test_a_header_is_written_only_for_the_block_of_a_page_of_the_problems_folder(wiki):
    text = (
        "# X\n\n<!-- generated:begin problem-tsp -->\n| Paper | Own |\n|---|---|\n<!-- generated:end problem-tsp -->\n"
    )
    (bv.ROOT / "problems").mkdir()
    elsewhere = bv.ROOT / "problems" / "tsp.md"  # a folder of that name, outside the wiki
    elsewhere.write_text(text)
    out = bv.render_blocks(elsewhere, text, {})
    assert "| Paper | Own |" in out and "Formulation" not in out
    inside = page_with(text, wiki)
    assert "Formulation" in bv.render_blocks(inside, text, {})
