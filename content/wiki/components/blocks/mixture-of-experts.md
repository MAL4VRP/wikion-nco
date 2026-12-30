---
type: component
title: Mixture of experts
description: What a mixture-of-experts layer computes, with its gate, the ways inputs are routed to experts, and some variants of the gate.
section: components
tags: [components, decoder, encoder]
sources:
  - id: MVMoE_Zhou_2024
    resource: https://arxiv.org/abs/2405.01029v2
    title: "MVMoE: Multi-Task Vehicle Routing Solver with Mixture-of-Experts (Zhou et al.)"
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
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T01:12:29+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:12:46+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:24:26+00:00 }
---

# Mixture of experts

## What it computes

A mixture-of-experts layer replaces one layer of a network by a set of experts and a gate. The experts $E_1, \dots, E_m$ are separate functions with their own trainable parameters, each a linear layer or a feed-forward network, and all of them map an input $x \in \mathbb{R}^d$ (written as a row vector) into the same output space. The gate $G$ is a trainable function that maps $x$ to a weight for each expert, $G(x) \in \mathbb{R}^m$. The layer returns the weighted sum of the expert outputs:

$$\mathrm{MoE}(x) = \sum_{j=1}^{m} G(x)_j \, E_j(x).$$

Which layer is replaced is a choice of the model. In an [encoder](../roles/encoder.md) it can be the feed-forward sublayer that follows the [self-attention](self-attention.md) sublayer of an encoder layer; in a [decoder](../roles/decoder.md) it can be a linear layer.

**Gate.** With a trainable matrix $W_G \in \mathbb{R}^{d \times m}$, the gate $G(x) = \mathrm{softmax}(x W_G)$ gives every expert a positive weight. A sparse gate keeps only the $K$ largest scores, with $1 \le K \le m$:

$$G(x) = \mathrm{softmax}\big(\mathrm{TopK}(x W_G, K)\big),$$

where $\mathrm{TopK}(h, K)$ keeps the $K$ largest entries of $h$ (ties broken by a fixed rule) and sets the other entries to $-\infty$. Exactly $K$ weights are then positive and they sum to one; the other weights are zero, and the experts they belong to add nothing to the sum.

**Routing a batch.** Gates are applied to a batch of inputs $X \in \mathbb{R}^{I \times d}$ with one row per input, which gives a score matrix $H = X W_G \in \mathbb{R}^{I \times m}$. Rules that select experts from $H$ include the following.

- Input-choice: each input (a row of $H$) selects its $K$ highest-scoring experts, as in the sparse gate above. Unless $K = m$, nothing in this rule fixes how many inputs each expert receives.
- Expert-choice: each expert (a column of $H$) selects a fixed number $c$ of inputs, with $1 \le c \le I$, those with its highest scores (ties broken by a fixed rule). Every expert then receives $c$ inputs, and an input may be selected by several experts or by none; an input selected by none gets no contribution from the experts of this layer.

For node-level gating, whichever rule is used, the weights of the whole batch form a matrix $G(X) \in \mathbb{R}^{I \times m}$ whose entry $(i, j)$ is zero when expert $j$ is not selected for input $i$, and row $i$ of the output is $\sum_{j=1}^{m} G(X)_{ij} \, E_j(x_i)$, with $x_i$ row $i$ of $X$.

**What counts as an input.** The rows of $X$ can be the vectors of single nodes (node-level gating); or the gate sees one vector per instance, obtained by pooling the node vectors of that instance, and every node vector of that instance is sent to the experts selected for it (instance-level gating); or the gate can decide once for a whole batch of instances of one problem type, and every input of the batch goes to the same experts (problem-level gating).

**Load-balancing term.** A term $L_b$ that depends on how the inputs are spread over the experts can be added to the training loss, $L = L_a + \alpha L_b$, where $L_a$ is the loss the model is trained with when the term is left out and $\alpha \ge 0$ is a weight. One kind of $L_b$ penalises an uneven spread of the inputs over the experts.

**Hierarchical gate.** A variant puts a first gate $G_1$ before the experts and adds an ordinary layer $D$ (for example a linear layer) with the same input and output spaces as the experts. The first gate looks at the mean $\bar{x}$ of the rows of $X$ and gives $G_1(X) = \mathrm{softmax}(\bar{x} W_{G_1}) \in \mathbb{R}^2$, with $W_{G_1} \in \mathbb{R}^{d \times 2}$; according to these two values the whole batch is sent either to the experts or to $D$. Write $g_0, g_1$ for the first and second entry of $G_1(X)$. Row $i$ of the output is

$$g_0 \sum_{j=1}^{m} G_2(X)_{ij} \, E_j(x_i) \quad \text{if the batch goes to the experts,} \qquad g_1 \, D(x_i) \quad \text{if it goes to } D,$$

where $G_2(X) \in \mathbb{R}^{I \times m}$ holds the weights of a second gate, of the kind above, that routes the rows among the experts.

**Soft assignment.** A soft variant makes no hard choice of experts for inputs. Each expert is given slots; the input of a slot is a weighted average of all the inputs.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin used-block-mixture-of-experts -->
| Paper |
|---|
| [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2) |
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) |
| [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2) |
| [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1) |

Listed from 24 papers (2 with a page, 22 without); not a survey.
<!-- generated:end used-block-mixture-of-experts -->
