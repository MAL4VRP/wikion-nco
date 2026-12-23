---
type: problem
title: Min-max Heterogeneous CVRP (HCVRP)
description: Definition of the min-max heterogeneous capacitated vehicle routing problem, the ways its versions differ, and the kinds of instances it is tested on.
section: problems
tags: [problems, hcvrp, problem/hcvrp, domain/routing]
sources:
  - id: MACSIM_Luttmann_2025
    resource: https://arxiv.org/abs/2510.12273v1
    title: "Multi-Action Self-Improvement for Neural Combinatorial Optimization (Luttmann and Xie)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:48:18+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Min-max Heterogeneous CVRP (HCVRP)

## Definition

A depot, denoted $0$, and a set $N = \{1, \dots, n\}$ of customers are given; the places are $V = \{0\} \cup N$. Customer $i$ has a
demand $q_i > 0$. A non-empty set $K$ of vehicles is based at the depot. Vehicle $k \in K$ has a capacity $Q_k > 0$ and a cost
$c^k_{ij} \ge 0$ for moving from place $i$ to place $j$, for all $i, j \in V$. The cost depends on the vehicle; it can be, for
example, the time that vehicle needs for the move.

The route of vehicle $k$ is a sequence $r_k = (v_1, \dots, v_p)$ of customers with $p \ge 0$, driven as depot, $v_1, \dots, v_p$,
depot. For $p \ge 1$ its cost and its load are

$$c^k(r_k) = c^k_{0 v_1} + \sum_{l=1}^{p-1} c^k_{v_l v_{l+1}} + c^k_{v_p 0}, \qquad q(r_k) = \sum_{l=1}^{p} q_{v_l},$$

and for $p = 0$, a vehicle that stays at the depot, both are $0$.

A solution gives every vehicle $k \in K$ a route $r_k$ such that every customer appears exactly once, in the route of one vehicle. It
is feasible when no vehicle carries more than its capacity, $q(r_k) \le Q_k$ for every $k \in K$. A feasible solution exists exactly
when the customers can be split into groups, one group for each vehicle and a group may be empty, so that the demand of the group of
vehicle $k$ is at most $Q_k$; the order of the customers inside a group does not matter for feasibility.

The task is to find a feasible solution whose most costly route is as cheap as possible,

$$\min_{(r_k)_{k \in K}} \; \max_{k \in K} \, c^k(r_k) \quad \text{subject to} \quad q(r_k) \le Q_k \ \text{ for every } k \in K,$$

where the minimum runs over the assignments of routes to vehicles in which every customer appears exactly once. This is the min-max
objective: the cost of a solution is the cost of its most costly route, not the sum of the costs of its routes.

## What varies between versions

- **The costs.** The cost of a move can be the same for every vehicle, $c^k_{ij} = c_{ij}$, so that vehicles differ only in
  capacity, or it can depend on the vehicle. A form with vehicle-dependent costs takes each place $i$ as a point $x_i$ in the
  plane and gives vehicle $k$ a speed $s_k > 0$, with $c^k_{ij} = \lVert x_i - x_j \rVert_2 / s_k$, the time needed to drive the
  distance at that speed; the cost of a route is then its duration. Costs can also be given as a table, symmetric or not.
- **The heterogeneity.** Vehicles can differ in capacity only, in cost only, or in both. If all vehicles have the same capacity and
  the same cost, the fleet is homogeneous, and the objective is still the min-max one.
- **The fleet.** The set of vehicles $K$ is part of the instance. In the definition above a vehicle may serve no customer.
- **The objective.** The cost of a solution can be the largest route cost, as above, or the sum of the route costs. With the sum,
  and with all vehicles identical ($Q_k = Q$ and $c^k = c$ for every $k \in K$), a solution is a set of at most $|K|$ non-empty
  routes, which is the [CVRP](cvrp.md) with a bound on the number of routes.
- **Capacities that never bind.** If $Q_k \ge \sum_{i \in N} q_i$ for every $k \in K$, every assignment of the customers to the
  routes is feasible, and the capacities play no part in the problem.

## Test setups

Kinds of instances used to test solvers include the following; the list is not exhaustive.

- **Random points in a square.** The depot and the customers are random points in a square.
- **Random demands.** The demand of each customer is drawn at random.
- **Random vehicles.** The capacity of each vehicle is drawn at random, and so is the speed of each vehicle.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-hcvrp -->
| Paper | Described in |
|---|---|
| [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1) | Section 5.1 and Appendix C.3 |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end described-problem-hcvrp -->

<!-- generated:begin problem-hcvrp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-hcvrp -->

## Results by setup

<!-- generated:begin setups-hcvrp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-hcvrp -->
