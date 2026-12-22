# This wiki's folders

The topic's folder roles.
These rules are as binding as `AGENTS.md`; an agent reads them with
[okf-conventions.md](../../core/rules/okf-conventions.md) before the task they cover. Paths are relative to the
repository root unless they are links.

## Folder roles

- `content/code/` — one folder per processed paper with its self-contained PyTorch scripts, linked from the
  paper's wiki page. See [code-rules.md](code-rules.md).
- `content/wiki/performance/` — the benchmarking guide, the datasets page, and `ranking.md` with the ranking of models per
  problem and overall. The reported results themselves are on each problem page ("Results by setup", written by the build).
- `content/wiki/benchmarks/` is the benchmarks folder: one `benchmark` page per processed benchmark paper,
  registered in its `index.md`. `content/wiki/benchmarks/libraries.md` lists the software libraries that processed
  papers and benchmarks build on.
- `content/wiki/problems/` — one page per combinatorial optimization problem, filed in the subfolder of its domain
  (`routing/`, `scheduling/`, `graph-optimization/`, `assignment/`, `packing/`), e.g. `content/wiki/problems/routing/tsp.md`.
  Each domain folder's `index.md` gives an overview of the domain, listing its problem pages and the processed papers
  carrying its `domain/` tag. A problem page is named after its `problem/` tag, or after its family when several tags
  share it (`prize-collecting.md` for `op`, `pctsp`, `spctsp`). Problems include TSP, CVRP, SDVRP, OP/PCTSP/SPCTSP,
  stochastic VRP, FFSP, MVC and knapsack. Each problem page has one row per processed paper that studies the problem, giving its
  assumptions, instances and reported results.
- `content/wiki/training-inference/` — training schemes compared paper by paper. `training-schemes.md` holds
  the taxonomy and matrix; one page each covers supervised learning, reinforcement learning (algorithm +
  baseline) and self-improvement.
- `content/wiki/components/` — `roles/` (embedding, encoder, decoder, decision head, feasibility), one page per role with a
  generated row per constructive or background paper, and `blocks/`, pages for building blocks used by several papers
  or a paper's novelty; `index.md` lists every block in use, its roles, papers and solver types (generated).
  Filled in when each paper is processed.
- `content/wiki/taxonomy.md` — the controlled vocabulary of the problem and modelling facets, with definitions and generated
  lists: domain, **problem geometry** (Euclidean / non-Euclidean, with real-world routing as a sub-category of
  non-Euclidean), **agent modelling** (single-agent / multi-agent) and the **environment** (fleet, demand, reward,
  dynamics, instances).
- `content/wiki/methods/` — the [modular decomposition](../../content/wiki/methods/modular-decomposition.md), the main lens for
  comparing approaches, classical baselines and open
  challenges. `content/wiki/methods/solver-types/` — one page per neural solver type, after Table I of Wu et al.: learning to construct
  (L2C), learning to improve (L2I), learning to predict once (L2P-O) or repeatedly (L2P-M) for a solver, and divide and
  conquer. `content/wiki/problems/routing/taxonomy.md` — facets of VRP
  characteristics.

## The bundle's folders

- `content/wiki/` is an OKF bundle: `ideas/`, `components/`, `papers/`, `training-inference/`,
  `problems/`, `performance/`, `benchmarks/`, `reviews/`, `methods/`, each with an `index.md`, plus `taxonomy.md`. `content/wiki/index.md` is the
  entry point.

## When a page changes

- If the change affects a paper's reimplementation, flag the corresponding `content/code/<Model>_<Author>_<Year>/` files for
  review (do not silently let them drift apart).
