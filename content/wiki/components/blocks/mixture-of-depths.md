---
type: component
title: Mixture of depths
description: "What a mixture-of-depths layer computes: a router scores the input vectors, a layer is applied to the highest-scoring ones, and the others pass unchanged."
section: components
tags: [components, decoder]
sources:
  - id: SHIELD_Goh_2025
    resource: https://arxiv.org/abs/2506.08424v2
    title: "SHIELD: Multi-task Multi-distribution Vehicle Routing Solver with Sparsity and Hierarchy (Goh et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-30T02:07:24+00:00 }
verified:
  - { by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-30T02:14:48+00:00 }
---

# Mixture of depths

## What it computes

A mixture-of-depths layer applies a network layer to some of its input vectors and lets the others pass unchanged. A
learned router decides which vectors are processed. When several such layers are stacked, the number of layers that
process a vector can differ from vector to vector.

**Router.** Let $x_1, \dots, x_n \in \mathbb{R}^{d}$ be the inputs of the layer. The router is a learned vector
$w \in \mathbb{R}^{d}$ that gives each input a score,

$$r_i = w^{\top} x_i .$$

Let $k$, with $1 \le k \le n$, be the number of inputs that the layer may process, for example a fixed fraction of $n$. The
selected set $S \subseteq \{1, \dots, n\}$ holds the $k$ inputs with the highest scores (ties broken by a fixed rule).

**Layer.** Let $X_S$ be the list of the selected inputs and $f$ the layer, for example an attention layer with a
feed-forward sublayer. Write $f_i(X_S)$ for the output of $f$ at input $i \in S$. The mixture-of-depths layer returns

$$
y_i =
\begin{cases}
r_i\, f_i(X_S) + x_i & i \in S,\\
x_i & i \notin S.
\end{cases}
$$

An input that is not selected goes around the layer through the residual connection. The selection itself is a discrete
step, but the score $r_i$ multiplies the output of the layer, so for a selected input the output $y_i$ is differentiable
with respect to $w$ as long as the selected set does not change.

**In a decoder.** In the [decoder](../roles/decoder.md) role the inputs can be the query vectors, one for each solution under
construction (see [context node](context-node.md)). The layer then also reads the embeddings of all the nodes: it has an attention step whose keys and values come from them, with a mask for the nodes that may not be chosen, as in a [glimpse](glimpse.md).
The router selects queries and not nodes: a selected query still attends to every node that the mask leaves. With $n$
queries and $m$ nodes, one head of the attention computes $k\,m$ scores in place of $n\,m$.

**Stack.** With $L$ layers, each with a selected set of its own, the number of layers that process an input lies between $0$ and $L$. If every layer selects $k$ of the $n$ inputs, the mean number of layers per input is $L k / n$.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-30 by an AI agent.
<!-- generated:end text-check -->

<!-- generated:begin used-block-mixture-of-depths -->
| Paper |
|---|
| [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2) |

Listed from 25 papers (2 with a page, 23 without); not a survey.
<!-- generated:end used-block-mixture-of-depths -->
