---
type: problem
title: Stochastic and dynamic VRP
description: Definition of stochastic and dynamic vehicle routing problems, the ways their versions differ, and the kinds of instances they are tested on.
section: problems
tags: [problems, svrp, stochastic, dynamic, problem/svrp]
sources:
  - id: VRPRL_Nazari_2018
    resource: https://arxiv.org/abs/1802.04240v2
    title: "Reinforcement Learning for Solving the Vehicle Routing Problem (Nazari et al.)"
    listed: true
  - id: RRNCO_Son_2025
    resource: https://arxiv.org/abs/2503.16159v2
    title: "RRNCO: Towards Real-World Routing with Neural Combinatorial Optimization (Son et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:42:04+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:50:40+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:43:08+00:00 }
---

# Stochastic and dynamic VRP

## Definition

Take a routing problem with a depot, customers, vehicles and costs of moving between places, such as the [TSP](tsp.md), the
[CVRP](cvrp.md) or the [VRPTW](vrptw.md). A version of it is _stochastic_ when some of its data are random variables, for
example the demands, the set of customers that ask for service, or the travel times; $\xi$ denotes the random data. A version is
_dynamic_ when part of the data becomes known only after the vehicles have started to move, and decisions are taken as the
information arrives. A version can be stochastic, dynamic or both. Fixing every random quantity at one value gives the data of
an instance of the underlying deterministic problem.

**Information revealed during execution.** A solution is a policy, not a fixed set of routes. Decisions are taken at epochs
$t = 0, 1, \dots$, for example when a request arrives or when a vehicle reaches a place. The state $s_t$ records everything the
decision may depend on, such as the positions and loads of the vehicles, the current time, and the requests so far with their
status. A decision $a_t$ is chosen from the set $A(s_t)$ of actions allowed in that state, for example the next place to visit.
Then new information $\xi_{t+1}$ is revealed, with a distribution that may depend on the state and the decision; a cost
$c(s_t, a_t, \xi_{t+1})$ is incurred, and the state becomes $s_{t+1} = f(s_t, a_t, \xi_{t+1})$. A policy $\pi$ maps each state to an allowed action, $a_t = \pi(s_t) \in A(s_t)$. Let $T$
be the epoch at which the process stops, which may be random, for example when the time horizon is over. The task is to find a
policy of least expected total cost,

$$\min_{\pi} \; \mathbb{E}\Big[ \sum_{t=0}^{T-1} c\big(s_t, \pi(s_t), \xi_{t+1}\big) \Big].$$

This assumes that $A(s_t)$ is not empty before the process stops, that $T$ is finite with probability one, and that the expectation exists.

When the aim is to serve as much as possible, a reward replaces the cost and a maximum replaces the minimum.

## What varies between versions

- **What is random.** The demands of the customers; which customers ask for service and where they are; the times at which
  requests arrive; the travel times. Several of these can be random
  in one version. Travel times can depend on the departure time without being random; a version is stochastic only when some
  quantity is random.
- **What is known about the randomness.** The distribution of $\xi$ can be known to the solver, available only through samples
  or through a simulator, or not given at all.
- **When information is revealed.** Epochs can be the arrivals of requests or the arrivals of a vehicle at a place, and time can be
  continuous or discrete. The process can stop at a finite time horizon or when every request is dealt with.
- **Whether service is mandatory.** Every request must be served, or a request may stay unserved, for example when it is
  withdrawn after waiting. In the second case, the objective can count the demand served.
- **The objective.** The expected total cost, or the expected demand served.
- **The underlying problem.** The data other than the random ones are those of a routing problem such as the
  [TSP](tsp.md), the [CVRP](cvrp.md) (a depot, demands and a capacity) or the [VRPTW](vrptw.md), whose customers have time
  windows. The stochastic version of a prize-collecting problem is on [prize-collecting](prize-collecting.md).

## Test setups

The kinds of instances on which stochastic and dynamic versions are tested include the following. The list is not exhaustive,
and this page gives no size and no number of instances.

- Simulated systems in which requests arrive over time: the locations are random, the demands are
  random, the requests arrive at random times, the depot is at a fixed position, the horizon is finite, and a request that
  waits too long is withdrawn.
- Instances with random travel times that depend on the departure time, simulated from a daily traffic pattern with random
  congestion and random delays from incidents, with time windows for the customers, in a closed loop in which the solver receives
  the updated travel times after each routing step.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-svrp -->
| Paper | Described in |
|---|---|
| [`VRPRL_Nazari_2018`](https://arxiv.org/abs/1802.04240v2) | Appendix C.6 |
| [`RRNCO_Son_2025`](https://arxiv.org/abs/2503.16159v2) | Section 6.3 and Appendix E |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end described-problem-svrp -->

<!-- generated:begin problem-svrp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-svrp -->

## Results by setup

<!-- generated:begin setups-svrp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-svrp -->
