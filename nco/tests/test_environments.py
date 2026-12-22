"""Tests of the required `environments` list of a benchmark page (nco/tools/build_views.py, `benchmark_environments`).

A library covers problems the wiki may not have a page for. Their names, and other spellings of any problem, are listed
in nco/vocabulary.yaml, so that one problem is not written two ways; a name outside the list is refused.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

PAGE = ROOT / "content" / "wiki" / "benchmarks" / "Example_Author_2020.md"  # never read or written
NAMES = {"pdp": {"name": "pickup and delivery problem", "aliases": ["pickup-delivery"]}}
ALIASES = {"cvrp": ["capacitated-vrp"], "op": ["orienteering"]}


@pytest.fixture(autouse=True)
def _lists(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bv, "PROBLEM_NAMES", NAMES)
    monkeypatch.setattr(bv, "PROBLEM_ALIASES", ALIASES)


def resolve(fm: dict, path: Path = PAGE) -> list[tuple]:
    entries = bv.benchmark_environments(path, fm, bv.environment_aliases())
    return [(e["name"], e["page"] and Path(e["page"]).stem) for e in entries]


@pytest.mark.parametrize(
    "written, name, page",
    [
        ("cvrp", "cvrp", "cvrp"),
        ("CVRP", "CVRP", "cvrp"),
        ("VRP", "VRP", "cvrp"),
        ("ACVRP", "ACVRP", "cvrp"),
        ("VRPTW", "VRPTW", "vrptw"),
        ("ACVRPTW", "ACVRPTW", "vrptw"),
        ("OVRP", "OVRP", "mtvrp"),  # a variant without a page of its own
        ("op", "op", "prize-collecting"),
        ("pdp", "pdp", None),
        ("pickup-delivery", "pdp", None),
        ("capacitated-vrp", "cvrp", "cvrp"),
        ("orienteering", "op", "prize-collecting"),
    ],
)
def test_entry_gives_its_canonical_name_and_page(written: str, name: str, page: str | None):
    assert resolve({"environments": [written]}) == [(name, page)]


@pytest.mark.parametrize(
    "written",
    ["PDP", "Cvrp", "ovrp", "pickup", "index", "taxonomy", "prize-collecting", "problem/cvrp", "cvrp ", "../cvrp"],
)
def test_unlisted_spelling_is_refused(written: str):
    with pytest.raises(SystemExit, match="List it there"):
        resolve({"environments": [written]})


@pytest.mark.parametrize(
    "fm, message",
    [
        ({"environments": "cvrp"}, "must be a list"),
        ({"environments": None}, "must be a list"),
        ({"environments": [1]}, "must be a list"),
        ({}, "a benchmark page has `environments`"),
        ({"title": "x"}, "a benchmark page has `environments`"),
        ({"environments": ["cvrp", "capacitated-vrp"]}, "twice"),
        ({"environments": ["cvrp", "CVRP"]}, "twice"),
        ({"environments": ["VRPTW", "CVRPTW"]}, "twice"),
        ({"environments": ["pdp", "pickup-delivery"]}, "twice"),
        ({"environment": ["cvrp"]}, "`environments`"),
        ({"Environments": ["cvrp"]}, "`environments`"),
    ],
)
def test_bad_values_are_refused(fm: dict, message: str):
    with pytest.raises(SystemExit, match=message):
        resolve(fm)


@pytest.mark.parametrize(
    "names, aliases, message",
    [
        ({"cvrp": {"name": "x"}}, {}, "has a problem page now"),
        ({"pdp": {}}, {}, "needs a `name:`"),
        ({}, {"pdp": ["pickup"]}, "not the tag of a problem page"),
        (NAMES, {"cvrp": ["pdp"]}, "listed twice"),
        (NAMES, {"cvrp": ["pickup-delivery"]}, "listed twice"),
        ({}, {"cvrp": ["tsp"]}, "a problem tag, a variant code"),
        ({}, {"cvrp": ["ovrp"]}, "a problem tag, a variant code"),
        ({}, {"cvrp": ["Capacitated VRP"]}, "lowercase"),
        ({}, {"op": ["prize-collecting"]}, "name of a page"),
        ({"index": {"name": "x"}}, {}, "name of a page"),
        (["mtsp"], {}, "must be a mapping"),
        ("mtsp", {}, "must be a mapping"),
        ({1: {"name": "x"}}, {}, "must be a mapping"),
        ({}, ["cvrp"], "must be a mapping"),
        ({}, {"cvrp": "multi"}, "must be a list"),
        ({}, {"cvrp": {"multi": 1}}, "must be a list"),
        ({"pdp": {"name": "x", "aliases": "multi"}}, {}, "must be a list"),
        ({"pdp": {"name": "x", "alias": ["multi"]}}, {}, "needs a `name:`"),
        ({"pdp": {"name": 3}}, {}, "needs a `name:`"),
    ],
)
def test_bad_lists_are_refused(names: dict, aliases: dict, message: str, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(bv, "PROBLEM_NAMES", names)
    monkeypatch.setattr(bv, "PROBLEM_ALIASES", aliases)
    with pytest.raises(SystemExit, match=message):
        bv.environment_aliases()


def test_empty_lists_are_accepted(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(bv, "PROBLEM_NAMES", None)
    monkeypatch.setattr(bv, "PROBLEM_ALIASES", {"cvrp": None})
    assert bv.environment_aliases() == {}


def test_listed_name_links_once_the_page_exists(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(bv, "ROOT", tmp_path)
    monkeypatch.setattr(bv, "WIKI", tmp_path)
    monkeypatch.setattr(bv, "PROBLEM_ALIASES", {})
    path, fm = tmp_path / "Example_Author_2020.md", {"environments": ["pickup-delivery"]}
    assert resolve(fm, path) == [("pdp", None)]
    (tmp_path / "problems" / "routing").mkdir(parents=True)
    (tmp_path / "problems" / "routing" / "pdp.md").write_text("# PDP\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="has a problem page now"):
        bv.environment_aliases()
    monkeypatch.setattr(bv, "PROBLEM_NAMES", {})
    monkeypatch.setattr(bv, "PROBLEM_ALIASES", {"pdp": ["pickup-delivery"]})
    assert resolve(fm, path) == [("pdp", "pdp")]  # the benchmark page was not edited


def test_the_committed_lists_are_valid(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.undo()
    bv.environment_aliases()


def test_no_environments_is_an_empty_list():
    assert resolve({"environments": []}) == []


def test_registry_exports_name_and_page(monkeypatch: pytest.MonkeyPatch):
    real = bv.parse_frontmatter
    monkeypatch.setattr(
        bv,
        "parse_frontmatter",
        lambda text, path: (
            {**real(text, path), "environments": ["cvrp", "pickup-delivery"]}
            if path.parent.name == "benchmarks"
            else real(text, path)
        ),
    )
    entries = json.loads(bv.registry_json({}, {}))["papers"]
    entry = next(e for e in entries if e["status"] == "processed-benchmark")
    assert entry["environments"] == [
        {"name": "cvrp", "page": "content/wiki/problems/routing/cvrp.md"},
        {"name": "pdp", "page": None},
    ]
