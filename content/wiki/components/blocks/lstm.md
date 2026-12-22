---
type: component
title: LSTM
description: A recurrent cell with input, forget and output gates that carries a hidden state and a cell state from one step of a sequence to the next.
section: components
tags: [components, decoder, encoder]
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
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T01:06:22+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:22:51+00:00 }
---

# LSTM

## What it computes

A long short-term memory (LSTM) cell is a recurrent unit. It reads a sequence of input vectors $x_1,\dots,x_T$, one per
step, and carries two vectors of the same dimension $d$ from step to step: a hidden state $h_t$ and a cell state $c_t$.
At step $t$ it takes the input $x_t\in\mathbb{R}^m$ and the previous states, computes an input gate $i_t$, a forget gate
$f_t$, an output gate $o_t$ and a candidate $g_t$, and then updates the cell state and the hidden state:

$$
\begin{aligned}
i_t &= \sigma(W_i x_t + U_i h_{t-1} + b_i),\\
f_t &= \sigma(W_f x_t + U_f h_{t-1} + b_f),\\
o_t &= \sigma(W_o x_t + U_o h_{t-1} + b_o),\\
g_t &= \tanh(W_g x_t + U_g h_{t-1} + b_g),\\
c_t &= f_t \odot c_{t-1} + i_t \odot g_t,\\
h_t &= o_t \odot \tanh(c_t).
\end{aligned}
$$

Here $\sigma(z)=1/(1+e^{-z})$ and $\tanh$ act on each component, $\odot$ is the componentwise product,
$W_\ast\in\mathbb{R}^{d\times m}$, $U_\ast\in\mathbb{R}^{d\times d}$ and $b_\ast\in\mathbb{R}^{d}$ are learned parameters,
and the same parameters are used at every step. The first states $h_0$ and $c_0$ are set by the model: zero vectors,
learned parameters, or the last states of another recurrent cell are all possible.

Given the first states, $h_t$ and $c_t$ depend on $x_1,\dots,x_t$ only, and in general on the order in which they are read: the same inputs read in another order can give other states. The cell returns the sequence $h_1,\dots,h_T$ and its last states $(h_T,c_T)$. Cells can be stacked: the
sequence $h_1,\dots,h_T$ of one layer is the input sequence of the next.

In a neural solver the cell can fill these roles.

- In the [encoder](../roles/encoder.md) role it reads the input elements, each already a vector (for instance the output
  of an [embedding](../roles/embedding.md)), one element per step. The hidden states $h_1,\dots,h_T$ can be used as one
  representation per element, and the last states as a summary of the whole sequence.
- In the [decoder](../roles/decoder.md) role it is run once per construction step. The input $x_t$ is a vector the model supplies, for example the representation of the element chosen at the previous step. The hidden state $h_t$ is passed, directly or through another block of the decoder, to the [decision head](../roles/decision-head.md), which computes the scores from which the next element is chosen.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-18 by an AI agent. Papers added or changed since: [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3), [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2), [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).
<!-- generated:end text-check -->

<!-- generated:begin used-block-lstm -->
| Paper |
|---|
| [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2) |
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) |
| [`VRPRL_Nazari_2018`](https://arxiv.org/abs/1802.04240v2) |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end used-block-lstm -->
