---
type: training
title: Self-improvement
description: Training schemes in which the model learns from its own improved solutions (best samples or search-refined solutions used as targets) — compared across the processed papers that use it.
section: training-inference
tags: [training, self-improvement, train/self-improvement]
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T01:59:57+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:09:09+00:00 }
---

# Self-improvement

The model produces solutions. The best of them are selected (e.g. best of several samples) or improved
by a search procedure, and then reused as **training targets**. Training is supervised on these
pseudo-labels, but no external solver supplies them. Targets and policy improve together over
iterations. See the [training schemes](training-schemes.md) overview.

Detail tags: `si/sampling` (best of own samples) and `si/search` (search-refined targets).

## Processed papers

<!-- generated:begin training-si -->
| Paper | Target generation | Selection / improvement | Loss | Iterations | Notes | Source |
|---|---|---|---|---|---|---|
<!-- generated:end training-si -->
