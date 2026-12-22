---
type: component
title: RMS norm
description: A per-vector normalisation that divides a feature vector by its root mean square.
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
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:11:31+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# RMS norm

## What it computes

RMS norm (root-mean-square normalisation) rescales a feature vector by its root mean square. For a nonzero vector
$x \in \mathbb{R}^d$ it computes

$$
\mathrm{RMS}(x) = \sqrt{\frac{1}{d}\sum_{i=1}^{d} x_i^2},
\qquad
y_i = \frac{x_i}{\mathrm{RMS}(x)}, \quad i = 1, \dots, d.
$$

In the form above the entries are only rescaled: no mean is subtracted and no bias is added. The output has root mean square exactly one:

$$
\frac{1}{d}\sum_{i=1}^{d} \left(\frac{x_i}{\mathrm{RMS}(x)}\right)^2 = \frac{\frac{1}{d}\sum_{i=1}^{d} x_i^2}{\frac{1}{d}\sum_{i=1}^{d} x_i^2} = 1 .
$$

When the operation is applied separately to each row $x_j$ of a matrix $X$, row $j$ of the output depends only on row $j$ of the input.

Which sublayers an architecture surrounds with it, and whether it acts on their input or on their output, is decided by
the architecture that uses it; the block itself is the map above. The wiki files it under the
[encoder](../roles/encoder.md) role.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4).
<!-- generated:end text-check -->

<!-- generated:begin used-block-rms-norm -->
| Paper |
|---|
| [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1) |
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end used-block-rms-norm -->
