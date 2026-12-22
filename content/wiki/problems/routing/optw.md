---
type: problem
title: "Orienteering Problem with Time Windows (OPTW)"
description: "One time-bounded tour that collects the largest total score from optional locations, each with an opening time window."
section: problems
tags: [problems, optw, problem/optw, domain/routing]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-18T23:55:14+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:41:50+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T13:22:54+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:33:58+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T23:55:31+00:00 }
---

# Orienteering Problem with Time Windows (OPTW)

## Definition

Given $n$ locations $v_1, \dots, v_n$, each location $v_i$ has coordinates, a score $r_i$, a time window $[o_i, c_i]$ and a visit
duration $d_i$. A route starts at $v_1$ no earlier than $T_{start}$, ends at $v_n$ no later than $T_{end}$, visits no location twice
and maximizes the sum of the scores of the visited locations. Let $a_j$ be the time of arrival at $v_j$ when it is visited next from
the current location, and $wait_j = \max(0, o_j - a_j)$ the wait until its window opens. A location $v_j$ not yet visited is admissible
when $a_j + wait_j \le c_j$ and $a_j + wait_j + d_j + \Delta_{jn} \le T_{end}$, where $\Delta_{jn}$ is the travel time from $v_j$ to $v_n$.

It differs from the [orienteering problem](prize-collecting.md) in its time windows and visit durations, and from the
[VRPTW](vrptw.md) in having one route, optional locations and a score to maximize.

## What varies between versions

- **Number of routes.** The OPTW has one route. The team version has several routes and is the more general problem.
- **Windows and waiting.** In the definition above the window is hard: arriving late makes a location unavailable. Arriving early
  and waiting until the window opens is allowed.

## Test setups

The kinds of instances used to test methods for this problem include the following. The list is not exhaustive, and this section
gives no size and no number of instances.

- The public benchmark families of the Solomon instances, the Cordeau instances and the Gavalas instances.
- Instances built from the locations and time windows of a benchmark region by sampling the start location, the start and
  end times and the scores of a tourist.

The sizes and instance counts of the processed papers are in their rows in the block below.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-18 by an AI agent. Papers added or changed since: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-optw -->
| Paper | Described in |
|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | its page |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end described-problem-optw -->

<!-- generated:begin problem-optw -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | One tour, start to end node within $[T_{start},T_{end}]$; time windows, visit durations, optional locations; maximize score | Solomon (56, 100 locations), Cordeau (20, 48–288), Gavalas (33 one-day, 100–200); main subset of 28 | Subset of 28, beam 128, gap to ILS on generated tourists: −3.06% / −4.90% / −11.52% (Solomon / Cordeau / Gavalas; negative is better) | One model per region, trained on generated tourists | Secs. 2, 4.1, 5; Table 5.1 [^RLOPTW_Gama_2021] |
<!-- generated:end problem-optw -->

## Results by setup

<!-- generated:begin setups-optw -->
Reported results of the processed papers on this problem, grouped by setup. The Reproduction column holds values measured with this repository's `results.py`, never replacing a reported value.

### Setup A: generated tourists, the paper's 28 instance-regions

Generated tourists per region: a new start location, start and end times and scores on the region's locations and time windows. Reference: iterated local search (ILS). A cell is the mean total score (higher is better) over the instance-regions of one benchmark group, with the reported gap to the reference, which is the mean of per-region gaps and is negative when the method is better than the reference.

| Paper | Method / inference | Solomon (12) | Cordeau (8) | Gavalas (8) | Reproduction | Source |
|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | Model per region, beam 128 | 438.72 (-3.06%) | 266.61 (-4.90%) | 333.80 (-11.52%) | not run (Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).) | Table 5.1 [^RLOPTW_Gama_2021] |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | Model per region, active search + beam 128 | 439.76 (-3.25%) | 267.32 (-5.14%) | 334.50 (-11.73%) | not run (Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).) | Table 5.2 [^RLOPTW_Gama_2021] |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | Global model fine-tuned per region, beam 128 | 437.59 (-2.93%) | 265.60 (-4.55%) | 333.26 (-11.35%) | not run (Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).) | Table 5.3 [^RLOPTW_Gama_2021] |

### Setup B: benchmark instances, the same 28 instance-regions

One instance per region, as published. Reference: the best-known score the paper lists. A cell is the mean total score (higher is better) over the instance-regions of one benchmark group, with the reported gap to the reference, which is the mean of per-region gaps and is negative when the method is better than the reference.

| Paper | Method / inference | Solomon (12) | Cordeau (8) | Gavalas (8) | Reproduction | Source |
|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | Model per region, beam 128 | 571.33 (0.46%) | 418.25 (2.10%) | 313.88 (-0.67%) | not run (Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).) | Table 5.1 [^RLOPTW_Gama_2021] |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | Model per region, active search + beam 128 | 571.00 (0.50%) | 420.25 (1.64%) | 316.12 (-1.67%) | not run (Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).) | Table 5.2 [^RLOPTW_Gama_2021] |
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | Global model fine-tuned per region, beam 128 | 566.08 (1.22%) | 417.62 (2.17%) | 316.75 (-1.43%) | not run (Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).) | Table 5.3 [^RLOPTW_Gama_2021] |

### Setup C: generated tourists, all instance-regions

Generated tourists per region. Reference: ILS. A cell is the mean total score (higher is better) over the instance-regions of one benchmark group, with the reported gap to the reference, which is the mean of per-region gaps and is negative when the method is better than the reference.

| Paper | Method / inference | Solomon (56) | Cordeau (20) | Gavalas (33) | Reproduction | Source |
|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | Global model fine-tuned per region, beam 128 | 487.26 (-2.63%) | 293.99 (-5.08%) | 333.26 (-11.04%) | not run (Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).) | Table 5.4 [^RLOPTW_Gama_2021] |

### Setup D: benchmark instances, all instance-regions

One instance per region. Reference: the best-known score the paper lists. A cell is the mean total score (higher is better) over the instance-regions of one benchmark group, with the reported gap to the reference, which is the mean of per-region gaps and is negative when the method is better than the reference.

| Paper | Method / inference | Solomon (56) | Cordeau (20) | Gavalas (33) | Reproduction | Source |
|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | Global model fine-tuned per region, beam 128 | 607.55 (2.19%) | 482.75 (2.91%) | 311.15 (-0.82%) | not run (Group means were not run here. Released weights exist for pr01 and t101 only (see the paper page, Code).) | Table 5.4 [^RLOPTW_Gama_2021] |
<!-- generated:end setups-optw -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).
