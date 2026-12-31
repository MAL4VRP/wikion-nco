---
type: component
title: Soft clustering
description: How a fixed set of learned centres is turned, by repeated attention over the elements of an instance, into vectors that each summarize a group of elements.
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

# Soft clustering

## What it computes

A soft clustering layer turns the vectors of the elements of an instance into a fixed number of vectors, called centres. Each centre is built from a weighted sum of the element vectors, and every element has a weight for every centre, so an element is not
assigned to a single group. The centres can be read by the [decoder](../roles/decoder.md), for example as part of a
[context node](context-node.md).

**Setting.** Let $h_1, \dots, h_n \in \mathbb{R}^{d}$ be the element vectors, for example those that the
[encoder](../roles/encoder.md) returns, and let $c_1, \dots, c_m \in \mathbb{R}^{d}$ be $m$ initial centres, which are learned
parameters of the model. The layer may also read a vector $\alpha$ that describes the instance as a whole, for example a
[linear projection](linear-projection.md) of a vector with one entry for each constraint, which says whether the problem has it.

**One pass.** The elements and the centres are projected with learned matrices $W_H$ and $W_C$,

$$\hat h_i = W_H h_i, \qquad \hat c_j = W_C\,[\,c_j;\ \alpha\,],$$

where $[\cdot\,;\cdot]$ is concatenation and $\hat h_i, \hat c_j \in \mathbb{R}^{d}$. The weights are a softmax of scaled inner products. With
the softmax taken over the centres,

$$
\psi_{ij} = \frac{\exp(\hat h_i^{\top} \hat c_j / \sqrt{d})}{\sum_{l=1}^{m} \exp(\hat h_i^{\top} \hat c_l / \sqrt{d})},
\qquad
c'_j = \sum_{i=1}^{n} \psi_{ij}\, h_i .
$$

The weights of an element then add up to one over the centres, so that $\psi_{ij}$ is the share of element $i$ given to centre
$j$, and $\sum_{j} c'_j = \sum_{i} h_i$. If the softmax were taken over the elements instead, each $c'_j$ would be a weighted average of
the element vectors.

**Repeated passes.** The new centres take the place of the old ones, possibly after a residual connection and a normalization,
$c_j \leftarrow \mathrm{Norm}(\hat c_j + c'_j)$, and the pass is applied again with the same matrices, a fixed number of times. The two parts of a pass play the parts of the two steps of an expectation-maximization algorithm: computing the weights from the centres, and computing the centres from the weights. The sum is not divided by the total weight of the centre. The number of centres $m$ is fixed by the design of the model and does not depend
on $n$.

**Update during construction.** In a model that builds a solution one element at a time, the share of an element can be taken
out of the centres once the element has been chosen. If element $i$ is chosen,

$$c_j \leftarrow c_j - \psi_{ij}\, h_i, \qquad j = 1, \dots, m .$$

For centres of the form $c_j = \sum_{i} \psi_{ij} h_i$, with nothing added and no normalization, and with each element subtracted only the first time it is chosen, this leaves the weighted sum over the elements not
yet chosen.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-30 by an AI agent.
<!-- generated:end text-check -->

<!-- generated:begin used-block-soft-clustering -->
| Paper |
|---|
| [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2) |

Listed from 25 papers (2 with a page, 23 without); not a survey.
<!-- generated:end used-block-soft-clustering -->
