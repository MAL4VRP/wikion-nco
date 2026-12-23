---
type: problem
title: 0-1 Knapsack
description: Definition of the knapsack problem of choosing items under a capacity, the ways its versions differ, and the kinds of instances it is tested on.
section: problems
tags: [problems, knapsack, packing, problem/knapsack, domain/packing]
sources:
  - id: PtrNetRL_Bello_2017
    resource: https://arxiv.org/abs/1611.09940v3
    title: "Neural Combinatorial Optimization with Reinforcement Learning (Bello et al.)"
    listed: true
  - id: POMO_Kwon_2020
    resource: https://arxiv.org/abs/2010.16011v3
    title: "POMO: Policy Optimization with Multiple Optima for Reinforcement Learning (Kwon et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:03:36+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# 0-1 Knapsack

## Definition

Given $n$ items, item $i$ has a weight $w_i$ and a value $v_i$, and the knapsack has a capacity $W$. Weights, values and capacity are
non-negative numbers. A selection is a set $S \subseteq \{1, \dots, n\}$ of items: every item is either taken whole or left out, and
no item is taken twice. A selection is feasible when its total weight does not exceed the capacity, and its value is the total
value of its items. The task is to find a feasible selection of largest value:

$$\max_{S \subseteq \{1, \dots, n\}} \; \sum_{i \in S} v_i \qquad \text{subject to} \qquad \sum_{i \in S} w_i \le W .$$

With $x_i = 1$ when $i \in S$ and $x_i = 0$ otherwise, this reads

$$\max \sum_{i=1}^{n} v_i x_i \qquad \text{subject to} \qquad \sum_{i=1}^{n} w_i x_i \le W, \quad x_i \in \{0, 1\} .$$

The empty selection has total weight zero, so it is feasible whenever $W \ge 0$, and a largest value exists because there are
finitely many selections. A selection is a set, so two sequences that contain the same items in different orders describe the
same selection. An item $i \notin S$ can be added to a feasible selection $S$ exactly when
$w_i \le W - \sum_{j \in S} w_j$, the capacity that remains; a feasible selection to which no item can be added is a maximal
feasible selection. Multiplying all weights and the capacity by one positive number $c$ gives the same feasible selections, because
$\sum_{i \in S} c\,w_i \le c\,W$ holds exactly when $\sum_{i \in S} w_i \le W$ does.

## What varies between versions

- **Value equal to weight.** Taking $v_i = w_i$ for every item, the task is to find a feasible selection of
  largest total weight, that is, one whose total weight comes closest to the capacity from below.

## Test setups

The kinds listed here are not exhaustive. A kind of instance is generated at random: each item is given a weight and a value
drawn at random, and the instance comes with a capacity.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-knapsack -->
| Paper | Described in |
|---|---|
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) | Section 6.1 |
| [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3) | Section 5.3 and Appendix D.1 |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end described-problem-knapsack -->

<!-- generated:begin problem-knapsack -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-knapsack -->

## Results by setup

<!-- generated:begin setups-knapsack -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-knapsack -->
