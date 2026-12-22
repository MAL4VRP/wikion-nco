"""tools/check_sources.py: the records of where sources and followed code came from, and the quotation limit."""

import datetime
from pathlib import Path

import pytest

from tools.check_sources import (
    MAX_QUOTE_WORDS,
    STALE_DAYS,
    accepted,
    access_problems,
    licence_problems,
    long_quotes,
    problems,
    stale_rows,
)

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
LONG = " ".join(["word"] * (MAX_QUOTE_WORDS + 1))
SHORT = " ".join(["word"] * MAX_QUOTE_WORDS)


def test_the_repository_passes():
    assert problems(ROOT) == []


def test_every_listed_path_exists():
    assert [p for p in accepted(ROOT) if not (ROOT / p).exists()] == []


def test_the_list_of_older_pages_only_shrinks():
    # 45 when the rules were made, plus one open exception (RIGHTS.md, gap 17); lower it as lines are removed
    assert len(accepted(ROOT)) <= 46


@pytest.mark.parametrize(
    "access",
    [
        {"route": "arxiv", "licence": "unknown"},
        {"route": "open-access", "licence": "CC BY 4.0"},
        {"route": "open-access", "licence": "cc-by-nc-nd-4.0"},
        {"route": "open-access", "licence": "Creative Commons Attribution 4.0"},
    ],
)
def test_complete_records_pass(access):
    assert access_problems({"source_access": access}) == []


@pytest.mark.parametrize(
    "access",
    [
        None,
        {"route": "arxiv", "licence": ""},
        {"route": "open-access", "licence": "unknown"},
        {"route": "subscription", "licence": "unknown"},
        {"route": "author-copy", "licence": "CC BY 4.0"},
        {"route": "other", "licence": "unknown"},
    ],
)
def test_incomplete_records_fail(access):
    assert access_problems({"source_access": access} if access else {})


@pytest.mark.parametrize(
    "text",
    [
        f'Text "{LONG}" end.\n',
        f"Text “{LONG}” end.\n",
        f'Mixed “{LONG}" end.\n',
        f"Guillemets «{LONG}» end.\n",
        f'A 5" screen and "{LONG}" end.\n',
        f'A "{LONG[:100]}\n{LONG[100:]}" over two lines.\n',
        f'---\nideas:\n- source: "Sec. 7: \\"{LONG}\\""\n---\nbody\n',
        f'| a |\n|---|\n| "{LONG}" |\n',
    ],
)
def test_long_quotations_are_found(text):
    assert long_quotes(text)


def test_code_blocks_are_not_quotations():
    assert long_quotes(f'```text\n"{LONG}"\n```\n') == []


def test_short_quotations_and_long_frontmatter_values_pass():
    assert long_quotes(f'---\nsummary: "{LONG}"\n---\nText "{SHORT}" and "a", then {LONG} "b".\n') == []


@pytest.mark.parametrize(
    ("docstring", "ok"),
    [
        ("Upstream licence: MIT (https://example.org at abc)", True),
        ("Upstream licence: Apache-2.0 (https://github.com/x/unknown-repo at abc)", True),
        ("Upstream licence: no licence file", False),
        ("Upstream licence: No LICENSE file in the repository", False),
        ("Upstream licence: MPL-2.0", False),
        ("Upstream licence: CC BY-SA 4.0", False),
        ("Upstream licence: MIT, README says for research purposes only", False),
        ("", False),
        ("Upstream licence:", False),
        ("Upstream licence: GPL-3.0", False),
        ("Upstream licence: CC BY-NC 4.0", False),
        ("Upstream licence: none found", False),
        ("Upstream licence: none found; approved by a person 2026-12-05", True),
        ("Upstream licence: none found (https://example.org at abc); written from the paper", True),
        ("Upstream licence: none found (https://example.org at abc); written from the paper.", True),
        ("Upstream licence: none found (https://example.org at abc); author's permission 2026-12-20", True),
        ("Upstream licence: none found (https://example.org, no commit); author's permission 2026-12-20", True),
        ("Upstream licence: none found (https://example.org at abc); approved by a person 2026-12-20", True),
        ("Upstream licence: none found (https://example.org at abc)", False),
        ("Upstream licence: none found; written from the paper", False),
        ("Upstream licence: none found (https://example.org at abc); author's permission", False),
        ("Upstream licence: none found (https://example.org at abc); author\u2019s permission 2026-12-20", False),
        ("Upstream licence: GPL-3.0 (https://example.org at abc); written from the paper", False),
        ("Upstream licence: CC BY-NC 4.0 (https://example.org at abc); author's permission 2026-12-20", False),
        ("Upstream licence: none found (https://example.org at abc); written from the paper, then changed", False),
    ],
)
def test_followed_code_states_its_licence(tmp_path, docstring, ok):
    (tmp_path / "model.py").write_text(f'"""Model.\n\n{docstring}\n"""\n# OFFICIAL CODE: x\n', encoding="utf-8")
    assert (licence_problems(tmp_path) == []) is ok


def test_code_that_follows_nothing_needs_no_line(tmp_path):
    (tmp_path / "model.py").write_text('"""Model."""\n', encoding="utf-8")
    assert licence_problems(tmp_path) == []


def test_only_pages_not_listed_need_the_record_and_a_listed_page_with_it_is_checked(tmp_path):
    papers = tmp_path / "content" / "wiki" / "papers"
    papers.mkdir(parents=True)
    for name, meta in (("Old", "title: a"), ("New", "title: b"), ("Redone", "source_access: {route: arxiv}")):
        (papers / f"{name}.md").write_text(f"---\n{meta}\n---\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    listed = "# before the rules\ncontent/wiki/papers/Old.md\ncontent/wiki/papers/Redone.md\n"
    (tmp_path / "tests" / "sources_accepted.txt").write_text(listed, encoding="utf-8")
    assert [p.split(":")[0] for p in problems(tmp_path)] == [
        "content/wiki/papers/New.md",
        "content/wiki/papers/Redone.md",
    ]


@pytest.mark.parametrize("folder", ["papers", "reviews", "benchmarks"])
def test_every_kind_of_source_page_needs_the_record(tmp_path, folder):
    pages = tmp_path / "content" / "wiki" / folder
    pages.mkdir(parents=True)
    (pages / "New.md").write_text("---\ntitle: a\n---\n", encoding="utf-8")
    (pages / "index.md").write_text("# Index\n", encoding="utf-8")
    assert [p.split(":")[0] for p in problems(tmp_path)] == [f"content/wiki/{folder}/New.md"]


RIGHTS = """# Rights

## AI services

| Service | Status | Read |
|---|---|---|
| Tool A | accepted | 2026-01-01 |

## Other

| Tool B | not a service row | 2020-01-01 |
"""


@pytest.mark.parametrize(("days", "warned"), [(STALE_DAYS, 0), (STALE_DAYS + 1, 1)])
def test_old_readings_of_terms_are_warned_about(tmp_path, days, warned):
    (tmp_path / "RIGHTS.md").write_text(RIGHTS, encoding="utf-8")
    assert len(stale_rows(tmp_path, datetime.date(2026, 1, 1) + datetime.timedelta(days=days))) == warned


def test_a_page_whose_frontmatter_is_not_yaml_is_reported_once_by_name(tmp_path):
    page = tmp_path / "content" / "wiki" / "papers" / "Broken_Author_2020.md"
    page.parent.mkdir(parents=True)
    page.write_text("---\ntitle: fine\nnote: 'a \\' quote'\n---\n\nText.\n", encoding="utf-8")
    found = [p for p in problems(tmp_path) if "Broken_Author_2020" in p]
    assert len(found) == 1
    assert found[0].startswith("content/wiki/papers/Broken_Author_2020.md: frontmatter does not parse (line 3): ")
