---
type: component
title: Recurrent key attention
description: An attention layer of an encoder that is run again at every construction step, with keys computed from the representations the encoder produced at the previous step.
section: components
tags: [components, encoder]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-18T23:21:09+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:10:42+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T22:58:02+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:22:51+00:00 }
---

# Recurrent key attention

## What it computes

Recurrent key attention is a variant of [self-attention](self-attention.md) for an [encoder](../roles/encoder.md) that is run again at every step of a constructive solver, which builds a solution one element at a time. In an ordinary self-attention layer the queries, keys and values of one run are all computed from that layer's input. Here the queries and the values are still computed from the layer's input at the current step, but the keys are computed from the representations that the encoder output for the same elements at the previous step.

Write $x_i^{(t)}$ for the input of a layer for element $i$ at step $t$ (for the first layer, the embedding of element $i$ at step $t$), and $h_j^{(t-1)}$ for the output of the whole encoder for element $j$ at step $t-1$. With learned matrices $W^Q$, $W^K$ and $W^V$ (one set per attention head), a layer at a step $t \ge 2$ computes, in each head,

$$q_i^{(t)} = W^Q x_i^{(t)}, \qquad k_j^{(t)} = W^K h_j^{(t-1)}, \qquad v_j^{(t)} = W^V x_j^{(t)},$$

$$s_{ij}^{(t)} = \frac{q_i^{(t)\top} k_j^{(t)}}{\sqrt{d_k}}, \qquad \alpha_{ij}^{(t)} = \frac{\exp s_{ij}^{(t)}}{\sum_{j'} \exp s_{ij'}^{(t)}}, \qquad z_i^{(t)} = \sum_j \alpha_{ij}^{(t)} v_j^{(t)},$$

where $d_k$ is the dimension of the keys and the sums run over the elements of the set. The outputs of the heads are concatenated and projected. Ordinary self-attention is the same computation with $k_j^{(t)} = W^K x_j^{(t)}$. When the encoder has several layers, the same $h^{(t-1)}$ feeds the keys of every layer.

The recurrence is over construction steps, not over the elements of the set. Because the keys of one step come from the output of the step before, and that output was itself computed from the keys of the step before it, the output at a step can depend on the inputs of all earlier steps.

At the first step there is no earlier output, so a model that uses this block needs a separate rule for the keys there.

The block does not say which pairs of elements may attend to each other. A mask such as the [lookahead graph mask](lookahead-graph-mask.md) can be combined with it.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-18 by an AI agent. Papers added or changed since: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).
<!-- generated:end text-check -->

<!-- generated:begin used-block-recurrent-key-attention -->
| Paper |
|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end used-block-recurrent-key-attention -->
