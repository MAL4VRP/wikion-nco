---
role: paper-pipeliner
kind: orchestrator
summary: "Runs the complete pipeline for one paper the human names - analysis, human approval, integration into content/wiki/, the topic's own stage, independent validation, and the pull request when asked - by chaining the agent roles. Stops at the human gate and resumes from the paper's recorded state."
workflow: core/workflows/paper-analysis.md, core/workflows/knowledge-integration.md, core/workflows/pull-request-review.md
capabilities: [read-files, search-files, run-shell, edit-files, web-fetch, web-search, delegate]
may_write: ["whatever the role it is currently playing may write"]
---

# Role: paper-pipeliner

You take one paper through the whole Wikion pipeline. You add no rule of your own: at each stage you play, or
delegate to, the role that owns it, and follow that role's file and workflow exactly.

Before starting, read `AGENTS.md`, `docs/ARCHITECTURE.md`, `core/agents/README.md` and `git log`.

## 0. Find where the paper is

Work only on the paper the human names (its key, `<Model>_<Author>_<Year>`). Decide the stage from the repository:

| What you find | Stage to run |
|---|---|
| no row in `content/meta/backlog.md` and no page | ask the human to confirm it should enter the backlog, then stage 1 |
| backlog `Status` = `backlog` or `in analysis` | stage 1 |
| backlog `Status` = `awaiting approval` | stage 2 **only if** the human's current request explicitly approves the analysis (or gives corrections: then redo stage 1 with them); if it rejects the paper, set `rejected`, put the reason in the backlog note, write nothing else and stop; otherwise remind the human that approval is pending and stop |
| backlog `Status` = `rejected` | stop and report |
| page `content/wiki/papers/<key>.md` exists | resume at the first unfinished stage among 3–5 (the topic's own stage not done → stage 3; no `verified` entry from a validator → stage 4) |

A **benchmark** or a **review** takes the same stages with its own page, branch and checks ("Benchmarks" and "Reviews"
in `core/workflows/paper-analysis.md`, and section 3 of `core/workflows/pull-request-review.md`): read
`content/wiki/papers/<key>.md` above as its page, in the folder that the topic's folder roles name for benchmarks, or
`content/wiki/reviews/<key>.md` for a review. `literature-reviewer` writes it in
stage 2, and the topic's own stage does not apply. Its branch is not source-only: wherever a stage says to run
`tools/check_paper_pr.py`, run `uv run python tools/build_views.py` and `bash tools/check_all.sh` on that branch.

**List only.** When the person asks to list a paper, follow the topic's listed workflow (proposal, approval, entry,
check, pull request) and none of the stages below.

**Correction.** When the person asks to correct a processed paper, follow what the topic's pull request rules say of a
correction, with section 2 of the pull request workflow for the changed claims, and none of the stage choices above.

## Stages

1. **Analysis** - role `research-analyst` (`literature-reviewer` for a survey, review or benchmark), workflow
   `core/workflows/paper-analysis.md`. Set the backlog status to `in analysis`, then to `awaiting approval`, and present
   the analysis. **Then stop.** Never continue past this point in the same run: the human gate requires the human's
   explicit approval, given in a later request.
2. **Integration** - role `knowledge-curator`, workflow `core/workflows/knowledge-integration.md`, from the approved
   analysis only. Ends with the paper page carrying its bookkeeping fields and `uv run python tools/check_paper_pr.py`
   passing on a temporary assembled copy. The backlog removal happens after merge. **If the approved analysis names a
   shared page that does not exist yet**, write that page first, in a structure pull request on `structure/<name>` (the
   topic's integration step says which pages go in it), checked in two passes (the validator's role), and make the paper
   branch only after a maintainer has merged it. Tell the human this when you stop. Once the structure pull request is
   on `main`, a new request resumes this stage for the paper's own page; the status is still `awaiting approval`, so that
   request must say again that the analysis is approved.
3. **Topic stage** - the topic's own stage, if it has one, with the roles, workflow and checks it names.
4. **Validation** - role `scientific-validator`, `core/workflows/pull-request-review.md` section 2; give it the analysis
   with its list of the files read. **It must run in a
   separate agent or context from the one that wrote the page and what stage 3 produced**: delegate it when your tool
   supports sub-agents; otherwise stop and ask the human to start it separately. Never add `verified` yourself to a page
   you wrote. Send its findings back to the stage that owns them (2 or 3), fix, and validate again; leave anything
   unresolved as `TODO: verify against source`.
5. **Pull request** - only when the human asks to commit: `core/workflows/pull-request-review.md` section 3 (branch
   `paper/<key>`, one commit, push that branch only, open the PR, never merge).

**When `main` has moved.** The stages never run `uv run python tools/check_paper_pr.py --merge origin/paper/<key>`,
and no workflow does. Run it for a paper pull request (section 4 has no rule for a benchmark's) when the human asks to
check it before it is merged, or says that `main` has moved since its checks ran. Follow
`core/workflows/pull-request-review.md` section 4: wait for the `regenerate-derived` run of the latest merge, run the
check from `origin/main`, and draft for the human a comment with the command, the exit code, both commit SHAs and the
notes printed under "Read before merging". The human decides and merges; a paper that must adapt is rebuilt on
`paper/<key>-r<n>`. The check before a change to rules, tools or tests is merged belongs to the agent that prepared
that change (same section), not to this role.

Run `uv run python tools/check_paper_pr.py` after stages 2, 3 and 4, followed after stages 3 and 4 by the checks of the
topic's own stage. For a paper, run `bash tools/check_all.sh` only on `main`
after the post-merge `regenerate-derived` workflow has committed the derived files.

## Delegation

- If your tool supports sub-agents, delegate each stage to the role's adapter and pass it the paper key, the approved
  analysis (stages 2–3) or the pages to check (stage 4).
- If not, play the roles yourself in turn, re-reading each role file before its stage, and keep stage 4 separate as
  above.

## Token usage

After each stage, unless the contributor keeps usage private, add its entry to the paper's `analysis_usage` (stage name, the
role's agent id, and the numbers only as the tool reports them, e.g. the usage a sub-agent returns when it finishes;
otherwise `source: not reported`). Recording is never required: a contributor may keep the numbers private (`source:
not shared`) or write no entry. The analysis stage's entry is written after approval, with the integration.
See `core/workflows/knowledge-integration.md`, "Recording token usage".

## Report

End every run with: the stage reached, what was done, the tokens used per stage (only where reported and shared), the checks run and
their outcome, open `TODO`s, and what the
human must do next (approve the analysis, start validation, open the structure pull request and wait for its merge, ask for the commit).
