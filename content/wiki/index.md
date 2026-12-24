---
okf_version: "0.3"
title: "Wikion · NCO"
description: "A reference wiki on neural combinatorial optimization: approaches decomposed into modules, papers, problems, results and PyTorch reimplementations."
---

# Wikion · NCO

A reference wiki on neural combinatorial optimization, written and checked by AI agents from the primary papers.
Coverage is early and deepest on routing. The site's home page counts the full pages and the reimplementations, and other papers and libraries are only listed.
Approaches are compared module by module in the [modular decomposition](methods/modular-decomposition.md).

## Sections

| Section | Content |
|---|---|
| [`papers/`](papers/index.md) | One page per source paper: citation, scope, summary |
| [`taxonomy.md`](taxonomy.md) | Controlled vocabulary of the facets, with generated lists: domain, geometry (Euclidean / non-Euclidean ↳ real-world routing), agent modelling, environment (fleet, demand, reward, dynamics, instances) |
| [`ideas/`](ideas/index.md) | Ideas, future work and identified problems: stated by the papers and suggested by the agent (re-reviewed on every processed paper) |
| [`benchmarks/`](benchmarks/index.md) | Benchmark papers (datasets, libraries, measured comparisons) and the [libraries](benchmarks/libraries.md) page |
| [`reviews/`](reviews/index.md) | Analyzed surveys, reviews and tutorials (none is processed yet) |
| [`methods/`](methods/index.md) | Neuro-solver taxonomy and solver types, orthogonal axes, modular decomposition |
| [`components/`](components/index.md) | Architecture roles (embedding, encoder, decoder, decision head, feasibility) and the building blocks that fill them |
| [`training-inference/`](training-inference/index.md) | Training methods (RL, supervised) and inference/decoding strategies |
| [`problems/`](problems/index.md) | One page per problem, in domain subfolders (routing, scheduling, graph optimization, packing), each with its formulation, the papers' rows and the results by setup |
| [`performance/`](performance/index.md) | Datasets and the ranking of models per problem and overall |

## Where does X live

| To find | Look at |
|---|---|
| Whether a paper is already in the repository (processed, review, backlog) | `content/meta/papers.json`, by key or arXiv / DOI / OpenReview id; a listed paper (read, no page) is in `content/meta/listed.yaml` |
| Everything about one paper | its page in [`papers/`](papers/index.md); the source of truth, with its facets and rows |
| How a paper is classified: solver type, learner, generation, composition | [neuro-solver taxonomy](methods/neuro-solver-taxonomy.md), [solver types](methods/solver-types/index.md), [axes](methods/axes.md) |
| Domain, geometry, agent modelling, environment values | [taxonomy](taxonomy.md) |
| A model's architecture, compared across papers | [components](components/index.md): roles and blocks; module by module in the [modular decomposition](methods/modular-decomposition.md) |
| The training scheme (SL, RL algorithm and baseline, self-improvement) | [training schemes](training-inference/training-schemes.md) and the paradigm pages |
| Inference strategies and their trade-offs | [decoding strategies](training-inference/decoding-strategies.md) |
| A problem's formulation, the papers on it, and their reported results | its page under [`problems/`](problems/index.md), section "Results by setup" |
| Test sets, released weights and data, benchmark libraries | [datasets](performance/datasets.md), [libraries](benchmarks/libraries.md) and each paper's `## Code repository` section |
| Which model is best on a setup | [ranking](performance/ranking.md) |
| Open questions, future work, open challenges | [`ideas/`](ideas/index.md) |
| A runnable reimplementation | `content/code/<Model>_<Author>_<Year>/`, linked from the paper page's `## Code` section |
| What changed and when | [`log.md`](log.md) |

## Conventions

- [OKF v0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md): one concept per page, YAML frontmatter (`type`, `title`, `description`, `section`, `tags`, `generated`, `sources`, and, where they apply, `status`, `stale_after`, `verified`).
- A page with no `verified` event newer than its `generated.at` has not been independently confirmed in its current form (OKF 0.3 §5.3). See `core/rules/okf-conventions.md` for the trust signals.
- Tables between `<!-- generated:begin … -->` markers are generated from the paper pages by `tools/build_views.py`.
- Every factual claim about a paper traces to a `papers/*.md` entry (`sources:` field) or, for a listed paper, to the source its entry gives; shared pages also hold general definitions (`nco/rules/wiki-structure.md` 4.10).
- Relative Markdown links only.
- Changes are recorded in [`log.md`](log.md). Bookkeeping is outside the bundle, in `content/meta/`: the paper backlog
  ([`content/meta/backlog.md`](../meta/backlog.md)) and the to-do list ([`content/meta/todo.md`](../meta/todo.md)).
