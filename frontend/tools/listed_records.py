"""What the site takes from the listed papers and listed benchmarks (nco/rules/wiki-structure.md 4.8 and 4.9).

Both kinds have an entry and no page. The site shows them only as listed: a link to the source, their tags, and what each
still needs. A listed paper counts toward a block page the way `papers-to-add` counts it (nco/tools/build_views.py): from
the second user on, a block has a page, whoever the users are.
"""

from collections import Counter
from pathlib import Path

from benchmark_records import problems_and_domains
from nco.tools import build_views as wiki


def blocks_of(facets_holder):
    """The building blocks a paper or entry uses, once each, `n-a` and `not-stated` left out."""
    values = (wiki.facet(facets_holder, ("components", role)) for role in wiki.COMPONENT_ROLES)
    return list(dict.fromkeys(b for vs in values for b in vs if b not in ("n-a", wiki.NOT_STATED)))


def block_users(papers, listed):
    """How many papers (processed or listed) use each block."""
    return Counter(b for holder in [*papers, *listed] for b in blocks_of(holder))


def listed_paper(entry, users, blocks_dir=None):
    """One listed paper: its tags, source and the block pages it would still need."""
    blocks_dir = Path(blocks_dir or wiki.BLOCKS)
    blocks = blocks_of(entry)
    missing = [b for b in blocks if users[b] > 1 and b not in wiki.NO_BLOCK_PAGE and not (blocks_dir / f"{b}.md").exists()]
    return {
        "key": entry["key"], "title": entry["title"], "year": entry["year"], "source": entry["source"],
        "facets": entry["facets"], "described_in": entry["described_in"], "blocks": blocks, "missing_blocks": missing,
    }


def listed_benchmark(entry, environments):
    """One listed benchmark or library. `environments` is the resolved list the registry holds: {name, page or None}."""
    problems, domains = problems_and_domains(environments)
    return {
        "key": entry["key"], "title": entry["title"], "year": entry["year"], "source": entry["source"],
        "contrib": [c for c in entry["contrib"] if c in ("library", "dataset")], "all_contrib": list(entry["contrib"]),
        "problems": problems, "domains": domains,
        "problem_names": {p: wiki.PROBLEM_NAMES[p]["name"] for p in problems if p in wiki.PROBLEM_NAMES},
        "stated_in": entry["stated_in"], "read": entry["read"],
    }
