---
type: component
title: Feasibility handling
description: The part of a neural solver that restricts the choices made in building a solution to those that respect the constraints of the problem.
section: components
tags: [components, feasibility]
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
  - id: S2VDQN_Dai_2017
    resource: https://arxiv.org/abs/1704.01665v4
    title: "Learning Combinatorial Optimization Algorithms over Graphs (Dai, Khalil et al.)"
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
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T19:06:18+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T00:55:20+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T22:58:02+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T19:07:37+00:00 }
---

# Feasibility handling

## Definition

A solution of a combinatorial optimization problem is feasible when it satisfies every constraint of the problem. A model that
builds a solution through a sequence of choices (the next place to visit, the next operation to schedule, the next item to add)
can take a choice that breaks a constraint. Feasibility handling is the part of a solver that decides which choices are
allowed; a choice that is not allowed is not taken. In a model that builds a solution one decision at a time, it does so at each
step. In a model that gives the numbers for all its candidates together, a restriction may instead be applied only
by the procedure that then builds a solution from them; such a restriction belongs to that procedure and not to this role.

Notation for step $t$: $C_t$ is the set of candidate choices, $u_{t,i} \in \mathbb{R}$ is the score that the
[decision head](decision-head.md) gives to the choice $i \in C_t$ (a logit or a value), and $F_t \subseteq C_t$ is the set of
allowed choices. The expressions below assume $F_t \neq \emptyset$; with $F_t = \emptyset$ there is nothing to choose and they are
undefined. Models differ in how $F_t$ is obtained and represented.

- **Mask.** The list of candidates stays the same and each entry is marked allowed or not allowed, from the instance and the
  partial solution built so far. Examples of choices marked not allowed: a place already visited, a place whose demand exceeds
  the load still available, a place whose time window can no longer be met, a place that would take the route past a length
  limit. For a model that samples from the softmax of its scores, the probability of the choices after masking is

  $$
  p_t(i) =
  \begin{cases}
  \dfrac{\exp(u_{t,i})}{\sum_{j \in F_t} \exp(u_{t,j})} & i \in F_t, \\
  0 & i \in C_t \setminus F_t.
  \end{cases}
  $$

  This is the softmax of the scores after the score of every choice outside $F_t$ is replaced by $-\infty$, with
  $\exp(-\infty) = 0$. A model that takes the highest-scoring allowed choice instead of sampling takes
  $\arg\max_{i \in F_t} u_{t,i}$.

- **Action set.** The environment gives $F_t$ itself: the list of actions available in the current state is built from the
  state, and only those actions are scored. The candidate set is then $C_t = F_t$, and the expression above applies with no
  entry masked. Example: in a job shop, where the operations of a job must run in a fixed order and each operation has its
  machine given, the action set holds the first not yet scheduled operation of each job that still has one.

- **Attribute composition.** The constraints of a problem are split into attributes, each with its own state and its own set of
  disallowed choices, and the allowed set of a problem is built from the attributes it has. Let $A$ be the set of attributes of
  the instance, $V_t \subseteq C_t$ the choices already taken that may not be taken again, and $B_t^a \subseteq C_t$ the choices
  that attribute $a$ disallows at step $t$ ($B_t^a = \emptyset$ when it disallows none). Then

  $$
  F_t = C_t \setminus \Bigl( V_t \cup \bigcup_{a \in A} B_t^a \Bigr).
  $$

**What the rule reads.** The set $F_t$ depends on the constraints of the problem and on the state kept for them: the places
visited, the load left, the current time, the length of the route so far. A model that covers several problems must keep the
state that each of their constraints reads.

**How far ahead a test looks.** A rule that tests only whether a choice violates a constraint at the current step can leave a
partial solution that no allowed choice extends, so that a later $F_t$ is empty. With time windows, a place that can be reached
in time now may become unreachable once another place is visited first. A rule can add a test of a consequence of the choice,
for example, in a routing problem with a depot and time windows, whether the vehicle can still return to the depot in time.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3), [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3), [`L2D_Zhang_2020`](https://arxiv.org/abs/2010.12367v1), [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1), [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2), [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2), [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1), [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md), [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin component-feasibility -->
| Paper | Blocks | Problem | Mask rules | Paper vs. code | Source |
|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | `mask` | OPTW | Arrive and wait by closing time; enough time to visit and reach the end node by $T_{end}$; no revisits (Eqs. 2.1–2.2). Attention uses a one-step lookahead graph (Sec. 3.1.3) | Code builds the graph differently and adds self-loops (paper page, differences 11–13) | Secs. 2, 3.1.3 [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | `mask` | TOP | Visited places; places from which the end depot cannot be reached within $T$; start depot never chosen; a place taken by an agent is blocked for the agents choosing after it at the same step | Code matches; the end depot is always allowed | Eq. 18, Sec. 4.4 [^TOPFormer_Fuertes_2025] |
<!-- generated:end component-feasibility -->

<!-- generated:begin used-role-feasibility -->
| Paper |
|---|
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) |
| [`S2VDQN_Dai_2017`](https://arxiv.org/abs/1704.01665v4) |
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
<!-- generated:end used-role-feasibility -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md).
