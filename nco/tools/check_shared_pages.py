"""Check the shared pages of the wiki against 4.10 of nco/rules/wiki-structure.md.

    uv run python nco/tools/check_shared_pages.py [--wiki DIR] [PAGE ...]

A shared page is a problem page (`problems/<domain>/<name>.md`), a component-role page (`components/roles/`) or a
component-block page (`components/blocks/`), never an `index.md`. With no PAGE the tool checks every such page whose
`generated.at` is not earlier than the merge of rule 1.28 (4.10: older pages stay as they are until they are rewritten);
with PAGEs it checks those pages whatever their date. `--wiki` is the folder that holds `papers/`, `problems/` and
`components/` (default `content/wiki`).

It checks what a program can: the `##` headings and their order (a problem page ends with `## Results by setup`);
the generated blocks under `## Papers` (a problem page has `described-problem-<page>` and `problem-<page>`) and the
block `setups-<page>` under the results heading, which holds nothing else; no hand-written "Listed from N papers"
line; no `et al.` and no arXiv number in the hand-written text (a listed key linked to its entry's source is not one);
no digit in the hand-written text, except the names of `nco/shared_text_names.yaml`; and a `generated.at` that has an
offset and is not in the future. The verdict never depends on which papers the wiki has: a page gives the same one with
no paper and with many. Hand-written text is what is left of the body once
the generated blocks, fenced code, inline code, formulas, footnote references, `##` headings and links into
`papers/` are taken out; the title of any other heading and the text of other links stay, and link targets are
searched for arXiv numbers only. The page's title (`# ...`) is exempt from the digit rule, since a name may hold a
digit (`0-1 Knapsack`).
Text on the same line as a generated-block marker is not checked.

It cannot tell whether a statement is true, and it does not find a size written in words ("a few hundred"): the second
reader and the validator do (4.10). `problems/<domain>/taxonomy.md` is not a problem page (the builder skips it as
well) and is left out; 4.10 names only `index.md`, so the tool goes one step beyond the rule's text there. A page with
front matter that does not parse, or a code fence or generated block that is never closed, fails; the other pages are
still checked. Exit 0 when no page fails, 1 when one does, 2 when a PAGE is not a shared page or the file of
allowed names is malformed.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import NamedTuple

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
sys.path.insert(0, str(ROOT))
from nco.tools import build_views as wiki  # noqa: E402

WIKI = ROOT / "content" / "wiki"

# The merge of rule 1.28 (2026-12-12 18:15:21 at UTC-1). 4.10 applies to the pages whose
# `generated.at` is not earlier than this.
RULE_FROM = datetime(2026, 12, 12, 18, 15, 21, tzinfo=timezone(timedelta(hours=-1)))

RESULTS = "Results by setup"
HEADINGS = {
    "problem": ["Definition", "What varies between versions", "Test setups", "Papers"],
    "role": ["Definition", "Papers"],
    "block": ["What it computes", "Papers"],
}

FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
BEGIN = re.compile(r"<!-- generated:begin ([a-z0-9-]+) -->")
END = re.compile(r"<!-- generated:end ([a-z0-9-]+) -->")
ORDERED_ITEM = re.compile(r"^(\s*)\d+[.)](\s)")
LIST_ITEM = re.compile(r"^\s*(?:\d+[.)]|[-*+])\s")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
DISPLAY_MATH = re.compile(r"\$\$.*?\$\$", re.S)
INLINE_MATH = re.compile(r"\$[^$\n]+\$")
INLINE_CODE = re.compile(r"`[^`\n]*`")
FOOTNOTE_REF = re.compile(r"\[\^[^\]\n]*\]")
PAPER_LINK = re.compile(r"\[[^\]\n]*\]\([^)\s]*papers/[^)\s]*\.md[^)\n]*\)")
FOOTNOTE_DEF = re.compile(r"\[\^([A-Za-z0-9_]+)\]: \[`\1`\]\([^)\s]+\)\.?")  # written by the build
LINK = re.compile(r"\[([^\]\n]*)\]\([^)\n]*\)")
ET_AL = re.compile(r"\bet\.?\s+al\b", re.I)
ARXIV = re.compile(r"(?<![\d.])\d{4}\.\d{4,5}(?:v\d+)?(?!\d)")
LISTED_LINE = re.compile(r"\bListed from \d+ papers?\b|^\W*Listed from\b")
DIGITS = re.compile(r"\d+(?:[.,]\d+)*")


class Finding(NamedTuple):
    line: int  # the line in the page's file; 0 when the finding is about the page as a whole
    message: str


def page_kind(wiki_dir: Path, path: Path) -> str | None:
    """`problem`, `role` or `block` for a shared page of `wiki_dir`; None for any other file, an index or the taxonomy
    page."""
    try:
        parts = path.resolve().relative_to(wiki_dir.resolve()).parts
    except ValueError:
        return None
    if not parts[-1].endswith(".md") or parts[-1] == "index.md":
        return None
    if len(parts) == 3 and parts[0] == "problems":
        return None if parts[-1] == "taxonomy.md" else "problem"
    if len(parts) == 3 and parts[0] == "components" and parts[1] in ("roles", "blocks"):
        return parts[1][:-1]
    return None


def shared_pages(wiki_dir: Path) -> list[Path]:
    paths = [*wiki_dir.glob("problems/*/*.md"), *wiki_dir.glob("components/roles/*.md")]
    paths += wiki_dir.glob("components/blocks/*.md")
    return sorted(p for p in paths if page_kind(wiki_dir, p))


def read_page(path: Path) -> tuple[dict, str, int]:
    """The frontmatter, the body and the number of lines before the body. Front matter that does not parse stops with
    a message that names the page (`SystemExit`, as the builder's does)."""
    text = path.read_text(encoding="utf-8")
    fm_text, body = wiki.split_frontmatter(text)
    fm = wiki.parse_frontmatter(fm_text, path)
    if not isinstance(fm, dict):
        raise SystemExit(f"{path}: frontmatter is not a mapping")
    return fm, body, text[: len(text) - len(body)].count("\n")


def generated_at(fm: dict) -> datetime | str | None:
    """The page's `generated.at` as a time with an offset; a string names what is wrong; None when it is missing."""
    generated = fm.get("generated")
    if generated is not None and not isinstance(generated, dict):
        return f"`generated` is not a mapping with `by` and `at`: {generated!r}"
    value = (generated or {}).get("at")
    if value is None:
        return None
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value)
        except ValueError:
            return f"`generated.at` is not an ISO 8601 time: {value!r}"
    if not isinstance(value, datetime):
        return f"`generated.at` is not a time with an offset: {value!r}"
    if value.tzinfo is None:
        return f"`generated.at` has no offset: {value.isoformat()}"
    return value


class Scan(NamedTuple):
    h2: list[tuple[int, str]]  # the `##` headings: line, title
    blocks: list[tuple[str, str, int]]  # the generated blocks: name, the `##` section it is in, line
    hand: list[str]  # the body's lines, blank where the line is not hand-written, so that a line keeps its number
    unclosed: list[tuple[int, str]]  # a code fence or generated block that is never closed: line, what
    title_lines: set[int]  # the lines of a level-1 heading (the page's title)


def scan(body: str) -> Scan:
    """Walk the body once. Text in a code fence or a generated block, and a `##` heading, is not hand-written; the title
    of any other heading is."""
    h2: list[tuple[int, str]] = []
    blocks: list[tuple[str, str, int]] = []
    hand: list[str] = []
    fence: tuple[str, int, int] | None = None  # the fence's character, length and line
    inside: tuple[str, int] | None = None  # the generated block's name and line
    section = ""
    title_lines: set[int] = set()
    for n, line in enumerate(body.split("\n"), 1):
        text = line
        if fence:
            text = ""
            if (
                (m := FENCE.match(line))
                and m.group(1)[0] == fence[0]
                and len(m.group(1)) >= fence[1]
                and not m.group(2).strip()
            ):
                fence = None
        elif inside:
            text = ""
            if (m := END.search(line)) and m.group(1) == inside[0]:
                inside = None
        elif m := FENCE.match(line):
            fence, text = (m.group(1)[0], len(m.group(1)), n), ""
        elif m := BEGIN.search(line):
            blocks.append((m.group(1), section, n))
            text = ""
            ends = END.search(line, m.end())
            if not (ends and ends.group(1) == m.group(1)):
                inside = (m.group(1), n)
        elif m := HEADING.match(line):
            text = m.group(2)
            if len(m.group(1)) == 1:
                title_lines.add(n)
            if len(m.group(1)) == 2:
                section, text = m.group(2), ""
                h2.append((n, section))
        hand.append(text)
    unclosed = []
    if fence:
        unclosed.append((fence[2], "a code fence that is never closed"))
    if inside:
        unclosed.append((inside[1], f"the generated block `{inside[0]}` is never closed"))
    return Scan(h2, blocks, hand, unclosed, title_lines)


def blank_keeping_lines(match: re.Match) -> str:
    return "\n" * match.group().count("\n")


NAMES_FILE = ROOT / "nco" / "shared_text_names.yaml"


def allowed_names() -> list[str]:
    """The names the digit rule lets through (`nco/shared_text_names.yaml`): exact strings that hold a digit."""
    if not NAMES_FILE.is_file():
        return []
    where = NAMES_FILE.name
    try:
        data = yaml.safe_load(NAMES_FILE.read_text(encoding="utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError, OSError) as error:
        raise SystemExit(f"{where} cannot be read: {error}") from error
    names = [] if data is None else data.get("names") if isinstance(data, dict) else "?"
    names = [] if names is None else names
    if not isinstance(names, list) or not all(
        isinstance(n, str) and re.search(r"\d", n) and re.search(r"[^\W\d_]", n) for n in names
    ):
        raise SystemExit(f"{where}: `names:` is a list of strings, each holding a digit and a letter")
    return names


def without_names(text: str, names: list[str] | None) -> str:
    """`text` without the allowed names, each matched as a whole word (never inside a longer word or number)."""
    for name in sorted(names or [], key=len, reverse=True):
        text = re.sub(rf"(?<![\w-]){re.escape(name)}(?![\w-])", " ", text)
    return text


def listed_sources() -> dict[str, str]:
    """The source address of each listed entry of the repository, by key."""
    out: dict[str, str] = {}
    for name in ("listed.yaml", "listed-benchmarks.yaml"):
        path = ROOT / "content" / "meta" / name
        entries = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else None
        out |= {
            str(e["key"]): str(e["source"])
            for e in entries or []
            if isinstance(e, dict) and "key" in e and "source" in e
        }
    return out


def hand_text(hand: list[str], sources: dict[str, str] | None = None) -> tuple[list[str], list[str]]:
    """The hand-written lines twice: once for the digit rule (link targets gone) and once for the arXiv rule (link
    targets kept). Formulas, inline code, footnote references and links into `papers/` are gone from both, and so is a
    key linked to exactly the source of its listed entry, which the build sets (rule (c) of the link policy)."""
    joined = "\n".join(hand)
    for key, source in (sources or {}).items():
        joined = re.sub(rf"(?<!!)\[`{re.escape(key)}`\]\({re.escape(source)}\)", "", joined)
    text = DISPLAY_MATH.sub(blank_keeping_lines, joined)
    for pattern in (INLINE_MATH, INLINE_CODE):
        text = pattern.sub(" ", text)
    text = PAPER_LINK.sub("", FOOTNOTE_REF.sub("", text))
    return LINK.sub(r"\1", text).split("\n"), text.split("\n")


def check_page(
    path: Path,
    kind: str,
    now: datetime | None = None,
    sources: dict[str, str] | None = None,
    names: list[str] | None = None,
) -> list[Finding]:
    """Every finding of 4.10 for one page: `kind` is `problem`, `role` or `block`. The verdict depends on the page and
    on the two lists given (`sources` of the listed entries, `names` the digit rule lets through), never on which papers
    the wiki has: a page gives the same verdict with no paper and with many."""
    now = now or datetime.now(UTC)
    fm, body, before = read_page(path)
    stem = path.stem
    found: list[Finding] = []

    def fail(line: int, message: str) -> None:
        found.append(Finding(line + before if line else 0, message))

    when = generated_at(fm)
    if when is None:
        fail(0, "no `generated.at` in the frontmatter")
    elif isinstance(when, str):
        fail(0, when)
    elif when > now:
        fail(0, f"`generated.at` {when.isoformat()} is in the future")

    h2, blocks, hand, unclosed, title_lines = scan(body)
    body_lines = body.split("\n")
    for line, what in unclosed:
        fail(line, what)
    titles = [t for _, t in h2]
    want = list(HEADINGS[kind])
    if kind == "problem":
        want.append(RESULTS)
    allowed = [want]
    if titles not in allowed:
        line = h2[0][0] if h2 else 0
        said = " or ".join(", ".join(f"`## {t}`" for t in a) for a in allowed)
        fail(line, f"the `##` headings are {', '.join(f'`## {t}`' for t in titles) or 'none'}; 4.10 wants {said}")

    in_papers = [name for name, section, _ in blocks if section == "Papers"]
    if in_papers[:1] != ["text-check"]:
        fail(0, "`text-check` is not the first block under `## Papers`")
    if kind == "problem":
        described, problem = f"described-problem-{stem}", f"problem-{stem}"
        if described not in in_papers:
            fail(0, f"no `{described}` block under `## Papers`")
        if problem not in in_papers:
            fail(0, f"no `{problem}` block under `## Papers`, after `{described}`")
        if described in in_papers and problem in in_papers and in_papers.index(problem) < in_papers.index(described):
            fail(0, f"`{problem}` comes before `{described}`")
        setups = f"setups-{stem}"
        if not any(name == setups and section == RESULTS for name, section, _ in blocks):
            fail(0, f"no `{setups}` block under `## {RESULTS}`")
        for name, section, line in blocks:
            if section == RESULTS and name != setups:
                fail(
                    line, f"`{name}` under `## {RESULTS}`: only `{setups}` goes there, and it writes the whole section"
                )
        for i, (start, title) in enumerate(h2):
            if title != RESULTS:
                continue
            end = h2[i + 1][0] - 1 if i + 1 < len(h2) else len(body_lines)
            section = "\n".join(body_lines[start:end])
            rest = re.sub(
                rf"^<!-- generated:begin {re.escape(setups)} -->$.*?^<!-- generated:end {re.escape(setups)} -->$",
                "",
                section,
                flags=re.S | re.M,
            )
            for line in rest.split("\n"):
                if line.strip() and not FOOTNOTE_DEF.fullmatch(line.strip()):
                    fail(
                        start + 1,
                        f"`## {RESULTS}` holds only `{setups}` (and its footnotes), and not: {line.strip()[:60]}",
                    )
                    break
    elif not in_papers:
        fail(0, "no generated block under `## Papers`")

    digit_lines, arxiv_lines = hand_text(hand, sources)
    joined = "\n".join(arxiv_lines)
    for m in ET_AL.finditer(joined):
        fail(joined.count("\n", 0, m.start()) + 1, "`et al.` in the hand-written text")
    for i, raw in enumerate(hand):
        n = i + 1
        if LISTED_LINE.search(raw):
            fail(n, 'a hand-written "Listed from N papers" line: the build writes it')
        if found_ids := ARXIV.findall(arxiv_lines[i]):
            fail(n, f"an arXiv number in the hand-written text: {', '.join(found_ids)}")
        text = without_names(digit_lines[i], names)
        if ORDERED_ITEM.match(text) and (
            i == 0 or not hand[i - 1].strip() or LIST_ITEM.match(hand[i - 1]) or hand[i - 1][0].isspace()
        ):
            text = ORDERED_ITEM.sub(r"\1\2", text)  # a list marker, not a number; not at the start of a wrapped line
        if (digits := DIGITS.findall(text)) and n not in title_lines:
            shown = ", ".join(digits)
            fail(n, f"a digit in the hand-written text: {shown}")
    return found


def run(wiki_dir: Path, pages: list[Path], now: datetime | None = None) -> int:
    sources = listed_sources()
    try:
        names = allowed_names()
    except SystemExit as error:
        print(error.code, file=sys.stderr)
        return 2
    explicit = bool(pages)
    if explicit:
        for p in pages:
            if page_kind(wiki_dir, p) is None:
                print(f"{p}: not a problem, role or block page of {wiki_dir}", file=sys.stderr)
                return 2
    else:
        pages = shared_pages(wiki_dir)
    checked = failed = 0
    for path in pages:
        kind = page_kind(wiki_dir, path)
        where = path.resolve().relative_to(ROOT).as_posix() if path.resolve().is_relative_to(ROOT) else str(path)
        try:
            fm, _, _ = read_page(path)
            if not explicit:
                when = generated_at(fm)
                if isinstance(when, datetime) and when < RULE_FROM:
                    continue
            findings = check_page(path, kind, now, sources, names)
        except (SystemExit, UnicodeDecodeError) as error:  # this page fails, the others are still checked
            what = str(error.code) if isinstance(error, SystemExit) else f"{where} is not UTF-8 text"
            findings = [Finding(0, what)]
        checked += 1
        for f in sorted(findings, key=lambda f: f.line):
            print(f"{where}:{f.line or 1}: FAIL: {f.message}")
        failed += bool(findings)
    if not checked:
        print(
            "No shared page falls under 4.10 yet: none has a `generated.at` from the merge of rule 1.28 "
            f"({RULE_FROM.isoformat()}) on."
        )
    else:
        print(f"{checked} shared page(s) checked, {failed} failed.")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "pages", nargs="*", type=Path, help="pages to check whatever their date (default: every page of 4.10)"
    )
    ap.add_argument("--wiki", type=Path, default=WIKI, help="the folder with papers/, problems/ and components/")
    args = ap.parse_args(argv)
    return run(args.wiki, args.pages)


if __name__ == "__main__":
    raise SystemExit(main())
