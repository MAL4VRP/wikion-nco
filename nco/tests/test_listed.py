"""Tests of the listed papers of nco/tools/build_views.py (nco/rules/wiki-structure.md 4.8): papers with no page, named
only in generated lists, which swap to the paper page by themselves once it exists. All the papers here are made up.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import copy
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("build_views", ROOT / "nco" / "tools" / "build_views.py")
bv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bv)

ENTRY = {
    "key": "Other_Author_2021",
    "title": "Another solver (Other et al., 2021)",
    "year": 2021,
    "source": "https://arxiv.org/abs/2101.00001v2",
    "facets": {
        "scope": "neuro-co",
        "domains": ["routing"],
        "problems": ["tsp"],
        "solver": {
            "role": ["construct"],
            "learner": ["task-model"],
            "learned_output": ["node-or-edge-choice"],
            "composition": ["standalone"],
            "generality": ["single-problem"],
            "generation": "autoregressive",
        },
        "training": {"paradigm": ["rl"]},
        "inference": ["greedy"],
        "components": {
            "embedding": ["linear-projection"],
            "encoder": ["new-block"],
            "decoder": ["context-node"],
            "decision-head": ["dot-product-pointer"],
            "feasibility": ["mask"],
        },
    },
    "described_in": {"tsp": "§3"},
    "checked": {"by": "claude-code/claude-opus-5-5", "at": "2026-12-11T10:00:00+00:00"},
}
PAGE_PAPER = {
    "title": "A solver with a page (Paged et al., 2020)",
    "facets": ENTRY["facets"],
    "sources": [{"resource": "https://arxiv.org/abs/2001.00001v1"}],
}
KEY, PAGED = "Other_Author_2021", "Paged_Author_2020"
BLOCK_PAGE = """---
type: concept
title: "New block"
generated: { by: someone/unknown, at: 2026-12-11T10:00:00+00:00 }
---

## Used in

<!-- generated:begin used-block-new-block -->
<!-- generated:end used-block-new-block -->
"""


@pytest.fixture
def wiki(tmp_path, monkeypatch):
    """A wiki with one problem page and one block page."""
    for name in ("papers", "problems/routing", "components/blocks"):
        (tmp_path / name).mkdir(parents=True)
    (tmp_path / "problems/routing/tsp.md").write_text("# TSP\n")
    (tmp_path / "components/blocks/context-node.md").write_text("# Context node\n")
    monkeypatch.setattr(bv, "WIKI", tmp_path)
    monkeypatch.setattr(bv, "PAPERS", tmp_path / "papers")
    monkeypatch.setattr(bv, "BLOCKS", tmp_path / "components/blocks")
    return tmp_path


def write(path: Path, *entries) -> Path:
    path.write_text(yaml.safe_dump(list(entries), allow_unicode=True), encoding="utf-8")
    return path


def entry(**changes):
    return {**copy.deepcopy(ENTRY), **changes}


def render(wiki, papers, listed, text=BLOCK_PAGE):
    return bv.render_blocks(wiki / "components/blocks/new-block.md", text, papers, listed)


def test_no_file_or_an_empty_one_lists_nothing(wiki):
    assert bv.load_listed({}, wiki / "absent.yaml") == {}
    (wiki / "empty.yaml").write_text("")
    assert bv.load_listed({}, wiki / "empty.yaml") == {}


def test_a_listed_paper_is_linked_to_its_source(wiki):
    listed = bv.load_listed({}, write(wiki / "listed.yaml", ENTRY))
    page = render(wiki, {}, listed)
    assert f"| [`{KEY}`](https://arxiv.org/abs/2101.00001v2) |" in page
    assert f"  - id: {KEY}\n    resource: https://arxiv.org/abs/2101.00001v2\n" in page
    assert "Listed from 1 paper (0 with a page, 1 without); not a survey." in page
    assert render(wiki, {}, listed, page) == page


def test_a_paper_that_gets_a_page_swaps_its_link_and_source(wiki):
    path = write(wiki / "listed.yaml", ENTRY)
    before = render(wiki, {}, bv.load_listed({}, path))
    papers = {KEY: {**PAGE_PAPER, "sources": [{"resource": ENTRY["source"]}]}}
    listed = bv.load_listed(papers, path)
    assert listed == {}  # the entry stays in the file and is left out
    after = render(wiki, papers, listed, before)
    assert "arxiv.org" not in after
    assert f"| [`{KEY}`](../../papers/{KEY}.md) |" in after
    assert f"  - id: {KEY}\n    resource: ../../papers/{KEY}.md\n" in after


def test_a_second_build_changes_nothing_when_both_kinds_are_cited(wiki):
    papers = {PAGED: PAGE_PAPER}
    listed = {"Early_Author_2018": entry(key="Early_Author_2018", year=2018)}  # listed, and cited before the page paper
    page = render(wiki, papers, listed)
    assert page.index("- id: Early_Author_2018") > page.index(f"- id: {PAGED}")
    assert render(wiki, papers, listed, page) == page


def test_a_removed_entry_leaves_no_source_behind(wiki):
    before = render(wiki, {}, bv.load_listed({}, write(wiki / "listed.yaml", ENTRY)))
    after = render(wiki, {}, {}, before)
    assert KEY not in after and "sources:" not in after
    assert "| none yet |" in after


@pytest.mark.parametrize(
    "block, row",
    [
        ("used-role-decoder", "| LINK |"),
        ("used-solver-construct", "| LINK |"),
        ("used-train-rl", "| LINK |"),
        ("used-infer-greedy", "| LINK |"),
        ("used-infer-sampling", "| none yet |"),
        ("described-problem-tsp", "| LINK | §3 |"),
        ("described-problem-cvrp", "| none yet | |"),
    ],
)
def test_each_kind_of_list(wiki, block, row):
    listed = {KEY: entry()}
    markdown, _ = bv.listed_view(block, {}, listed, wiki / "components/blocks/page.md")
    assert row.replace("LINK", f"[`{KEY}`]({ENTRY['source']})") in markdown.splitlines()


def test_a_list_holds_processed_and_listed_papers_by_year(wiki):
    markdown, keys = bv.listed_view("described-problem-tsp", {PAGED: PAGE_PAPER}, {KEY: entry()}, wiki / "a/b.md")
    assert keys == [PAGED, KEY]
    assert "| its page |" in markdown
    assert "Listed from 2 papers (1 with a page, 1 without)" in markdown


def test_a_hand_written_source_with_a_web_address_is_kept(wiki):
    own = '  - id: Cited_Author_2019\n    resource: https://arxiv.org/abs/1901.00001\n    title: "Cited by hand"\n'
    page = BLOCK_PAGE.replace("generated: {", f"sources:\n{own}generated: {{", 1)
    after = render(wiki, {}, {}, render(wiki, {}, {KEY: entry()}, page))
    assert own in after and KEY not in after


def test_papers_to_add_names_the_missing_block_pages(wiki):
    lone = copy.deepcopy(ENTRY["facets"])
    lone["components"]["encoder"] = ["new-block", "used-once"]
    markdown, keys = bv.listed_view("papers-to-add", {PAGED: PAGE_PAPER}, {KEY: entry(facets=lone)}, wiki / "a.md")
    assert "used-once" not in markdown  # one user: it gets no page
    assert keys == [KEY]
    row = markdown.splitlines()[2]
    assert "`new-block`" in row and "`linear-projection`" in row
    assert "`context-node`" not in row and "`mask`" not in row  # it has a page; it never gets one


@pytest.mark.parametrize(
    "change, message",
    [
        ({"extra": 1}, "exactly the fields"),
        ({"key": "other"}, "not a paper key"),
        ({"year": "2021"}, "`year` a number"),
        ({"source": "arXiv:2101.00001"}, "https address"),
        ({"source": "https://example.org/a|b"}, "https address"),
        ({"source": "https://example.org/a:"}, "https address"),
        ({"described_in": ["tsp"]}, "section of the source"),
        ({"described_in": {"tsp": "§3\n§4"}}, "section of the source"),
        ({"facets": {**ENTRY["facets"], "inference": ["gredy"]}}, "inference has unknown"),
        ({"facets": {**ENTRY["facets"], "training": {"paradigm": ["rll"]}}}, "paradigm has unknown"),
        ({"facets": {**ENTRY["facets"], "domains": ["rooting"]}}, "domains has unknown"),
        ({"described_in": {}}, "section of the source"),
        ({"checked": {"by": "x"}}, "`checked` holds"),
        ({"checked": {"by": "TRIAL-PLACEHOLDER", "at": "2026-12-11"}}, "`checked.by` is"),
        ({"checked": {"by": "a/b", "at": "yesterday"}}, "not a date"),
        ({"facets": {"scope": "neuro-co"}}, "`facets` holds"),
        ({"facets": {**ENTRY["facets"], "rows": {}}}, "`facets` holds"),
        ({"facets": {**ENTRY["facets"], "problems": ["nosuch"]}}, "no problem page"),
    ],
)
def test_a_faulty_entry_is_refused(wiki, change, message):
    with pytest.raises(SystemExit, match=message):
        bv.load_listed({}, write(wiki / "listed.yaml", entry(**change)))


def test_a_paper_is_listed_once_and_under_the_key_of_its_page(wiki):
    with pytest.raises(SystemExit, match="listed twice"):
        bv.load_listed({}, write(wiki / "listed.yaml", ENTRY, ENTRY))
    own = [{"resource": "https://arxiv.org/abs/1801.00001"}, {"resource": "https://arxiv.org/pdf/2101.00001v3"}]
    with pytest.raises(SystemExit, match="takes the listed key"):
        bv.load_listed({"Renamed_Author_2021": {"sources": own}}, write(wiki / "listed.yaml", ENTRY))
    doi = "https://doi.org/10.1000/x.1"
    with pytest.raises(SystemExit, match="takes the listed key"):
        bv.load_listed(
            {"Renamed_Author_2021": {"sources": [{"resource": doi}]}}, write(wiki / "l.yaml", entry(source=doi))
        )
    (wiki / "reviews").mkdir()
    (wiki / "reviews" / f"{KEY}.md").write_text("")
    with pytest.raises(SystemExit, match="review or benchmark"):
        bv.load_listed({}, write(wiki / "listed.yaml", ENTRY))


@pytest.mark.parametrize(
    "block", ["used-role-decoders", "used-train-rll", "used-infer-gredy", "described-problem-cvrp", "used-block-other"]
)
def test_a_block_that_names_nothing_is_refused(wiki, block):
    page = BLOCK_PAGE.replace("used-block-new-block", block)
    with pytest.raises(SystemExit, match=block):
        render(wiki, {}, {KEY: entry()}, page)


def test_only_listed_blocks_may_name_what_the_mentions_check_is_given(wiki):
    """The build gives it the listed benchmarks; a listed paper may be named anywhere (nco/tests/test_key_links.py)."""
    page = wiki / "components/blocks/new-block.md"
    page.write_text(render(wiki, {}, {KEY: entry()}))
    bv.check_listed_mentions({KEY: entry()}, wiki)
    page.write_text(page.read_text() + f"\nAs in `{KEY}`.\n")
    with pytest.raises(SystemExit, match="outside a listed block"):
        bv.check_listed_mentions({KEY: entry()}, wiki)


def listed_pages(wiki: Path):
    """Every page of the wiki that a listed block belongs on, with the block's name."""
    yield wiki / "taxonomy.md", "used-train-rl"
    yield wiki / "methods" / "axes.md", "used-train-rl"
    for path in problem_files(wiki):
        yield path, f"described-problem-{path.stem}"
    for kind, folder in (("role", "components/roles"), ("block", "components/blocks")):
        for path in sorted((wiki / folder).glob("*.md")):
            yield path, f"used-{kind}-{path.stem}"
    for path in sorted((wiki / "methods" / "solver-types").glob("*.md")):
        if path.stem != "index":
            yield path, "used-solver-construct"
    for path in sorted((wiki / "training-inference").glob("*.md")):
        if path.stem != "index":
            yield path, "used-infer-greedy" if path.stem == "decoding-strategies" else "used-train-rl"


def problem_files(wiki: Path) -> list[Path]:
    return [p for p in sorted((wiki / "problems").glob("*/*.md")) if p.stem not in ("index", "taxonomy")]


@pytest.mark.slow
@pytest.mark.skipif(shutil.which("perl") is None or shutil.which("uv") is None, reason="needs perl and uv")
def test_the_wiki_checks_pass_with_a_list_on_every_page(tmp_path):
    """A list on each kind of page must not break a check that counts a page's rows.

    The real list stays, with one more entry: a page may cite a listed paper in code style, and a list that held only
    the test entry would make that citation name no paper."""
    for name in ("wikion.yaml", "AGENTS.md", "content", "core", "nco", "tools", "tests"):
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, tmp_path / name, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy(source, tmp_path / name)
    shutil.copy(ROOT / "pyproject.toml", tmp_path)
    wiki = tmp_path / "content" / "wiki"
    problem = problem_files(wiki)[0]
    facets = {**ENTRY["facets"], "domains": [problem.parent.name], "problems": [problem.stem]}
    listed = tmp_path / "content" / "meta" / "listed.yaml"
    real = yaml.safe_load(listed.read_text(encoding="utf-8")) or []
    write(listed, *real, entry(facets=facets, described_in={problem.stem: "§3"}))
    (wiki / "papers-to-add.md").write_text(
        '---\ntype: concept\ntitle: "Papers to add"\ndescription: "Listed papers."\nsection: methods\ntags: []\n'
        "generated: { by: someone/unknown, at: 2026-12-11T10:00:00+00:00 }\n---\n\n# Papers to add\n",
        encoding="utf-8",
    )
    for path, block in [*listed_pages(wiki), (wiki / "papers-to-add.md", "papers-to-add")]:
        if not path.exists() or f"generated:begin {block} " in path.read_text(encoding="utf-8"):
            continue
        marked = f"\n\n## Listed\n\n<!-- generated:begin {block} -->\n<!-- generated:end {block} -->\n"
        path.write_text(path.read_text(encoding="utf-8").rstrip() + marked, encoding="utf-8")
    build = [sys.executable, str(tmp_path / "tools" / "build_views.py")]
    # A paper pull request does not carry `log.md` and the other assembled files, so assemble them first, as
    # `tools/check_paper_pr.py` does; once `regenerate-derived` has run on `main` this changes nothing.
    for command in ([*build, "--assemble"], build, [*build, "--check"], ["bash", "tests/check_docs.sh"]):
        done = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True, timeout=600)
        assert done.returncode == 0, done.stdout[-4000:] + done.stderr[-2000:]


def test_a_multi_task_entry_lists_its_variants_without_the_result_rows_a_page_has(wiki):
    """A paper page must have a row for each variant in a results-mtvrp-<n> table; an entry holds no result (4.8)."""
    (wiki / "problems/routing/mtvrp.md").write_text("# MTVRP\n")
    facets = {**ENTRY["facets"], "problems": ["mtvrp"], "variants": ["CVRP", "OVRP"]}
    bv.check_listed_entry("listed.yaml", entry(facets=facets, described_in={"mtvrp": "§3"}))
    one = {**facets, "variants": ["OVRP"]}
    with pytest.raises(SystemExit, match="two or more variants"):
        bv.check_listed_entry("listed.yaml", entry(facets=one, described_in={"mtvrp": "§3"}))


def test_the_text_check_line():
    """The line of a shared page (4.10): the newest counting entry, then what was added or changed since."""
    page = bv.WIKI / "components" / "blocks" / "new-block.md"
    generated = {"by": "a/b", "at": "2026-12-10T00:00:00+00:00"}
    fm = {"generated": generated, "verified": [{"by": "tool/m#v", "at": "2026-12-09T00:00:00+00:00"}]}
    assert bv.text_check_view(fm, [KEY], {}, {KEY: ENTRY}, page) == "Text changed since its last check."
    assert bv.text_check_view({"generated": generated}, [KEY], {}, {KEY: ENTRY}, page) == "Text not checked yet."

    fm["verified"] = [{"by": "tool/m#v", "at": "2026-12-10T12:00:00+00:00"}]
    line = bv.text_check_view(fm, [KEY, KEY], {}, {KEY: ENTRY}, page)  # the entry was checked on the 11th
    assert line == (
        f"Text last checked 2026-12-10 by an AI agent. Papers added or changed since: [`{KEY}`]({ENTRY['source']})."
    )

    fm["verified"].append({"by": "human:someone", "at": "2026-12-12T00:00:00+00:00"})
    assert bv.text_check_view(fm, [KEY], {}, {KEY: ENTRY}, page) == "Text last checked 2026-12-12 by a person."


def test_the_text_check_line_counts_a_changed_cell_and_prints_utc():
    page = bv.WIKI / "components" / "blocks" / "new-block.md"
    fm = {"verified": [{"by": "tool/m#v", "at": "2026-12-10T23:30:00-05:00"}]}
    paper = {"generated": {"by": "a/b", "at": "2026-12-01T00:00:00+00:00"}}
    assert bv.text_check_view(fm, [PAGED], {PAGED: paper}, {}, page) == "Text last checked 2026-12-11 by an AI agent."
    paper["columns_generated"] = {"by": "a/b", "at": "2026-12-12T00:00:00+00:00"}
    assert f"added or changed since: [`{PAGED}`]" in bv.text_check_view(fm, [PAGED], {PAGED: paper}, {}, page)


def test_a_missing_checked_is_reported_only_after_every_other_field():
    entry = {k: v for k, v in ENTRY.items() if k != "checked"}
    with pytest.raises(SystemExit, match="`checked` is missing"):
        bv.check_listed_entry("listed", entry)
    with pytest.raises(SystemExit, match="`source` is the https address"):
        bv.check_listed_entry("listed", {**entry, "source": "nowhere"})


@pytest.mark.parametrize("by", ["draft/draft", "stand-in/stand-in"])
def test_a_stand_in_check_is_refused_in_a_file(by):
    with pytest.raises(SystemExit, match="stand-in"):
        bv.refuse_stand_in("listed.yaml", {"key": "A_B_2000", "checked": {"by": by}})
