---
type: concept
title: Modular decomposition of neural CO approaches
description: The wiki's main lens for comparing neural combinatorial optimization methods, breaking each approach into the same eight modules whatever its solver family or problem domain.
section: methods
tags: [methods, taxonomy, decomposition, neuro-co]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:08:18+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:08:47+00:00 }
status: draft
---

# Modular decomposition of neural CO approaches

This is the wiki's main lens for comparing approaches. Every `scope/neuro-co` paper is broken into the same
eight modules, so that one module can be compared across models, families and problem domains.

The eight modules and their grouping are **this wiki's own synthesis**.

## Why modules come first

Family stays useful as a coarse label (`method/` tags), but it does not say what a method is made of.

Autoregressive vs. non-autoregressive generation and supervised vs. reinforcement learning are separate
axes. Modules follow that logic: each design choice is recorded where it happens, independently of the others.

## The modules

| # | Module | Question it answers | What varies | Detail pages |
|---|---|---|---|---|
| M1 | Problem and environment | What are the state, action, transition and reward? | Sparse or dense reward; instance distribution; static or dynamic | [training environments](../taxonomy.md#environment), [problems](../problems/index.md) |
| M2 | Input representation | What does the model see? | Node-level or edge-level input; static or dynamic features | [embeddings](../components/roles/embedding.md) |
| M3 | Architecture components | Which network blocks compute the output? | Sub-modules below | [components](../components/index.md) |
| M3.1 | ↳ Embeddings | How are input features mapped to vectors? | Linear, convolution, none; separate depot or dynamic embeddings; pre-trained with an objective of their own, or learned end-to-end | [embeddings](../components/roles/embedding.md) |
| M3.2 | ↳ Encoder | How is the instance embedded? | None, recurrent, attention, graph; depth; normalization | [encoder](../components/roles/encoder.md) |
| M3.3 | ↳ Decoder | How is the state carried between steps? | Recurrent, context node; glimpses; light or heavy; none for one-shot models | [decoder](../components/roles/decoder.md) |
| M3.4 | ↳ Pointer mechanism | How are scores over candidates computed? | Additive, scaled dot product; clipping; temperature | [pointer mechanism](../components/roles/decision-head.md) |
| M4 | Decision module | What does the learned part output, and which rule does it replace? | See below | [solver-type pages](solver-types/index.md) |
| M5 | Feasibility handling | How are constraints enforced? | Mask (restricted action space), repair, penalty or violation term in the loss, separate feasibility parameters, deferred decisions, exact solver, none | [masking](../components/roles/feasibility.md) |
| M6 | Learning | How are the parameters obtained? | Paradigm (supervised, unsupervised, RL, self-improvement); algorithm; baseline; target source | [training schemes](../training-inference/training-schemes.md) |
| M7 | Search and inference | What happens around the trained model at test time? | Greedy, sampling, beam, Active Search; augmentation; full ML or hybrid | [decoding strategies](../training-inference/decoding-strategies.md) |
| M8 | Composition | How are parts of the problem or several solvers combined? | None, divide and conquer, two-stage, construction plus improvement | [composition](axes.md#composition) |

M3 keeps the component pages as its sub-modules. A model without a block says "none" there, e.g. a model
without an encoder. Masking is a component page too, but it is recorded under M5, because feasibility is not
always handled by a mask. M4 records *what* the model outputs and *which classical rule* it replaces, while
M3 records *how* the network computes it.

## M4 by solver family

M4 is where the families differ most, so its content depends on the family.

| Family | What M4 outputs | Record |
|---|---|---|
| Autoregressive construction | The next element, one step at a time | Decoder state, pointer, appending or insertion |
| Non-autoregressive construction or one-shot prediction | A heatmap or similar output, produced once | Probability or score heatmap; what decodes it |
| Improvement | A change to a complete solution | Which region to change, and how to repair it; learned move or learned operator choice |
| Repeated prediction | Guidance during a search | What is predicted, when, and which algorithm consumes it |
| Inside an exact algorithm | A decision of the solver, such as branching or cut selection | Which decision is learned; whether exactness is kept |

## M1 in detail: training environments

The training environment of each paper, per module M1 (problem and environment); the vocabulary of the
fleet, demand, reward, dynamics and instance values is on the [taxonomy](../taxonomy.md#environment). Every row
traces to the paper page's `## Training environment & reward` section.

<!-- generated:begin training-environments -->
| Paper | Train | Fleet model | Episode (start → end) | State transition | Cost / reward | Instances |
|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | RL (REINFORCE, batch-mean baseline) | Single tour | start node → end node | time advances by travel, wait and visit; admissible set and attention graph recomputed | Total score of the visited locations (maximized) | Tourists generated on the fly for one benchmark region [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | RL (REINFORCE) | Fixed team of $m$ agents, all routes built together (multi-agent, stated) | All agents start at the start depot; ends when every agent has reached the end depot | At each step every agent appends one place or the end depot; positions, remaining times and the visited set are updated | Total prize collected (the loss is its negative, Eq. 9) | Uniform random places and depot in the unit square, generated anew each epoch |
<!-- generated:end training-environments -->

### Instance distributions and sizes

The training and test instances of each paper, from its `environment_summary`: the distribution and sampling facets
([taxonomy](../taxonomy.md#environment)), the training and test sizes and, for capacitated problems, the vehicle
capacity per size.

<!-- generated:begin environment-sizes -->
| Paper | Problems | Distribution | Sampling | Train sizes | Test sizes | Capacity | Source |
|---|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | OPTW | `other-generator` | `on-the-fly` | 48–288 | 48–288 (benchmark regions of 48 to 288 locations, one model per region; new start, times and scores per tourist) | — | Secs. 4.1, 4.2 [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | TEAM-OP | `uniform-unit-square` | `on-the-fly` | not stated | 20 / 35 / 40 / 50 / 60 / 75 / 100 (one depot; m in {2, 3, 4, 5} agents; time limit T in {1.5, 2, 2.5}, T = 2 in the comparisons; validation and test sets of 10,000 instances; VDRPMDPC instances (20, 40, 60, 100 nodes) for testing only) | — | Sec. 5.1; Fig. 8; Tables 1-5 [^TOPFormer_Fuertes_2025] |
<!-- generated:end environment-sizes -->

## Problem domains

Each `scope/neuro-co` paper has at least one `domain/` tag. The values are this wiki's and grow as papers
require.

| Tag | Covers |
|---|---|
| `domain/routing` | TSP, VRP family, orienteering and prize collecting. Also uses the geometry and agent categories and the [routing taxonomy](../problems/routing/taxonomy.md) |
| `domain/scheduling` | Job-shop, flow-shop and similar problems |
| `domain/packing` | Knapsack, bin packing and similar problems |
| `domain/graph-optimization` | Graph problems such as maximum cut, independent set, vertex cover or graph matching |
| `domain/assignment` | Assignment and matching problems, such as the (generalized) assignment problem |
| `domain/mip` | Mixed-integer and integer linear programs in general |
| `domain/sat` | Satisfiability and other logic solving |
| `domain/other` | Any other combinatorial optimization problem |

**Coverage limit.** M4 and M5 may need new values once papers outside routing are processed, which is why this page stays `draft`.

## Paper matrix

One row per `scope/neuro-co` processed paper. Each cell summarizes the paper's own page, which holds the
section and equation references.

<!-- generated:begin modular-decomposition -->
| Paper | Family | M1 Problem | M2 Input | M3.1 Embeddings | M3.2 Encoder | M3.3 Decoder | M3.4 Pointer | M4 Output (replaces) | M5 Feasibility | M6 Learning | M7 Inference | M8 Composition |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | Construct | OPTW | Node: 7 static, 8 dynamic time features | Linear + tanh, 128 | Transformer with recurrent keys and lookahead graph mask, re-run each step | LSTM | Additive, $C\tanh$ with $C=10$ | Next location, appending | Time-window and end-time mask | RL: REINFORCE, batch-mean baseline | Greedy, sampling, beam search, active search | None [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | L2C | TOP with m agents, a shared start and end depot and a time limit; one episode builds all routes, one place per agent per step | Coordinates and prize of each place; coordinates of the two depots; the time limit enters through the remaining time of each agent | Linear projections of the places (coordinates and prize) and of the depots (coordinates) | N = 3 multi-head attention blocks with batch normalization, run once | Per-agent query: projected mean of the node embeddings plus an agent embedding (last node, remaining time); masked multi-head attention over the node embeddings | Masked single-head attention, logits $C\tanh(\cdot)$ with $C = 10$, one softmax per agent | Next place (or end depot) for every agent at every step (replaces the heuristic or the solver) | Mask of visited places and of places from which the end depot cannot be reached in time; agents choose in turn and block the place taken | REINFORCE with a greedy-decoding baseline; Adam, lr $10^{-4}$, 100 epochs | Greedy decoding, one construction | Standalone |
<!-- generated:end modular-decomposition -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md).

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md).
