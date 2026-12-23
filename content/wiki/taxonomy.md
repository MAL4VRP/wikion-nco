---
type: axis
title: Taxonomy
description: "The controlled vocabulary of the paper facets (domain, geometry, agent modelling, environment) with their definitions and the papers on each value."
section: taxonomy
tags: [taxonomy, facets, categories, environments]
sources:
  - id: RLOPTW_Gama_2021
    resource: papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:10:04+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:10:49+00:00 }
---

# Taxonomy

Every processed paper is described by **facets** in its page's frontmatter (`facets:`), as fixed in
`nco/rules/wiki-structure.md` section 4. This page defines the values of the facets that classify the problem
and its modelling, and lists the papers on each value; the lists are generated from the facets. Other facets have
their own pages: the [neuro-solver taxonomy](methods/neuro-solver-taxonomy.md) and its [axes](methods/axes.md),
the [problems](problems/index.md) by domain, the [training schemes](training-inference/training-schemes.md) and the
[decoding strategies](training-inference/decoding-strategies.md).

Categories are non-exclusive: a paper studying several problems may carry several values.

## Domain

<!-- generated:begin facet-domains -->
| Value | Papers |
|---|---|
| `routing` | [`RLOPTW_Gama_2021`](papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](papers/TOPFormer_Fuertes_2025.md) |
| `scheduling` | none yet |
| `graph-optimization` | none yet |
| `assignment` | none yet |
| `packing` | none yet |
| `mip` | none yet |
| `sat` | none yet |
| `other` | none yet |
<!-- generated:end facet-domains -->

## Geometry

**Euclidean (`geometry/euclidean`).** The model receives node coordinates, usually drawn uniformly in the unit square, and the cost of an edge is the Euclidean distance between its endpoints. The cost matrix is therefore symmetric and metric, and the model can learn geometry directly from coordinates.

**Non-Euclidean and asymmetric (`geometry/non-euclidean`).** The instance is a cost (distance or travel-time) matrix $C$ whose entries need not come from coordinates, need not be symmetric ($c_{ij}\neq c_{ji}$), and need not satisfy the triangle inequality. Models for this setting must encode the matrix itself rather than node coordinates. [Real-world routing](taxonomy.md#geometry) is a sub-category.

**Real-world routing (`geometry/real-routing`, always with `geometry/non-euclidean`).** Instances come from real maps or operational data: road-network distances, travel times, one-way streets, and so on. Costs are usually asymmetric and may violate the triangle inequality. A paper in this category also carries `geometry/non-euclidean`.

<!-- generated:begin facet-geometry -->
| Value | Papers |
|---|---|
| `euclidean` | [`RLOPTW_Gama_2021`](papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](papers/TOPFormer_Fuertes_2025.md) |
| `non-euclidean` | none yet |
| `real-routing` | none yet |
| `n-a` | none yet |
<!-- generated:end facet-geometry -->

## Agent modelling

**Single-agent (`agents/single`).** A single policy takes every decision. A multi-route solution is built as one sequence: one vehicle returns to the depot and starts a new route (`fleet/single-vehicle-reloads`, see [training environments](taxonomy.md#environment)). For a total-distance objective this is equivalent to an unbounded homogeneous fleet, but it does not model vehicles explicitly.

**Multi-agent (`agents/multi`).** Several vehicles are represented explicitly, each with its own state (position, load, time) and a policy that decides for it. Agents may act in turn or in parallel, and the model must coordinate them, e.g. through communication between agents.

<!-- generated:begin facet-agents -->
| Value | Papers |
|---|---|
| `single` | [`RLOPTW_Gama_2021`](papers/RLOPTW_Gama_2021.md) |
| `multi` | [`TOPFormer_Fuertes_2025`](papers/TOPFormer_Fuertes_2025.md) |
| `n-a` | none yet |
<!-- generated:end facet-agents -->

### Classification of each paper

<!-- generated:begin categories -->
| Paper | Euclidean | Non-Euclidean | Real-world routing | Single-agent | Multi-agent | Notes |
|---|:-:|:-:|:-:|:-:|:-:|---|
| [`RLOPTW_Gama_2021`](papers/RLOPTW_Gama_2021.md) | ● | | | ● | | 2-D Euclidean OPTW. The paper speaks of travel times and of distances (Secs. 2, 4.1); that travel time equals distance is read from the code. |
| [`TOPFormer_Fuertes_2025`](papers/TOPFormer_Fuertes_2025.md) | ● | | | | ● | Euclidean distances and a constant speed shared by the agents (Sec. 3); several agents with their own state, decoded by one centralized network (Secs. 4.3-4.4) |
<!-- generated:end categories -->

## Environment

Neural routing solvers are trained in simulated environments whose assumptions are often only implicit in the
papers. Each paper page records them in a `## Training environment & reward` section and summarizes them with these
values; the per-paper detail (episode, transitions, cost) is the M1 table of the
[modular decomposition](methods/modular-decomposition.md#m1-in-detail-training-environments).

The values go in the paper page's `facets:` (`environment`, `training`); the build writes them into its `tags:` list in a `namespace/value` form.

| Tag                                | Meaning                                                                                                                                                                                                                                                                                                                                                                                                                               |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `train/supervised`                 | Trained to imitate target solutions (log-likelihood loss). No environment reward.                                                                                                                                                                                                                                                                                                                                                     |
| `train/rl`                         | Trained by RL on a cost or reward signal from a simulated environment.                                                                                                                                                                                                                                                                                                                                                                |
| `train/self-improvement`           | Trained on the model's own improved solutions used as targets. The paradigm details (`sl/`, `rl/`, `baseline/`, `si/` tags) are in [training schemes](training-inference/training-schemes.md).                                                                                                                                                                                                                                        |
| `fleet/n-a`                        | Not a vehicle problem (e.g. convex hull, knapsack).                                                                                                                                                                                                                                                                                                                                                                                   |
| `fleet/single-tour`                | One vehicle, one closed tour: TSP, OP, PCTSP.                                                                                                                                                                                                                                                                                                                                                                                         |
| `fleet/single-vehicle-reloads`     | **One vehicle that may return to the depot any number of times**, each return starting a new route with full capacity. Routes are built *sequentially* in one decoding episode, there is no limit on the number of routes, and there is no time or concurrency between routes. For a distance objective this is equivalent to an **unbounded homogeneous fleet** with one route per vehicle. It is not a model of a fixed-size fleet. |
| `fleet/multi-agent`                | Several vehicles act as separate agents (sequentially or simultaneously).                                                                                                                                                                                                                                                                                                                                                             |
| `demand/unsplit`                   | Each customer's demand is served in one visit (mask on demand > remaining load).                                                                                                                                                                                                                                                                                                                                                      |
| `demand/split`                     | A customer may be served over several visits (split delivery).                                                                                                                                                                                                                                                                                                                                                                        |
| `reward/neg-tour-length`           | Cost = total length of the closed tour or tours; reward = −cost.                                                                                                                                                                                                                                                                                                                                                                      |
| `reward/neg-makespan`              | Negative makespan of a schedule (time when the last job finishes)                                                                                                                                                                                                                                                                                                                                                                     |
| `reward/neg-max-route`             | Negative of the longest route cost over the vehicles (min-max routing)                                                                                                                                                                                                                                                                                                                                                                |
| `reward/neg-prize`                 | Cost = −(collected prize), under a hard length limit (OP).                                                                                                                                                                                                                                                                                                                                                                            |
| `reward/length-plus-penalty`       | Cost = tour length + penalties of unvisited nodes, under a minimum-prize constraint (PCTSP/SPCTSP).                                                                                                                                                                                                                                                                                                                                   |
| `reward/served-demand`             | Reward = demand served over time, in an online/dynamic setting.                                                                                                                                                                                                                                                                                                                                                                       |
| `dynamics/deterministic`           | The whole instance is known at the start; transitions are deterministic.                                                                                                                                                                                                                                                                                                                                                              |
| `dynamics/stochastic`              | Part of the instance is revealed during the episode (random prizes, arriving customers).                                                                                                                                                                                                                                                                                                                                              |
| `sampling/on-the-fly`              | Fresh training instances are sampled each batch, rather than drawn from a fixed dataset.                                                                                                                                                                                                                                                                                                                                              |
| `sampling/fixed-dataset`           | Training uses a fixed set of instances generated or collected once (e.g. solver-labelled pairs).                                                                                                                                                                                                                                                                                                                                      |
| `distribution/uniform-unit-square` | Node coordinates drawn i.i.d. uniform in $[0,1]^2$ (or a scaled square).                                                                                                                                                                                                                                                                                                                                                              |
| `distribution/clustered`           | Coordinates drawn around cluster centres (e.g. the DIMACS clustered generator).                                                                                                                                                                                                                                                                                                                                                       |
| `distribution/real-road`           | Costs from real road networks (e.g. OSRM matrices).                                                                                                                                                                                                                                                                                                                                                                                   |
| `distribution/random-matrix`       | A random cost or processing-time matrix with no coordinates.                                                                                                                                                                                                                                                                                                                                                                          |
| `distribution/random-graph`        | Random graphs (Erdős–Rényi, Barabási–Albert) for graph problems.                                                                                                                                                                                                                                                                                                                                                                      |
| `distribution/uniform-features`    | Non-geometric item features drawn uniform (knapsack weights and values).                                                                                                                                                                                                                                                                                                                                                              |
| `distribution/other-generator`     | A paper-specific instance generator, described on the paper page.                                                                                                                                                                                                                                                                                                                                                                     |
| `distribution/benchmark-library`   | Instances from a benchmark library used for training.                                                                                                                                                                                                                                                                                                                                                                                 |

**Convention on signs:** papers usually *minimize* a cost $L(\pi)$ with REINFORCE; "reward" means $-L$.

### Why the fleet assumption matters

- **The single-vehicle-reloads model has no concurrency.** One vehicle with a limited capacity may return to the
  depot to refill at any step, and the routes are built one after the other.
- **The equivalence holds only for this objective.** Under a total-distance objective with identical
  vehicles, it does not matter whether the routes are driven by one vehicle in sequence or by many in
  parallel. It breaks once the problem has a **bounded fleet**, **makespan or time windows**, or
  **heterogeneous vehicles**. Those need a different environment, e.g. a multi-agent environment.
- **"Implicitly unbounded" is an interpretation.** Wiki prose should present it as a reading of the environment, not
  as a quoted claim.

<!-- generated:begin facet-environment -->
| Facet | Value | Papers |
|---|---|---|
| `fleet` | `multi-agent` | [`TOPFormer_Fuertes_2025`](papers/TOPFormer_Fuertes_2025.md) |
| `fleet` | `single-tour` | [`RLOPTW_Gama_2021`](papers/RLOPTW_Gama_2021.md) |
| `reward` | `neg-prize` | [`RLOPTW_Gama_2021`](papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](papers/TOPFormer_Fuertes_2025.md) |
| `dynamics` | `deterministic` | [`RLOPTW_Gama_2021`](papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](papers/TOPFormer_Fuertes_2025.md) |
| `sampling` | `on-the-fly` | [`RLOPTW_Gama_2021`](papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](papers/TOPFormer_Fuertes_2025.md) |
| `distribution` | `other-generator` | [`RLOPTW_Gama_2021`](papers/RLOPTW_Gama_2021.md) |
| `distribution` | `uniform-unit-square` | [`TOPFormer_Fuertes_2025`](papers/TOPFormer_Fuertes_2025.md) |
<!-- generated:end facet-environment -->
