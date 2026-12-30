# Wiki base structure of this wiki

What `core/rules/wiki-structure.md` leaves to the topic. The two files are one base, with one version. Section numbers
are shared between them: a number missing here is in core's file. These rules are as binding as `AGENTS.md`.

**Version 1.34.** The reference layout and vocabularies of `content/wiki/`. Every future change to the wiki, whether a
processed paper or a restructuring step, must be consistent with this base.

## 0. How to use this file

How to use and to change the two files of the base is in section 0 of `core/rules/wiki-structure.md`.

- **Status.** `in place`: the element exists and is used as described. `planned`: it is not built yet.

## 1. Principles

- **Folders follow the primary axes:** problems by domain (each problem page holds the results of the processed papers on it), solver types by
  the role of learning. Every other axis is a facet with a membership page, not a folder.

## 2. Base tree

```text
content/wiki/                                   OKF v0.3 bundle
├── index.md                            entry point + "where does X live" map              in place
├── log.md                              the one changelog, newest first (OKF reserved)    in place
├── papers/
│   ├── <Model>_<Author>_<Year>.md      hand-written; source of truth; facets             in place
│   └── index.md                        guide + the generated registry (processed papers, analysis tokens)  in place
├── reviews/
│   ├── <Author>_<Year>_Survey.md       hand-written                                      in place
│   └── index.md                                                                          in place
├── problems/
│   ├── index.md                                                                          in place
│   ├── routing/        index.md (domain overview), <problem>.md, taxonomy.md             in place
│   ├── scheduling/     index.md, <problem>.md                                            in place
│   ├── graph-optimization/ index.md, <problem>.md                                        in place
│   ├── assignment/     index.md, <problem>.md  created with its first problem            planned
│   └── packing/        index.md, <problem>.md                                            in place
│       <domain>/<problem>.md           hand-written formulation + generated blocks:
│                                         "problem-<name>" (per-paper rows) and "setups-<name>" (the results by setup)
├── benchmarks/
│   ├── <Benchmark>_<Author>_<Year>.md  hand-written; type `benchmark` (core section 3)   in place
│   ├── index.md                        the registry of processed benchmarks              in place
│   └── libraries.md                    generated table of libraries, hand-written "Used by"      in place
├── performance/
│   ├── index.md  benchmarking-guidelines.md (hand-written)                               in place
│   ├── datasets.md                     datasets and benchmarks; per-paper table generated (`datasets` rows)  in place
│   ├── ranking.md                      generated from the results tables and their ranking specs  in place
├── methods/
│   ├── index.md                                                                          in place
│   ├── neuro-solver-taxonomy.md        axes, values, definitions, FMs and LLMs, review crosswalk  in place
│   ├── modular-decomposition.md        the comparison lens; paper matrix as generated block  in place (generated)
│   ├── solver-types/                   one page per leaf of the primary axis             in place
│   │   ├── learned-solvers/constructive.md   (sections: autoregressive, non-autoregressive)
│   │   ├── learned-solvers/improvement.md    (sections: small / large neighbourhood, population)
│   │   ├── learning-assisted-search/predict-once.md
│   │   ├── learning-assisted-search/predict-repeatedly.md  (sections: search guidance, latent search, heuristic generation)
│   │   └── learning-in-exact-solvers.md      planned: created with its first paper
│   ├── axes.md                         generated blocks: learner, generation, composition, output, generality  in place
│   └── classical-baselines.md                                                            in place
├── components/                         architecture components, two levels               in place
│   ├── index.md                        role list and block vocabulary
│   ├── roles/<role>.md                 embedding, encoder, decoder, decision-head, feasibility: prose + generated matrix
│   └── blocks/<block>.md               one page per building block: prose + generated "used by / roles / solver types"
├── training-inference/                 hand-written taxonomies; matrices generated       in place (generated)
├── taxonomy.md                         one section per facet: definitions + generated membership; replaces
│                                         categories/ and the vocabulary of environments/   in place
└── ideas/                              ideas, future work and identified problems        in place
    ├── index.md
    ├── from-papers.md                  open questions, limitations, future work stated by papers (I-rows)
    ├── from-agents.md                  ideas suggested by agents, re-reviewed by a separate idea review (A-rows)
    └── open-challenges.md              open challenges stated by the reviews
content/meta/                                   outside the bundle                                in place
├── papers.json                         generated registry of every known paper (status, ids)  in place
├── listed.yaml                         listed papers (4.8)                            in place
├── listed-benchmarks.yaml              listed benchmarks and libraries (4.9)          in place
├── backlog.md                          was wiki/papers-to-analyze.md
├── todo.md                             merges wiki/common/todo.md and docs/todo.md
└── paper-analysis-prompt.md  recent-paper-sources.md
docs/                                   project docs, outside the bundle: ARCHITECTURE.md, guides/                 in place
core/agents/  core/workflows/           the generic agent roles (adapters stay local) and workflows  in place
core/rules/                             rules any Wikion can use: OKF, structure, checklist in place
core/tools/                             the wiki checks any Wikion can run                  in place
nco/rules/                              code, code style, folders, structure, checklist     in place
nco/agents/  nco/workflows/             the code roles; work for code, and what it adds     in place
nco/tools/  nco/tests/                  generator, topic checks, code tools; their tests     in place
content/code/<Model>_<Author>_<Year>/           reimplementation per paper                        in place
tools/build_views.py                    build command, with --check and --assemble modes  in place
tools/check_paper_pr.py                 source-only paper PR check                       in place
tools/check_all.sh                      every check in one command                        in place
```

## 3. Page types

The topic's page types, which add to the table of `core/rules/wiki-structure.md`:

| `type` | Where | Written by | Required content |
|---|---|---|---|
| `paper` | `papers/<key>.md` | hand | Besides core's content: architecture; `## Training environment & reward`; the trained-weights and validation-data lines of `## Code repository`; `## Components`; `## Code` |
| `problem` | `problems/<domain>/<problem>.md` | hand + generated blocks | The headings of 4.10: definition, what varies between versions, test setups, the generated list of papers, the generated `problem-<page>` table, and the results by setup (generated) with reported values, table refs, "computed" marks and Reproduction column |
| (index) | `problems/<domain>/index.md` | hand + generated block `domain-<name>` | Domain overview: scope, its problem pages, its papers; no frontmatter (OKF reserved file), so no footnotes |
| `solver-type` | `methods/solver-types/…` | hand (members generated) | Definition with review sources; sub-types as sections; members |
| `axis` | `methods/axes.md`, `taxonomy.md` | generated | One section per axis value with its papers |
| `component-role` | `components/roles/<role>.md` | hand + generated block | Definition of the role; generated matrix paper × block (from the `components` facet, with short `rows:` cells); the ways models differ in the role belong to its definition (hand), which names no paper and ranks nothing (4.10) |
| `component-block` | `components/blocks/<block>.md` | hand + generated block | What the block computes, with sources as 4.5 says; generated lists: papers using it, roles it fills, solver types it appears in |
| `training` | `training-inference/<paradigm>.md` | hand | One row per paper using the paradigm |
| `benchmark` | `benchmarks/<key>.md` | hand | Core's content (section 3 of `core/rules/wiki-structure.md`); a `> **Scope:**` line; the problems it covers named in prose, linked to their problem pages |

**Benchmarks** (core's `benchmark` type) live in `benchmarks/`, registered in its `index.md`. Their tags are
hand-written, as for reviews: `kind/benchmark`, one `scope/` tag and at least one `contrib/` tag (`contrib/dataset`,
`contrib/library`, `contrib/results`), plus free labels. A paper whose library is its main contribution is still a
benchmark page with `contrib/library`, and its library is listed on `benchmarks/libraries.md`, beside the libraries
that processed papers build on. A benchmark that only releases data (`contrib/dataset`) is not a library, even if its
page lists environments: it is shown with the benchmarks, not as a row of `libraries.md`. Benchmarks get no `facets:` and no rows, for now: rows of their own on
`performance/datasets.md` and on the results tables of the problem pages are planned.

Every benchmark page has `environments` in its frontmatter: the problems for which the benchmark provides
environments, as one list, for example `environments: [tsp, cvrp, OVRP]`; a benchmark that provides none writes
`environments: []`. The list is the problems the source names, not a claim that the benchmark is complete. Each entry
is one of:

- a problem tag, without the `problem/` prefix, in lowercase;
- a VRP variant code (4.1), in capitals;
- for a problem the wiki has no page for, its name in `problem_names` of `nco/vocabulary.yaml`.

Anything else fails the build, so that one problem is not written two ways. A paper's different spelling of a name is
listed there as an alias (`problem_names` for problems without a page, `problem_aliases` for the others); the build
replaces it by the name it stands for, and refuses a spelling claimed twice. A wrong alias merges two problems with no
error, so do not list a spelling that means different problems in different papers.

The build links an entry to its problem page (a variant without a page of its own links to the family's; `VRP` and
`ACVRP` link to the CVRP's). A listed name links by itself once its page exists. Whoever adds that page removes the
entry from `problem_names` and moves its aliases to `problem_aliases`; if the new tag is spelled differently, the old
name becomes one of those aliases, so no benchmark page needs editing.

## 4. Controlled vocabularies (paper facets)

Each processed paper carries these facets under `facets:` in its frontmatter, with free labels under `keywords:`; its
`tags:` line is generated from them by `tools/build_views.py`. Shape:

```yaml
facets:
  scope: neuro-co
  domains: [routing]
  problems: [tsp, cvrp]
  geometry: [euclidean]
  agents: [single]
  solver: {role: [construct]}          # generation, composition, learned_output, generality
  training: {paradigm: [rl], rl: [reinforce], baseline: [greedy-rollout]}
  inference: [greedy, sampling]
  environment: {fleet: [single-tour], reward: [neg-tour-length], dynamics: [deterministic], instances: [on-the-fly]}
keywords: [attention-model]
```

Values marked **new** are part of the base but not yet used by any paper.

### 4.1 Scope and problems

| Facet | Tag prefix | Values | Rule |
|---|---|---|---|
| scope | `scope/` | `neuro-co`, `background` | exactly one |
| domain | `domain/` | `routing`, `scheduling`, `graph-optimization`, `assignment` (**new**), `packing`, `mip`, `sat`, `other` | ≥ 1 for neuro-co; each of the first five is a folder of `problems/` |
| problem | `problem/` | `tsp`, `atsp`, `cvrp`, `sdvrp`, `op`, `optw`, `pctsp`, `spctsp`, `svrp`, `hcvrp`, `mtvrp`, `vrptw`, `team-op`, `ffsp`, `fjsp`, `jssp`, `mvc`, `maxcut`, `scp`, `knapsack` | ≥ 1 for neuro-co; the page is named after the tag (`svrp.md`), or after the family when several tags share it (`prize-collecting.md` for `op`, `pctsp`, `spctsp`) |
| variants | none | VRP variant codes, e.g. `CVRP`, `OVRP`, `VRPTW`, `ACVRPTW` | required for every variant a paper reports, with or without `problem/mtvrp`; see below |
| geometry | `geometry/` | `euclidean`, `non-euclidean`, `real-routing` (with `non-euclidean`), `n-a` | real values required for `domain/routing` |
| agents | `agents/` | `single`, `multi`, `n-a` | real values required for `domain/routing` |
| contrib | `contrib/` | `library` | optional; see below |

**Method and library.** Readers filter papers by what they contribute. A `paper` page always counts as a method. If the
paper also releases a library that others install or import for their own work (not just the code that reproduces the
paper), it adds `contrib: [library]` to its facets, which gives the tag
`contrib/library` that benchmark pages carry by hand (section 3). Without the facet the page counts as a method only.

**VRP variants.** A paper that reports results on CVRP variants built from attributes (open routes, backhauls,
duration limits, time windows, several depots, asymmetric costs) lists every variant it reports in `facets.variants`.
Each code is the attribute letters around `VRP` in the order of `variant_grammar` in `nco/vocabulary.yaml`
(`A? MD? O? C? VRP (MB|B)? L? TW?`). C is optional, so ACVRPTW and AVRPTW are the same variant; write the paper's own
spelling. `CVRP` may be listed and keeps its results on `cvrp.md`.

Where the results go is decided per result, by the model that produced it:

- **A multi-task model**, one trained model (one set of weights) whose results are reported on two or more variant
  codes, takes `problem/mtvrp`. Sharing an environment or a framework while training one checkpoint per problem is not
  multi-task. Its variant results go in `results-mtvrp-<n>`; single-task baselines printed in the same table of the
  paper stay in that table (4.4). A multi-task model is not registered under `cvrp` alone.
- **A single-variant result** goes to the variant's own problem, named by the code without A and C, in lower case
  (VRPTW and ACVRPTW: `problem/vrptw`, page `vrptw.md`). Asymmetry alone is a geometry (`geometry/non-euclidean`), so
  ACVRP results stay on `cvrp.md`. A variant page is created with its first paper, after human approval; until then the
  paper PR proposes it.

A paper may carry both `mtvrp` and variant problems. `tools/build_views.py` enforces this:

- every code follows the grammar and appears once;
- `mtvrp` needs two or more listed variants, and only an `mtvrp` paper has rows in a `results-mtvrp-<n>` table;
- without `mtvrp`, a listed ACVRP needs `problem/cvrp`;
- every listed variant with an attribute other than A has rows: in a `results-mtvrp-<n>` table of an `mtvrp` paper, or
  on its own problem page, whose tag the paper then carries; a variant problem without a page fails. Every
  `results-mtvrp-<n>` row names a listed variant in `variant:`;
- a variant code named in the paper's `registry`, `categories`, `routing-taxonomy`, `problem-*` or `results-*` rows
  must be listed, ACVRP included. The papers waiting for their own paper PR when the check was added are listed in
  `VARIANTS_PENDING`.

The build cannot tell whether a model is multi-task, or find a variant study whose rows name no variant code: the author
and the validator check both.

`mtvrp.md` generates the coverage table (variant × papers, block `variant-coverage`) from the facet.

### 4.2 Neuro-solver taxonomy (definitions on `content/wiki/methods/neuro-solver-taxonomy.md`)

All under `facets.solver`; `tools/build_views.py` rejects a neuro-CO paper that lacks an axis or uses another value.

| Facet | Tag prefix | Values | Rule |
|---|---|---|---|
| role (primary axis) | `method/` | `construct`, `improve` (learned solver); `predict-once`, `predict-multi`, `formulate` (learning-assisted search); `exact-assist` (learning in exact solvers) | ≥ 1; each value is one solver-type page, created with its first paper |
| improvement scope | `improve/` | `small-neighbourhood`, `large-neighbourhood`, `population` | optional, with `method/improve` |
| assistance kind | `assist/` | `search-guidance`, `latent-search`, `heuristic-generation` (with `predict-multi`); `branching`, `cutting-planes`, `column-selection`, `search-space-reduction` (with `exact-assist`) | optional, with those roles |
| learner | `learner/` | `task-model`, `domain-foundation-model`, `llm` | exactly one (foundation models and LLMs, after awesome-fm4co) |
| generation | `gen/` | `autoregressive`, `non-autoregressive`, `n-a` | exactly one |
| composition | `comp/` | `standalone`, `divide-and-conquer`, `two-stage`, `construct-then-improve` | exactly one; `divide-and-conquer` replaced `method/decomposition` |
| learned output | `out/` | `node-or-edge-choice`, `edge-scores`, `move`, `destroy-or-repair`, `operator-choice`, `search-parameters`, `solver-decision`, `heuristic-code`, `formulation`, `solution-text` | ≥ 1; module M4 of the modular decomposition |
| generality | `general/` | `single-problem`, `multi-problem`, `foundation` | exactly one |

### 4.3 Learning, inference and environment

| Facet | Tag prefix | Values in use (extend through the vocabulary pages) |
|---|---|---|
| training paradigm | `train/` | `supervised`, `rl`, `self-improvement` (`unsupervised` when first used) |
| RL algorithm | `rl/` | `reinforce`, `a3c`, `dqn` |
| RL baseline | `baseline/` | `none`, `exponential`, `critic`, `greedy-rollout`, `shared`, `not-stated` |
| SL targets | `sl/` | `exact-solver`, `heuristic-solver`, `reference-data` |
| self-improvement | `si/` | `sampling`, `search` |
| inference | `infer/` | `greedy`, `sampling`, `beam-search`, `active-search`, `augmentation`, `ensemble`, `multi-start`, `constrained` |
| fleet | `fleet/` | `single-tour`, `single-vehicle-reloads`, `multi-agent`, `n-a` |
| demand | `demand/` | `unsplit`, `split` |
| reward | `reward/` | `neg-tour-length`, `neg-prize`, `length-plus-penalty`, `served-demand`, `neg-makespan`, `neg-max-route` |
| dynamics | `dynamics/` | `deterministic`, `stochastic` |
| instance sampling | `sampling/` | `on-the-fly`, `fixed-dataset` |
| instance distribution | `distribution/` | `uniform-unit-square`, `clustered`, `real-road`, `random-matrix`, `random-graph`, `uniform-features`, `other-generator`, `benchmark-library` |

The definitions of 4.3 live on `training-inference/training-schemes.md`, `training-inference/decoding-strategies.md`
and `taxonomy.md` (environment, geometry, agents, domain); those pages are the place to add a value.

`not-stated` is the baseline value of a paper that trains with RL and does not say which baseline it uses. It stands alone in its
list, and the page says what the paper does write (a baseline function, with no definition); for a listed entry, its check confirms it. A baseline a cited paper settles is
written as that value, with its source.

A value of 4.3 or 4.5 means that the paper uses it in its main results tables. What only an appendix or a side experiment uses
gets no value; the page text may name it. No value is marked as main or secondary.

### 4.5 Components (`components:` facet)

```yaml
components:                       # role -> building blocks that fill it, in this paper
  embedding: [linear-projection]
  encoder: [multi-head-attention]
  decoder: [context-node, glimpse]
  decision-head: [pointer-attention]
  feasibility: [mask]
```

- **Roles are fixed:** `embedding`, `encoder`, `decoder`, `decision-head`, `feasibility` (modules M3.1–M3.4 and M5;
  `decision-head` generalizes the pointer to value heads, heatmaps, operator selectors…). `n-a` when a role is absent, and `not-stated` when the model has the role and the paper does not describe it (it stands alone in its list, and the check of the entry or page confirms that the paper states nothing about it). (A restriction that only the decoding algorithm applies is `infer/constrained`, not a `feasibility` block).
- **Blocks are an open, kebab-case vocabulary,** listed on `components/index.md`. A block gets its own page in
  `components/blocks/` when two or more papers, processed or listed, use it, or when it is the stated novelty of a
  paper; otherwise it is only a facet value and a row on its role page. `mask` and `action-set` have no page: each names
  how a paper restricts its choices, not one computation, and the feasibility page compares them paper by paper. A block
  page says what the block computes, in the wiki's own words, with no praise or comparison. Its sources are the papers of its
  generated lists; the hand-written text names no paper and gives no equation or section number of one (4.10). Missing pages for blocks that
  already meet this rule, and rewording the existing pages, are pending.
- Exclusivity ("only in L2C", "only one paper") is derived from the facets on the block page, never kept by hand.

## 4.3d Training and environment summaries (`training_summary:`, `environment_summary:`)

The numbers tools filter or compare on, next to the prose of the named training and environment rows.
Required on `scope: neuro-co` pages; one entry per problem, and per size or base model when the values differ.

```yaml
training_summary:
- {problems: [tsp], sizes: [100], model: POMO, origin: paper, optimizer: adam, learning_rate: 3.0e-04,
   batch_size: 64, epochs: 2000, instances_per_epoch: 100000, source: 'Table 4'}
environment_summary:
- {problems: [cvrp], distribution: uniform-unit-square, sampling: fixed-dataset, train_sizes: [100],
   test_sizes: [100, 200, 500, 1000], capacity: {100: 50, 200: 80, 500: 100, 1000: 250}, source: 'App. D.1; Sec. 6'}
```

| Key | Values |
|---|---|
| `problems` | a list of the page's `problems` facets; every problem is covered by at least one entry of each block |
| `origin` | `paper`, or `code` for the official code where it differs (both entries are kept) |
| `optimizer` | `adam`, `sgd`, `rmsprop`, `adafactor`, `not-stated` |
| `learning_rate`, `batch_size`, `epochs`, `instances_per_epoch` | a positive number, or `not-stated`; optional `steps` for step-based budgets |
| `sizes`, `train_sizes`, `test_sizes` | a list of sizes (integers, or strings such as `10×5`), `{min, max}`, or `not-stated` (`sizes` is optional and narrows an entry) |
| `distribution`, `sampling` | one or a list of the `distribution/` and `sampling/` values of 4.3; their union must equal the page's `environment` facets |
| `capacity` | optional: `{size: capacity}` or a short formula |
| `source`, `note` | `source` is required (section, table, or the official code file); `note` is optional |

`tools/build_views.py` validates both blocks, exports them to `content/meta/papers.json` and generates the `training-budget`
table of `training-inference/training-schemes.md` and the `environment-sizes` table of the modular decomposition.

## 4.3c Released artifacts (`artifacts:`)

The machine-readable summary of the paper's `## Code repository` bullets (official code, trained weights, validation
data). Required on `scope: neuro-co` pages; the bullets stay as the explanation.

```yaml
artifacts:
  official_code: {url: https://github.com/yd-kwon/MatNet, commit: '782698b60979effe2e7b61283cca155b7cdb727f', checked: 2026-11-09}
  weights: {status: released, loads: strict}
  validation_data: provided
```

| Key | Values |
|---|---|
| `official_code` | `none`, or `{url, commit?, checked?}`: an https URL linked on the page in the `- **Official:**` bullet, plus the inspected commit (quoted hex, 7–40 characters) and/or the date it was read (`YYYY-MM-DD`); at least one of the two |
| `weights.status` | `released` (for every processed problem and size), `partial` (only some), `none`, `not-applicable` |
| `weights.loads` | `strict` (every released checkpoint for the processed problems loads into `content/code/<key>/` with no missing or unexpected tensors, after a documented name mapping if needed), `partial` (some do), `not-tried`, `not-applicable` (exactly when no weights are released) |
| `validation_data` | the held-out data the paper evaluates on: `provided` (released files), `linked` (the authors link a dataset whose contents were not inspected), `generated-by-script` (released code regenerates it), `none`, `not-applicable` |

`weights.loads` says only that the weights load; whether they reproduce the reported numbers is recorded on the
results rows. `tools/build_views.py` validates the block and exports it to `content/meta/papers.json`.

## 4.4 Per-paper rows (`rows:`)

A comparative table is a generated block named after its view (`<!-- generated:begin training-rl -->`). Its rows come
from the member papers' frontmatter:

```yaml
rows:
  problem-prize-collecting: [[OP, …], [PCTSP, …], [SPCTSP, …]]   # one list per table row, cells in column order
  training-rl:                                                    # a named view: one `fields` mapping per row
  - fields:
      algorithm: 'REINFORCE (Eq. 9, Alg. 1)'
      baseline: '**Greedy rollout** …'
      reward: …
      optimizer: …
      data: …
      notes: …
      source: 'Training [^AM_Kool_2019]'
```

- **Named views.** `training-schemes`, `training-rl`, `training-sl`, `training-si` and `training-environments` store
  each row as `fields:` keyed by column, not as a list. Their names are fixed in `VIEW_FIELDS` of
  `nco/tools/build_views.py`:

  | View | Fields, in column order |
  |---|---|
  | `training-schemes` | paradigm, algorithm, baseline, notes |
  | `training-rl` | algorithm, baseline, reward, optimizer, data, notes, source |
  | `training-sl` | targets, loss, optimizer, data, notes, source |
  | `training-si` | generation, selection, loss, iterations, notes, source |
  | `training-environments` | train, fleet, episode, transition, reward, instances |

  Every field is required and non-empty (write `—` when the paper does not say or it does not apply), unknown names
  are refused, and the fields are written in column order. `content/meta/papers.json` exports these rows by name for tools.
  Write each value in the field it names: batch size and learning rate under `optimizer`, epochs and instance counts
  under `data`. A new column of one of these tables is added to `VIEW_FIELDS` and to every member paper together.

- Every other view stores a row as a list, or as `{cells: [...]}` when it needs `suffix` or `single`. A row renders as
  many cells as its table header, or `tools/build_views.py` fails: quote a YAML cell that contains a comma, and write
  a literal `|` in a cell as `\|` (`\lvert`/`\rvert` in math).

- Cells exclude the paper link (first column) and derived columns: the ● marks of `categories` and `decoding-grid`,
  and the whole `domain-<name>` tables, which come from the facets.

- Links inside cells are written relative to the paper page (`../problems/routing/tsp.md`); the generator rebases them.

- Membership follows the facets (e.g. `training-rl` lists the papers with `training.paradigm: [rl]`); a member without
  rows, or rows on a non-member, makes `tools/build_views.py` fail, and so does a stored view that no page renders
  (e.g. results rows for a setup with no `results_setups` entry, or on a problem whose page has no `setups-<problem>` block).

- Rows are ordered by year, then key. The table header stays as written inside the block, except in `problem-<page>` and `setups-<problem>`, whose headers the build writes.

- Results tables are generated (`rows: results-<problem>-<n>`; `single: true` marks a single construction). A paper
  that has such rows also defines each setup in `results_setups: {results-<problem>-<n>: {title, text, columns, ranking}}`:
  `title` (one line) and `text` (plain paragraphs: the instances, the reference, what a cell is; no heading, list, table, quote, code block,
  HTML, footnote, comment or relative link) become the setup's `###` heading and text; `columns` is the table header
  after `Paper`: the label columns, then the value columns, then `Reproduction` and `Source`; the optional `ranking` is `{label, columns, metric: gap|value, better: lower|higher}` and makes
  `ranking.md` rank each column it names, once two papers report on it. Every paper that reports on a setup carries the same definition (the
  whitespace inside a paragraph aside; the build prints it in that one form), so that a paper moving down never changes what another page says; the build refuses two that differ, and a
  results view with no definition or a definition with no rows. The block `setups-<problem>` under `## Results by setup`
  on the problem page is generated whole: a fixed introduction, then each setup's heading, text and table, in order of
  `<n>`; with no processed paper reporting results it is one line saying so. Nothing under that heading is hand-written (4.10 checks it).

- **Variant tables** (`results-mtvrp-<n>`) follow the layout of the papers' own variant tables. Their header has a
  `Variant` column, which is generated from each row's `variant:` key, so it is not written in `cells`. There is one
  row per model, decoding and variant, and the rows are grouped by variant in the order the variants first appear.
  These tables have no ranking spec, because objectives differ in scale across variants (4.1, VRP variants).

- **Results rows carry a `reported` and a `reproduction` entry.** A row is
  `{cells: [...], reported: {...}, reproduction: {...}}`: `cells` holds the label columns and Source; the value
  columns are generated from `reported` (the paper's numbers) and the "Reproduction" column from `reproduction` (this
  repository's runs), so each number is written once, as a number:

  ```yaml
  results-tsp-1:
  - cells: ['RL, greedy', 'Table 1 [^AM_Kool_2019]']
    reported:
      metric: length                # length | cost | prize | makespan | value | approximation-ratio | demand |
                                    # share | time-s | count; an entry may override it
      objective: min                # optional: max when larger is better (the gap is then 1 - value/reference)
      reference: {to: 'Concorde', values: {'$n=20$': 3.84, '$n=50$': 5.70, '$n=100$': 7.76}}
                                    # what the gaps are relative to (`not-stated` when the paper does not say);
                                    # `values` only when the page states the reference's numbers; `per_instance: true`
                                    # when a gap is the mean of per-instance gaps. Needed when any entry has a gap.
      decimals: {value: 2, gap: 2}  # digits shown; an entry may override them
      values:                       # one entry per value column; null = not reported (—)
        '$n=20$': {value: 3.85, gap: 0.34}
        '$n=50$': {value: 5.80, gap: 1.76}
        '$n=100$': {value: 8.12, gap: 4.53}
    single: true
    reproduction:
      status: reproduced            # reproduced | partial | not-run (not-run takes only an optional `note`)
      values: {'$n=20$': 3.847, '$n=50$': 5.790, '$n=100$': 8.102}   # measured objective, keyed by column header
      gaps: {…}                     # optional: measured gaps in %, for columns in `values`
      decimals: 3                   # optional: digits shown
      weights: official             # official | own-trained
      test_set: {name: official, instances: 10000}   # add `of: <full size>` when only part of the set was run
      decoding: greedy              # optional
      note: …                       # optional
      date: 2026-11-16
  ```

  A `reported` entry is `{value, gap}`, either alone, or lists of numbers for a cell that reports several (with
  `labels`, e.g. one gap per distribution); `computed: true` marks a gap the wiki derived from the paper's numbers,
  `as_printed: true` a printed gap that does not agree with the paper's own value and reference (kept as printed,
  shown as "as printed", not checked, and explained on the paper page), and `note` adds context in parentheses
  (never the row's own value). The build refuses a gap without `reference`, and
  checks transcription: each value with a gap implies a reference value, which must match `reference.values` and
  agree with the other rows of the same paper and table that name the same reference (in a variant table, for the
  same variant), within the rounding of the shown digits. The ranking reads these numbers, not the cell text.
  The keys of `reported.values` and `reproduction.values` are the table's value columns (every column but Paper,
  Reproduction, Source and the label columns `Method / inference`, `Method`, `Setup`, `Problem (setup)`,
  `Train → test`). `reproduced` needs a value for
  every column the paper reports and the whole test set; otherwise write `partial`. A run needs `content/code/<key>/`, and
  `weights: official` needs `artifacts.weights` with status released|partial and loads strict|partial.
  `content/meta/papers.json` exports each row's label, `single` flag, `reported` and `reproduction`. The role tables of `components/roles/` are generated:
  the Blocks column from the `components` facet, the other cells from `rows: component-<role>`.

## 4.7 Box tags on paper pages (`<!-- box: … -->`)

The text side of the pairing between a paper page and its code. The code side is the `# wiki: <box>`
markers of `content/code/<key>/` (`nco/rules/code-rules.md`, "Decomposition markers"), exported with their lines to
`content/meta/models/<key>.json`.

```markdown
<!-- box: M3.2 -->
**Encoder (Sec. 3.1, App. A).** Transformer-like with **no positional encoding**, …

<!-- box: M3.4, M4 -->
- **Pointer / log-probabilities:** …
```

- The tag is an HTML comment on its own line, directly above the paragraph, list item (with its nested lines) or
  table it tags; it is invisible when rendered and OKF ignores it. One tag may name several boxes.
- Box codes are the M columns of the generated `modular-decomposition` table (read by `nco/tools/code_boxes.py`).
- On a `scope: neuro-co` page, every box that the paper's `rows: modular-decomposition` row does not mark "None" (or
  "—", "n/a") has at least one tagged block; M8 (composition) is optional, because most pages say nothing about it
  beyond the row. A box may be tagged in any section, and several times.
- `tools/build_views.py` refuses an unknown box, a tag not directly above a block, and a missing box, and exports the
  tagged blocks to `content/meta/papers.json` as `box_text: {box: [{section, lines}]}`.

## 4.8 Listed papers (`content/meta/listed.yaml`)

One entry per listed paper (`core/rules/okf-conventions.md`, rule (c)):

| Field | Content |
|---|---|
| `key`, `title`, `year` | the paper key, the paper's title followed by its authors in brackets, with no venue and no year (`Pointer Networks (Vinyals et al.)`, `Multi-Action Self-Improvement for Neural Combinatorial Optimization (Luttmann and Xie)`), and the year in the key (the version read may be a later one; `source` says which) |
| `source` | the address of the version read, with its version number when it has one |
| `facets` | `scope`, `domains`, `problems`, `variants`, `geometry`, `agents`, `solver`, `training`, `inference`, `components`, with the values of section 4 |
| `described_in` | for each problem, the section of the source that states it |
| `checked` | `by` (`<tool>/<model-id>#<role>`, or `human:<id>`) and `at` of the validator's check |

**On a paper page.** A paper page holds every field of its entry but `checked`: its `title`, its `facets`, the year in its key
and the arXiv version in its `sources` give the others, and the page's own `described_in`, a mapping from each problem in
its `facets.problems` to the section of the source that states it, gives the last. A page written from 2026-12-18 on
(`generated.at`) has `described_in`; an older page need not, and keeps passing until it is written again. The build makes
the entry of every page written from that day or that has `described_in`, without storing it or recording a check, and refuses the page when the entry cannot be
made (a source that is not one arXiv version, a missing or extra problem in `described_in`, a facet value an entry does
not take): a page that could not be moved down fails when it is written. `checked` is made when the paper is moved down. `nco/tools/remove_paper.py --keep-listed` makes `checked` from the page's newest counting `verified` entry.

An entry holds no result, number, comparison, description or code. An entry is made only for a paper read in full against its source under the analysis workflow, in this or another
Wikion; a backlog row alone is not enough. An entry whose paper has a page here is ignored. The validator's `checked` includes that the address in `source` leads to the paper the key names. A test entry (a paper that does not
exist) stays in the test's own files and is never written in `content/`.

The build writes from it, in generated blocks: "Described in" on problem pages; "Used in" on component-role and component-block pages; and the list of papers to add. Each list ends by saying how many papers it comes from and that it is not
a survey. The test setups of a problem page follow 4.10: kinds of instances only, no size, marked as not exhaustive.

## 4.9 Listed benchmarks (`content/meta/listed-benchmarks.yaml`)

One entry per listed benchmark (`core/rules/okf-conventions.md`, rule (c)). A benchmark is listed when it has no page and
its paper has been checked against its source.

| Field | Content |
|---|---|
| `key`, `title`, `year` | as for a listed paper (4.8) |
| `source` | the address of the version read, with its version number |
| `contrib` | one or more of `library`, `dataset`, `results`, as the `contrib/` tags of section 3 |
| `environments` | as on a benchmark page (section 3); `[]` for a benchmark with none |
| `stated_in` | one line: where the source states what `environments` lists, and any limit it gives (for example "as listed in arXiv v6, Appendix E.1; the paper says six are not fully benchmarked") |
| `read` | what of the source was read: `full`, or the parts, for example `main text and Appendices D and E.1` |
| `checked` | `by` (`<tool>/<model-id>#<role>`, or `human:<id>`) and `at` of the validator's check |

An entry holds no result, number, comparison, description or code. It has no `facets`, so it is in no count of listed
papers, no "Described in" list and no list of papers to add. An entry whose key has a page here (a benchmark, a paper or
a review) is ignored but still checked; a key in both listed files is refused. A person removes an ignored entry when
convenient. The validator's `checked` includes that the address in `source` leads to the paper the key names. A test entry (a paper that does not
exist) stays in the test's own files and is never written in `content/`.

The build writes from it, in generated blocks: on `benchmarks/libraries.md`, one table of every library, that is every
benchmark with `contrib/library`, whether it has a page or an entry (the key linked to its page or, with no page, to its
source and the words "no page yet"; the environments linked to their problem pages); and on the benchmark index a row
for every entry; a listed row says what `stated_in` says. The block names are `libraries` and `listed-benchmarks`. The
entry's `environments` and status are also exported to `content/meta/papers.json` (status `listed-benchmark`, which
adds a key to its `counts`; a backlog row with the same key is dropped). Nothing reads that status yet; the site's use of
it is the site step.

## 4.10 Shared pages (problem, component-role and component-block pages)

A shared page says what a problem, a role or a block is, for any paper. It may exist with no paper
(`core/rules/wiki-structure.md`, principle 6): its hand-written text is general knowledge about the concept (below), true whatever papers the wiki has, and its lists, tables and results
are generated, empty until a paper has the problem, the role or the block. The mechanical check reads no paper, so a page gives the same verdict with no paper,
with one and with many. (The `sources` entry and footnote that a paper moved down leaves on the pages that cite it are not checked here.) 4.10 applies to the pages of `problems/<domain>/` (not their `index.md` or
`taxonomy.md`) and to the pages of `components/roles/` and `components/blocks/`, whose `generated.at` is not earlier than the merge of version 1.28; pages written
before stay as they are until they are rewritten.

**Headings.** A problem page has, in this order, `## Definition`, `## What varies between versions`, `## Test setups` and
`## Papers` and `## Results by setup`; under the last only the block `setups-<page>` (with no paper reporting results it
says so in one line). A component-role page has
`## Definition` and `## Papers` (the generated matrix and lists). A
component-block page has `## What it computes` and `## Papers` (the generated lists). No other `##` heading is used; what a
page says about families or kinds belongs to its definition.

**What the hand-written text may state without a citation:** definitions, the ways a problem varies, and what a block
computes, when they are general knowledge. General knowledge here means a statement that the second reader either finds in a paper the page lists, or in the paper whose approved analysis asks for the text, or can derive without one; a statement that is neither is cut, however well known. That a problem varies in some way cannot be derived: a variation is kept only when such a paper states it (what follows from
the definition alone may be stated: a special case, or that the definition leaves a quantity free). With none kept, the section holds the one line "No variation is
recorded yet." The hand-written text states no number, no size, no distribution, no count and no reason for a design choice. What one paper does, with its numbers
and its reasons, is on that paper's page and in the generated blocks. It makes no comparison and no ranking. It names no
paper, review or benchmark, with a page or without: a paper appears on a shared page only in the front matter `sources`, in
the generated blocks and in the footnotes the build writes. A page verified before this definition, or before its sentence on variations, was added is checked against
it the next time it is edited or validated; until then its entry does not cover it.

**Test setups.** `## Test setups` names the kinds of instances only (for example random
points, or instances from a public library) and says the list is not exhaustive. A kind is kept only if the second reader finds it in a paper the page lists, or in the paper whose approved analysis asks
for the page. It gives no size and no number of instances; words that stand for a number ("a few
hundred", "thousands") are sizes. The sizes and distributions of a processed paper come from its generated rows. A public
instance library may be named by its usual name (for example the Solomon instances) only as a test set, never to describe what
a paper did.

**Generated lines.** The line "Listed from N papers (A with a page, B without); not a survey" and the lists of papers are
written by the build; a hand-written copy is a fault. Under `## Papers` every shared page has first the block
`text-check`: the build writes in it the date of the newest `verified` entry that still counts and who made it, and
the papers of the page's blocks added or changed since (a paper page by the later of its `generated.at` and
`columns_generated.at`, a listed entry by its `checked.at`); with no entry that counts, "Text not checked yet." or
"Text changed since its last check." The line can name a paper whose change is small. It misses a paper written before
the check and merged after it, one that has since left the page's blocks, and one moved down to an entry checked before
the page was; a new check of the page clears it. A maintainer lists the pages due for one with
`uv run python nco/tools/list_rechecks.py` and picks which to have validated; nothing runs it by itself. Under `## Papers` a problem page has the block
`described-problem-<page>` and, after it, `problem-<page>`; the build writes the header of the second, so it may be
empty.

**Checks before merge.** A shared page passes the mechanical check of `nco/tools/check_shared_pages.py`: the headings
above; on every page, no digit in the hand-written text outside formulas and code, except the names of
`nco/shared_text_names.yaml` (exact strings matched as whole words; the list starts empty, and a name is added with the page that needs it, by a rules pull request); on every page, no
`et al.` and no arXiv number in the hand-written text outside formulas and code (a listed paper's key linked to exactly the source of its entry is not one); and `generated.at` not in the future. A second reader, a person or an
agent other than the writer, checks every formula by working it out and every statement of fact against the sources of the papers the page lists (and of the paper whose approved analysis asks for the change), or, where no paper states it, by derivation; it writes its findings to a file, which the pull request body carries. The findings mark each formula and each statement of fact `confirmed` (with where in
the source), `confirmed by derivation` or `not confirmed`. The reader changes no file and may run the mechanical check. An
agent is other than the writer when it runs in a separate context; the findings name its tool and model. A validator in a fresh,
read-only context re-checks the page against the same sources, with those findings in hand, and, if it confirms the page,
gives the entry for `verified`, as for a paper page (`core/rules/okf-conventions.md`, "Trust").

**A change to a checked page.** When, before the change, the page has a `verified`
entry that counts and covers it (a page verified before this definition, or before its sentence on variations, is not
covered), the second reader and the validator still read the whole text, but check against the sources only what differs
from the text the newest such entry covers, as `git diff` from the commit that added that entry shows it
(`git log -S"<the entry's at>" -- <page>` finds the commit): each statement and formula added, reworded, moved to another
section, or in the same paragraph as removed text. They also check that no other statement contradicts these; the earlier
check stands for the rest, and the findings name its entry. Every statement and formula is checked where there is no such
entry, or where since that commit a `sources` entry was removed from the page, or a paper page that it lists changed its
own `sources`. A statement that the reader or the validator does not confirm after one round of corrections is cut by the writer; it is not left for a person to decide. A page without
both checks is not merged; a contributor who has no second reader says so in the pull request, and the maintainers arrange the
two checks. A person who merges has not by that validated the page.

## 4.11 Columns (`columns:`)

A column is a question about the model a paper runs, asked of every paper that has a role or a block, so that the role and
block tables can be compared cell by cell. `nco/columns.yaml` defines each column: its role or block, its question, its
answers, what a paper must write out before the answer can be "no", and whether it is still provisional.

```yaml
columns_model: 'ExampleNet'   # only when the cells describe a model the paper did not propose
columns:
  reencodes: {answer: 'no', source: 'Sec. 3.2', differs: 'the official code runs the encoder at every step'}
  keys_updated: {answer: 'not stated', defers_to: 'the paper it cites for the decoder'}
```

- **Answers** are the column's own, or `not stated` (checked, the paper does not say, or the answer needs a step it does
  not write), `not applicable` (no one model to ask the question of), or `disputed` (two agents differ; `answers` records
  both). A cell left out is unknown: nobody checked. A comparison uses none of these four. Answers are quoted strings.
- **A cell** has `answer`, and a `source` for any of the column's own answers, a "no" included. Optional: `differs`, a note
  where the official code does otherwise (the answer stays the paper's); `problems`, where the answer differs between problems: the answer is then "yes" (or the
  largest number) and `problems` names the ones it holds for;
  `defers_to`, the work the paper leaves the point to.
- **Which model.** The one the paper runs, not baselines, related work or ablations. A paper that proposes only a method
  answers for the model its main results use, from what it writes, and names it in `columns_model`. Where its main results
  use several with no main one, each cell it gives is `not applicable` and `columns_model` names those models.
- `tools/build_views.py` fails on an unknown column or answer, and on a cell for a role or block that the paper's
  `components` do not have.
- **Tables.** The build writes a block `columns-role-<role>` or `columns-block-<block>` on the role or block page, and
  fails if a page that has columns lacks it: one row for each paper with a page that has the role or block, one cell per
  column, `unknown` for a cell left out, and each column's question underneath. Rows are ordered by year, then key; a table
  with no paper says so. A cell shows the answer, then "for" its `problems` and "(code differs: …)"; a disputed one shows
  both answers. The paper's cell adds "(cells describe …)" from `columns_model`, a plain name. The table adds no footnote
  or `sources` entry. Listed papers have no cells and no row. `defers_to` is not shown there. In math inside `differs`,
  write `\lvert`, not `|`.
- **The check of the cells.** `columns`, `columns_model`, `columns_generated` and `columns_verified` are extension keys of
  the page. Filling or changing a cell does not move `generated.at`; it makes only the cells' check stale.
  - `columns_generated: {by, at}` names who last filled or changed a cell, and is required where a cell is filled. It is
    a record: the rules below do not use `at`. When the last cell is removed it is removed too, and whoever removed it may
    record a check with `cells: {}`.
  - `columns_verified` lists checks, each `{by, at, cells: {<column>: '<fingerprint>'}}` and naming **every** filled cell.
    A fingerprint is `c` and 11 hex digits, written in quotes. `by` is never `columns_generated.by`: only the latest filler is compared, so who
    checks cells that someone else edited later is for the pull request's reader to see. A time is written with an offset. A `human:` actor means that
    person confirmed every cell the check lists, and no merge or passing test counts as that.
  - A check counts when its `cells` equal the page's present fingerprints and, while `page_edit_cancels_check` is true
    (`nco/columns_policy.yaml`, the default), its `at` is not older than `generated.at`.
    So a cell filled, changed or removed, or a column reworded, makes it stale; so does any other content change of the
    page, which moves `generated.at`, while the setting is true. A maintainer may set it to false: then an edit of the
    page's prose cancels the page's own check as before but not the cells' check, which stays current while the
    fingerprints are equal. The setting is changed in a pull request of its own; the checks already recorded need no change, because the
    fingerprints are the same under both values. In either case a new version of the paper or a new commit of the
    official code makes the check stale (below); the reason then reads "changed since the last check", as for a cell. A column newly defined but unfilled, and a column ceasing to be `provisional`,
    change nothing. A page with no cell and no check has no check of its cells and keeps its level.
  - A stale record never fails the build; a malformed one does. Old checks may name columns since removed.
  - The page's tier is the lower of the two checks, and unverified while either is stale. `content/meta/papers.json`
    gives `trust` (that tier), `page_trust` and `columns_check: {state, trust, reasons}`, where `state` is `none`,
    `unchecked`, `outdated` or `current`, and the reasons say which cell changed.
  - A fingerprint is `c` and the first 11 hex digits of the SHA-256 of compact JSON with sorted keys, in UTF-8, with the
    whitespace of strings collapsed and lists sorted, of `{v: 2, origin, paper, column, cell, columns_model, belongs_to,
    question, answers, needs}`: the paper's key, the cell as written, the model it describes, the column's definition
    (but not `provisional`) and `origin`, what the cell was checked against:
    `{sources: [<resource>, …], code: {url, commit_or_date}}`, the sorted addresses (`resource`) of the page's `sources`
    whose host is arxiv.org, doi.org (also dx.doi.org) or openreview.net or one of their subdomains (the paper's version is
    part of the address; an address with no scheme, or on another host, is not hashed), and the url of
    `artifacts.official_code` with its commit (its `checked` date only when it has no commit; empty strings when there is
    no official code). Other sources, a title, the order of the sources or the check date of a pinned commit change
    nothing. A check copied from another page therefore never counts.
    `uv run python nco/tools/columns.py <key>` prints the `cells:` map of a page. The checker runs it on the tree it
    read and the author applies the entry as given; it shows what was checked, not that it was checked.
  - A checker that re-checks cells carries over the cells that did not change from the newest counting check, and
    checks the rest. The checker of a whole page reports both entries.
- **A new column** needs two papers that answer it differently; a maintainer may add one without them, marked
  `provisional`. A column stays `provisional` until it has been filled for papers it was not drafted from, and checked.

## 5. Extension rules

| When an update needs… | Do this | Approval |
|---|---|---|
| a new problem | page `problems/<domain>/<tag>.md` (with the blocks `text-check`, `described-problem-<tag>`, `problem-<tag>` and `setups-<tag>` and the heading "Results by setup", empty until a paper arrives), row on `problems/<domain>/index.md` and on `problems/index.md`, `problem/` tag; if `problem_names` of `nco/vocabulary.yaml` lists it under any spelling, remove that entry and keep the other spellings in `problem_aliases`; add the tag to the `problem` values of 4.1, with its base version (`core/rules/wiki-structure.md` 0), and its name to the problem names of `tests/test_boundary.py` unless a pattern there already finds it | part of the paper's approved analysis, including these edits to this file and to that test |
| the first problem of the `assignment` domain | create `problems/assignment/` (with its `index.md`) | part of the paper's approved analysis |
| a new domain | propose it: new `domain/` value, folder pair with an `index.md`, row in 4.1 | human, change to this file |
| the first paper of an empty solver type (e.g. `exact-assist`) | create its solver-type page at the base path | part of the paper's approved analysis |
| a new solver type, sub-type or axis value in 4.2 | propose it with the review(s) that define it | human, change to this file |
| a new value in 4.3 | add it with a definition on its vocabulary page | part of the paper's approved analysis |
| a new building block | a kebab-case value in the paper's `components` facet; a page in `components/blocks/` when the block rule (4.5) is met | part of the paper's approved analysis |
| a new component role | propose it | human, change to this file |
| a new column | an entry in `nco/columns.yaml` (its role or block, question, answers, what the paper must write out), marked `provisional`, after two papers that answer it differently or on a maintainer's decision (4.11); never in a paper pull request. The cells of the papers already in the wiki are filled and checked in a later change, each cell with its source, by an agent other than the one that filled the first cells | the maintainers, a change to `nco/columns.yaml` |
| a listed paper | an entry in `content/meta/listed.yaml` (4.8), checked, on a branch `listed/<name>` with one or more entries | the person pushes it and opens the pull request; a maintainer merges |
| a listed benchmark | an entry in `content/meta/listed-benchmarks.yaml` (4.9), checked, on a branch `listed/<name>`; names in `environments` follow the row on `problem_names` | the person pushes it and opens the pull request; a maintainer merges |
| a benchmark | page `benchmarks/<key>.md`, row on its `index.md` | the human, for each benchmark, as for a review |
| a library that processed papers build on | a statement on the processed page, in its `## Code repository` section, and, in the "Used by" section of `benchmarks/libraries.md`, a hand-written line that names the library and the page; the library's own row is generated (4.9) | part of the paper's approved analysis |
| a name in `environments` for a problem with no page, or an alias | entry in `problem_names` or `problem_aliases` of `nco/vocabulary.yaml` | the human, in the pull request of the benchmark |
| a second paper whose only contribution is a library (no measured results of its own) | propose a `libraries/` folder and page type | human, change to this file |

The page of a listed benchmark replaces its entry: the build ignores the entry, and the library's row is generated from
the page instead, so a pull request that adds the page never needs to edit `libraries.md`.

A paper pull request is source-only. So every new page, results table and row on a hand-written page that this table
gives to a paper's approved analysis goes in one structure pull request, merged before the paper's. A shared page written there names no paper (4.10). Elsewhere in it, a paper is named by its key in code style, without a link: the assembly adds the link after the paper's merge. A
benchmark's own commit carries these changes itself. For a listed paper, the approved proposal of "Listing a paper"
(`nco/workflows/paper-steps.md`) stands for the approved analysis, here and in 4.10.

`tests/check_docs.sh` enforces the parts already in place (domain folders, problem-domain and solver-type
membership); what is built later brings its checks.

## 6. Paths

Every page is at the path given in section 2.

## 7. Changes to this base

Changes made before the first publication are not listed. Add a row for each later change; `Approved by` names who
approved it and quotes no conversation. For a contributor's
structure pull request it reads `merge record`: the maintainer who merges the pull request is the approver, GitHub keeps
who merged it and when, and the author does not need to know who that will be.

| Version | Date | Change | Approved by |
|---|---|---|---|
| 1.30 | 2026-12-23 | New problem `team-op` (team orienteering), page `problems/routing/team-op.md`, for the approved analysis of `TOPFormer_Fuertes_2025` | hugoguh |
| 1.31 | 2026-12-23 | Section 7: `Approved by` of a contributor's structure pull request reads `merge record` | hugoguh |
| 1.32 | 2026-12-29 | 4.3b: an `analysis_usage` entry has no key other than those it names, and `tools/build_views.py` refuses one (an unquoted comma in `source` had split an entry into extra keys) | hugoguh |
| 1.33 | 2026-12-30 | 4.3, 4.5: `not-stated` for an RL baseline or a component role that a paper does not state; it stands alone, is no block and has no page, and `nco/tools/build_views.py` refuses it mixed with other values or as a baseline without RL | hugoguh |
| 1.34 | 2026-12-30 | Core 4.12: how a paper page is written for its reader (summary first, abbreviations spelled out, one name, one place, what a table shows), adapted from Mensh and Kording (2017); `core/tools/check_writing.py` checks the summary and notes abbreviations, on pages from 2027-01-04 on | ricgama |
