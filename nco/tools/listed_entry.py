"""The listed entry (nco/rules/wiki-structure.md 4.8) that a paper page could become when the paper is moved down.

A paper page holds every field of its entry but `checked`, which is the check made on the entry. These helpers make the
entry from the page; `export_listed.py` writes drafts from them and the build uses them to refuse a page from which no
entry can be made (4.8, "Moving down").
"""

from __future__ import annotations

import re

TODO = "TODO"
ARXIV_PAGE = re.compile(r"^https://arxiv\.org/abs/(\d{4}\.\d{4,5})(?:v(\d+))?$")
VERSION = re.compile(r"(?<![A-Za-z])v(\d+)\b")
# What a page puts after the authors in the brackets of its title: ", NeurIPS 2015", ", arXiv 2026" or ", 2025".
VENUE_AND_YEAR = re.compile(r",\s*(?:[A-Za-z]+\s+)?\d{4}\)$")
# The entry's `checked`, for a page whose entry is only tried: the build writes no entry and records no check.
STAND_IN_CHECK = {"by": "stand-in/stand-in", "at": "2026-01-01T00:00:00+00:00"}
# `by` values the tools fill in to try an entry; the build refuses them in a file
STAND_INS = frozenset({STAND_IN_CHECK["by"], "draft/draft"})


def is_todo(value) -> bool:
    return not isinstance(value, str) or not value.strip() or re.match(r"todo\b", value.strip(), re.I) is not None


def arxiv_source(fm: dict) -> dict | None:
    """The page's source entry that is an arXiv page, or None."""
    for src in fm.get("sources") or []:
        if ARXIV_PAGE.match(str(src.get("resource", ""))):
            return src
    return None


def source_address(fm: dict) -> str:
    """The https address of the arXiv version the page read, or `TODO` when the page does not say which version, or
    its address and its title name different ones."""
    src = arxiv_source(fm)
    if src is None:
        return TODO
    page = ARXIV_PAGE.match(src["resource"])
    in_title = VERSION.search(str(src.get("title", "")))
    versions = {v for v in (page.group(2), in_title.group(1) if in_title else None) if v}
    if len(versions) != 1:
        return TODO
    return f"https://arxiv.org/abs/{page.group(1)}v{versions.pop()}"


def entry_title(title: str) -> str:
    """The title of an entry (4.8): the page's title with the venue and the year dropped from the brackets."""
    return VENUE_AND_YEAR.sub(")", title.strip())


def entry_from_page(key: str, fm: dict, facet_names: tuple[str, ...], problems: list[str], checked: dict) -> dict:
    """One entry. `described_in` is the page's, or a `TODO` for each problem when the page has none."""
    if not isinstance(fm.get("title"), str):
        raise ValueError("a page has a title")
    return {
        "key": key,
        "title": entry_title(str(fm["title"])),
        "year": int(key.rsplit("_", 1)[1]),
        "source": source_address(fm),
        "facets": {name: fm["facets"][name] for name in facet_names if name in fm["facets"]},
        "described_in": fm.get("described_in") or dict.fromkeys(problems, TODO),
        "checked": checked,
    }
