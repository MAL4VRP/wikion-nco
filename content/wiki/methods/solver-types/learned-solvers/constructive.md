---
type: concept
title: Learning to construct (L2C)
description: Neural solvers that build a solution from scratch; the core of this wiki, detailed on the component, training and inference pages.
section: solver-types
tags: [solver-types, constructive, l2c]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../../../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../../../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:01:14+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:07:39+00:00 }
---

# Learning to construct (L2C)

A constructive solver starts from an empty solution and adds nodes until the solution is complete.
Most use an encoder and an autoregressive decoder; non-autoregressive variants build the solution in one step.

The details are on [`../components/index.md`](../../../components/index.md),
[`../training-inference/training-schemes.md`](../../../training-inference/training-schemes.md) and
[`../training-inference/decoding-strategies.md`](../../../training-inference/decoding-strategies.md).

<!-- generated:begin solver-construct -->
| Paper | Page |
|---|---|
| [`RLOPTW_Gama_2021`](../../../papers/RLOPTW_Gama_2021.md) | Pointer network with a recurrent set encoder, trained by RL per region [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../../../papers/TOPFormer_Fuertes_2025.md) | Autoregressive |
<!-- generated:end solver-construct -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../../../papers/RLOPTW_Gama_2021.md).
