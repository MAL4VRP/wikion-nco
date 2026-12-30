"""Check the paper pages against "Writing for the reader" (4.12 of core/rules/wiki-structure.md).

    uv run python core/tools/check_writing.py [--wiki DIR] [PAGE ...]

With no PAGE it checks every page of `papers/` whose `generated.at` is not earlier than the rule; with PAGEs it checks
those, whatever their date. `--wiki` is the folder that holds `papers/` (default `content/wiki`).

It fails a page whose first `##` section is not `## Summary`, or whose summary has no text or more than MAX_WORDS words.
It only notes an abbreviation used twice or more that the page never spells out and that the topic's list of known
abbreviations does not have: a program cannot tell the name of a method from an abbreviation. It cannot see whether one
concept has two names, whether a subject is in two places, or whether the summary is right: the writer and the validator
do. Exit 0 when no page fails (notes do not count), 1 when one does, 2 when a PAGE or the list cannot be read.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
RULE_FROM = datetime(2026, 12, 31, tzinfo=UTC)  # older pages stay as they are until their content changes
MAX_WORDS = 200

FENCE = re.compile(r"^\s*(```|~~~).*?^\s*\1[^\n]*$", re.S | re.M)
NOT_TEXT = re.compile(
    r"<!--.*?-->|\$\$.*?\$\$|\$[^$\n]+\$|`[^`\n]*`|\[\^[^\]\n]*\]|(?<=\])\([^)\n]*\)|https?://\S+", re.S
)
HEADING = re.compile(r"^## +(.+?)\s*$", re.M)
ABBREVIATION = re.compile(r"(?<![\w-])([A-Z][A-Z]+)(?:s|\d+)?(?![\w-])")


def split_page(text: str) -> tuple[dict, str]:
    """The front matter and the body of a page."""
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.M)
    if len(parts) != 3 or parts[0].strip():
        raise ValueError("no front matter")
    meta = yaml.safe_load(parts[1])
    if not isinstance(meta, dict):
        raise ValueError("front matter is not a mapping")
    return meta, parts[2]


def hand_text(body: str) -> str:
    """The body without code, formulas, comments, footnote marks and link targets."""
    return NOT_TEXT.sub(" ", FENCE.sub(" ", body))


def summary_faults(body: str) -> list[str]:
    """What is wrong with the summary; an empty list when nothing is."""
    text = FENCE.sub(" ", body)
    headings = list(HEADING.finditer(text))
    if not headings or headings[0][1] != "Summary":
        return ["the first `##` section is not `## Summary`"]
    end = headings[1].start() if len(headings) > 1 else len(text)
    words = len(re.findall(r"\w[\w'-]*", hand_text(text[headings[0].end() : end])))
    if not words:
        return ["`## Summary` has no text"]
    return [f"`## Summary` has {words} words, more than {MAX_WORDS}"] if words > MAX_WORDS else []


def undefined_abbreviations(body: str, title: str, known: set[str]) -> list[str]:
    """Abbreviations used twice or more and never spelled out, as `Long Form (LF)` or `LF (long form)`."""
    text = hand_text(body)
    counts = Counter(ABBREVIATION.findall(text))
    names = set(ABBREVIATION.findall(title)) | known
    return sorted(
        a
        for a, n in counts.items()
        if n > 1 and a not in names and not re.search(rf"\w[\w*_]* \(\**{a}s?\b|\b{a}s?\** \([^()]*[a-z]{{3}}", text)
    )


def known_abbreviations() -> set[str]:
    """The abbreviations of the topic that a page need not spell out."""
    topic = yaml.safe_load((ROOT / "wikion.yaml").read_text(encoding="utf-8"))["topic"]
    known = yaml.safe_load((ROOT / topic / "known_abbreviations.yaml").read_text(encoding="utf-8"))
    if not isinstance(known, dict) or not all(isinstance(v, str) for v in known.values()):
        raise ValueError("known_abbreviations.yaml: needs `ABBREVIATION: long form` lines")
    return set(known)


def applies(meta: dict) -> bool:
    """Whether the page was written, or its content changed, from the rule on. An unreadable date counts as new."""
    generated = meta.get("generated") or {}
    if not isinstance(generated, dict):
        raise ValueError("`generated` is not a mapping")
    at = generated.get("at")
    try:
        at = at if isinstance(at, datetime) else datetime.fromisoformat(str(at))
    except ValueError:
        return True
    return (at if at.tzinfo else at.replace(tzinfo=UTC)) >= RULE_FROM


def main(argv: list[str] | None = None) -> int:
    """Check the pages and print the result; the exit code is in the docstring of the file."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pages", nargs="*", type=Path)
    parser.add_argument("--wiki", type=Path, default=ROOT / "content" / "wiki")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    checked = failed = 0
    try:
        known = known_abbreviations()
        for page in args.pages or sorted((args.wiki / "papers").glob("*.md")):
            if page.name == "index.md":
                continue
            try:
                meta, body = split_page(page.read_text(encoding="utf-8"))
                if not args.pages and not applies(meta):
                    continue
            except (ValueError, yaml.YAMLError) as error:
                raise ValueError(f"{page.name}: {error}") from error
            checked += 1
            faults = summary_faults(body)
            failed += bool(faults)
            for fault in faults:
                print(f"FAIL {page.name}: {fault}")
            if missing := undefined_abbreviations(body, str(meta.get("title", "")), known):
                print(f"note {page.name}: never spelled out, unless they are names: {', '.join(missing)}")
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"cannot check: {error}", file=sys.stderr)
        return 2
    print(f"{checked} paper page(s) checked, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
