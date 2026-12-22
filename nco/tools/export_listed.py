"""Draft the listed-paper entries (`content/meta/listed.yaml`, nco/rules/wiki-structure.md 4.8) from the paper pages.

    uv run python nco/tools/export_listed.py [--exclude KEY ...] [--out DRAFT.yaml [--force]]
    uv run python nco/tools/export_listed.py --check DRAFT.yaml

For each processed paper page except the excluded keys (always `RLOPTW_Gama_2021`, a paper the public wiki keeps as a
page, and any `--exclude`; `--include-all` drops the default), write an entry with the page's `key`, `title` (the
authors in brackets, without the venue and the year: 4.8) and `facets` (the fields an entry may hold), the year of the
key and the arXiv address of the version read. Two things may not be on a page and are left as `TODO`:

- `described_in`: the section of the source that states each problem. It is the page's own `described_in` where the
  page has one, and `TODO` for each problem where it has not.
- `checked`: `by` and `at` of the validator's check against the source. A page's own `verified` is not that check:
  it was made on the page, not on the entry. (Only when a page is moved down does a
  maintainer fill it from the page's: `nco/workflows/paper-steps.md`, "Removing a paper".)

The draft goes to standard output, or to `--out` (which refuses to overwrite a file without `--force`: the file may
hold values a person filled in). The builder does not read it, and would refuse a `TODO`. A person or an agent
replaces each `TODO` after reading the source, then moves the entry into `content/meta/listed.yaml`, where the builder
checks every field. Notes on standard error name what the draft cannot say: no arXiv version, a version that the
address and the title state differently, a year of the version read that is not the key's, no `verified` on the page,
and an entry that the builder would refuse with every `TODO` filled in. `--check FILE` lists the `TODO`s left in a
draft, and runs the builder's check on each entry that has none; it exits 1 while a `TODO` is left or an entry is
refused."""

from __future__ import annotations

import argparse
import copy
import re
import sys
from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
sys.path.insert(0, str(ROOT))
from nco.tools import build_views as wiki  # noqa: E402
from nco.tools.listed_entry import (  # noqa: E402, F401  (the names the tests and callers use)
    ARXIV_PAGE,
    TODO,
    VENUE_AND_YEAR,
    VERSION,
    arxiv_source,
    entry_from_page,
    entry_title,
    is_todo,
    source_address,
)

DEFAULT_EXCLUDE = ("RLOPTW_Gama_2021",)
YEAR = re.compile(r"\b(?:19|20)\d{2}\b")


def draft_entry(key: str, fm: dict) -> dict:
    """One entry, with `TODO` where the page does not hold the value (`checked` always, `described_in` when the page
    has none)."""
    return entry_from_page(key, fm, wiki.LISTED_FACETS, wiki.facet(fm, ("problems",)), {"by": TODO, "at": TODO})


def todos(entry: dict) -> list[str]:
    """The fields of an entry that still say `TODO` (or hold nothing)."""
    found = ["source"] if is_todo(entry.get("source")) else []
    found += [f"described_in.{p}" for p, v in (entry.get("described_in") or {}).items() if is_todo(v)]
    checked = entry.get("checked") or {}
    found += [f"checked.{k}" for k in ("by", "at") if is_todo(checked.get(k))]
    return found


def refusal(entry: dict) -> str | None:
    """What the builder's check says about the entry with every `TODO` filled in, or None when it takes it."""
    filled = copy.deepcopy(entry)
    if is_todo(filled.get("source")):
        filled["source"] = "https://arxiv.org/abs/0000.00000v1"
    filled["described_in"] = dict.fromkeys(filled.get("described_in") or {}, "§0")
    filled["checked"] = {"by": "draft/draft", "at": "2026-01-01T00:00:00+00:00"}
    try:
        wiki.check_listed_entry("listed.yaml", filled)
    except SystemExit as stop:
        return str(stop.code)
    return None


def notes(fm: dict, entry: dict) -> list[str]:
    """What the draft cannot say, for a person to settle before the entry is filled in."""
    found = []
    if entry["source"] == TODO:
        found.append("no arXiv version, or two different versions, in the page's sources: `source` is a TODO")
    src = arxiv_source(fm)
    years = {int(y) for y in YEAR.findall(str(src.get("title", "")))} if src else set()
    if years and entry["year"] not in years:
        found.append(
            f"the key's year {entry['year']} is not a year in the source title ({sorted(years)}); "
            "4.8 says the year of the version read"
        )
    if not fm.get("verified"):
        found.append(f"no `verified` on the page (status {fm.get('status')}): no second check of the page")
    if (why := refusal(entry)) is not None:
        found.append(f"the builder would refuse it even with every TODO filled in: {why}")
    return found


def draft(papers: dict[str, dict], exclude: tuple[str, ...] = DEFAULT_EXCLUDE) -> list[dict]:
    """Entries for every paper but the excluded ones, in key order."""
    return [draft_entry(key, fm) for key, fm in sorted(papers.items()) if key not in exclude]


def dump(entries: list[dict]) -> str:
    return yaml.safe_dump(entries, sort_keys=False, allow_unicode=True, width=120)


def check(path: Path) -> int:
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    bad = 0
    for e in entries:
        left = todos(e)
        if left:
            print(f"{e['key']}: {', '.join(left)}")
        elif (why := wiki_refusal(e)) is not None:
            print(f"{e['key']}: refused by the builder: {why}")
        else:
            continue
        bad += 1
    print(f"{len(entries)} entries, {bad} to finish")
    return 1 if bad else 0


def wiki_refusal(entry: dict) -> str | None:
    """The builder's check on the entry as it stands (no stand-ins)."""
    try:
        wiki.check_listed_entry("listed.yaml", entry)
    except SystemExit as stop:
        return str(stop.code)
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--exclude", action="append", default=[], metavar="KEY", help="another paper key to leave out")
    parser.add_argument("--include-all", action="store_true", help="do not leave out the default key")
    parser.add_argument("--out", type=Path, default=None, help="write the draft here instead of standard output")
    parser.add_argument("--force", action="store_true", help="let --out overwrite a file")
    parser.add_argument("--check", type=Path, default=None, metavar="FILE", help="list what is left in a draft")
    args = parser.parse_args(argv)
    if args.check:
        return check(args.check)
    if args.out and args.out.exists() and not args.force:
        print(f"{args.out} exists: it may hold values filled in by hand; use --force to overwrite", file=sys.stderr)
        return 2
    papers = wiki.load_papers()
    exclude = (() if args.include_all else DEFAULT_EXCLUDE) + tuple(args.exclude)
    entries = draft(papers, exclude)
    for e in entries:
        for note in notes(papers[e["key"]], e):
            print(f"{e['key']}: {note}", file=sys.stderr)
    text = dump(entries)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(f"{len(entries)} draft entries written to {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
