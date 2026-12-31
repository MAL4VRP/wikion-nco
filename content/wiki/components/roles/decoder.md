---
type: component
title: Decoders
description: The role of the part of a model that, at each step of building a solution, combines the encoder vectors with the state of the partial solution into the vectors from which the candidates are scored.
section: components
tags: [components, decoder]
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
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-23T11:12:11+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T22:09:45+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T22:58:02+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T19:07:37+00:00 }
  - { by: claude-code/claude-opus-5-5#scientific-validator, at: 2026-12-23T11:21:52+00:00 }
---

# Decoders

## Definition

A solution can be built one decision at a time: at step $t$ one candidate is chosen, for example the place to visit next or the item to take, given the choices already made, which form the partial solution. When several agents build their routes together, a step may instead choose one candidate for each agent; the decoder may then return one vector for each agent. In a model that works this way, the decoder is the part that, at each step, combines the vectors returned by the [encoder](encoder.md) with the state of the partial solution and returns the vector or vectors that the [decision head](decision-head.md) reads to score the candidates. The [feasibility](feasibility.md) role says which candidates are allowed at the step. The role is identified by its place between the encoder and the decision head; the encoder may also read the state of the partial solution.

A model that gives the numbers for all its candidates together, rather than one choice at a time, has no part that fills this role in this sense: the [decision head](decision-head.md) reads what the encoder returns. The procedure that then builds a solution from those numbers is not part of this role.

Let $H=(h_1,\dots,h_n)$, with $n \ge 1$, be the vectors that the encoder returns, one for each element of the instance. If the encoder is run again at each step, $H$ stands for the vectors it returns at step $t$; if it also returns a vector for the whole instance, $H$ includes it. Let $s_t$ be the state before step $t$: the elements chosen at steps $1,\dots,t-1$ and whatever else the problem keeps track of, such as a remaining capacity or the current time. Let $m_{t-1}$ be a memory that the decoder carries from the previous step, empty for a decoder that has none, with $m_0$ the initial memory. A decoder has the form

$$
(q_t, m_t) = g\bigl(H, s_t, m_{t-1}\bigr), \qquad t = 1, 2, \dots
$$

where $g$ is a learned function and $q_t$ is the output of step $t$, a vector (or a list of vectors) that the decision head reads, alone or together with $H$.

The functions $g$ that fill this role are built from different families of blocks, and a model may combine several of them:

- a context vector, assembled at each step from the encoder vectors of chosen elements, the vector for the whole instance when the encoder returns one, and values of the state: [context node](../blocks/context-node.md);
- a step of attention in which a query is compared with the encoder vectors and a weighted sum of vectors computed from them is returned, which the decision head can then use as its query: [glimpse](../blocks/glimpse.md);
- a recurrent cell, whose hidden state carries information from earlier steps and plays the part of the memory $m_t$: [LSTM](../blocks/lstm.md);
- feed-forward layers, alone or as a [mixture of experts](../blocks/mixture-of-experts.md) (several feed-forward sub-networks whose outputs are combined according to a learned gate);
- a stack of layers, each with attention over the outputs already produced, attention over the encoder vectors, and a feed-forward sub-network.

A decoder may be one step of attention, alone or followed by a feed-forward layer, or a stack of layers, and it may carry a memory $m_t$ from step to step, as a recurrent cell does, or compute $q_t$ from $H$ and $s_t$ alone. The list is not exhaustive; the generated lists below give the blocks that the listed papers use in this role.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-23 by an AI agent. Papers added or changed since: [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md).
<!-- generated:end text-check -->

<!-- generated:begin component-decoder -->
| Paper | Blocks | State carried between steps | Step input / context | Glimpse | Light or heavy | Cached across steps | Source |
|---|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | [`lstm`](../blocks/lstm.md) | LSTM hidden and cell state (128) | Set-encoder representation of the current location, of this step (Sec. 3.2); the released code and the reimplementation use the previous step's | None | Light decoder; the encoder is re-run at every step | Previous step set encoding (as keys) | Secs. 3.1.2, 3.2, 3.3, 4.4 [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | [`context-node`](../blocks/context-node.md), [`glimpse`](../blocks/glimpse.md) | None besides the partial routes | Per agent: projected mean node embedding plus an agent embedding of the last node and the remaining time (Eqs. 15-17) | One masked multi-head attention over the node embeddings, one query per agent | Light | Keys and values of the node embeddings (computed once) | Sec. 4.3 [^TOPFormer_Fuertes_2025] |
<!-- generated:end component-decoder -->

<!-- generated:begin columns-role-decoder -->
| Paper | `layers_per_step` | `reencodes` | `distance_at_decoding` | `candidate_subset` |
|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | 0 | yes | no | no |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | 1 | no | no | no |

- `layers_per_step` (provisional): How many attention layers, stacked one after another, does the query pass through at each step before the layer that gives the scores? Parallel decoders count once.
- `reencodes` (provisional): Are node embeddings computed again, by running the encoder or part of it, after construction starts? Updating the context or query is no.
- `distance_at_decoding` (provisional): Does a value between two nodes (distance, cost, edge embedding) enter the decoder's attention or score? Not counted: feasibility masks, running totals such as distance travelled, use in the encoder only.
- `candidate_subset` (provisional): Are only some of the feasible nodes scored at a step? A bias that removes no node is no.
<!-- generated:end columns-role-decoder -->

<!-- generated:begin used-role-decoder -->
| Paper |
|---|
| [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2) |
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) |
| [`Transformer_Vaswani_2017`](https://arxiv.org/abs/1706.03762v7) |
| [`VRPRL_Nazari_2018`](https://arxiv.org/abs/1802.04240v2) |
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) |
| [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3) |
| [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2) |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) |
| [`HeavyDecoder_Luo_2023`](https://arxiv.org/abs/2310.07985v2) |
| [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3) |
| [`MTL_Liu_2024`](https://arxiv.org/abs/2402.16891v2) |
| [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2) |
| [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1) |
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
<!-- generated:end used-role-decoder -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md).
