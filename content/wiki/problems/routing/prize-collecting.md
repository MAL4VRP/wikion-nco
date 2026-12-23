---
type: problem
title: Prize-collecting tours — OP, PCTSP, SPCTSP
description: Definitions of the orienteering problem, the prize-collecting travelling salesman problem and its stochastic version, the ways their versions differ, and the kinds of instances they are tested on.
section: problems
tags: [problems, op, pctsp, spctsp, problem/op, problem/pctsp, problem/spctsp]
sources:
  - id: AM_Kool_2019
    resource: https://arxiv.org/abs/1803.08475v3
    title: "Attention, Learn to Solve Routing Problems! (Kool et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:52:40+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Prize-collecting tours — OP, PCTSP, SPCTSP

## Definition

The problems on this page share one setting. There is a depot, labelled $0$, and $n$ places $1, \dots, n$. Going from node $i$ to
node $j$ costs $c_{ij} \ge 0$, with $c_{ii} = 0$, and each place $i$ has a prize $\rho_i \ge 0$. In the Euclidean form, each node $i$
is a point $x_i$ in the plane and $c_{ij} = \lVert x_i - x_j \rVert_2$.

A route is a sequence $\pi = (\pi_1, \dots, \pi_k)$ of distinct places, with $k \ge 0$, read as: leave the depot, visit
$\pi_1, \dots, \pi_k$ in this order, return to the depot. Put $\pi_0 = \pi_{k+1} = 0$. The route has length

$$L(\pi) = \sum_{t=0}^{k} c_{\pi_t \pi_{t+1}},$$

it visits the set of places $S(\pi) = \{\pi_1, \dots, \pi_k\}$, skips the other places, and collects the prize

$$P(\pi) = \sum_{i \in S(\pi)} \rho_i .$$

The route with $k = 0$ has length $c_{00} = 0$ and collects nothing. Any such sequence is a route; each problem below says which
routes are feasible and which feasible route it asks for, and they differ in what is maximized or minimized and in what is
constrained.

- **Orienteering problem (OP).** A length limit $T \ge 0$ is given. A route is feasible when $L(\pi) \le T$. The task is to
  maximize the prize collected:

  $$\max_{\pi \,:\, L(\pi) \le T} P(\pi).$$

  The route with $k = 0$ is feasible for every $T \ge 0$. Visiting a place is optional.

- **Prize-collecting travelling salesman problem (PCTSP).** Each place also has a penalty $\beta_i \ge 0$, and a minimum total
  prize $\rho_{\min} \ge 0$ is given. A route is feasible when $P(\pi) \ge \rho_{\min}$. Its cost is its length plus the
  penalties of the skipped places,

  $$C(\pi) = L(\pi) + \sum_{i \in \{1, \dots, n\} \setminus S(\pi)} \beta_i ,$$

  and the task is to minimize the cost over the feasible routes:

  $$\min_{\pi \,:\, P(\pi) \ge \rho_{\min}} C(\pi).$$

  A feasible route exists exactly when $\sum_{i=1}^{n} \rho_i \ge \rho_{\min}$; the route that visits every place collects the
  largest possible prize. When all prizes are positive, $n \ge 1$ and
  $\rho_{\min} = \sum_{i=1}^{n} \rho_i$, a route is feasible exactly when it visits every place, its penalty term is then empty,
  and the problem is the [TSP](tsp.md) on the depot and the $n$ places (the [ATSP](atsp.md) when the costs are not symmetric).

- **Stochastic prize-collecting travelling salesman problem (SPCTSP).** The setting is that of the PCTSP, but the prize that a
  visit to place $i$ really collects is a random variable $\hat\rho_i \ge 0$, whose value becomes known only when the place is
  visited. Its expected value $\rho_i = \mathbb{E}[\hat\rho_i]$ and the penalty $\beta_i$ are known beforehand. A route may return
  to the depot only once the real prizes it has collected total at least $\rho_{\min}$, and its cost is $C(\pi)$ as above. A
  solution is a policy: after each visit it uses the real prizes collected so far to choose the next place, or to return to the
  depot. The task is to find a policy whose expected cost $\mathbb{E}[C(\pi)]$, with $\pi$ the route the policy produces, is
  minimal. If each $\hat\rho_i$ equals $\rho_i$ with certainty, the problem is the PCTSP.

A related problem in which each place also has a time window and a visit duration has its own page: [OPTW](optw.md).

## What varies between versions

- **Start and end of the route.** The routes above start and end at the depot. In a version of the PCTSP the route starts at one given place and ends at another.
- **Prizes.** They can be equal for every place, or differ. When they are all equal and positive, the OP maximizes the number
  of places visited. They can be related to where the place is, for example growing with its distance from the depot.
- **The constraint on the prize.** In the PCTSP, $\rho_{\min} = 0$ makes the constraint hold for every route, and only length
  plus penalties is minimized. When the prizes of all places together (the real prizes, in the SPCTSP) fall short of $\rho_{\min}$, no route satisfies the
  constraint, and a setup has to say what is done in that case.
- **Costs.** They can be Euclidean distances computed from coordinates, or any table of costs, symmetric or not.
- **Knowledge of the prizes.** In the OP and the PCTSP the prizes are known. In the SPCTSP only their expected values are,
  and the distribution of the real prize around its expected value has to be fixed by the setup. In the adaptive version defined
  above, the choices depend on the real prizes seen; a version in which the whole route is fixed before any real prize is seen
  is a different problem.

## Test setups

The kinds of instances on which these problems are tested include the following. The list is not exhaustive, and this page
gives no size and no number of instances.

- **All problems.** The depot and the places are random points in a square.
- **OP.** Every instance has a length limit. The prizes are, for example, equal for all places; drawn at random for
  each place; or growing with the distance of the place from the depot.
- **PCTSP.** A prize and a penalty drawn at random for each place, and a minimum total prize.
- **SPCTSP.** As for the PCTSP, with a real prize drawn at random for each place, its expected value being the given prize of
  the place, and hidden until the place is visited.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-prize-collecting -->
| Paper | Described in |
|---|---|
| [`AM_Kool_2019`](https://arxiv.org/abs/1803.08475v3) | Section 5.1 and Appendix D; Section 5.1 and Appendix E; Section 5.1 and Appendix F |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end described-problem-prize-collecting -->

<!-- generated:begin problem-prize-collecting -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-prize-collecting -->

## Results by setup

<!-- generated:begin setups-prize-collecting -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-prize-collecting -->
