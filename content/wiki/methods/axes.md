---
type: axis
title: Orthogonal solver axes
description: "The axes of the neuro-solver taxonomy that cut across the solver types: learner, generation, composition, learned output and generality, with the papers on each value."
section: methods
tags: [methods, taxonomy, solver-axes]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:08:18+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:08:47+00:00 }
---

# Orthogonal solver axes

Every neuro-CO paper takes one value per axis below (one or more for the learned output), besides its leaf (or leaves) of the primary axis, the
[solver type](solver-types/index.md). The definitions are on the
[neuro-solver taxonomy](neuro-solver-taxonomy.md); the lists are generated from the papers' `solver` facets.

## Learner

What kind of model does the learning: a network trained for the task (`task-model`), a model pre-trained across CO
problems and reused or adapted (`domain-foundation-model`), or a general-purpose large language model (`llm`).

<!-- generated:begin axis-learner -->
| Value | Papers |
|---|---|
| `task-model` | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) |
| `domain-foundation-model` | none yet |
| `llm` | none yet |
<!-- generated:end axis-learner -->

## Generation

Whether a solution is produced one decision at a time (`autoregressive`) or in one shot (`non-autoregressive`).

<!-- generated:begin axis-generation -->
| Value | Papers |
|---|---|
| `autoregressive` | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) |
| `non-autoregressive` | none yet |
<!-- generated:end axis-generation -->

## Composition

How parts of the problem or several solvers are combined: `standalone`, `divide-and-conquer`, `two-stage`,
`construct-then-improve`.

**Divide and conquer** splits a large instance into sub-problems, solves them, and merges the results. It is a value of
the composition axis, so it can be combined with any leaf of the primary axis.

<!-- generated:begin axis-composition -->
| Value | Papers |
|---|---|
| `standalone` | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) |
| `divide-and-conquer` | none yet |
| `two-stage` | none yet |
| `construct-then-improve` | none yet |
<!-- generated:end axis-composition -->

## Learned output

What the learned part outputs, i.e. which rule of a classical algorithm it replaces (module M4 of the
[modular decomposition](modular-decomposition.md)).

<!-- generated:begin axis-learned-output -->
| Value | Papers |
|---|---|
| `node-or-edge-choice` | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) |
| `edge-scores` | none yet |
| `move` | none yet |
| `destroy-or-repair` | none yet |
| `operator-choice` | none yet |
| `search-parameters` | none yet |
| `solver-decision` | none yet |
| `heuristic-code` | none yet |
| `formulation` | none yet |
| `solution-text` | none yet |
<!-- generated:end axis-learned-output -->

## Generality

Whether one trained model serves one problem (`single-problem`), several problems (`multi-problem`), or is meant as a
foundation model across CO problems (`foundation`).

<!-- generated:begin axis-generality -->
| Value | Papers |
|---|---|
| `single-problem` | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) |
| `multi-problem` | none yet |
| `foundation` | none yet |
<!-- generated:end axis-generality -->
