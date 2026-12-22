"""Reads the checklist's list of what the wiki's checks leave to a person, for the site's "What the wiki checks" table.

The list follows the sentence `These items are still checked by hand:` in core/rules/verification-checklist.md, one `- ` item
per entry, a continued item indented by two spaces.
"""

import re

SENTENCE = "These items are still checked by hand:"


def hand_checked(checklist: str) -> list[str]:
    """The items of the list; stops when the sentence or its items cannot be found, so that the site does not drop the list."""
    match = re.search(re.escape(SENTENCE) + r"\n((?:- .*\n(?:  .*\n)*|\n)+)", checklist)
    items = []
    if match:
        items = [re.sub(r"\s+", " ", b).strip("- ").strip(";. ") for b in re.split(r"\n- ", "\n" + match.group(1)) if b.strip()]
    if not items:
        raise SystemExit(f"no items checked by hand: core/rules/verification-checklist.md has no list after '{SENTENCE}'")
    return items
