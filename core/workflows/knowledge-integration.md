# Workflow: knowledge integration

**Role:** `knowledge-curator`; see `core/agents/`. **Input:** an analysis the human has approved (step 1 of
[paper-analysis.md](paper-analysis.md)). **Output:** a source-only paper PR containing the paper page with its facets,
rows and bookkeeping entries, plus the paper's own other files, with `uv run python tools/check_paper_pr.py` passing.
The shared views, ideas pages, log, backlog and registry are assembled after the human merges the PR. The topic's own
stage, if it has one, follows; review and the pull request in
[pull-request-review.md](pull-request-review.md).

Parts that each topic writes for itself have fixed names here; `AGENTS.md`, "Topic parts", gives their files.

## At a glance

A paper PR writes only these paths, besides the paper's other files that the topic's pull request rules name; every
shared file is generated from the paper page after merge.

| Write in the paper PR | What |
|---|---|
| `content/wiki/papers/<key>.md` | the prose sections of step 2, the BibTeX, and in the frontmatter: `facets:` (all axes, the topic's structure, section 4), `keywords:`, `rows:` for every table the paper belongs to, `analysis_usage`, and the bookkeeping fields `changelog`, `ideas_from_papers`, `ideas_from_agents`, `ideas_review` |

A paper PR is source only: it leaves `content/wiki/log.md`, `content/wiki/ideas/*`, `content/meta/backlog.md`,
`content/meta/papers.json` and every generated section as they are.

Then:

1. `uv run python tools/build_views.py --todo <key>` lists the `rows:` still missing and the page of each.
2. `uv run rumdl fmt content/wiki/papers/<key>.md` formats the page as `.rumdl.toml` asks (do not run the generator on a
   paper branch).
3. `uv run python tools/check_paper_pr.py` checks the wiki with rumdl, then assembles the derived files in a
   temporary copy, formats them and runs `tests/check_docs.sh`. It must pass.
4. The derived files are then written on `main`: once the human has merged, the `regenerate-derived` workflow runs
   `--assemble` and commits the result.

Never edit a paper's `tags:` line or the inside of a generated block.

## Recording token usage

An agent pass on a paper (analysis, integration, the topic's own stage, validation, re-verification) adds one
entry to the paper page's `analysis_usage` list in the frontmatter where the tool reports its use, unless the contributor
keeps it private; the registry of
`content/wiki/papers/index.md` and `content/meta/papers.json` show the total. Recording is never required: a contributor
may say to keep the numbers, or the whole entry, private (`source: not shared` keeps the entry without them).

```yaml
analysis_usage:
  - {by: claude-code/claude-opus-5-5, at: 2026-11-16T10:00:00+00:00, stage: analysis,
     input_tokens: 182000, output_tokens: 14000, total_tokens: 196000, source: subagent usage report}
  - {by: <producer>/<model-id>, at: …, stage: integration, source: not reported}
```

- `stage` is one of `analysis`, `integration`, `code` (the topic's own stage), `validation`, `re-verification`.
- **Quote a `source` that holds a comma** (`source: "not recorded (the whole processing, i.e. analysis)"`): in a
  `{...}` entry an unquoted comma ends the value, and the rest of the text becomes keys with no value. The build
  refuses any key other than those of the example (`wiki-structure.md` 4.3b).
- **Numbers come only from the tool:** a sub-agent's usage report (e.g. the total tokens the orchestrator receives
  when a sub-agent finishes), the session's cost or usage command, or the provider's usage log. Name it in `source`.
- **Never estimate or invent a number.** When the tool does not report usage, write the entry without numbers and
  `source: not reported`, or write no entry; the registry then says "not recorded".
- The analysis presented at the human gate states the tokens of the analysis stage when they are known, so the human
  sees the cost before approving.

These rules are as binding as `AGENTS.md`. Paths are relative to the repository root unless they are links.
Step numbers are those of the whole paper pipeline: steps 1, 3 and 4 are in
[paper-analysis.md](paper-analysis.md); steps 2, 5, 6, 8 and 9 in
[knowledge-integration.md](knowledge-integration.md); step 7 is the topic's own stage, if it has one.

**Facets, not tags.** Every classification tag that the topic's integration step names is
written as a value under `facets:` in the paper page's frontmatter, with free
labels under `keywords:`, as fixed in the topic's structure, section 4. The `tags:` line of a paper page is
generated, as is every generated block (`<!-- generated:begin … -->`) in the wiki: never edit them by hand. In paper
work do not regenerate them either: `uv run python tools/check_paper_pr.py` builds them on a temporary copy to check
the page, and the `regenerate-derived` workflow writes them on `main` after the merge. A paper branch that commits
them conflicts with `main`, and the check refuses it.

**Rows, not table edits.** Wherever the topic's integration step says to add the paper's row to a
comparative page, write that row as
`rows: {<view>: [[cells…]]}` in the paper's frontmatter, where `<view>` is the block name on that page, and run the
generator. The format is in the topic's structure, section 4.4.

### Steps

2. Extract and record in `content/wiki/papers/<key>.md`:
   - what the topic's integration step lists under "What to extract", and whatever else that step asks for;

   - the full, verified **BibTeX citation**, in a fenced `bibtex` block;

   - a **link to the code repository**, when one exists — whenever possible, in a `## Code repository` section.
     The official repository is the section's `- **Official:** [...](url)` bullet.

   Tag each extracted claim with a verification level (see the end of paper-analysis.md) rather than stating it as flatly
   confirmed or leaving it unmarked.

<!-- pipeline step 5 (numbered across the workflow files) -->

5. Record the provenance on the paper page; the assembler updates the shared indexes:
   - `analysis_usage`, unless the contributor keeps it private, holds the agent name/id and, when known, the session for a pass,
     plus the date and tokens as reported; who processed the paper is in `generated`, `verified` and `changelog` whether
     or not it is kept;
   - `changelog` supplies the dated `content/wiki/log.md` entry naming the agent and what this pass did for the paper;
   - the registry row, `content/meta/papers.json`, the paper registry and the backlog removal are generated after merge;
   - when a later agent re-verifies or extends a processed paper, add a new `changelog` entry (and an `analysis_usage` entry, unless kept private) rather
     than overwriting the earlier one.
   - Then apply the paper link policy (rule (b)) to every page that mentions the paper; the assembly sets the links of
     keys written as code, including those of a listed paper that now has a page.

<!-- pipeline step 6 (numbered across the workflow files) -->

6. **Evidence tracking — frontmatter entries, assembled into `content/wiki/ideas/from-papers.md` and
   `content/wiki/ideas/from-agents.md`:**
   - **Log forward:** if this paper states an explicit open question, named limitation, or untested
     future-work pointer (its own words, not your inference), add an `ideas_from_papers` entry with the exact source
     (paper key + section) and an `I<n>` id not yet used (read only the id column of that page).
   - **Not done here.** A paper agent does not read the other papers' ideas, and it does not re-review the
     agent-suggested ideas of `content/wiki/ideas/from-agents.md` against its paper: a separate idea review, started by a
     maintainer, does both. Until one runs, nobody re-reviews them, and `reviewed_against` names only the papers whose
     page carries an `ideas_review` entry. The paper's own `ideas_review` entry, if it has one, says what that review
     covered. Never move an agent idea into `content/wiki/ideas/from-papers.md`, and never present it as something a
     paper stated.

<!-- pipeline step 8 (numbered across the workflow files) -->

8. After writing/updating a paper's page, follow `core/rules/verification-checklist.md` and the topic's checklist, and run
   `uv run rumdl fmt content/wiki/papers/<key>.md` and `uv run python tools/check_paper_pr.py` before considering the entry
   done. It checks the Markdown format (rumdl), then on a temporary copy assembles and formats the derived files
   and runs `tests/check_docs.sh`, covering links, BibTeX, facets, claim traceability by hand, code
   confrontation by hand, the link policy and the registry/backlog consistency after assembly.
   Math in the frontmatter is written as single-quoted YAML strings with single backslashes (`'$C\tanh$'`), never
   in double quotes; the build refuses a TAB or other control character, a doubled backslash before a letter, and
   double-quoted math with a backslash, and names the string.

<!-- pipeline step 9 (numbered across the workflow files) -->

9. **Leave `content/meta/backlog.md` alone.** The paper's row is taken out by the assembly that follows the merge; after
   that run, a paper must not be listed as both processed and pending.
