---
type: component
title: SwiGLU
description: A gated feed-forward layer in which a Swish-activated linear map of the input is multiplied entry by entry with another linear map of the input.
section: components
tags: [components, encoder]
sources:
  - id: LRM_Li_2025
    resource: https://arxiv.org/abs/2507.03300v1
    title: "LRM-1B: Towards Large Routing Model (Li et al.)"
    listed: true
  - id: RouteFinder_Berto_2025
    resource: https://arxiv.org/abs/2406.15007v4
    title: "RouteFinder: Towards Foundation Models for Vehicle Routing Problems (Berto et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:20:17+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# SwiGLU

## What it computes

SwiGLU is a gated linear unit whose activation function is Swish. Its input is a vector $x \in \mathbb{R}^{d}$, for example the embedding of one node. Matrices $W_1, W_2 \in \mathbb{R}^{m \times d}$ map $x$ to a hidden width $m$. The result of $W_1$ passes through the activation, and the resulting vectors are multiplied entry by entry:

$$
\mathrm{SwiGLU}(x) = \mathrm{Swish}(W_1 x) \odot (W_2 x), \qquad \mathrm{Swish}(z) = z\,\sigma(z), \qquad \sigma(z) = \frac{1}{1 + e^{-z}}.
$$

Here $\odot$ is the entrywise product and Swish acts on each entry. The function $z\,\sigma(z)$ is also called SiLU. Other activations in place of Swish give other gated linear units. Bias terms, if the linear maps carry any, are left out of the formulas.

As a feed-forward layer, a further matrix $W_3 \in \mathbb{R}^{d \times m}$ maps the product back to the input width:

$$
\mathrm{FFN}(x) = W_3\bigl(\mathrm{Swish}(W_1 x) \odot (W_2 x)\bigr).
$$

A layer may omit $W_3$ and return the product itself, whose width is $m$; a residual sum with the input then needs $m = d$. The plain feed-forward layer that this form can replace applies one linear map, an activation $\phi$ and a further linear map in sequence, $x \mapsto W' \phi(W'' x)$.

The layer acts on each node embedding separately and with the same weights, so it exchanges no information between nodes; that exchange is done by the attention sublayer. In an attention-based encoder layer it takes the place of the position-wise feed-forward sublayer that follows [self-attention](self-attention.md). Each sublayer can be wrapped in a residual connection and a normalization such as [RMS norm](rms-norm.md), placed before or after the sublayer. The wiki lists the block under the [encoder](../roles/encoder.md) role.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4).
<!-- generated:end text-check -->

<!-- generated:begin used-block-swiglu -->
| Paper |
|---|
| [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1) |
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end used-block-swiglu -->
