---
type: training
title: Supervised learning
description: Training against given target solutions — where the targets come from, the loss, optimizer and data — compared across the processed papers that use it.
section: training-inference
tags: [training, supervised, train/supervised]
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T01:59:57+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:09:09+00:00 }
---

# Supervised learning

The model is trained to reproduce **target solutions** that are given in advance, by maximizing their
likelihood. Its quality is therefore bounded by the quality of the targets, and getting optimal
targets for large or new problems is expensive. See the [training schemes](training-schemes.md)
overview.

## Processed papers

<!-- generated:begin training-sl -->
| Paper | Targets (source) | Loss | Optimizer & schedule | Data | Notes | Source |
|---|---|---|---|---|---|---|
<!-- generated:end training-sl -->
