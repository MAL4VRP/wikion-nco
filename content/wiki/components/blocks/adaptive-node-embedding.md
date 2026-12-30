---
type: component
title: Adaptive node embedding
description: Makes the vector of a node from its coordinates and from the distances to a sample of other nodes, mixed by a learned gate.
section: components
tags: [components, embedding]
sources:
  - id: RRNCO_Son_2025
    resource: https://arxiv.org/abs/2503.16159v2
    title: "RRNCO: Towards Real-World Routing with Neural Combinatorial Optimization (Son et al.)"
    listed: true
generated: { by: claude-code/claude-opus-5-6, at: 2026-12-30T20:32:28+00:00 }
verified:
  - { by: claude-code/claude-opus-5-6#scientific-validator, at: 2026-12-30T20:37:49+00:00 }
---

# Adaptive node embedding

## What it computes

Adaptive node embedding makes a vector for each node from two kinds of information about where the node is: the distances
between it and some other nodes, and its coordinates. A learned gate sets, for each node and each entry of the vector, how much
each kind counts. The block fills the role [embedding](../roles/embedding.md).

**Distances.** Let $D \in \mathbb{R}^{N \times N}$ be a given matrix for $N$ nodes, whose entry $d_{ij}$ is the distance from node
$i$ to node $j$, positive when $j \neq i$. For each node $i$ the block samples $k$ nodes. Node $j \neq i$ is drawn with probability

$$p_{ij} = \frac{1/d_{ij}}{\sum_{j' \neq i} 1/d_{ij'}},$$

so a near node is more likely to be drawn than a far one. The sampled distances form a vector $s_i \in \mathbb{R}^{k}$, and a
learned [linear projection](linear-projection.md) maps it to $f_i^{\text{dist}} \in \mathbb{R}^{d}$, where $d$ is the length of the
embedding.

**Coordinates.** Another learned linear projection maps $x_i$, the features computed from the coordinates of the
node, to $f_i^{\text{coord}} \in \mathbb{R}^{d}$.

**Gate.** A multilayer perceptron (MLP) reads both vectors and gives one weight per entry:

$$g_i = \sigma\bigl(\mathrm{MLP}([f_i^{\text{coord}} ; f_i^{\text{dist}}])\bigr), \qquad h_i = g_i \odot f_i^{\text{coord}} + (1 - g_i) \odot f_i^{\text{dist}} .$$

Here $[\,\cdot\,;\,\cdot\,]$ joins two vectors, $\odot$ multiplies entry by entry, and $\sigma$ is the logistic function, applied to each
entry. Its values lie between $0$ and $1$, so each entry of $h_i$ lies between the matching entries of the two vectors.

**Row and column embeddings.** The matrix $D$ need not be symmetric: the distance from $i$ to $j$ can differ from the one from $j$
to $i$. For such a matrix the block gives each node two embeddings, a row embedding $h_i^{r}$ and a column embedding $h_i^{c}$.

**Other features.** When a node has other features, such as a demand or a time window, a learned linear layer maps them to a vector
$f_i^{\text{node}}$, which is joined to each embedding and passed through an MLP:

$$\tilde h_i^{r} = \mathrm{MLP}([h_i^{r} ; f_i^{\text{node}}]), \qquad \tilde h_i^{c} = \mathrm{MLP}([h_i^{c} ; f_i^{\text{node}}]) .$$

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-30 by an AI agent.
<!-- generated:end text-check -->

<!-- generated:begin used-block-adaptive-node-embedding -->
| Paper |
|---|
| [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2) |

Listed from 24 papers (2 with a page, 22 without); not a survey.
<!-- generated:end used-block-adaptive-node-embedding -->
