---
type: component
title: Self attention
description: Attention in which the queries, keys and values are all computed from one and the same set of input vectors.
section: components
tags: [components, encoder]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
  - id: Transformer_Vaswani_2017
    resource: https://arxiv.org/abs/1706.03762v7
    title: "Attention Is All You Need (Vaswani et al.)"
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
  - id: PO_Pan_2025
    resource: https://arxiv.org/abs/2505.08735v1
    title: "Preference Optimization for Combinatorial Optimization Problems (Pan et al.)"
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
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-18T23:26:50+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:46:37+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:22:51+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:27:49+00:00 }
---

# Self attention

## What it computes

Self-attention takes $n \ge 1$ vectors $x_1, \dots, x_n \in \mathbb{R}^{d}$, stacked as the rows of a matrix
$X \in \mathbb{R}^{n \times d}$, and returns $n$ vectors. Each output vector is a weighted sum of vectors computed from
the inputs. It is called self-attention because the queries, the keys and the values are all computed from the same $X$.
The block can fill the [encoder](../roles/encoder.md) role or the [decoder](../roles/decoder.md) role.

**One head.** With learned matrices $W^Q, W^K \in \mathbb{R}^{d \times d_k}$ and $W^V \in \mathbb{R}^{d \times d_v}$,

$$Q = XW^Q, \qquad K = XW^K, \qquad V = XW^V,$$

$$S = \frac{QK^\top}{\sqrt{d_k}}, \qquad A = \operatorname{softmax}(S), \qquad Z = AV,$$

where the softmax is taken along each row, $A_{ij} = \exp(S_{ij}) / \sum_{l} \exp(S_{il})$. So $S_{ij}$ is the scaled dot product
of the query $q_i$ with the key $k_j$, every $A_{ij}$ is positive, each row of $A$ sums to one, and the $i$-th output is
$z_i = \sum_j A_{ij} v_j$. The matrices have the shapes $Q, K \in \mathbb{R}^{n \times d_k}$, $V \in \mathbb{R}^{n \times d_v}$,
$S, A \in \mathbb{R}^{n \times n}$ and $Z \in \mathbb{R}^{n \times d_v}$.

**Several heads.** With $h$ heads, head $t$ has its own matrices $W^Q_t, W^K_t \in \mathbb{R}^{d \times d_k}$ and
$W^V_t \in \mathbb{R}^{d \times d_v}$ and gives an output $Z_t$ by the formulas above. The heads are concatenated along the
columns and multiplied by a learned matrix $W^O \in \mathbb{R}^{h d_v \times d}$:

$$\operatorname{MHA}(X) = [\, Z_1 \;\; Z_2 \;\; \cdots \;\; Z_h \,]\, W^O \in \mathbb{R}^{n \times d}.$$

The output has as many rows and as many columns as the input, so the operation can be applied again to its own output.

**Mask.** A mask $M \in \{0, 1\}^{n \times n}$ with at least one entry equal to one in every row (otherwise the denominator of
that row is zero) keeps only the pairs $(i, j)$ with $M_{ij} = 1$:

$$A_{ij} = \frac{M_{ij} \exp(S_{ij})}{\sum_{l} M_{il} \exp(S_{il})}.$$

The weights of row $i$ are then spread over the allowed positions only, and $A_{ij} = 0$ where $M_{ij} = 0$.

**Order of the rows.** Take the form above with no mask and nothing added to the scores, and let $P$ be a permutation
matrix. If the input is $PX$ instead of $X$, each of $Q, K, V$ is multiplied by $P$ on the left, $S$ becomes $P S P^\top$, the row-wise softmax of
$P S P^\top$ is $P A P^\top$, and so $Z$ becomes $P A P^\top P V = P Z$. The same holds for every head and after the
multiplication by $W^O$. So permuting the input rows permutes the output rows in the same way: the operation by itself
carries no information about the order of the rows. With a mask, the same holds if the mask is permuted as
$P M P^\top$.

**Cross-attention and variants.** If the queries are computed from one set of vectors and the keys and values from another,
the formulas keep their form (with $S$ and $A$ of shape $m \times n$ when there are $m$ query vectors), but the operation is
not self-attention. Residual connections, a normalization (for example
[RMS norm](rms-norm.md)) and feed-forward layers are further computations; they are not part of the operation defined here.
The score of a pair may also be combined with a value that the instance itself gives for that pair, for example an entry
of a matrix of distances; [mixed-score attention](mixed-score-attention.md) is a block of this kind.

In a model that builds a solution one element at a time and runs its encoder again at every step, the keys may be computed from the encoder's output at the previous step ([recurrent-key attention](recurrent-key-attention.md)), and the mask may be built from the partial solution, for example from whether two elements can still be visited one after the other ([lookahead graph mask](lookahead-graph-mask.md)).

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-18 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3), [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3), [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1), [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2), [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md), [`Transformer_Vaswani_2017`](https://arxiv.org/abs/1706.03762v7), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin used-block-self-attention -->
| Paper |
|---|
| [`Transformer_Vaswani_2017`](https://arxiv.org/abs/1706.03762v7) |
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) |
| [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3) |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) |
| [`HeavyDecoder_Luo_2023`](https://arxiv.org/abs/2310.07985v2) |
| [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3) |
| [`MTL_Liu_2024`](https://arxiv.org/abs/2402.16891v2) |
| [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2) |
| [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1) |
| [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1) |
| [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1) |
| [`ReLD_Huang_2025`](https://arxiv.org/abs/2503.00753v1) |
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) |
| [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2) |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) |
| [`EdgeAware_Liang_2026`](https://arxiv.org/abs/2606.02136v1) |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) |
| [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1) |

Listed from 25 papers (2 with a page, 23 without); not a survey.
<!-- generated:end used-block-self-attention -->
