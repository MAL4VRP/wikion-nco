"""Core names each part that a topic writes by a fixed name, and AGENTS.md gives its file.

A name is any "the topic's ..." in a Markdown file of core/. Each must be a row of the table under "### Topic parts" in
AGENTS.md, and each row's file must be one of the topic's, the folder wikion.yaml names. The Markdown check already
refuses a broken link. That a row gives the right file is for a reviewer.
"""

import re
from pathlib import Path

import pytest
import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
HEADING = "### Topic parts"
ROW = re.compile(r"\| (the topic's [^|]+?) \| \[[^|]*\]\(([^)#]+)(?:#[^)]*)?\) \|")
USE = re.compile(r"the topic's ", re.I)


def plain(text: str) -> str:
    """One line with straight apostrophes: a name may be wrapped over two lines."""
    return " ".join(text.replace("’", "'").split())


def parts(agents: str) -> dict[str, str]:
    """Each name of the table and its file."""
    section = re.search(rf"(?ms)^{HEADING}\n(.*?)(?=^#|\Z)", agents)
    assert section, f"AGENTS.md has no section `{HEADING}`"
    rows = [line for line in section[1].split("\n") if line.startswith("|")][2:]  # after the header and its rule
    assert rows, f"the table of `{HEADING}` has no row"
    found: dict[str, str] = {}
    for row in rows:
        match = ROW.fullmatch(row.strip())
        assert match, f"a row of `{HEADING}` is not `| the topic's <name> | [..](file) |`: {row}"
        assert match[1].lower() not in found, f"two rows of `{HEADING}` give {match[1]!r}"
        found[match[1].lower()] = match[2]
    return found


def unlisted(text: str, names: list[str]) -> list[str]:
    """Every use that is not one of the names, with the words that follow it."""
    line = plain(text)
    known = re.compile("(?:" + "|".join(re.escape(n) for n in names) + r")(?![\w-])", re.I)
    return [line[m.start() : m.start() + 60] for m in USE.finditer(line) if not known.match(line, m.start())]


def not_of_the_topic(rows: dict[str, str], root: Path, topic: str) -> dict[str, str]:
    """The rows whose file is missing or, once `..` is followed, is not in the topic's folder."""
    folder = (root / topic).resolve()
    return {n: f for n, f in rows.items() if not ((root / f).is_file() and (root / f).resolve().is_relative_to(folder))}


def test_every_name_core_uses_has_a_row():
    names = list(parts((ROOT / "AGENTS.md").read_text(encoding="utf-8")))
    files = sorted((ROOT / "core").rglob("*.md"))
    assert files, "no Markdown file under core/, so nothing was checked"
    wrong = [
        f"{f.relative_to(ROOT).as_posix()}: {use}"
        for f in files
        for use in unlisted(f.read_text(encoding="utf-8"), names)
    ]
    assert not wrong, f"names of core that `{HEADING}` of AGENTS.md does not list:\n" + "\n".join(wrong)


def test_every_row_gives_a_file_of_the_topic():
    topic = yaml.safe_load((ROOT / "wikion.yaml").read_text(encoding="utf-8"))["topic"]
    rows = parts((ROOT / "AGENTS.md").read_text(encoding="utf-8"))
    wrong = not_of_the_topic(rows, ROOT, topic)
    assert not wrong, f"rows whose file is not a file of {topic}/: {wrong}"


@pytest.mark.parametrize(
    ("file", "wrong"),
    [("nco/a.md", False), ("nco/gone.md", True), ("core/x.md", True), ("nco/../core/x.md", True)],
    ids=["of the topic", "missing", "of core", "out through the topic"],
)
def test_a_row_outside_the_topic_is_found(tmp_path, file, wrong):
    for name in ("nco/a.md", "core/x.md"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text("x\n", encoding="utf-8")
    assert bool(not_of_the_topic({"the topic's x": file}, tmp_path, "nco")) is wrong


TABLE = f"""## Rules

{HEADING}

Text.

| Name used in `core/` | File |
|---|---|
| the topic's folder roles | [`nco/a.md`](nco/a.md) |
| the topic's code step | [`nco/b.md`](nco/b.md#steps) |

### Next

| the topic's elsewhere | [x](nco/c.md) |
"""


def test_the_table_is_read_up_to_the_next_heading():
    assert parts(TABLE) == {"the topic's folder roles": "nco/a.md", "the topic's code step": "nco/b.md"}


@pytest.mark.parametrize(
    "text",
    [
        "see the topic's folder roles.",
        "see the topic's\n  folder roles",
        "The topic’s code step, if it has one",
        "the topic has more folders",
    ],
    ids=["listed", "wrapped", "curly and capital", "no name"],
)
def test_a_listed_name_passes(text):
    assert unlisted(text, list(parts(TABLE))) == []


@pytest.mark.parametrize(
    "text",
    ["the topic's views", "the topic's folder rolesque", "the topic's folder roles-list", "the topic's\nfolder"],
    ids=["unlisted", "a longer word", "a longer name", "a cut name"],
)
def test_an_unlisted_name_is_found(text):
    assert len(unlisted(text, list(parts(TABLE)))) == 1


@pytest.mark.parametrize(
    ("agents", "message"),
    [
        ("## Rules\n", "has no section"),
        (f"{HEADING}\n\n| a | b |\n|---|---|\n", "has no row"),
        (f"{HEADING}\n\n| a | b |\n|---|---|\n| the topic's x | nco/a.md |\n", "is not"),
        (f"{HEADING}\n\n| a | b |\n|---|---|\n" + "| the topic's x | [a](nco/a.md) |\n" * 2, "two rows"),
    ],
    ids=["no section", "no row", "a row without a link", "a repeated name"],
)
def test_a_table_that_cannot_be_read_fails(agents, message):
    with pytest.raises(AssertionError, match=message):
        parts(agents)
