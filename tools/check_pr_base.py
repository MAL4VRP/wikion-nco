"""Check that reviewed work reaches `main`.

A pull request stacked on another branch can be merged into that branch instead of `main`; its commits then stay off
`main` although the PR shows "merged" and its issue gets closed.

Modes:
    PR_BASE=<base> PR_HEAD_REF=<branch> PR_HEAD_SHA=<sha> PR_MERGED=true|false python tools/check_pr_base.py
        One pull request, from the environment (set by .github/workflows/pr-base.yml; titles and bodies are never
        read). An open non-paper PR whose base is not `main` gets a warning (exit 0): retarget it before merging. A
        merged PR whose head commit is not on `origin/main` fails (exit 1): open the follow-up PR.
    python tools/check_pr_base.py --audit [--limit N]
        Every recently merged PR of the repository (through `gh`) whose head commit is not on `origin/main`;
        exit 1 if there is one. Run it locally after merging a stack (`git fetch origin` first).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass

MAIN = "main"


@dataclass
class Verdict:
    """The outcome for one pull request: `level` is ok, warning or error."""

    level: str
    message: str


def judge(base: str, head_ref: str, merged: bool, on_main: bool | None) -> Verdict:
    """Decide for one pull request. `on_main` tells whether its head commit is an ancestor of origin/main."""
    if merged:
        if on_main:
            return Verdict("ok", "merged and its commits are on main")
        return Verdict(
            "error",
            f"merged into `{base}`, but its commits are not on `{MAIN}`: open a follow-up PR from `{base}` "
            f"(or from this PR's branch) into `{MAIN}`, and keep its issue open until that PR is merged "
            "(core/workflows/pull-request-review.md, section 3)",
        )
    if base == MAIN:
        return Verdict("ok", f"targets {MAIN}")
    if head_ref.startswith("paper/"):
        return Verdict("error", f"a paper PR must target `{MAIN}` (core/workflows/pull-request-review.md, section 3)")
    return Verdict(
        "warning",
        f"stacked on `{base}`: change the base to `{MAIN}` before merging, or this work will not reach `{MAIN}` "
        "(core/workflows/pull-request-review.md, section 3)",
    )


def is_on(sha: str, branch: str) -> bool:
    """Whether `sha` is an ancestor of origin/<branch> (needs the history, e.g. `fetch-depth: 0` in CI). False when the
    branch does not exist."""
    command = ["git", "merge-base", "--is-ancestor", sha, f"origin/{branch}"]
    return subprocess.run(command, check=False, capture_output=True).returncode == 0


def single() -> int:
    """Judge the pull request described by the PR_* environment variables."""
    merged = os.environ.get("PR_MERGED", "false") == "true"
    sha = os.environ["PR_HEAD_SHA"]
    verdict = judge(
        os.environ["PR_BASE"], os.environ.get("PR_HEAD_REF", ""), merged, is_on(sha, MAIN) if merged else None
    )
    print(f"{verdict.level}: {verdict.message}")
    return 1 if verdict.level == "error" else 0


def audit(limit: int) -> int:
    """List the merged pull requests whose head commits never reached origin/main."""
    out = subprocess.run(
        [
            "gh",
            "pr",
            "list",
            "--state",
            "merged",
            "--limit",
            str(limit),
            "--json",
            "number,baseRefName,headRefName,headRefOid",
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    off_main = [pr for pr in json.loads(out) if not is_on(pr["headRefOid"], MAIN)]
    for pr in off_main:
        print(f"#{pr['number']}: merged into `{pr['baseRefName']}`, head {pr['headRefOid'][:7]} is not on {MAIN}")
    print(f"{len(off_main)} merged PR(s) whose commits are not on {MAIN}")
    return 1 if off_main else 0


def main() -> int:
    """Run the audit or the single-PR check."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--audit", action="store_true", help="check every recently merged PR through gh")
    ap.add_argument("--limit", type=int, default=50, help="how many merged PRs the audit reads")
    args = ap.parse_args()
    return audit(args.limit) if args.audit else single()


if __name__ == "__main__":
    sys.exit(main())
