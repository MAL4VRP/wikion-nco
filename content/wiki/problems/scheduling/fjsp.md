---
type: problem
title: Flexible Job Shop Scheduling Problem (FJSP)
description: A scheduling problem in which every operation of every job is processed on one machine chosen from a set of eligible machines, and the operations of a job follow a fixed order.
section: problems
tags: [problems, fjsp, problem/fjsp, domain/scheduling]
sources:
  - id: MACSIM_Luttmann_2025
    resource: https://arxiv.org/abs/2510.12273v1
    title: "Multi-Action Self-Improvement for Neural Combinatorial Optimization (Luttmann and Xie)"
    listed: true
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-19T14:38:17+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-12T21:56:19+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-19T14:41:44+00:00 }
---

# Flexible Job Shop Scheduling Problem (FJSP)

## Definition

Jobs are processed on machines. Each job is a chain of operations that must be carried out in a given order. Each
operation may be processed on any machine of its own set of eligible machines, and its processing time depends on the
machine that is used. Two decisions are involved: which eligible machine processes each operation (routing), and when each
operation starts, which fixes the order of the operations on every machine (sequencing).

**Data.**

- A finite set $J$ of at least one job and a finite set $M$ of machines.
- Job $j \in J$ is the sequence of operations $o_{j,1}, \dots, o_{j,n_j}$, with $n_j \ge 1$. $O$ is the set of all the
  operations of all the jobs.
- Each operation $o \in O$ has a non-empty set $M_o \subseteq M$ of eligible machines and, for each $m \in M_o$, a
  positive processing time $p_{o,m}$.

**Schedule.** A schedule is a pair $(\mu, s)$: a machine $\mu(o) \in M_o$ and a start time $s_o \ge 0$ for each operation
$o \in O$. The completion time of $o$ is $C_o = s_o + p_{o,\mu(o)}$: an operation runs without interruption on its
machine from its start to its completion. The schedule is feasible when

$$
s_{o_{j,k+1}} \ge C_{o_{j,k}} \quad \text{for every } j \in J \text{ and every } k \text{ with } 1 \le k < n_j,
\tag{A}
$$

so that the operations of a job follow their order, and

$$
C_o \le s_{o'} \ \text{ or } \ C_{o'} \le s_o \quad \text{for all distinct } o, o' \in O \text{ with } \mu(o) = \mu(o'),
\tag{B}
$$

so that a machine processes one operation at a time.

**Objective.** The makespan of a schedule is $C_{\max} = \max_{o \in O} C_o$. The task is to find a feasible schedule that
minimises the makespan.

**Related problems.** Every instance of the job shop problem with the makespan objective ([JSSP](jssp.md)) is an
instance of the FJSP in which every set $M_o$ consists of the single machine that is given in advance for the operation
$o$. Every instance of the flexible flow shop problem ([FFSP](ffsp.md)) in which the machines are divided into stages, every job has exactly one operation at each stage, and
every job passes the stages in the same order, is an instance of the FJSP in which the eligible machines of an operation
are the machines of its stage.

## What varies between versions

- **Flexibility.** Instances differ in how many operations have more than one eligible machine.

## Test setups

The kinds of instances below are not an exhaustive list.

- Synthetic instances, produced by a generation scheme and its parameters.
- Instances from public libraries, for example the Brandimarte instances and the Hurink instances. The Hurink instances
  come in groups, called edata, rdata and vdata, which differ in machine flexibility.

## Papers

<!-- generated:begin text-check -->
Text last checked 2026-12-19 by an AI agent. Papers added or changed since: [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1).
<!-- generated:end text-check -->

<!-- generated:begin described-problem-fjsp -->
| Paper | Described in |
|---|---|
| [`MACSIM_Luttmann_2025`](https://arxiv.org/abs/2510.12273v1) | Section 5.1 and Appendix C.1 |

Listed from 22 papers (1 with a page, 21 without); not a survey.
<!-- generated:end described-problem-fjsp -->

<!-- generated:begin problem-fjsp -->
| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |
|---|---|---|---|---|---|
<!-- generated:end problem-fjsp -->

## Results by setup

<!-- generated:begin setups-fjsp -->
No processed paper reports results on this problem yet.
<!-- generated:end setups-fjsp -->
