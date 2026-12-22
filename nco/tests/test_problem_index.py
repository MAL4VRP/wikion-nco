"""The generated list of processed papers per problem page on content/wiki/problems/index.md.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

PAGE = ROOT / "content" / "wiki" / "problems" / "index.md"


def paper(*problems):
    return {"facets": {"problems": list(problems)}}


def rows(papers):
    markdown, cited = bv.VIEWS["papers-by-problem"](papers, PAGE)
    table = dict(line.strip("| ").split(" | ", 1) for line in markdown.split("\n")[2:])
    return table, cited


def test_each_paper_is_listed_on_the_pages_of_its_problems_only():
    table, cited = rows({"B_Author_2021": paper("cvrp", "vrptw"), "A_Author_2020": paper("cvrp")})
    cvrp = table["[cvrp.md](routing/cvrp.md)"]
    assert cvrp.index("A_Author_2020") < cvrp.index("B_Author_2021")
    assert "B_Author_2021" in table["[vrptw.md](routing/vrptw.md)"]
    assert table["[tsp.md](routing/tsp.md)"] == "none yet"
    assert set(cited) == {"A_Author_2020", "B_Author_2021"}


def test_tags_that_share_a_page_list_a_paper_once():
    table, _ = rows({"A_Author_2020": paper("op", "pctsp")})
    assert table["[prize-collecting.md](routing/prize-collecting.md)"].count("[`A_Author_2020`]") == 1


def test_every_problem_page_has_a_row():
    table, _ = rows({})
    pages = [p for p in (ROOT / "content" / "wiki" / "problems").glob("*/*.md") if p.stem not in ("index", "taxonomy")]
    assert len(table) == len(pages)
