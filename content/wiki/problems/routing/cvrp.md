---
type: problem
title: Capacitated Vehicle Routing Problem (CVRP)
description: Definition of the capacitated vehicle routing problem, the ways its versions differ, and the kinds of instances it is tested on.
section: problems
tags: [problems, cvrp, problem/cvrp]
sources:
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
  - id: MTL_Liu_2024
    resource: https://arxiv.org/abs/2402.16891v2
    title: "Multi-Task Learning for Routing Problem with Cross-Problem Zero-Shot Generalization (Liu et al.)"
    listed: true
  - id: LRM_Li_2025
    resource: https://arxiv.org/abs/2507.03300v1
    title: "LRM-1B: Towards Large Routing Model (Li et al.)"
    listed: true
  - id: PO_Pan_2025
    resource: https://arxiv.org/abs/2505.08735v1
    title: "Preference Optimization for Combinatorial Optimization Problems (Pan et al.)"
    listed: true
  - id: RRNCO_Son_2025
    resource: https://arxiv.org/abs/2503.16159v2
    title: "RRNCO: Towards Real-World Routing with Neural Combinatorial Optimization (Son et al.)"
    listed: true
  - id: ReLD_Huang_2025
    resource: https://arxiv.org/abs/2503.00753v1
    title: "Rethinking Light Decoder-based Solvers for Vehicle Routing Problems (Huang et al.)"
    listed: true
  - id: RouteFinder_Berto_2025
    resource: https://arxiv.org/abs/2406.15007v4
    title: "RouteFinder: Towards Foundation Models for Vehicle Routing Problems (Berto et al.)"
    listed: true
  - id: SHIELD_Goh_2025
    resource: https://arxiv.org/abs/2506.08424v2
    title: "SHIELD: Multi-task Multi-distribution Vehicle Routing Solver with Sparsity and Hierarchy (Goh et al.)"
    listed: true
  - id: EdgeAware_Liang_2026
    resource: https://arxiv.org/abs/2606.02136v1
    title: "Edge-aware Decoding for Neural Asymmetric Routing (Liang, Chen and Zhang)"
    listed: true
  - id: RADAR_Yi_2026
    resource: https://arxiv.org/abs/2603.03388v2
    title: "RADAR: Learning to Route with Asymmetry-aware Distance Representations (Yi et al.)"
    listed: true
  - id: VaFM_Gui_2026
    resource: https://arxiv.org/abs/2606.10431v1
    title: "Vision-Assisted Foundation Model for Solving Multi-Task Vehicle Routing Problems (Gui et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:42:54+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Capacitated Vehicle Routing Problem (CVRP)

## Definition

A depot, denoted $0$, and a set $N = \{1, \dots, n\}$ of customers are given. Customer $i$ has a demand $q_i > 0$, and moving from
place $i$ to place $j$ costs $c_{ij}$, for all places $i, j \in \{0\} \cup N$. Identical vehicles, each of capacity $Q$, start
from the depot, serve customers, and return to the depot. A customer is served in one visit, so a feasible solution exists only
if every demand satisfies $q_i \le Q$.

A route is a sequence $r = (v_1, \dots, v_m)$ of customers, $m \ge 1$, driven as depot, $v_1, \dots, v_m$, depot. Its cost and its
load are

$$c(r) = c_{0 v_1} + \sum_{k=1}^{m-1} c_{v_k v_{k+1}} + c_{v_m 0}, \qquad q(r) = \sum_{k=1}^{m} q_{v_k}.$$

A solution is a set $\mathcal{R}$ of routes in which every customer appears exactly once, on one route. It is feasible when no
route carries more than the capacity. The task is to find a feasible solution of least total cost,

$$\min_{\mathcal{R}} \sum_{r \in \mathcal{R}} c(r) \quad \text{subject to} \quad q(r) \le Q \ \text{ for every } r \in \mathcal{R}.$$

The number of routes is not fixed in advance: it is whatever the solution uses. Equivalently, a solution is one closed tour that
starts at the depot, visits every customer once and passes through the depot between two routes, so that the demand served
between two consecutive depot visits never exceeds $Q$.

In the Euclidean form, each place $i$ is a point $x_i$ in the plane, the depot included, and $c_{ij} = \lVert x_i - x_j \rVert_2$.
Dividing every demand and the capacity by $Q$ gives an equivalent instance in which the capacity is $1$.

The CVRP adds a depot, demands and a capacity to the travelling salesman problem ([TSP](tsp.md)). Suppose $Q \ge \sum_{i \in N} q_i$
and the costs satisfy the triangle inequality $c_{ik} \le c_{ij} + c_{jk}$. Then some optimal solution is a single route. Take any
solution with several routes and let $v_m$ be the last customer of one route and $w_1$ the first customer of the next. Skipping the
depot visit between them replaces the cost $c_{v_m 0} + c_{0 w_1}$ by $c_{v_m w_1}$, which is not larger, and the joined route has
a load of at most the total demand, hence at most $Q$. Repeating this leaves one route, and the problem is then a TSP through the
depot and the customers (an asymmetric TSP when the costs are not symmetric).

## What varies between versions

- **The cost.** Costs can be Euclidean distances computed from coordinates, or any table of costs between places. They may
  be symmetric or not; the version without symmetry is the asymmetric CVRP, and its version with a single route and a
  capacity at least the total demand is the asymmetric TSP, on [ATSP](atsp.md). A table of costs may or may not satisfy the triangle inequality.
- **The demands.** Demands can be integers or real numbers, and they can be given in units of the capacity.
- **The fleet.** The number of routes is free, as above. Vehicles of different capacities lead to the heterogeneous version,
  on [HCVRP](hcvrp.md).
- **Split deliveries.** If the demand of a customer may be served in several visits, so that a customer lies on more than one
  route and the loads delivered to it sum to its demand, the problem is the split delivery version, on [SDVRP](sdvrp.md).
- **Further attributes.** Time windows for the customers give the [VRPTW](vrptw.md). Open routes, backhauls, a limit on the
  length of a route, several depots and asymmetric costs are attributes that can be added to the CVRP alone or together; the
  family they form is on [MTVRP](mtvrp.md).

## Test setups

The kinds of instances on which the CVRP is tested include the following. The list is not exhaustive, and this page gives no
size and no number of instances.

- Random points in the unit square for the depot and the customers, with random integer demands and a fixed vehicle capacity.
- Random points grouped in clusters, and mixtures of clusters.
- Instances of the public library CVRPLIB.
- Instances whose cost matrix is generated synthetically and is not symmetric.
- Instances generated from real map data: locations in real cities, with the distances and travel times between them computed
  on the road network, so that the costs are not symmetric.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3), [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3), [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3), [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-cvrp -->
| Paper | Described in |
|---|---|
| [`VRPRL_Nazari_2018`](https://arxiv.org/abs/1802.04240v2) | Section 4 |
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) | Section 5.1 and Appendix C |
| [`POMO_Kwon_2020`](https://arxiv.org/abs/2010.16011v3) | Section 5.2 and Appendix C.1 |
| [`HeavyDecoder_Luo_2023`](https://arxiv.org/abs/2310.07985v2) | Appendix D.1 |
| [`ELG_Gao_2024`](https://arxiv.org/abs/2308.14104v3) | Section 2.1 |
| [`MTL_Liu_2024`](https://arxiv.org/abs/2402.16891v2) | Section 3 |
| [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1) | Section 3.1 and Appendix B |
| [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1) | Section 4 and Appendix A.2 |
| [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2) | Section 3.1, Section 6.2 and Appendix B.3 |
| [`ReLD_Huang_2025`](https://arxiv.org/abs/2503.00753v1) | Section 2.1 and Section 4.1 |
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) | Section 3.1 and Appendix A |
| [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2) | Section 2 and Appendix P |
| [`EdgeAware_Liang_2026`](https://arxiv.org/abs/2606.02136v1) | Section 3.5 and Appendix B |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) | Section 3, Section 5.1, Appendix A and Appendix B.1 |
| [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1) | Section III-A |

Listed from 25 papers (2 with a page, 23 without); not a survey.
<!-- generated:end described-problem-cvrp -->

<!-- generated:begin problem-cvrp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-cvrp -->

## Results by setup

<!-- generated:begin setups-cvrp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-cvrp -->
