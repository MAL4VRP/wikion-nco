---
type: concept
title: Learning to predict once for a solver (L2P-O)
description: Neural models that predict information once, such as edge heatmaps or candidate sets, for a search or OR algorithm that then builds the solution.
section: solver-types
tags: [solver-types, predict-once, heatmap, l2p-o]
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:01:14+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:07:39+00:00 }
---

# Learning to predict once for a solver (L2P-O)

The network predicts once, before the search starts, and a search or OR algorithm then uses the prediction.

| Purpose | What is predicted | Used by |
|---|---|---|
| Restrict the search space | Promising edges (heatmap) | Dynamic programming, beam search, MCTS, 2-opt |
| Improve solution quality | Edge scores and node penalties; heuristic measures | LKH candidate sets; ant colony optimization |
| Configure | Parameters, or which OR algorithm to run | The selected OR algorithm |

## Processed papers

No paper of this type has a page in this wiki yet.
