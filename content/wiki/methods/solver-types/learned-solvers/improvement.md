---
type: concept
title: Learning to improve (L2I)
description: Neural solvers that iteratively improve complete solutions, organized by how they choose what to repair and how they repair it.
section: solver-types
tags: [solver-types, improvement, l2i]
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:01:14+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:07:39+00:00 }
---

# Learning to improve (L2I)

An improvement solver starts from a complete solution and repeatedly changes it. One decision chooses a region to
repair and another applies a repair. Unlike a constructive MDP, the state holds a complete solution and the episode
length is a chosen number of iterations.

| Design choice | Options |
|---|---|
| Region | Learned selection of nodes or node pairs; division of the current solution into sub-problems |
| Repair | Fixed operator (swap, 2-opt); learned choice among operators or $k$-opt moves; an L2C solver as the repair step |
| Initial solution | Usually random |

**Comparison pitfall.** Results depend on the number of iterations, so solvers should be compared at a
fixed budget.

## Processed papers

No paper of this type has a page in this wiki yet.
