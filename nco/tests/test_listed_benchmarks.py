"""Tests of the listed benchmarks of nco/tools/build_views.py (nco/rules/wiki-structure.md 4.9): benchmarks and
libraries with no page, named only in the generated blocks `libraries` and `listed-benchmarks`. All the benchmarks here
are made up.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

KEY, PAGED = "Libra_Author_2025", "Paged_Author_2024"
ENTRY = {
    "key": KEY,
    "title": "Libra: a library of environments (Author et al., 2025)",
    "year": 2025,
    "source": "https://arxiv.org/abs/2501.00001v2",
    "contrib": ["library", "results"],
    "environments": ["tsp", "pickup-delivery"],
    "stated_in": "as listed in v2, Appendix B; the paper says one is not fully benchmarked",
    "read": "main text and Appendix B",
    "checked": {"by": "claude-code/claude-opus-5-5", "at": "2026-12-11T10:00:00+00:00"},
}
DATA = {**ENTRY, "key": "Datum_Author_2025", "contrib": ["dataset"], "environments": []}
PAGE_TEXT = """---
type: benchmark
title: "A benchmark with a page"
tags: [benchmark, kind/benchmark, scope/neuro-co, contrib/library]
environments: [tsp]
generated: { by: someone/unknown, at: 2026-12-11T10:00:00+00:00 }
---

# Paged
"""


@pytest.fixture
def wiki(tmp_path, monkeypatch):
    """A wiki with a TSP page, a benchmark page that is a library, and the two listed files in the temporary root."""
    for name in ("problems/routing", "benchmarks", "papers"):
        (tmp_path / name).mkdir(parents=True)
    (tmp_path / "problems/routing/tsp.md").write_text("# TSP\n")
    (tmp_path / "benchmarks" / f"{PAGED}.md").write_text(PAGE_TEXT)
    (tmp_path / "benchmarks/libraries.md").write_text("# Libraries\n")
    (tmp_path / "backlog.md").write_text("| `Libra_Author_2025` | Libra | background | backlog |\n")
    for name, value in {
        "ROOT": tmp_path,
        "WIKI": tmp_path,
        "PAPERS": tmp_path / "papers",
        "BACKLOG": tmp_path / "backlog.md",
        "LISTED": tmp_path / "listed.yaml",
        "LISTED_BENCHMARKS": tmp_path / "listed-benchmarks.yaml",
        "PROBLEM_NAMES": {"pdp": {"name": "pickup and delivery problem", "aliases": ["pickup-delivery"]}},
        "PROBLEM_ALIASES": {},
    }.items():
        monkeypatch.setattr(bv, name, value)
    return tmp_path


def entry(**changes) -> dict:
    return {**copy.deepcopy(ENTRY), **changes}


def write(path: Path, *entries) -> Path:
    path.write_text(yaml.safe_dump(list(entries), allow_unicode=True), encoding="utf-8")
    return path


def load(wiki: Path, *entries, papers: dict | None = None) -> dict:
    write(wiki / "listed-benchmarks.yaml", *entries)
    return bv.load_listed_benchmarks(papers or {})


def test_a_valid_entry_is_listed(wiki):
    assert list(load(wiki, ENTRY, DATA)) == [KEY, "Datum_Author_2025"]


@pytest.mark.usefixtures("wiki")
def test_no_file_lists_nothing():
    assert bv.load_listed_benchmarks({}) == {}


@pytest.mark.parametrize(
    "changes, message",
    [
        ({"key": "not a key"}, "not a paper key"),
        ({"title": ""}, "`title` is text"),
        ({"year": "2025"}, "`title` is text"),
        ({"source": "arxiv 2501.00001"}, "https address"),
        ({"contrib": []}, "`contrib` is a list"),
        ({"contrib": ["library", "library"]}, "`contrib` is a list"),
        ({"contrib": ["libary"]}, "`contrib` is a list"),
        ({"contrib": "library"}, "`contrib` is a list"),
        ({"environments": ["tsp", "no-such-problem"]}, "no-such-problem"),
        ({"environments": ["tsp", "tsp"]}, "twice"),
        ({"environments": "tsp"}, "must be a list"),
        ({"stated_in": ""}, "`stated_in` is one line"),
        ({"stated_in": "two\nlines"}, "`stated_in` is one line"),
        ({"read": None}, "`read` is one line"),
        ({"checked": {"by": "", "at": "2026-12-11"}}, "`checked` holds"),
        ({"checked": {"by": "tool/model", "at": "yesterday"}}, "not a date"),
    ],
)
def test_bad_entries_are_refused(wiki, changes, message):
    with pytest.raises(SystemExit, match=message):
        load(wiki, entry(**changes))


def test_a_missing_or_an_extra_field_is_refused(wiki):
    with pytest.raises(SystemExit, match="exactly the fields"):
        load(wiki, {k: v for k, v in ENTRY.items() if k != "read"})
    with pytest.raises(SystemExit, match="exactly the fields"):
        load(wiki, entry(facets={}))


def test_an_entry_with_empty_environments_is_accepted(wiki):
    assert "Datum_Author_2025" in load(wiki, DATA)


def test_a_key_listed_twice_is_refused(wiki):
    with pytest.raises(SystemExit, match="listed twice"):
        load(wiki, entry(), entry())
    (wiki / "benchmarks" / f"{KEY}.md").write_text(PAGE_TEXT)  # ignored entries are checked too
    with pytest.raises(SystemExit, match="listed twice"):
        load(wiki, entry(), entry())
    with pytest.raises(SystemExit, match="exactly the fields"):  # a malformed second entry is not a traceback
        load(wiki, entry(), {"key": KEY})


def test_a_key_in_both_listed_files_is_refused(wiki):
    write(wiki / "listed.yaml", {"key": KEY})
    with pytest.raises(SystemExit, match="a paper or a benchmark, not both"):
        load(wiki, ENTRY)
    (wiki / "benchmarks" / f"{KEY}.md").write_text(PAGE_TEXT)  # also when the key has a page
    with pytest.raises(SystemExit, match="a paper or a benchmark, not both"):
        load(wiki, ENTRY)


@pytest.mark.parametrize("folder", ["papers", "reviews", "benchmarks"])
def test_an_entry_whose_key_has_a_page_is_left_out_but_still_checked(wiki, folder):
    assert list(load(wiki, ENTRY)) == [KEY]  # no page yet
    (wiki / folder).mkdir(exist_ok=True)
    (wiki / folder / f"{KEY}.md").write_text(PAGE_TEXT)
    papers = {KEY: {}} if folder == "papers" else {}  # a paper page is found through the loaded papers
    assert load(wiki, ENTRY, papers=papers) == {}
    with pytest.raises(SystemExit, match="`contrib` is a list"):
        load(wiki, entry(contrib=["nonsense"]), papers=papers)


def listed(wiki, *entries) -> dict:
    return load(wiki, *entries)


def libraries(wiki, *entries) -> str:
    page = wiki / "benchmarks" / "libraries.md"
    return bv.listed_benchmark_view("libraries", listed(wiki, *entries), page)[0]


def test_the_libraries_table_holds_pages_and_entries(wiki):
    table = libraries(wiki, ENTRY, DATA).split("\n")
    assert table[0] == "| Library | Paper | Environments |"
    rows = table[2:]
    assert len(rows) == 2  # the dataset entry is not a library
    assert rows[0].startswith("| Libra |") and "arxiv.org/abs/2501.00001v2), no page yet" in rows[0]
    assert "[tsp](../problems/routing/tsp.md), pdp" in rows[0]  # the problem with no page stays plain text
    assert rows[1].startswith("| Paged |") and "(Paged_Author_2024.md)" in rows[1]


def test_a_benchmark_page_without_the_library_tag_is_not_in_the_table(wiki):
    (wiki / "benchmarks" / "Data_Author_2023.md").write_text(PAGE_TEXT.replace("contrib/library", "contrib/dataset"))
    assert "Data_Author_2023" not in libraries(wiki)


def test_the_swap_needs_no_hand_edit(wiki):
    """Once the entry's page exists, the table has the page's row, in the same place, and no row for the entry."""
    before = libraries(wiki, ENTRY)
    assert "no page yet" in before
    (wiki / "benchmarks" / f"{KEY}.md").write_text(PAGE_TEXT)
    after = libraries(wiki, ENTRY)
    assert "no page yet" not in after
    assert after.count("| Libra |") == 1 and f"({KEY}.md)" in after


def test_the_benchmark_index_says_what_the_entry_says(wiki):
    page = wiki / "benchmarks" / "index.md"
    text, keys = bv.listed_benchmark_view("listed-benchmarks", listed(wiki, ENTRY, DATA), page)
    assert keys == []  # no footnote and no `sources` entry
    assert "Read: main text and Appendix B." in text and "one is not fully benchmarked" in text
    assert "library, results" in text and "none" in text  # the dataset entry lists no environments
    assert "Listed from 2 benchmarks" in text
    empty = bv.listed_benchmark_view("listed-benchmarks", {}, page)[0]
    assert "none yet" in empty and "Listed from 0 benchmarks" in empty


@pytest.mark.parametrize(
    "block, where",
    [("libraries", "benchmarks/index.md"), ("listed-benchmarks", "benchmarks/libraries.md")],
)
def test_a_block_on_the_wrong_page_is_refused(wiki, block, where):
    with pytest.raises(SystemExit, match="belongs on the page"):
        bv.check_bench_block(Path(where).name, block, wiki / where)


def test_the_block_renders_and_swaps_when_the_page_arrives(wiki):
    page = wiki / "benchmarks" / "libraries.md"
    page.write_text("# Libraries\n\n<!-- generated:begin libraries -->\n<!-- generated:end libraries -->\n")
    out = bv.render_blocks(page, page.read_text(), {}, {}, listed(wiki, ENTRY))
    assert "no page yet" in out and out == bv.render_blocks(page, out, {}, {}, listed(wiki, ENTRY))
    (wiki / "benchmarks" / f"{KEY}.md").write_text(PAGE_TEXT)
    after = bv.render_blocks(page, out, {}, {}, load(wiki, ENTRY))  # the loader now leaves the entry out
    assert "no page yet" not in after and f"({KEY}.md)" in after


def test_a_listed_benchmark_goes_through_the_whole_build(wiki, monkeypatch):
    """`build` writes both blocks and the registry from the files, and `--check` finds nothing stale afterwards."""
    write(wiki / "listed-benchmarks.yaml", ENTRY)
    text = "# {}\n\n<!-- generated:begin {} -->\n<!-- generated:end {} -->\n"
    (wiki / "benchmarks" / "libraries.md").write_text(text.format("Libraries", "libraries", "libraries"))
    (wiki / "benchmarks" / "index.md").write_text(text.format("Benchmarks", "listed-benchmarks", "listed-benchmarks"))
    monkeypatch.setattr(bv, "REGISTRY", wiki / "papers.json")
    monkeypatch.setattr(bv, "load_listed", lambda _papers: {})  # its default path is the repository's, bound at import
    mentions = bv.check_listed_mentions
    monkeypatch.setattr(bv, "check_listed_mentions", lambda listed: mentions(listed, wiki / "benchmarks"))
    key_mentions = bv.check_key_mentions
    monkeypatch.setattr(bv, "check_key_mentions", lambda *args: key_mentions(*args, wiki / "benchmarks"))
    assert bv.build(check=False) == 0
    assert bv.build(check=True) == 0
    (wiki / "benchmarks" / "prose.md").write_text(f"# Prose\n\nThe library `{KEY}` is used.\n")
    with pytest.raises(
        SystemExit, match="named outside a listed block"
    ):  # the listed benchmarks reach the mentions check
        bv.build(check=True)
    (wiki / "benchmarks" / "prose.md").unlink()
    assert "no page yet" in (wiki / "benchmarks" / "libraries.md").read_text()
    assert f"`{KEY}`" in (wiki / "benchmarks" / "index.md").read_text()
    assert json.loads((wiki / "papers.json").read_text())["counts"]["listed-benchmark"] == 1


def test_a_listed_benchmark_is_named_only_inside_its_blocks(wiki):
    listed_entries = listed(wiki, ENTRY)
    page = wiki / "benchmarks" / "libraries.md"
    page.write_text(
        f"# Libraries\n\n<!-- generated:begin libraries -->\n| `{KEY}` |\n<!-- generated:end libraries -->\n"
    )
    bv.check_listed_mentions(listed_entries, wiki / "benchmarks")
    page.write_text(f"# Libraries\n\nThe library `{KEY}` is used.\n")
    with pytest.raises(SystemExit, match="named outside a listed block"):
        bv.check_listed_mentions(listed_entries, wiki / "benchmarks")


def test_listed_benchmarks_change_no_count_of_listed_papers(wiki):
    """With an entry loaded, the paper blocks of the same render still count and list no benchmark."""
    page = wiki / "papers-to-add.md"
    page.write_text("# To add\n\n<!-- generated:begin papers-to-add -->\n<!-- generated:end papers-to-add -->\n")
    out = bv.render_blocks(page, page.read_text(), {}, {}, listed(wiki, ENTRY, DATA))
    assert "Listed from 0 paper" in out and KEY not in out and "Datum_Author_2025" not in out


def registry(wiki, *entries, papers: dict | None = None) -> list[dict]:
    return json.loads(bv.registry_json(papers or {}, listed(wiki, *entries)))


def test_the_registry_exports_the_entry_and_drops_the_backlog_row(wiki):
    doc = registry(wiki, ENTRY)
    entries = {e["key"]: e for e in doc["papers"]}
    assert entries[KEY] == {
        "key": KEY,
        "title": ENTRY["title"],
        "status": "listed-benchmark",
        "where": "content/meta/listed-benchmarks.yaml",
        "contrib": ["library", "results"],
        "ids": {"arxiv": ["2501.00001"]},
        "environments": [
            {"name": "tsp", "page": "problems/routing/tsp.md"},
            {"name": "pdp", "page": None},
        ],
    }
    assert doc["counts"]["listed-benchmark"] == 1
    assert "backlog" not in doc["counts"]  # the only backlog row had this key
    assert [e["key"] for e in doc["papers"]].count(KEY) == 1


def test_an_empty_environments_list_is_left_out_of_the_registry(wiki):
    entries = {e["key"]: e for e in registry(wiki, DATA)["papers"]}
    assert "environments" not in entries["Datum_Author_2025"]


def test_an_entry_with_a_page_is_not_exported(wiki):
    (wiki / "benchmarks" / f"{KEY}.md").write_text(PAGE_TEXT)
    doc = registry(wiki, ENTRY)
    statuses = [e["status"] for e in doc["papers"] if e["key"] == KEY]
    assert statuses == ["processed-benchmark"]
    assert "listed-benchmark" not in doc["counts"]


def test_the_committed_files_build(monkeypatch):
    """The repository's own listed benchmarks, if there are any, pass every check."""
    monkeypatch.undo()
    bv.load_listed_benchmarks(bv.load_papers())
