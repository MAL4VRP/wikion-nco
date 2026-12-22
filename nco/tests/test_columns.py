"""Tests of the columns file and the `columns:` of a paper page (nco/tools/columns.py, wiki-structure.md 4.11).

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest
import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())


def module(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "nco" / "tools" / f"{name}.py")
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


col = module("columns")
bv = module("build_views")
ROLES = bv.VOCABULARY["component_roles"]
COLUMNS = col.load_columns(ROLES)
PAGE = "content/wiki/papers/Example_Author_2020.md"  # never read or written; only names the page
YES = {"answer": "yes", "source": "Sec. 3"}
GENERATED = {"by": "claude-code/claude-sonnet-5-5", "at": "2026-12-17T10:00:00+00:00"}


def fm(decoder=("context-node",), **cells) -> dict:
    page = {"facets": {"problems": ["tsp"], "components": {"decoder": list(decoder)}}, "columns": cells}
    return {**page, "columns_generated": GENERATED} if cells else page


@pytest.mark.parametrize(
    "cells",
    [
        {"reencodes": YES},
        {"layers_per_step": {"answer": "2+", "source": "Eq. 4"}},
        {"keys_updated": {"answer": "not stated", "defers_to": "the paper it cites for the decoder"}},
        {"keys_updated": {"answer": "not applicable"}},
        {"reencodes": {**YES, "differs": "the code runs it once", "problems": ["tsp"]}},
        {"reencodes": {"answer": "disputed", "answers": ["yes", "not stated"]}},
    ],
)
def test_good_cells_are_accepted(cells: dict):
    col.check_columns(PAGE, fm(**cells), COLUMNS)


@pytest.mark.parametrize(
    "cells, message",
    [
        ({"reencode": YES}, "unknown column"),
        ({"reencodes": "yes"}, "a cell has"),
        ({"reencodes": {**YES, "unsure": "maybe"}}, "a cell has"),
        ({"reencodes": {"answer": "maybe", "source": "Sec. 3"}}, "is not one of"),
        ({"reencodes": {"answer": "unknown"}}, "is not one of"),
        ({"reencodes": {"answer": True, "source": "Sec. 3"}}, "in quotes"),
        ({"reencodes": {"answer": "no"}}, "needs a `source`"),
        ({"reencodes": {"answer": "disputed"}}, "two different answers"),
        ({"reencodes": {"answer": "disputed", "answers": ["no", "no"]}}, "two different answers"),
        ({"reencodes": {**YES, "answers": ["yes", "no"]}}, "two sides"),
        ({"reencodes": {**YES, "source": " "}}, "non-empty string"),
        ({"reencodes": {**YES, "problems": []}}, "non-empty list"),
        ({"reencodes": {**YES, "problems": ["cvrp"]}}, "not problems or variants"),
    ],
)
def test_bad_cells_are_refused(cells: dict, message: str):
    with pytest.raises(SystemExit, match=message):
        col.check_columns(PAGE, fm(**cells), COLUMNS)


@pytest.mark.parametrize("decoder, cell", [(["n-a"], "reencodes"), (["lstm"], "keys_updated")])
def test_a_cell_needs_the_role_or_block(decoder: list, cell: str):
    with pytest.raises(SystemExit, match="do not have"):
        col.check_columns(PAGE, fm(decoder, **{cell: YES}), COLUMNS)


def test_a_role_that_is_not_a_list_is_refused():
    page = {
        "facets": {"components": {"decoder": "lstm-context-node-x"}},
        "columns": {"keys_updated": YES},
        "columns_generated": GENERATED,
    }
    with pytest.raises(SystemExit, match="is a list"):
        col.check_columns(PAGE, page, COLUMNS)


@pytest.mark.parametrize(
    "page, message",
    [({"columns": ["reencodes"]}, "mapping"), ({**fm(reencodes=YES), "columns_model": 3}, "columns_model")],
)
def test_bad_page_fields_are_refused(page: dict, message: str):
    with pytest.raises(SystemExit, match=message):
        col.check_columns(PAGE, page, COLUMNS)


@pytest.mark.parametrize("text, message", [("- reencodes\n", "mapping"), ("a: 1\na: 2\n", "written twice")])
def test_a_bad_columns_file_is_refused(tmp_path: Path, text: str, message: str):
    path = tmp_path / "columns.yaml"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(SystemExit, match=message):
        col.load_columns(ROLES, path)


def test_columns_model_needs_cells():
    col.check_columns(PAGE, {**fm(reencodes=YES), "columns_model": "POMO (Kwon et al.)"}, COLUMNS)
    with pytest.raises(SystemExit, match="columns_model"):
        col.check_columns(PAGE, {"columns_model": "POMO"}, COLUMNS)


@pytest.mark.parametrize(
    "change, message",
    [
        ({"belongs_to": {"role": "nothing"}}, "unknown role"),
        ({"answers": [True, False]}, "quoted strings"),
        ({"answers": ["yes", "disputed"]}, "leaves out"),
        ({"extra": 1}, "has the fields"),
        ({"belongs_to": {"block": "no-such-block"}}, "unknown block"),
        ({"question": None}, "non-empty string"),
        ({"provisional": "maybe"}, "true or false"),
        ({"answers": ["yes", "yes"]}, "listed twice"),
    ],
)
def test_a_bad_column_is_refused(tmp_path: Path, change: dict, message: str):
    path = tmp_path / "columns.yaml"
    path.write_text(yaml.safe_dump({"reencodes": {**COLUMNS["reencodes"], **change}}), encoding="utf-8")
    with pytest.raises(SystemExit, match=message):
        col.load_columns(ROLES, path)


def test_the_build_refuses_a_made_up_page(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """The check is wired into the loading of paper pages."""
    text = (ROOT / "content" / "wiki" / "papers" / "RLOPTW_Gama_2021.md").read_text(encoding="utf-8")
    monkeypatch.setattr(bv, "ROOT", tmp_path)
    monkeypatch.setattr(bv, "PAPERS", tmp_path)
    page = tmp_path / "Example_Author_2020.md"
    old = re.sub(r"(?m)^generated: .*$", "generated: { by: someone/unknown, at: 2026-12-11T10:00:00+00:00 }", text)
    old = re.sub(r"(?m)^described_in: .*\n", "", old)  # a page from before 4.8: the move-down check does not run
    # the real page may fill cells: take its own `columns*` keys out, so the made-up cell is the only one
    old = re.sub(r"(?m)^columns(?:_generated|_verified)?:.*\n(?:[ \t]+.*\n)*", "", old)
    page.write_text(
        old.replace("\nfacets:\n", "\ncolumns:\n  nothing: {answer: 'yes'}\nfacets:\n", 1), encoding="utf-8"
    )
    with pytest.raises(SystemExit, match="unknown column"):
        bv.load_papers()


def made_up(decoder: str = "context-node", **cells) -> dict:
    page = {"facets": {"components": {"decoder": [decoder]}}}
    return {**page, "columns": cells, "columns_generated": GENERATED} if cells else page


def table(name: str, page: str, papers: dict) -> str:
    return bv.columns_view(name, papers, ROOT / "content" / "wiki" / "components" / page)[0]


def test_the_block_table_of_made_up_papers():
    papers = {
        "Later_Author_2021": {
            **made_up(
                keys_updated={"answer": "disputed", "answers": ["yes", "no"]},
                first_node_in_query={"answer": "yes", "source": "Sec. 1", "problems": ["tsp"], "differs": "a | b"},
                graph_summary_in_query={"answer": "not stated", "defers_to": "Other_Author_2000"},
            ),
            "columns_model": "ExampleNet",
        },
        "Early_Author_2020": made_up(),
        "Elsewhere_Author_2019": made_up("lstm"),
    }
    lines = table("columns-block-context-node", "blocks/context-node.md", papers).split("\n")
    assert lines[:4] == [
        "| Paper | `graph_summary_in_query` | `first_node_in_query` | `skip_or_ff_before_score` | `keys_updated` |",
        "|---|---|---|---|---|",
        "| [`Early_Author_2020`](../../papers/Early_Author_2020.md) | unknown | unknown | unknown | unknown |",
        "| [`Later_Author_2021`](../../papers/Later_Author_2021.md) (cells describe ExampleNet) "
        "| not stated | yes for `tsp` (code differs: a \\| b) | unknown | disputed: yes or no |",
    ]
    assert lines[4] == "" and lines[5].startswith("- `graph_summary_in_query` (provisional): ")


def test_a_table_with_no_paper_still_renders():
    assert "| no paper with a page yet |" in table("columns-role-decoder", "roles/decoder.md", {})


@pytest.mark.parametrize(
    "name, page, message",
    [
        ("columns-role-encoder", "roles/encoder.md", "no column"),
        ("columns-role-decoder", "roles/encoder.md", "belongs on the page"),
    ],
)
def test_a_block_in_the_wrong_place_is_refused(name: str, page: str, message: str):
    with pytest.raises(SystemExit, match=message):
        table(name, page, {})


def test_a_page_without_its_block_is_refused(tmp_path: Path):
    bv.check_column_blocks()  # the repository's own pages
    with pytest.raises(SystemExit, match="no `columns-role-decoder` block"):
        bv.check_column_blocks(tmp_path)


@pytest.mark.parametrize("model", ["A|B", "Net [^x]", "<b>Net</b>"])
def test_a_model_name_that_would_break_the_table_is_refused(model: str):
    with pytest.raises(SystemExit, match="plain name"):
        col.check_columns(PAGE, {**fm(reencodes=YES), "columns_model": model}, COLUMNS)


def test_a_paper_that_leaves_the_block_leaves_nothing_behind():
    page = ROOT / "content" / "wiki" / "components" / "blocks" / "context-node.md"  # read only
    name = "columns-block-context-node"
    empty = f"---\ntype: block\n---\n\n<!-- generated:begin {name} -->\n<!-- generated:end {name} -->\n"
    before = bv.render_blocks(page, empty, {})
    filled = bv.render_blocks(page, before, {"Early_Author_2020": made_up()})
    assert "Early_Author_2020" in filled and "[^" not in filled
    assert bv.render_blocks(page, filled, {"Early_Author_2020": made_up()}) == filled
    assert bv.render_blocks(page, filled, {}) == before
