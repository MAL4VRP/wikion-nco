---
type: problem
title: Job Shop Scheduling Problem (JSSP)
description: Order the operations of jobs on machines, each job following its own route and each machine handling one operation at a time, so that an objective such as the makespan is as small as possible.
section: problems
tags: [problems, jssp, problem/jssp, domain/scheduling]
sources:
  - id: L2D_Zhang_2020
    resource: https://arxiv.org/abs/2010.12367v1
    title: "Learning to Dispatch for Job Shop Scheduling via Deep Reinforcement Learning (Zhang et al.)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:32:46+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Job Shop Scheduling Problem (JSSP)

## Definition

An instance has a set of jobs and a set of $m$ machines. Job $i$ is a chain of $n_i$ operations $O_{i1}, \dots, O_{in_i}$ that
must be done in this order. Operation $O_{ij}$ needs one machine $\mu_{ij}$ for an uninterrupted time $p_{ij} > 0$, its processing
time. A schedule gives every operation a start time $S_{ij} \ge 0$ and a completion time $C_{ij} = S_{ij} + p_{ij}$. It is feasible
when both of these hold:

- the operations of a job follow the job's order: $S_{i,j+1} \ge C_{ij}$ for every job $i$ and every $j < n_i$;
- a machine handles one operation at a time and no operation is interrupted: for any two distinct operations $O_{ij}$ and $O_{kl}$
  with $\mu_{ij} = \mu_{kl}$, either $C_{ij} \le S_{kl}$ or $C_{kl} \le S_{ij}$.

In the classic version the objective is the makespan, the time at which the last operation finishes, which is minimised:

$$C_{\max} = \max_{i,j} C_{ij}.$$

The same instance can be drawn as a disjunctive graph. Its nodes are the operations plus a dummy start node and a dummy terminal
node. A directed arc joins consecutive operations of a job, the start node to the first operation of every job, and the last operation of
every job to the terminal node, and an undirected edge joins every pair of operations that need the same machine. The two dummy nodes have
processing time zero. Giving each undirected edge a direction fixes the order of the operations on every machine. The choice is feasible exactly
when the resulting directed graph has no cycle. Starting every operation as early as the graph allows then gives a schedule, and its
makespan is the length of the longest path from the start node to the terminal node, where the length of a path is the sum of the
processing times of the operations on it. Minimising the makespan therefore means choosing the feasible orientation whose longest
path is shortest.

The size of an instance is given by its number of jobs and its number of machines.

## What varies between versions

- **Objective.** The classic version minimises the makespan. Others minimise the flowtime or the tardiness of the jobs.
- **Extra data.** A release time for each job.
- **What is known in advance.** In the static version all jobs and processing times are known at the start. In dynamic versions jobs
  arrive over time or machines break down.
- **Choice of machine.** In the flexible job shop an operation may run on any machine of a set, so the choice of machine is a decision
  besides the order; see [FJSP](fjsp.md). The flexible flow shop is the special case of the flexible job shop in which the machines are grouped into stages,
  every job visits the stages in the same order, and a stage may offer several machines; see [FFSP](ffsp.md).

## Test setups

The list is not exhaustive. Kinds of instances used to test methods for this problem:

- instances generated at random by a published instance generator, in the shapes (numbers of jobs and machines) needed for training
  and for testing;
- instances from public libraries, such as the Taillard instances and the DMU instances.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`L2D_Zhang_2020`](https://arxiv.org/abs/2010.12367v1).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-jssp -->
| Paper | Described in |
|---|---|
| [`L2D_Zhang_2020`](https://arxiv.org/abs/2010.12367v1) | Section 3 and Section 4.1 |

Listed from 23 papers (2 with a page, 21 without); not a survey.
<!-- generated:end described-problem-jssp -->

<!-- generated:begin problem-jssp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-jssp -->

## Results by setup

<!-- generated:begin setups-jssp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-jssp -->
