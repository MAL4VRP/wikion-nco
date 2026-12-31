---
type: problem
title: Travelling Salesman Problem (TSP)
description: Definition of the travelling salesman problem, the ways its versions differ, and the kinds of instances it is tested on.
section: problems
tags: [problems, tsp, problem/tsp]
sources:
  - id: PtrNet_Vinyals_2015
    resource: https://arxiv.org/abs/1506.03134v2
    title: "Pointer Networks (Vinyals et al.)"
    listed: true
  - id: PtrNetRL_Bello_2017
    resource: https://arxiv.org/abs/1611.09940v3
    title: "Neural Combinatorial Optimization with Reinforcement Learning (Bello et al.)"
    listed: true
  - id: S2VDQN_Dai_2017
    resource: https://arxiv.org/abs/1704.01665v4
    title: "Learning Combinatorial Optimization Algorithms over Graphs (Dai, Khalil et al.)"
    listed: true
  - id: VRPRL_Nazari_2018
    resource: https://arxiv.org/abs/1802.04240v2
    title: "Reinforcement Learning for Solving the Vehicle Routing Problem (Nazari et al.)"
    listed: true
  - id: AM_Kool_2019
    resource: https://arxiv.org/abs/1803.08475v3
    title: "Attention, Learn to Solve Routing Problems! (Kool et al.)"
    listed: true
  - id: POMO_Kwon_2020
    resource: https://arxiv.org/abs/2010.16011v3
    title: "POMO: Policy Optimization with Multiple Optima for Reinforcement Learning (Kwon et al.)"
    listed: true
  - id: HeavyDecoder_Luo_2023
    resource: https://arxiv.org/abs/2310.07985v2
    title: "Neural Combinatorial Optimization with Heavy Decoder: Toward Large Scale Generalization (Luo et al.)"
    listed: true
  - id: ELG_Gao_2024
    resource: https://arxiv.org/abs/2308.14104v3
    title: "Towards Generalizable Neural Solvers for Vehicle Routing Problems via Ensemble with Transferrable Local Policy (Gao et al.)"
    listed: true
  - id: PO_Pan_2025
    resource: https://arxiv.org/abs/2505.08735v1
    title: "Preference Optimization for Combinatorial Optimization Problems (Pan et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:32:10+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Travelling Salesman Problem (TSP)

## Definition

Given a set of places and a cost $c_{ij}$ of travelling from place $i$ to place $j$, the travelling salesman problem asks
for a closed tour of least total cost that visits every place exactly once and returns to the place where it started.
Write the $n$ places as $1, \dots, n$. A tour is a permutation $\pi$ of the places, read as the visiting order, and its cost
is

$$L(\pi) = \sum_{i=1}^{n} c_{\pi(i)\,\pi(i+1)}, \qquad \pi(n+1) := \pi(1),$$

where the last term of the sum is the edge that closes the tour. The task is to find $\min_{\pi} L(\pi)$ over all
permutations of the places.

In the Euclidean form, each place $i$ is a point $x_i$ in the plane and the cost is the straight-line distance,

$$c_{ij} = \lVert x_i - x_j \rVert_2 .$$

These costs are symmetric ($c_{ij} = c_{ji}$) and satisfy the triangle inequality ($c_{ik} \le c_{ij} + c_{jk}$). In the graph
form, the places are the nodes of a complete weighted graph, the costs are the edge weights, a tour is a cycle through
every node, and the task is to find a tour of least total weight.

Different permutations can describe the same tour: starting the visit from another place of the tour does not change
$L(\pi)$, and when the costs are symmetric neither does reading the tour backwards.

The TSP is a routing problem in which a single route serves every place and nothing else restricts it. Adding a depot, demands and a
vehicle capacity gives the capacitated vehicle routing problem ([CVRP](cvrp.md)). When the capacity is at least the total demand and the
costs satisfy the triangle inequality, one route from the depot through every customer is optimal, and the problem is then a TSP through
the depot and the customers.

## What varies between versions

- **The cost.** Costs can be Euclidean distances computed from coordinates, or any table of costs between places. They may
  be symmetric or not; the version without symmetry is the asymmetric TSP, on [ATSP](atsp.md). A table of costs may or may
  not satisfy the triangle inequality.
- **Which places are visited.** In versions where the tour may skip places, each place carries a prize: the tour either
  maximizes the prize collected within a limit on its length, or minimizes its length plus a penalty for each place it skips (each place
  then also carries a penalty) while collecting at least a minimum total prize; see [prize-collecting](prize-collecting.md) for the
  orienteering and prize-collecting versions.
- **Constraints on the visits.** A place can carry a window of time in which it must be reached; see [OPTW](optw.md) for a
  version with time windows that also collects prizes.
- **Vehicles and demands.** Capacities, several routes, time windows for customers and other attributes lead to the vehicle
  routing problems; see [CVRP](cvrp.md) and [VRPTW](vrptw.md).

## Test setups

The kinds of instances on which the TSP is tested include the following. The list is not exhaustive, and this page gives no
size and no number of instances.

- Random points in a square.
- Random points grouped in clusters, and mixtures of clusters.
- Instances of the public library TSPLIB.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3), [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3), [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1), [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3), [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-tsp -->
| Paper | Described in |
|---|---|
| [`PtrNet_Vinyals_2015`](https://arxiv.org/abs/1506.03134v2) | Section 3.3 |
| [`PtrNetRL_Bello_2017`](https://arxiv.org/abs/1611.09940v3) | Section 3 |
| [`S2VDQN_Dai_2017`](https://arxiv.org/abs/1704.01665v4) | Section 2 and Section 4.1 |
| [`VRPRL_Nazari_2018`](https://arxiv.org/abs/1802.04240v2) | Appendix A |
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) | Section 1 and Section 3 |
| [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3) | Section 5.1 and Appendix B.1 |
| [`HeavyDecoder_Luo_2023`](https://arxiv.org/abs/2310.07985v2) | Appendix C.1 |
| [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3) | Section 2.1 |
| [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1) | Section 4 and Appendix A.1 |

Listed from 25 papers (2 with a page, 23 without); not a survey.
<!-- generated:end described-problem-tsp -->

<!-- generated:begin problem-tsp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-tsp -->

## Results by setup

<!-- generated:begin setups-tsp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-tsp -->
