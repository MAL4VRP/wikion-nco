---
type: component
title: Heavy decoder
description: A decoder made of a stack of attention layers that is run again at every construction step over the vectors of the current element, the destination and the elements still available.
section: components
tags: [components, decoder]
sources:
  - id: HeavyDecoder_Luo_2023
    resource: https://arxiv.org/abs/2310.07985v2
    title: "Neural Combinatorial Optimization with Heavy Decoder: Toward Large Scale Generalization (Luo et al.)"
    listed: true
generated: { by: claude-code/claude-opus-5-6, at: 2026-12-30T22:42:48+00:00 }
verified:
  - { by: claude-code/claude-opus-5-6#scientific-validator, at: 2026-12-30T22:44:30+00:00 }
---

# Heavy decoder

## What it computes

A heavy decoder is a [decoder](../roles/decoder.md) made of a stack of attention layers. In a model that builds a solution one element at a time, the whole stack is run again at every step, on the vectors of the current element, the destination and the elements still available. It returns a new vector for each of them, and the [decision head](../roles/decision-head.md) computes the scores from the new vectors of the available elements.

**Input of a step.** Let $h_1, \dots, h_n \in \mathbb{R}^{d}$ be the vectors that the [encoder](../roles/encoder.md) returns for the elements of the instance, for example the places of a routing problem. Consider a step $t$ at which at least one element has been chosen. Let $\pi_{t-1}$ be the element chosen last, from which the solution continues, let $z$ be the destination, the element at which the solution has to end (for a tour, the element chosen first, $z = \pi_1$), and let $a_1, \dots, a_m$ be the $m \ge 1$ elements still available. The decoder reads the matrix $H^{(0)}$ whose rows are

$$
W_1 h_{\pi_{t-1}}, \qquad W_2 h_{z}, \qquad h_{a_1}, \ \dots, \ h_{a_m},
$$

where $W_1, W_2 \in \mathbb{R}^{d \times d}$ are learned matrices. The vectors of the available elements enter unchanged. The elements already chosen, other than these two, are left out of the input. For a tour, at $t = 2$ the two are the same element, and it enters twice, once through each matrix.

**The stack.** $L$ layers are applied one after the other, $H^{(\ell)} = f_\ell\bigl(H^{(\ell-1)}\bigr)$ for $\ell = 1, \dots, L$. Each layer is [self-attention](self-attention.md) among all the rows followed by a feed-forward network applied to each row, both with a residual connection. Write $h_i^{(\ell)}$ for row $i$ of $H^{(\ell)}$; here $i$ counts the rows of the input of the step, not the elements of the instance. Then

$$
\hat h_i = h_i^{(\ell-1)} + \operatorname{MHA}\bigl(H^{(\ell-1)}\bigr)_i, \qquad h_i^{(\ell)} = \hat h_i + \operatorname{FF}\bigl(\hat h_i\bigr).
$$

This form has no normalization in the layers. The same $L$ layers are used at every step. Every row can attend to every other, so the vector of an available element after the stack can depend on the current element, on the destination and on the other available elements.

**From the output to the choice.** A [linear projection](linear-projection.md) with one output gives a score $u_i = w^{\top} h_i^{(L)}$ to each row, with a learned vector $w \in \mathbb{R}^{d}$. The rows of the current element and of the destination are excluded, and a softmax over the available elements gives the probability of each choice. The projection may instead have several outputs for each element, when an element can be chosen in more than one way. For example, in a vehicle routing problem a customer can be reached directly from the previous customer or by way of the depot. The softmax then runs over the allowed pairs of an available element and a way of reaching it.

**State of the partial solution.** Which elements are chosen, and which came last, enters through the rows of $H^{(0)}$. Other values of the state can be added to rows of the input, for example the remaining capacity of a vehicle to the rows of the current element and of the destination.

**Leaving out and masking.** With the layers above, an element left out of the input has the same effect on the other rows as an element whose row stays in the input and that no other row may attend to in any layer.

**What is computed again.** The vectors $h_1, \dots, h_n$ are computed once, by the encoder, and are the same at every step. The rows $h_i^{(\ell)}$ with $\ell \ge 1$ are computed anew at each step from the input of that step.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-30 by an AI agent.
<!-- generated:end text-check -->

<!-- generated:begin used-block-heavy-decoder -->
| Paper |
|---|
| [`HeavyDecoder_Luo_2023`](https://arxiv.org/abs/2310.07985v2) |

Listed from 25 papers (2 with a page, 23 without); not a survey.
<!-- generated:end used-block-heavy-decoder -->
