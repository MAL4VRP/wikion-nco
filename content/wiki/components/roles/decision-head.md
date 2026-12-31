---
type: component
title: Decision heads
description: The role of the part of a model that produces, from what the decoder or the encoder returns, the scores or values from which choices are made.
section: components
tags: [components, decision-head]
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
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-23T11:12:11+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:46:46+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T22:58:02+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T19:08:10+00:00 }
  - { by: claude-code/claude-opus-5-5#scientific-validator, at: 2026-12-23T11:21:52+00:00 }
---

# Decision heads

## Definition

The decision head is the part of a model that produces the numbers from which choices are made. In a model that builds a solution one decision at a time, these are the numbers from which the choice at step $t$ is made, for example the place to visit next or the item to take. A model may instead give the numbers for all its candidates together, rather than one choice at a time, for example one for each edge of a graph, and a procedure outside the network can then build a solution from them. The head reads the output of the [decoder](decoder.md), when the model has one, and the vectors that the [encoder](encoder.md) returns for the candidates, when the candidates are elements of the instance. In the step-by-step case, the [feasibility](feasibility.md) role says which candidates are allowed at the step. The role is identified by its place after the decoder, or after the encoder when the model has no decoder, and by what it returns: the numbers from which a choice is made.

Let $H=(h_1,\dots,h_n)$, with $n \ge 1$, be the vectors that the encoder returns, one for each element of the instance, and let $q_t$ be the output of the decoder at step $t$, a vector or a list of vectors; a model with no decoder has no $q_t$, and the head then reads $H$, possibly with the vector for the whole instance that the encoder returns. In the form where the candidates are the elements of the instance, the head returns a score for each of them:

$$
u_{t,i} = f\bigl(q_t, h_i, e_{t,i}\bigr), \qquad i = 1,\dots,n,
$$

where $f$ is a learned function and $e_{t,i}$ stands for whatever else the head reads about candidate $i$ at step $t$, for example a value of the instance that relates $i$ to the element chosen last, such as a distance; $e_{t,i}$ is empty when the head reads nothing else. Let $F_t \subseteq \{1,\dots,n\}$ be the set of candidates that the feasibility role allows at step $t$, assumed not empty. The probability of choosing candidate $i$ is the softmax of the scores over the allowed candidates:

$$
p_t(i) =
\begin{cases}
\dfrac{\exp(u_{t,i})}{\sum_{j \in F_t} \exp(u_{t,j})}, & i \in F_t,\\[2ex]
0, & i \notin F_t.
\end{cases}
$$

This is the same as setting $u_{t,i}$ to $-\infty$ for every $i \notin F_t$ and then applying an ordinary softmax, with $\exp(-\infty)=0$. A candidate is then chosen from $p_t$, for example one of highest probability, or one drawn at random according to $p_t$.

A head that scores all its candidates together has no index of a step of construction. For candidates that are pairs of elements, for example the edges of a graph, it can return for each pair a score $u_{ij} = f(h_i, h_j, e_{ij})$, where $e_{ij}$ stands for whatever else the head reads about the pair, and, if each pair is judged on its own, the probability $\sigma(u_{ij}) = 1/(1+\exp(-u_{ij}))$ that the pair belongs to a solution. These probabilities, one for each pair, are often called a heatmap.

The heads that fill this role are built from different families of blocks, and a model may combine several of them:

- a pointer, which scores a candidate by comparing a vector computed from $q_t$ with the vector $h_i$ of the candidate, so that the output refers to an element of the input: the [dot-product pointer](../blocks/dot-product-pointer.md), where $u_{t,i}$ is the dot product of a vector computed from $q_t$ with a vector computed from $h_i$, possibly divided by a constant, and the [additive pointer](../blocks/additive-pointer.md), where, for a vector $q_t$, $u_{t,i} = w^\top \tanh(W_1 h_i + W_2 q_t)$ with a learned vector $w$ and learned matrices $W_1$ and $W_2$;
- a transformation of the scores before the softmax: [tanh clipping](../blocks/tanh-clipping.md) replaces a score $u$ by $C\tanh(u)$ with a constant $C > 0$;
- a term added to the score and computed from values of the instance, such as a function of the distance from the element chosen last to the candidate, or the output of a feed-forward network applied to a vector of such values;
- a feed-forward network applied to the vector of the candidate joined with a vector for the whole instance or for the current state, which returns the score of the candidate;
- a [linear projection](../blocks/linear-projection.md) of a vector to scores, for example one score for each symbol of a vocabulary of output symbols, followed by a softmax over the vocabulary;
- a value for each candidate, read as an estimate of the value of choosing it and not as a score that enters a softmax, from which the choice is made, for example by taking the highest.

The options need not be the elements of the instance: they may be the pairs of an agent and a task, in which case the softmax runs over the allowed pairs. A head may return probabilities, from which a candidate is chosen by taking the most probable one or by drawing one at random, or a value for each candidate, from which the choice is made by taking the highest. The list is not exhaustive; the generated lists below give the blocks that the listed papers use in this role.

When several agents each choose a candidate at the same step, the decoder may return one vector $q^a_t$ for each agent $a$, and the head then gives each agent its own scores $u^a_{t,i} = f(q^a_t, h_i, e^a_{t,i})$, its own allowed set $F^a_t$, assumed not empty, and its own softmax. The agents may then choose one after another: the place that an agent takes is removed from the allowed sets of the agents that choose after it at the same step, whose probabilities are computed again over what is left.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-23 by an AI agent. Papers added or changed since: [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md).
<!-- generated:end text-check -->

<!-- generated:begin component-decision-head -->
| Paper | Blocks | Score function | Clipping / temperature | Masking applied | Output | Source |
|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | [`additive-pointer`](../blocks/additive-pointer.md), [`tanh-clipping`](../blocks/tanh-clipping.md) | Additive: $w^\top\tanh(W_1h^e_j+W_2h^d)$ | $C\tanh(u)$ with $C=10$ | Non-admissible locations set to $-\infty$ | Softmax | Sec. 3.3, Eqs. 3.7–3.9; $C=10$ in Sec. 4.4 [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | [`dot-product-pointer`](../blocks/dot-product-pointer.md), [`tanh-clipping`](../blocks/tanh-clipping.md) | Scaled dot product of the glimpse output with the node keys (Eq. 19) | $C\tanh$ with $C = 10$ | Yes, per agent (Eq. 18) and for places taken by earlier agents at the same step (Sec. 4.4) | One softmax over places per agent | Secs. 4.3-4.4 [^TOPFormer_Fuertes_2025] |
<!-- generated:end component-decision-head -->

<!-- generated:begin used-role-decision-head -->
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
<!-- generated:end used-role-decision-head -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md).
