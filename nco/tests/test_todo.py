"""Tests of `build_views.py --todo <key>` (nco/tools/build_views.py `todo`): it lists the rows a paper still needs, and
nothing for a finished paper, whose generated blocks need no rows.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

KEY = "RLOPTW_Gama_2021"


def test_a_finished_paper_has_nothing_to_do(capsys):
    assert bv.todo(KEY, bv.load_papers()) == 0
    assert capsys.readouterr().out.strip() == f"{KEY}: every row view it belongs to has its rows"


def test_a_row_view_the_paper_lacks_is_listed_and_the_status_is_2(capsys):
    papers = bv.load_papers()
    papers[KEY] = copy.deepcopy(papers[KEY])
    lost = next(v for v in papers[KEY]["rows"] if v.startswith("component-"))
    del papers[KEY]["rows"][lost]
    assert bv.todo(KEY, papers) == 2
    out = capsys.readouterr().out
    assert f"rows: {lost}" in out and out.count("\n") == 1  # that view and nothing generated


def test_a_problem_with_no_results_row_is_listed(capsys):
    papers = bv.load_papers()
    papers[KEY] = copy.deepcopy(papers[KEY])
    papers[KEY]["rows"] = {v: r for v, r in papers[KEY]["rows"].items() if not v.startswith("results-optw-")}
    assert bv.todo(KEY, papers) == 2
    assert "rows: results-optw-<n>" in capsys.readouterr().out


def test_an_unknown_paper_is_refused():
    assert bv.todo("No_Such_Paper_2000", bv.load_papers()) == 1


def test_every_row_view_of_the_real_paper_is_listed_when_it_is_lost(capsys):
    """Each stored view of the finished paper, one at a time, comes back as a row the paper still needs, except the
    results views (a per-problem line) and the views the build writes."""
    papers = bv.load_papers()
    for view in [v for v in papers[KEY]["rows"] if not v.startswith("results-")]:
        trial = copy.deepcopy(papers)
        del trial[KEY]["rows"][view]
        assert bv.todo(KEY, trial) == 2, view
        assert f"rows: {view} " in capsys.readouterr().out, view
