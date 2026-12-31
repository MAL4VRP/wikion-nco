---
type: component
title: Dot product pointer
description: A scaled dot product between a query vector and a key for each candidate, masked and normalized into a probability distribution over the candidates.
section: components
tags: [components, decision-head]
sources:
  - id: TOPFormer_Fuertes_2025
    resource: ../../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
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
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-12T22:20:05+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T00:54:57+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:24:26+00:00 }
---

# Dot product pointer

## What it computes

A dot product pointer turns one query vector and one embedding per candidate into a probability distribution over the
candidates. Each candidate is scored by the inner product of the query with a key computed from the candidate's embedding.
The distribution is over the elements of the input (for example the nodes of an instance). The block fills the
decision-head role ([Decision head](../roles/decision-head.md)).

**Setting.** At a decoding step $t$, the encoder has given every candidate $j$ an embedding $h_j \in \mathbb{R}^{d_h}$. The
decoder has given a query $q_t \in \mathbb{R}^{d_k}$, computed from a context vector (see [Context node](context-node.md))
or from the result of an earlier attention step (see [Glimpse](glimpse.md)). Let $F_t$ be the set of candidates that are
feasible at step $t$, as decided by the feasibility rules of the problem (role [Feasibility](../roles/feasibility.md));
the block needs $F_t$ to be non-empty.

**Score.** The key of candidate $j$ is a linear projection of its embedding (the
identity map is allowed; see [Linear projection](linear-projection.md)), and the score is the scaled inner product:

$$
k_j = W^{K} h_j, \qquad s_j = \frac{q_t^{\top} k_j}{\sqrt{d_k}},
$$

where $W^{K} \in \mathbb{R}^{d_k \times d_h}$ is a matrix (learned, or the identity when the key is the embedding itself, with $d_k = d_h$), and a single head is used: the same query $q_t$ for every candidate and one key vector $k_j$ per candidate.

**Mask and normalization.** Infeasible candidates get the score $-\infty$, and a softmax turns the scores into
probabilities:

$$
u_j =
\begin{cases}
s_j & j \in F_t,\\
-\infty & j \notin F_t,
\end{cases}
\qquad
p_j = \frac{\exp(u_j)}{\sum_{i} \exp(u_i)}.
$$

Since $\exp(-\infty) = 0$, this gives $p_j = 0$ for $j \notin F_t$ and
$p_j = \exp(s_j) / \sum_{i \in F_t} \exp(s_i)$ for $j \in F_t$, so $p$ is a probability distribution on $F_t$. The next
candidate is then chosen from $p$.

**Bounded scores.** The scores can be passed through a bounded function before the mask is applied, with a constant
$C > 0$: $u_j = C \tanh(s_j)$ for $j \in F_t$, and $u_j = -\infty$ otherwise. This step is the block
[Tanh clipping](tanh-clipping.md); the probabilities are then computed from $u$ as above.

See also [Additive pointer](additive-pointer.md).

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3), [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3), [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2), [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2), [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin used-block-dot-product-pointer -->
| Paper |
|---|
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) |
| [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3) |
| [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2) |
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
<!-- generated:end used-block-dot-product-pointer -->
