# Workflow: pull request and review

**Roles:** the agent that did the work prepares the commit and the pull request; `scientific-validator` reviews it
independently; the human merges. **Input:** a paper whose integration (and the topic's own stage, if any) is done.
**Output:** one commit on `paper/<key>`, pushed, and a pull request into `main` that requests review.

These rules are as binding as `AGENTS.md`, which keeps the general git rules (never commit unless asked, never push
`main`, re-read before writing, one writer for rules files).

Parts that each topic writes for itself have fixed names here; `AGENTS.md`, "Topic parts", gives their files.

## 1. Verify

- Format the paper page with `uv run rumdl fmt content/wiki/papers/<key>.md`. Format only your own page and do not run the
  generator: `tools/check_paper_pr.py` assembles, formats and refreshes the derived files on a copy, and the
  `regenerate-derived` workflow does the same on `main` after the merge.
- Run `uv run python tools/check_paper_pr.py` plus the checks the topic's pull request rules name. Every check must
  pass. Do not run `bash tools/check_all.sh` before the merge: it
  checks the *committed* derived files, which a source-only paper PR intentionally does not update.
- `tools/check_paper_pr.py` first runs `tools/check_pr_policy.py`, which fails on any changed file (committed or not)
  outside the paper's own files (its page and those the topic's pull request rules name), except an uncommitted edit of
  the paper's own backlog row (section 3). If it lists derived files, restore them with
  `git checkout origin/main -- <file>`, and amend the commit if it holds them; never run the plain
  `tools/build_views.py` on a paper branch.
- Walk the checklist of [verification-checklist.md](../rules/verification-checklist.md) and the topic's checklist for the
  paper's entry.
- Check that the paper page states its `status`, its bookkeeping fields and what the topic's pull request rules ask; the
  backlog removal and registry update are verified by the assembler in `tools/check_paper_pr.py` and applied after
  merge.

## 2. Independent validation (`scientific-validator`)

- A different agent from the one that wrote the page re-checks the page against the PDF and, when a repository
  exists, the code. It reports confirmed claims, mismatches and anything still `TODO: verify against source`.
- It runs `tools/check_paper_pr.py` itself and reads three of the page's formulas in the generated tables
  (the topic's validation checks say which), reporting any that do not read as in the paper under
  "math escapes".
- It checks the `source_access` record against the source page or DOI record, that long or repeated quotations and close
  paraphrase are absent from what it read, and, for code, the upstream licence at the cited commit ("Rights to sources"
  in [paper-analysis.md](paper-analysis.md) and the licence rules of the topic's own stage). It runs
  `uv run python tools/check_sources.py`.
- An approval written on a licence line (`approved by a person <date>`) is repeated in the pull request body; the person
  who merges confirms it by merging.
- The pull request body carries the lines of `.github/pull_request_template.md` also when an agent writes it. An agent
  writes a permission or an approval there only as the person gave it at the approval gate, with its date.
- The pull request body names the AI service and plan used and, for a tool that can use several providers, whose key or
  which local model (`RIGHTS.md`, "AI services").
- When it confirms the page, it reports the exact proposed entry for the page's `verified` list, tier
  machine-confirmed: `by: <producer>/<model-id>#scientific-validator`, where `<producer>` is the tool that runs the
  role. It never proposes an entry for a page it generated.
  When the validator runs on the same model as the author, it is an independent check in a fresh context with
  read-only tools, not a different model: say so in the pull request body. A human is added to `verified` only when
  that human explicitly confirms the page.
- The validator writes no repository file: it reports confirmed claims, mismatches and the exact proposed
  `verified` entries (and `analysis_usage` ones, unless the contributor keeps usage private) in the format given in its role file. The author applies those entries
  verbatim after review and applies the fixes. The pull request body carries the report.
- Where the topic's structure gives a part of the page its own record, the validator reports that record's entry as well
  (the topic's validation checks say how).
- A check dated before `generated.at` does not count (`core/rules/okf-conventions.md`). If a fix moves `generated.at`,
  have the validator check the changed claims, and record the `verified` entry of that later pass.

## 3. Branch, commit and pull request

- **New papers go through a branch and a reviewed pull request, never straight to `main`.**
  - Process each paper on its own branch, `paper/<key>`, created from an up-to-date `main` (in a fork, sync the fork's `main` with the upstream repository first).
  - When the user asks to commit, make that paper's single commit (see below) on that branch, run
    `uv run python tools/check_paper_pr.py` and the checks of section 1, push **only that branch**
    (`git push -u origin paper/<key>`; for a contributor who is not a maintainer `origin` is their own fork), and open a
    pull request into `main` of the upstream repository that requests review.
    - **Title:** `Process paper <key>` (on a correction, what the topic's pull request rules give).
    - **Body:** what was verified, the categories, what the topic's pull request rules add, open `TODO`s, the
      validator's report, and the agent that processed the paper. Record fresh evidence for every completion claim:
      command, exit code, commit SHA and the location of the relevant output. Never write "should pass" for a check that
      was not run.
    - With the `gh` CLI: `gh pr create --base main --head paper/<key> …`, adding `--reviewer` when the
      user names a reviewer. From a fork, name the upstream repository and the fork's owner:
      `gh pr create --repo <upstream owner>/<repository> --base main --head <your-account>:paper/<key> …`.
    - Without `gh`: give the user the compare URL to open it,
      `https://github.com/<owner>/<repository>/compare/main...paper/<key>?expand=1` (the owner and repository of
      `git remote get-url origin`). From a fork, `origin` is the fork, so use the upstream repository and the fork's
      owner: `https://github.com/<upstream owner>/<repository>/compare/main...<your-account>:paper/<key>?expand=1`.
  - **Never merge the PR, and never commit paper work to `main`.** Merging is the human reviewer's
    decision.
  - Changes that are not paper processing (rules, project docs) follow the user's instruction for
    that change.
- **Every pull request targets `main`.** Reviewed work merged into another branch never reaches `main`,
  although the PR shows "merged" and its issue gets closed.
  - Open each PR against `main`. Stack a PR on another branch only when it cannot be reviewed alone, and then change
    its base to `main` (GitHub does it when the base branch is merged and deleted) before it is merged.
  - After a merge, check that the PR's commits are on `main`:
    `git fetch origin && git merge-base --is-ancestor <head sha> origin/main`, or
    `uv run python tools/check_pr_base.py --audit` for every recent merge. If they are not, open the follow-up PR
    into `main` at once.
  - Close an issue only when the commits that resolve it are on `main`; until then, link the PR and leave it open.
  - The advisory `pr-base` workflow warns on an open stacked PR and comments on a PR merged off `main`.
- **One commit per paper, source-only.**
  - When the user asks to commit work that processed papers, make **exactly one commit for each paper**, containing
    only:
    - `content/wiki/papers/<key>.md`, with its facets, `rows:`, `analysis_usage` (unless kept private) and the bookkeeping fields
      (`changelog`, `ideas_from_papers`, `ideas_from_agents`, `ideas_review`);
    - the files the topic's pull request rules name.
  - The message is `Process paper <key>: <short summary>`, and it says which agent did the work.
  - The paper's own row in `content/meta/backlog.md` may stay edited while you work; the local check accepts that edit
    only while it is neither staged nor committed. Once the pull request is open, restore the file with
    `git restore content/meta/backlog.md`, so that the edit does not follow you to another branch.
  - Do not commit `content/meta/backlog.md`, `content/meta/papers.json`, `content/wiki/log.md`, `content/wiki/ideas/*`, generated blocks or hand-written
    wiki pages in the paper PR. The `regenerate-derived` workflow applies them after the human merges. A new problem,
    block or setup page is a structural change: it is approved with the paper's analysis and goes in a structure PR of
    its own, merged first.
  - The structure PR goes on a `structure/<name>` branch. The `paper-pr-policy` workflow adds the `structure` label to
    it, from the branch name.
  - The `paper-pr-policy` workflow checks every PR from a `paper/…` branch: a file outside the
    paper's paths fails it and gets a comment listing the files; more than one commit, a title not starting with
    `Process paper <key>` (or `Correct paper <key>` on a correction) and a body without `## Validator report` are warnings. It runs on
    `pull_request_target`, so it also checks a PR that already conflicts with `main`. It also adds the `paper` label,
    decided from the branch name, so do not pass `--label` yourself. A paper PR rebuilt from
    scratch goes on `paper/<key>-r<n>` (never force-push); close the old PR with a link to the new one.
  - Never bundle two papers in one commit, and never split one paper over several commits. Commit unrelated changes
    (rules, project docs) separately.
- **A benchmark or a review** (`core/workflows/paper-analysis.md`, "Benchmarks", "Reviews") goes through the same gate, on its own branch
  `benchmark/<key>`, as one commit titled `Process benchmark <key>: <short summary>` (`Process review <key>: ...`), and a reviewed pull request
  into `main`.
  - It is not source-only: a benchmark page has no frontmatter that the assembler reads, so the commit carries its
    page, its row in the benchmarks index (the reviews index for a review), the hand-written lines it adds (ideas it states in
    `content/wiki/ideas/from-papers.md`, its `content/wiki/log.md` entry, its backlog row removed, a libraries row,
    prose on problem pages) and the files the plain generator then rewrites (`content/meta/papers.json`).
  - Rebase it on `main` just before pushing, so that the hand-written shared files do not conflict.
  - Its validation runs in a separate context, as for a paper, with `bash tools/check_all.sh` on its branch in place of
    `tools/check_paper_pr.py`; the `paper-pr-policy` workflow does not check it.
  - Name the agent that processed it in the commit message.
  - Stage changes file by file (`git add -p` is unavailable here, so stage whole files and order the work so files
    don't mix papers).

## 4. When `main` changes under an open pull request

This section is about paper pull requests; a benchmark pull request has no rule here. A paper pull request's checks
describe `main` as it was when they ran. `tools/check_paper_pr.py --merge origin/paper/<key>` checks the merge of that
paper branch into the checkout's `HEAD` as git makes it. The checkout supplies the tool and the rumdl version; the
assembly, `tests/check_docs.sh` and `tools/check_sources.py` run from the merged tree, which is built from the
commit `HEAD`, so uncommitted edits to those are not checked.

Run it from a checkout of what the paper must merge into, after `git fetch origin` and `git switch --detach
origin/main` (or in a worktree of it). For a change to rules, tools or tests, run it from that change's branch, with the
change committed and the branch containing the current `origin/main`.

Exit 0 is a pass. Exit 1 is a conflict, a branch git cannot merge (not fetched, or git older than 2.38) or a failing
step; exit 2 means nothing was checked (the branch adds nothing, or the arguments are wrong) and is never a pass. Once
the merge is built it prints both commit SHAs; after exit 1 for a conflict or an unmergeable branch, or after exit 2,
record `git rev-parse HEAD origin/paper/<key>` instead (after `git fetch origin`, and a new run, if the branch was not
fetched). The check does not replace the `paper-pr-policy` workflow,
which checks the files of a paper pull request. No workflow runs `--merge`.

- Before a change to rules, tools or tests is merged, the agent that prepared it runs the check, from that change's
  branch, for every open paper pull request (`gh pr list`, the ones from `paper/` branches; without `gh`, the human gives the
  list). It drafts, for the body of the change's own pull request, the command, and for each paper pull request the
  exit code and both commit SHAs, and names the ones that fail. The human decides for each: the paper adapts, the rule
  narrows, or an exemption is written down in that body.
- Before a paper pull request is merged, the agent that prepared it, or whoever the human asks, waits until the
  `regenerate-derived` run of the latest merge has finished, runs the check from `origin/main`, and records the
  command, the exit code, both commit SHAs and the notes the check prints under "Read before merging" in a comment it
  drafts for the human to post on the pull request. A check whose `HEAD` is not the current
  `origin/main` does not count: `main` moves after every merge, so this is needed each time. The human merges.
- A paper pull request that must adapt is rebuilt on `paper/<key>-r<n>`; never force-push.

## 5. Before you merge (maintainers)

- The checks ran on the head commit, and section 4 passed if `main` has moved.
- The body carries the validator's report, or for a listed entry its check, and names the AI service and plan.
- Every author, permission and approval line is one the person gave. Confirm by the GitHub account where a line rests
  on who the person is.
- For a pull request from a fork, section 4 takes the fetched head (`git fetch origin pull/<n>/head:pr-<n>`, then
  `--merge pr-<n>`).
- What the topic's pull request rules add under "Before a merge".
- The base branch is `main`.
