# Verification checklist

This is a checklist worked through by hand, on top of an automated script. Run through it whenever a
paper's entry in `content/wiki/papers/` is written or updated. It is step 8 of `core/workflows/knowledge-integration.md`. The
link-policy item should also be run after any docs edit that mentions papers.

Walk this checklist and the topic's checklist. Run the automated checks first;
[tests/README.md](../../tests/README.md) describes them.

Parts that each topic writes for itself have fixed names here; `AGENTS.md`, "Topic parts", gives their files.

Most comparative pages are generated from the paper page, and
`content/wiki/log.md`, `content/wiki/ideas/*`, `content/meta/backlog.md` and `content/meta/papers.json` are assembled from it too.
`uv run python tools/build_views.py --todo <key>` shows which rows a paper still lacks; run
`uv run python tools/check_paper_pr.py` before opening the PR. After the merge, the workflow commits the derived files on
`main`, and from then on `tests/check_docs.sh` rejects generated content that is out of date.

## Checked by hand

These items are still checked by hand:

- claim traceability;
- code confrontation;
- BibTeX correctness;
- prose-mention links;
- backlog notes free of unverified technical claims;
- `generated` actually updated on each content change;
- `verified` only lists genuinely independent confirmations (never the generating agent; `human:` only
  on that human's explicit confirmation of the page); the mechanical check only rejects a `verified.by`
  identical to `generated.by`;
- the exact metadata proposed by the validator matches the report in the pull request;
- a `changelog` entry on the paper page naming the agent (assembled into `content/wiki/log.md`).

Every completion claim in a pull request needs fresh evidence: command, exit code, commit SHA and the location
of the relevant output. Never report a check as passing without having run it.

## When a `content/wiki/papers/<key>.md` entry is written or updated

- [ ] **Scope validation** against the topic's scope rules.

- [ ] **Human validation after reading.** Before anything was written to `content/wiki/`, the agent presented a
      short analysis and the human approved it: summary, key ideas and what the paper says it adds, scope, categories,
      the plan for the topic's own stage, if it has one, and uncertainties.

- [ ] **Human gate.** A human explicitly asked for *this* paper to be analyzed or processed. A paper
      that merely surfaced is named in the agent's reply; the literature reviewer or a person adds its backlog row,
      outside a paper pull request.

- [ ] **Source traceability.** Every factual claim (architecture detail, problem assumption, feature,
      reported result) is either confirmed against the paper's PDF or explicitly marked
      `TODO: verify against source`. Nothing is stated as fact from memory alone.

- [ ] **Writing for the reader** (`core/rules/wiki-structure.md`, 4.12). Only the first point can block a paper, since a check
      fails it; the others are read once and what is left is reported as a suggestion. The page opens with `## Summary`; each note of
      `core/tools/check_writing.py` was read, and the abbreviation spelled out unless it is a name; each concept has one name, each
      subject one place, and each table a sentence that says what it shows.

- [ ] **Math escapes.** Frontmatter math is single-quoted with single backslashes (`'$C\tanh$'`): no `\t`-style
      escapes, doubled backslashes or double-quoted math (refused by `tools/build_views.py`; page text checked by
      `tests/check_docs.sh`).

- [ ] **Paper vs. implementation consistency (required when a code repository exists).**
      - The implementation was inspected and confronted with the paper (step 3 of
      `core/workflows/paper-analysis.md`) for what the topic's checklist names.
      - The repo/path and commit are recorded in a `## Paper vs. implementation consistency` section.
      - Each difference is described with the paper claim, the code location, the impact and a status
      (`confirmed mismatch` / `possible mismatch` / `TODO: verify`), or the section explicitly states
      that none was found.
      - If there is no repo, the section says that confrontation was not possible.

- [ ] **BibTeX.** The page has the paper's full, verified entry in a fenced `bibtex` block.

- [ ] **Repo link.** If a code repository was found, the link resolves (not a 404) and actually
      corresponds to the paper (check the README/paper reference, not just a plausible-looking name).
      If no repo exists, the entry says so explicitly rather than omitting the field silently.

- [ ] **Cross-reference consistency (after assembly).**
      - The registry of `content/wiki/papers/index.md` row is generated from the paper page.
      - `content/meta/papers.json` is regenerated.
      - The paper is removed from `content/meta/backlog.md` by the post-merge workflow.

- [ ] **Processed registry.** The paper page's registry row and its `generated`, `verified` and `changelog` fields give:
      - what it was verified against;
      - whether its code was confronted;
      - the date it was processed;
      - **the agent that processed it** (model name/id and session, if known). Later re-verifications
      are appended as new entries, not overwritten.
      `analysis_usage` is optional and, when recorded, holds each pass's tokens as the tool reports them.

- [ ] **Links resolve.** Every relative Markdown link added or touched in this pass (to other `content/wiki/*.md` pages, to `content/code/`, to external URLs) actually resolves. No link points to a
      non-existent `.md` file; planned pages are plain text marked `(planned)`.

- [ ] **Paper link policy (both directions; `core/rules/okf-conventions.md`, link policy).** Run across the whole of
      `content/wiki/`, not just the pages touched:
      - **No hyperlink to an unprocessed paper**, i.e. any `content/wiki/papers/<key>.md` whose key is not in
      the paper registry. Such papers are plain text, or link only to `content/meta/backlog.md` (a citation may link the
      source address its reference gives).
      - **No unlinked reference to a processed paper:**
        - every `` `key` `` or `` `papers/key.md` `` code mention of a processed paper is a link;
        - the first prose mention in each page is a link;
        - table rows identifying it link it.
      - **A key written as code names a processed or a listed paper**, and the build gives it its link (the page, or the
      source of the listed entry). Any other paper is cited by its authors and year.
      - After processing a paper, every page that mentions it is re-checked and linked.

- [ ] **Branch + PR.**
      - The paper's work is on its own branch `paper/<key>`, never committed to `main`.
      - The PR contains only the paper's page and its other files that the topic's pull request rules name
      (`tools/check_paper_pr.py` passed on the
      branch; it refuses anything else).
      - Only that branch was pushed.
      - A PR into `main` requesting review was opened, or its compare URL was given to the user.
      - The PR was not merged by the agent.

- [ ] **Ideas.** The paper's own stated open questions are logged forward in `ideas_from_papers`. The paper agent did
      not read other papers' ideas or re-review the agent-suggested ideas (a separate idea review does); an `ideas_review`
      entry is there only if such a review was made.

- [ ] **Source only, one commit per paper** (if the user asks to commit). One commit, `Process paper <key>: …`, holds
      this paper's own files (its page and those the topic's pull request rules name) and nothing else, and names the
      agent. The diff was read for deletions that another session made.

- [ ] **`ideas_from_papers` entries.** Each new one cites the paper key and the section or a quote; an idea that was only
      inferred does not belong here. An entry
      whose status was changed by an idea review cites the specific section/result, not just a status flip.
