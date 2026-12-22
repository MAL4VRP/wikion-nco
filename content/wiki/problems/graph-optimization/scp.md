---
type: problem
title: Set Covering Problem (SCP)
description: Definition of the set covering problem of choosing subsets whose union contains every element, the ways its versions differ, and the kinds of instances it is tested on.
section: problems
tags: [problems, scp, problem/scp, domain/graph-optimization]
sources:
  - id: S2VDQN_Dai_2017
    resource: https://arxiv.org/abs/1704.01665v4
    title: "Learning Combinatorial Optimization Algorithms over Graphs (Dai, Khalil et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:42:04+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T22:03:08+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:43:08+00:00 }
---

# Set Covering Problem (SCP)

## Definition

An instance has a finite set $U$ of elements and subsets $S_1,\dots,S_m\subseteq U$ with $m\ge 0$. A *cover* is any set of indices $J\subseteq\{1,\dots,m\}$ whose subsets together contain every element,

$$\bigcup_{j\in J} S_j = U,$$

and its size is $|J|$, the number of subsets it uses. The task, SCP, is to find a cover whose size is as small as possible.

A cover exists exactly when $\bigcup_{j=1}^{m} S_j = U$, that is, when every element lies in at least one subset: the set of all
indices is a cover in that case, and the union over any $J$ is contained in the union over all indices. If $U$ is empty, the empty
index set is a cover of size zero. Because there are finitely many index sets, a cover of least size exists whenever a cover does.

With $x_j=1$ when $j\in J$ and $x_j=0$ otherwise, an element $u$ is contained in the union exactly when some chosen subset
contains it, so the problem reads

$$\min \sum_{j=1}^{m} x_j \qquad \text{subject to} \qquad \sum_{j:\,u\in S_j} x_j \ge 1 \ \text{ for every } u\in U, \qquad x_j\in\{0,1\}.$$

The same instance can be drawn as a bipartite graph. One side holds a node for each element and the other a node for each index
$j\in\{1,\dots,m\}$, and the element $u$ is joined to the index $j$ exactly when $u\in S_j$. A set $J$ of index nodes is a cover
exactly when every element node has a neighbour in $J$.

## What varies between versions

- **Covering the edges of a graph.** Let $G=(V,E)$ be a graph. Take the edges $E$ as the elements and, for each node $v$, the
  subset $S_v$ of edges that have $v$ as an end. A set $J\subseteq V$ is then a cover exactly when every edge
  has an end in $J$, so the minimum vertex cover problem on $G$, described on [its own page](mvc.md), is this
  problem on this instance.
- **How the instance is given.** As a list of subsets, as the bipartite graph above, or as a matrix $A$ with $a_{uj}=1$ if
  $u\in S_j$ and $a_{uj}=0$ otherwise, for which the constraints read $\sum_j a_{uj}x_j\ge 1$.

## Test setups

These are kinds of instances used for this problem; the list is not exhaustive.

- Random instances drawn as a random bipartite graph between a set of elements and a set of subsets, in which an edge between an
  element and a subset is present with a given probability, and which is arranged so that no node on either side is left without an
  edge.
- Instances generated from real data: a network built from real traces, with a diffusion model on it, from which graphs are sampled;
  each node of the network gives one element and one subset, and the subset of a node holds the nodes that can be reached from it in
  the sampled graph.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent.
<!-- generated:end text-check -->

<!-- generated:begin described-problem-scp -->
| Paper | Described in |
|---|---|
| [`S2VDQN_Dai_2017`](https://arxiv.org/abs/1704.01665v4) | Appendix B |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end described-problem-scp -->

<!-- generated:begin problem-scp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-scp -->

## Results by setup

<!-- generated:begin setups-scp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-scp -->
