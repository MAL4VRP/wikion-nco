---
type: concept
title: Libraries
description: Software libraries that the processed papers and benchmarks build on, and which processed pages say so.
section: benchmarks
tags: [benchmarks, libraries, software]
sources:
  - id: MAEnvs4VRP_Gama_2026
    resource: MAEnvs4VRP_Gama_2026.md
    title: "MAEnvs4VRP (Gama et al.)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:00:41+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:11:36+00:00 }
---

# Libraries

Software that processed papers build on. Every benchmark with `contrib/library` has a row in the table below, written by
the build from its page or, when it has none, from its entry in `content/meta/listed-benchmarks.yaml`. This page holds no
model results: those are on the problem pages.

<!-- generated:begin libraries -->
| Library | Paper | Environments |
|---|---|---|
| MAEnvs4VRP | [`MAEnvs4VRP_Gama_2026`](MAEnvs4VRP_Gama_2026.md) | [vrptw](../problems/routing/vrptw.md), [mtvrp](../problems/routing/mtvrp.md), [MDVRPTW](../problems/routing/mtvrp.md), sdvrptw, pcvrptw, pdptw, toptw, cvrpstw, dvrptw, dsvrptw, [cvrp](../problems/routing/cvrp.md), hcvrp-minsum, pcvrp, [team-op](../problems/routing/team-op.md) |
| RL4CO | [`RL4CO_Berto_2025`](https://arxiv.org/abs/2306.17100v6), no page yet | [tsp](../problems/routing/tsp.md), [cvrp](../problems/routing/cvrp.md), [vrptw](../problems/routing/vrptw.md), [OVRP](../problems/routing/mtvrp.md), [VRPB](../problems/routing/mtvrp.md), [VRPL](../problems/routing/mtvrp.md), [OVRPTW](../problems/routing/mtvrp.md), [OVRPB](../problems/routing/mtvrp.md), [OVRPL](../problems/routing/mtvrp.md), [VRPBL](../problems/routing/mtvrp.md), [VRPBTW](../problems/routing/mtvrp.md), [VRPLTW](../problems/routing/mtvrp.md), [OVRPBL](../problems/routing/mtvrp.md), [OVRPBTW](../problems/routing/mtvrp.md), [OVRPLTW](../problems/routing/mtvrp.md), [VRPBLTW](../problems/routing/mtvrp.md), [OVRPBLTW](../problems/routing/mtvrp.md), [mtvrp](../problems/routing/mtvrp.md), [op](../problems/routing/prize-collecting.md), [pctsp](../problems/routing/prize-collecting.md), pdp, [jssp](../problems/scheduling/jssp.md), [fjsp](../problems/scheduling/fjsp.md), [ffsp](../problems/scheduling/ffsp.md), dpp, mdpp, flp, max-coverage, [atsp](../problems/routing/atsp.md), mtsp, skill-vrp, smtwtp, [spctsp](../problems/routing/prize-collecting.md) |
<!-- generated:end libraries -->

## Used by

Hand-written, one line per library, as stated on the processed page (its `## Code repository` section).

- MAEnvs4VRP [^MAEnvs4VRP_Gama_2026] — none stated on a processed page.

[^MAEnvs4VRP_Gama_2026]: [`MAEnvs4VRP_Gama_2026`](MAEnvs4VRP_Gama_2026.md), "What it provides" (Sec. 2–3).
