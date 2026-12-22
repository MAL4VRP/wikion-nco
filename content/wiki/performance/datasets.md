---
type: concept
title: Datasets and benchmarks
description: "Where the instances of each processed paper come from: the training distribution and the released or generated test and validation sets."
section: performance
tags: [performance, datasets, benchmarks]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-06T21:37:25+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:11:36+00:00 }
stale_after: 2027-05-15T00:00:00+00:00
---

# Datasets and benchmarks

Which instances each processed paper trains and tests on, and whether they can be obtained: comparisons are only
meaningful on the same test set. The details, with the repository paths and seeds, are in each paper page's
`## Code repository` section; the reported results per setup are on the problem pages.

## Per paper

The training-instance column comes from the papers' `environment.instances` facet; the other cells from their `rows:`
(`datasets`).

<!-- generated:begin datasets -->
| Paper | Training instances | Test and validation data | Public benchmarks used | Details |
|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | `on-the-fly`, `other-generator` | 64 fixed generated tourists per region (Sec. 4.2), not released with the paper; the official repository has the script that generates them | Solomon, Cordeau and Gavalas OPTW benchmark instances | [Code repository](../papers/RLOPTW_Gama_2021.md#code-repository) [^RLOPTW_Gama_2021] |
<!-- generated:end datasets -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md).
