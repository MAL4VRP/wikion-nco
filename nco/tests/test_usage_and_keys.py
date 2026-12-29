"""Tests of the optional `analysis_usage` (core/rules/wiki-structure.md 4.3b) and of `build_views.py --keys`.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

PAGE = ROOT / "content" / "wiki" / "papers" / "RLOPTW_Gama_2021.md"
ENTRY = {"by": "tool/model", "stage": "analysis", "source": "not reported"}


def test_a_page_with_no_usage_passes_and_the_registry_says_not_recorded():
    for fm in ({}, {"analysis_usage": None}, {"analysis_usage": []}):
        bv.check_usage(PAGE, fm)
        assert bv.usage_summary(fm) == "not recorded"


def test_an_entry_that_exists_is_still_checked():
    bv.check_usage(PAGE, {"analysis_usage": [ENTRY, {**ENTRY, "source": "not shared"}]})
    bv.check_usage(PAGE, {"analysis_usage": [{**ENTRY, "total_tokens": 10}]})
    for bad, message in [
        ([{**ENTRY, "source": ""}], "lacks `source`"),
        ([{k: v for k, v in ENTRY.items() if k != "by"}], "lacks `by`"),
        ([{**ENTRY, "stage": "thinking"}], "is not one of"),
        ([{**ENTRY, "total_tokens": "10"}], "must be an integer"),
        ([{**ENTRY, "total_tokens": True}], "must be an integer"),
        ([{**ENTRY, "input_tokens": -5}], "not negative"),
        ([{**ENTRY, "stage": ["x"]}], "is not one of"),
        ([{**ENTRY, "note": "x"}], "keys that 4.3b does not name"),
        ({}, "is a list"),
        ("", "is a list"),
        (0, "is a list"),
        (["x"], "is a mapping"),
        ({"by": "x"}, "is a list"),
    ]:
        with pytest.raises(SystemExit, match=message):
            bv.check_usage(PAGE, {"analysis_usage": bad})


def test_a_comma_in_an_unquoted_source_is_refused_and_a_quoted_one_passes():
    """In a `{...}` entry a comma ends the value: the rest of the text becomes keys with no value."""
    text = "not recorded before 2026-11-15 (the whole processing, i.e. analysis, integration and code)"
    unquoted = yaml.safe_load("[{by: a/b, stage: analysis, source: " + text + "}]")
    with pytest.raises(SystemExit, match="keys that 4.3b does not name"):
        bv.check_usage(PAGE, {"analysis_usage": unquoted})
    quoted = yaml.safe_load('[{by: a/b, stage: analysis, source: "' + text + '"}]')
    assert quoted[0]["source"] == text
    bv.check_usage(PAGE, {"analysis_usage": quoted})


def test_numbers_are_summed_and_a_pass_without_numbers_is_said():
    fm = {"analysis_usage": [{**ENTRY, "total_tokens": 100}, ENTRY]}
    assert bv.usage_summary(fm) == "100 (1 pass not recorded)"


def test_the_real_paper_page_passes_without_its_usage_list():
    papers = bv.load_papers()
    fm = {k: v for k, v in papers["RLOPTW_Gama_2021"].items() if k != "analysis_usage"}
    bv.check_usage(PAGE, fm)


def test_keys_lists_key_status_and_ids_only():
    registry = [
        {"key": "A_One_2020", "status": "processed", "ids": {"arxiv": ["2001.00001"]}, "rows": {"x": [[1]]}},
        {"key": "E_Five_2023", "status": "processed-benchmark", "ids": {"doi": ["10.1000/b"]}, "title": "T"},
        {"key": "C_Three_2019", "status": "listed-benchmark", "ids": {"arxiv": ["1901.00003"]}},
    ]
    listed = {"B_Two_2021": {"source": "https://doi.org/10.1000/xyz", "facets": {"problems": ["tsp"]}}}
    backlog = [{"key": "D_Four_2022"}, {"key": "B_Two_2021"}, {"key": "A_One_2020"}]
    # `registry_json` also holds the backlog rows, with the status of their cell and no ids: they never win
    registry += [{"key": r["key"], "status": "in analysis", "where": "content/meta/backlog.md"} for r in backlog]
    lines = bv.keys_listing(registry, listed, backlog)
    assert lines == [
        "C_Three_2019\tlisted-benchmark\tarxiv:1901.00003",
        "A_One_2020\tprocessed\tarxiv:2001.00001",
        "B_Two_2021\tlisted\tdoi:10.1000/xyz",
        "D_Four_2022\tbacklog",
        "E_Five_2023\tprocessed-benchmark\tdoi:10.1000/b",
    ]  # the most advanced status wins; no title, rows or facets


def test_the_command_prints_the_real_keys_reviews_and_benchmarks_included(capsys, monkeypatch):
    monkeypatch.setattr("sys.argv", ["build_views.py", "--keys"])
    assert bv.main() == 0
    out = capsys.readouterr().out.splitlines()
    status = {line.split("\t")[0]: line.split("\t")[1] for line in out}
    assert status["RLOPTW_Gama_2021"] == "processed"
    assert status["MAEnvs4VRP_Gama_2026"] == "processed-benchmark"
    assert "listed" in status.values() and all(len(line) < 120 for line in out)


def test_keys_is_used_alone(monkeypatch, capsys):
    for other in ("--check", "--assemble", "--todo=X_Y_2000", "--trust-report", "--shell-vocabulary"):
        monkeypatch.setattr("sys.argv", ["build_views.py", "--keys", other])
        with pytest.raises(SystemExit) as stopped:
            bv.main()
        assert stopped.value.code == 2
    capsys.readouterr()
