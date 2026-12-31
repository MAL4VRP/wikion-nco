---
type: component
title: Encoders
description: The role of the part of a model that turns the initial vectors of the elements of an instance into vectors that can also depend on the other elements.
section: components
tags: [components, encoder]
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
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-18T22:52:31+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T22:09:43+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T22:58:02+00:00 }
---

# Encoders

## Definition

The encoder is the part of a model that takes the initial vector of each element of an instance and returns, for each element, a vector that can also depend on the other elements and on the relations that the instance gives between them. The elements are what the problem chooses among or acts on, for example places, items, jobs or machines. The initial vectors come from the [embedding](embedding.md) role; when a model has no embedding step they are the raw features of the elements, or fixed vectors that do not depend on the instance, with the features then read by each layer; the vectors that the encoder returns are read by the roles after it, the [decoder](decoder.md) and the [decision head](decision-head.md), whichever of them the model has.

Let $x_1,\dots,x_n$ be the initial vectors of the $n \ge 1$ elements, written as the list $X=(x_1,\dots,x_n)$, and let $I$ stand for whatever else a layer reads, for example a matrix of pairwise values, the edges of a graph, the features of the elements, or the output of an earlier application of the encoder. An encoder whose layers each return one vector per element has the form

$$
H^{(0)} = X, \qquad H^{(\ell)} = f_\ell\bigl(H^{(\ell-1)}; I\bigr), \quad \ell = 1,\dots,L,
$$

and returns $H = H^{(L)} = (h_1,\dots,h_n)$, where $h_i$ is the vector of element $i$ and each layer $f_\ell$ may use the vectors of all elements, or only those of related elements, to compute the vector of one element. Some encoders also return one vector for the whole instance, obtained for example as the mean of the element vectors:

$$
\bar h = \frac{1}{n}\sum_{i=1}^{n} h_i .
$$

The layers that fill this role belong to different families, and a model may combine several of them:

- attention layers, in which the new vector of an element is a weighted sum of vectors computed from the elements, with weights from a normalisation of scores, either a softmax or the [Sinkhorn normalization](../blocks/sinkhorn-normalization.md), which takes the exponential of the scores and then repeatedly divides the columns and the rows of the resulting matrix by their sums, in turn: [self-attention](../blocks/self-attention.md), [mixed-score attention](../blocks/mixed-score-attention.md), [recurrent-key attention](../blocks/recurrent-key-attention.md), and the [lookahead graph mask](../blocks/lookahead-graph-mask.md), a restriction of which elements an element may attend to;
- recurrent layers, which read the elements as a sequence: [LSTM](../blocks/lstm.md);
- message-passing layers over a graph, in which the vector of an element is updated from the vectors of its neighbours;
- the normalisation and feed-forward layers used alongside them: [RMS norm](../blocks/rms-norm.md), [SwiGLU](../blocks/swiglu.md), [mixture of experts](../blocks/mixture-of-experts.md) (several feed-forward sub-networks whose outputs are combined according to a learned gate).

An encoder may be applied once to an instance, or applied again as a solution is built, with the state of the partial solution among its inputs. A recurrent layer reads the elements in a given order, so its output can depend on that order; a stack of self-attention layers with no mask and no positional input is permutation-equivariant: permuting the input vectors permutes the output vectors in the same way. The list is not exhaustive; the generated lists below give the blocks that the listed papers use in this role.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-18 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3), [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3), [`L2D_Zhang_2020`](https://arxiv.org/abs/2010.12367v1), [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1), [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2), [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2), [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1), [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3), [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md), [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md), [`Transformer_Vaswani_2017`](https://arxiv.org/abs/1706.03762v7), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin component-encoder -->
| Paper | Blocks | Type | Depth / width | Normalization, residuals | Order-dependent? | Graph embedding | Source |
|---|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | [`self-attention`](../blocks/self-attention.md), [`recurrent-key-attention`](../blocks/recurrent-key-attention.md), [`lookahead-graph-mask`](../blocks/lookahead-graph-mask.md) | Transformer with recurrent keys and lookahead graph mask, re-run at every step | 2 layers, 8 heads, ff 256, $d=128$ | Skip connections and layer normalization | No (set encoder) | — | Secs. 3.1–3.1.3, 4.4 [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | [`self-attention`](../blocks/self-attention.md) | Multi-head self-attention (Transformer-like) | $N = 3$ blocks, $\lambda = 128$, $M$ heads (8 in the code) | Batch normalization with residuals (Eq. 13); the code has a feed-forward sub-layer of 512 | No | Mean of the node embeddings, projected in the decoder (Eq. 15) | Secs. 4.2, 5.1 [^TOPFormer_Fuertes_2025] |
<!-- generated:end component-encoder -->

<!-- generated:begin used-role-encoder -->
| Paper |
|---|
| [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2) |
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) |
| [`S2VDQN_Dai_2017`](https://arxiv.org/abs/1704.01665v4) |
| [`Transformer_Vaswani_2017`](https://arxiv.org/abs/1706.03762v7) |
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
<!-- generated:end used-role-encoder -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md).
