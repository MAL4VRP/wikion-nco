---
type: component
title: Context node
description: A vector recomputed at each step of a sequential decoder from the encoder's output and the partial solution, used as the query against the node embeddings.
section: components
tags: [components, decoder]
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
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-30T02:07:24+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T00:56:21+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:24:26+00:00 }
  - { by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-30T02:14:48+00:00 }
---

# Context node

## What it computes

A sequential decoder builds a solution one decision at a time. The context node is the vector that stands for the current step of that process. It is recomputed at every step from the encoder's output and from what has been built so far, and it serves as the query when the decoder attends to the embeddings of the instance's nodes. Seen as a graph, it is the embedding of an extra node, the context node, joined to every node of the instance. It belongs to the [decoder](../roles/decoder.md) role.

**What goes into it.** The context vector is built by concatenating some of these pieces; which pieces appear depends on the problem and on the decoder.

- A summary of the instance: the mean of the node embeddings, $\bar h = \frac{1}{n}\sum_{i=1}^{n} h_i$, where $h_i \in \mathbb{R}^{d}$ is the embedding of node $i$ and $n$ is the number of nodes.
- Summaries of groups of nodes: several vectors, each built from a weighted sum of the node embeddings with weights computed by attention; the vectors may be updated as nodes are chosen (see [soft clustering](soft-clustering.md)).
- The embedding of the node chosen at the previous step, $h_{\pi_{t-1}}$, where $\pi_s$ is the node chosen at step $s$.
- The embedding of the node chosen at the first step, $h_{\pi_1}$.
- Dynamic features of the state: for a routing problem, for example, the remaining capacity of the vehicle, the current time, the length of the route so far, or whether the route is open.

At the first step no node has been chosen yet. When the decoder is used at that step, the missing embeddings are replaced by learned placeholder vectors, or by the embedding of a fixed node such as the depot; when the first node is fixed without the decoder, no context vector is built at that step.

Forms of the context vector, written for a problem whose solution is a sequence $\pi$ of nodes (first: with the graph summary; second: with dynamic features):

$$
c_t =
\begin{cases}
[\,\bar h;\ h_{\pi_{t-1}};\ h_{\pi_1}\,] & t > 1,\\
[\,\bar h;\ v^{\mathrm{last}};\ v^{\mathrm{first}}\,] & t = 1,
\end{cases}
\qquad\qquad
c_t = W_c\,[\,h_{\pi_{t-1}};\ s_t\,],
$$

where $[\cdot\,;\cdot]$ is concatenation, $v^{\mathrm{last}}, v^{\mathrm{first}} \in \mathbb{R}^{d}$ are learned placeholders, $s_t \in \mathbb{R}^{k}$ holds $k$ dynamic features, and $W_c \in \mathbb{R}^{d \times (d+k)}$ is a learned matrix. In the second form, at $t = 1$ the vector $h_{\pi_{t-1}}$ is replaced by a placeholder vector or by the embedding of a fixed node such as the depot.

**Variants.**

- The graph summary and the first node may be left out, and the dynamic features may be added or left out.
- The concatenation may go through a linear map before use, or it may feed the query projection directly. For a single matrix $W = [\,W_x\ \ W_y\,]$ split to match the parts of the concatenation, $W\,[\,x;\ y\,] = W_x x + W_y y$, so one projection of the concatenation equals the sum of one projection per part.
- A piece may be added to the projected concatenation instead of being part of it, for example the embedding of the first node.
- When several solutions are built in parallel, each has its own context vector.
- When each step decides for an entity other than the last visited node (for example a machine to which a job is assigned), the context may be built from the embedding of that entity.

**From the context to the scores.** The query is a linear map of the context vector, $q_t = W^{Q} c_t$, and each candidate node $j$ has a key $k_j = W^{K} h_j$. With $F_t$ the set of nodes that are feasible at step $t$, $d_k$ the key width (so $q_t, k_j \in \mathbb{R}^{d_k}$), the compatibility of the query with candidate $j$ is

$$
u_{t,j} =
\begin{cases}
\dfrac{q_t^{\top} k_j}{\sqrt{d_k}} & j \in F_t,\\[1ex]
-\infty & j \notin F_t,
\end{cases}
\qquad
p_{t,j} = \frac{e^{u_{t,j}}}{\sum_{l} e^{u_{t,l}}},
$$

where $l$ runs over all candidate nodes and $e^{-\infty} = 0$; the weights $p_{t,j}$ are defined when $F_t$ is not empty. How $F_t$ is determined belongs to the [feasibility](../roles/feasibility.md) role. The weights sum to one over the feasible nodes. They may be applied to values $v_j = W^{V} h_j$ to give a refined context vector, $h'_c = \sum_{j} p_{t,j}\, v_j$ (with several attention heads, each head has its own matrices, and the heads' outputs are concatenated and mapped linearly). The refined vector may be combined with the original context through a skip connection and a feed-forward layer, and it then serves as the query of a final set of scores. See also [glimpse](glimpse.md), [dot-product pointer](dot-product-pointer.md) and [tanh clipping](tanh-clipping.md) for the steps that follow the context vector.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-30 by an AI agent. Papers added or changed since: [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1).
<!-- generated:end text-check -->

<!-- generated:begin used-block-context-node -->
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
<!-- generated:end used-block-context-node -->

<!-- generated:begin columns-block-context-node -->
| Paper | `graph_summary_in_query` | `first_node_in_query` | `skip_or_ff_before_score` | `keys_updated` |
|---|---|---|---|---|
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | yes | no | no | no |

- `graph_summary_in_query` (provisional): Is a pooled summary of all node embeddings (mean, graph embedding) an input of the query?
- `first_node_in_query` (provisional): Is the embedding of the first node or start depot an input of the query? Raw coordinates do not count.
- `skip_or_ff_before_score` (provisional): After the decoder's attention (or after the query is formed, if there is none) and before the score, is there a skip connection or a feed-forward layer, experts included? Not counted: a single linear projection, layers that build the query's inputs.
- `keys_updated` (provisional): Do the keys or values change during construction with per-node state? A mask alone is no, and so are keys recomputed because the encoder runs again.
<!-- generated:end columns-block-context-node -->
