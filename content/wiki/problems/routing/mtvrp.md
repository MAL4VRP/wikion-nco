---
type: problem
title: 'Multi-task VRP: attribute variants of the CVRP (MTVRP)'
description: The family of vehicle routing problems obtained from the capacitated VRP by adding attributes such as open routes, backhauls, a duration limit, time windows, multiple depots or asymmetric costs.
section: problems
tags: [problems, mtvrp, problem/mtvrp, domain/routing]
sources:
  - id: MTL_Liu_2024
    resource: https://arxiv.org/abs/2402.16891v2
    title: "Multi-Task Learning for Routing Problem with Cross-Problem Zero-Shot Generalization (Liu et al.)"
    listed: true
  - id: MVMoE_Zhou_2024
    resource: https://arxiv.org/abs/2405.01029v2
    title: "MVMoE: Multi-Task Vehicle Routing Solver with Mixture-of-Experts (Zhou et al.)"
    listed: true
  - id: LRM_Li_2025
    resource: https://arxiv.org/abs/2507.03300v1
    title: "LRM-1B: Towards Large Routing Model (Li et al.)"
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
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:40:30+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Multi-task VRP: attribute variants of the CVRP (MTVRP)

## Definition

The multi-task VRP (MTVRP) is a family of problems, not a single one. Each member, called a variant, is the capacitated vehicle
routing problem ([CVRP](cvrp.md)) together with a set of attributes, and each attribute adds a constraint, changes how a route is
costed, or changes the depots. In this wiki a model is called multi-task when a single trained model, with one set of weights, is applied to more than
one variant of the family.

**Base problem.** There is a depot $0$ and a set $N$ of customers. Customer $i$ has a demand $q_i \ge 0$, and travelling from node $i$ to
node $j$ costs $d_{ij}$. All vehicles are identical and have capacity $Q$. A solution is a set $\mathcal{R}$ of routes. A route
$r = (v_0, v_1, \dots, v_m)$ starts at the depot, $v_0 = 0$, and visits the customers $v_1, \dots, v_m$ in this order. Every customer lies on
exactly one route and appears on it once. A closed route returns to the depot after $v_m$. The cost of a route, and the problem, are

$$
c(r) = \sum_{k=0}^{m-1} d_{v_k v_{k+1}} + d_{v_m v_0},
\qquad
\min_{\mathcal{R}} \sum_{r \in \mathcal{R}} c(r)
\quad \text{subject to} \quad
\sum_{k=1}^{m} q_{v_k} \le Q \ \text{ for every } r \in \mathcal{R}.
$$

**Attributes.** A variant switches on a set of the attributes below; capacity is part of every variant (letter C).

- **Open routes (O).** A route ends at its last customer. The arc back to the depot is neither travelled nor paid, so
  $c(r) = \sum_{k=0}^{m-1} d_{v_k v_{k+1}}$.

- **Duration limit (L).** The cost of every route is bounded, $c(r) \le L$, where $c(r)$ is the closed-route cost, or the open-route
  cost when open routes are on.

- **Time windows (TW).** Node $i$ has a time window $[e_i, l_i]$ with $e_i \le l_i$ and a service time $s_i \ge 0$; the depot has
  $s_0 = 0$ and a window $[e_0, l_0]$ (with several depots, these belong to the depot the route starts from). Let $t_{ij}$ be the travel time from $i$ to $j$ (it equals $d_{ij}$ when the speed is one). The
  vehicle leaves the depot at time $e_0$. Along a route, with $a_k$ the arrival time at $v_k$ and $b_k$ the time its service starts,

  $$
  a_1 = e_0 + t_{v_0 v_1}, \qquad
  b_k = \max\bigl(a_k,\, e_{v_k}\bigr), \qquad
  a_{k+1} = b_k + s_{v_k} + t_{v_k v_{k+1}},
  $$

  and the route is feasible when $b_k \le l_{v_k}$ for $k = 1, \dots, m$. A vehicle that arrives early waits until the window opens.
  On a closed route the vehicle must also be back in time, $b_m + s_{v_m} + t_{v_m v_0} \le l_0$. The variant with capacity and time windows
  only is the [VRPTW](vrptw.md).

- **Backhauls (B) and mixed backhauls (MB).** Every customer is either a linehaul customer, with a delivery $q_i$ carried from the
  depot (and $p_i = 0$), or a backhaul customer, with a pick-up $p_i$ collected by the vehicle (and $q_i = 0$). On a closed route the pick-ups are carried to the depot; on an open
  route the order and load rules below are unchanged and the route ends at its last customer. For a route $r$ let $L_r$
  and $B_r$ be its linehaul and backhaul customers. With backhauls (B) every linehaul customer of the route is served before
  any backhaul customer, and the two loads are bounded separately,

  $$
  \sum_{i \in L_r} q_i \le Q, \qquad \sum_{i \in B_r} p_i \le Q .
  $$

  With mixed backhauls (MB) the two kinds may be served in any order. The load on the vehicle when it leaves $v_k$ is
  $\ell_k = \sum_{j > k,\ v_j \in L_r} q_{v_j} + \sum_{j \le k,\ v_j \in B_r} p_{v_j}$, and the capacity must hold along the whole route,
  $\ell_k \le Q$ for $k = 0, \dots, m$. MB only has a meaning on instances that have backhaul customers.

- **Multiple depots (MD).** A set $D$ of depots takes the place of the single depot. A route starts at some depot $o \in D$, so
  $v_0 = o$, and a closed route returns to the depot it started from. Depots are not customers.

- **Asymmetric costs (A).** The costs $d_{ij}$ are given as a matrix in which $d_{ij}$ may differ from $d_{ji}$, and they need not be
  computed from coordinates. This is the cost structure of the asymmetric travelling salesman problem ([ATSP](atsp.md)), here
  with capacity and the other attributes.

**Names.** This wiki writes a variant by putting the letters of its attributes around VRP, in the order A, MD, O, C, VRP, B or MB,
L, TW. The letter C is optional: ACVRPTW and AVRPTW name the same variant. For example, OVRPBLTW has open routes, backhauls, a duration
limit and time windows.

## What varies between versions

- **The set of attributes.** A variant is a choice of attributes, so the family is generated by the attributes and is not a fixed
  list of problems.
- **How attributes interact.** The attributes are not independent additions. Open routes remove the return arc from the route cost,
  and with it from a duration limit and from the check against the depot's time window.
- **The form of the backhaul rule.** Backhaul customers are served after all linehaul customers (B); or in any order, with the load of
  the goods to deliver and the goods picked up checked along the route (MB); or a backhaul customer has a negative demand of the same
  commodity and no order is imposed, so that a pick-up can serve a later delivery.
- **Single or multiple depots.** With multiple depots a solution also decides which depot each route belongs to.
- **The source of the travel costs.** Costs are distances computed from node coordinates, or a given matrix that may be asymmetric.
- **What a code leaves open.** A code names constraints, not data. Node positions, demands, which customers are backhaul customers,
  time windows, service times and the duration limit come from an instance generator or from data, so two setups that use the same
  code can differ in them.

## Test setups

The list gives kinds of instances; it is not exhaustive.

- **Random instances with uniform positions.** Node positions are drawn uniformly in the unit square, and demands and the data of
  the switched-on attributes are drawn by a generator on top of them.
- **Random instances with non-uniform positions.** Positions drawn from Gaussian mixtures, so that nodes form clusters, or uniform
  instances altered by mutation operators that, for example, empty a region or rotate the points.
- **Instances from public libraries.** The CVRPLIB instances (for example its X set) for the CVRP, and the Solomon instances for
  the VRPTW.
- **Synthetic asymmetric costs.** Randomly generated cost matrices with $d_{ij} \ne d_{ji}$.
- **Instances generated from real data.** Instances derived from historical records of a logistics operation, or instances with
  locations in real cities whose travel costs are computed on road networks and are asymmetric.
- **Instances of variants held out from training.** Instances of a variant on which the model was not trained, solved as they are
  or after further training on that variant.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1), [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2), [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4), [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2), [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-mtvrp -->
| Paper | Described in |
|---|---|
| [`MTL_Liu_2024`](https://arxiv.org/abs/2402.16891v2) | Section 3 and Section 5 |
| [`MVMoE_Zhou_2024`](https://arxiv.org/abs/2405.01029v2) | Section 3 and Appendix A |
| [`LRM_Li_2025`](https://arxiv.org/abs/2507.03300v1) | Section 3.1 and Appendix B |
| [`ReLD_Huang_2025`](https://arxiv.org/abs/2503.00753v1) | Section 4.2 and Table 5 |
| [`RouteFinder_Berto_2025`](https://arxiv.org/abs/2406.15007v4) | Section 3.1, Section 4.1 and Appendix A |
| [`SHIELD_Goh_2025`](https://arxiv.org/abs/2506.08424v2) | Section 2, Section 3.1 and Appendix B |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) | Section 3, Section 5.2, Appendix A, Appendix B.2 and Appendix C.2 |
| [`VaFM_Gui_2026`](https://arxiv.org/abs/2606.10431v1) | Section III-A and Section V-A1 |

Listed from 24 papers (2 with a page, 22 without); not a survey.
<!-- generated:end described-problem-mtvrp -->

<!-- generated:begin problem-mtvrp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-mtvrp -->

<!-- generated:begin variant-coverage -->
| Variant | Attributes | Papers |
|---|---|---|
| none yet | | |
<!-- generated:end variant-coverage -->

## Results by setup

<!-- generated:begin setups-mtvrp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-mtvrp -->
