# Architecture

A map of the repository for humans and agents: what lives where, how the parts depend on each other, and which
command checks what. Detailed rules are linked, not repeated. What the wiki is, and how to read it, are in the
[README](../README.md) and on the [site](https://mal4vrp.github.io/wikion-nco/).

## Folders

| Folder | Holds | Written by | Rules |
|---|---|---|---|
| `content/wiki/` | The knowledge: an OKF v0.3 bundle of papers, reviews, benchmarks, problems, methods, components, training and inference, performance, ideas, and the changelog `content/wiki/log.md` | agents, after the human gate | [core/rules/wiki-structure.md](../core/rules/wiki-structure.md), [nco/rules/wiki-structure.md](../nco/rules/wiki-structure.md), [core/rules/okf-conventions.md](../core/rules/okf-conventions.md), [nco/rules/wiki-folders.md](../nco/rules/wiki-folders.md) |
| `content/code/<Model>_<Author>_<Year>/` | One self-contained PyTorch reimplementation per processed paper | `code-implementer` | [nco/rules/code-rules.md](../nco/rules/code-rules.md), [nco/rules/code-style.md](../nco/rules/code-style.md) |
| `core/` | What any Wikion can use: `rules/` (the OKF conventions, the wiki structure and the verification checklist), `agents/` (the generic roles), `workflows/` (the analysis, the knowledge integration, and the review and pull request) and `tools/` (the generic wiki checks) | the session the user instructs | `AGENTS.md` |
| `nco/` | What belongs to this wiki's topic: `vocabulary.yaml` (the controlled word lists), `columns.yaml` (the columns of the role and block tables), `rules/` (the code rules and style, and this wiki's folders, structure and checklist), `agents/` (the code roles), `workflows/` (the code step, and what the topic adds to each paper step), `tools/` (the generator, the topic's wiki checks, and the code tools, `validate_code.py` among them) and `tests/` (the tests of the generator, the code tools and `content/code/`) | the session the user instructs | `AGENTS.md` |
| `wikion.yaml` | The marker of a Wikion's root: scripts find the root by looking upwards for it, and `topic: nco` names the folder of this wiki's subject | the session the user instructs | `AGENTS.md` |
| `frontend/` | The read-only site: `site/` (Astro), `tools/` (which generate its data from the wiki and the code; none of that data is committed) and `tests/` (the data tests). It may use `core/` and `nco/` | the session the user instructs | [frontend/README.md](../frontend/README.md) |
| `content/meta/` | Bookkeeping outside the bundle: the paper backlog (with each candidate's status), the to-do list, the analysis prompt, external paper lists | agents and humans | [core/workflows/paper-analysis.md](../core/workflows/paper-analysis.md) |
| `docs/` | Project documentation: this map and `guides/` (optional per-tool setup) | the session the user instructs | `AGENTS.md` |
| tool adapter folders (`.claude/`, `.opencode/`, …) | Local adapters of a given agent tool, pointing to `core/agents/` and `nco/agents/`; not part of the rules. Optional per-tool setup: [guides/](guides/README.md) | each user | [core/agents/README.md](../core/agents/README.md) |
| `tools/` | `build_views.py` (the build and bookkeeping command; the generator is `nco/tools/build_views.py`), `check_paper_pr.py` (source-only PR check), `check_sources.py` (records of sources, see [../RIGHTS.md](../RIGHTS.md)), `check_all.sh` (every check in one command), the pull request tools `check_pr_base.py` (reviewed work reaches `main`) and `check_pr_policy.py` (a paper PR holds only its own files) | — | — |

`core/` never depends on `nco/` or on this wiki's topic: `tests/test_boundary.py` searches `core/` and the two pull request
tools of `tools/` for the topic's words. Its list of accepted lines, `tests/boundary_accepted.txt`, is empty. `nco/` and `frontend/` may use `core/`.

## How it works

### How anything gets in

```mermaid
flowchart LR
  a(a person):::person ~~~ b(an agent that writes):::writer ~~~ c(an agent that checks):::checker ~~~ d(automatic):::auto ~~~ e(a paper with a page):::paged
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
  classDef auto fill:transparent,stroke:#8a9099,stroke-width:2px,stroke-dasharray:5 3
  classDef paged fill:#5ee0a0,stroke:#17a06a,stroke-width:2px,color:#0b1020
```

```mermaid
flowchart LR
  P(You ask):::person --> A(An agent reads<br>and proposes):::writer --> G(You approve):::person --> W(An agent<br>writes):::writer --> C(Another agent<br>checks):::checker --> M(A maintainer<br>merges):::person
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
```

After a merge the tables and lists rebuild by themselves. A removal is the exception: only a maintainer decides it.

### What can you do?

```mermaid
flowchart TD
  Q(I want to...):::person
  Q --> A("A · add a paper's page"):::none
  Q --> L("B · list a paper: link and tags only"):::none
  Q --> C("C · correct a page"):::none
  Q --> R("D · ask for a removal"):::none
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef none fill:transparent,stroke:#8a9099,stroke-width:2px
```

<details><summary>A to D, step by step</summary>

#### A. Add a paper's page (an author, or a maintainer: [who may add a page](../nco/workflows/paper-steps.md#who-may-add-a-page)) · `paper/<key>`

```mermaid
flowchart LR
  a(research-analyst<br>reads):::writer --> g(you approve):::person --> w(curator writes the page,<br>implementer the code):::writer --> v(code-reviewer and<br>validator check):::checker --> p(you ask for<br>the pull request):::person --> m(maintainer<br>merges):::person
  g -.-> s("only if a problem, component<br>or table has no page:<br>its structure PR merges first, path E"):::optional -.-> w
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
  classDef optional fill:transparent,stroke:#8a9099,stroke-width:2px
```

If the analysis says the paper needs a problem, component or results table that has no page yet, that page goes in its own `structure/<name>` pull request (path E), which a maintainer merges before the paper's pull request. The analyst states it in the proposal, before you approve.

#### B. List a paper (anyone) · `listed/<name>`

```mermaid
flowchart LR
  a(research-analyst<br>proposes):::writer --> g(you approve):::person --> w(knowledge-curator<br>writes the entry):::writer --> c(scientific-validator<br>checks):::checker --> p(you open the<br>pull request):::person --> m(maintainer<br>merges):::person
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
```

#### C. Correct a page (anyone) · `paper/<key>-r<n>`

```mermaid
flowchart LR
  g(you name and<br>approve the fix):::person --> w(knowledge-curator<br>or code-implementer):::writer --> c(scientific-validator<br>and code-reviewer for code):::checker --> m(maintainer<br>merges):::person
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
```

#### D. Remove · `move/<key>`

```mermaid
flowchart LR
  q(anyone asks):::person --> e(a maintainer decides;<br>remove_paper.py edits):::person --> o(another maintainer<br>approves):::person
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
```

</details>

<details><summary>Two more paths: E and F</summary>

#### E. A new or corrected shared page · `structure/<name>`, merged before the paper

```mermaid
flowchart LR
  g(approved with<br>the analysis):::person --> w(knowledge-curator<br>writes):::writer --> s(second reader:<br>a person or another agent):::checker --> v(scientific-validator):::checker --> m(maintainer<br>merges):::person
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
```

#### F. Benchmark or review page · `benchmark/<key>`

A benchmark page is for a source with a dataset, a library or a measured comparison, and no model of its own; a library
has no page type of its own and is a benchmark page that is also listed on the libraries page. Reviews are a separate
kind, in their own folder.

```mermaid
flowchart LR
  a(literature-reviewer<br>reads):::writer --> g(you approve):::person --> w(literature-reviewer<br>writes):::writer --> c(scientific-validator):::checker --> m(maintainer merges):::person
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
```

</details>

### Where does it go

| What you have | Where it goes | Branch |
|---|---|---|
| A paper that proposes a model or a method | a page, `content/wiki/papers/<key>.md` | `paper/<key>` |
| The same, noted without a page | an entry in `content/meta/listed.yaml` | `listed/<name>` |
| A dataset, a library or a measured comparison, with no model of its own | a page, `content/wiki/benchmarks/<key>.md`; a library also appears on `content/wiki/benchmarks/libraries.md` | `benchmark/<key>` |
| The same, noted without a page | an entry in `content/meta/listed-benchmarks.yaml` | `listed/<name>` |
| A survey, review or tutorial | a page, `content/wiki/reviews/<key>.md` | `benchmark/<key>`, for now |

### Where a paper can be

```mermaid
flowchart LR
  N(Not in the wiki):::none
  L(Listed: link and tags):::listed
  P(Has a page):::paged
  N -->|"B · list"| L
  L -->|"A · add a page"| P
  N -->|"A · add a page"| P
  P -->|"D · move down"| L
  L -->|"D · remove"| N
  P -->|"D · remove"| N
  classDef none fill:transparent,stroke:#8a9099,stroke-width:2px
  classDef listed fill:transparent,stroke:#17a06a,stroke-width:3px,stroke-dasharray:5 3
  classDef paged fill:#5ee0a0,stroke:#17a06a,stroke-width:2px,color:#0b1020
```

Up: anyone may list; a page needs an author or a maintainer. Down: maintainers only. Before it has a page a paper is in the backlog: `backlog`, `in analysis`, `awaiting approval`, then written or `rejected`.

### A shared page (problem, role or block)

The text is written by an agent or a person and checked twice. The tables under it are generated.

```mermaid
flowchart LR
  w(text written):::writer --> c(checked twice):::checker --> d(page says:<br>Text last checked):::auto --> n(new paper merged):::auto --> s(page says:<br>papers added since):::auto
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
  classDef auto fill:transparent,stroke:#8a9099,stroke-width:2px,stroke-dasharray:5 3
```

For each new paper the analyst reads the text; if it is wrong for the paper or excludes it, the fix is checked and merged before the paper.

### What runs by itself

No agent runs by itself or on a schedule. Only scripts do, on GitHub, when a pull request or a merge happens.

```mermaid
flowchart LR
  p(pull request opened):::auto --> c(scripts run the checks<br>and label it):::auto --> m(maintainer reads<br>and merges):::person --> r(scripts rebuild tables,<br>re-run checks and the site build):::auto
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef auto fill:transparent,stroke:#8a9099,stroke-width:2px,stroke-dasharray:5 3
```

### What a maintainer does

- **Before each merge:** reads the pull request, its checks and the validator's report, and who may add the page.
  A check that says "failed at startup" is a workflow that GitHub could not start (an invalid file, or a setting such as the
  Actions policy for `pull_request_target`); it runs no job and, with no required checks on `main`, does not block the merge, so it has to be looked at.
- **When asked:** removes a paper, review or benchmark, or moves a paper's page down.
- **Every so often:** runs `uv run python nco/tools/list_rechecks.py`, which lists first the shared pages with no current
  check, then those with the most papers added since their last one, and starts a validator on those they pick.

### The agents

A person starts each one, in any coding agent that reads `AGENTS.md`. The letters are the paths it works on.

```mermaid
flowchart LR
  a("<b>research-analyst</b><br/>proposes what to add<br/>A B C"):::writer ~~~ b("<b>knowledge-curator</b><br/>writes the pages<br/>A B C E"):::writer ~~~ c("<b>code-implementer</b><br/>writes the code<br/>A C"):::writer ~~~ d("<b>literature-reviewer</b><br/>reviews, benchmarks<br/>F"):::writer
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
```

```mermaid
flowchart LR
  e("<b>scientific-validator</b><br/>checks against the paper<br/>A B C E F"):::checker ~~~ f("<b>code-reviewer</b><br/>checks code is readable<br/>A C"):::checker ~~~ g("<b>paper-pipeliner</b><br/>runs the others for one paper<br/>A B C F"):::writer
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
```

The outline boxes check and change nothing; the last box runs the others, stopping where you approve. A shared page also gets a second reader, a person or another agent, which has no role of its own.

### Principles

1. **A person decides.** A person starts every path and approves what will be written. No agent merges, pushes `main` or
   force-pushes; the only branch an agent may push is a paper's `paper/<key>` (or `benchmark/<key>`), and only when the
   person asks for the commit.
2. **Nobody validates their own work.** A check runs in a separate context from the writer and only reports; the writer
   applies it.
3. **Every claim has a source.** Sources are read from arXiv or a Creative Commons copy and restated in the wiki's own
   words. What could not be verified is marked, not guessed.
4. **Facts are structured data, kept in one place.** A paper's facts sit in the front matter of its page, or in its
   listed entry. Tables, lists and counts are generated from them and never edited by hand.
5. **Everyone stays in their own files.** Each agent role has a write limit. A paper's pull request holds only its page,
   its code folder and its model record (or its listed entry), so two papers do not collide. Rules files have one writer
   at a time.
6. **Shared pages hold general knowledge.** Their hand-written text names no paper; papers appear there only in
   generated lists. So the text stays true when a paper leaves.
7. **Any paper can be taken out.** A page can move down to a listing or be removed. A script does the mechanical part when a maintainer
   decides, and git history keeps what was removed.
8. **Adding a paper does not cost its author more as the wiki grows.** Their agents read that paper, lists that get longer
   and the shared text it touches, and test only its code folder; whole-wiki checks are machine time, and CI runs every
   test. A new column is filled for earlier papers by the maintainers.

## Agents

Each role is defined once, independently of any agent tool, in [`core/agents/`](../core/agents/README.md) (the code
roles in `nco/agents/`); its file points to its workflow, and a tool binds it through a thin local adapter. Makers and
the checker are kept apart, and the human gate sits between analysis and integration.

| Role | Kind | Workflow | May write |
|---|---|---|---|
| `research-analyst` | maker | [paper-analysis.md](../core/workflows/paper-analysis.md) | only the paper's status in `content/meta/backlog.md` (reports the analysis) |
| `literature-reviewer` | maker | [paper-analysis.md](../core/workflows/paper-analysis.md) (reviews, backlog triage) | `content/meta/backlog.md`; review pages and `content/wiki/ideas/` after approval |
| `knowledge-curator` | maker | [knowledge-integration.md](../core/workflows/knowledge-integration.md) | `content/wiki/`, `content/meta/backlog.md`, and the listed files for an entry |
| `code-implementer` | maker | [code-reimplementation.md](../nco/workflows/code-reimplementation.md) | `content/code/`, the paper page's `## Code` section, the performance "Reproduction" column |
| `code-reviewer` | checker | [code-reimplementation.md](../nco/workflows/code-reimplementation.md) | no file; reports readability findings on `content/code/<key>/` against [code-style.md](../nco/rules/code-style.md) |
| `scientific-validator` | checker | [pull-request-review.md](../core/workflows/pull-request-review.md) | no file; reports exact `verified` entries (and `analysis_usage` where kept) for the author to apply |
| `paper-pipeliner` | orchestrator | all four, in order; stops at the human gate and resumes from the recorded state; validation in a separate context (sub-agent or session) | what the role it plays may write |

Write limits are stated in each role's `may_write`. Some tools can narrow writes by path, but not to a YAML field
or a Markdown section, so a path limit is still a rule the role follows and the checks enforce where they can.

### Who runs what, and when

No agent runs on a schedule and none starts by itself: a person starts every agent session, in any tool that reads
`AGENTS.md`, and names the paper or the change.

Planned, not built: filling a new column for earlier papers (the analyst reads, the curator or a person applies);
comparisons and ideas written by their own agents and checked per sentence by the validator; a re-check of merged pages
after a rule change, started by a maintainer; the re-review of the ideas pages, which nobody
runs until a maintainer starts one. The second reader of a shared page has no role file: it is any person or agent
other than the writer (4.10).

| Who | Kind | Reads, writes | When | Who starts it |
|---|---|---|---|---|
| `research-analyst` | maker | reads the paper and the official code; sets the paper's Status cell in `backlog.md` in the working tree, never in a commit; names every new problem, block and results-table page the paper needs | once per paper, before the human gate | the person, or `paper-pipeliner` |
| `literature-reviewer` | maker | `backlog.md`; review and benchmark pages and `ideas/` after approval | when a survey, review, benchmark or candidate list is named | the person, or `paper-pipeliner` |
| `knowledge-curator` | maker | in a paper PR, `content/wiki/papers/<key>.md` only (no derived file); its `may_write` is `content/wiki/`, the listed files for an entry and, outside a paper PR, `content/meta/backlog.md` | once per paper, after the gate | the person, or `paper-pipeliner` |
| `code-implementer` | maker | `content/code/<key>/`, `content/meta/models/<key>.json`, the paper's `## Code` section and the `reproduction:` entries of its results rows | once per in-scope paper, after its page is written | the person, or `paper-pipeliner` |
| `code-reviewer` | checker | nothing (report) | at the end of the code step, at most two rounds | the person, or `paper-pipeliner` |
| `scientific-validator` | checker | nothing (report); the author applies the `verified` entry it proposes | before the pull request, and again after a fix that moves `generated.at` | a sub-agent or a separate session, never the author |
| `paper-pipeliner` | orchestrator | whatever the role it plays may write | once per paper, end to end | the person |
| structure pull request | `knowledge-curator` | the new problem, block and results-table pages that the approved analysis names (`nco/workflows/paper-integration.md`) | after the gate, on a `structure/<name>` branch, merged before the paper branch is made | the person; checked by a second reader and `scientific-validator` |
| listed entry | `research-analyst` proposes, `knowledge-curator` writes, `scientific-validator` checks | an entry in the listed files (4.8, 4.9) on `listed/<name>`; `export_listed.py` drafts one from a page | when a paper is listed without a page, or moved down | the person ([listing a paper](../nco/workflows/paper-steps.md#listing-a-paper)) |
| removal | a maintainer decides; `remove_paper.py` | page, code, entry and their traces, on `move/<key>` | on request or decision | a maintainer; another approves ([removing a paper](../nco/workflows/paper-steps.md#removing-a-paper)) |
| maintainer session | no role file | rules, `core/`, `nco/`, shared pages, tools | per change | the session the maintainer is instructing |

Not agents, but they run the checks: for a change that is not a paper, `bash tools/check_all.sh` before each commit, by
whoever made the change; on a paper branch, `tools/check_paper_pr.py` and the code checks, by its author; and the
GitHub Actions workflows listed under "Checks", on pull requests and on pushes to `main`.

## Checks

| Command | Checks |
|---|---|
| `bash tools/check_all.sh` | everything below, in order, against the current committed derived files |
| `uv run python tools/check_paper_pr.py` | before a paper PR: builds the derived files on a copy of the tree and runs `tests/check_docs.sh` on them |
| `uv run python tools/check_paper_pr.py --merge origin/paper/<key>` | the same checks on the merge of a paper branch into `HEAD`, so a branch cut before a rule change is checked as it would merge now; run by hand (`core/workflows/pull-request-review.md`, section 4) |
| `bash tests/check_docs.sh` | registry, link policy, facets and generated views (`build_views.py --check`), OKF frontmatter, links |
| `uv run python tools/check_sources.py` | records of sources and code licences; long quotations ([../RIGHTS.md](../RIGHTS.md)) |
| `uv run python nco/tools/validate_code.py` | the static code rules |
| `uv run python nco/tools/export_listed.py` | drafts `content/meta/listed.yaml` from the paper pages, with `TODO` where a page cannot supply the value (`--check FILE` lists what is left) |
| `uv run python nco/tools/check_shared_pages.py [PAGE ...]` | checks the problem, role and block pages of 4.10 (`nco/rules/wiki-structure.md`) that a program can check: headings, generated blocks, digits, `et al.`, arXiv numbers, `generated.at`; with no page, those written from rule 1.28 on |
| `uv run python core/tools/check_writing.py [PAGE ...]` | checks that a paper page opens with a short summary and notes abbreviations it never spells out (4.12 of `core/rules/wiki-structure.md`); part of `tests/check_docs.sh`; with no page, those written from the rule on |
| `uv run python nco/tools/list_rechecks.py` | run by a maintainer: lists the shared pages due for a new check of their text (4.10); it reports, and fails nothing |
| `uv run ruff check` | lint of `content/code/`, `core/`, `nco/`, `tests/`, `tools/` |
| `uv run pytest` | the tests of `nco/tests/` (each code file's smoke test and a short training run per folder, the generator and the code tools) and the root tests (`tests/tools/`, `tests/test_boundary.py`, `tests/test_topic_names.py`); `-m "not slow"` skips the training |
| `bash frontend/tools/build_data.sh`, then `uv run pytest frontend/tests` and, in `frontend/site`, `npm run build`, `npm run check` and `npm test` | the site and its data (workflow `site.yml`; not part of `check_all.sh`) |

Six GitHub Actions workflows (`.github/workflows/`): `checks.yml` runs the source-only paper-PR check, rumdl and the code
checks on every pull request and every push to `main`; `regenerate-derived.yml` assembles and commits the derived files on `main` after a
paper PR is merged; `site.yml` builds the site from the checkout, checks it and, in `MAL4VRP/wikion-nco` only, publishes it to GitHub Pages; `paper-pr-policy.yml` labels a paper PR
and rejects files outside the paper's own, labels a `structure/` branch, and labels a `listed/` PR and refuses files outside the two listed ones; `pr-base.yml` (advisory) warns when reviewed work does not reach `main`; and `rehearsal.yml` runs the commands of `regenerate-derived` on a throwaway copy when a change touches what that workflow relies on.
`paper-pr-policy.yml` runs on `pull_request_target`, which GitHub blocks by default in public repositories: a repository that runs it needs an Actions policy that allows that event for this workflow (Settings, Actions, Policies; restrict events, allow `pull_request_target`, target the path `.github/workflows/paper-pr-policy.yml`), or every run fails at startup.
Tool-specific adapters are local and ignored; their setup lives in [`docs/guides/`](guides/README.md).

## State between sessions

- `content/meta/papers.json` (generated): every paper the repository knows (processed, review, backlog) with its status,
  page and arXiv / DOI / OpenReview ids; listed papers are in `content/meta/listed.yaml`. **Look a paper up here first**
  to see whether it is already processed.
- `content/meta/backlog.md`: each candidate's status before integration (`backlog`, `in analysis`, `awaiting approval`,
  `rejected`). An integrated paper leaves the backlog; its page then carries its state: `status` (draft or stable),
  the `## Code` status and the `verified` list.
- `content/wiki/log.md`: what each agent pass changed, newest first.
- `content/meta/todo.md`: open project and maintenance items.
- `git log`: read it at the start of a session.
