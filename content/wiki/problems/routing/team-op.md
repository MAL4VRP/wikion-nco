---
type: problem
title: "Team Orienteering Problem (TOP)"
description: "A team of vehicles, each with its own time-bounded route from a start depot to an end depot, collect the largest total prize from optional places, each place visited at most once."
section: problems
tags: [problems, team-op, problem/team-op, domain/routing]
sources:
  - id: TOPFormer_Fuertes_2025
    resource: ../../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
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
Text last checked 2026-12-23 by an AI agent. Papers added or changed since: [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-team-op -->
| Paper | Described in |
|---|---|
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | its page |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end described-problem-team-op -->

<!-- generated:begin problem-team-op -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | $m$ agents from a shared start and end depot, time limit $T$, each place visited at most once; Euclidean times with a shared speed; maximize total prize (Eqs. 1-8) | Uniform unit square; n = 20, 35, 50, 75, 100 with m = 2-5 and T = 1.5, 2, 2.5 (Fig. 8); comparisons at T = 2: n = 20/m = 2, n = 40 and 60/m = 3, n = 100/m = 5; VDRPMDPC (504 instances) | Best or within 0.2% of the best of the compared methods on medium and large synthetic instances for all three prize kinds; on VDRPMDPC best on small, third on medium (after ACO and GAMMA), second to ACO on large (Tables 1-3, 5) | One centralized network decodes all agents at the same step; gaps are relative to the best method in each column | Secs. 3, 5; Tables 1-5 [^TOPFormer_Fuertes_2025] |
<!-- generated:end problem-team-op -->

## Results by setup

<!-- generated:begin setups-team-op -->
Reported results of the processed papers on this problem, grouped by setup. The Reproduction column holds values measured with this repository's `results.py`, never replacing a reported value.

### Setup A: Synthetic TOP instances, constant prizes, T = 2

One depot and the places drawn uniformly in the unit square; every place has prize 1, so the reward equals the number of places visited; time limit T = 2. Small is n = 20 places with m = 2 agents, Medium is m = 3 agents with n = 40 and n = 60 in Sec. 5.1, n = 50 in Fig. 7 (one column), Large is n = 100 with m = 5. A cell is the average collected reward over the test instances and, in brackets, the gap to the highest average reward of the methods compared in the same table and column, in percent.

| Paper | Method / inference | Small | Medium | Large | Reproduction | Source |
|---|---|---|---|---|---|---|
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | TOP-Former, greedy | 15.779 (0.196%) | 38.295 (0.083%) | 82.788 (0.000%) | 15.779 / 38.295 / 82.788 (official weights, test sets of the README command (seed 1234), regenerated, 10,000 instances, greedy, Medium run on n = 50, as in Fig. 7 and the released checkpoints, 2026-12-23) | Table 1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | PN | 14.512 (8.210%) | 36.094 (5.826%) | 80.214 (3.109%) | not run | Table 1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GPN | 14.625 (7.495%) | 36.315 (5.250%) | 78.873 (4.729%) | not run | Table 1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GAMMA | 15.726 (0.531%) | 38.221 (0.277%) | 81.108 (2.029%) | not run | Table 1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GA | 13.280 (16.003%) | 24.924 (34.970%) | 36.082 (56.416%) | not run | Table 1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | PSO | 15.798 (0.076%) | 16.905 (55.893%) | 25.442 (69.268%) | not run | Table 1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | ACO | 15.800 (0.063%) | 38.327 (0.000%) | 81.387 (1.692%) | not run | Table 1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (15 s) | 14.982 (5.237%) | 19.034 (50.338%) | 9.618 (88.382%) | not run | Table 1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (30 s) | 15.432 (2.391%) | 19.682 (48.647%) | 16.782 (79.729%) | not run | Table 1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (60 s) | 15.810 (0.000%) | 21.547 (43.781%) | 31.535 (61.909%) | not run | Table 1 [^TOPFormer_Fuertes_2025] |

### Setup B: Synthetic TOP instances, uniform random prizes, T = 2

One depot and the places drawn uniformly in the unit square; each prize is drawn at random between 0.01 and 1; time limit T = 2. Small is n = 20 places with m = 2 agents, Medium is m = 3 agents with n = 40 and n = 60 in Sec. 5.1, n = 50 in Fig. 7 (one column), Large is n = 100 with m = 5. A cell is the average collected reward over the test instances and, in brackets, the gap to the highest average reward of the methods compared in the same table and column, in percent.

| Paper | Method / inference | Small | Medium | Large | Reproduction | Source |
|---|---|---|---|---|---|---|
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | TOP-Former, greedy | 8.266 (1.771%) | 20.268 (0.000%) | 43.309 (0.000%) | 8.266 / 20.268 / 43.309 (official weights, test sets of the README command (seed 1234), regenerated, 10,000 instances, greedy, Medium run on n = 50, as in Fig. 7 and the released checkpoints, 2026-12-23) | Table 2 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | PN | 7.662 (8.948%) | 18.613 (8.166%) | 40.157 (7.278%) | not run | Table 2 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GPN | 7.704 (8.449%) | 19.035 (6.083%) | 41.250 (4.754%) | not run | Table 2 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GAMMA | 8.241 (2.068%) | 20.170 (0.484%) | 42.257 (2.429%) | not run | Table 2 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GA | 7.428 (11.729%) | 14.616 (27.886%) | 22.854 (47.230%) | not run | Table 2 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | PSO | 8.225 (2.258%) | 10.371 (48.831%) | 15.376 (64.497%) | not run | Table 2 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | ACO | 8.223 (2.282%) | 19.609 (3.251%) | 41.029 (5.264%) | not run | Table 2 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (15 s) | 7.996 (4.979%) | 10.594 (47.730%) | 4.850 (88.801%) | not run | Table 2 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (30 s) | 8.229 (2.210%) | 10.954 (45.954%) | 8.675 (79.970%) | not run | Table 2 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (60 s) | 8.415 (0.000%) | 11.969 (40.946%) | 18.359 (57.609%) | not run | Table 2 [^TOPFormer_Fuertes_2025] |

### Setup C: Synthetic TOP instances, prizes based on the distance to the depot, T = 2

One depot and the places drawn uniformly in the unit square; each prize is based on the distance of the place from the depot, after Fischetti et al. (1998); time limit T = 2. Small is n = 20 places with m = 2 agents, Medium is m = 3 agents with n = 40 and n = 60 in Sec. 5.1, n = 50 in Fig. 7 (one column), Large is n = 100 with m = 5. A cell is the average collected reward over the test instances and, in brackets, the gap to the highest average reward of the methods compared in the same table and column, in percent.

| Paper | Method / inference | Small | Medium | Large | Reproduction | Source |
|---|---|---|---|---|---|---|
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | TOP-Former, greedy | 8.527 (1.422%) | 19.572 (0.000%) | 41.256 (0.000%) | 8.527 / 19.572 / 41.256 (official weights, test sets of the README command (seed 1234), regenerated, 10,000 instances, greedy, Medium run on n = 50, as in Fig. 7 and the released checkpoints, 2026-12-23) | Table 3 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | PN | 8.068 (6.728%) | 16.422 (16.094%) | 27.750 (32.737%) | not run | Table 3 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GPN | 7.986 (7.676%) | 17.951 (8.282%) | 38.126 (7.587%) | not run | Table 3 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GAMMA | 8.494 (1.803%) | 19.476 (0.490%) | 40.657 (1.452%) | not run | Table 3 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GA | 7.334 (15.214%) | 13.151 (32.807%) | 19.628 (52.424%) | not run | Table 3 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | PSO | 8.650 (0.000%) | 8.868 (54.690%) | 12.534 (69.619%) | not run | Table 3 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | ACO | 8.650 (0.000%) | 19.064 (2.596%) | 37.995 (7.904%) | not run | Table 3 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (15 s) | 8.054 (6.890%) | 8.795 (55.063%) | 4.650 (88.729%) | not run | Table 3 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (30 s) | 8.380 (3.121%) | 9.132 (53.342%) | 8.344 (79.775%) | not run | Table 3 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (60 s) | 8.620 (0.347%) | 10.088 (48.457%) | 14.778 (64.180%) | not run | Table 3 [^TOPFormer_Fuertes_2025] |

### Setup D: VDRPMDPC package-delivery instances with noise augmentation, constant prizes, T = 2

The 14 instances of the VDRPMDPC dataset (Athanasiadis et al., 2023), with coordinates normalized to the unit square, and 35 copies of each whose coordinates are moved by Gaussian noise of standard deviation 0.01: 504 instances. Every place has prize 1 and the time limit is T = 2. Small is n = 20 places with m = 2 agents, Medium is n = 40 and n = 60 with m = 3 (one column), Large is n = 100 with m = 5. A cell is the average collected reward and, in brackets, the gap to the highest average reward of the methods compared in the same table and column, in percent.

| Paper | Method / inference | Small | Medium | Large | Reproduction | Source |
|---|---|---|---|---|---|---|
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | TOP-Former, greedy | 16.458 (0.000%) | 34.889 (12.053%) | 90.917 (2.079%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | PN | 15.236 (7.425%) | 33.910 (14.521%) | 85.688 (7.711%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GPN | 15.681 (4.721%) | 33.112 (16.534%) | 85.861 (7.524%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GAMMA | 16.028 (2.613%) | 36.181 (8.797%) | 88.222 (4.981%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | GA | 15.097 (8.270%) | 27.851 (29.795%) | 47.292 (49.065%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | PSO | 13.792 (16.199%) | 24.167 (39.082%) | 55.757 (39.947%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | ACO | 16.097 (2.193%) | 39.671 (0.000%) | 92.847 (0.000%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (15 s) | 15.444 (6.161%) | 21.375 (46.119%) | 14.326 (84.570%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (30 s) | 15.778 (4.132%) | 22.570 (43.108%) | 31.938 (65.601%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | Gurobi (60 s) | 16.028 (2.613%) | 24.271 (38.819%) | 41.444 (55.363%) | not run | Table 5 [^TOPFormer_Fuertes_2025] |
<!-- generated:end setups-team-op -->

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md).
