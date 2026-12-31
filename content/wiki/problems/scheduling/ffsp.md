---
type: problem
title: Flexible Flow Shop Problem (FFSP)
description: The flexible flow shop problem asks for a schedule of jobs through a fixed sequence of stages, each with parallel machines, that finishes all jobs as early as possible.
section: problems
tags: [problems, ffsp, problem/ffsp, domain/scheduling]
sources:
  - id: MatNet_Kwon_2021
    resource: https://arxiv.org/abs/2106.11113v2
    title: "Matrix Encoding Networks for Neural Combinatorial Optimization (Kwon et al.)"
    listed: true
  - id: MACSIM_Luttmann_2025
    resource: https://arxiv.org/abs/2510.12273v1
    title: "Multi-Action Self-Improvement for Neural Combinatorial Optimization (Luttmann and Xie)"
    listed: true
  - id: PO_Pan_2025
    resource: https://arxiv.org/abs/2505.08735v1
    title: "Preference Optimization for Combinatorial Optimization Problems (Pan et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:56:19+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Flexible Flow Shop Problem (FFSP)

## Definition

The flexible flow shop problem, also called the hybrid flow shop problem, has $N \ge 1$ jobs and $S \ge 1$ stages that every
job passes through in the same order, stage $1$ first and stage $S$ last. Stage $i$ has a finite non-empty set $M_i$ of
parallel machines, and the sets $M_1, \dots, M_S$ are pairwise disjoint. Each job has exactly one operation in each stage.
That operation is processed without interruption by exactly one machine of the stage. If job $j$ is processed in stage $i$ by
machine $k \in M_i$, it takes the time $p_{ijk} > 0$. A machine processes at most one operation at a time, and the operation
of a job in stage $i$ cannot start before its operation in stage $i-1$ has finished.

A schedule gives each operation $(i, j)$ a machine $k_{ij} \in M_i$ and a start time $s_{ij} \ge 0$. With the completion time

$$C_{ij} = s_{ij} + p_{i j k_{ij}},$$

a schedule is feasible when both of the following hold:

- $s_{ij} \ge C_{i-1,j}$ for every job $j$ and every stage $i \ge 2$;
- for every stage $i$ and all jobs $j \ne l$ with $k_{ij} = k_{il}$, either $C_{ij} \le s_{il}$ or $C_{il} \le s_{ij}$.

The makespan of a feasible schedule is the time at which the last job leaves the last stage,

$$C_{\max} = \max_{j} C_{S j}.$$

The task is to find a feasible schedule whose makespan is as small as possible.

A schedule can also be given by the machine of every operation and the order in which each machine processes its
operations. For any such choice, starting every operation as soon as its predecessors allow (the previous operation on its
machine and the job's operation in the previous stage) gives a feasible schedule, and its makespan is at most that of any
feasible schedule that has the same machines and the same orders.

## What varies between versions

- **The machines of a stage.** In the identical-machine version the time does not depend on the machine, $p_{ijk} = p_{ij}$
  for all $k \in M_i$. In the unrelated-machine version the times of a job on the machines of a stage are unrelated numbers.
- **The number of machines per stage.** It may be the same in every stage or differ from stage to stage. Some definitions
  require $S \ge 2$ and $|M_i| \ge 2$ for every stage $i$; the definition above does not. With $|M_i| = 1$ for every stage
  the problem is the flow shop problem, the special case of the [job shop problem](jssp.md) in which every job visits every
  machine once, in the same order. With $S = 1$ it is scheduling on parallel machines.
- **Relation to the flexible job shop.** The FFSP is the special case of the [flexible job shop problem](fjsp.md) in which
  every job has one operation per stage, the stages come in the same order for all jobs, and the machines allowed for an
  operation are exactly the machines of its stage.

## Test setups

This list names kinds of instances only and is not exhaustive.

- Randomly generated instances in which the processing time of each job on each machine of each stage is drawn
  at random (unrelated machines).
- Sets of generated instances that differ in the number of jobs, or in the number of machines per stage.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1), [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2), [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-ffsp -->
| Paper | Described in |
|---|---|
| [`MatNet_Kwon_2021`](https://arxiv.org/abs/2106.11113v2) | Section 5 and Appendix G |
| [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1) | Section 5.1 and Appendix C.2 |
| [`PO_Pan_2025`](https://arxiv.org/abs/2505.08735v1) | Section 4 and Appendix A.4 |

Listed from 25 papers (2 with a page, 23 without); not a survey.
<!-- generated:end described-problem-ffsp -->

<!-- generated:begin problem-ffsp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-ffsp -->

## Results by setup

<!-- generated:begin setups-ffsp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-ffsp -->
