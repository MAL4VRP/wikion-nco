---
type: component
title: Embeddings
description: What the embedding role of a neural combinatorial optimization model is, and the kinds of block that can fill it.
section: components
tags: [components, embedding]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
  - id: PtrNet_Vinyals_2015
    resource: https://arxiv.org/abs/1506.03134v2
    title: "Pointer Networks (Vinyals et al.)"
    listed: true
  - id: PtrNetRL_Bello_2017
    resource: https://arxiv.org/abs/1611.09940v3
    title: "Neural Combinatorial Optimization with Reinforcement Learning (Bello et al.)"
    listed: true
  - id: S2VDQN_Dai_2017
    resource: https://arxiv.org/abs/1704.01665v4
    title: "Learning Combinatorial Optimization Algorithms over Graphs (Dai, Khalil et al.)"
    listed: true
  - id: Transformer_Vaswani_2017
    resource: https://arxiv.org/abs/1706.03762v7
    title: "Attention Is All You Need (Vaswani et al.)"
    listed: true
  - id: VRPRL_Nazari_2018
    resource: https://arxiv.org/abs/1802.04240v2
    title: "Reinforcement Learning for Solving the Vehicle Routing Problem (Nazari et al.)"
    listed: true
  - id: AM_Kool_2019
    resource: https://arxiv.org/abs/1803.08475v3
    title: "Attention, Learn to Solve Routing Problems! (Kool et al.)"
    listed: true
  - id: L2D_Zhang_2020
    resource: https://arxiv.org/abs/2010.12367v1
    title: "Learning to Dispatch for Job Shop Scheduling via Deep Reinforcement Learning (Zhang et al.)"
    listed: true
  - id: POMO_Kwon_2020
    resource: https://arxiv.org/abs/2010.16011v3
    title: "POMO: Policy Optimization with Multiple Optima for Reinforcement Learning (Kwon et al.)"
    listed: true
  - id: MatNet_Kwon_2021
    resource: https://arxiv.org/abs/2106.11113v2
    title: "Matrix Encoding Networks for Neural Combinatorial Optimization (Kwon et al.)"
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
  - id: PO_Pan_2025
    resource: https://arxiv.org/abs/2505.08735v1
    title: "Preference Optimization for Combinatorial Optimization Problems (Pan et al.)"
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
  - id: SHIELD_Goh_2025
    resource: https://arxiv.org/abs/2506.08424v2
    title: "SHIELD: Multi-task Multi-distribution Vehicle Routing Solver with Sparsity and Hierarchy (Goh et al.)"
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
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T22:13:42+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:22:51+00:00 }
---

# Embeddings

## Definition

The embedding role is the part of a model that maps the raw description of an instance into vectors that the rest of the model reads. The wiki records
it as one role among the roles in which a model's building blocks are listed: embedding, [encoder](encoder.md), [decoder](decoder.md),
[decision head](decision-head.md) and [feasibility](feasibility.md).

An instance is described by elements, such as the places of a routing instance, the jobs of a scheduling instance or the nodes of a graph. Each element $i$ carries a raw
feature vector $x_i \in \mathbb{R}^{p}$: for example coordinates, a demand, a time window or a prize. An embedding block returns a vector
$h_i \in \mathbb{R}^{d}$ for each element, where $d$ is the width of the model. Some blocks return vectors for other objects instead: the instance as a whole, the
symbols of a text, or an image.

A block of this role is described by what it reads and what it computes. The kinds below are not exhaustive.

- **Affine map** ([`linear-projection`](../blocks/linear-projection.md)). With a learned matrix $W \in \mathbb{R}^{d \times p}$ and a learned vector
  $b \in \mathbb{R}^{d}$, the vector of an element is $h_i = W x_i + b$. Elements of different kinds may each have a map of their own, and a non-linear function may be
  applied to the result.
- **Convolution of width one** (`pointwise-conv1d`). A one-dimensional convolution with kernel width one and stride one, applied along the sequence of
  elements, computes at every position the affine map above, with the same $W$ and $b$ at every position.
- **Lookup table** (`token-embedding`). For a discrete symbol $t$ out of $V$ possible symbols, a learned matrix $E \in \mathbb{R}^{V \times d}$ gives
  $h_t = E^{\top} o_t$, where $o_t \in \{0,1\}^{V}$ has a one at position $t$ and zeros elsewhere. This is row $t$ of $E$.
- **Factorization of a matrix** ([`svd-initialization`](../blocks/svd-initialization.md)). The vector of an element is computed from a singular value
  decomposition of a matrix that describes the instance.
- **Instance-level attributes** ([`global-attribute-embedding`](../blocks/global-attribute-embedding.md)). A vector is computed from attributes that describe
  the instance as a whole rather than one element.
- **Message passing over the graph** (`structure2vec`). The vector of each node is recomputed, a fixed number of times, from the node's own features and from
  the vectors of its neighbours in the graph. This kind reads the structure of the instance and not only the features of one element.
- **Image encoder** (`cnn-image-encoder`). A convolutional network maps an image to vectors.
- **No transformation** (`raw-input`). The raw features are passed on as they are, and the later roles read them directly.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-18 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3), [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3), [`L2D_Zhang_2020`](https://arxiv.org/abs/2010.12367v1), [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1), [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2), [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2), [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1), [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3), [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md), [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md), [`Transformer_Vaswani_2017`](https://arxiv.org/abs/1706.03762v7), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin component-embedding -->
| Paper | Blocks | Features embedded | Map | Special nodes | Order information | Source |
|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | [`linear-projection`](../blocks/linear-projection.md) | 7 static per location (coordinates, duration, opening, closing, score, $T_{end}$) and 8 dynamic time features | Separate linear maps with tanh, concatenated to $d=128$ | Start and end nodes are rows like any other | None (set input) | Secs. 2, 3.1, 4.3, 4.4 [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | [`linear-projection`](../blocks/linear-projection.md) | Coordinates and prize of each place; coordinates of the start and end depots | Affine maps (Eq. 11) | Start and end depot have their own projections (Eq. 11); the code shares one | None | Sec. 4.2 [^TOPFormer_Fuertes_2025] |
<!-- generated:end component-embedding -->

<!-- generated:begin used-role-embedding -->
| Paper |
|---|
| [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2) |
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) |
| [`S2VDQN_Dai_2017`](https://arxiv.org/abs/1704.01665v4) |
| [`Transformer_Vaswani_2017`](https://arxiv.org/abs/1706.03762v7) |
| [`VRPRL_Nazari_2018`](https://arxiv.org/abs/1802.04240v2) |
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) |
| [`L2D_Zhang_2020`](https://arxiv.org/abs/2010.12367v1) |
| [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3) |
| [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2) |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) |
| [`HeavyDecoder_Luo_2023`](https://arxiv.org/abs/2310.07985v2) |
| [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3) |
| [`MTL_Liu_2024`](https://arxiv.org/abs/2402.16891v2) |
| [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2) |
| [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1) |
| [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1) |
| [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1) |
| [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2) |
| [`ReLD_Huang_2025`](https://arxiv.org/abs/2503.00753v1) |
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) |
| [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2) |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) |
| [`EdgeAware_Liang_2026`](https://arxiv.org/abs/2606.02136v1) |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) |
| [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1) |

Listed from 25 papers (2 with a page, 23 without); not a survey.
<!-- generated:end used-role-embedding -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md).
