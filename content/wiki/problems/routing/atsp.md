---
type: problem
title: Asymmetric TSP (ATSP)
description: What the asymmetric travelling salesman problem is, the ways it varies, and the kinds of instances on which solvers for it are tested.
section: problems
tags: [problems, atsp, problem/atsp, domain/routing]
sources:
  - id: MatNet_Kwon_2021
    resource: https://arxiv.org/abs/2106.11113v2
    title: "Matrix Encoding Networks for Neural Combinatorial Optimization (Kwon et al.)"
    listed: true
  - id: RRNCO_Son_2025
    resource: https://arxiv.org/abs/2503.16159v2
    title: "RRNCO: Towards Real-World Routing with Neural Combinatorial Optimization (Son et al.)"
    listed: true
  - id: ReLD_Huang_2025
    resource: https://arxiv.org/abs/2503.00753v1
    title: "Rethinking Light Decoder-based Solvers for Vehicle Routing Problems (Huang et al.)"
    listed: true
  - id: EdgeAware_Liang_2026
    resource: https://arxiv.org/abs/2606.02136v1
    title: "Edge-aware Decoding for Neural Asymmetric Routing (Liang, Chen and Zhang)"
    listed: true
  - id: RADAR_Yi_2026
    resource: https://arxiv.org/abs/2603.03388v2
    title: "RADAR: Learning to Route with Asymmetry-aware Distance Representations (Yi et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:35:58+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Asymmetric TSP (ATSP)

## Definition

The asymmetric travelling salesman problem asks for the cheapest closed tour that visits every place of a given set exactly once, when
the cost of going from one place to another may depend on the direction of travel. It generalises the symmetric travelling salesman problem
([TSP](tsp.md)), since every symmetric instance is also an asymmetric one.

An instance is a set of $n \ge 2$ places and a cost matrix $D \in \mathbb{R}^{n \times n}$, where $D_{ij}$ is the cost of travelling directly from
place $i$ to place $j$. In general $D_{ij} \neq D_{ji}$, and the diagonal entries $D_{ii}$ play no part. A solution is an ordering of the
places, that is a permutation $\pi = (\pi_1, \dots, \pi_n)$, and its cost, including the return from the last place to the first, is

$$
\operatorname{cost}(\pi) = \sum_{t=1}^{n-1} D_{\pi_t \pi_{t+1}} + D_{\pi_n \pi_1}.
$$

The aim is a permutation of minimum cost. Equivalently, it is a directed cycle of minimum total arc cost that passes through every place once,
in the complete directed graph on the places. Because arcs are directed, a tour and the same tour travelled backwards generally have different
costs.

## What varies between versions

- **Cost structure.** The matrix may be arbitrary, or it may satisfy the triangle inequality $D_{ij} \le D_{ik} + D_{kj}$ for all distinct places $i$,
  $j$ and $k$, which says that a direct trip is never costlier than a detour through a third place.
- **Degree of asymmetry.** A matrix may be symmetric, $D_{ij} = D_{ji}$ for all $i$ and $j$, which is the symmetric problem, or it may differ
  between the two directions by a small or a large amount.
- **What the instance carries.** Besides the cost matrix, the instance may carry other matrices, for example travel durations
  next to distances, and the coordinates of the places may or may not come with it.
- **Further constraints.** The problem above has none beyond visiting every place once. The problems of the [CVRP](cvrp.md) and [VRPTW](vrptw.md) pages, which add a depot and customer
  demands with a vehicle capacity and, for the second, time windows, also have asymmetric versions, in which the cost of travel depends on the direction.

## Test setups

The kinds of instance below are used to test solvers for this problem. The list is not exhaustive, and it gives kinds only, without sizes.
Each kind can be generated with different numbers of places.

- **Random matrices with the triangle inequality.** Independent random values fill the matrix and the diagonal is set to zero. Any entry that
  exceeds the cost of a detour through a third place is then replaced by that cost, and this is repeated until no entry changes (the "tmat"
  class of the operations-research literature).
- **Perturbed symmetric matrices.** Distances between random points in a square form a symmetric matrix, and each entry is then perturbed by
  random noise, so that the two directions differ. The strength of the noise sets the degree of asymmetry.
- **Matrices from the road networks of real cities.** Points are sampled on the street network of a city area, and a routing engine working on
  map data computes the travel distances and durations between them, so that one-way streets and turn restrictions can make the matrices
  asymmetric. Smaller instances are drawn as subsets of the places together with the matching parts of the matrices. Test sets include new
  instances on the maps seen in training, instances on the maps of other cities, and instances whose places follow another spatial
  distribution.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-atsp -->
| Paper | Described in |
|---|---|
| [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2) | Section 4 and Appendix B |
| [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2) | Section 3.1 and Section 6.2 |
| [`ReLD_Huang_2025`](https://arxiv.org/abs/2503.00753v1) | Appendix F |
| [`EdgeAware_Liang_2026`](https://arxiv.org/abs/2606.02136v1) | Section 3.1 |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) | Section 3, Section 5.1 and Appendix B.1 |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end described-problem-atsp -->

<!-- generated:begin problem-atsp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-atsp -->

## Results by setup

<!-- generated:begin setups-atsp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-atsp -->
