---
type: component
title: Glimpse
description: A decoder step that attends over the vectors of the nodes with a query from the decoder and combines them into one vector with the attention weights.
section: components
tags: [components, decoder]
sources:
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
  - id: MatNet_Kwon_2021
    resource: https://arxiv.org/abs/2106.11113v2
    title: "Matrix Encoding Networks for Neural Combinatorial Optimization (Kwon et al.)"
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
  - id: RRNCO_Son_2025
    resource: https://arxiv.org/abs/2503.16159v2
    title: "RRNCO: Towards Real-World Routing with Neural Combinatorial Optimization (Son et al.)"
    listed: true
  - id: RouteFinder_Berto_2025
    resource: https://arxiv.org/abs/2406.15007v4
    title: "RouteFinder: Towards Foundation Models for Vehicle Routing Problems (Berto et al.)"
    listed: true
  - id: SHIELD_Goh_2025
    resource: https://arxiv.org/abs/2506.08424v2
    title: "SHIELD: Multi-task Multi-distribution Vehicle Routing Solver with Sparsity and Hierarchy (Goh et al.)"
    listed: true
  - id: VaFM_Gui_2026
    resource: https://arxiv.org/abs/2606.10431v1
    title: "Vision-Assisted Foundation Model for Solving Multi-Task Vehicle Routing Problems (Gui et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T00:55:25+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T00:55:41+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:24:26+00:00 }
---

# Glimpse

## What it computes

A glimpse is an attention step of a decoder. It takes a query vector $x$ from the decoder side, for example one that describes the current state of the partial
solution, reference vectors $r_1, \dots, r_k$ that stand for the nodes (the output of the
[embedding](../roles/embedding.md) or [encoder](../roles/encoder.md) role), and a set $S \subseteq \{1, \dots, k\}$ of the
references that may receive weight. It returns a single vector $g$, the weighted sum of one value vector $v_i$ per
reference. The set $S$ can hold every reference, the references that a mask leaves allowed (see
[feasibility](../roles/feasibility.md)), or a subset chosen by another rule, for example the references nearest to the
current node. The step is defined only when $S$ is not empty.

Given a finite score $u_i$ for each $i \in S$, the weights and the output are

$$
a_i = \frac{\exp(u_i)}{\sum_{j \in S} \exp(u_j)} \quad (i \in S), \qquad a_i = 0 \quad (i \notin S), \qquad
g = \sum_{i \in S} a_i v_i .
$$

The weights are positive on $S$ and add up to one, so $g$ is a weighted average of the value vectors $v_i$ with
$i \in S$. The score and the value vectors can take, for example, one of these forms:

- **Additive score:** $u_i = w^\top \tanh(W_r r_i + W_x x)$ and $v_i = r_i$, with a vector $w$ and matrices $W_r$ and
  $W_x$ that map $r_i$ and $x$ to the same dimension, equal to the length of $w$.
- **Scaled dot-product score:** $u_i = (W^Q x)^\top (W^K r_i) / \sqrt{d_k}$ and $v_i = W^V r_i$, where $W^Q x$ and
  $W^K r_i$ have length $d_k$.

A multi-head glimpse has $M$ heads, each with its own $W^Q_m$, $W^K_m$ and $W^V_m$. Each head computes a vector $g^m$ as
above on the same set $S$, and the output is $g = W^O [g^1; \dots; g^M]$, the concatenation of the head vectors followed
by a linear map $W^O$. This page uses the name glimpse for the additive score with one head and for the scaled dot-product score with one or several heads. In a multi-head glimpse the
linear map $W^O$ can be replaced by another module, for example a [mixture of experts](mixture-of-experts.md).

The query $x$ can be built from a [context node](context-node.md); in a recurrent decoder it can also be the hidden state
of the recurrent cell ([LSTM](lstm.md)). The step can be applied again to the same references, with its output as the new
query, when the output and the query have the same dimension.

A glimpse fills the [decoder](../roles/decoder.md) role. Its output $g$ can be used as the query of a later scoring step
that gives a probability to each choice. That step belongs to the [decision head](../roles/decision-head.md), for example
an [additive pointer](additive-pointer.md) or a [dot-product pointer](dot-product-pointer.md), with or without
[tanh clipping](tanh-clipping.md). A glimpse is not [self-attention](self-attention.md): its query is a vector of the
decoder, for example one that describes the state of the partial solution, while in self-attention the queries come from the same vectors that are attended over.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3), [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3), [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2), [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2), [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3), [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin used-block-glimpse -->
| Paper |
|---|
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) |
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) |
| [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3) |
| [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2) |
| [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3) |
| [`MTL_Liu_2024`](https://arxiv.org/abs/2402.16891v2) |
| [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2) |
| [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1) |
| [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2) |
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) |
| [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2) |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) |
| [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1) |

Listed from 24 papers (2 with a page, 22 without); not a survey.
<!-- generated:end used-block-glimpse -->
