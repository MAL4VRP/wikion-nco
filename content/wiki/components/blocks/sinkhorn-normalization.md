---
type: component
title: Sinkhorn normalization
description: A normalisation of a square matrix of scores that takes the exponential of every entry and then alternately divides each row and each column by its sum, for a chosen number of rounds.
section: components
tags: [components, encoder]
sources:
  - id: EdgeAware_Liang_2026
    resource: https://arxiv.org/abs/2606.02136v1
    title: "Edge-aware Decoding for Neural Asymmetric Routing (Liang, Chen and Zhang)"
    listed: true
  - id: RADAR_Yi_2026
    resource: https://arxiv.org/abs/2603.03388v2
    title: "RADAR: Learning to Route with Asymmetry-aware Distance Representations (Yi et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T01:16:22+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:19:12+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:24:26+00:00 }
---

# Sinkhorn normalization

## What it computes

Sinkhorn normalization turns a square matrix of real scores into a matrix of positive weights. It takes the exponential of every entry and then divides the rows and the columns by their sums, in turn. Let $S = (s_{ij})$ be an $n \times n$ matrix of finite real numbers with $n \ge 1$, let $E = (e_{ij})$ with $e_{ij} = \exp(s_{ij})$, and let $T \ge 1$ be the number of rounds. Put $K^{(0)} = E$ and, for $t = 1, \dots, T$,

$$
R^{(t)}_{ij} = \frac{K^{(t-1)}_{ij}}{\sum_{l=1}^{n} K^{(t-1)}_{il}}, \qquad
K^{(t)}_{ij} = \frac{R^{(t)}_{ij}}{\sum_{l=1}^{n} R^{(t)}_{lj}} .
$$

The first division is the row step and the second is the column step. The output is $A = K^{(T)}$.

What follows holds under the assumption that every score is finite, so that every entry of $E$ is positive.

- Every entry of $E$ is positive, hence so is every row sum and every column sum, and so is every entry of each later matrix. All the divisions are defined.

- Each division multiplies one row, or one column, by a positive number. So for every $t$ there are vectors $u$ and $v$ with positive entries such that $K^{(t)} = \mathrm{diag}(u)\, E\, \mathrm{diag}(v)$.

- After a row step every row sums to one, and after a column step every column sums to one. Hence $\sum_{i=1}^{n} A_{ij} = 1$ for every $j$, and the entries of $A$ add up to $n$. The rows of $A$ need not sum to one. For $E = \begin{pmatrix} 1 & 2 \\ 1 & 1 \end{pmatrix}$ (that is, $s_{12} = \ln 2$ and the other scores zero) and $T = 1$,

  $$
  R^{(1)} = \begin{pmatrix} 1/3 & 2/3 \\ 1/2 & 1/2 \end{pmatrix}, \qquad
  A = K^{(1)} = \begin{pmatrix} 2/5 & 4/7 \\ 3/5 & 3/7 \end{pmatrix},
  $$

  and the first row of $A$ sums to $34/35$.

- The row step of the first round gives the row-wise softmax of $S$: $R^{(1)}_{ij} = \exp(s_{ij}) / \sum_{l=1}^{n} \exp(s_{il})$.

- As $T$ grows, $A$ converges to the unique doubly stochastic matrix of the form $\mathrm{diag}(u)\, E\, \mathrm{diag}(v)$ with positive $u$ and $v$, where doubly stochastic means non-negative entries with every row sum and every column sum equal to one.

- Each step is built from the exponential, sums and divisions of positive numbers, so $A$ is a differentiable function of $S$.

If some scores are $-\infty$, the matching entries of $E$ are zero, and a row or a column whose entries are all zero has sum zero, so its division is undefined. The statements above do not cover that case.

**Versions of the block.**

- The order of the two steps: the column step can come first in each round. For a finite number of rounds the result is in general a different matrix. With the same $E$ as above and $T = 1$, columns first gives $\begin{pmatrix} 3/7 & 4/7 \\ 3/5 & 2/5 \end{pmatrix}$.
- The same matrices can be computed in the log domain. Start from $\ell = S$, then in each row step replace $\ell_{ij}$ by $\ell_{ij} - \log \sum_{l} \exp(\ell_{il})$, and in each column step replace $\ell_{ij}$ by $\ell_{ij} - \log \sum_{l} \exp(\ell_{lj})$. After the same steps, $\exp(\ell_{ij})$ equals the entry of the matrix defined above, since $\exp(\ell_{ij} - \log \sum_{l} \exp(\ell_{il})) = \exp(\ell_{ij}) / \sum_{l} \exp(\ell_{il})$ and likewise for columns.

**In an attention layer.** If $s_{ij}$ is the score of query element $i$ against key element $j$ and $v_j$ are value vectors, the weights $A_{ij}$ can take the place of the weights that the row-wise softmax gives, and the output for element $i$ is $o_i = \sum_{j=1}^{n} A_{ij} v_j$. Since the rows of $A$ need not sum to one, $o_i$ need not be a weighted average of the value vectors. For the layers themselves see [self-attention](self-attention.md) and [mixed-score attention](mixed-score-attention.md). The wiki files this block under the [encoder](../roles/encoder.md) role.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2).
<!-- generated:end text-check -->

<!-- generated:begin used-block-sinkhorn-normalization -->
| Paper |
|---|
| [`EdgeAware_Liang_2026`](https://arxiv.org/abs/2606.02136v1) |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end used-block-sinkhorn-normalization -->
