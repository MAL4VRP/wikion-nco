# Paper steps of this wiki

What this wiki's topic adds to the generic roles and workflows of `core/`. These rules are as binding as `AGENTS.md`. The core files call each section by a fixed
name, listed in `AGENTS.md`, "Topic parts". Paths are relative to the repository root unless they are links.

## Scope

The scope rules of this wiki, validated as `core/workflows/paper-analysis.md` says: before a paper enters the backlog,
and again before its analysis.

The wiki covers **neural combinatorial optimization**.

- **In scope (`scope/neuro-co`):** the paper proposes, analyzes or evaluates a *learned (neural)
  model* that constructs, improves or guides solutions to a *combinatorial optimization problem*. Examples:
  - the problems: routing (TSP/ATSP, the CVRP and its variants, orienteering and prize-collecting tours,
    multi-agent routing), scheduling, packing, graph problems and other CO problems;
  - the learning methods: constructive, improvement and hybrid neural methods (neural + search),
    trained by supervised, unsupervised or reinforcement learning;
  - surveys or benchmarks of such methods.
- **Background (`scope/background`):** not itself a neuro-CO paper, but a processed paper relies on it for a component it builds on, e.g. the Transformer, REINFORCE, Adam, normalization layers or seq2seq. It may be in the backlog only if a processed paper cites it, and it is processed only when a human explicitly asks
  for it *as background*.
- **Out of scope:** everything else, e.g. neural methods for tasks that are not combinatorial
  optimization, or classical optimization without a learned component.
  **Do not add it to the backlog and do not process it.** Report it in the reply with a one-line reason;
  if the human still asks for it, tag it `scope/background` and record the human's request in the
  page.
- **How to record it:**
  - Each backlog note starts with its scope (`in scope:` or `background:`).
  - Each processed page carries exactly one `scope/` tag in its frontmatter, plus a one-line "Scope"
    statement in its traceability block saying why it qualifies (problem studied + learned component).
  - Every `scope/neuro-co` paper has at least one `domain/` tag (`routing`, `scheduling`, `graph-optimization`, `assignment`, `packing`, `mip`, `sat`, `other`), matching the
    domain subfolders of `content/wiki/problems/`. A `domain/routing` paper must have real (not `n-a`) geometry and agent categories; other
    domains may use `n-a`.
  - `tests/check_docs.sh` enforces the tag rules.
- **When in doubt** (e.g. a paper whose learned model or CO problem is unclear), stop and ask the human
  before adding or processing it.

## Who may add a page

A public page of a paper, with its code, is added by one of:

- an author of the paper;
- a maintainer, with the authors' authorization;
- a maintainer, where there is no rights issue. What counts as none is not yet defined: until it is, a maintainer
  decides each such case.

Opening the pull request already publishes the page, so the condition holds from then. The pull request body says which
case applies, who authorized it and when, and which maintainer confirmed it (`.github/pull_request_template.md`). An
agent writes there only what the person told it. Anyone may list a paper, or a library or benchmark ("Listing a paper").

## Analysis step

For `research-analyst`: say which case of "Who may add a page" the person states, or that they state none. With the facets, give the solver-type placement, the columns it can answer and the ones it
cannot (`nco/workflows/paper-integration.md`). Name every new problem page, block page and
results table the paper needs, each table with its columns: they go in a structure pull request of their own
(`nco/rules/wiki-structure.md` 5).

**Shared pages the paper touches.** For each problem, role and block page the paper's facets name, read the
hand-written text and say whether it is wrong for this paper or excludes it (not whether it could say more, and nothing
about a table or a list). If it is, propose the corrected text: it goes in the structure pull request. List these pages
among the files read.

For step 3 of `core/workflows/paper-analysis.md`, which confronts the implementation with the paper:

- It also covers the internal implementation path for a class `D` entry.
- **What to compare:** architecture (encoder, decoder, attention/pointer, stated
  dimensions/heads/layers), input features and preprocessing, masking/feasibility, training objective
  and baseline, inference/decoding, and the training environment and reward (step 2).
- **What to inspect:** README, model/policy modules, configs, training/inference scripts, and the
  released weights and data or data-generation scripts.
- **Where it comes from:** look in file headers, comments and the README for code taken from other repositories, and
  name each with its licence (`none found` if none). Following a file that credits another source needs a person's
  approval (`nco/rules/code-rules.md`, "Licensing"): ask for it with the analysis, not after the code is written.
- **Code with no licence:** check the repository's licence before the gate. If none is found, the analysis states the
  repository, the commit and "licence: none found", and asks: "If you are an author of this paper and hold the rights
  to the code at `<repository>` (or have the agreement of those who do): do you allow this wiki's repository to adapt
  that code and to publish the result under this wiki's MIT licence?" Record the answer and its date.
  - Yes: the folder may follow the code. The pull request must be opened from that author's GitHub account, or
    confirmed in a comment from it, with the permission sentence of the template. An agent writes or ticks the sentence
    only after this yes. The agent cannot verify who answered; the person who merges checks the account (for example,
    that it owns or commits to the official repository) and confirms by merging.
  - No, no answer, or the person is not an author: the folder is written from the paper (`nco/rules/code-rules.md`,
    "Licensing"), unless the next item applies.
  - If the authors released trained weights and the answer is not yes, ask the person whether they approve reading the
    code as far as the weights need. If they do, the approval is recorded as in `nco/rules/code-rules.md`, "Licensing"
    (their GitHub account and the date go in the pull request body).
    Otherwise write from the paper and say in the pull request body that released weights exist and were not loaded.

Reviews and method families:

- Reviews and benchmarks get no rows on the component, training, inference, problem or category pages (a
  benchmark's own datasets and results rows are planned in `nco/rules/wiki-structure.md`).
- A benchmark page has `environments:`, the problems the benchmark provides environments for, or `[]` if its source
  names none (`nco/rules/wiki-structure.md` 3).
- **Method tags.** Every `scope/neuro-co` processed paper has at least one of `method/construct`,
  `method/improve`, `method/predict-once`, `method/predict-multi`, `method/formulate`, `method/exact-assist`, plus every
  orthogonal solver axis of `nco/rules/wiki-structure.md` 4.2 (learner, generation, composition, learned output,
  generality),
  and a row on each matching `content/wiki/methods/solver-types/` page (the solver type is assigned when the paper is analyzed).
- **Depth by family.** Every `scope/neuro-co` paper gets a row in the modular decomposition, whatever its family. Rows on the
  component pages are required only for `method/construct` papers and background papers. Other families still get the training, problem, inference and category rows.
- **Taxonomy.** Every `domain/routing` processed paper has a row in the paper matrix of
  `content/wiki/problems/routing/taxonomy.md`.
- **Problem domains.** Every processed paper has a row on the `content/wiki/problems/<domain>/index.md` page of each of its
  `domain/` tags, added when the paper is analyzed.

## Listing a paper

A listed paper was read in full against its source and has no page. Its entry holds a link and tags
(`nco/rules/wiki-structure.md` 4.8): no result, number, comparison, description or code. A listed library or benchmark
follows the same steps with the fields of 4.9. A listed paper needs no backlog row. A change to an entry, such as a new version or a correction, follows them
too.

1. **Read the source** (`research-analyst`). Look the key up first (`uv run python tools/build_views.py --keys`), apply
   the scope rules, and read the whole paper as "Rights to sources" of `core/workflows/paper-analysis.md` allows.
2. **Proposal.** The analyst shows the entry it proposes, with the section that states each problem, and whether the
   person is an author. It writes no file and stops. The person approves or corrects it in a later request. If a problem has no page, the proposal says so: the page goes first in a structure pull request (`nco/rules/wiki-structure.md` 5, "a new problem"), or the entry waits. A value of 4.3 that the entry needs and the build does not accept is left out and
   named in the proposal and in the pull request body; a maintainer adds it in a rules pull request, and the entry is then
   changed and checked again. A block with no page does not hold the entry back. The proposal also says, as "Shared pages
   the paper touches" of the analysis step does, whether the hand-written text of a page its facets name is wrong for the
   paper or excludes it; the corrected text goes in the structure pull request.
3. **Write** (`knowledge-curator`): the entry, without `checked`, not yet committed. The build refuses it for that once its other fields pass,
   and stops there, leaving the rest unchecked: run `uv run python tools/check_paper_pr.py` to see that message now, and
   again, to the end, once `checked` is written.
4. **Check** (`scientific-validator`, a separate context): that `source` leads to the paper the key names, each tag,
   each `described_in` section and the version. It reports exact corrections and, once the entry is right, the
   `checked` to write, `by` as `<tool>/<model-id>#scientific-validator`; it may give it for the entry with its corrections applied
   exactly. The curator applies it as given and then commits the entry. Any later change to the entry removes `checked` and needs a new one.
5. **Pull request** on a branch `listed/<name>` with one or more entries and no other file: the generated lists are
   rebuilt on `main` after the merge. Run `uv run python tools/check_paper_pr.py`. The body names each paper and
   version read, the agents and plan that wrote and checked, and the author line. The person pushes and opens the pull request; a maintainer merges.

The tools check the fields and values, that each problem has a page and a `described_in` line, that `checked` is filled
and the files the branch changes. They do not check that the whole paper was read, that the copy was allowed or that a
different run did the check.

## Removing a paper

A maintainer decides; anyone may ask ("Reporting a problem" in `RIGHTS.md`). The maintainer works on a branch
`move/<key>` and pushes it; another maintainer approves the pull request. The body gives no reason. No agent reads a
source for this. Git history still holds what was removed. An edit that only removes needs no new validation.

`uv run python nco/tools/remove_paper.py <key>` does the mechanical part on a clean `move/<key>` branch: R2 or R3 by
what the key has, and R1 with `--keep-listed`. It commits nothing, rebuilds, and lists the lines that still hold the key.
An agent may run it, and draft the rest of the table's hand work, when a maintainer asks; the maintainer pushes. The
steps below are what it does and what is left; in the table, "by hand" for a page's files, a listed entry and a
`sources` entry or unused footnote is what the script does. It takes a review or a
benchmark out the same way (R2: the page, its row in the folder's `index.md`, the `sources` entries and unused footnotes;
R3: a listed benchmark's entry); a benchmark is not moved down by script, and the line of a library under "Used by" on
`benchmarks/libraries.md` and its footnote definition are settled by hand, so the script's rebuild fails until they are
gone.

- **R1, page down to a listed entry:** draft the entry (`uv run python nco/tools/export_listed.py --include-all`, and
  take the paper's entry from the output; the page must give `described_in`), fill `checked` with the `by` and `at` of the page's newest `verified` entry
  that counts (a page with none is not moved down without a check of the entry), put it in `content/meta/listed.yaml`
  and remove the page's files. After the build, `uv run python tools/build_views.py --keys` gives the paper's status as `listed`; the paper is no longer
  in `content/meta/papers.json`.
- **R2, page removed:** remove the files; after the build `git grep -nw <key> -- content` finds nothing.
- **R3, listed entry removed:** remove the entry; after the build `git grep -nw <key> -- content` finds nothing.

A key can also be named outside `content/` (`RIGHTS.md`, tests): see below the table.

In each case do the hand work of the table, then run `uv run python tools/build_views.py` and `bash tools/check_all.sh`
on the branch; the pull request carries the regenerated files. Delete each `sources`
entry that points to a removed page (`tests/check_docs.sh` names them; in R1 the build writes the entry again in its
listed form) and each footnote definition of the key that is left unused (the Markdown tests of `bash tools/check_all.sh`
name them). In R2 the build refuses to run while a page still writes the key, and names the page.

| Trace of the paper | R1 | R2 | R3 |
|---|---|---|---|
| Page, `content/code/<key>/`, `content/meta/models/<key>.json` | by hand | by hand | none |
| Listed entry | made | none | by hand |
| `papers.json`, generated rows, counts, results tables | rebuilt | rebuilt | rebuilt |
| The key in hand-written text | the build links it to the source | by hand: an ordinary citation | by hand |
| `sources` entries and footnotes on other pages | by hand | by hand | by hand |
| Idea rows, "Addressed by", review-log lines, `log.md` lines | by hand | by hand | by hand |
| Text drawn from the paper that does not name it | by reading | by reading | none |
| Site | redeploy | redeploy | redeploy |

`git grep` misses a paper named by its authors or title: a person reads for those. Some keys are named in tests and
rules; removing one of those means changing them. The maintainers keep a private list of papers not to add again, by
arXiv number or DOI, and look a paper up there before a merge.

## Own stage: code

Stage 3 of `paper-pipeliner`. Its roles are this wiki's:

| Role | Kind | Workflow | May write |
|---|---|---|---|
| [code-implementer](../agents/code-implementer.md) | maker | [code-reimplementation.md](code-reimplementation.md) | `content/code/<key>/`, the page's `## Code`, the Reproduction cells of its results rows |
| [code-reviewer](../agents/code-reviewer.md) | checker | [code-reimplementation.md](code-reimplementation.md) | no repository file; it reports readability findings the code-implementer applies |

3. **Code** - role `code-implementer`, workflow `nco/workflows/code-reimplementation.md`, for a `scope/neuro-co` paper
   (a background paper only if the human asks). It ends with a `code-reviewer` pass in a separate context
   (`nco/agents/code-reviewer.md`), at most two rounds. A
   benchmark has no `content/code/` folder, which the checks keep for registered papers: its page links its official
   code and confronts it with the paper.

- A paper whose page has no `## Code` status resumes at this stage (a benchmark has none and skips it).
- After stages 3 and 4, also run `uv run python nco/tools/validate_code.py`, `uv run ruff check content/code/<key>` and
  `uv run pytest nco/tests/test_code.py -k "<key> or model_trees or training_case" -m "not slow"`. CI runs every folder.

## Validation checks

For `scientific-validator`, besides the checks of its role:

- Re-check the paper's `content/code/<key>/` too, against the PDF and the official repository.
- Check the architecture details and the `## Code` status.
- For code with no licence, report which case of "Licensing" the licence line claims and whether the folder fits it: no
  official names and no weights loaded when written from the paper; marks only on the parts "Trained weights first"
  lists under the weights exception; the permission sentence in the pull request body under the author's permission.
  Give findings on a folder written from the paper in words and values, with no code.
- For math escapes, open the formulas in the page's `modular-decomposition` row and in a component role page.
- Display formulas: each one is on one line, or has `$$` alone on its first and last line (`core/rules/okf-conventions.md`).
- Box tags: confirm that each `<!-- box: <code> -->` block describes the box it names, and that the code
  the `# wiki: <code>` markers of `content/code/<key>/` tie to that box is what the block talks about. Report mismatches under
  "box tags".
- The cells of the columns (`columns:`, `nco/rules/wiki-structure.md` 4.11): check each against the PDF. Run
  `uv run python nco/tools/columns.py <key>` on the tree you read and report the entry
  `columns_verified += { by: <producer>/<model-id>#scientific-validator, at: <time>, cells: <the printed map> }`, with every
  filled cell in it, next to the page's `verified` entry. When only some cells changed since the newest counting entry,
  check those and carry the others over. Never propose it for cells you filled.
- `not-stated` (an RL baseline or a component role): search the paper for what it says and report where you looked. Confirm it
  only if the paper states nothing; if it states the value, give that value.
- Every column of the paper's roles and blocks has a cell, or the analysis says why one is left out; each source holds
  what the cell says. `described_in` names a section for every problem, and the listed entry made from the page is right.
- Results rows: re-read each `reported` number, gap and `reference` against the paper's table. The build
  checks that gaps agree with the values and the stated reference; a refusal it reports, or a reference the paper
  names differently, is a claim error.

## Pull request rules

What `core/workflows/pull-request-review.md` asks of the topic.

- Section 3: do not push `paper/<key>` or open its pull request while the person has stated no case of "Who may add
  a page". Say so and stop; the work stays local. A correction needs no case: the page is already public.
- Before a merge (section 5): for a new page, the case of "Who may add a page" is stated in the body and confirmed, and
  the paper is not on the maintainers' private list; a corrected page has a `verified` entry later than its
  `generated.at`; a `listed/` pull request carries the listed files only, with `checked` filled by a different run than
  the writer; a `structure/` pull request changes no rules or test file beyond the edits that
  `nco/rules/wiki-structure.md` 5 names for the approved analysis, and each shared page whose hand-written text it
  writes or changes carries both checks of 4.10 in the body.
- **Correcting a merged paper.** Anyone may propose it. A correction of a merged page or code, or a move to a new arXiv
  version of its source, goes on `paper/<key>-r<n>` (`n` a number no branch of that paper has used), as one commit
  `Correct paper <key>: <summary>` with the paper's own files only, in a pull request titled `Correct paper <key>`. The
  person names the correction and approves it before anything is written. That approval stands for the approved analysis that the curator's role asks for. For a new version, `research-analyst` reads
  that version and reports what changes; its rule to stop at a processed paper does not apply. The role that owns the
  part writes it (`knowledge-curator` the page, `code-implementer` the code), adds a `changelog` entry and moves
  `generated.at`. `scientific-validator` checks the changed claims in a separate context, and `code-reviewer` the code
  if it changed. The page then carries a `verified` entry later than `generated.at`, and a `columns_verified` entry
  that counts if a cell or the source changed.
