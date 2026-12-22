---
type: concept
title: Neuro-solver taxonomy
description: "How this wiki classifies neural solvers for CO: one primary axis (the role of learning) and orthogonal axes."
section: methods
tags: [methods, taxonomy, solver-types]
status: stable
stale_after: 2027-05-15T00:00:00+00:00
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:08:18+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:08:47+00:00 }
---

# Neuro-solver taxonomy

This wiki classifies a neural solver for combinatorial optimization along **one primary axis**, the role that learning
plays in producing a solution, and **several orthogonal axes**. A paper may sit on more than one leaf of the primary
axis, and takes one value per orthogonal axis (one or more for the learned output). Leaves marked *unused* are part of the vocabulary but have no page yet. The pages: the [solver types](solver-types/index.md) (primary axis) and the
[orthogonal axes](axes.md), whose lists are generated from the papers' `solver` facets. The
[modular decomposition](modular-decomposition.md) is the lens for comparing approaches module by module; this page only
says where an approach sits.

## Why faceted, not one exclusive list

Many approaches combine parts: a model that constructs a solution and a search that improves it, a network that predicts
a heatmap which an algorithm then uses, a solver that splits a problem and learns on the pieces. One exclusive list of
families cannot say that. So an approach gets one or more leaves of the primary axis, and one value on each orthogonal axis (one or more for the learned output).

## Primary axis: the role of learning

The leaf names L2C, L2I, L2P-O and L2P-M are those of the survey of Wu et al. (Table I there).

| Level 1 | Leaf (tag) | Definition |
|---|---|---|
| Learned solver: the network produces the solution | Construct (`method/construct`) | Build a solution from scratch, one decision at a time or in one shot (L2C) |
| | Improve (`method/improve`) | Iteratively improve a complete solution (L2I) |
| Learning-assisted search: a search or OR algorithm produces the solution | Predict once (`method/predict-once`) | Predict information once (heatmaps, candidate sets) that an algorithm then uses (L2P-O) |
| | Predict repeatedly (`method/predict-multi`) | Assist an algorithm many times during its run (L2P-M) |
| | *unused:* Formulate (`method/formulate`) | Write the optimization model or solver code from a problem description; a solver produces the solution |
| Learning in exact solvers | *unused:* Exact assist (`method/exact-assist`) | Assist an exact algorithm: reduce the search space, guide branching, select cuts or columns |

The leaf pages for formulate and exact assist are created only with the first processed paper of that kind (link
policy).

## Orthogonal axes

| Axis | Values | What it says | Status |
|---|---|---|---|
| Learner | task-model, domain-foundation-model, llm | What kind of model does the learning: a network trained for the problem at hand, a model pre-trained across CO problems, or a general-purpose language model | in use |
| Generation | autoregressive, non-autoregressive, n-a | One decision at a time, or the whole solution in one shot | in use |
| Composition | standalone, divide-and-conquer, two-stage, construct-then-improve | How parts of the problem or several solvers are combined (module M8) | in use |
| Learned output | node-or-edge choice, edge scores, move, destroy-or-repair, operator choice, search parameters, solver decision, heuristic code, formulation, solution text | What the learned part outputs (module M4); the last three are for language models | in use |
| Generality | single-problem, multi-problem, foundation | For how many problems one trained model is meant | in use |
| Learning | the `train/`, `rl/`, `sl/`, `si/` tags | How the parameters are obtained: see the [training schemes](../training-inference/training-schemes.md) | in use |

## Foundation models and LLMs

Foundation models and language models cut across the leaves; the learner axis says which kind of model does the work. A
language model that writes heuristics is a predict-repeatedly method (or predict once, when the heuristic is generated
once), one that answers with a solution is a construct method, and one that writes the optimization model is a formulate
method. Whether such a paper is in scope follows the usual rule: a learned (neural) model that constructs, improves or
guides solutions to a CO problem.

## How a paper is placed

1. Choose the leaf (or leaves) of the primary axis from what the network outputs and who produces the final solution.
2. Give one value per orthogonal axis (one or more for the learned output), including the learner; `n-a` exists only for generation.

These are the `solver:` facets of `nco/rules/wiki-structure.md` section 4.2; `tools/build_views.py` rejects a
neuro-CO paper that lacks one of them or uses a value outside the vocabulary.
