---
type: component
title: Additive pointer
description: A block that scores each element of an input against a query by a learned weighted sum of tanh of the summed projections of the element and of the query, and turns the scores into the probabilities of choosing the elements.
section: components
tags: [components, decision-head]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: PtrNet_Vinyals_2015
    resource: https://arxiv.org/abs/1506.03134v2
    title: "Pointer Networks (Vinyals et al.)"
    listed: true
  - id: PtrNetRL_Bello_2017
    resource: https://arxiv.org/abs/1611.09940v3
    title: "Neural Combinatorial Optimization with Reinforcement Learning (Bello et al.)"
    listed: true
  - id: VRPRL_Nazari_2018
    resource: https://arxiv.org/abs/1802.04240v2
    title: "Reinforcement Learning for Solving the Vehicle Routing Problem (Nazari et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-18T23:21:09+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:46:54+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:22:51+00:00 }
---

# Additive pointer

## What it computes

The additive pointer fills the [decision-head](../roles/decision-head.md) role. It takes a query vector $q$, which the [decoder](../roles/decoder.md) returns at the current step, and a vector $h_j$ for each element $j$ of the input, for $j = 1,\dots,n$ with $n \ge 1$, which the [encoder](../roles/encoder.md) returns or, in a model with no encoder, the [embedding](../roles/embedding.md) returns. It returns a score for each element and, from the scores, a probability of choosing each element. Its output is therefore a probability distribution over the elements of the input, from which one element is chosen.

Its parameters are a vector $w \in \mathbb{R}^{m}$ and matrices $W_1 \in \mathbb{R}^{m \times d_h}$ and $W_2 \in \mathbb{R}^{m \times d_q}$, where $d_h$ is the length of each $h_j$, $d_q$ the length of $q$ and $m$ the length of the vector inside the $\tanh$. The score of element $j$ is

$$
u_j = w^\top \tanh\bigl(W_1 h_j + W_2 q\bigr), \qquad j = 1,\dots,n,
$$

where $\tanh$ is applied to each entry of the vector. The vector $W_1 h_j + W_2 q$ has length $m$, so $u_j$ is a single number. The term $W_2 q$ is the same for every $j$. A bias vector of length $m$ may be added inside the $\tanh$.

Let $F \subseteq \{1,\dots,n\}$ be the set of elements that the [feasibility](../roles/feasibility.md) role allows at the step, assumed not empty. The probability of choosing element $j$ is the softmax of the scores over $F$:

$$
p_j =
\begin{cases}
\dfrac{\exp(u_j)}{\sum_{k \in F} \exp(u_k)}, & j \in F,\\[2ex]
0, & j \notin F.
\end{cases}
$$

This is the same as setting $u_j$ to $-\infty$ for every $j \notin F$ and then applying an ordinary softmax, with $\exp(-\infty) = 0$. If every element is allowed, $F = \{1,\dots,n\}$.

The scores may be transformed before the softmax; for example, [tanh clipping](tanh-clipping.md) replaces $u_j$ by $C \tanh(u_j)$ with a constant $C > 0$. The probabilities are then the softmax of the transformed scores over $F$. In the form with $-\infty$, the scores of the elements outside $F$ are set to $-\infty$ after the transformation, because $C \tanh(-\infty) = -C$ is finite.

A pointer whose score is a dot product is described on the page of the [dot-product pointer](dot-product-pointer.md).

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-18 by an AI agent. Papers added or changed since: [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3), [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2), [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).
<!-- generated:end text-check -->

<!-- generated:begin used-block-additive-pointer -->
| Paper |
|---|
| [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2) |
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) |
| [`VRPRL_Nazari_2018`](https://arxiv.org/abs/1802.04240v2) |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end used-block-additive-pointer -->
