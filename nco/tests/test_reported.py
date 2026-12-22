"""Structured `reported` values on results rows: validation, rendering, the gap check and the ranking.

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

COLS = ("$n=20$", "$n=50$", "$n=100$")


def rep(values=None, **change):
    r = {
        "metric": "length",
        "reference": {"to": "Concorde"},
        "decimals": {"value": 2, "gap": 2},
        "values": values
        if values is not None
        else {
            "$n=20$": {"value": 3.85, "gap": 0.34},
            "$n=50$": {"value": 5.80, "gap": 1.76},
            "$n=100$": {"value": 8.12, "gap": 4.53},
        },
    }
    r.update(change)
    return {k: v for k, v in r.items() if v is not None}


def cells(r):
    bv.check_reported("x", r)
    return [bv.reported_text(r, c) for c in r["values"]]


# ------------------------------------------------------------------------------------------------ rendering
def test_length_and_gap():
    assert cells(rep()) == ["3.85 (0.34%)", "5.80 (1.76%)", "8.12 (4.53%)"]


def test_gap_only_not_reported_and_computed():
    r = rep(
        {
            "$n=10$": None,
            "$n=20$": {"gap": 0.16},
            "$n=50$": {"value": 3.97, "gap": 3.39, "computed": True},
            "$n=100$": {"gap": -0.146, "decimals": {"gap": 3}},
        }
    )
    assert cells(r) == ["—", "0.16%", "3.97 (3.39%, computed)", "-0.146%"]


def test_value_only_with_unit_note_and_lists():
    r = rep(
        {
            "Cost": {"value": 601.03},
            "Runtime": {"value": 0.2, "metric": "time-s"},
            "Ising": {"value": 1.0223, "note": "MaxcutApprox 1.2825", "decimals": {"value": 4}},
            "BA": {"value": [1.015, 1.0181], "note": "vs. Concorde", "decimals": {"value": 4}},
            "XL": {"gap": [2.39, 3.6], "labels": ["EUC", "TMAT"]},
        }
    )
    assert cells(r) == [
        "601.03",
        "0.20 s",
        "1.0223 (MaxcutApprox 1.2825)",
        "1.0150 / 1.0181 (vs. Concorde)",
        "2.39% EUC; 3.60% TMAT",
    ]


# ------------------------------------------------------------------------------------------------ validation
@pytest.mark.parametrize(
    "r, message",
    [
        (rep(metric="tour"), ".metric: one of"),
        (rep(metric=None), "a mapping with `metric` and `values`"),
        (rep(objective="lower"), ".objective: min or max"),
        (rep(decimals={"value": 9}), ".decimals: {value: 0-6, gap: 0-6}"),
        (rep(reference=None), "a gap needs `reference`"),
        (rep(reference={"source": "Table 1"}), ".reference: {to, source?, values?"),
        (rep(reference={"to": "Concorde", "values": {"$n=500$": 1.0}}), "are not keys of `values`"),
        (rep({"$n=20$": {"value": "3.85"}}), ".value: a number or a non-empty list of numbers"),
        (rep({"$n=20$": {"note": "x"}}), "a mapping with `value` and/or `gap`"),
        (rep({"$n=20$": {"value": 1.0, "computed": True}}), ".computed: only with a gap"),
        (rep({"$n=20$": {"value": [1.0, 2.0], "gap": 1.0}}), "both numbers or both lists of the same length"),
        (rep({"$n=20$": {"gap": [1.0, 2.0], "labels": ["a"]}}), ".labels: one label per listed number"),
        (rep({"$n=20$": {"gap": 1.0, "labels": ["a"]}}), ".labels: only with listed numbers"),
        (rep({}), "a mapping from each value column"),
    ],
)
def test_refused(r, message):
    with pytest.raises(SystemExit, match=re.escape(message)):
        bv.check_reported("x", r)


# ------------------------------------------------------------------------------------------------ gap check
def rows(*reps):
    return [{"reported": r} for r in reps]


def test_consistent_rows_pass():
    """AM Table 1: greedy and sampling imply the same Concorde lengths, which match the stated ones."""
    sampling = rep(
        {
            "$n=20$": {"value": 3.84, "gap": 0.08},
            "$n=50$": {"value": 5.73, "gap": 0.52},
            "$n=100$": {"value": 7.94, "gap": 2.26},
        }
    )
    stated = {"to": "Concorde", "values": dict(zip(COLS, (3.84, 5.70, 7.76), strict=True))}
    bv.check_reported_gaps(
        "results-tsp-1", "AM_Kool_2019", rows(rep(reference=stated), {**sampling, "reference": stated})
    )


def test_mistyped_gap_is_refused():
    typo = rep(
        {
            "$n=20$": {"value": 3.84, "gap": 0.08},
            "$n=50$": {"value": 5.73, "gap": 0.52},
            "$n=100$": {"value": 7.94, "gap": 2.62},
        }
    )  # 2.26 typed as 2.62
    with pytest.raises(SystemExit, match=re.escape("column '$n=100$': the rows' values and gaps imply different")):
        bv.check_reported_gaps("results-tsp-1", "AM_Kool_2019", rows(rep(), typo))


def test_gap_against_stated_reference():
    r = rep(reference={"to": "Concorde", "values": {"$n=100$": 7.90}})
    with pytest.raises(SystemExit, match=re.escape("`reference.values` says 7.9")):
        bv.check_reported_gaps("results-tsp-1", "AM_Kool_2019", rows(r))


def test_maximized_objective():
    """OP prizes: gap = 1 - value/best, so 31.62 at 4.75% implies a best of about 33.19."""
    r = rep(
        {"$n=100$": {"value": 31.62, "gap": 4.75}},
        objective="max",
        metric="prize",
        reference={"to": "best", "values": {"$n=100$": 33.19}},
    )
    bv.check_reported_gaps("results-prize-collecting-1", "AM_Kool_2019", rows(r))
    with pytest.raises(SystemExit, match="mistyped"):
        bv.check_reported_gaps("results-prize-collecting-1", "AM_Kool_2019", rows({**r, "objective": "min"}))


def test_different_references_and_per_instance_gaps_are_not_compared():
    other = rep({"$n=100$": {"value": 7.94, "gap": 2.62}}, reference={"to": "LKH3"})
    bv.check_reported_gaps("results-tsp-1", "X_Y_2020", rows(rep(), other))
    mean = rep({"$n=100$": {"value": 7.94, "gap": 2.62}}, reference={"to": "Concorde", "per_instance": True})
    bv.check_reported_gaps("results-tsp-1", "X_Y_2020", rows(rep(), mean))


def test_rows_of_different_variants_are_not_compared():
    """A variant table: each variant has its own HGS reference (RADAR Table 8, ACVRP 2.197 and AOVRP 1.587)."""
    acvrp = rep({"$n=100$": {"value": 2.222, "gap": 1.14}}, reference={"to": "HGS"}, decimals={"value": 3, "gap": 2})
    aovrp = rep({"$n=100$": {"value": 1.618, "gap": 1.95}}, reference={"to": "HGS"}, decimals={"value": 3, "gap": 2})
    with pytest.raises(SystemExit, match="imply different"):
        bv.check_reported_gaps("results-mtvrp-2", "X_Y_2020", rows(acvrp, aovrp))
    variant_rows = [{"variant": "ACVRP", "reported": acvrp}, {"variant": "AOVRP", "reported": aovrp}]
    bv.check_reported_gaps("results-mtvrp-2", "X_Y_2020", variant_rows)


def test_as_printed_gap_is_kept_and_marked():
    """RADAR Table 8, AVRPBL: RF-NN 2.351 at 2.76% against HGS 2.286 (2.84%); the paper's numbers disagree."""
    printed = {"value": 2.351, "gap": 2.76}
    r = rep(
        {"$n=100$": printed}, reference={"to": "HGS", "values": {"$n=100$": 2.286}}, decimals={"value": 3, "gap": 2}
    )
    with pytest.raises(SystemExit, match="mistyped"):
        bv.check_reported_gaps("results-mtvrp-2", "X_Y_2020", rows(r))
    r["values"]["$n=100$"] = {**printed, "as_printed": True}
    bv.check_reported("x", r)
    bv.check_reported_gaps("results-mtvrp-2", "X_Y_2020", rows(r))
    assert bv.reported_text(r, "$n=100$") == "2.351 (2.76%, as printed)"
    with pytest.raises(SystemExit, match=re.escape(".as_printed: only with")):
        bv.check_reported("x", rep({"$n=20$": {"value": 3.85, "as_printed": True}}))


def test_rounding_is_tolerated():
    """3.85 (0.34%) and 3.84 (0.08%) imply 3.837 and 3.837 only within the shown digits."""
    lo, hi = bv.implied_reference(3.85, 0.34, 2, 2, "min")
    assert lo < 3.84 < hi


# ------------------------------------------------------------------------------------------------ ranking
def test_ranking_reads_values_not_gaps():
    """A gap-only cell has no value: a `value` ranking skips it (the old text parsing read 0.08% as a length)."""
    r = rep({"$n=20$": {"gap": 0.08}, "$n=50$": None, "$n=100$": {"value": [7.9, 8.0], "gap": [1.0, 2.0]}})
    assert bv.reported_number(r, "$n=20$", "value") is None
    assert bv.reported_number(r, "$n=20$", "gap") == 0.08
    assert bv.reported_number(r, "$n=50$", "gap") is None
    assert bv.reported_number(r, "$n=100$", "value") == 7.9


def test_real_results_rows_are_structured():
    """Every results row of the wiki has a valid `reported` whose gaps are consistent (load_papers checks them), and
    none is dropped on loading: the pages write as many `reported` as are loaded."""
    papers = bv.load_papers()
    reps = [
        r["reported"]
        for fm in papers.values()
        for v, rs in (fm.get("rows") or {}).items()
        if v.startswith("results-")
        for r in rs
    ]
    written = sum(
        len(re.findall(r"\breported:", bv.split_frontmatter(p.read_text(encoding="utf-8"))[0]))
        for p in bv.PAPERS.glob("*_*.md")
    )
    assert reps and len(reps) == written and all(r["values"] for r in reps)
