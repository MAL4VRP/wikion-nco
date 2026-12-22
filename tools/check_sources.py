"""Check the records of where sources came from (core/workflows/paper-analysis.md, "Rights to sources").

- Every page of content/wiki/papers/, content/wiki/reviews/ and content/wiki/benchmarks/ states
  `source_access` in its frontmatter.
- Its route is arXiv or open access; open access names a Creative Commons licence.
- Every code folder that follows official code (`OFFICIAL CODE` marks) states `Upstream licence:`; a licence that is
  not one of OPEN_LICENCES needs `approved by a person <date>` on the same line, or, for code with no licence, one of
  the two forms of NO_LICENCE (`written from the paper`, `author's permission <date>`). The check cannot tell which case
  of "Licensing" in nco/rules/code-rules.md a line belongs to.
- No quotation in a wiki page is longer than MAX_QUOTE_WORDS words.
- A row of the AI service table of RIGHTS.md read more than STALE_DAYS ago is printed as a warning and fails nothing.
  Which service was used is not checked.

Pages and folders written before these rules are listed in tests/sources_accepted.txt; the list only shrinks. The check
reads what is recorded: it cannot tell whether a record is true, and it does not compare pages with their sources.

Usage:  uv run python tools/check_sources.py [--root <dir>]
"""

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
MAX_QUOTE_WORDS = 50
STALE_DAYS = 183
ROUTES = {"arxiv", "open-access"}
# the folders of content/wiki/ whose pages summarize one source
SOURCE_PAGES = ("papers", "reviews", "benchmarks")
# generated copies of page fields and records of what was done: the quotation is reported where it is written
GENERATED = {"content/wiki/ideas/from-papers.md", "content/wiki/ideas/from-agents.md", "content/wiki/log.md"}
OPEN_LICENCES = {"mit", "apache-2.0", "bsd-2-clause", "bsd-3-clause", "isc", "0bsd", "unlicense", "cc0-1.0"}
APPROVED = re.compile(r"approved by a person \d{4}-\d{2}-\d{2}")
# code with no licence: written from the paper, or followed with an author's permission (nco/rules/code-rules.md)
NO_LICENCE = re.compile(
    r"\s*none found \([^()]+\); (?:written from the paper|author's permission \d{4}-\d{2}-\d{2})\.?\s*"
)


class Unparsed(Exception):
    """A page's frontmatter is not YAML; the message says where, without the page's name."""


def frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---")
    try:
        return yaml.safe_load(head) or {}, body
    except (yaml.YAMLError, ValueError) as error:  # ValueError: an impossible date
        mark = getattr(error, "problem_mark", None)
        where = f" (line {mark.line + 2})" if mark else ""  # the file's line: `---` is its line 1
        problem = getattr(error, "problem", None) or " ".join(str(error).split())
        raise Unparsed(f"frontmatter does not parse{where}: {problem}") from None


def parse_error(text: str) -> str:
    try:
        frontmatter(text)
    except Unparsed as error:
        return str(error)
    return ""


def access_problems(meta: dict) -> list[str]:
    a = meta.get("source_access")
    if not isinstance(a, dict):
        return ["no `source_access` in the frontmatter"]
    out = []
    route, licence = a.get("route"), str(a.get("licence") or "").strip()
    if route not in ROUTES:
        out.append(f"`source_access.route` is {route!r}: only {' or '.join(sorted(ROUTES))} sources are read")
    if not licence:
        out.append("`source_access.licence` is empty (write `unknown` if it is not known)")
    if route == "open-access" and not licence.lower().startswith(("cc", "creative commons")):
        out.append("`open-access` needs the Creative Commons licence by name")
    return out


def strings(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        value = list(value.values())
    return [s for v in value for s in strings(v)] if isinstance(value, list) else []


def long_quotes(text: str) -> list[tuple[int, str]]:
    """(words, start) of each quotation over the limit, in frontmatter values and in body paragraphs and table rows."""
    meta, body = frontmatter(text)
    body = re.sub(r"(?ms)^```.*?^```[ \t]*$", "", body)  # code is not quotation
    blocks = strings(meta)
    for paragraph in re.split(r"\n\s*\n", body):
        lines = paragraph.split("\n")
        blocks += lines if any(line.lstrip().startswith("|") for line in lines) else [" ".join(lines)]
    found = []
    for block in blocks:
        quoted = re.findall(r"“([^“”]*)”", block) + re.findall(r"«([^«»]*)»", block) + re.findall(r'“([^“”"]*)"', block)
        parts = block.split('"')
        # an odd number of straight quotes: the pairs cannot be told apart, so every stretch between two marks counts
        quoted += parts[1::2] if len(parts) % 2 else parts[1:-1]
        found += [(len(q.split()), q[:60]) for q in quoted if len(q.split()) > MAX_QUOTE_WORDS]
    return found


def needs_approval(line: str) -> bool:
    """True unless the licence named, the text before the first bracket, is exactly one of OPEN_LICENCES."""
    return line.split("(", 1)[0].strip().lower() not in OPEN_LICENCES


def licence_problems(folder: Path) -> list[str]:
    texts = [p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.py"))]
    if not any("OFFICIAL CODE" in t for t in texts):
        return []
    lines = [line for t in texts for line in re.findall(r"^Upstream licence:(.*)$", t, re.MULTILINE)]
    if not lines:
        return ["follows official code but no docstring has a line `Upstream licence: <name> (<url> at <commit>)`"]
    return [
        f"upstream licence is not one of {', '.join(sorted(OPEN_LICENCES))} (SPDX spelling, before the bracket) "
        f"and has no `approved by a person <date>` on the same line, nor one of the two forms for code with no licence "
        f"(`none found (<url> at <commit>); written from the paper` or `...; author's permission <date>`): "
        f"{line.strip()}"
        for line in lines
        if needs_approval(line) and not APPROVED.search(line) and not NO_LICENCE.fullmatch(line)
    ]


def accepted(root: Path) -> set[str]:
    f = root / "tests" / "sources_accepted.txt"
    lines = f.read_text(encoding="utf-8").splitlines() if f.is_file() else []
    return {line.strip() for line in lines if line.strip() and not line.startswith("#")}


def section(text: str, heading: str) -> str:
    """The text under `heading`, up to the next heading of any level."""
    return re.split(r"(?m)^#", text.partition(f"\n{heading}\n")[2])[0]


def stale_rows(root: Path, today: datetime.date) -> list[str]:
    f = root / "RIGHTS.md"
    text = f.read_text(encoding="utf-8") if f.is_file() else ""
    rows = re.findall(r"(?m)^\| ([^|]+?) \|.*\| (\d{4}-\d{2}-\d{2}) \|$", section(text, "## AI services"))
    return [
        f"warning: RIGHTS.md: terms of {name} last read {day}; read them again"
        for name, day in rows
        if (today - datetime.date.fromisoformat(day)).days > STALE_DAYS
    ]


def problems(root: Path) -> list[str]:
    old = accepted(root)
    wiki = root / "content" / "wiki"
    broken = {p: error for p in wiki.rglob("*.md") if (error := parse_error(p.read_text(encoding="utf-8")))}
    out = [f"{p.relative_to(root).as_posix()}: {error}" for p, error in sorted(broken.items())]
    for page in sorted(page for folder in SOURCE_PAGES for page in wiki.glob(f"{folder}/*.md")):
        rel = page.relative_to(root).as_posix()
        if page.name in ("index.md", "libraries.md") or page in broken:
            continue
        meta, _ = frontmatter(page.read_text(encoding="utf-8"))
        # a listed page that has gained the field is checked like any other
        if rel not in old or "source_access" in meta:
            out += [f"{rel}: {p}" for p in access_problems(meta)]
    for folder in sorted(p for p in (root / "content" / "code").glob("*") if p.is_dir()):
        rel = folder.relative_to(root).as_posix()
        if rel not in old:
            out += [f"{rel}: {p}" for p in licence_problems(folder)]
    for page in sorted(wiki.rglob("*.md")):
        rel = page.relative_to(root).as_posix()
        if rel not in GENERATED and page not in broken:
            quotes = long_quotes(page.read_text(encoding="utf-8"))
            out += [f"{rel}: quotation of {n} words (limit {MAX_QUOTE_WORDS}): {start}…" for n, start in quotes]
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    root = parser.parse_args().root
    found = problems(root)
    print("\n".join([*stale_rows(root, datetime.date.today()), *found, f"{len(found)} problem(s)"]))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
