---
type: concept
title: Taxonomy of VRP characteristics
description: The tags that routing papers use, and the characteristics of the routing problems and papers of this wiki.
section: problems
tags: [problems, taxonomy, vrp]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:10:04+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:10:50+00:00 }
status: stable
---

# Taxonomy of VRP characteristics

This page lists the tags that routing papers use and the characteristics of the routing problems of this wiki.

## Tags

Each tag is recorded in the paper's frontmatter; its values are defined on the [taxonomy](../../taxonomy.md).

| Tag | What it records |
|---|---|
| `fleet/` | The vehicle model of the environment: one tour, one vehicle that may return to the depot any number of times, or several vehicles. |
| `demand/` | Whether a customer's demand is served in one visit or over several. |
| `dynamics/` | Whether the whole instance is known at the start or part of it is revealed during the episode. |
| `reward/` | The cost that is minimized or the reward that is maximized, such as tour length, collected prize or makespan. |
| `distribution/` | How the instances are generated or where they come from, such as a uniform unit square, clusters or real road networks. |
| `sampling/` | Whether fresh training instances are sampled for each batch or drawn from a fixed dataset. |
| `geometry/` | Whether costs are Euclidean distances, an arbitrary or asymmetric cost matrix, or real routing data. |
| `agents/` | Whether one policy takes every decision or several vehicles are modelled as agents with their own state. |

## Problems of this wiki

| Problem | Network | Depot | Vehicles | Capacity / split | Covering | Information |
|---|---|---|---|---|---|---|
| [TSP](tsp.md) | undirected | none | one tour | uncapacitated | all nodes | static |
| [CVRP](cvrp.md) | undirected | single | number of routes free or bounded; see the page | capacitated, no split | all customers | static |
| [SDVRP](sdvrp.md) | undirected | single | number of routes free or bounded; see the page | capacitated, split | all customers | static |
| [OP / PCTSP / SPCTSP](prize-collecting.md) | undirected | single | one tour | uncapacitated; limit on length or minimum prize | subset | static; SPCTSP has stochastic prizes |
| [OPTW](optw.md) | undirected | a start and an end location | one tour | uncapacitated; time windows and an end time | subset | static |
| [Stochastic VRP](svrp.md) | undirected | single | see the page | capacitated | see the page | stochastic, dynamic or both |
| [VRPTW / ACVRPTW](vrptw.md) | undirected or directed (ACVRPTW) | single | number of routes free or bounded; see the page | capacitated, no split; time windows | all customers | static |

The [ATSP](atsp.md), the [HCVRP](hcvrp.md) and the [multi-task VRP](mtvrp.md) are described on their own pages.

## Processed papers

Values describe the models and instances as recorded on each paper page.

<!-- generated:begin routing-taxonomy -->
| Paper | Problems | Network | Vehicles | Objective | Information | Data |
|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md) | OPTW | undirected | one tour | total score (max) | static | benchmark regions with generated tourists [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../../papers/TOPFormer_Fuertes_2025.md) | TOP | undirected | fixed team of $m$ agents | total prize (max) | static | uniform random instances; VDRPMDPC package-delivery instances (test only) |
<!-- generated:end routing-taxonomy -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../../papers/RLOPTW_Gama_2021.md).
