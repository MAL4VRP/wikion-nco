"""Tests of core/tools/check_writing.py: 4.12 of core/rules/wiki-structure.md, on made-up pages."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("check_writing", ROOT / "core" / "tools" / "check_writing.py")
cw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cw)

NEW, OLD = "2027-01-04T00:00:00+00:00", "2027-01-03T23:59:59+00:00"
GOOD = "## Summary\n\nThe paper trains one policy from many starts.\n\n## Citation\n\nText.\n"


def write(wiki: Path, body: str, at: str = NEW, name: str = "Model_Author_2020") -> Path:
    page = wiki / "papers" / f"{name}.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(
        f"---\ntitle: 'ABC: a model'\ngenerated: {{ by: a/b, at: {at} }}\n---\n\n# T\n\n{body}", encoding="utf-8"
    )
    return page


def run(wiki: Path, *pages: Path) -> int:
    return cw.main(["--wiki", str(wiki), *map(str, pages)])


def test_a_page_with_a_summary_first_passes(tmp_path, capsys):
    write(tmp_path, GOOD)
    assert run(tmp_path) == 0
    assert capsys.readouterr().out == "1 paper page(s) checked, 0 failed.\n"


@pytest.mark.parametrize(
    "body, fault",
    [
        ("## Citation\n\nText.\n\n" + GOOD, "first `##` section"),
        ("Text without sections.\n", "first `##` section"),
        ("```md\n## Summary\n\nText.\n```\n\n## Citation\n\nText.\n", "first `##` section"),
        ("## Summary\n\n<!-- box: M1 -->\n\n## Citation\n\nText.\n", "has no text"),
        ("## Summary\n\n" + "word " * (cw.MAX_WORDS + 1) + "\n\n## Citation\n", "201 words"),
    ],
)
def test_a_page_without_a_short_summary_first_fails(tmp_path, capsys, body, fault):
    write(tmp_path, body)
    assert run(tmp_path) == 1
    assert fault in capsys.readouterr().out


def test_the_longest_summary_passes_and_links_and_formulas_do_not_count(tmp_path):
    write(tmp_path, "## Summary\n\n" + "word " * cw.MAX_WORDS + "$a + b$ `x y`\n\n## Citation\n")
    assert run(tmp_path) == 0


def test_an_older_page_is_checked_only_when_named(tmp_path, capsys):
    page = write(tmp_path, "## Citation\n", at=OLD)
    assert run(tmp_path) == 0
    assert "0 paper page(s)" in capsys.readouterr().out
    assert run(tmp_path, page) == 1


def test_a_page_with_an_unreadable_date_is_checked(tmp_path):
    write(tmp_path, "## Citation\n", at="yesterday")
    assert run(tmp_path) == 1


@pytest.mark.parametrize(
    "text, noted",
    [
        ("XY is fast. XY is small.", ["XY"]),
        ("XY20 is fast. XY50 is small.", ["XY"]),
        ("The Extra Yield (XY) is fast. XY is small.", []),
        ("The **Extra Yield** (**XY**) is fast. XY is small.", []),
        ("XY (extra yield) is fast. XY is small.", []),
        ("XY (20) is fast. XY is small.", ["XY"]),
        ("XY is used once.", []),
        ("`XY` and $XY$ and [a](XY.md) and [b](XY.md).", []),
        ("ABC is the model of the title. ABC is fast.", []),
        ("KN is known. KN is listed.", []),
    ],
)
def test_abbreviations_never_spelled_out_are_noted(text, noted):
    assert cw.undefined_abbreviations(text, "ABC: a model", {"KN"}) == noted


def test_a_note_does_not_fail_the_page(tmp_path, capsys):
    write(tmp_path, GOOD + "\nQZ is fast. QZ is small.\n")
    assert run(tmp_path) == 0
    assert "note Model_Author_2020.md" in capsys.readouterr().out


def test_a_page_that_cannot_be_read_is_an_error(tmp_path):
    page = write(tmp_path, GOOD)
    page.write_text("no front matter", encoding="utf-8")
    assert run(tmp_path) == 2
    assert run(tmp_path, tmp_path / "missing.md") == 2


def test_a_page_whose_generated_is_not_a_mapping_is_an_error(tmp_path, capsys):
    page = write(tmp_path, GOOD)
    page.write_text(f"---\ntitle: T\ngenerated: text\n---\n\n{GOOD}", encoding="utf-8")
    assert run(tmp_path) == 2
    assert capsys.readouterr().err == "cannot check: Model_Author_2020.md: `generated` is not a mapping\n"


def test_the_known_abbreviations_are_in_order_and_the_rule_names_the_limit():
    lines = (ROOT / "nco" / "known_abbreviations.yaml").read_text(encoding="utf-8").splitlines()
    keys = [line.split(":")[0] for line in lines if line and not line.startswith("#")]
    assert keys == sorted(set(keys)) and set(keys) == cw.known_abbreviations()
    rule = (ROOT / "core" / "rules" / "wiki-structure.md").read_text(encoding="utf-8")
    assert f"at most {cw.MAX_WORDS} words" in rule and f"from {cw.RULE_FROM:%Y-%m-%d} on" in rule
