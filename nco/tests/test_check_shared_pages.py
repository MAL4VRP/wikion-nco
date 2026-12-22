"""Tests of nco/tools/check_shared_pages.py: the mechanical check of 4.10 of nco/rules/wiki-structure.md.

The pages here are made up. One test runs the tool on the repository's own pages.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import importlib.util
from datetime import UTC, datetime
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("check_shared_pages", ROOT / "nco" / "tools" / "check_shared_pages.py")
cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cs)

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=UTC)
AT = "2026-12-13T10:00:00+00:00"


def front(kind: str, at: str | None = AT) -> str:
    generated = f"generated: {{ by: test/writer, at: {at} }}\n" if at else ""
    return f"---\ntype: {kind}\ntitle: A page\n{generated}---\n"


PROBLEM = """# TSP

## Definition

A tour that visits every city once. Its length is $\\sum_i d_i$, and `d` is a distance.

## What varies between versions

Distances may be symmetric or not.

## Test setups

Random points in the unit square, and instances from a public library. The list is not exhaustive.

## Papers

<!-- generated:begin text-check -->
Text not checked yet.
<!-- generated:end text-check -->

<!-- generated:begin described-problem-tsp -->
Listed from 3 papers (3 with a page, 0 without); not a survey.
<!-- generated:end described-problem-tsp -->

<!-- generated:begin problem-tsp -->
| Paper | Problem |
<!-- generated:end problem-tsp -->

## Results by setup

<!-- generated:begin setups-tsp -->
Reported results.
<!-- generated:end setups-tsp -->
"""
PROBLEM_PROCESSED = PROBLEM  # the verdict never depends on the papers: the same page, with or without one

ROLE = """# Encoder

## Definition

The part that turns the input into one vector per node.

## Papers

<!-- generated:begin text-check -->
Text not checked yet.
<!-- generated:end text-check -->

<!-- generated:begin component-encoder -->
| Paper | Blocks |
<!-- generated:end component-encoder -->
"""

BLOCK = """# Tanh clipping

## What it computes

Each score is replaced by a bounded one.

## Papers

<!-- generated:begin text-check -->
Text not checked yet.
<!-- generated:end text-check -->

<!-- generated:begin used-block-tanh-clipping -->
Listed from 1 papers (0 with a page, 1 without); not a survey.
<!-- generated:end used-block-tanh-clipping -->
"""

PAPER = """---
type: paper
title: A processed paper
facets:
  problems: [tsp]
  components: {encoder: [self-attention], decoder: [n-a], decision-head: [tanh-clipping]}
---
Body.
"""


@pytest.fixture
def wiki(tmp_path):
    (tmp_path / "papers").mkdir()
    for folder in ("problems/routing", "components/roles", "components/blocks"):
        (tmp_path / folder).mkdir(parents=True)
    return tmp_path


def put(wiki: Path, rel: str, text: str) -> Path:
    path = wiki / rel
    path.write_text(text, encoding="utf-8")
    return path


def processed(wiki: Path) -> None:
    put(wiki, "papers/Some_Author_2021.md", PAPER)


def findings(wiki: Path, rel: str, kind: str, sources: dict[str, str] | None = None, names: list[str] | None = None):
    return cs.check_page(wiki / rel, kind, NOW, sources, names)


def fails(
    wiki: Path, rel: str, kind: str, sources: dict[str, str] | None = None, names: list[str] | None = None
) -> list[str]:
    return [f.message for f in findings(wiki, rel, kind, sources, names)]


# ----------------------------------------------------------------------- pages that pass


def test_a_page_without_the_text_check_block_fails(wiki):
    block = "<!-- generated:begin text-check -->\nText not checked yet.\n<!-- generated:end text-check -->\n\n"
    put(wiki, "components/blocks/tanh-clipping.md", front("component") + BLOCK.replace(block, ""))
    assert fails(wiki, "components/blocks/tanh-clipping.md", "block") == [
        "`text-check` is not the first block under `## Papers`"
    ]


def test_good_pages_pass(wiki):
    put(wiki, "problems/routing/tsp.md", front("problem") + PROBLEM)
    put(wiki, "components/roles/encoder.md", front("component") + ROLE)
    put(wiki, "components/blocks/tanh-clipping.md", front("component") + BLOCK)
    assert findings(wiki, "problems/routing/tsp.md", "problem") == []
    assert findings(wiki, "components/roles/encoder.md", "role") == []
    assert findings(wiki, "components/blocks/tanh-clipping.md", "block") == []


def test_generated_blocks_formulas_code_footnotes_and_paper_links_are_not_hand_text(wiki):
    body = PROBLEM.replace(
        "Distances may be symmetric or not.",
        "Distances may be symmetric or not. Take $x_1 + 2$, and\n\n$$\ny = 3\n$$\n\nor `n = 50`, as in "
        "[the paper (2021)](../../papers/Some_Author_2021.md)[^Some_Author_2021] and [a link](https://example.org/a2).",
    )
    body = body.replace("## Papers", "```\nn = 7 et al. 2101.00001\n```\n\n## Papers")
    put(wiki, "problems/routing/tsp.md", front("problem") + body)
    assert findings(wiki, "problems/routing/tsp.md", "problem") == []


def test_a_role_page_has_no_what_changes_across_models_heading(wiki):
    put(
        wiki, "components/roles/encoder.md", front("component") + ROLE + "\n## What changes across models\n\nAn idea.\n"
    )
    [message] = fails(wiki, "components/roles/encoder.md", "role")
    assert "What changes across models" in message and "4.10 wants" in message


def test_a_page_gives_the_same_verdict_with_no_paper_one_and_two(wiki):
    page = front("problem") + PROBLEM
    put(wiki, "problems/routing/tsp.md", page)
    none = findings(wiki, "problems/routing/tsp.md", "problem")
    processed(wiki)
    put(wiki, "papers/Other_Author_2022.md", PAPER)
    assert findings(wiki, "problems/routing/tsp.md", "problem") == none == []
    bad = page.replace("Random points", "100 random points")
    put(wiki, "problems/routing/tsp.md", bad)
    with_papers = findings(wiki, "problems/routing/tsp.md", "problem")
    for stem in ("Some_Author_2021", "Other_Author_2022"):
        (wiki / "papers" / f"{stem}.md").unlink()
    assert findings(wiki, "problems/routing/tsp.md", "problem") == with_papers != []


def test_the_check_takes_no_papers():
    assert "papers" not in cs.check_page.__code__.co_varnames[: cs.check_page.__code__.co_argcount]
    assert not hasattr(cs, "has_processed_paper") and not hasattr(cs, "load_processed")


def test_a_problem_page_with_no_paper_has_both_blocks_and_the_results_heading(wiki):
    page = front("problem") + PROBLEM
    for old, message in [
        (
            "<!-- generated:begin problem-tsp -->\n| Paper | Problem |\n<!-- generated:end problem-tsp -->\n\n",
            "`problem-tsp`",
        ),
        (
            "## Results by setup\n\n<!-- generated:begin setups-tsp -->\nReported results.\n"
            "<!-- generated:end setups-tsp -->\n",
            "headings",
        ),
        ("<!-- generated:begin setups-tsp -->\nReported results.\n<!-- generated:end setups-tsp -->\n", "`setups-tsp`"),
    ]:
        assert old in page
        put(wiki, "problems/routing/tsp.md", page.replace(old, ""))
        assert any(message in m for m in fails(wiki, "problems/routing/tsp.md", "problem")), message


# ----------------------------------------------------------------------- the digit rule and its list of names


def test_a_digit_fails_with_or_without_a_paper_and_a_name_of_the_list_is_let_through(wiki):
    text = PROBLEM.replace("Distances may be symmetric or not.", "Improve a tour with 2-opt moves, 3-opt too.")
    put(wiki, "problems/routing/tsp.md", front("problem") + text)
    expected = ["a digit in the hand-written text: 2, 3"]
    assert fails(wiki, "problems/routing/tsp.md", "problem") == expected
    processed(wiki)
    assert fails(wiki, "problems/routing/tsp.md", "problem") == expected
    assert fails(wiki, "problems/routing/tsp.md", "problem", names=["2-opt"]) == ["a digit in the hand-written text: 3"]
    assert fails(wiki, "problems/routing/tsp.md", "problem", names=["2-opt", "3-opt"]) == []


def test_an_allowed_name_is_matched_as_a_whole_word_only(wiki):
    names = ["2-opt"]
    for text in ("a 12-opt move", "the 2-optimal tour", "x2-opt", "2-opt2"):
        put(
            wiki,
            "problems/routing/tsp.md",
            front("problem") + PROBLEM.replace("Distances may be symmetric or not.", text),
        )
        assert fails(wiki, "problems/routing/tsp.md", "problem", names=names), text
    put(
        wiki,
        "problems/routing/tsp.md",
        front("problem") + PROBLEM.replace("Distances may be symmetric or not.", "A 2-opt move, (2-opt)."),
    )
    assert fails(wiki, "problems/routing/tsp.md", "problem", names=names) == []


def test_the_list_of_names_of_the_repository_is_read_and_starts_empty(tmp_path, monkeypatch):
    assert cs.allowed_names() == []
    file = tmp_path / "names.yaml"
    file.write_text("names: ['2-opt', 3-D]\n", encoding="utf-8")
    monkeypatch.setattr(cs, "NAMES_FILE", file)
    assert cs.allowed_names() == ["2-opt", "3-D"]
    monkeypatch.setattr(cs, "NAMES_FILE", tmp_path / "none.yaml")
    assert cs.allowed_names() == []


def test_the_real_results_page_of_a_problem_passes_in_a_wiki_with_no_paper(tmp_path):
    source = cs.WIKI / "problems" / "routing" / "optw.md"
    wiki = tmp_path / "wiki"
    (wiki / "problems/routing").mkdir(parents=True)
    (wiki / "problems/routing/optw.md").write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    later = datetime(2027, 1, 1, tzinfo=UTC)
    alone = cs.check_page(wiki / "problems/routing/optw.md", "problem", later, cs.listed_sources(), cs.allowed_names())
    real = cs.check_page(source, "problem", later, cs.listed_sources(), cs.allowed_names())
    assert alone == real == []


# ----------------------------------------------------------------------- pages that fail


def test_a_digit_fails_on_a_page(wiki):
    text = PROBLEM.replace("Random points", "Up to 100 random points")
    put(wiki, "problems/routing/tsp.md", front("problem") + text)
    assert fails(wiki, "problems/routing/tsp.md", "problem") == ["a digit in the hand-written text: 100"]


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("A tour that visits every city once.", "Kool et al. study a tour.", "`et al.`"),
        ("A tour that visits", "See https://arxiv.org/abs/2101.00001v2 for a tour that visits", "arXiv number"),
        ("Distances may be", "Listed from 4 papers; distances may be", '"Listed from N papers"'),
    ],
)
def test_text_the_rule_forbids_fails_on_any_page(wiki, old, new, message):
    processed(wiki)
    put(wiki, "problems/routing/tsp.md", front("problem") + PROBLEM_PROCESSED.replace(old, new))
    assert any(message in m for m in fails(wiki, "problems/routing/tsp.md", "problem"))


def test_a_listed_key_linked_by_the_build_is_not_an_arxiv_number(wiki):
    """Rule (c): hand-written text names a listed paper by its key, and the build links it to the entry's source."""
    processed(wiki)
    link = "[`Other_Author_2021`](https://arxiv.org/abs/2101.00001v2)"
    put(
        wiki,
        "problems/routing/tsp.md",
        front("problem") + PROBLEM_PROCESSED.replace("A tour that visits", f"As in {link}, a tour that visits"),
    )
    sources = {"Other_Author_2021": "https://arxiv.org/abs/2101.00001v2"}
    assert not any("arXiv" in m for m in fails(wiki, "problems/routing/tsp.md", "problem", sources))


def test_the_command_reads_the_listed_sources_of_the_repository(wiki, monkeypatch):
    processed(wiki)
    link = "[`Other_Author_2021`](https://arxiv.org/abs/2101.00001v2)"
    text = PROBLEM_PROCESSED.replace("A tour that visits", f"As in {link}, a tour that visits")
    path = put(wiki, "problems/routing/tsp.md", front("problem") + text)
    monkeypatch.setattr(cs, "listed_sources", lambda: {"Other_Author_2021": "https://arxiv.org/abs/2101.00001v2"})
    assert cs.run(wiki, [path], NOW) == 0
    monkeypatch.setattr(cs, "listed_sources", dict)
    assert cs.run(wiki, [path], NOW) == 1


@pytest.mark.parametrize(
    "link",
    [
        "![`Other_Author_2021`](https://arxiv.org/abs/2101.00001v2)",
        "[`Other_Author_2021`](https://arxiv.org/abs/2101.00001v2#2403.11111)",
        "[`Other_Author_2021`](https://arxiv.org/abs/2402.54321v1)",
        "[`Unlisted_Author_2021`](https://arxiv.org/abs/2101.00001v2)",
    ],
)
def test_only_the_exact_source_of_a_listed_entry_is_let_through(wiki, link):
    processed(wiki)
    text = PROBLEM_PROCESSED.replace("A tour that visits", f"As in {link}, a tour that visits")
    put(wiki, "problems/routing/tsp.md", front("problem") + text)
    sources = {"Other_Author_2021": "https://arxiv.org/abs/2101.00001v2"}
    assert any("arXiv" in m for m in fails(wiki, "problems/routing/tsp.md", "problem", sources))


def test_a_hand_written_listed_line_fails(wiki):
    text = PROBLEM.replace(
        "## Papers\n", "## Papers\n\nListed from 3 papers (1 with a page, 2 without); not a survey.\n"
    )
    put(wiki, "problems/routing/tsp.md", front("problem") + text)
    assert any('"Listed from N papers"' in m for m in fails(wiki, "problems/routing/tsp.md", "problem"))


def test_headings_out_of_order_or_extra_fail(wiki):
    swapped = PROBLEM.replace("## What varies between versions", "## Test setups", 1).replace(
        "## Test setups\n\nRandom", "## What varies between versions\n\nRandom"
    )
    put(wiki, "problems/routing/tsp.md", front("problem") + swapped)
    assert any("headings" in m for m in fails(wiki, "problems/routing/tsp.md", "problem"))
    extra = BLOCK.replace("## Papers", "## Why it is used\n\nFor bounding.\n\n## Papers")
    put(wiki, "components/blocks/tanh-clipping.md", front("component") + extra)
    assert any("headings" in m for m in fails(wiki, "components/blocks/tanh-clipping.md", "block"))


def test_the_results_heading_is_last_and_the_blocks_are_in_order(wiki):
    no_described = PROBLEM.replace("described-problem-tsp", "listed-tsp")
    put(wiki, "problems/routing/tsp.md", front("problem") + no_described)
    assert any("described-problem-tsp" in m for m in fails(wiki, "problems/routing/tsp.md", "problem"))
    swapped = PROBLEM.replace("## Results by setup", "## Test setups", 1)
    put(wiki, "problems/routing/tsp.md", front("problem") + swapped)
    assert any("headings" in m for m in fails(wiki, "problems/routing/tsp.md", "problem"))
    first = "<!-- generated:begin problem-tsp -->\nx\n<!-- generated:end problem-tsp -->\n"
    described = PROBLEM[
        PROBLEM.index("<!-- generated:begin described-problem-tsp") : PROBLEM.index("<!-- generated:begin problem-tsp")
    ]
    reversed_blocks = PROBLEM.replace(described, first + "\n" + described).replace(
        "<!-- generated:begin problem-tsp -->\n| Paper | Problem |\n<!-- generated:end problem-tsp -->\n\n", ""
    )
    put(wiki, "problems/routing/tsp.md", front("problem") + reversed_blocks)
    assert fails(wiki, "problems/routing/tsp.md", "problem") == ["`problem-tsp` comes before `described-problem-tsp`"]


def test_the_setups_block_goes_under_results_by_setup(wiki):
    text = PROBLEM.replace("setups-tsp", "results-tsp-1")
    put(wiki, "problems/routing/tsp.md", front("problem") + text)
    assert any(
        "no `setups-tsp` block under `## Results by setup`" in m
        for m in fails(wiki, "problems/routing/tsp.md", "problem")
    )


def test_nothing_under_results_by_setup_is_hand_written_and_no_other_block_goes_there(wiki):
    processed(wiki)
    where = "problems/routing/tsp.md"
    handwritten = PROBLEM_PROCESSED.replace("## Results by setup\n", "## Results by setup\n\nText.\n")
    put(wiki, where, front("problem") + handwritten)
    assert any("`## Results by setup` holds only `setups-tsp`" in m for m in fails(wiki, where, "problem"))
    other = PROBLEM_PROCESSED + "\n<!-- generated:begin results-tsp-1 -->\nx\n<!-- generated:end results-tsp-1 -->\n"
    put(wiki, where, front("problem") + other)
    assert any("`results-tsp-1` under `## Results by setup`" in m for m in fails(wiki, where, "problem"))
    footnote = PROBLEM_PROCESSED + "\n[^Some_Author_2021]: [`Some_Author_2021`](../../papers/Some_Author_2021.md).\n"
    put(wiki, where, front("problem") + footnote)
    assert not any("holds only" in m for m in fails(wiki, where, "problem"))
    fenced = PROBLEM_PROCESSED + "\n```\nhidden\n```\n"
    put(wiki, where, front("problem") + fenced)
    assert any("holds only" in m for m in fails(wiki, where, "problem"))
    put(wiki, where, front("problem") + "no headings at all\n")
    assert fails(wiki, where, "problem")  # a finding, not a crash


def test_role_and_block_pages_need_a_generated_block_under_papers(wiki):
    empty = ROLE.split("<!-- generated:begin")[0]
    put(wiki, "components/roles/encoder.md", front("component") + empty)
    assert "no generated block under `## Papers`" in fails(wiki, "components/roles/encoder.md", "role")


def test_blocks_outside_papers_do_not_count(wiki):
    moved = ROLE.replace("## Papers\n\n", "").replace("## Definition\n\n", "## Definition\n\n") + "\n## Papers\n"
    put(wiki, "components/roles/encoder.md", front("component") + moved)
    assert "no generated block under `## Papers`" in fails(wiki, "components/roles/encoder.md", "role")
    block = PROBLEM[
        PROBLEM.index("<!-- generated:begin described-problem-tsp") : PROBLEM.index("<!-- generated:begin problem-tsp")
    ]
    page = PROBLEM.replace(block, "").replace("## Test setups\n", "## Test setups\n\n" + block, 1)
    put(wiki, "problems/routing/tsp.md", front("problem") + page)
    assert fails(wiki, "problems/routing/tsp.md", "problem") == ["no `described-problem-tsp` block under `## Papers`"]


@pytest.mark.parametrize(
    ("at", "message"),
    [
        ("2026-12-20T10:00:00+00:00", "in the future"),
        ("2026-12-13T10:00:00", "no offset"),
        ("'12 December'", "not an ISO 8601 time"),
        (None, "no `generated.at`"),
    ],
)
def test_generated_at(wiki, at, message):
    put(wiki, "components/roles/encoder.md", front("component", at) + ROLE)
    got = fails(wiki, "components/roles/encoder.md", "role")
    assert len(got) == 1 and message in got[0]


# ----------------------------------------------------------------------- which pages, and the command


def test_page_kind(wiki):
    assert cs.page_kind(wiki, wiki / "problems/routing/tsp.md") == "problem"
    assert cs.page_kind(wiki, wiki / "components/roles/encoder.md") == "role"
    assert cs.page_kind(wiki, wiki / "components/blocks/x.md") == "block"
    for rel in ("problems/routing/index.md", "problems/index.md", "papers/A_B_2020.md", "components/index.md"):
        assert cs.page_kind(wiki, wiki / rel) is None


def test_pages_older_than_the_rule_are_not_selected_unless_named(wiki, capsys):
    put(
        wiki,
        "components/roles/encoder.md",
        front("component", "2026-12-11T10:00:00+00:00") + "# Old\n\nMany words 12.\n",
    )
    assert cs.run(wiki, [], NOW) == 0
    assert "No shared page falls under 4.10 yet" in capsys.readouterr().out
    assert cs.run(wiki, [wiki / "components/roles/encoder.md"], NOW) == 1


def test_the_rule_applies_from_the_minute_of_the_merge(wiki):
    put(
        wiki,
        "components/roles/encoder.md",
        front("component", "2026-12-12T19:15:21+00:00") + "# New\n\nMany words 12.\n",
    )
    assert cs.run(wiki, [], NOW) == 1  # 19:15:21 UTC is 18:15:21 at UTC-1, the moment of the merge
    put(
        wiki,
        "components/roles/encoder.md",
        front("component", "2026-12-12T19:15:20+00:00") + "# New\n\nMany words 12.\n",
    )
    assert cs.run(wiki, [], NOW) == 0


def test_run_reports_the_line_in_the_file_and_exits_1(wiki, capsys):
    put(wiki, "problems/routing/tsp.md", front("problem") + PROBLEM.replace("Random points", "100 random points"))
    assert cs.run(wiki, [], NOW) == 1
    out = capsys.readouterr().out
    line = next(
        n
        for n, text in enumerate((wiki / "problems/routing/tsp.md").read_text().split("\n"), 1)
        if "100 random" in text
    )
    assert f"tsp.md:{line}: FAIL: a digit" in out
    assert "1 shared page(s) checked, 1 failed." in out


def test_the_taxonomy_page_is_not_a_shared_page_but_a_mistyped_problem_page_is_checked(wiki, capsys):
    put(wiki, "problems/routing/taxonomy.md", front("concept") + "# Taxonomy\n\nAnything 1.\n")
    put(wiki, "problems/routing/tsp.md", front("problem") + PROBLEM)
    assert cs.page_kind(wiki, wiki / "problems/routing/taxonomy.md") is None
    assert cs.run(wiki, [], NOW) == 0
    assert "1 shared page(s) checked, 0 failed." in capsys.readouterr().out
    put(wiki, "problems/routing/tsp.md", front("concept") + PROBLEM.replace("Random", "100 random"))
    assert cs.run(wiki, [], NOW) == 1


def test_a_named_file_that_is_not_a_shared_page_exits_2(wiki):
    path = put(wiki, "problems/routing/index.md", front("concept") + "# Index\n")
    assert cs.run(wiki, [path], NOW) == 2


def test_the_repository_has_no_failing_shared_page():
    assert cs.run(cs.WIKI, []) == 0


# ----------------------------------------------------------------------- what the text cleaning must get right


def test_front_matter_that_is_not_a_mapping_fails_instead_of_crashing(wiki):
    put(wiki, "components/roles/encoder.md", "---\n- a\n- b\n---\n" + ROLE)
    put(wiki, "components/roles/decoder.md", "---\ntype: component\ngenerated: yes\n---\n" + ROLE)
    assert cs.run(wiki, [wiki / "components/roles/encoder.md"], NOW) == 1
    assert fails(wiki, "components/roles/decoder.md", "role") == [
        "`generated` is not a mapping with `by` and `at`: True"
    ]


def test_a_page_whose_front_matter_does_not_parse_fails_and_the_others_are_still_checked(wiki, capsys):
    put(wiki, "components/roles/encoder.md", "---\ntitle: [unclosed\n---\n" + ROLE)
    put(wiki, "components/roles/decoder.md", front("component") + ROLE.replace("The part", "Part 2 of the part"))
    assert cs.run(wiki, [wiki / "components/roles/encoder.md", wiki / "components/roles/decoder.md"], NOW) == 1
    out = capsys.readouterr().out
    assert "encoder.md:1: FAIL: " in out and "frontmatter does not parse" in out
    assert "decoder.md" in out and "a digit" in out
    assert "2 shared page(s) checked, 2 failed." in out


def test_et_al_over_a_line_break_and_in_any_case_fails(wiki):
    for text in ("Kool et\nal. study it.", "Kool Et Al. study it.", "Kool et. al study it."):
        put(wiki, "components/roles/encoder.md", front("component") + ROLE.replace("The part", text + " The part"))
        assert any("`et al.`" in m for m in fails(wiki, "components/roles/encoder.md", "role")), text


def test_the_title_of_a_sub_heading_is_hand_written_text(wiki):
    text = ROLE.replace("## Papers", "### Kool et al. 2019, sizes 100\n\nWords.\n\n## Papers")
    put(wiki, "components/roles/encoder.md", front("component") + text)
    got = fails(wiki, "components/roles/encoder.md", "role")
    assert any("`et al.`" in m for m in got) and any("a digit" in m for m in got)


def test_an_unclosed_fence_or_block_fails_and_a_block_on_one_line_does_not(wiki):
    put(wiki, "components/roles/encoder.md", front("component") + ROLE + "\n```\ncode that never ends\n")
    assert fails(wiki, "components/roles/encoder.md", "role") == ["a code fence that is never closed"]
    open_block = ROLE.replace("<!-- generated:end component-encoder -->\n", "") + "\nNote 1.\n"
    put(wiki, "components/roles/encoder.md", front("component") + open_block)
    assert fails(wiki, "components/roles/encoder.md", "role") == [
        "the generated block `component-encoder` is never closed"
    ]
    one_line = ROLE.replace("<!-- generated:begin component-encoder -->\n| Paper | Blocks |\n", "").replace(
        "<!-- generated:end component-encoder -->",
        "<!-- generated:begin component-encoder --> x <!-- generated:end component-encoder -->",
    )
    put(wiki, "components/roles/encoder.md", front("component") + one_line)
    assert fails(wiki, "components/roles/encoder.md", "role") == []


def test_a_block_ends_only_with_its_own_name(wiki):
    other_end = ROLE.replace("generated:end component-encoder", "generated:end something-else")
    put(wiki, "components/roles/encoder.md", front("component") + other_end)
    assert fails(wiki, "components/roles/encoder.md", "role") == [
        "the generated block `component-encoder` is never closed"
    ]


def test_a_fence_ends_with_its_own_kind_and_length(wiki):
    inner = "````\n```\nn = 5 et al.\n```\nn = 6\n````\n"
    put(wiki, "components/roles/encoder.md", front("component") + ROLE.replace("The part", inner + "The part"))
    assert fails(wiki, "components/roles/encoder.md", "role") == []
    mixed = "```\n~~~\nn = 5\n"
    put(wiki, "components/roles/encoder.md", front("component") + ROLE.replace("The part", mixed + "```\nThe part"))
    assert fails(wiki, "components/roles/encoder.md", "role") == []


def test_headings_with_closing_hashes_and_crlf_line_endings(wiki):
    page = (front("component") + ROLE).replace("## Papers", "## Papers ##").replace("\n", "\r\n")
    put(wiki, "components/roles/encoder.md", page)
    assert fails(wiki, "components/roles/encoder.md", "role") == []


def test_an_ordered_list_marker_is_not_a_digit(wiki):
    put(
        wiki,
        "components/roles/encoder.md",
        front("component") + ROLE.replace("The part", "1. First.\n2) Second.\n\nThe part"),
    )
    assert fails(wiki, "components/roles/encoder.md", "role") == []


def test_an_arxiv_number_in_a_link_target_fails(wiki):
    page = ROLE.replace("The part", "See [a source](https://arxiv.org/abs/2101.00001) for the part")
    put(wiki, "components/roles/encoder.md", front("component") + page)
    assert any("arXiv number" in m for m in fails(wiki, "components/roles/encoder.md", "role"))


def test_a_page_with_no_generated_at_is_selected_and_fails(wiki, capsys):
    put(wiki, "components/roles/encoder.md", front("component", None) + ROLE)
    assert cs.run(wiki, [], NOW) == 1
    assert "no `generated.at`" in capsys.readouterr().out


def test_a_list_marker_is_not_a_digit_but_a_number_at_the_start_of_a_wrapped_line_is(wiki):
    page = ROLE.replace("The part", "Sizes up to\n100. Larger ones exist. The part")
    put(wiki, "components/roles/encoder.md", front("component") + page)
    assert any("a digit" in m and "100" in m for m in fails(wiki, "components/roles/encoder.md", "role"))
    page = ROLE.replace("The part", "It appeared in\n2021. Then more. The part")
    put(wiki, "components/roles/encoder.md", front("component") + page)
    assert any("2021" in m for m in fails(wiki, "components/roles/encoder.md", "role"))
    page = ROLE.replace("The part", "1. First, wrapped\n   over two lines.\n2. Second.\n\nThe part")
    put(wiki, "components/roles/encoder.md", front("component") + page)
    assert fails(wiki, "components/roles/encoder.md", "role") == []


def test_the_page_title_may_hold_a_digit_but_not_a_name_of_a_paper(wiki):
    put(wiki, "components/roles/encoder.md", front("component") + ROLE.replace("# Encoder", "# 0-1 Knapsack encoder"))
    assert fails(wiki, "components/roles/encoder.md", "role") == []
    put(wiki, "components/roles/encoder.md", front("component") + ROLE.replace("# Encoder", "# Encoder of Kool et al."))
    assert any("`et al.`" in m for m in fails(wiki, "components/roles/encoder.md", "role"))


def test_a_page_that_is_not_utf8_fails_and_the_others_are_still_checked(wiki, capsys):
    (wiki / "components/roles/encoder.md").write_bytes(b"---\ntype: component\n---\n\xff\xfe not text\n")
    put(wiki, "components/roles/decoder.md", front("component") + ROLE)
    pages = [wiki / "components/roles/encoder.md", wiki / "components/roles/decoder.md"]
    assert cs.run(wiki, pages, NOW) == 1
    out = capsys.readouterr().out
    assert "encoder.md:1: FAIL: " in out and "is not UTF-8 text" in out
    assert "2 shared page(s) checked, 1 failed." in out


@pytest.mark.parametrize(
    "text",
    [
        "names: 2-opt\n",
        "names: ['2-opt', 3]\n",
        "names: [opt]\n",
        "names: ['3']\n",
        "names: 12\n",
        "- 2-opt\n",
        "names: [a\n",
    ],
)
def test_a_malformed_list_of_names_is_refused(tmp_path, monkeypatch, text):
    file = tmp_path / "names.yaml"
    file.write_text(text, encoding="utf-8")
    monkeypatch.setattr(cs, "NAMES_FILE", file)
    with pytest.raises(SystemExit):
        cs.allowed_names()
    assert cs.run(cs.WIKI, []) == 2


def test_an_allowed_name_with_regex_characters_and_the_longest_first(wiki):
    page = PROBLEM.replace("Distances may be symmetric or not.", "Moves of 2-opt and 2-opt* and 3.5 (x) kinds.")
    put(wiki, "problems/routing/tsp.md", front("problem") + page)
    assert fails(wiki, "problems/routing/tsp.md", "problem", names=["2-opt*", "2-opt", "3.5 (x)"]) == []
    assert fails(wiki, "problems/routing/tsp.md", "problem", names=["2-opt", "2-opt*", "3.5 (x)"]) == []
    assert fails(wiki, "problems/routing/tsp.md", "problem", names=["2.opt", "3.5 (x)"]) != []  # `.` is not any


def test_run_passes_the_names_of_the_repository_to_every_page(wiki, tmp_path, monkeypatch):
    file = tmp_path / "names.yaml"
    file.write_text("names: ['2-opt']\n", encoding="utf-8")
    monkeypatch.setattr(cs, "NAMES_FILE", file)
    page = PROBLEM.replace("Distances may be symmetric or not.", "Moves of 2-opt.")
    put(wiki, "problems/routing/tsp.md", front("problem") + page)
    assert cs.run(wiki, [], NOW) == 0


@pytest.mark.parametrize("text", ["", "# only a comment\n", "names:\n", "names: []\n"])
def test_an_empty_list_of_names_is_fine(tmp_path, monkeypatch, text):
    file = tmp_path / "names.yaml"
    file.write_text(text, encoding="utf-8")
    monkeypatch.setattr(cs, "NAMES_FILE", file)
    assert cs.allowed_names() == []


def test_a_names_file_that_is_not_text_is_refused_with_a_message_on_stderr(tmp_path, monkeypatch, capsys):
    file = tmp_path / "names.yaml"
    file.write_bytes(b"names: ['\xff\xfe']\n")
    monkeypatch.setattr(cs, "NAMES_FILE", file)
    assert cs.run(cs.WIKI, []) == 2
    assert "names.yaml cannot be read" in capsys.readouterr().err


def test_the_longest_name_goes_first_and_a_hyphen_joins_words(wiki):
    where = "problems/routing/tsp.md"
    names = ["x 1", "x 1 2"]
    put(wiki, where, front("problem") + PROBLEM.replace("Distances may be symmetric or not.", "Take x 1 2 here."))
    assert fails(wiki, where, "problem", names=names) == []
    for text in ("a-2-opt move", "2-opt-b move"):
        put(wiki, where, front("problem") + PROBLEM.replace("Distances may be symmetric or not.", text))
        assert fails(wiki, where, "problem", names=["2-opt"]), text
