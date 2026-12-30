---
type: component
title: Neural adaptive bias
description: Computes one learned number for each pair of nodes from values given for the pair, such as distance, angle and travel time, and adds it inside an attention step.
section: components
tags: [components, encoder]
sources:
  - id: RRNCO_Son_2025
    resource: https://arxiv.org/abs/2503.16159v2
    title: "RRNCO: Towards Real-World Routing with Neural Combinatorial Optimization (Son et al.)"
    listed: true
generated: { by: claude-code/claude-opus-5-6, at: 2026-12-30T20:34:25+00:00 }
verified:
  - { by: claude-code/claude-opus-5-6#scientific-validator, at: 2026-12-30T20:37:49+00:00 }
---

# Neural adaptive bias

## What it computes

Neural adaptive bias turns the values given for each ordered pair of nodes, such as the distance from one to the other, into one
learned number per pair. These numbers form a matrix $A$, the bias, which an attention step then uses. The block fills the role
[encoder](../roles/encoder.md).

**Given values.** Let $M^{(1)}, \dots, M^{(F)} \in \mathbb{R}^{N \times N}$ be matrices for the same $N$ nodes. They can hold:

- the distance from node $i$ to node $j$;
- the travel time from $i$ to $j$;
- the angle of the direction from $i$ to $j$, computed from the coordinates $(x_i, y_i)$ of the nodes as
  $\phi_{ij} = \operatorname{arctan2}(y_j - y_i,\; x_j - x_i)$.

**One vector per value.** Each value is mapped to a vector of length $E$, with a learned vector $w_m \in \mathbb{R}^{E}$ and a learned
matrix $W'_m \in \mathbb{R}^{E \times E}$ for each kind of value. With vectors written as rows,

$$e^{(m)}_{ij} = \mathrm{ReLU}\bigl(M^{(m)}_{ij}\, w_m\bigr)\, W'_m .$$

**Gate.** When travel times are given, a softmax over the $F$ matrices gives, for each pair, weights that are positive and
sum to one, and the vectors are averaged with them:

$$\gamma_{ij} = \mathrm{softmax}\!\left(\frac{[e^{(1)}_{ij} ; \dots ; e^{(F)}_{ij}]\, W_G}{\exp(\tau)}\right) \in \mathbb{R}^{F}, \qquad H_{ij} = \sum_{m=1}^{F} \gamma^{(m)}_{ij}\, e^{(m)}_{ij} .$$

Here $[\,\cdot\,;\,\cdot\,]$ joins vectors, $W_G \in \mathbb{R}^{FE \times F}$ is a learned matrix and $\tau$ is a learned number.

**Bias.** A learned vector $w_{\text{out}} \in \mathbb{R}^{E}$ maps the result to one number, $A_{ij} = H_{ij}\, w_{\text{out}}$. In general
$A_{ij}$ and $A_{ji}$ differ, because the values given for a pair can depend on its direction.

**Use in an attention step.** The bias can be used in a step that has no product between queries and keys. Let $q_i$, $k_j$ and $v_j$ be
vectors of the same length, obtained from the current representations of nodes $i$ and $j$ by learned matrices. The output for node $i$
is

$$o_i = \sigma(q_i) \odot \frac{\sum_j \exp(A_{ij} + k_j) \odot v_j}{\sum_j \exp(A_{ij} + k_j)},$$

where $\sigma$ is the logistic function, $\odot$ multiplies entry by entry, and the exponential and the division are also taken entry by
entry, with the number $A_{ij}$ added to every entry of $k_j$. So a larger $A_{ij}$ gives node $j$ more weight in the output for
node $i$, for every entry of the vector.

**Versions of the block.** The travel times can be left out; the vectors that remain are still combined by a gate. The
travel times can also be given as several matrices, one for each of several simulated states of the traffic; these then share the same $w_m$ and $W'_m$, and each has its own weight in the gate.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-30 by an AI agent.
<!-- generated:end text-check -->

<!-- generated:begin used-block-neural-adaptive-bias -->
| Paper |
|---|
| [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2) |

Listed from 24 papers (2 with a page, 22 without); not a survey.
<!-- generated:end used-block-neural-adaptive-bias -->
