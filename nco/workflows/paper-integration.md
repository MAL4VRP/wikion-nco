# Integration step of this wiki

What `core/workflows/knowledge-integration.md` asks of the topic. These rules are as binding as `AGENTS.md`. Paths are relative to the repository root
unless they are links.

## Pages a paper writes

| Write in the paper PR | What |
|---|---|
| `content/code/<key>/` | the self-contained reimplementation, including `train.json` with the tiny training cases |

A new problem page, block page or setup (a results table on a problem page) is a structural change and never part of
the paper PR. The analysis names each one the paper needs; once the human approves it, they go together in one
structure pull request, merged before the paper branch is made.

A constructive routing paper on four problems belongs to about 20 tables (components, training, decoding, environment,
taxonomy, datasets, registry, problems) and writes them all in its own frontmatter.

**Facets, not tags.** Every classification tag named below (`scope/`, `domain/`,
`problem/`, `geometry/`, `agents/`, `contrib/`, `method/`, `train/`, `rl/`, `baseline/`, `sl/`, `si/`, `infer/`, `fleet/`, `demand/`,
`reward/`, `dynamics/`, `sampling/`, `distribution/`) is written as a facet, as
`core/workflows/knowledge-integration.md` says.

**Rows, not table edits.** Wherever "What to extract" below says to add the paper's row to a comparative page
(modular decomposition, training schemes and paradigm pages, decoding strategies, training environments (M1 table), categories (taxonomy matrix),
routing taxonomy, solver-type and problem pages, datasets, the paper registry);
write it as `core/workflows/knowledge-integration.md` says. Performance pages are still edited by
hand: none (the ranking is generated since step 1 of the follow-up).

## What the paper agent reads

Its PDF and code; the keys of other papers (`uv run python tools/build_views.py --keys`), never their pages; the vocabulary
pages (`content/wiki/taxonomy.md`, the component ids of `content/wiki/components/index.md`, the training and decoding
vocabularies), `nco/columns.yaml` and the values `nco/rules/wiki-structure.md` allows. From a comparative page (a matrix, a
role, block or problem page, the vocabulary pages' tables) it reads only what the page defines: its table header, columns
and definitions, never another paper's row, result or note, and takes no fact about another paper from it. The analyst also reads the hand-written text of the problem, role and block pages its paper touches (`nco/workflows/paper-steps.md`, "Analysis step"). For a setup
another paper already reports on it reads that setup's generated `setups-<problem>` block on the problem page. It lists the
files it read in its analysis; the validator checks the list names no other paper's page and that the page states nothing
about another paper that its own PDF does not. (That list is the agent's own record.)

## What to extract

For step 2 of `core/workflows/knowledge-integration.md`, besides the BibTeX citation and the link to the code repository:

- the network's architecture/structure (encoder, decoder, pointer, key design choices);

- the problem(s) studied (TSP, CVRP, ATSP, etc., with the defining assumptions);

- the input features used;

- the **training environment and reward**, in a `## Training environment & reward` section:
  - training paradigm;
  - fleet model, e.g. single tour vs. one vehicle with unlimited depot returns (≡ unbounded
    homogeneous fleet) vs. fixed $K$ vs. multi-agent, saying whether this is stated or only implied;
  - episode start and termination;
  - state transitions;
  - feasibility mask;
  - cost/reward and sign;
  - instance distribution;
  - deterministic vs. stochastic dynamics.

  Summarize these with the `train/`, `fleet/`, `demand/`, `reward/`, `dynamics/`, `sampling/` and
  `distribution/` values defined on `content/wiki/taxonomy.md` (section Environment), as `environment` facets, and the
  paper's `rows: {training-environments: [{fields: {train, fleet, episode, transition, reward, instances}}]}` for
  the M1 table of `content/wiki/methods/modular-decomposition.md` (named fields, `nco/rules/wiki-structure.md` 4.4).
  Record the numbers in `training_summary` (optimizer, learning rate, batch, epochs × instances, per problem and,
  when they differ, per size or base model) and `environment_summary` (distribution, sampling, train and test
  sizes, capacity), each entry with its `source` (`nco/rules/wiki-structure.md` 4.3d). Write `not-stated`
  rather than a guess, and add an `origin: code` entry where the official code differs from the paper.
  Check the same points in the code when a repository exists (step 3 of
  `core/workflows/paper-analysis.md`).

- the paper's **categories** (non-exclusive; see `content/wiki/taxonomy.md`):
  - **problem geometry:** `geometry/euclidean`, `geometry/non-euclidean`, or both. Add
    `geometry/real-routing` as a sub-category of non-Euclidean when costs come from real road
    networks or travel times; it always comes with `geometry/non-euclidean`. Use `geometry/n-a` for
    non-routing papers.
  - **agent modelling:** `agents/single`, `agents/multi`, or both (`agents/n-a` for non-decision
    models). One policy building several routes, e.g. one vehicle with depot reloads, is
    `agents/single`.

  Write them as `geometry` and `agents` facets and the paper's `rows: {categories: [[note]]}` (the note column of
  the classification matrix on `content/wiki/taxonomy.md`); the matrix and the lists are generated. Classify from the paper
  itself (and its code), and say in the page when a category is only implied.

- the **modular decomposition** (the priority of the analysis): break the approach into the eight modules
  of `content/wiki/methods/modular-decomposition.md` (problem and environment, input representation, architecture components,
  with embeddings, encoder, decoder and pointer as sub-modules, decision module, feasibility handling,
  learning, search and inference, composition) and add the
  paper's row to its matrix. Record what the learned part outputs and which rule it replaces. If a
  module does not fit, propose a new value or module to the human rather than forcing it.
  Then tag each paragraph, list item or table of the page that describes a box with `<!-- box: <code> -->` on the
  line directly above it (`nco/rules/wiki-structure.md` 4.7). Every box the row does not mark "None" needs
  at least one tagged block (M8 is optional); `tools/build_views.py` names the boxes that still have no text.

- the **contribution**: if the paper also releases a library that others install or import for their own work (not just the code
  that reproduces the paper), add `contrib: [library]` to its
  facets (`nco/rules/wiki-structure.md` 4.1); otherwise leave `contrib` out.

- the **component decomposition**: analyze the model role by role. Write the `components` facet (role → blocks:
  `embedding`, `encoder`, `decoder`, `decision-head`, `feasibility`; kebab-case block ids from
  `content/wiki/components/index.md`, a new id when no existing one fits, `n-a` for an absent role), and the paper's
  `rows: {component-<role>: [[…]]}` for each of the five role pages in `content/wiki/components/roles/`, following that
  page's columns after "Blocks". Write "none" or "n/a" (with a reason) when the paper has no such component,
  e.g. a model without an encoder. Note paper vs. code differences in the row.
  - Each row is a short summary that points to the section of the paper's own page holding the
    details and the paper's section/equation references.
  - Add a `## Components` section to the paper page linking the five role pages.
  - A new block is a new facet value; it gets a page in `content/wiki/components/blocks/` when at least two papers use it
    or it is the paper's stated novelty. A new **role** that fits none of the five (e.g. a fleet communication
    stage) is proposed to the human rather than forced into an existing one.

- the **columns** (`nco/rules/wiki-structure.md` 4.11): for every role and block of the `components` facet that
  `nco/columns.yaml` has columns for, answer every column from the paper, in `columns:`. A cell is `answer`, a `source`
  (section, equation or table) for any of the column's own answers, and where the official code does otherwise `differs`, where the paper leaves the point
  to another work `defers_to`. `not stated` (the paper does not say, or the answer needs a step it does not write) and
  `not applicable` (no single model to ask the question of) are answers; a cell left out means nobody checked, so leave
  one out only when you could not check it, and say which in the analysis. A paper that proposes only a method answers
  for the model its main results use and names it in `columns_model`. Record yourself in `columns_generated`. Where a
  column does not suit the paper, answer what the paper does say (`not stated` if nothing) and say in the analysis that
  the column does not fit, so a maintainer can see whether it needs rewording; never read `not applicable` (4.11: no one
  model to ask the question of) as "does not fit".
  `uv run python nco/tools/columns.py <key>` prints the fingerprints of the cells that are filled, so check by hand that
  every column of the paper's roles and blocks has one. A column that does not exist is a proposal
  (`nco/rules/wiki-structure.md` 5), never added in a paper pull request.

- the **training scheme**, classified and detailed (see `content/wiki/training-inference/training-schemes.md`):
  - **Paradigm(s):** `train/supervised`, `train/rl` and/or `train/self-improvement`.
  - **Details per paradigm:**
    - **SL:** where the targets come from (`sl/exact-solver`, `sl/heuristic-solver`,
      `sl/reference-data`), the loss, optimizer/schedule and data.
    - **RL:** the algorithm (`rl/reinforce`, `rl/a3c`, `rl/ppo`, …) and the baseline
      (`baseline/none`, `exponential`, `critic`, `greedy-rollout`, `shared`, …), with its exact
      update rule (e.g. when a rollout baseline is replaced), the reward/cost, optimizer/schedule,
      data and budget.
    - **Self-improvement:** how targets are generated (`si/sampling`, `si/search`), the selection
      rule, the loss and the iterations.
  - Also record test-time training such as Active Search, ablations of the training choices, and
    paper vs. code differences.
  - Add these tags, a row in the `training-schemes.md` matrix and a row on each matching paradigm
    page. These rows use named fields (`rows: {training-rl: [{fields: {algorithm: …, …}}]}`; the names are in
    `nco/rules/wiki-structure.md` 4.4). Link `training-schemes.md` from the paper page.
  - A new algorithm or baseline type gets a new tag in the vocabulary table, with its definition,
    when the first paper using it is processed.

- the **problems**: for every combinatorial optimization problem the paper studies, add a `problem/<name>` tag and a
  row on that problem's page in `content/wiki/problems/<domain>/`.
  - A paper that reports CVRP variants (OVRP, VRPTW, VRPB, ACVRP and so on) lists **every** variant it reports in
    `facets.variants`, and puts each result where its model belongs
    ([nco/rules/wiki-structure.md](../rules/wiki-structure.md) 4.1, VRP variants). Do not reduce a
    variant study to its CVRP rows. In detail:
    - Results of **one trained model on two or more variants** take `problem/mtvrp` and go in `results-mtvrp-<n>`, one
      row per model, decoding and variant, so that the table can be read against the paper's own. The paper's row on
      `mtvrp.md` (`problem-mtvrp`) describes the multi-task study as a whole.
    - A **single-variant result** takes the variant's problem tag and goes on its page (VRPTW: `vrptw.md`); ACVRP
      stays on `cvrp.md`. A missing page is proposed, as for any problem.
    - `facets.variants` lists the variants with **reported results**, including those reported only zero-shot or
      fine-tuned. Variants the environment merely supports (e.g. "up to 48 variants") are stated in the prose with
      their section, not listed.
    - A paper that reports only variants, with no CVRP or ACVRP results, takes no `problem/cvrp` and has no row on
      `cvrp.md`.
    - Count the variants against the paper's tables and its official repository, and give the section or table of
      the count.
    - If `mtvrp.md` has no `variant-coverage` block yet (the first processed paper that reports a variant of the
      family), the analysis names it, and the structure pull request adds an empty `variant-coverage` block pair to
      `mtvrp.md` (under "Papers"); the build fills it. Without it `nco/tests/test_variants.py` fails, and only the full
      test suite runs that test.
  - The row records:
    - the formulation and assumptions as the paper models them: fleet model, constraints, masks,
      objective, and paper vs. code differences;
    - the instance distribution and sizes, for training and test;
    - the reported results, with table/section references; prefer gaps when optimal values come from
      different test sets.
  - Write `described_in`: for each problem in `facets.problems`, the section of the paper that states it. The page's
    listed entry is made from it (`nco/rules/wiki-structure.md` 4.8), and the build refuses a page that cannot be moved
    down.
  - Link the problem pages from the paper page.
  - A problem with no page yet gets one, approved with the paper's analysis and added in the structure pull request above.
    List it in `content/wiki/problems/index.md` and on its domain's `content/wiki/problems/<domain>/index.md`; name the page after its tag, and map the tag in `tests/check_docs.sh` only for a family page shared by several tags.
  - Tasks that are not combinatorial optimization are recorded only on the paper page.

- the **performance**: add the paper's reported results to the "Results by setup" section (every problem page has it, 4.10 of `nco/rules/wiki-structure.md`) of
  `content/wiki/problems/<domain>/<problem>.md` for every problem it studies, as `rows: {results-<problem>-<n>: [[…]]}`
  for the setup `<n>` (a new setup gets a new `results_setups` entry, below), grouped by setup (instance distribution and size, test set, reference solver, metric), one row per
  method or inference configuration, each traced to a table or section. Mark gaps computed here as "computed",
  never transcribe numbers read off a plot. Each row is
  `{cells: […], reported: {metric, reference, decimals, values}, reproduction: {status: not-run}}`: `cells` holds
  the label columns and Source; the reported numbers go in `reported` (one entry per value column, null when the
  paper does not report it; `reference.to` names what the gaps are relative to, and `reference.values` gives the
  reference's numbers when the paper prints them, so the build checks every gap against them); "Reproduction" is
  generated from `reproduction` and stays "not run" until this repository's `results.py` has been run
  (`nco/rules/wiki-structure.md` 4.4). Mark each single-construction row
  (one greedy or one POMO rollout) with `single: true`. Each setup the paper reports on is defined in the paper
  page's `results_setups` (`nco/rules/wiki-structure.md` 4.1): its `title` and `text`, the table `columns` and, when
  the setup is comparable, a `ranking` (`label`, `columns`, `metric`, `better`), so that
  `content/wiki/performance/ranking.md` (generated) ranks it once a second
  paper reports on it: the per-setup ranks and the global counts. A setup
  another paper already reports on is copied word for word from that setup's generated block on the problem page. The build writes the problem page's "Results by setup"
  section from the papers, so the page is not edited.

- the **inference strategies** used in the paper's main results tables: greedy, ensemble, sampling (number of samples,
  temperature), beam search (width), Active Search, multi-start, augmentation, constrained decoding,
  etc.
  - Add `infer/…` tags (vocabulary in `content/wiki/training-inference/decoding-strategies.md`) and a row
    there with the strategies, budgets/settings and the reported quality–cost trade-off.
  - Mark the cells in its strategies × papers grid, and link the page from the paper page.
  - A new strategy gets a vocabulary row with its definition when the first paper using it is
    processed. Note strategies that exist only in the code.

## Code repository: weights and data

For each official
repository, the `## Code repository` section also states, at the inspected commit:

- `**Trained weights:**` whether the authors release trained weights, for which problems and sizes,
  and where (path in the repository or external link);
- `**Validation data:**` whether validation or test sets are released, or how they are generated
  (script and seeds), and where.

Write "none found" with a search receipt when they do not exist. A paper without an official
repository states "no official repository" in both lines, plus any datasets the paper itself links.

Summarize these lines in the frontmatter `artifacts:` block (`nco/rules/wiki-structure.md` 4.3c):
`official_code` (url plus the inspected commit and/or date, or `none`), `weights` (`status`, and `loads`:
whether `content/code/<key>/` loads them) and `validation_data`. Update it whenever the bullets change.

## Box tags

For `knowledge-curator`:

- Tag the blocks of the page that describe each box of its modular-decomposition row with `<!-- box: <code> -->`
  (`nco/rules/wiki-structure.md` 4.7); the build names the boxes that still have no text.
