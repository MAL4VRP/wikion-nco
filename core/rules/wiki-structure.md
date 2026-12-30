# Wiki base structure

The reference layout of `content/wiki/` that any Wikion shares. Every future change to the wiki, whether a processed paper or a
restructuring step, must be consistent with this base and with the topic's structure, which adds its tree, its page
types, its vocabularies and its rows. The two files are one base. Section numbers are shared between them: a number
missing here is in the topic's structure. Paths are relative to the repository root unless they are links.

Parts that each topic writes for itself have fixed names here; `AGENTS.md`, "Topic parts", gives their files.

## 0. How to use this file

- **Before writing to `content/wiki/`**, find the page type (section 3) and the vocabulary (section 4 of the topic's structure)
  that apply, and follow them. A new page goes where the tree (section 2 of the topic's structure) puts it.
- **A change never moves away from the base.** When an update does not fit (a new kind of page, axis or value),
  stop and propose a change to this file or the topic's structure to the human. Do not improvise a structure.
- **Changing this file or the topic's structure** is a structural decision: it needs the human's approval, a version bump
  and a line in section 7 of the topic's structure. `AGENTS.md` and the rule files it lists take precedence on process
  rules (human gate, git, verification); this file and the topic's structure take precedence on layout and vocabulary.
  The topic's structure adds to this file and does not contradict it.

## 1. Principles

1. **One concept per page.** A page is about one paper or one other thing that a page type of section 3 names.
2. **The paper page is the source of truth.** A fact about a paper is written once, on `content/wiki/papers/<key>.md`, in
   its frontmatter facets (section 4 of the topic's structure), its bookkeeping fields (section 4.6) or its body. Other pages list or summarize
   it, with a footnote to the paper (for a listed paper, to the source its entry gives); `content/wiki/log.md`, `content/wiki/ideas/from-papers.md`, `content/wiki/ideas/from-agents.md`,
   `content/meta/backlog.md`, `content/meta/papers.json` and every generated block are assembled from those pages, never hand-edited
   in a paper PR.
3. **Generated tables live in marked blocks inside hand-written pages**:
   `<!-- generated:begin NAME -->` … `<!-- generated:end NAME -->`. `tools/build_views.py` rewrites only the text
   between the markers, from the paper facets; nobody edits inside a block by hand. The generator also adds every
   paper a block cites to the page's `sources`, so its footnotes resolve, and never touches `generated` or `verified`,
   which describe the hand-written prose.
4. **Knowledge stays in `content/wiki/` (the OKF bundle); bookkeeping goes to `content/meta/`; project docs to `docs/`.**
5. **Classification is faceted.** A paper is placed on several independent axes (section 4 of the topic's structure), not
   in one box.
   Where the reviews disagree on a placement, the paper page records each review's view and the wiki's choice.
6. **No placeholder pages.** A page for a planned concept is created only with its first processed or listed paper
   (`core/rules/okf-conventions.md`, paper link policy); until then it is named in plain text with `(planned)`. The one
   exception is a shared page that the topic's structure defines: it may exist with no paper, because what it says is general knowledge about the
   concept, true whatever papers the wiki has, and everything else on it is written by the build and is empty until a paper arrives.

## 3. Page types

Every page carries the OKF frontmatter of `core/rules/okf-conventions.md` (`type`, `title`, `description`, `section`, `tags`,
`generated`, `sources`; `status`, `stale_after`, `verified` where they apply). The `type` values are fixed, by this
table and the one of the topic's structure together:

| `type` | Where | Written by | Required content |
|---|---|---|---|
| `paper` | `papers/<key>.md` | hand | Facets (section 4 of the topic's structure); BibTeX; screening; `## Summary` as the first section (4.12); `## Code repository`; `## Paper vs. implementation consistency`; L0–L2 levels; and what the topic's structure adds |
| `review` | `reviews/<key>.md` | hand | Citation; its taxonomy as stated; stated gaps; disagreements with processed pages |
| `benchmark` | the folder that the topic's folder roles name, with an `index.md` registry | hand | Citation; its contributions as `contrib/` tags (`dataset`, `library`, `results`, at least one); what it provides; its findings as reported; cautions; disagreements with processed pages |
| `concept` | `methods/`, `training-inference/`, guides | hand | One concept; sources |
| (generated block) | inside any page of the two tables | `tools/build_views.py` | Between `generated:begin/end` markers; one footnote per row to the paper page, or to a listed paper's source; never edited by hand |
| `note` | `content/meta/` (outside the bundle) | hand | Bookkeeping: backlog, to-do, prompt, source lists; no OKF obligations |
| `ideas` | `ideas/from-papers.md`, `ideas/from-agents.md` | built from the fields of paper pages | A row per idea: its source (paper and section) or the pages it rests on, its status and what has addressed it; a paper PR does not edit it |

The current type `index` is not used: `index.md` files have no frontmatter except the root's `okf_version`.

## 4.3b Token usage (`analysis_usage:`)

Optional. A pass may add one entry: `by`, `at`, `stage` (analysis, integration, `code` (the topic's own stage), validation, re-verification), optional
integer `input_tokens`, `output_tokens`, `total_tokens`, and `source` (where the numbers come from, `not reported` or `not shared`).
Nothing requires the list or any entry: a contributor may keep the numbers, or the passes, private, and a page with no entry
passes. An entry has no other key: in a `{...}` entry a comma ends a value and starts a key, so the `source` text is
quoted when it holds a comma, and the build refuses a key that this section does not name. Who processed and checked a paper is in `generated`, `verified` and `changelog`. `tools/build_views.py` validates the
entries that exist and sums their numbers in the registry and `content/meta/papers.json` ("not recorded" when there is none).

## 4.6 Per-paper bookkeeping (`changelog:`, `ideas_*`)

The shared bookkeeping files are filled from fields of each paper page's frontmatter. A paper PR edits those fields and
leaves the shared files alone.

```yaml
changelog:
  - {at: 2026-11-21T12:00:00+00:00, by: <tool>/<model>, summary: "Added <key>, read against its PDF and official code"}
ideas_from_papers:
  - {id: I42, idea: "…", source: "<key>, §6", status: open, addressed_by: "—"}
ideas_from_agents:
  - {id: A17, idea: "…", grounding: "content/wiki/taxonomy.md; <key>", status: strengthened, last_change: 2026-11-21}
ideas_review:
  - {at: 2026-11-21, by: <tool>/<model>, summary: "Checked A1–A21 against the wiki's papers; A17 strengthened"}
```

- `changelog` becomes a `- <summary> Agent: <by>.` bullet under `## <date>` of `content/wiki/log.md`, newest date first.
- `ideas_from_papers` adds or replaces `I<n>` rows in `content/wiki/ideas/from-papers.md`; `source` must name the paper key
  and section/quote.
- `ideas_from_agents` adds or replaces `A<n>` rows in `content/wiki/ideas/from-agents.md`; `grounding` must cite wiki pages.
- `ideas_review` adds bullets to that page's Review log; the assembler lists in `reviewed_against` the papers that carry such an entry
  and advances `last_reviewed`.
- Duplicate summaries and row ids are ignored or replaced, so rerunning the assembler is idempotent.
- **Several papers may carry a copy of the same row** (each copied it from `main` when it was processed). The
  assembler merges the copies instead of letting the last paper in key order win, which dropped newer updates:
  - `last_change` of an `A<n>` row is the union of the dated segments of every copy and of the current table, in
    date order, each segment once;
  - `addressed_by` of an `I<n>` row is the union of the `; `-separated clauses of every copy (oldest paper first),
    with one leading "Partly:" / "Not tested.";
  - the `idea`, `grounding` and `status` of an `A<n>` row come from the copy whose own `last_change` has the newest
    dated segment; on a tie, from the paper processed later;
  - the `idea`, `source` and `status` of an `I<n>` row come from the copy of the paper processed most recently. A paper's
    processing date is the earliest `changelog` date; later corrections to the page don't change it;
  - to change an `A<n>` row, edit your paper's copy and add a dated segment to its `last_change`. To correct an `I<n>`
    row, edit the copy of the most recently processed paper that carries it, in a pull request of its own, not a paper
    one. To drop a clause, ask for a rule change;
  - when copies that tie on date differ, the assembler prints a warning naming the row and the papers. It refuses a
    `changelog` or `last_change` date in the future;
  - when the assembly changes the status of a row, or keeps a status that a paper it is adding contradicts, it prints a
    note naming the row, the statuses and the paper or papers. Before a paper pull request is merged, the notes of its
    `tools/check_paper_pr.py --merge` check (section 4 of `core/workflows/pull-request-review.md`) are read, and the human
    who merges confirms that each is meant.

## 4.12 Writing for the reader

Rules for the hand-written text of a paper page. They apply to a page written, or whose content changes
(`generated.at`), from 2027-01-04 on. An older page stays as it is until its content is corrected; that correction then also brings the page to
these rules, and the validator checks the new text.

1. **Summary first.** The first section is `## Summary`: the problem, what the paper does, its main result and its main
   limit, in a few sentences and at most 200 words. It says nothing that the rest of the page does not trace to a source.
2. **Spell out.** An abbreviation is written out where the page's text first uses it, `Long Form (LF)`, and a technical
   term is explained in a few words or linked to its page. The topic's known abbreviations need neither.
3. **One name for one thing.** A concept keeps one name in the text, the tables and the rows. Where the paper uses
   another name, the page gives it once, next to the wiki's.
4. **One place for one subject.** A subject is explained in one section, and the others point to it. The summary, and the
   rows that the comparative tables need, may repeat it in short.
5. **Say what a table shows.** A sentence before a table says what its cells are and, for results, what they are compared
   with. It draws no conclusion that the paper does not state.

`core/tools/check_writing.py`, which `tests/check_docs.sh` runs, fails a page without a summary in that place and length,
and notes abbreviations that are never spelled out. A note fails nothing: it may be the name of a method. The rest is
read by the writer, and by the validator, who reports it as a suggestion apart from the claims: a fault of writing
alone never makes the verdict `CHANGES REQUIRED`.

**Where the rules come from.** They are adapted from B. Mensh and K. Kording, "Ten simple rules for structuring papers",
*PLOS Computational Biology* 13(9): e1005619, 2017, <https://doi.org/10.1371/journal.pcbi.1005619> (CC BY). That article
is about writing one's own paper; a wiki page describes the work of others and is searched for facts, so only part of it
is used:

| Here | There | Change |
|---|---|---|
| 1 | Rules 1 and 5: one central contribution; a complete story in the abstract | a summary of the page, with no case for the work's importance |
| 2 | Rule 2: define technical terms, avoid abbreviations | abbreviations are allowed once spelled out |
| 3 | Rule 4: do not use a different word for the same concept | extended to tables and rows |
| 4 | Rule 4: cover each subject in only one place | the summary and the rows may repeat it |
| 5 | Rule 7: a figure's title gives the conclusion, its legend how it was made | the sentence describes the table and does not conclude |

Left out on purpose: the context-content-conclusion order inside each paragraph (Rule 3), which serves a patient reader
and would ask the writer for conclusions with no source, and the rules on why the work matters and on its future
(Rules 6 and 8), since a page stays neutral. Rules 9 and 10 are about the author's process.

## 5. Extension rules

| When an update needs… | Do this | Approval |
|---|---|---|
| an open question, limitation or future-work pointer | a row in `ideas/from-papers.md` (stated by a paper or review) or `ideas/from-agents.md` (agent's own), never both | part of the analysis |
| a new page type or top-level folder | propose it | human, change to this file or the topic's structure |
| a placement on which reviews disagree | record each review's placement on the paper page, choose one with a reason | part of the analysis |
