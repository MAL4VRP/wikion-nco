---
type: problem
title: Split Delivery VRP (SDVRP)
description: A capacitated routing problem from a single depot in which the demand of a customer may be delivered in several visits instead of one.
section: problems
tags: [problems, sdvrp, problem/sdvrp]
sources:
  - id: VRPRL_Nazari_2018
    resource: https://arxiv.org/abs/1802.04240v2
    title: "Reinforcement Learning for Solving the Vehicle Routing Problem (Nazari et al.)"
    listed: true
  - id: AM_Kool_2019
    resource: https://arxiv.org/abs/1803.08475v3
    title: "Attention, Learn to Solve Routing Problems! (Kool et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:42:11+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:48:21+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:43:08+00:00 }
---

# Split Delivery VRP (SDVRP)

## Definition

An instance has a depot $0$ and customers $N=\{1,\dots,n\}$. Each customer $i$ has a demand $d_i>0$, travelling from a place $i$ to a place $j$ has a cost $c_{ij}\ge 0$, and every vehicle has the same capacity $Q>0$.

A _route_ is a sequence that starts at the depot, visits at least one customer, and returns to the depot. Write $m_r$ for the number of customer visits of route $r$, $v_{r,k}\in N$ for the customer at position $k$ of route $r$, and $q_{r,k}>0$ for the quantity delivered there. A _solution_ is a finite list $\mathcal R$ of routes, each with its delivered quantities (the same route may occur more than once). It is _feasible_ when every demand is met exactly and no route carries more than the capacity:

$$
\sum_{r\in\mathcal R}\ \sum_{k:\,v_{r,k}=i} q_{r,k}=d_i\quad (i\in N),
\qquad
\sum_{k=1}^{m_r} q_{r,k}\le Q\quad (r\in\mathcal R).
$$

The cost of a solution is the total cost of the arcs its routes travel,

$$
\sum_{r\in\mathcal R}\Big(c_{0,v_{r,1}}+\sum_{k=1}^{m_r-1}c_{v_{r,k},v_{r,k+1}}+c_{v_{r,m_r},0}\Big).
$$

The task is to find a feasible solution of least cost.

A customer may appear in more than one route, and the quantity delivered at a visit may be smaller than its demand; this is the split. The [capacitated VRP](cvrp.md) is the version in which every customer must be served by a single visit that delivers its whole demand. For the same data, every feasible solution of the CVRP is a feasible solution of the SDVRP, so the SDVRP relaxes the CVRP. A customer whose demand is larger than the capacity cannot be served by one visit, since a route carries at most $Q$; it needs visits on more than one route, which the CVRP does not allow. Because the number of routes is not limited, every instance has a feasible solution, also when some demand exceeds the capacity: serve each customer by portions of at most $Q$, each portion on a route of its own.

## What varies between versions

- **Demand against capacity.** Demands may be required to be at most the capacity, or may exceed it, in which case splitting is forced for those customers.
- **Fleet.** In the definition above, where neither the number of routes nor the duration of a route is limited, it makes no difference whether the routes belong to one vehicle that reloads at the depot or to several vehicles.
- **Travel costs.** The costs can be distances between points in the plane, or be given by a matrix.

## Test setups

The kinds below are not exhaustive, and no size or number of instances is given.

- **Random instances.** The depot and the customers are random points in a square, the demand of each customer is drawn at random from a set of integer values, and the vehicle capacity is part of the instance.

The data of an SDVRP instance are those of a CVRP instance (depot, customers, demands, travel costs, capacity), so an instance is written in the same way for both problems; the problems differ in which solutions are feasible.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-sdvrp -->
| Paper | Described in |
|---|---|
| [`VRPRL_Nazari_2018`](https://arxiv.org/abs/1802.04240v2) | Section 4 and Appendix C.2 |
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) | Section 5.1 and Appendix C |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end described-problem-sdvrp -->

<!-- generated:begin problem-sdvrp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-sdvrp -->

## Results by setup

<!-- generated:begin setups-sdvrp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-sdvrp -->
