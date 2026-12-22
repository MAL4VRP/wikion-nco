"""Contract tests: what the frontend relies on in the wiki, and that the generated data says what the wiki says.

Run from the repository root:  bash frontend/tools/build_data.sh && uv run pytest frontend/tests -q
The data is not committed: the script above makes it (CI does so before every build). A failure after a fresh run means
the wiki changed in a way the frontend does not handle. These tests read files only; they start no browser.
"""
import json
import re
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from nco.tools import build_views as wiki  # noqa: E402
from nco.tools.build_views import LABEL_COLUMNS  # noqa: E402  the wiki's own list of the columns that are not values
SITE_DATA = ROOT / "frontend" / "site" / "src" / "data"      # what the site is built from
REGEN = "bash frontend/tools/build_data.sh"
sys.path.insert(0, str(ROOT / "frontend" / "tools"))
from benchmark_records import contributions, problems_and_domains  # noqa: E402


def load(name):
    path = SITE_DATA / name
    if not path.exists():
        pytest.exit(f"{path.relative_to(ROOT)} does not exist: run `{REGEN}` first", returncode=1)
    return json.loads(path.read_text())


def frontmatter(path):
    text = path.read_text()
    return yaml.safe_load(text.split("---", 2)[1]) if text.startswith("---") else {}


D = load("data.json")
LINK = load("link-data.json")
PAPERS = {p["key"]: p for p in D["papers"]}
WIKI_PAPERS = {p.stem: frontmatter(p) for p in (ROOT / "content" / "wiki" / "papers").glob("*.md")
               if frontmatter(p).get("type") == "paper"}

def strings(value, path=""):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings(v, f"{path}/{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from strings(v, f"{path}[{i}]")


def test_every_wiki_paper_is_in_data_json():
    assert set(PAPERS) == set(WIKI_PAPERS), f"data.json is out of date: run `{REGEN}`"


def test_the_data_was_made_from_an_assembled_wiki_that_passes_its_checks():
    """The generators also run on a tree whose derived files are stale (a paper not yet assembled) and then write wrong counts, a
    backlog that still lists the paper and failing checks. In CI `build_data.sh --assemble` prevents that; this says so if not."""
    assert D["counts"]["processed"] == len(D["papers"]), "content/meta/papers.json counts do not match the papers: assemble first"
    assert not {b["key"] for b in D["backlog"]} & set(PAPERS), "a processed paper is still in the backlog: assemble first"
    failed = [i["text"] for g in D["checks"]["groups"] for i in g["items"] if i["state"] == "FAIL"]
    assert D["checks"]["docs_ok"], f"tests/check_docs.sh failed when the data was made: {failed[:4]}"


def test_trust_and_page_fields_are_the_wikis_own():
    """What the site says about a page must be what the wiki says now: the trust tier is the registry's (a check older than the page does not
    count), and title, status, facets and the verification entries are the frontmatter's."""
    registry = {x["key"]: x for x in json.loads((ROOT / "content" / "meta" / "papers.json").read_text())["papers"] if x["status"] != "backlog"}
    assert set(PAPERS) == set(WIKI_PAPERS), f"data.json is out of date: run `{REGEN}`"
    for key, fm in WIKI_PAPERS.items():
        got = PAPERS[key]
        assert (got["trust"], got["verified_current"]) == (registry[key]["trust"], registry[key]["verified_current"]), f"{key}: trust; run `{REGEN}`"
        assert (got["page_trust"], got["columns_check"]) == (registry[key]["page_trust"], registry[key]["columns_check"]), f"{key}: cells check; run `{REGEN}`"
        assert (got["title"], got["status"], got["facets"]) == (fm["title"], fm.get("status"), fm["facets"]), f"{key}: title, status or facets; run `{REGEN}`"
        assert [v["by"] for v in got["verified"]] == [v["by"] for v in fm.get("verified") or []], f"{key}: verified entries; run `{REGEN}`"


def wiki_tables():
    """{view: (problem page, [header cells], [row cells])} for every generated results table of every problem page."""
    out = {}
    setups = wiki.all_setups(wiki.load_papers())
    for page in sorted((ROOT / "content" / "wiki" / "problems").glob("*/*.md")):
        m = re.search(rf"<!-- generated:begin setups-{page.stem} -->\n(.*?)<!-- generated:end setups-{page.stem} -->", page.read_text(), re.S)
        if not m:
            assert page.stem not in setups, f"{page.name}: papers report results but the page has no `setups-{page.stem}` block"
            continue
        tables = [t.strip().split("\n") for t in re.findall(r"(?:^\|.*\n?)+", m.group(1), re.M)]
        assert len(tables) == len(setups.get(page.stem, [])), f"{page.name}: one table per setup"
        for setup, lines in zip(setups.get(page.stem, []), tables):
            cells = [[c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]] for line in lines]
            out[setup["view"]] = (page, cells[0], cells[2:])
    return out


def paper_result_rows():
    """How many results rows the paper pages hold. The size checks below compare with this, not with a number: a wiki may
    hold one paper or hundreds."""
    return sum(len(rows) for fm in WIKI_PAPERS.values() for name, rows in (fm.get("rows") or {}).items() if name.startswith("results-"))


def test_every_results_table_of_every_problem_page_is_in_the_data():
    """The Results tab offers every problem page that has a results table, every table of it, and every row of the table, in the
    order the wiki prints them."""
    tables = wiki_tables()
    got = {s["view"]: (q, s) for q in D["results"]["problems"] for s in q["setups"]}
    assert set(got) == set(tables), f"data.json is out of date: run `{REGEN}`"
    in_tables = sum(len(rows) for _, _, rows in tables.values())
    assert in_tables == paper_result_rows(), f"the problem pages' tables hold {in_tables} rows, the paper pages {paper_result_rows()}"
    for view, (page, header, rows) in tables.items():
        q, setup = got[view]
        assert (q["id"], q["domain"]) == (page.stem, page.parent.name), view
        assert setup["columns"] and 0 <= setup["column"] < len(setup["columns"]), f"{view}: the column shown first is one of its columns"
        assert [h for h in header[1:] if h not in LABEL_COLUMNS] == setup["columns"], f"{view}: every value column of the wiki table, in its order; run `{REGEN}`"
        assert [r["paper"] for r in setup["rows"]] == [re.search(r"\[`?([A-Za-z0-9_]+)`?\]", r[0]).group(1) for r in rows], f"{view}: the papers, in the wiki's order"


def test_reported_values_read_as_the_wiki_writes_them():
    """The Results tab shows each reported value exactly as the wiki's own generated table does (the text comes from the structured
    `reported` entry through the wiki's formatter), our value is the `reproduction` entry's, and the number used for the difference is
    the entry's: checked in every column of every results table, not only the TSP's."""
    clean = lambda t: re.sub(r"\[\^[^\]]+\]|`", "", t).strip()
    seen = expected = 0
    for view, (page, header, rows) in wiki_tables().items():
        setup = next(s for q in D["results"]["problems"] for s in q["setups"] if s["view"] == view)
        assert len(setup["rows"]) == len(rows), f"{view}: every row of the wiki table"
        expected += len(rows) * len(setup["columns"])
        used = {}                                                    # how many rows of each paper were passed: the nth row of the page is the nth of the table
        for table_row, row in zip(rows, setup["rows"]):
            n = used[row["paper"]] = used.get(row["paper"], 0) + 1
            stored = WIKI_PAPERS[row["paper"]]["rows"][view][n - 1]
            assert len(row["values"]) == len(setup["columns"]), f"{view}: one value per column"
            for i, col in enumerate(setup["columns"]):
                want, got = clean(table_row[header.index(col)]), row["values"][i]
                assert got["text"] == want, f"{view} {row['paper']} {row['method']} {col}: data says {got['text']!r}, the wiki table {want!r}"
                entry = stored["reported"]["values"].get(col)
                first = lambda x: x[0] if isinstance(x, list) else x
                assert got["value"] == (entry["value"] if entry and isinstance(entry.get("value"), (int, float)) else None), f"{view} {row['paper']} {col}: the reported value is the entry's `value`, not its gap or a rounding"
                assert got["gap"] == (first(entry.get("gap")) if entry else None), f"{view} {row['paper']} {col}: the reported gap is the entry's"
                reproduction = stored.get("reproduction") or {}
                ran = reproduction.get("status") in ("reproduced", "partial")
                assert got["ours_gap"] == ((reproduction.get("gaps") or {}).get(col) if ran else None), f"{view} {row['paper']} {col}: our measured gap"
                assert row["note"] == reproduction.get("note") and row["test_set"] == reproduction.get("test_set"), f"{view} {row['paper']}: the note and the test set of the run"
                ours = ((stored.get("reproduction") or {}).get("values") or {}).get(col)
                assert got["ours"] == (ours if stored.get("reproduction", {}).get("status") in ("reproduced", "partial") and isinstance(ours, (int, float)) else None), \
                    f"{view} {row['paper']} {col}: our value differs from the row's `reproduction`"
                seen += 1
    assert seen == expected and bool(seen) == bool(paper_result_rows()), f"{seen} values compared, {expected} expected"


def test_reproduction_counts_match_the_wiki():
    """The counts on the home page, Explorer and Coverage come from the `reproduction.status` of each results row."""
    for key, fm in WIKI_PAPERS.items():
        want = {"reproduced": 0, "partial": 0, "not-run": 0}
        for name, rows in (fm.get("rows") or {}).items():
            if name.startswith("results-"):
                for row in rows:
                    want[(row.get("reproduction") or {}).get("status", "not-run")] += 1
        got = PAPERS[key]["cov"]["repro"]
        assert got == want, f"{key}: data.json says {got}, the wiki says {want}; run `{REGEN}`"
        assert sum(got.values()) == PAPERS[key]["cov"]["result_rows"]


def test_neuro_co_papers_have_the_structured_blocks_the_pages_read():
    for key, fm in WIKI_PAPERS.items():
        if (fm.get("facets") or {}).get("scope") != "neuro-co":
            continue
        p = PAPERS[key]
        assert p["artifacts"] and {"official_code", "weights", "validation_data"} <= set(p["artifacts"]), f"{key}: artifacts"
        assert p["training_summary"], f"{key}: training_summary"
        assert p["environment_summary"], f"{key}: environment_summary"


def test_no_tab_or_doubled_backslash_in_wiki_strings():
    """A `\\t` that YAML turned into a TAB, or `\\\\sqrt` with two backslashes, breaks the math on every page."""
    bad = []
    for scope in (D["papers"], LINK):
        for path, s in strings(scope):
            if "\t" in s or re.search(r"\\\\[A-Za-z]", s):
                bad.append((path, s[:60]))
    assert not bad, f"{len(bad)} strings with a TAB or a doubled backslash: {bad[:4]}"


def test_link_data_covers_every_code_folder_and_is_not_stale():
    metas = {p.stem: json.loads(p.read_text()) for p in (ROOT / "content" / "meta" / "models").glob("*.json")}
    assert set(LINK) == set(metas), f"link-data.json is out of date: run `{REGEN}`"
    for key, meta in metas.items():
        assert LINK[key]["code_sha256"] == meta["code_sha256"], \
            f"{key}: the code changed since link-data.json was made; run `{REGEN}`"
        if LINK[key]["graph"]:
            assert LINK[key]["graph_code_sha256"] == meta["code_sha256"], \
                f"{key}: the drawing is older than the code; run `{REGEN}`"
            assert (ROOT / "frontend" / LINK[key]["graph"]).exists()


def test_snippets_are_the_real_lines_of_the_code():
    for key, link in LINK.items():
        for step in link["steps"]:
            for s in step["snips"]:
                path = ROOT / s["file"]
                lines = path.read_text().split("\n")
                want = "\n".join(lines[s["start"] - 1:s["start"] - 1 + s["code"].count("\n") + 1])
                assert s["code"] == want, f"{key} {step['code']} {s['label']}: link-data.json no longer matches {s['file']}"
                assert s["code"].strip()


def test_drawings_use_only_a_font_the_browser_shares_with_graphviz():
    """A font only one side has makes the labels spill out of their boxes."""
    drawings = sorted((ROOT / "frontend" / "model-data" / "graphs").glob("*.svg"))
    assert drawings
    for drawing in drawings:
        fonts = set(re.findall(r'font-family="([^"]*)"', drawing.read_text()))
        assert fonts <= {"Times,serif"}, (drawing.name, fonts)


def test_every_drawing_highlights_something_when_boxes_name_modules():
    """If a paper's boxes name modules and a drawing exists, at least one box must light up at least one node."""
    for key, link in LINK.items():
        if not link["graph"]:
            continue
        paths = [p for s in link["steps"] for p in s["paths"]]
        if not paths:
            continue
        names = set((link["nodes"] or {}).values())
        hit = any(n == p or n.startswith(p + ".") or p.startswith(n + ".") for n in names for p in paths)
        assert hit, f"{key}: the boxes name modules but none of them appears in the drawing"


def test_most_network_boxes_highlight_something():
    """Boxes M3.1-M3.4 light modules in the drawing, found by tracing the example step (model_graphs.py: traced_boxes). If this
    drops, the tracing or the `# wiki:` markers changed."""
    total = hit = 0
    drawn = sum(bool(link["graph"]) for link in LINK.values())
    # a drawing that fails does not fail the build, so lost drawings have to fail here
    assert drawn >= 0.75 * len(LINK), f"only {drawn} of {len(LINK)} code folders have a drawing; rerun build_data.sh"
    for link in LINK.values():
        if not link["graph"]:
            continue
        names = set((link["nodes"] or {}).values())
        for step in link["steps"]:
            if step["code"] == "M5" or not step["snips"]:
                continue
            total += 1
            hit += any(n == p or n.startswith(p + ".") or p.startswith(n + ".") for n in names for p in step["paths"])
    assert total or not drawn, "there is a drawing but no network box was looked at; rerun build_data.sh"
    assert hit >= 0.75 * total, f"only {hit} of {total} network boxes light a module; rerun build_data.sh"


def test_ideas_tables_keep_their_columns_and_ids():
    ideas = D["ideas"]
    assert {"from_papers", "from_agents"} <= set(ideas), "an ideas table is missing"   # its rows: the test below
    for name, rows in ideas.items():
        ids = [r["id"] for r in rows]
        assert len(ids) == len(set(ids)), f"{name}: duplicate idea ids"
        assert all(r["idea"] and r["status"] for r in rows), f"{name}: an idea without text or status"
    # any status is fine: the board makes a column for each one the wiki writes


def test_ideas_match_the_wiki_tables():
    for f, name in (("from-papers.md", "from_papers"), ("from-agents.md", "from_agents")):
        n = len(re.findall(r"^\| [IA]\d+ ", (ROOT / "content" / "wiki" / "ideas" / f).read_text(), re.M))
        assert len(D["ideas"][name]) == n, f"{f} has {n} ideas, data.json has {len(D['ideas'][name])}; run `{REGEN}`"


def test_benchmarks_say_what_their_pages_say():
    pages = {p.stem: frontmatter(p) for p in (ROOT / "content" / "wiki" / "benchmarks").glob("*_*.md")}
    assert {b["key"] for b in D["benchmarks"]} == set(pages)
    for b in D["benchmarks"]:
        fm = pages[b["key"]]
        assert b["contrib"] == contributions(fm["tags"]), b["key"]
        assert len(b["problems"]) <= len(fm.get("environments", [])), b["key"]
        assert set(b["problem_names"]) <= set(b["problems"]), b["key"]
        assert all(b["problem_names"].values()), b["key"]


def test_environments_give_problems_and_domains():
    """The rule is tried on made-up entries, so it does not depend on which pages list environments."""
    page = "content/wiki/problems/routing/{}.md".format
    entries = [
        {"name": "cvrp", "page": page("cvrp")},
        {"name": "op", "page": page("prize-collecting")},     # a tag stays the problem on a shared page
        {"name": "OVRP", "page": page("mtvrp")},              # a variant counts under the page it links to
        {"name": "CVRP", "page": page("cvrp")},
        {"name": "pdp", "page": None},                        # a listed name without a page
        {"name": "VRPTW", "page": None},                      # a variant with no page at all
    ]
    assert problems_and_domains(entries) == (["cvrp", "op", "mtvrp", "pdp", "VRPTW"], ["routing"])
    assert problems_and_domains([]) == ([], [])
    assert contributions(["benchmark", "contrib/library", "contrib/results", "contrib/dataset"]) == ["library", "dataset"]
    assert contributions(None) == []


def test_listed_papers_and_benchmarks_are_the_ones_the_builder_loads():
    """No listed entry has a page, and the lists are what `nco/tools/build_views.py` loads (both files may not exist)."""
    from nco.tools import build_views as wiki
    page_frontmatter = wiki.load_papers()
    listed = {x["key"] for x in D["listed"]}
    listed_benchmarks = {x["key"] for x in D["listed_benchmarks"]}
    assert listed == set(wiki.load_listed(page_frontmatter)), f"data.json is out of date: run `{REGEN}`"
    assert listed_benchmarks == set(wiki.load_listed_benchmarks(page_frontmatter))
    assert not listed & set(PAPERS) and not listed_benchmarks & {b["key"] for b in D["benchmarks"]}
    for x in D["listed"] + D["listed_benchmarks"]:
        assert x["source"].startswith("https://"), x["key"]
