# Workflow: paper analysis

**Role:** `research-analyst` (papers) or `literature-reviewer` (reviews, backlog triage); see `core/agents/`.
**Input:** a paper the human names. **Output:** a short analysis presented to the human, then a stop until approval.
Nothing is written to `content/wiki/` in this workflow, except backlog rows. After approval the work continues in
[knowledge-integration.md](knowledge-integration.md).

These rules are as binding as `AGENTS.md`. Paths are relative to the repository root unless they are links.
Step numbers are those of the whole paper pipeline: steps 1, 3 and 4 are in
[paper-analysis.md](paper-analysis.md); steps 2, 5, 6, 8 and 9 in
[knowledge-integration.md](knowledge-integration.md); step 7 is the topic's own stage, if it has one.

Parts that each topic writes for itself have fixed names here; `AGENTS.md`, "Topic parts", gives their files.

Two tiers, kept strictly separate:

Before adding a paper to the backlog or analysing it, look it up with `uv run python tools/build_views.py --keys` (one line for each paper: key, status and the ids of
its source; search it by key, arXiv, DOI or OpenReview id): it may already be processed, be a review, or be in the backlog under its key.

1. **`content/meta/backlog.md`** — a backlog of potentially interesting papers, each with *only* a
   brief note on what it's about (one or two lines: problem/approach at a glance). Nothing more. Add to
   this list whenever a paper surfaces that looks relevant but hasn't been read in depth yet.
2. **`content/wiki/papers/<key>.md`** — a fully analyzed, integrated paper (one page per paper, per the existing
   OKF convention). Only a paper that has actually been read against its PDF graduates here, and when it
   does, remove its entry from `content/meta/backlog.md`.

**Human gate.**

- **Every new paper enters through the backlog.** The literature reviewer, or a person, adds its brief row to
  `content/meta/backlog.md` with the paper's address, outside a paper pull request. An agent that analyses a paper adds
  no row for any other paper: a paper it comes across is named in its reply (title, address from the reference list), and
  the human decides. It may set the status of its own paper's row in the working tree, never in a commit. A paper that is only
  listed, with no page, gets no row (the topic's listed workflow).
- **Moving a paper from tier 1 to tier 2 requires an explicit human request naming that paper.** This
  covers analyzing it, processing it, writing or updating its `content/wiki/papers/<key>.md` page, adding it to
  the registry of `content/wiki/papers/index.md`, or spreading its content into any other docs page.
- An agent must never start the workflow below on its own initiative, e.g. because a paper "looks
  relevant" or is cited by another one.

## Scope validation (before adding to the backlog, and again before analysis)

Validate every paper against the topic's scope rules twice: when it is about to enter the backlog, and when a human
asks for it to be processed.

## Reviews

- **Reviews** follow the backlog, the human gate and the PDF reading of the workflow, and are tagged
  `kind/review` with one `scope/` tag.
  - Page: `content/wiki/reviews/<key>.md`, with a row in `content/wiki/reviews/index.md` naming the agent and date.
  - They get no entry in the paper registry, and no rows on the pages that the topic's analysis step names.
  - Log the gaps a review states in `content/wiki/ideas/from-papers.md`. A review goes on a `benchmark/<key>` branch; its commit and checks are those of a benchmark
    ([pull-request-review.md](pull-request-review.md), section 3), with the title `Process review <key>`.
- **A review is never the source for a fact about another paper.** Record disagreements with processed
  pages in the review page; the paper page stands.

## Benchmarks

- **A benchmark** is a paper whose contribution is a dataset, a library or a measured comparison of existing
  methods, and no model of its own. It is not a review: it produces data instead of summarizing other work.
- It follows the backlog, the human gate and the PDF reading like a review, and is tagged `kind/benchmark`, one
  `scope/` tag and at least one `contrib/` tag: `contrib/dataset` (it releases instances or a generator),
  `contrib/library` (it releases software that other papers build on), `contrib/results` (it reports its own
  measured comparison).
  - Page: `<key>.md` in the folder that the topic's folder roles name for benchmarks, with a row in that folder's
    `index.md` naming the agent and date. Its key follows the paper-key rule, with the benchmark or library as
    `<Model>`.
  - Like a review, it gets no entry in the paper registry and no rows on the pages that the topic's analysis step
    names, unless the topic's structure says otherwise.
  - Log the gaps it states in `content/wiki/ideas/from-papers.md`. Its branch, commit and checks are in
    [pull-request-review.md](pull-request-review.md), section 3.
- **A benchmark is the source for its own measurements only.** What it says about another paper's method
  (a configuration, a result it copies) is treated like a review's claim: record disagreements on the benchmark's
  page; the paper page stands.

## Source screening (before promoting backlog → analysis)

Before writing a full `content/wiki/papers/<key>.md` page, do a quick triage and record its outcome in the
page itself (a short "Screening" line is enough): is there an actual, reachable PDF (arXiv, publisher,
author page)? Is there an identifiable venue (conference/journal, or "arXiv preprint, unpublished")?
Is there a code repository, and does it plausibly belong to the paper's own authors (not just a
similarly-named project)? A paper that fails all three is still eligible for analysis — papers
aren't always peer-reviewed — but say so plainly rather than silently treating it as equivalent to a
peer-reviewed, code-released one.

## Rights to sources

These rules record where a source came from and keep the wiki in its own words. They are not legal advice and decide
no legal question.

- **Only arXiv and open access.** A source is read only if it is on arXiv, or is a publisher copy under a Creative
  Commons licence that the agent confirms on the source page or the DOI record. Any other copy (a subscription download,
  an author's copy, a file someone sent, a page that is only free to read) is refused: do not open it, say so, and stop.
  A copy of an open-access article that a person supplies counts as `open-access` once the licence is confirmed so. Any
  Creative Commons licence counts, including the non-commercial and no-derivatives ones; arXiv copies are public but
  mostly carry no reuse licence. Both are why the pages are written in the wiki's own words.
- **Prefer an open version** when one exists, say which version was read, and do not assume that two versions are the
  same.
- **Record it** in the frontmatter of the paper, review or benchmark page:
  `source_access: { route: arxiv | open-access, licence: <name or unknown> }`. The licence is the one the source page or
  the DOI record shows for the version read; `open-access` needs a Creative Commons licence. Record no name, account or
  institution.
- **Write in your own words.** This binds the agent that writes a page and whoever edits it. Quote only when the exact
  wording matters: at most 50 words, once per page, with the section. Copy from a table only the values a comparison needs.
  Copy no figure.
- **Never commit a source** (PDF, figure or extracted text).
- **AI service.** Use a service whose terms allow this work. `RIGHTS.md` at the repository root lists those read and those
  not accepted; use none of the latter. For one not listed, check its terms first and say so in the pull request.
- `uv run python tools/check_sources.py` checks the record and the length of quotations. It cannot tell whether a
  record is true, or whether a paraphrase stays too close to its source.

## Steps

Moving a paper from tier 1 to tier 2, or adding a new one directly:

1. Read the paper's PDF yourself; do not write a page from the backlog note or from memory.
   - **What you read.** The paper's PDF and, where it exists, its official code; the keys of the other papers (`--keys`, never their pages); the listed entries, for the form of an entry and to count the
     users of a block; the vocabularies and the files that define the values a page may use (the topic's
     structure names them); and, from a shared or comparative page, only what it defines: its table headers, column
     definitions and vocabulary, with the id column of the ideas log to take an unused id, and the hand-written text of the shared pages that the topic's analysis step names. You read no other paper's
     page, no row, result or note on a shared page and no idea, and take no fact about another paper from them: what you
     say about another paper comes from this paper's own text, and stays true if that page goes. Where a form must be
     copied from another paper, the topic's integration step names the generated part you read. List the files you read
     in the analysis.
   - **Human validation gate (after reading, before writing anything to `content/wiki/`).** Stop and present a
     short analysis to the human, then **wait for explicit approval**. The analysis is a few lines
     per item, each traceable to a section of the paper:
     - a brief **summary**: problem(s), approach, main result;
     - the **key ideas and what the paper says it adds**, in its own words, with the section where it says so, and the
       work it sets itself against (named in its own related-work section);
     - the proposed **scope** and **categories**;
     - anything uncertain: unverifiable claims, missing repo, ambiguous venue;
     - the tokens the analysis used, when the tool reports them and the contributor shares them
       (`core/workflows/knowledge-integration.md`, "Recording token usage"); never required, never estimated.
   - Write the page, registry, tables, categories, ideas and code only after the human
     approves. If the human asks for corrections, apply them in that same analysis and re-present it.
   - If the human rejects the paper, write nothing. Leave its backlog row and record the decision in
     the row's note.

<!-- pipeline step 3 (numbered across the workflow files) -->

3. **Whenever a code repository exists, confront the implementation with the paper before
   considering the analysis done.** This covers official and author-linked repos, and whatever else the topic's analysis
   step names.
   - **What to compare and inspect:** as the topic's analysis step says. Record the repo/path and the commit/tag
     inspected.
   - **How to report:** add a `## Paper vs. implementation consistency` section.
     - If nothing differs, say so explicitly and list what was checked.
     - Otherwise describe each difference: the paper claim (section/equation), the implementation
       behaviour (file/symbol/config key), the impact, and a status (`confirmed mismatch`,
       `possible mismatch` or `TODO: verify`).
     - List every difference found, also one judged to have no effect. For any claim about a difference's effect, say
       whether it was tested by running the code or only reasoned from reading it.
   - Do not silently "fix" the paper description to match the code.
   - If no repository exists, say so and state that the confrontation was not possible.

<!-- pipeline step 4 (numbered across the workflow files) -->

4. **Leave a search receipt for anything you looked for and didn't just read off the page** — most
   often the repo link and the venue/citation details. One line is enough, e.g. "Repo: searched GitHub
   for `<query>` on 2026-11-05, no official release found" or "Venue: not stated on arXiv; not found via
   web search on 2026-11-05, treated as unpublished preprint." This is what distinguishes *searched and
   found nothing* from *didn't search* — never state "no repo" or "unpublished" without saying how and
   when you checked.

## Verification levels (lightweight — not the formal L0–L3 of a proof-checking pipeline)

Tag an extracted claim with the level of checking it actually got, instead of a flat "confirmed" /
`TODO`:

| Level | What it means |
|---|---|
| **L0** | Stated from memory, a secondary source, or not yet checked. Always write `TODO: verify against source` next to it — never leave an L0 claim looking equivalent to a checked one. |
| **L1** | Confirmed against the paper's own text/PDF (the default target for everything in a `content/wiki/papers/<key>.md` page). |
| **L2** | Confirmed against the paper **and** the official code repository — the architectural claim matches what the released implementation actually does, not just what the paper's prose says. |

There is no L3 here: we are curating and summarizing papers for human readers, not producing a
machine-checked proof, so a Lean-style "fully formal, zero extra axioms" tier does not apply. L2 is
the ceiling, and most claims will reasonably stay at L1 — reaching for L2 is worth it mainly for a paper central to the wiki, where it's worth confirming the write-up matches the real code and
not just the paper's description of it.
