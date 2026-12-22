"""Tests of how nco/tools/build_views.py sets the links of keys written in code (rules (a) to (c) of the paper link
policy, nco/rules/wiki-structure.md 4.8 and 4.10): a processed paper links its page, a listed paper the address of its
entry, a key already linked gets the right target again, and a key naming no paper of this wiki is refused. All made up.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

PAGED, LISTED = "Paged_Author_2020", "Listed_Author_2021"
SOURCE = "https://arxiv.org/abs/2101.00001v2"
PAPERS = {PAGED: {"title": "A paper with a page"}}
ENTRIES = {LISTED: {"key": LISTED, "source": SOURCE}}


@pytest.fixture
def wiki(tmp_path, monkeypatch):
    (tmp_path / "papers").mkdir()
    (tmp_path / "papers" / f"{PAGED}.md").write_text(f"---\ntitle: x\n---\n\nOwn name: `{PAGED}`.\n")
    monkeypatch.setattr(bv, "WIKI", tmp_path)
    monkeypatch.setattr(bv, "PAPERS", tmp_path / "papers")
    return tmp_path


def note(wiki: Path, text: str) -> Path:
    page = wiki / "problems" / "p.md"
    page.parent.mkdir(exist_ok=True)
    page.write_text(text)
    return page


def test_a_listed_key_in_code_links_the_address_of_its_entry(wiki):
    page = note(wiki, f"As in `{LISTED}` and `{PAGED}`.\n")
    assert bv.link_keys(PAPERS, ENTRIES) == [page]
    assert page.read_text() == f"As in [`{LISTED}`]({SOURCE}) and [`{PAGED}`](../papers/{PAGED}.md).\n"
    assert bv.link_keys(PAPERS, ENTRIES) == []


def test_a_listed_key_without_an_entry_is_not_linked(wiki):
    page = note(wiki, f"As in `{LISTED}`.\n")
    assert bv.link_keys(PAPERS, {}) == [] and page.read_text() == f"As in `{LISTED}`.\n"


def test_a_changed_address_changes_the_link_everywhere(wiki):
    page = note(wiki, f"As in [`{LISTED}`]({SOURCE}) and again [`{LISTED}`]({SOURCE}).\n")
    other = "https://arxiv.org/abs/2101.00001v3"
    assert bv.link_keys(PAPERS, {LISTED: {"source": other}}) == [page]
    assert page.read_text() == f"As in [`{LISTED}`]({other}) and again [`{LISTED}`]({other}).\n"


def test_a_paper_that_gets_a_page_takes_over_its_links(wiki):
    page = note(wiki, f"As in [`{LISTED}`]({SOURCE}) and [`{LISTED}`]({SOURCE}#page=3).\n")
    (wiki / "papers" / f"{LISTED}.md").write_text("---\ntitle: now with a page\n---\n")
    assert bv.link_keys({**PAPERS, LISTED: {"title": "t"}}, ENTRIES) == [page]
    assert page.read_text() == f"As in [`{LISTED}`](../papers/{LISTED}.md) and [`{LISTED}`](../papers/{LISTED}.md).\n"
    assert bv.link_keys({**PAPERS, LISTED: {"title": "t"}}, ENTRIES) == []


def test_a_link_to_a_page_at_the_wrong_depth_is_corrected_and_keeps_its_anchor(wiki):
    page = note(wiki, f"See [`{PAGED}`](papers/{PAGED}.md#results).\n")
    assert bv.link_keys(PAPERS) == [page] and page.read_text() == f"See [`{PAGED}`](../papers/{PAGED}.md#results).\n"


def test_an_entry_never_takes_over_a_paper_that_has_a_page(wiki):
    text = f"As in [`{PAGED}`](../papers/{PAGED}.md) and `{PAGED}`.\n"
    page = note(wiki, text)
    bv.link_keys(PAPERS, {PAGED: {"source": SOURCE}})
    assert page.read_text() == f"As in [`{PAGED}`](../papers/{PAGED}.md) and [`{PAGED}`](../papers/{PAGED}.md).\n"


def test_nothing_is_written_when_asked_not_to(wiki):
    text = f"As in `{LISTED}`.\n"
    page = note(wiki, text)
    assert bv.link_keys(PAPERS, ENTRIES, write=False) == [page] and page.read_text() == text


@pytest.mark.parametrize(
    "text",
    [
        f"```\n`{LISTED}`\n```\n",
        f"<!-- `{LISTED}` -->\n",
        f"`` `{LISTED}` ``\n",
        f"[the model `{LISTED}` here](x.md)\n",
        f'[`{LISTED}`]({SOURCE} "the paper")\n',
        f"Code: [`{LISTED}`](../../code/{LISTED}/train.py)\n",
        f"![`{LISTED}`](https://example.org/fig.png)\n",
        f"![`{PAGED}`](../papers/{PAGED}.md)\n",
        f"See [`{PAGED}`](https://github.com/x/y) and [`{PAGED}`](../README.md).\n",
        f"See [`{LISTED}`](other/{LISTED}x.md) and [`{PAGED}`](../code/{PAGED}/README.md).\n",
        f"<!-- generated:begin x -->\n| `{LISTED}` | [`{LISTED}`](https://old.example/) |\n<!-- generated:end x -->\n",
    ],
)
def test_code_comments_other_links_and_generated_blocks_are_left_alone(wiki, text):
    page = note(wiki, text)
    assert bv.link_keys(PAPERS, ENTRIES) == [] and page.read_text() == text


def test_a_key_in_the_frontmatter_is_linked_too(wiki):
    page = note(wiki, f"---\nsummary: as `{LISTED}` says\n---\n\nText.\n")
    bv.link_keys(PAPERS, ENTRIES)
    assert page.read_text() == f"---\nsummary: as [`{LISTED}`]({SOURCE}) says\n---\n\nText.\n"


def test_an_arxiv_address_of_a_processed_paper_gives_way_to_its_page_and_an_address_ending_in_md_keeps_no_anchor(wiki):
    page = note(
        wiki, f"[`{PAGED}`](https://arxiv.org/abs/2001.00001v1#x) and [`{PAGED}`](https://h.example/{PAGED}.md#x)\n"
    )
    bv.link_keys(PAPERS)
    assert page.read_text() == f"[`{PAGED}`](../papers/{PAGED}.md) and [`{PAGED}`](https://h.example/{PAGED}.md#x)\n"


def test_a_listed_paper_whose_source_is_not_on_arxiv_gives_way_to_its_page(wiki):
    other = "https://publisher.example/paper/1"
    page = note(wiki, f"[`{LISTED}`]({other}) and [`{PAGED}`](https://github.com/x/{PAGED}).\n")
    (wiki / "papers" / f"{LISTED}.md").write_text("---\ntitle: now with a page\n---\n")
    papers = {**PAPERS, LISTED: {"title": "t"}}
    bv.link_keys(papers, {}, old_sources={LISTED: other})
    assert page.read_text() == f"[`{LISTED}`](../papers/{LISTED}.md) and [`{PAGED}`](https://github.com/x/{PAGED}).\n"


def test_a_doi_address_gives_way_and_a_listed_key_takes_any_address(wiki):
    page = note(wiki, f"[`{PAGED}`](https://doi.org/10.1000/x) [`{LISTED}`](https://old.example/a)\n")
    bv.link_keys(PAPERS, ENTRIES)
    assert page.read_text() == f"[`{PAGED}`](../papers/{PAGED}.md) [`{LISTED}`]({SOURCE})\n"


def test_only_the_page_of_the_key_itself_is_retargeted(wiki):
    text = (
        f"[`{PAGED}`](../ideas/{PAGED}.md) [`{PAGED}`](../code/{PAGED}/{PAGED}.md.txt) "
        f"[`{PAGED}`](http://h.example/papers/{PAGED}.md)\n"
    )
    page = note(wiki, text)
    assert bv.link_keys(PAPERS) == [] and page.read_text() == text


def test_a_table_cell_a_heading_and_the_frontmatter_are_linked_and_rebuilt_exactly(wiki):
    text = f"---\nsummary: as `{LISTED}` says\n---\n# About `{LISTED}`\n\n| a | b |\n|---|---|\n| `{LISTED}` | x |\n"
    page = note(wiki, text)
    bv.link_keys(PAPERS, ENTRIES)
    link = f"[`{LISTED}`]({SOURCE})"
    assert page.read_text() == text.replace(f"`{LISTED}`", link)
    assert bv.link_keys(PAPERS, ENTRIES) == []


@pytest.mark.parametrize(
    "text", ["---\nno closing line\n", "---\n---\n", "---\n\n---\ntext\n", "text\n---\nmore\n", ""]
)
def test_a_page_that_is_not_changed_is_written_back_unchanged(wiki, text):
    page = note(wiki, text)
    assert bv.link_keys(PAPERS, ENTRIES) == [] and page.read_text() == text


def test_a_page_links_other_papers_in_its_frontmatter_but_not_itself_in_its_body(wiki):
    own = wiki / "papers" / f"{PAGED}.md"
    own.write_text(f"---\nsummary: `{PAGED}` and `{LISTED}`\n---\nOwn `{PAGED}`, other `{LISTED}`.\n")
    bv.link_keys(PAPERS, ENTRIES)
    assert own.read_text() == (
        f"---\nsummary: [`{PAGED}`]({PAGED}.md) and [`{LISTED}`]({SOURCE})\n---\n"
        f"Own `{PAGED}`, other [`{LISTED}`]({SOURCE}).\n"
    )


def test_a_source_with_a_fragment_is_not_a_listed_address():
    entry = {"key": LISTED, "source": SOURCE + "#sec2"}
    assert not bv.LISTED_ADDRESS.fullmatch(entry["source"]) and bv.LISTED_ADDRESS.fullmatch(SOURCE)


def test_the_build_writes_the_links_and_check_only_reports_them(wiki, monkeypatch):
    """A made-up wiki: `build` writes the links, reloads what it renders from, and `--check` then finds nothing."""
    note(wiki, f"As in `{LISTED}`.\n")
    loads = []
    monkeypatch.setattr(bv, "load_papers", lambda: loads.append(1) or PAPERS)
    monkeypatch.setattr(bv, "load_listed", lambda _papers: ENTRIES)
    benchmarks = {"Bench_Author_2022": {}}
    monkeypatch.setattr(bv, "load_listed_benchmarks", lambda _papers: benchmarks)
    for name in ("check_all_frontmatter", "check_column_blocks", "check_rendered_views", "check_results_coverage"):
        monkeypatch.setattr(bv, name, lambda *_a: None)
    mentions, keys = [], []
    monkeypatch.setattr(bv, "check_listed_mentions", lambda listed: mentions.append(listed))
    monkeypatch.setattr(bv, "check_key_mentions", lambda *args: keys.append(args))
    monkeypatch.setattr(bv, "registry_json", lambda *_a: "{}")
    monkeypatch.setattr(bv, "update_tags", lambda path, _fm: path.read_text())
    monkeypatch.setattr(bv, "REGISTRY", wiki / "papers.json")
    monkeypatch.setattr(bv, "ROOT", wiki)  # the build prints the paths it finds out of date, relative to it
    assert bv.build(check=True) == 1 and f"`{LISTED}`" in (wiki / "problems" / "p.md").read_text()
    assert bv.build(check=False) == 0 and f"[`{LISTED}`]({SOURCE})" in (wiki / "problems" / "p.md").read_text()
    assert len(loads) == 3  # once for the check, twice for the writing build: before and after the links
    assert bv.build(check=True) == 0
    assert mentions == [benchmarks] * 3 and keys[0] == (PAPERS, ENTRIES, benchmarks)  # benchmarks only; all three kinds


# ---------------------------------------------------------------------------------------- unknown keys
def test_a_key_that_names_no_paper_of_the_wiki_is_refused(wiki):
    note(wiki, "As in `Unheard_Author_2040`.\n")
    with pytest.raises(SystemExit, match=r"problems/p\.md: Unheard_Author_2040"):
        bv.check_key_mentions(PAPERS, ENTRIES, {}, wiki)


def test_the_path_form_of_a_key_is_checked_too(wiki):
    note(wiki, "See `papers/Unheard_Author_2040.md`.\n")
    with pytest.raises(SystemExit, match="Unheard_Author_2040"):
        bv.check_key_mentions(PAPERS, ENTRIES, {}, wiki)


def test_only_the_body_of_a_page_is_read(wiki):
    note(wiki, "---\nsummary: as `Unheard_Author_2040` says\n---\nText.\n")
    bv.check_key_mentions(PAPERS, ENTRIES, {}, wiki)


def test_known_keys_and_code_that_is_not_hand_written_text_pass(wiki):
    note(
        wiki,
        f"`{PAGED}`, `{LISTED}`, `Bench_Author_2022`, `snake_case_name_2020`, `Not_a_Key_20`.\n"
        "```\n`Unheard_Author_2040`\n```\n<!-- `Unheard_Author_2041` -->\n`` `Unheard_Author_2042` ``\n"
        "<!-- generated:begin x -->\n| `Unheard_Author_2043` |\n<!-- generated:end x -->\n",
    )
    bv.check_key_mentions(PAPERS, ENTRIES, {"Bench_Author_2022": {}}, wiki)


def test_a_review_or_benchmark_page_is_a_known_key(wiki):
    (wiki / "benchmarks").mkdir(parents=True)
    (wiki / "benchmarks" / "Bench_Author_2022.md").write_text("---\ntitle: b\n---\n")
    note(wiki, "See `Bench_Author_2022`.\n")
    bv.check_key_mentions(PAPERS, {}, {}, wiki)


def test_the_pages_of_this_wiki_name_only_known_keys():
    papers = bv.load_papers()
    bv.check_key_mentions(papers, bv.load_listed(papers), bv.load_listed_benchmarks(papers))
