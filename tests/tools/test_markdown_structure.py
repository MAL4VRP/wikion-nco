"""Markdown structure of the wiki pages that renders wrongly while every other check passes.

Found by a `rumdl check` trial on 2026-11-24 (rules MD075, MD051, MD028, MD066):
- table rows after a paragraph are not part of any table: rows M6-M8 of the modules table on
  `methods/modular-decomposition.md` rendered as text, while `nco/tools/code_boxes.py` still read them;
- a link fragment that names no heading of its target (`RADAR_Yi_2026.md` linked `#m1--environment-and-reward`);
- two blockquotes separated only by a blank line, which renderers merge or split differently;
- a footnote definition the page never cites.

Run with `uv run pytest tests/tools`.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
WIKI = ROOT / "content" / "wiki"
PAGES = sorted(WIKI.rglob("*.md"))


def body_lines(text: str) -> list[tuple[int, str]]:
    """(line number, line) of the page body: frontmatter and fenced code blocks left out."""
    lines = text.split("\n")
    start = 0
    if lines and lines[0] == "---":
        start = next(i for i in range(1, len(lines)) if lines[i] == "---") + 1
    out, fence = [], None
    for number, line in enumerate(lines[start:], start + 1):
        marker = re.match(r"^\s*(```|~~~)", line)
        if marker:
            fence = None if fence == marker.group(1) else (fence or marker.group(1))
            continue
        if fence is None:
            out.append((number, line))
    return out


def is_table_line(line: str) -> bool:
    return line.lstrip().startswith("|")


def orphan_table_rows(text: str) -> list[int]:
    """Lines of pipe rows that follow a non-blank, non-table line, so they start no table (MD075)."""
    lines = body_lines(text)
    bad = []
    for (_, prev), (number, line) in zip(lines, lines[1:], strict=False):
        if is_table_line(line) and prev.strip() and not is_table_line(prev) and not prev.lstrip().startswith("<!--"):
            bad.append(number)
    return bad


def split_blockquotes(text: str) -> list[int]:
    """Blank lines that alone separate two blockquotes (MD028)."""
    lines = body_lines(text)
    return [
        number
        for (_, a), (number, b), (_, c) in zip(lines, lines[1:], lines[2:], strict=False)
        if a.startswith(">") and not b.strip() and c.startswith(">")
    ]


def unused_footnotes(text: str) -> list[str]:
    """Footnote definitions that no line of the body cites (MD066)."""
    body = "\n".join(line for _, line in body_lines(text))
    defined = re.findall(r"^\[\^([^\]]+)\]:", body, re.M)
    return [k for k in defined if not re.search(rf"\[\^{re.escape(k)}\](?!:)", body)]


def slug(heading: str) -> str:
    """GitHub's heading anchor: lower case, punctuation dropped, each space a hyphen."""
    text = re.sub(r"<[^>]+>", "", heading).strip().lower()
    text = re.sub(r"[`*_~]|\[([^\]]*)\]\([^)]*\)", lambda m: m.group(1) or "", text)
    kept = "".join(c for c in text if c in " -" or unicodedata.category(c)[0] in "LN" or c == "_")
    return kept.replace(" ", "-")


def anchors(path: Path) -> set[str]:
    seen: dict[str, int] = {}
    out = set()
    for _, line in body_lines(path.read_text(encoding="utf-8")):
        m = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if m:
            base = slug(m.group(1))
            n = seen.get(base, 0)
            seen[base] = n + 1
            out.add(base if n == 0 else f"{base}-{n}")
        out.update(re.findall(r'<a\s+(?:id|name)="([^"]+)"', line))
    return out


def broken_fragments(path: Path) -> list[str]:
    """Links `page.md#frag` (or `#frag`) inside the wiki whose fragment names no heading of the target (MD051)."""
    bad = []
    for _, line in body_lines(path.read_text(encoding="utf-8")):
        for target, frag in re.findall(r"\]\(([^()\s#]*\.md|)#([^)\s]+)\)", line):
            dest = (path.parent / target).resolve() if target else path
            if dest.is_file() and WIKI in dest.parents and frag not in anchors(dest):
                bad.append(f"{target}#{frag}")
    return bad


def test_orphan_table_rows_are_found():
    assert orphan_table_rows("# T\n\n| a |\n|---|\n| 1 |\n\nSome text.\n| 2 |\n") == [8]
    assert orphan_table_rows("# T\n\n<!-- generated:begin x -->\n| a |\n|---|\n") == []


def test_split_blockquotes_are_found():
    assert split_blockquotes("> one\n\n> two\n") == [2]
    assert split_blockquotes("> one\n>\n> two\n") == []


def test_unused_footnotes_are_found():
    assert unused_footnotes("Text [^a].\n\n[^a]: A.\n[^b]: B.\n") == ["b"]


def test_slug_matches_github():
    assert slug("M1 in detail: training environments") == "m1-in-detail-training-environments"
    assert slug("M1 — environment and reward") == "m1--environment-and-reward"
    assert slug("Paper vs. implementation consistency") == "paper-vs-implementation-consistency"


@pytest.mark.parametrize("path", PAGES, ids=lambda p: p.relative_to(WIKI).as_posix())
def test_wiki_page_structure(path: Path):
    text = path.read_text(encoding="utf-8")
    problems = [f"line {n}: table row outside a table" for n in orphan_table_rows(text)]
    problems += [f"line {n}: blank line between two blockquotes" for n in split_blockquotes(text)]
    problems += [f"footnote [^{k}] defined but never cited" for k in unused_footnotes(text)]
    problems += [f"link fragment not found: {f}" for f in broken_fragments(path)]
    assert not problems, "\n".join(problems)
