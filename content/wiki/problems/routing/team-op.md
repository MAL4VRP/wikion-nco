---
type: problem
title: "Team Orienteering Problem (TOP)"
description: "A team of vehicles, each with its own time-bounded route from a start depot to an end depot, collect the largest total prize from optional places, each place visited at most once."
section: problems
tags: [problems, team-op, problem/team-op, domain/routing]
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-23T11:12:11+00:00 }
verified:
  - { by: claude-code/claude-opus-5-5#scientific-validator, at: 2026-12-23T11:22:50+00:00 }
---

# Team Orienteering Problem (TOP)

## Definition

There is a start depot, labelled $0$, an end depot, labelled $n+1$, and $n$ places $1, \dots, n$. Each place $i$ has a prize
$\rho_i$, and the depots have none. Going from node $i$ to node $j$ takes the time $t_{ij} \ge 0$. A team of $m \ge 1$
agents (vehicles) is given, together with a time limit $T$. In the Euclidean form, each node $i$ is a point $x_i$ in the
plane, all agents move at the same speed $v > 0$, and $t_{ij} = \lVert x_i - x_j \rVert_2 / v$.

The route of agent $a \in \{1, \dots, m\}$ is a sequence $\pi^a = (\pi^a_1, \dots, \pi^a_{k_a})$ of distinct places, with
$k_a \ge 0$, read as: leave the start depot, visit $\pi^a_1, \dots, \pi^a_{k_a}$ in this order, go to the end depot. Put
$\pi^a_0 = 0$ and $\pi^a_{k_a+1} = n+1$. The route takes the time

$$L(\pi^a) = \sum_{l=0}^{k_a} t_{\pi^a_l \pi^a_{l+1}}$$

and visits the set of places $S(\pi^a) = \{\pi^a_1, \dots, \pi^a_{k_a}\}$. A solution is one route for each agent such that no
place is in two routes and every route ends in time, $L(\pi^a) \le T$ for every $a$. The task is to maximize the total prize
collected by the team:

$$
\max_{\pi^1, \dots, \pi^m} \; \sum_{a=1}^{m} \sum_{i \in S(\pi^a)} \rho_i
\quad \text{subject to} \quad S(\pi^a) \cap S(\pi^b) = \emptyset \ (a \ne b), \qquad L(\pi^a) \le T \ (a = 1, \dots, m).
$$

Visiting a place is optional, and a place visited by one agent is visited by no other. The route with $k_a = 0$ goes straight
from the start depot to the end depot; it ends in time exactly when $t_{0,n+1} \le T$. In the Euclidean form every route takes at least
$t_{0,n+1}$, by the triangle inequality, so with $t_{0,n+1} > T$ there is no solution. With $m = 1$, the two depots at the same node (so that $t_{0,n+1} = 0$), $\rho_i \ge 0$ and $T \ge 0$, the problem is the
[orienteering problem](prize-collecting.md).

## What varies between versions

- **Start and end depot.** The route ends at the depot it started from, or at a different end depot.
- **Prizes.** They can be equal to one for every place, so that the total prize is the number of places visited; drawn at random for each
  place; or depending on the distance of the place from the depot.
- **Travel times.** They can be Euclidean distances divided by a speed shared by all agents, or any non-negative times between
  pairs of nodes.
- **Visits to a place.** In the definition above a place is visited by at most one agent. A relaxed version lets more than one
  agent visit a place under given conditions.
- **Time windows.** Each place can carry a time window, and a place that is visited must be visited within its
  window. The single-route problem with
  time windows is described on the [OPTW](optw.md) page.

## Test setups

The kinds of instances used to test methods for this problem include the following. The list is not exhaustive, and this section
gives no size and no number of instances.

- One depot and the places as random points in a square, with a time limit and prizes equal for all places, drawn at
  random, or depending on the distance from the depot.
- Instances from a published dataset for package delivery with vans and drones, and copies of them whose coordinates are moved by
  random noise.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-23 by an AI agent.
<!-- generated:end text-check -->

<!-- generated:begin described-problem-team-op -->
| Paper | Described in |
|---|---|
| none yet | |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end described-problem-team-op -->

<!-- generated:begin problem-team-op -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-team-op -->

## Results by setup

<!-- generated:begin setups-team-op -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-team-op -->
