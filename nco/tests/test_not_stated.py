"""Tests of `not-stated` (nco/rules/wiki-structure.md 4.3, 4.5): a baseline or role the paper does not state.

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

PAGE = ROOT / "content" / "wiki" / "papers" / "RLOPTW_Gama_2021.md"
ROLES = {
    "embedding": ["linear-projection"],
    "encoder": ["self-attention"],
    "decoder": ["context-node"],
    "decision-head": ["tanh-clipping"],
    "feasibility": ["mask"],
}


def paper(components: dict | None = None, baseline: list | None = None) -> dict:
    facets = {"solver": {"role": ["construct"]}, "components": {**ROLES, **(components or {})}}
    if baseline is not None:
        facets["training"] = {"paradigm": ["rl"], "rl": ["reinforce"], "baseline": baseline}
    return {"facets": facets}


def test_not_stated_stands_for_a_role_and_for_a_baseline():
    bv.check_components(PAGE, paper({"embedding": ["not-stated"]}, ["not-stated"]))


@pytest.mark.parametrize(
    "fm, where",
    [
        (paper({"embedding": ["not-stated", "linear-projection"]}), "components.embedding"),
        (paper(baseline=["shared", "not-stated"]), "training.baseline"),
    ],
)
def test_not_stated_mixed_with_another_value_is_refused(fm: dict, where: str):
    with pytest.raises(SystemExit, match=f"facets.{where} mixes `not-stated`"):
        bv.check_components(PAGE, fm)


def test_a_baseline_not_stated_needs_rl():
    fm = paper(baseline=["not-stated"])
    fm["facets"]["training"]["paradigm"] = ["supervised"]
    with pytest.raises(SystemExit, match="only for a paper that trains with RL"):
        bv.check_components(PAGE, fm)


def test_a_listed_entry_is_checked_the_same_way():
    entry = paper({"embedding": ["not-stated", "linear-projection"]})
    with pytest.raises(SystemExit, match="mixes `not-stated`"):
        bv.check_components(bv.LISTED, entry)


def test_the_block_index_skips_not_stated():
    table = bv.component_blocks({"A_Author_2025": paper({"embedding": ["not-stated"]})}, PAGE)[0]
    assert "not-stated" not in table and "linear-projection" not in table and "self-attention" in table


def test_a_missing_role_is_still_refused():
    fm = paper()
    del fm["facets"]["components"]["embedding"]
    with pytest.raises(SystemExit, match="lacks roles"):
        bv.check_components(PAGE, fm)


def test_not_stated_is_no_block_and_needs_no_page():
    assert "not-stated" in bv.NO_BLOCK_PAGE
