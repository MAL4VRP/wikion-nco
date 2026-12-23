---
type: problem
title: VRP with time windows (VRPTW, ACVRPTW)
description: The capacitated vehicle routing problem in which every customer also has a time window within which its service must start, with symmetric or asymmetric travel costs.
section: problems
tags: [problems, vrptw, problem/vrptw, domain/routing]
sources:
  - id: RouteFinder_Berto_2025
    resource: https://arxiv.org/abs/2406.15007v4
    title: "RouteFinder: Towards Foundation Models for Vehicle Routing Problems (Berto et al.)"
  - id: RRNCO_Son_2025
    resource: https://arxiv.org/abs/2503.16159v2
    title: "RRNCO: Towards Real-World Routing with Neural Combinatorial Optimization (Son et al.)"
    listed: true
  - id: RADAR_Yi_2026
    resource: https://arxiv.org/abs/2603.03388v2
    title: "RADAR: Learning to Route with Asymmetry-aware Distance Representations (Yi et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:42:04+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:43:54+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:43:08+00:00 }
---

# VRP with time windows (VRPTW, ACVRPTW)

## Definition

The vehicle routing problem with time windows (VRPTW) is the capacitated vehicle routing problem ([CVRP](cvrp.md)) in
which each customer also has a service time and a time window.

**Data.** An instance has a depot $0$ and a set $N$ of customers. For every ordered pair of distinct places $i, j$ it gives
a travel cost $c_{ij} \ge 0$ and a travel time $t_{ij} \ge 0$ (the two may be the same numbers). Every customer $i$ has a
demand $q_i \ge 0$, a service time $s_i \ge 0$ and a time window $[e_i, l_i]$ with $e_i \le l_i$. The depot has a window
$[e_0, l_0]$ and $s_0 = 0$. Every vehicle has the capacity $Q$.

**Routes.** A route is a sequence $r = (v_0, v_1, \dots, v_m, v_{m+1})$ with $m \ge 1$, $v_0 = v_{m+1} = 0$, and
$v_1, \dots, v_m$ distinct customers. Along $r$ the vehicle leaves the depot at the opening time $e_0$. A vehicle that
arrives before a window opens waits. Its times of start of service are

$$
b_0 = e_0, \qquad b_k = \max\bigl(e_{v_k},\; b_{k-1} + s_{v_{k-1}} + t_{v_{k-1} v_k}\bigr), \quad k = 1, \dots, m+1,
$$

where $e_{v_{m+1}} = e_0$, so that $b_{m+1}$ is the time of return to the depot. The route is feasible when

$$
\sum_{k=1}^{m} q_{v_k} \le Q \qquad \text{and} \qquad b_k \le l_{v_k} \quad \text{for } k = 1, \dots, m+1,
$$

where $l_{v_{m+1}} = l_0$. Arriving after the end of a window is therefore infeasible, and waiting costs nothing in the
cost below. The cost of a route is $\sum_{k=0}^{m} c_{v_k v_{k+1}}$.

**Solutions.** A solution is a set of feasible routes in which every customer is on exactly one route. Its cost is the
sum of the costs of its routes.

**Task.** Find a solution of least cost.

If $l_i = +\infty$ for every customer and for the depot, no route is infeasible because of time: the maxima only
add waiting, which the cost does not count, so the feasible solutions and their costs are those of the CVRP with the
same $c$, $q$ and $Q$, where a demand $q_i = 0$ is allowed.

The name ACVRPTW (or AVRPTW) is used when the travel costs and times are asymmetric, that is, when $c_{ij} \ne c_{ji}$ or
$t_{ij} \ne t_{ji}$ is allowed. In this wiki the letter for capacity is optional, so the two names stand for the same
variant. Asymmetric costs are the same kind of change that takes the TSP to the [ATSP](atsp.md).

## What varies between versions

- **Travel costs and times.** They may be computed from coordinates, for example as Euclidean distances, or be given as
  matrices, for example derived from a road network. The matrices may be symmetric or asymmetric, the cost may or may not
  equal the time, and the triangle inequality may or may not hold.
- **Windows and service.** Service times may be zero or positive.
- **Other attributes.** The time-window attribute can be combined with others of the CVRP family: open routes (a
  route ends at its last customer: the return leg, its cost and the condition on $b_{m+1}$ are dropped), backhauls, a limit on the duration of a route, several
  depots. One model trained on several such variants is placed on the [multi-task page](mtvrp.md).
- **Prizes.** Problems with time windows in which customers may be left unserved and a prize is collected for each customer
  served are separate problems; see the [orienteering problem with time windows](optw.md).

## Test setups

The kinds below are the ones seen in the papers listed under Papers; the list is not exhaustive.

- Instances on real road networks: locations sampled from the map of a city, with distance and duration matrices
  computed by a routing engine on the road network, which need not be symmetric, and with demands and time windows
  assigned to the sampled locations.
- Synthetic instances in which a generated asymmetric cost matrix replaces coordinates, with service times and window
  lengths sampled at random.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2), [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-vrptw -->
| Paper | Described in |
|---|---|
| [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2) | Section 3.1, Section 6.2 and Appendix B.3 |
| [`RADAR_Yi_2026`](https://arxiv.org/abs/2603.03388v2) | Section 3, Appendix A and Section 5.3 |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end described-problem-vrptw -->

<!-- generated:begin problem-vrptw -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-vrptw -->

## Results by setup

<!-- generated:begin setups-vrptw -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-vrptw -->
