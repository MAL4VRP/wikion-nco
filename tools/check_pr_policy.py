"""Check the paper-PR policy of core/workflows/pull-request-review.md section 3.

A paper PR (`paper/<key>`, or `paper/<key>-r<n>` for a rebuilt one) is source-only: it changes
`content/wiki/papers/<key>.md`, `content/code/<key>/` and the model file `content/meta/models/<key>.json` written
from that code, and nothing else. The derived files (`content/meta/papers.json`, `content/meta/backlog.md`,
`content/wiki/log.md`, `content/wiki/ideas/*`, generated blocks) are written on `main` by the `regenerate-derived`
workflow after the merge; a paper PR that commits its own copy goes stale as soon as another PR is merged and then
conflicts. A new problem, block or setup page is a structural change for a separate PR.

A listed-paper PR (`listed/<name>`) changes only the two listed files (the topic's structure).

Errors (exit 1): a file outside the paper's own paths (in local mode, the paper's own row in the backlog may stay
edited while it is neither staged nor committed). On a paper branch stacked on a structural PR, pass that
branch as `--base`. Warnings (exit 0, printed): more than one commit, a title that
is not `Process paper <key>…` (or `Correct paper <key>…` on `paper/<key>-r<n>`), a body without the validator's
`## Validator report`.

Modes:
    python tools/check_pr_policy.py [--base origin/main]
        The current branch, before pushing: the files changed since the merge base with `--base`, committed or not
        (tracked changes and new files under content/wiki/, content/meta/ and content/code/). Skipped on a branch
        that is not `paper/…`.
        tools/check_paper_pr.py runs it first.
    python tools/check_pr_policy.py --pr <number>
        One pull request, through `gh` (.github/workflows/paper-pr-policy.yml). It reads only the PR's metadata and
        file list, never its code, so it also runs on `pull_request_target`, where a PR with conflicts still gets
        checked (GitHub does not run `pull_request` workflows on a PR that conflicts with its base).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field

BRANCH = re.compile(r"^paper/(?P<key>[A-Za-z0-9.+-]+?_[A-Za-z0-9.+-]+_\d{4})(?:-r\d+)?$")
DOC = "core/workflows/pull-request-review.md, section 3"
BACKLOG = "content/meta/backlog.md"
LISTED_BRANCH = re.compile(r"^listed/.+$")
LISTED_FILES = ("content/meta/listed.yaml", "content/meta/listed-benchmarks.yaml")


@dataclass
class Verdict:
    key: str | None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    listed: str | None = None  # the branch of a listed-paper PR

    def report(self) -> str:
        if self.listed:
            lines = [f"Listed PR policy for `{self.listed}`:"]
            lines += [f"- ERROR: {e}" for e in self.errors] + [f"- warning: {w}" for w in self.warnings]
            if not self.errors and not self.warnings:
                lines.append("- ok: only the listed files")
            return "\n".join(lines + [f"- note: {n}" for n in self.notes])
        if self.key is None:
            return "Not a paper branch: the paper-PR policy does not apply."
        lines = [f"Paper PR policy for `{self.key}` ({DOC}):"]
        lines += [f"- ERROR: {e}" for e in self.errors] + [f"- warning: {w}" for w in self.warnings]
        if not self.errors and not self.warnings:
            lines.append("- ok: source-only, one commit")
        lines += [f"- note: {n}" for n in self.notes]
        return "\n".join(lines)


def paper_key(branch: str) -> str | None:
    m = BRANCH.match(branch)
    return m.group("key") if m else None


def allowed(key: str, path: str) -> bool:
    """The paper's own files: its page, its code folder and its model file (the author runs a tool that writes it from
    the code; the tests need it, and no workflow regenerates it after the merge)."""
    return path in (f"content/wiki/papers/{key}.md", f"content/meta/models/{key}.json") or path.startswith(
        f"content/code/{key}/"
    )


def judge_listed(branch: str, files: list[str]) -> Verdict:
    """The verdict for a `listed/` branch: `files` changed against main."""
    v = Verdict(None, listed=branch)
    outside = sorted(f for f in set(files) if f not in LISTED_FILES)
    if outside:
        v.errors.append(
            f"{len(outside)} file(s) outside {' and '.join(f'`{f}`' for f in LISTED_FILES)}: "
            + ", ".join(f"`{f}`" for f in outside)
            + ". A listed PR carries the entries only; the generated lists are rebuilt on main after the merge."
        )
    if not any(f in LISTED_FILES for f in files):
        v.errors.append("the PR changes neither listed file")
    return v


def judge(
    branch: str, files: list[str], commits: int | None = None, title: str | None = None, body: str | None = None
) -> Verdict:
    """The verdict for one paper branch: `files` changed against main; the others only when known."""
    if LISTED_BRANCH.match(branch):
        return judge_listed(branch, files)
    key = paper_key(branch)
    v = Verdict(key)
    if key is None:
        return v
    outside = sorted(f for f in set(files) if not allowed(key, f))
    if outside:
        v.errors.append(
            f"{len(outside)} file(s) outside `content/wiki/papers/{key}.md`, `content/code/{key}/` "
            f"and `content/meta/models/{key}.json`: "
            + ", ".join(f"`{f}`" for f in outside)
            + ". A paper PR is source-only: remove the derived files (they are regenerated on main after the merge; "
            "restore them with `git checkout origin/main -- <file>`) and propose new pages in a separate PR."
        )
        if BACKLOG in outside:
            v.errors.append(
                "the paper's own row in the backlog may stay edited, but not staged or committed "
                f"(if staged: `git restore --staged {BACKLOG}`; if committed: take it out of the commit)"
            )
    if not any(allowed(key, f) for f in files):
        v.errors.append(f"the PR does not change `content/wiki/papers/{key}.md` or `content/code/{key}/`")
    if commits is not None and commits != 1:
        v.warnings.append(f"{commits} commits; a paper PR is one commit")
    titles = [f"Process paper {key}"]
    if re.search(r"-r\d+$", branch):
        titles.append(f"Correct paper {key}")
    if title is not None and not title.startswith(tuple(titles)):
        v.warnings.append(f"title should start with {' or '.join(f'`{t}`' for t in titles)}")
    if body is not None and "## Validator report" not in body:
        v.warnings.append("no `## Validator report` in the body yet")
    return v


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def only_the_papers_row(key: str, merge_base: str) -> bool:
    """Whether the backlog differs from the base only in the paper's own row, and only in the working tree. An agent
    records the paper's status there while it works (core/workflows/paper-analysis.md), so that edit is not an error as
    long as it stays out of the commit."""
    if git("diff", "--cached", "--name-only", merge_base, "--", f":(top){BACKLOG}").strip():
        return False  # committed or staged
    diff = git(
        "diff", "--unified=0", "--no-color", "--no-ext-diff", "--no-textconv", merge_base, "--", f":(top){BACKLOG}"
    )
    body = diff[diff.find("\n@@") + 1 :].split("\n")
    changed = [line[1:] for line in body if line.startswith(("+", "-"))]
    return bool(changed) and all(line.startswith(f"| `{key}` |") for line in changed)


def local_verdict(base: str) -> Verdict:
    branch = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    key = paper_key(branch)
    if key is None and not LISTED_BRANCH.match(branch):
        return Verdict(None)
    merge_base = git("merge-base", base, "HEAD").strip()
    files = set(git("diff", "--name-only", merge_base).split())  # committed and uncommitted tracked changes
    files |= set(git("diff", "--name-only", merge_base, "HEAD").split())  # committed, even if since restored
    new = git("ls-files", "--others", "--exclude-standard", "--", "content").split()
    files |= set(new)
    commits = int(git("rev-list", "--count", f"{merge_base}..HEAD").strip())
    if key is None:
        return judge_listed(branch, sorted(files))
    own_row = BACKLOG in files and only_the_papers_row(key, merge_base)
    if own_row:
        files.discard(BACKLOG)
    verdict = judge(branch, sorted(files), commits=commits or None)
    if own_row:
        verdict.notes.append(f"`{BACKLOG}` has an uncommitted edit of this paper's row; leave it out of the commit")
    return verdict


def pr_verdict(number: int) -> Verdict:
    def gh(*args: str) -> str:
        return subprocess.run(["gh", *args], capture_output=True, text=True, check=True).stdout

    pr = json.loads(gh("pr", "view", str(number), "--json", "headRefName,title,body,commits"))
    repo = (
        os.environ.get("GITHUB_REPOSITORY")
        or json.loads(gh("repo", "view", "--json", "nameWithOwner"))["nameWithOwner"]
    )
    files = gh("api", "--paginate", f"repos/{repo}/pulls/{number}/files", "--jq", ".[].filename").split()
    return judge(pr["headRefName"], files, commits=len(pr["commits"]), title=pr["title"], body=pr["body"] or "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pr", type=int, help="check this pull request through gh")
    ap.add_argument("--base", default="origin/main", help="local mode: the branch the paper PR targets")
    a = ap.parse_args()
    verdict = pr_verdict(a.pr) if a.pr else local_verdict(a.base)
    print(verdict.report())
    return 1 if verdict.errors else 0


if __name__ == "__main__":
    sys.exit(main())
