---
type: component
title: Lookahead graph mask
description: An attention mask for an encoder over locations, rebuilt from the current partial route, that lets location i attend to location j only when a continuation through i and then j is feasible.
section: components
tags: [components, encoder]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-18T23:21:09+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:04:18+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T22:58:02+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:22:51+00:00 }
---

# Lookahead graph mask

## What it computes

A lookahead graph mask is a matrix $M^l$ with an entry for every ordered pair of locations. It limits which location may attend to which other location in the [self-attention](self-attention.md) of an [encoder](../roles/encoder.md) that reads the locations of an instance while a
route is built. It is computed from the state of the partial route at construction step $l$, so it can change from step to step.

**Definitions.** Let $c$ be the current location of the route and $e$ its end location. A sequence of locations is *feasible* from the
current state (for example the current location, the clock and the set of locations already visited) when the route can visit them in that order
and still obey every rule of the problem, for example time windows or a limit on the end time. The mask is

$$
M^l_{ij} =
\begin{cases}
1 & \text{if the sequence } (c, i, j, e) \text{ is feasible from the state at step } l,\\
0 & \text{otherwise.}
\end{cases}
$$

Read as a directed graph on the locations, there is an edge from $i$ to $j$ exactly when $M^l_{ij} = 1$. The test of feasibility comes
from the problem, so a problem with other rules has another mask.

**Use in attention.** Let $s_{ij}$ be the score that the attention gives to the pair (query from location $i$, key from location $j$)
before normalization. With the mask, the weights of row $i$ are

$$
\alpha_{ij} = \frac{M^l_{ij}\,\exp(s_{ij})}{\sum_{j'} M^l_{ij'}\,\exp(s_{ij'})},
$$

defined for every row with at least one allowed entry. This is the softmax over the allowed pairs of the row, the same as adding
$-\infty$ to the other scores, and the output of location $i$ is the weighted sum of the values of the locations $j$ with
$M^l_{ij} = 1$.

**Properties that follow from the definition.**

- The matrix need not be symmetric: with time windows, visiting $i$ and then $j$ can be feasible while visiting $j$ and then $i$ is
  not.
- When a problem forbids visiting a location twice, every diagonal entry is $0$, because $(c, i, i, e)$ visits $i$ twice. The row of
  a location from which no feasible $j$ exists is empty, and the softmax over an empty row is undefined, so a model has to state what
  such a row does.
- The mask acts inside the encoder, on attention between locations. The mask on the choice of the next location belongs to the
  [feasibility](../roles/feasibility.md) role and acts on the [decision head](../roles/decision-head.md).

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-18 by an AI agent. Papers added or changed since: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).
<!-- generated:end text-check -->

<!-- generated:begin used-block-lookahead-graph-mask -->
| Paper |
|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end used-block-lookahead-graph-mask -->
