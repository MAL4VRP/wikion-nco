---
type: component
title: Linear projection
description: A map with a weight matrix and a bias vector that turns an input vector into an output vector of a chosen length.
section: components
tags: [components, decision-head, embedding]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
  - id: PtrNetRL_Bello_2017
    resource: https://arxiv.org/abs/1611.09940v3
    title: "Neural Combinatorial Optimization with Reinforcement Learning (Bello et al.)"
    listed: true
  - id: AM_Kool_2019
    resource: https://arxiv.org/abs/1803.08475v3
    title: "Attention, Learn to Solve Routing Problems! (Kool et al.)"
    listed: true
  - id: POMO_Kwon_2020
    resource: https://arxiv.org/abs/2010.16011v3
    title: "POMO: Policy Optimization with Multiple Optima for Reinforcement Learning (Kwon et al.)"
    listed: true
  - id: HeavyDecoder_Luo_2023
    resource: https://arxiv.org/abs/2310.07985v2
    title: "Neural Combinatorial Optimization with Heavy Decoder: Toward Large Scale Generalization (Luo et al.)"
    listed: true
  - id: ELG_Gao_2024
    resource: https://arxiv.org/abs/2308.14104v3
    title: "Towards Generalizable Neural Solvers for Vehicle Routing Problems via Ensemble with Transferrable Local Policy (Gao et al.)"
    listed: true
  - id: MTL_Liu_2024
    resource: https://arxiv.org/abs/2402.16891v2
    title: "Multi-Task Learning for Routing Problem with Cross-Problem Zero-Shot Generalization (Liu et al.)"
    listed: true
  - id: MVMoE_Zhou_2024
    resource: https://arxiv.org/abs/2405.01029v2
    title: "MVMoE: Multi-Task Vehicle Routing Solver with Mixture-of-Experts (Zhou et al.)"
    listed: true
  - id: LRM_Li_2025
    resource: https://arxiv.org/abs/2507.03300v1
    title: "LRM-1B: Towards Large Routing Model (Li et al.)"
    listed: true
  - id: MACSIM_Luttmann_2025
    resource: https://arxiv.org/abs/2510.12273v1
    title: "Multi-Action Self-Improvement for Neural Combinatorial Optimization (Luttmann and Xie)"
    listed: true
  - id: RRNCO_Son_2025
    resource: https://arxiv.org/abs/2503.16159v2
    title: "RRNCO: Towards Real-World Routing with Neural Combinatorial Optimization (Son et al.)"
    listed: true
  - id: ReLD_Huang_2025
    resource: https://arxiv.org/abs/2503.00753v1
    title: "Rethinking Light Decoder-based Solvers for Vehicle Routing Problems (Huang et al.)"
    listed: true
  - id: RouteFinder_Berto_2025
    resource: https://arxiv.org/abs/2406.15007v4
    title: "RouteFinder: Towards Foundation Models for Vehicle Routing Problems (Berto et al.)"
    listed: true
  - id: EdgeAware_Liang_2026
    resource: https://arxiv.org/abs/2606.02136v1
    title: "Edge-aware Decoding for Neural Asymmetric Routing (Liang, Chen and Zhang)"
    listed: true
  - id: RADAR_Yi_2026
    resource: https://arxiv.org/abs/2603.03388v2
    title: "RADAR: Learning to Route with Asymmetry-aware Distance Representations (Yi et al.)"
    listed: true
  - id: VaFM_Gui_2026
    resource: https://arxiv.org/abs/2606.10431v1
    title: "Vision-Assisted Foundation Model for Solving Multi-Task Vehicle Routing Problems (Gui et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-18T23:21:09+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:03:28+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:22:51+00:00 }
---

# Linear projection

## What it computes

A linear projection takes a vector $x \in \mathbb{R}^{d_{\text{in}}}$ and returns

$$
y = W x + b, \qquad W \in \mathbb{R}^{d_{\text{out}} \times d_{\text{in}}}, \quad b \in \mathbb{R}^{d_{\text{out}}}.
$$

The entries of $W$ and $b$ are parameters of the model, and the length $d_{\text{out}}$ of the output is fixed by the design of the model and need not equal $d_{\text{in}}$. The map contains no nonlinear function; a function applied to its output, such
as tanh, is a separate step. With $b$ the zero vector (or no bias) the map is linear in the strict sense, otherwise it is
affine; both are called a linear projection on this page.

One application of the block uses one $W$ and one $b$ for every vector it receives. If $k$ vectors $x_1, \dots, x_k$
are stacked as the rows of a matrix $X \in \mathbb{R}^{k \times d_{\text{in}}}$, the outputs are the rows of

$$
Y = X W^{\top} + \mathbf{1}_k\, b^{\top},
$$

where $\mathbf{1}_k \in \mathbb{R}^k$ is the vector of ones, so each row of $Y$ is $(W x_i + b)^{\top}$ and each node, or
each item, is projected on its own.

In the [embedding](../roles/embedding.md) role the input is the raw feature vector of a node (for example its
coordinates and any other values attached to it) and the output is the vector that the later parts of the model take as
that node's representation. Several projections, each with its own $W$ and $b$, can be applied to different groups of
the input and their outputs joined.

In the [decision-head](../roles/decision-head.md) role the input is a hidden vector and the output is made of real
numbers that are read as scores. With $d_{\text{out}}$ equal to one, $W$ is a single row $w^{\top}$ and a vector
$h_i \in \mathbb{R}^{d}$ of candidate $i$ gets the score

$$
s_i = w^{\top} h_i + c, \qquad w \in \mathbb{R}^{d}, \quad c \in \mathbb{R},
$$

which gives one score per candidate when the same $w$ and $c$ are applied to every candidate. With $d_{\text{out}}$ equal to
the number of options in a fixed list, applied to a single vector, it gives one score per option. A single number from the
same map can also be read as an estimate of a value of the state instead of a score of a candidate. Turning scores into
probabilities or choices, and excluding choices that are not feasible (see the [feasibility](../roles/feasibility.md)
role), are separate steps that this block does not perform.

Maps of this form also appear inside other blocks, for example to turn node vectors into the queries, keys and values of
an attention step (see [self-attention](self-attention.md)).

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-18 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3), [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3), [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1), [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2), [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md), [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin used-block-linear-projection -->
| Paper |
|---|
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) |
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) |
| [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3) |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) |
| [`HeavyDecoder_Luo_2023`](https://arxiv.org/abs/2310.07985v2) |
| [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3) |
| [`MTL_Liu_2024`](https://arxiv.org/abs/2402.16891v2) |
| [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2) |
| [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1) |
| [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1) |
| [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2) |
| [`ReLD_Huang_2025`](https://arxiv.org/abs/2503.00753v1) |
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) |
| [`EdgeAware_Liang_2026`](https://arxiv.org/abs/2606.02136v1) |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) |
| [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1) |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end used-block-linear-projection -->
