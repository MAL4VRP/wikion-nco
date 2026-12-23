---
type: training
title: Inference and decoding strategies
description: How a trained policy is turned into solutions at test time — greedy, sampling, beam search, Active Search, multi-start and augmentation.
section: training-inference
tags: [inference, decoding, greedy, sampling, beam-search, active-search]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:10:04+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:10:47+00:00 }
---

# Inference and decoding strategies

At test time a constructive policy can be used in several ways. They trade solution quality against
computation, and they are often what separates a "greedy" result from a near-optimal one. Each
processed paper is classified with `infer/…` tags in its frontmatter and has one row below.

## Strategy vocabulary

| Strategy | Tag | What it does |
|---|---|---|
| Greedy | `infer/greedy` | At each step, take the most probable action. One solution per instance. |
| Ensemble greedy | `infer/ensemble` | Decode greedily with several trained models and keep the best solution. |
| Sampling | `infer/sampling` | Sample $K$ solutions from the policy (optionally with a softmax temperature) and keep the best. |
| Beam search | `infer/beam-search` | Keep the $B$ most probable partial solutions at each step and return the best complete one. |
| Active Search | `infer/active-search` | Keep training the policy on the single test instance (policy gradient) while sampling, and keep the best solution found. |
| Multi-start | `infer/multi-start` | Start one rollout from each of several nodes and keep the best. |
| Instance augmentation | `infer/augmentation` | Decode transformed copies of the instance (e.g. rotations or flips of the coordinates) and keep the best. |
| Constrained decoding | `infer/constrained` | Restrict the search to feasible outputs at test time only, without a training-time mask. |

## Processed papers

<!-- generated:begin decoding-detail -->
| Paper | Strategies | Budget / settings | Reported trade-off | Source |
|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | Greedy; sampling (in training); beam search; active search followed by beam search | Beam up to 128; active search 128 epochs | Active search raises the 28-region generated means (438.72 → 439.76 Solomon) at about 27–50 s per instance against under 0.5 s | Sec. 4.5; Tables 5.1, 5.2 [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | Greedy | One greedy construction; agents choose in turn at each step | Within 0.1% of the best compared method on medium and large synthetic instances (best in five of six columns) at 0.05-0.22 ms per instance on GPU, against hundreds of milliseconds to tens of seconds for ACO, PSO, GA and Gurobi (Tables 1-4) | Secs. 4.4, 5.2; Tables 1-5 [^TOPFormer_Fuertes_2025] |
<!-- generated:end decoding-detail -->

## Strategies × papers

<!-- generated:begin decoding-grid -->
| | Greedy | Ensemble | Sampling | Beam search | Active Search | Multi-start | Augmentation |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | ● | | ● | ● | ● | | [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | ● | | | | | | [^TOPFormer_Fuertes_2025] |
<!-- generated:end decoding-grid -->

## What changes across papers

- **Active Search sits between inference and training.** It updates the weights on the single test
  instance. It uses the policy-gradient training described on the [reinforcement learning](reinforcement-learning.md) page.
- **Compare results only at matched decoding.** Greedy vs. greedy and sampling vs. sampling.

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md).

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md).
