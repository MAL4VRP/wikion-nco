"""List the shared pages whose text is due to be checked again, the most overtaken first (nco/rules 4.10).

    uv run python nco/tools/list_rechecks.py [--wiki DIR]

Reads the `text-check` line that the build writes on each problem, component-role and component-block page. First the
pages with no check that counts, then those with the most papers added or changed since their last check, the oldest
check first among equals. A page checked with no paper since is not listed. A maintainer picks from the list which
pages to have validated again; nothing runs this by itself, and it changes no file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
BLOCK = re.compile(r"<!-- generated:begin text-check -->\n(.*?)\n<!-- generated:end text-check -->", re.S)
CHECKED = re.compile(r"Text last checked (\d{4}-\d\d-\d\d) by ")
SINCE = " Papers added or changed since: "


def read_line(line: str) -> tuple[str | None, int]:
    """The date of the last check that counts (None when there is none) and the number of papers since."""
    date = CHECKED.match(line)
    if not date:
        return None, 0
    _, _, since = line.partition(SINCE)
    # each paper is one Markdown link
    return date[1], len(re.findall(r"\]\(", since))


def due(wiki: Path) -> list[tuple[str, str | None, int]]:
    """(page, date of the last check, papers since) for each page to check again, in the order to take them."""
    found = []
    for path in sorted(wiki.rglob("*.md")):
        block = BLOCK.search(path.read_text(encoding="utf-8"))
        if not block:
            continue
        date, since = read_line(block[1].strip())
        if date is None or since:
            found.append((path.relative_to(wiki).as_posix(), date, since))
    return sorted(found, key=lambda row: (row[1] is not None, -row[2], row[1] or "", row[0]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--wiki", type=Path, default=ROOT / "content" / "wiki")
    rows = due(parser.parse_args(argv).wiki)
    for page, date, since in rows:
        print(f"{page}: " + (f"checked {date}, {since} paper(s) since" if date else "no check that counts"))
    print(f"{len(rows)} page(s) to check again")
    return 0


if __name__ == "__main__":
    sys.exit(main())
