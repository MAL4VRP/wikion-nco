---
type: problem
title: Minimum Vertex Cover (MVC)
description: The problem of choosing a smallest set of vertices of a graph that contains an endpoint of every edge, with the ways it varies and the kinds of test graphs.
section: problems
tags: [problems, mvc, problem/mvc, domain/graph-optimization]
sources:
  - id: S2VDQN_Dai_2017
    resource: https://arxiv.org/abs/1704.01665v4
    title: "Learning Combinatorial Optimization Algorithms over Graphs (Dai, Khalil et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T22:03:14+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Minimum Vertex Cover (MVC)

## Definition

Let $G = (V, E)$ be a finite undirected graph with no self-loops. A **vertex cover** of $G$ is a set of vertices
$S \subseteq V$ that contains at least one endpoint of every edge:

$$
u \in S \ \text{ or } \ v \in S \qquad \text{for every } \{u, v\} \in E .
$$

The set $V$ is always a vertex cover, and the empty set is a vertex cover exactly when $E$ is empty. The task of
**minimum vertex cover** is to find, among all vertex covers of $G$, one with the fewest vertices:

$$
\min_{S \subseteq V} |S| \quad \text{subject to} \quad u \in S \text{ or } v \in S \ \text{ for every } \{u, v\} \in E .
$$

With a binary variable $x_v$ for each vertex ($x_v = 1$ when $v \in S$), the same task is the integer program

$$
\min \sum_{v \in V} x_v \quad \text{subject to} \quad x_u + x_v \ge 1 \ \text{ for every } \{u, v\} \in E, \qquad x_v \in \{0, 1\} \ \text{ for every } v \in V .
$$

A vertex cover is **minimal** when no single vertex can be removed from it without leaving an edge uncovered, and
**minimum** when no vertex cover has fewer vertices. Every minimum cover is minimal, but a minimal cover need not be
minimum: in a path of three vertices, the two end vertices form a minimal cover, while the middle vertex alone is a
cover with fewer vertices.

Two relations hold for every graph as defined above. A set $S$ is a vertex cover exactly when $V \setminus S$ is
an independent set, that is, a set of vertices no two of which are joined by an edge. Hence the fewest vertices that a
cover can have, $\tau(G)$, and the most vertices that an independent set can have, $\alpha(G)$, satisfy
$\tau(G) = |V| - \alpha(G)$. And a vertex cover is a set cover of the edge set: the
elements are the edges, and the set belonging to a vertex $v$ is the set of edges that contain $v$, so that $S$ is a
vertex cover exactly when these sets, taken over $v \in S$, together contain every edge. In this way MVC is a special
case of the [set cover problem](scp.md).

## What varies between versions

- **Edge weights.** The graph may carry a weight on every edge. The definition above does not use the weights.

## Test setups

Instances are graphs. The kinds below are not exhaustive.

- **Random graphs from the Erdős–Rényi model.**
- **Random graphs from the Barabási–Albert model.**
- **Graphs obtained from real-world network data.**

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent.
<!-- generated:end text-check -->

<!-- generated:begin described-problem-mvc -->
| Paper | Described in |
|---|---|
| [`S2VDQN_Dai_2017`](https://arxiv.org/abs/1704.01665v4) | Section 2 and Section 4.1 |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end described-problem-mvc -->

<!-- generated:begin problem-mvc -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-mvc -->

## Results by setup

<!-- generated:begin setups-mvc -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-mvc -->
