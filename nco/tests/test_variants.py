"""VRP variants (`facets.variants`, problem `mtvrp`; nco/rules/wiki-structure.md 4.1): the code grammar, the links
between the facet, the problem tags and the results rows, the check that finds a variant a paper names but does not
list (RouteFinder was registered under `cvrp` alone although it reports 16 variants), and the variant tables.
`mtvrp` is for multi-task models; a variant reported without it belongs to its own problem page.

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

KEY = "Example_Author_2020"
PATH = bv.PAPERS / f"{KEY}.md"  # never read; only names the paper in messages
VIEW = f"results-{bv.VARIANT_FAMILY}-1"
PAGE = ROOT / "content" / "wiki" / "problems" / "routing" / "mtvrp.md"  # never written; only fixes the link base
HEADER = ["| Paper | Variant | Method / inference | $n=100$ | Reproduction | Source |", "|---|---|---|---|---|---|"]


def row(variant, label="Model, greedy", value=10.0):
    return {
        "variant": variant,
        "cells": [label, "Table 1"],
        "reported": {"metric": "length", "decimals": {"value": 1}, "values": {"$n=100$": {"value": value}}},
        "reproduction": {"status": "not-run"},
    }


def paper(variants=None, problems=None, rows=None, registry=None):
    fm = {"facets": {"problems": problems if problems is not None else ["cvrp", bv.VARIANT_FAMILY]}, "rows": {}}
    if variants is not None:
        fm["facets"]["variants"] = variants
    if rows is not None:
        fm["rows"][VIEW] = rows
    if registry is not None:
        fm["rows"]["registry"] = [registry]
    return fm


# ------------------------------------------------------------------------------------------------ the grammar
@pytest.mark.parametrize("code", ["CVRP", "OVRP", "VRPTW", "OVRPBLTW", "VRPMBL", "MDOVRPMBLTW", "ACVRP", "ACVRPTW"])
def test_grammar_accepts(code):
    assert bv.VARIANT_CODE.fullmatch(code)


@pytest.mark.parametrize("code", ["VRPTWL", "OMDVRP", "CVRPB C", "TSP", "HCVRP", "SDVRP", "VRPBMB"])
def test_grammar_rejects(code):
    assert not bv.VARIANT_CODE.fullmatch(code)


def test_c_is_optional():
    assert bv.variant_key("ACVRPTW") == bv.variant_key("AVRPTW")
    assert not bv.is_variant("CVRP") and bv.is_variant("ACVRP") and not bv.has_attributes("ACVRP")
    assert bv.variant_attributes("MDOVRPMBLTW") == ["MD", "O", "MB", "L", "TW"]


@pytest.fixture
def pages(monkeypatch):
    """The variant pages that exist, whatever the wiki holds today."""
    existing = {"cvrp", "mtvrp"}
    monkeypatch.setattr(bv, "find_problem", lambda name: PAGE if name in existing else None)
    return existing


@pytest.mark.parametrize("code, page", [("VRPTW", "vrptw"), ("ACVRPTW", "vrptw"), ("CVRPB", "vrpb"), ("OVRP", "ovrp")])
def test_variant_page_drops_asymmetry_and_capacity(code, page):
    assert bv.variant_page(code) == page


# ------------------------------------------------------------------------------------------------ the facet
def test_valid_paper_passes():
    bv.check_variants(PATH, paper(["CVRP", "OVRP", "VRPTW"], rows=[row("OVRP"), row("VRPTW"), row("CVRP")]))


@pytest.mark.parametrize(
    "fm, message",
    [
        (paper(["VRPTWL"], rows=[]), "variant grammar"),
        (paper(["ACVRPTW", "AVRPTW"], rows=[row("AVRPTW")]), "twice"),
        (paper(None), "two or more variants"),
        (paper(["OVRP"], rows=[row("OVRP")]), "two or more variants"),
        (paper(["OVRP", "VRPTW"], rows=[row("OVRP")]), "no row in a results-mtvrp"),
        (paper(["CVRP", "OVRP"], rows=[row("OVRP"), row("VRPL")]), "not in facets.variants"),
        (paper(["ACVRP"], problems=["cvrp"], registry=["ACVRP and ACVRPTW on road networks"]), "ACVRPTW"),
    ],
)
def test_invalid_paper_fails(fm, message):
    with pytest.raises(SystemExit, match=message):
        bv.check_variants(PATH, fm)


def test_unlisted_variant_in_rows_fails():
    """The RouteFinder case: the rows name OVRP and VRPTW, but only `cvrp` is registered."""
    fm = paper(None, problems=["cvrp"], registry=["CVRP (the environment also covers VRPTW, OVRP)"])
    with pytest.raises(SystemExit, match=r"\['OVRP', 'VRPTW'\]"):
        bv.check_variants(PATH, fm)


# ------------------------------------------------------------------------------------------------ without `mtvrp`
@pytest.mark.usefixtures("pages")
@pytest.mark.parametrize("code", ["ACVRP", "AVRP", "CVRP"])
def test_asymmetry_or_the_base_problem_stays_under_cvrp(code):
    bv.check_variants(PATH, paper([code], problems=["atsp", "cvrp"], registry=[f"ATSP, {code}"]))


def test_acvrp_named_in_rows_is_listed():
    fm = paper(None, problems=["atsp", "cvrp"], registry=["ATSP, ACVRP"])
    with pytest.raises(SystemExit, match=r"\['ACVRP'\]"):
        bv.check_variants(PATH, fm)


def test_single_task_variant_needs_its_problem_tag(pages):
    pages.add("vrptw")
    with pytest.raises(SystemExit, match="needs problem `vrptw`"):
        bv.check_variants(PATH, paper(["ACVRPTW"], problems=["cvrp"]))
    bv.check_variants(PATH, paper(["ACVRP", "ACVRPTW"], problems=["cvrp", "vrptw"]))


@pytest.mark.usefixtures("pages")
def test_missing_variant_page_is_to_be_proposed():
    with pytest.raises(SystemExit, match="propose the page"):
        bv.check_variants(PATH, paper(["VRPTW"], problems=["vrptw"]))


def test_family_paper_may_report_a_variant_on_its_own_page(pages):
    """A paper with a multi-task model and a single-task result: the tag is decided per result."""
    pages.add("vrptw")
    fm = paper(["CVRP", "OVRP", "VRPTW"], problems=["mtvrp", "vrptw"], rows=[row("CVRP"), row("OVRP")])
    fm["rows"]["results-vrptw-1"] = [{"cells": ["Model, greedy"]}]
    bv.check_variants(PATH, fm)
    del fm["rows"]["results-vrptw-1"]
    with pytest.raises(SystemExit, match="no row in a results-mtvrp"):
        bv.check_variants(PATH, fm)


def test_family_table_needs_the_family_tag(pages):
    pages.add("vrptw")
    fm = paper(["ACVRPTW"], problems=["cvrp", "vrptw"], rows=[row("ACVRPTW")])
    with pytest.raises(SystemExit, match="needs problem `mtvrp`"):
        bv.check_variants(PATH, fm)


def test_acvrp_needs_cvrp_outside_the_family():
    with pytest.raises(SystemExit, match="add problem `cvrp`"):
        bv.check_variants(PATH, paper(["ACVRP"], problems=["atsp"]))
    bv.check_variants(PATH, paper(["ACVRP", "AOVRP"], problems=["mtvrp"], rows=[row("ACVRP"), row("AOVRP")]))


@pytest.mark.usefixtures("pages")
def test_missing_variant_page_without_its_tag_or_inside_the_family():
    with pytest.raises(SystemExit, match="propose the page"):
        bv.check_variants(PATH, paper(["VRPTW"], problems=["cvrp"]))
    with pytest.raises(SystemExit, match="propose the page"):
        bv.check_variants(PATH, paper(["OVRP", "VRPTW"], problems=["mtvrp", "vrptw"], rows=[row("OVRP"), row("VRPTW")]))


def test_names_inside_other_words_are_not_variants():
    fm = paper(None, problems=["cvrp"], registry=["CVRP; code in `rmtvrp/env.py`; HCVRP, SDVRP, MTVRP baselines"])
    bv.check_variants(PATH, fm)


def test_pending_papers_still_have_unlisted_variants():
    """The papers waiting for their paper PR fail without the pending list (the check catches them), and a pending
    entry is dropped once its paper lists its variants."""
    papers = bv.load_papers()
    for key in sorted(bv.VARIANTS_PENDING):
        if key not in papers:
            continue
        unlisted = {bv.variant_key(v) for v in bv.mentioned_variants(papers[key])} - {
            bv.variant_key(v) for v in bv.facet(papers[key], ("variants",))
        }
        if unlisted:
            pending = bv.VARIANTS_PENDING
            try:
                bv.VARIANTS_PENDING = set()
                with pytest.raises(SystemExit, match="does not list them"):
                    bv.check_variants(bv.PAPERS / f"{key}.md", papers[key])
            finally:
                bv.VARIANTS_PENDING = pending
        else:
            assert bv.facet(papers[key], ("variants",)), f"{key} is pending but names no variant: drop it"


# ------------------------------------------------------------------------------------------------ the tables
def test_results_row_needs_variant():
    plain = row("OVRP")
    del plain["variant"]
    with pytest.raises(SystemExit, match="needs `variant"):
        bv.stored_row(VIEW, KEY, 1, plain)
    with pytest.raises(SystemExit, match="only for results-mtvrp"):
        bv.stored_row("results-cvrp-1", KEY, 1, row("OVRP"))


def test_variant_table_groups_rows_by_variant():
    papers = {
        KEY: paper(["CVRP", "OVRP"], rows=[row("CVRP", "A"), row("OVRP", "A"), row("CVRP", "B"), row("OVRP", "B")])
    }
    text, _ = bv.row_view(VIEW, papers, PAGE, HEADER)
    lines = text.splitlines()[2:]
    assert [line.split(" | ")[1:3] for line in lines] == [["CVRP", "A"], ["CVRP", "B"], ["OVRP", "A"], ["OVRP", "B"]]


def test_variant_table_needs_variant_column():
    papers = {KEY: paper(["OVRP"], rows=[row("OVRP")])}
    header = ["| Paper | Method / inference | $n=100$ | Reproduction | Source |", "|---|---|---|---|---|"]
    with pytest.raises(SystemExit, match="needs a `Variant` column"):
        bv.row_view(VIEW, papers, PAGE, header)


def test_coverage_lists_variants_by_attributes():
    papers = {
        "A_One_2020": paper(["VRPTW", "CVRP", "OVRPTW"]),
        "B_Two_2021": paper(["ACVRPTW", "OVRP"]),
        "C_Three_2022": paper(["AVRPTW"]),
    }
    text, cited = bv.variant_coverage(papers, PAGE)
    rows = [line.split(" | ")[0].lstrip("| ") for line in text.splitlines()[2:]]
    assert rows == ["CVRP", "OVRP", "VRPTW", "OVRPTW", "ACVRPTW"]
    assert "C_Three_2022" in text.splitlines()[-1] and "B_Two_2021" in text.splitlines()[-1]
    assert set(cited) == set(papers)


def test_family_page_has_the_tables():
    # the tables come with the first processed paper that reports a variant of the family; a wiki may have none
    if not any(bv.facet(fm, ("variants",)) for fm in bv.load_papers().values()):
        pytest.skip("no processed paper reports a variant of the family")
    text = PAGE.read_text(encoding="utf-8")
    # the results are generated inside the family's `setups-` block (wiki-structure.md 4.10), not in a results view
    for block in ("variant-coverage", f"problem-{bv.VARIANT_FAMILY}", f"setups-{bv.VARIANT_FAMILY}"):
        assert f"<!-- generated:begin {block} -->" in text
