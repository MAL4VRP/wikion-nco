"""Tests of the training and environment summaries of nco/tools/build_views.py.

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

PATH = ROOT / "content" / "wiki" / "papers" / "Example_Author_2020.md"


def train(**change):
    e = {
        "problems": ["tsp"],
        "origin": "paper",
        "optimizer": "adam",
        "learning_rate": 1e-4,
        "batch_size": 64,
        "epochs": 100,
        "instances_per_epoch": 10000,
        "source": "Sec. 5",
    }
    e.update(change)
    return {k: v for k, v in e.items() if v is not None}


def env(**change):
    e = {
        "problems": ["tsp"],
        "distribution": "uniform-unit-square",
        "sampling": "on-the-fly",
        "train_sizes": [20, 50],
        "test_sizes": [20, 50],
        "source": "Sec. 5",
    }
    e.update(change)
    return {k: v for k, v in e.items() if v is not None}


def paper(t=None, e=None, scope="neuro-co", problems=("tsp",), dist=("uniform-unit-square",), samp=("on-the-fly",)):
    fm = {
        "facets": {
            "scope": scope,
            "problems": list(problems),
            "environment": {"distribution": list(dist), "sampling": list(samp)},
        }
    }
    if t is not None:
        fm["training_summary"] = t
    if e is not None:
        fm["environment_summary"] = e
    return fm


@pytest.mark.parametrize(
    "fm",
    [
        paper([train()], [env()]),
        paper(
            [train(sizes=[20], model="POMO", steps=5000, note="x"), train(origin="code", learning_rate="not-stated")],
            [env(train_sizes={"min": 40, "max": 100}, test_sizes="not-stated", capacity={20: 30})],
        ),
        paper(
            [train(problems=["fjsp"])],
            [
                env(
                    problems=["fjsp"],
                    train_sizes=["10×5"],
                    test_sizes=["10×5"],
                    distribution="other-generator",
                    capacity="U(20, 41)",
                )
            ],
            problems=("fjsp",),
            dist=("other-generator",),
        ),
        paper(
            [train()],
            [env(distribution=["uniform-unit-square", "clustered"])],
            dist=("uniform-unit-square", "clustered"),
        ),
        paper([train()], [env(), env(problems=["tsp"], distribution="not-stated")]),
    ],
)
def test_summaries_accepted(fm):
    bv.check_summaries(PATH, fm)


def test_summaries_optional_on_background_pages():
    bv.check_summaries(PATH, paper(scope="background"))


@pytest.mark.parametrize(
    "fm, message",
    [
        (paper(None, [env()]), "`training_summary`: missing on a scope: neuro-co page"),
        (paper([train()], None), "`environment_summary`: missing"),
        (paper([], [env()]), "a non-empty list"),
        (paper([train(source=None)], [env()]), "missing ['source']"),
        (paper([train(lr=1e-3)], [env()]), "unknown keys ['lr']"),
        (paper([train(problems=["cvrp"])], [env()]), "a list of the page's problems"),
        (paper([train(origin="repo")], [env()]), "origin: paper | code"),
        (paper([train(optimizer="adamw")], [env()]), "optimizer: one of"),
        (paper([train(learning_rate=-1.0)], [env()]), "learning_rate: a positive number"),
        (paper([train(batch_size=64.5)], [env()]), "batch_size: a positive integer"),
        (paper([train(epochs="many")], [env()]), "epochs: a positive integer"),
        (paper([train(sizes="not-stated")], [env()]), "sizes: the sizes this entry applies to"),
        (paper([train(source="not-stated")], [env()]), "source: where the values come from"),
        (paper([train()], [env(distribution="uniform")]), "distribution: one or a list of"),
        (paper([train()], [env(sampling="online")]), "sampling: one or a list of"),
        (paper([train()], [env(train_sizes={"min": 100, "max": 40})]), "train_sizes: a list of sizes"),
        (paper([train()], [env(test_sizes=[])]), "test_sizes: a list of sizes"),
        (paper([train()], [env(capacity={20: -1})]), "capacity:"),
        (paper([train()], [env()], problems=("tsp", "cvrp")), "no entry for ['cvrp']"),
        (paper([train()], [env()], dist=("clustered",)), "facets.environment.distribution"),
        (paper([train()], [env()], samp=("fixed-dataset",)), "facets.environment.sampling"),
    ],
)
def test_summaries_refused(fm, message):
    with pytest.raises(SystemExit, match=re.escape(message)):
        bv.check_summaries(PATH, fm)


@pytest.mark.parametrize(
    "value, text",
    [(1e-4, "$10^{-4}$"), (3e-4, "$3\\times10^{-4}$"), (1024, "1,024"), (12.5, "12.5"), ("not-stated", "not stated")],
)
def test_number_format(value, text):
    assert bv.fmt_number(value) == text


def test_tables_render_one_row_per_entry():
    papers = {"Example_Author_2020": paper([train(), train(sizes=[50], origin="code")], [env()])}
    page = ROOT / "content" / "wiki" / "training-inference" / "training-schemes.md"
    markdown, keys = bv.training_budget(papers, page)
    rows = markdown.splitlines()[2:]
    assert keys == ["Example_Author_2020"] and len(rows) == 2 and "TSP (50)" in rows[1] and "| code |" in rows[1]
    assert all(bv.count_cells(r) == 8 for r in rows)
    markdown, _ = bv.environment_sizes(papers, page)
    assert "`uniform-unit-square`" in markdown and "20 / 50" in markdown


def test_every_neuro_co_paper_has_valid_summaries():
    papers = bv.load_papers()  # runs check_summaries on every page
    neuro = [k for k, fm in papers.items() if "neuro-co" in bv.facet(fm, ("scope",))]
    assert neuro and all(papers[k].get("training_summary") and papers[k].get("environment_summary") for k in neuro)
    assert not any("instances" in (fm["facets"].get("environment") or {}) for fm in papers.values()), (
        "the `instances` facet was split into `sampling` and `distribution`"
    )
