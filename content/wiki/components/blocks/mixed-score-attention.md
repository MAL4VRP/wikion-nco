---
type: component
title: Mixed score attention
description: An attention step in which the learned query-key score of each pair is combined with a value given for that pair before the scores are normalised.
section: components
tags: [components, encoder]
sources:
  - id: MatNet_Kwon_2021
    resource: https://arxiv.org/abs/2106.11113v2
    title: "Matrix Encoding Networks for Neural Combinatorial Optimization (Kwon et al.)"
    listed: true
  - id: EdgeAware_Liang_2026
    resource: https://arxiv.org/abs/2606.02136v1
    title: "Edge-aware Decoding for Neural Asymmetric Routing (Liang, Chen and Zhang)"
    listed: true
  - id: RADAR_Yi_2026
    resource: https://arxiv.org/abs/2603.03388v2
    title: "RADAR: Learning to Route with Asymmetry-aware Distance Representations (Yi et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T01:04:35+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:09:05+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:24:26+00:00 }
---

# Mixed score attention

## What it computes

Mixed score attention is a form of attention for inputs that come with a value for every pair of items, such as the cost of
travelling from one place to another or the time a job takes on a machine. In ordinary scaled dot-product attention the score of
a query against a key is computed from the learned query and key vectors alone. In mixed score attention the learned score of a
pair is first combined with the value given for that pair; the combined score is then normalised over the keys and used to
weight the values. The block fills the [encoder](../roles/encoder.md) role as the attention step of an encoder layer; the
residual connections, normalisation and feed-forward parts of the layer are not part of it.

**Queries, keys, values.** Let $x_i$ be the current representation of query item $i$ and $y_j$ the current representation of key
item $j$, and let

$$q_i = W^{Q} x_i, \qquad k_j = W^{K} y_j, \qquad v_j = W^{V} y_j,$$

with learned matrices $W^{Q}, W^{K}, W^{V}$, where $q_i$ and $k_j$ have the same length $d_k$. When the query items and the key
items are the same set, the block is a [self-attention](self-attention.md) whose scores also see the given values; when they are
two different sets, it is a cross-attention between them. Let $D$ hold one given value $D_{ij}$ for each pair of a query item $i$
and a key item $j$, so that it has one row per query item and one column per key item. If the rows and the columns of $D$ are
two sets of items, attention from the row items to the column items uses $D$, and attention from the column items to the row
items uses the transpose $D^{\top}$, whose entry for column item $j$ and row item $i$ is $D_{ij}$.

**One head.** With a learned function $f$ that takes the learned score and the given value and returns a mixed score, the output
for query item $i$ is

$$s_{ij} = \frac{q_i^{\top} k_j}{\sqrt{d_k}}, \qquad m_{ij} = f(s_{ij}, D_{ij}), \qquad a_{ij} = \frac{\exp(m_{ij})}{\sum_{j'} \exp(m_{ij'})}, \qquad o_i = \sum_j a_{ij}\, v_j .$$

The function $f$ is applied to each pair on its own. One form of $f$ is a multilayer perceptron whose inputs are the learned score
and the given value and whose output is a single number. If $f$ returns its first argument and ignores the second, the block is
ordinary scaled dot-product attention.

**Heads.** A multi-head layer runs this computation once for each head $h$, with its own matrices $W^{Q}_h, W^{K}_h, W^{V}_h$ and
its own function $f_h$. It concatenates the head outputs $o_i^{(h)}$ and maps the result by a learned matrix $W^{O}$.

**Versions of the block.**

- A list of given matrices $D^{(1)}, \dots, D^{(F)}$ over the same pairs: the function $f$ takes the learned score and all of
  their entries, $m_{ij} = f\bigl(s_{ij}, D^{(1)}_{ij}, \dots, D^{(F)}_{ij}\bigr)$.
- Both directions of a pair: when the query items and the key items are the same items, so that $D$ is square and $D_{ji}$ is
  defined, $f$ may also take the value of the reverse pair, $m_{ij} = f(s_{ij}, D_{ij}, D_{ji})$. For a symmetric $D$ the extra
  input equals $D_{ij}$.
- Another normalisation: the row-wise softmax that gives $a_{ij}$ can be replaced by a different normalisation of the matrix
  $(m_{ij})$, for example [Sinkhorn normalization](sinkhorn-normalization.md), which alternately rescales the columns and the
  rows of $\exp(m_{ij})$ for a fixed number of rounds. The output is then $o_i = \sum_j a_{ij} v_j$ with $a_{ij}$ taken from the
  normalised matrix.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2).
<!-- generated:end text-check -->

<!-- generated:begin used-block-mixed-score-attention -->
| Paper |
|---|
| [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2) |
| [`EdgeAware_Liang_2026`](https://arxiv.org/abs/2606.02136v1) |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end used-block-mixed-score-attention -->
