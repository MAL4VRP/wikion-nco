"""Reads the printed results of tests/check_docs.sh for the site's "What the wiki checks" table.

The script prints a group name on its own line, then one indented line per check: `  ok    text`, `  FAIL  text` or `  warn  text`.
"""

import re


def parse_checks(output: str) -> list[dict]:
    """[{name, items: [{state, text}]}] for every group with at least one check; stops when not a single check can be read."""
    groups, current = [], None
    for line in output.splitlines():
        match = re.match(r"^\s{2}(ok|FAIL|warn\w*)\s+(.*)$", line)
        if match and current is not None:
            current["items"].append({"state": match.group(1), "text": match.group(2)})
        elif line and not line.startswith((" ", "All checks", "FAILED")):
            current = {"name": line.strip(), "items": []}
            groups.append(current)
    groups = [g for g in groups if g["items"]]
    if not groups:
        raise SystemExit(
            "no check results could be read from the output of tests/check_docs.sh: its format changed, or it did not run. "
            "Update frontend/tools/check_output.py."
        )
    return groups
