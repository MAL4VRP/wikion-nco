---
type: problem
title: Maximum Cut (MaxCut)
description: Choose a subset of the nodes of a weighted graph so that the total weight of the edges between the subset and the remaining nodes is as large as possible.
section: problems
tags: [problems, maxcut, problem/maxcut, domain/graph-optimization]
sources:
  - id: S2VDQN_Dai_2017
    resource: https://arxiv.org/abs/1704.01665v4
    title: "Learning Combinatorial Optimization Algorithms over Graphs (Dai, Khalil et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:59:25+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Maximum Cut (MaxCut)

## Definition

Let $G=(V,E)$ be an undirected graph with a real weight $w_{uv}$ on every edge $\{u,v\}\in E$. A *cut* of $G$ is any subset
$S\subseteq V$ of the nodes; it splits the nodes into the two sets $S$ and $V\setminus S$, and either of them may be empty. The
*cut set* of $S$ is the set of edges that have one end in each of the two sets,

$$\delta(S)=\{\{u,v\}\in E : \text{exactly one of } u, v \text{ lies in } S\},$$

and the *weight* of the cut is

$$w(S)=\sum_{\{u,v\}\in\delta(S)} w_{uv}.$$

The sets $S$ and $V\setminus S$ have the same cut set. The task, MaxCut, is to find a subset $S$ for which $w(S)$ is as large as
possible.

The same weight can be written with one sign per node. Let $x_v=+1$ if $v\in S$ and $x_v=-1$ otherwise. An edge $\{u,v\}$ is in
$\delta(S)$ exactly when $x_u x_v=-1$, and the quantity $(1-x_u x_v)/2$ equals one in that case and zero when $x_u x_v=+1$, so

$$w(S)=\sum_{\{u,v\}\in E} w_{uv}\,\frac{1-x_u x_v}{2}=\frac12\sum_{\{u,v\}\in E} w_{uv}-\frac12\sum_{\{u,v\}\in E} w_{uv}\,x_u x_v .$$

The first sum on the right does not depend on $S$. A subset therefore has maximum weight exactly when its sign vector minimises
$\sum_{\{u,v\}\in E} w_{uv}\,x_u x_v$.

## What varies between versions

- **Edge weights.** The definition above allows weights of either sign. A version may require the weights to be nonnegative. When all weights equal one constant $c$, $w(S)=c\,|\delta(S)|$.
- **How the graph is given.** A pair of nodes with no edge contributes to every cut exactly as an edge of weight zero does, so a
  sparse graph and a complete graph whose missing edges have weight zero describe the same instance.

## Test setups

These are kinds of instances used for this problem; the list is not exhaustive.

- Random graphs drawn from random-graph models (the Erdős–Rényi model and the Barabási–Albert model), with edge weights
  drawn at random.
- Instances from a public library of MaxCut instances, including instances that come from Ising spin glass models in physics.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent.
<!-- generated:end text-check -->

<!-- generated:begin described-problem-maxcut -->
| Paper | Described in |
|---|---|
| [`S2VDQN_Dai_2017`](https://arxiv.org/abs/1704.01665v4) | Section 2 and Section 4.1 |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end described-problem-maxcut -->

<!-- generated:begin problem-maxcut -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-maxcut -->

## Results by setup

<!-- generated:begin setups-maxcut -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-maxcut -->
