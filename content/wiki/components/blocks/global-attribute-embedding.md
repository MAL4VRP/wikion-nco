---
type: component
title: Global attribute embedding
description: Maps the attributes that belong to a whole instance, rather than to one node, to an embedding vector.
section: components
tags: [components, embedding]
sources:
  - id: RouteFinder_Berto_2025
    resource: https://arxiv.org/abs/2406.15007v4
    title: "RouteFinder: Towards Foundation Models for Vehicle Routing Problems (Berto et al.)"
    listed: true
  - id: VaFM_Gui_2026
    resource: https://arxiv.org/abs/2606.10431v1
    title: "Vision-Assisted Foundation Model for Solving Multi-Task Vehicle Routing Problems (Gui et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T01:00:10+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:01:41+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:24:26+00:00 }
---

# Global attribute embedding

## What it computes

A global attribute is a quantity that belongs to the whole instance and to no single customer. Examples are a flag that says whether routes are open (a route ends at its last customer instead of returning to a depot), a limit on the duration of a route, and a flag for mixed backhaul (customers where goods are delivered and customers where goods are picked up may be mixed along one route, with the capacity respected at every point).

The block collects the global attributes of an instance in a vector $\varphi \in \mathbb{R}^{k}$, where $k$ is the number of attributes, and applies a learned function $f_\theta : \mathbb{R}^{k} \to \mathbb{R}^{d}$, where $d$ is the embedding dimension of the model:

$$h_g = f_\theta(\varphi) \in \mathbb{R}^{d}.$$

The input does not depend on any customer, so in this form the block is applied once to the instance. A node embedding takes the features of one node as input. When $f_\theta$ is a single affine map, $h_g = W\varphi + b$ with $W \in \mathbb{R}^{d \times k}$ and $b \in \mathbb{R}^{d}$ (see [linear projection](linear-projection.md)).

The attributes can also be joined to the features of a depot. If depot $j$ has a feature vector $x_j \in \mathbb{R}^{p}$, for example its location, the block computes

$$h_{g,j} = f_\theta\big([x_j ; \varphi]\big) \in \mathbb{R}^{d}, \qquad f_\theta : \mathbb{R}^{p+k} \to \mathbb{R}^{d},$$

where $[x_j ; \varphi]$ is the concatenation of the two vectors. The block then returns one embedding per depot.

The block fills the role [embedding](../roles/embedding.md).

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin used-block-global-attribute-embedding -->
| Paper |
|---|
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) |
| [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1) |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end used-block-global-attribute-embedding -->
