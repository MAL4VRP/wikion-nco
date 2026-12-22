# Verification checklist of this wiki

What `core/rules/verification-checklist.md` asks of the topic. Walk these items too. These rules are as binding as `AGENTS.md`. Paths are relative to
the repository root unless they are links.

## When a `content/wiki/papers/<key>.md` entry is written or updated

- [ ] **Scope validation** (the topic's scope rules, `nco/workflows/paper-steps.md`, "Scope").
      - The paper is about a learned neural model applied to a combinatorial optimization problem (`scope/neuro-co`),
      or it is a background work a processed paper relies on and the human explicitly asked for it
      (`scope/background`).
      - Out-of-scope papers were not added or processed, but reported.
      - Doubtful cases were asked about.
      - The page states its scope and why it qualifies.

- [ ] **Columns and `described_in`.**
      - Every column of the paper's roles and blocks has a cell with its `source` for each of the column's own answers, or the analysis says why a cell is left
      out; `columns_model` names the model when the paper only proposes a method; `columns_generated` is set.
      - `described_in` names a section for every problem, and `uv run python tools/check_paper_pr.py` accepts the page
      (its listed entry can be made).
      - Every setup the paper reports on has its `results_setups` entry, the same as another paper's where it is shared.
      - The list of files the agent read holds no other paper's page, and no backlog row was added for another paper.

- [ ] **Inference strategies.** The test-time strategies are recorded with their budgets and settings
      (samples, temperature, beam width, Active Search steps…) and the reported trade-off. The `infer/`
      tags and grid cells are set, and code-only strategies are noted.

- [ ] **Paper vs. implementation consistency: what is compared** (when a code repository exists).
      - The implementation was inspected and confronted with the paper (step 3 of
      `core/workflows/paper-analysis.md`) for:
      architecture, input features, masking/feasibility, objective and baseline, decoding, and the
      training environment and reward.

- [ ] **Training environment & reward (paper and code).**
      - A `## Training environment & reward` section answers each point for the paper and, when a repo
      exists, for the code:
        - training paradigm;
        - **fleet model**, stated or only implied — "unbounded fleet" must not be quoted unless the paper
      says it;
        - episode start and termination, including a fixed decoding length or padding in the code;
        - state transitions;
        - every mask rule, including depot rules and whether split delivery is possible;
        - exact cost/reward and sign;
        - instance distribution, and whether it is a fixed dataset or sampled on the fly;
        - deterministic vs. stochastic dynamics.
      - Points the paper leaves implicit say "not stated in paper", together with the reading adopted.
      - The `train/ fleet/ demand/ reward/ dynamics/ instances/` tags are in the frontmatter, and the
      paper's `rows: {training-environments: …}` (M1 table of the modular decomposition) is added or updated.

- [ ] **Code (`nco/rules/code-rules.md`).**
      - A `scope/neuro-co` paper has `content/code/<Model>_<Author>_<Year>/` with one `env_<problem>.py` per environment, `model.py`
      and `train.py`, self-contained in the CleanRL style and in PyTorch.
      - The page's `## Code` section links each script, lists the differences from the paper and states
      an honest status (`untested`, `smoke-tested`, `reproduced`).
      - Anything adapted from another repository records its URL, commit and licence.

- [ ] **Categories.** Geometry and agent-modelling categories are assigned from the paper (and code),
      and the page says when a category is only implied.

- [ ] **Component decomposition.** The model was analyzed component by component.
      - The paper has a row on each of `content/wiki/components/roles/{embedding,encoder,decoder,decision-head,feasibility}.md`,
      with "none"/"n/a" plus a reason where a component is absent.
      - The rows summarize the paper page, which holds the references, and note paper vs. code
      differences.
      - A new kind of component was proposed to the human rather than forced into an existing page.

- [ ] **Training scheme.**
      - The paradigm(s) and details are recorded from the paper (and code):
        - SL: the target source, loss and optimizer;
        - RL: the algorithm, the baseline with its exact update rule, the reward, optimizer and budget;
        - SI: target generation and selection.
      - Test-time training (e.g. Active Search) and ablations are noted.
      - A new algorithm or baseline type is proposed to the human with a definition; the vocabulary change is
      committed separately, not in the source-only paper PR.

- [ ] **Modular decomposition.** The approach is broken into the eight modules and has its row in
      `content/wiki/methods/modular-decomposition.md`. A module that did not fit was proposed to the human.

- [ ] **Problems.** Each problem studied has a row on its `content/wiki/problems/` page:
      - formulation and assumptions as modelled (fleet, constraints, masks, objective, paper vs. code);
      - instance distribution and sizes;
      - reported results with table references (gaps when test sets differ).

      A missing problem page was named in the approved analysis and merged in a pull request of its own, not added to the source-only paper PR.

- [ ] **Library.** `facets.contrib` is `[library]` exactly when the paper releases a library that others install or
      import for their own work (not just the code that reproduces the paper),
      checked against the page's `## Code repository` and the official repository.

- [ ] **Environments.** A benchmark page has `environments`: the problems the benchmark provides environments for, or
      `[]` when its source names none; and each name or alias the change adds to `nco/vocabulary.yaml` stands for one problem only: not
      one already listed under another name, and not a spelling that papers use for different problems.

- [ ] **VRP variants.** `facets.variants` lists every variant in the paper's variant tables, checked against the
      paper's table and the official repository. `problem/mtvrp` is carried exactly when one trained model (one set of
      weights) is reported on two or more variants; its results are in `results-mtvrp-<n>` tables, and every
      single-variant result is on its variant's problem page (ACVRP: `cvrp.md`). The validation covers every variant,
      not only CVRP.

- [ ] **A paper's files in its pull request.**
      - The PR contains only `content/wiki/papers/<key>.md`, `content/code/<key>/` and `content/meta/models/<key>.json`.
