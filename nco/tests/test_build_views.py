"""Tests of nco/tools/build_views.py: a paper's `rows:` entry must render as many cells as its table header,
the training and environment views store their rows by field name, `artifacts:` is valid,
every results row carries a valid `reproduction` and `reported` (more in
test_reported.py), and every stored view has a table.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import datetime
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

PAGE = (
    ROOT / "content" / "wiki" / "training-inference" / "example.md"
)  # never read or written; only fixes the link base
HEADER = ["| Paper | Algorithm | Source |", "|---|---|---|"]


def papers(*rows):
    return {"Example_Author_2020": {"rows": {"example-view": [list(r) for r in rows]}}}


@pytest.mark.parametrize(
    "line, cells",
    [
        ("| a | b | c |", 3),
        ("| a | $[4,\\lvert V\\rvert]$ | c |", 3),
        ("| a | x \\| y | c |", 3),  # an escaped pipe stays inside its cell
        ("| a | $[4,|V|]$ | c |", 5),  # a bare pipe in math splits the cell
        ("|---|---|", 2),
    ],
)
def test_count_cells(line, cells):
    assert bv.count_cells(line) == cells


def test_row_with_matching_cells_renders():
    markdown, keys = bv.row_view("example-view", papers(["REINFORCE", "Sec. 3 [^Example_Author_2020]"]), PAGE, HEADER)
    assert keys == ["Example_Author_2020"]
    assert all(bv.count_cells(line) == 3 for line in markdown.splitlines())


@pytest.mark.parametrize(
    "row",
    [
        ["REINFORCE"],  # a missing cell
        ["dot-product-pointer", "REINFORCE", "Sec. 3"],  # an extra cell (e.g. a duplicated derived column)
        ["REINFORCE (Sec. 4.3.2", "Eq. 6)", "Sec. 4"],  # an unquoted YAML cell split at its comma
        ["length in $[4,|V|]$", "Sec. 3"],  # a bare `|` inside a cell
    ],
)
def test_row_with_wrong_cells_is_refused(row):
    with pytest.raises(SystemExit, match=re.escape("Example_Author_2020.md `rows: example-view` row 1")):
        bv.row_view("example-view", papers(row), PAGE, HEADER)


# ------------------------------------------------------------------ named rows: `- fields: {name: text}`
RL = bv.VIEW_FIELDS["training-rl"]
RL_HEADER = ["| Paper | " + " | ".join(n.title() for n in RL) + " |", "|" + "---|" * (len(RL) + 1)]


def rl_paper(row):
    return {"Example_Author_2020": {"facets": {"training": {"paradigm": ["rl"]}}, "rows": {"training-rl": [row]}}}


def rl_fields(**change):
    fields = {n: f"{n} text" for n in RL}
    fields.update(change)
    return {k: v for k, v in fields.items() if v is not None}


def test_named_row_renders_in_column_order():
    markdown, _ = bv.row_view("training-rl", rl_paper({"fields": rl_fields()}), PAGE, RL_HEADER)
    row = markdown.splitlines()[-1]
    assert [c.strip() for c in row.split("|")[2:-1]] == [f"{n} text" for n in RL]


def test_named_row_keeps_suffix():
    markdown, _ = bv.row_view(
        "training-rl", rl_paper({"suffix": " (background)", "fields": rl_fields()}), PAGE, RL_HEADER
    )
    assert "Example_Author_2020.md) (background) |" in markdown


@pytest.mark.parametrize(
    "row, message",
    [
        ([f"{n} text" for n in RL], "this view stores rows by name"),  # positional list
        ({"cells": [f"{n} text" for n in RL]}, "this view stores rows by name"),  # positional `cells:`
        ({"fields": rl_fields(baseline=None)}, "missing fields ['baseline']"),  # a field left out
        ({"fields": {**rl_fields(), "optimiser": "x"}}, "unknown fields ['optimiser']"),  # a misspelt field
        ({"fields": dict(reversed(list(rl_fields().items())))}, "fields out of order"),  # shuffled fields
        ({"fields": rl_fields(notes="  ")}, "empty fields ['notes']"),  # empty instead of —
        ({"fields": rl_fields(), "colour": "x"}, "unknown row keys ['colour']"),  # an unknown row key
    ],
)
def test_named_row_errors(row, message):
    with pytest.raises(SystemExit, match=re.escape(message)):
        bv.row_view("training-rl", rl_paper(row), PAGE, RL_HEADER)


def test_fields_refused_on_positional_view():
    with pytest.raises(SystemExit, match="stores rows as `cells"):
        bv.stored_row("example-view", "Example_Author_2020", 1, {"fields": {"a": "b"}})


def test_named_rows_exported_by_name():
    fm = rl_paper({"fields": rl_fields()})["Example_Author_2020"]
    assert bv.named_rows("Example_Author_2020", fm) == {"training-rl": [{n: f"{n} text" for n in RL}]}


def test_view_fields_match_wiki_headers():
    """Each named view has one generated block in content/wiki/ whose header has one column per field after the
    paper."""
    for view, names in bv.VIEW_FIELDS.items():
        blocks = [
            (p, m)
            for p in (ROOT / "content" / "wiki").rglob("*.md")
            for m in bv.BEGIN.finditer(p.read_text(encoding="utf-8"))
            if m.group(1) == view
        ]
        assert blocks, f"no generated block `{view}` in content/wiki/"
        for path, m in blocks:
            header = m.group(2).split("\n")[0]
            assert bv.count_cells(header) == len(names) + 1, (
                f"{path.relative_to(ROOT)} `{view}`: header has {bv.count_cells(header)} columns, "
                f"VIEW_FIELDS has the paper plus {len(names)}: {names}"
            )


# --------------------------------------------------------------------------- `artifacts:`
URL = "https://github.com/example/repo"
PAGE_TEXT = f"## Code repository\n\n- **Official:** [example/repo]({URL})\n"
WITH_CODE = "Example_Code_2020"  # made-up keys: the `code_tree` fixture gives only this one a content/code/ folder
WITHOUT_CODE = "Example_Author_2020"


@pytest.fixture
def code_tree(tmp_path, monkeypatch):
    """A made-up repository root for the checks that look for a paper's code folder, whatever papers the wiki holds."""
    (tmp_path / "content" / "code" / WITH_CODE).mkdir(parents=True)
    monkeypatch.setattr(bv, "ROOT", tmp_path)
    return tmp_path


def paper_path(root, key):
    return root / "content" / "wiki" / "papers" / f"{key}.md"


def neuro(artifacts="omit"):
    fm = {"facets": {"scope": "neuro-co"}}
    if artifacts != "omit":
        fm["artifacts"] = artifacts
    return fm


def art(official=None, status="released", loads="strict", validation="provided"):
    return {
        "official_code": {"url": URL, "commit": "abc1234"} if official is None else official,
        "weights": {"status": status, "loads": loads},
        "validation_data": validation,
    }


@pytest.mark.parametrize(
    "artifacts",
    [
        art(),
        art(official={"url": URL, "checked": datetime.date(2026, 11, 9)}),
        art(status="partial", loads="partial"),
        art(status="none", loads="not-applicable", validation="generated-by-script"),
        art(official="none", status="none", loads="not-applicable", validation="linked"),
    ],
)
def test_artifacts_accepted(code_tree, artifacts):
    bv.check_artifacts(paper_path(code_tree, WITH_CODE), neuro(artifacts), PAGE_TEXT)


@pytest.mark.parametrize(
    "key, fm, text, message",
    [
        (WITH_CODE, neuro(), PAGE_TEXT, "missing; a scope: neuro-co page"),
        (WITH_CODE, neuro({"official_code": "none", "weights": {}}), PAGE_TEXT, "needs exactly the keys"),
        (WITH_CODE, neuro({**art(), "license": "MIT"}), PAGE_TEXT, "needs exactly the keys"),
        (WITH_CODE, neuro(art(official={"url": URL})), PAGE_TEXT, "give the inspected `commit`, the `checked` date"),
        (
            WITH_CODE,
            neuro(art(official={"url": URL, "commit": 1234567})),
            PAGE_TEXT,
            "a quoted 7-40 character hex hash",
        ),
        (WITH_CODE, neuro(art(official={"url": URL, "checked": "9 Nov 2026"})), PAGE_TEXT, "a YYYY-MM-DD date"),
        (
            WITH_CODE,
            neuro(art(official={"url": URL, "commit": "abc1234", "branch": "main"})),
            PAGE_TEXT,
            "`none`, or {url",
        ),
        (
            WITH_CODE,
            neuro(art(official={"url": "http://github.com/example/repo", "commit": "abc1234"})),
            PAGE_TEXT,
            "must be an https URL",
        ),
        (
            WITH_CODE,
            neuro(art()),
            "## Code repository\n\n- **Official:** [other](https://github.com/other/x)\n",
            "does not appear on the page",
        ),
        (
            WITH_CODE,
            neuro(art()),
            f"## Code repository\n\nOfficial repository: [example/repo]({URL})\n",
            "no `- **Official:**",
        ),
        (WITH_CODE, neuro(art(status="available")), PAGE_TEXT, "weights.status: one of"),
        (WITH_CODE, neuro(art(loads="yes")), PAGE_TEXT, "weights.loads: one of"),
        (WITH_CODE, neuro(art(status="none", loads="strict")), PAGE_TEXT, "exactly when status is none"),
        (WITH_CODE, neuro(art(status="released", loads="not-applicable")), PAGE_TEXT, "exactly when status is none"),
        (WITHOUT_CODE, neuro(art()), PAGE_TEXT, "needs content/code/Example_Author_2020/"),
        (WITH_CODE, neuro(art(validation="yes")), PAGE_TEXT, "validation_data: one of"),
    ],
)
def test_artifacts_refused(code_tree, key, fm, text, message):
    with pytest.raises(SystemExit, match=re.escape(message)):
        bv.check_artifacts(paper_path(code_tree, key), fm, text)


def test_artifacts_optional_on_background_pages(code_tree):
    bv.check_artifacts(paper_path(code_tree, WITH_CODE), {"facets": {"scope": "background"}}, "")


def test_artifacts_exported_with_string_dates():
    fm = neuro(art(official={"url": URL, "checked": datetime.date(2026, 11, 9)}))
    assert bv.artifacts_json(fm)["official_code"] == {"url": URL, "checked": "2026-11-09"}


def test_every_neuro_co_paper_has_artifacts():
    papers = bv.load_papers()  # runs check_artifacts on every page
    missing = [k for k, fm in papers.items() if "neuro-co" in bv.facet(fm, ("scope",)) and "artifacts" not in fm]
    assert not missing


# --------------------------------------------------------------- results rows: `reproduction:`
RES_HEADER = ["| Paper | Method / inference | $n=20$ | $n=50$ | Reproduction | Source |", "|---|---|---|---|---|---|"]
HEAD = [c.strip() for c in RES_HEADER[0].strip()[1:-1].split("|")]
REPORTED = {"Method / inference": "Greedy", "$n=20$": "3.85 (0.34%)", "$n=50$": "5.80 (1.76%)", "Source": "Table 1"}
AM_FM = {"facets": {"scope": "neuro-co"}, "artifacts": {"weights": {"status": "released", "loads": "strict"}}}


def rep(**change):
    r = {
        "status": "reproduced",
        "values": {"$n=20$": 3.847, "$n=50$": 5.79},
        "decimals": 3,
        "weights": "official",
        "test_set": {"name": "official", "instances": 10000},
        "decoding": "greedy",
        "date": "2026-11-16",
    }
    r.update(change)
    return {k: v for k, v in r.items() if v is not None}


@pytest.mark.usefixtures("code_tree")
def test_reproduction_renders_values_in_column_order():
    r = rep(values={"$n=50$": 5.79, "$n=20$": 3.847})
    bv.check_reproduction("x", r, WITH_CODE, AM_FM)
    assert (
        bv.reproduction_text("x", r, HEAD, REPORTED)
        == "3.847 / 5.790 (official weights, official test set, 10,000 instances, greedy, 2026-11-16)"
    )


def test_partial_reproduction_labels_its_columns():
    r = rep(status="partial", values={"$n=50$": 5.79}, decimals=None)
    assert bv.reproduction_text("x", r, HEAD, REPORTED).startswith("n=50: 5.79 (")


def test_reproduction_subset_and_gaps():
    r = rep(status="partial", test_set={"name": "official", "instances": 100, "of": 10000}, gaps={"$n=20$": 0.1})
    text = bv.reproduction_text("x", r, HEAD, REPORTED)
    assert "100 of 10,000 instances" in text and "measured gaps 0.1%" in text


def test_not_run_renders_its_note():
    assert bv.reproduction_text("x", {"status": "not-run", "note": "no weights"}) == "not run (no weights)"
    assert bv.reproduction_text("x", {"status": "not-run"}) == "not run"


@pytest.mark.usefixtures("code_tree")
@pytest.mark.parametrize(
    "entry, message",
    [
        ({"status": "done"}, "`status` is one of"),
        ({"status": "not-run", "values": {"$n=20$": 1.0}}, "a not-run entry has only `status`"),
        (rep(date=None), "missing ['date']"),
        (rep(device="GPU"), "unknown keys ['device']"),
        (rep(values={}), "non-empty mapping"),
        (rep(values={"$n=20$": "3.847"}), "non-empty mapping"),
        (rep(gaps={"$n=100$": 1.0}), "keyed by columns that are also in `values`"),
        (rep(decimals=9), "an integer 0-6"),
        (rep(weights="authors"), "weights: one of"),
        (rep(test_set={"name": "official"}), "test_set: {name, instances, of?}"),
        (rep(test_set={"name": "official", "instances": 100, "of": 50}), "test_set: {name, instances, of?}"),
        (rep(test_set={"name": "official", "instances": 100, "of": 10000}), "mark it `partial`"),
        (rep(date="16 Nov 2026"), "date: YYYY-MM-DD"),
    ],
)
def test_reproduction_refused(entry, message):
    with pytest.raises(SystemExit, match=re.escape(message)):
        bv.check_reproduction("x", entry, WITH_CODE, AM_FM)


@pytest.mark.usefixtures("code_tree")
def test_run_needs_code_folder():
    with pytest.raises(SystemExit, match=re.escape("needs content/code/Example_Author_2020/")):
        bv.check_reproduction("x", rep(), WITHOUT_CODE, AM_FM)


@pytest.mark.usefixtures("code_tree")
def test_official_weights_need_artifacts_that_load():
    fm = {"facets": {"scope": "neuro-co"}, "artifacts": {"weights": {"status": "released", "loads": "not-tried"}}}
    with pytest.raises(SystemExit, match="official weights were run"):
        bv.check_reproduction("x", rep(), WITH_CODE, fm)
    bv.check_reproduction("x", rep(weights="own-trained"), WITH_CODE, fm)


@pytest.mark.parametrize(
    "entry, message",
    [
        (rep(values={"Source": 1.0}), "are not value columns"),
        (rep(values={"$n=100$": 1.0}), "are not value columns"),
        (rep(values={"$n=20$": 3.847}), "mark it `partial`"),  # the paper reports n=50 too
    ],
)
def test_reproduction_checked_against_header(entry, message):
    with pytest.raises(SystemExit, match=re.escape(message)):
        bv.reproduction_text("x", entry, HEAD, REPORTED)


def test_unreported_column_need_not_be_run():
    reported = {**REPORTED, "$n=50$": "—"}
    assert bv.reproduction_text("x", rep(values={"$n=20$": 3.847}), HEAD, reported).startswith("3.847 (")


def results_paper(row):
    return {"AM_Kool_2019": {**AM_FM, "rows": {"results-tsp-9": [row]}}}


def reported(**values):
    return {
        "metric": "length",
        "reference": {"to": "Concorde"},
        "decimals": {"value": 2, "gap": 2},
        "values": values or {"$n=20$": {"value": 3.85, "gap": 0.34}, "$n=50$": {"value": 5.80, "gap": 1.76}},
    }


def test_results_row_renders_generated_cell():
    row = {"cells": ["Greedy", "Table 1"], "reported": reported(), "reproduction": rep()}
    markdown, _ = bv.row_view("results-tsp-9", results_paper(row), PAGE, RES_HEADER)
    cells = [c.strip() for c in markdown.splitlines()[-1].split("|")[1:-1]]
    assert cells[2:4] == ["3.85 (0.34%)", "5.80 (1.76%)"]
    assert cells[4].startswith("3.847 / 5.790 (official weights") and cells[5] == "Table 1"


@pytest.mark.parametrize(
    "row, message",
    [
        (["Greedy", "3.85", "5.80", "not run", "Table 1"], "a results row is `{cells: [...], reproduction"),
        ({"cells": ["Greedy", "Table 1"], "reported": reported()}, "a results row needs `reproduction"),
        ({"cells": ["Greedy", "Table 1"], "reproduction": {"status": "not-run"}}, "a results row needs `reported"),
        (
            {
                "cells": ["Greedy", "3.85", "5.80", "Table 1"],
                "reported": reported(),
                "reproduction": {"status": "not-run"},
            },
            "`cells` holds the 2 label and Source columns",
        ),
        (
            {
                "cells": ["Greedy", "Table 1"],
                "reported": reported(**{"$n=20$": None}),
                "reproduction": {"status": "not-run"},
            },
            "one entry (or null) per value column",
        ),
    ],
)
def test_results_row_errors(row, message):
    with pytest.raises(SystemExit, match=re.escape(message)):
        bv.row_view("results-tsp-9", results_paper(row), PAGE, RES_HEADER)


def test_reproduction_refused_outside_results():
    with pytest.raises(SystemExit, match="only for results-<problem>-<n> rows"):
        bv.stored_row("example-view", "Example_Author_2020", 1, {"cells": ["a"], "reproduction": {"status": "not-run"}})


def test_results_table_needs_reproduction_column():
    header = ["| Paper | Method | $n=20$ | Source |", "|---|---|---|---|"]
    with pytest.raises(SystemExit, match="needs a `Reproduction` column"):
        bv.row_view(
            "results-tsp-9",
            results_paper(
                {"cells": ["a", "c"], "reported": reported(**{"$n=20$": None}), "reproduction": {"status": "not-run"}}
            ),
            PAGE,
            header,
        )


def test_results_exported_with_reproduction():
    fm = results_paper(
        {
            "cells": ["Greedy", "Table 1"],
            "single": True,
            "reported": reported(),
            "reproduction": rep(date=datetime.date(2026, 11, 16)),
        }
    )["AM_Kool_2019"]
    (entry,) = bv.results_rows(fm)["results-tsp-9"]
    assert entry["label"] == "Greedy" and entry["single"] and entry["reproduction"]["date"] == "2026-11-16"
    assert entry["reported"]["values"]["$n=20$"] == {"value": 3.85, "gap": 0.34}


def test_every_results_row_has_a_valid_reproduction():
    papers = bv.load_papers()  # runs stored_row, check_reproduction and check_reported on every results row
    rows = [
        r for fm in papers.values() for v, rs in (fm.get("rows") or {}).items() if v.startswith("results-") for r in rs
    ]
    assert rows and all("reproduction" in r and "reported" in r for r in rows)


# ------------------------------------------------------------- every stored view is rendered somewhere
def test_rows_for_a_missing_table_are_refused():
    papers = {
        "Example_Author_2020": {"rows": {"results-cvrp-99": [{"cells": ["a"], "reproduction": {"status": "not-run"}}]}}
    }
    with pytest.raises(
        SystemExit, match=re.escape("content/wiki/papers/Example_Author_2020.md `rows: results-cvrp-99`")
    ):
        bv.check_rendered_views(papers)


def test_every_stored_view_has_a_block_in_the_wiki():
    bv.check_rendered_views(bv.load_papers())


def test_wiki_tables_have_header_width():
    """Every table row in content/wiki/ has as many cells as its header (mirrors check 29 of tests/check_docs.sh)."""
    bad = []
    for path in sorted((ROOT / "content" / "wiki").rglob("*.md")):
        lines, cols, fence = path.read_text(encoding="utf-8").splitlines(), None, False
        for i, line in enumerate(lines):
            if line.lstrip().startswith("```"):
                fence, cols = not fence, None
                continue
            if fence or not line.startswith("|"):
                cols = None
                continue
            if cols is None:
                if i + 1 < len(lines) and re.fullmatch(r"\|[\s:|-]+\|\s*", lines[i + 1]):
                    cols = bv.count_cells(line)
            elif not re.fullmatch(r"\|[\s:|-]+\|\s*", line) and bv.count_cells(line) != cols:
                bad.append(f"{path.relative_to(ROOT)}:{i + 1}: {bv.count_cells(line)} cells, header has {cols}")
    assert not bad, "\n".join(bad)


def test_check_docs_gets_every_list_it_reads():
    """tests/check_docs.sh reads these lines of `--shell-vocabulary`: a list's name, then its words."""
    lines = [line.split() for line in bv.shell_vocabulary().splitlines()]
    lists = {line[0]: line[1:] for line in lines if line[0] != "problem-page"}
    assert lists == {
        "domains": bv.DOMAIN_FOLDERS,
        "domains-without-folder": bv.VOCABULARY["domains_without_folder"],
        "component-roles": bv.COMPONENT_ROLES,
    }
    assert {problem: page for name, problem, page in (x for x in lines if x[0] == "problem-page")} == bv.PROBLEM_PAGE


def test_the_order_of_the_axes_names_every_value_of_each_axis():
    """nco/vocabulary.yaml writes them twice: a value in `solver_axes` alone is accepted on a paper, then in no view."""
    expected = {axis: [v for v in values if v != "n-a"] for axis, values in bv.VOCABULARY["solver_axes"].items()}
    expected.pop("role")
    assert expected == bv.AXIS_ORDER


def test_benchmarks_are_in_the_registry_with_their_own_status():
    """A benchmark page of benchmarks/ is a processed entry of content/meta/papers.json, apart from the
    reviews (nco/rules/wiki-structure.md 1.14)."""
    import json

    entries = {e["key"]: e for e in json.loads(bv.registry_json(bv.load_papers()))["papers"]}
    keys = [p.stem for p in sorted((bv.WIKI / "benchmarks").glob("*_*.md"))]
    assert keys, "no benchmark page, so nothing was checked"
    for key in keys:
        assert entries[key]["status"] == "processed-benchmark"
        assert entries[key]["where"] == f"content/wiki/benchmarks/{key}.md"


# ensure_sources must keep the frontmatter valid wherever `sources` sits (found while writing the public pages).
_ES_PAPERS = {"Example_Author_2020": {"title": "Example paper (Author, 2020)"}}
_ES_BODY = "\n# Page\n"


def _sources(text):
    import yaml

    fm = text.split("---\n")[1]
    return yaml.safe_load(fm)


@pytest.mark.parametrize(
    "frontmatter",
    [
        "title: T\nsources:\ngenerated: { by: x, at: y }\n",  # sources first, then generated (the usual order)
        "title: T\ngenerated: { by: x, at: y }\nsources:\n",  # `sources:` is the last key and has no entries
        "title: T\ngenerated: { by: x, at: y }\nsources: []\n",  # an empty inline list
        'title: T\nsources:\n  - id: Other_2020\n    resource: x.md\n    title: "Other"\n',  # last key, with an entry
        "title: T\ngenerated: { by: x, at: y }\n",  # no `sources` key
        "title: T\n",  # neither `sources` nor `generated`
    ],
)
def test_ensure_sources_keeps_the_frontmatter_valid(frontmatter):
    text = "---\n" + frontmatter + "---\n" + _ES_BODY
    out = bv.ensure_sources(text, PAGE, ["Example_Author_2020"], _ES_PAPERS)
    fm = _sources(out)
    ids = [s["id"] for s in fm["sources"]]
    assert ids.count("Example_Author_2020") == 1
    assert out.count("\nsources:") == 1  # never a second key
    assert "\n---\n" + _ES_BODY in out  # the closing fence stays on its own line
    assert bv.ensure_sources(out, PAGE, ["Example_Author_2020"], _ES_PAPERS) == out  # a second run changes nothing
