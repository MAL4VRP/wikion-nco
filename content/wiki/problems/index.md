# Problems

Every processed paper is filed under each combinatorial optimization problem it studies, and gets a row on that
problem's page. The row records its assumptions (fleet model, constraints), its instances and its
reported results. To study a problem, open its page and compare the rows. A problem with no page yet is listed as planned (last row of the table); a page with no processed paper yet says "none yet" in the table below.

Problem pages live in one subfolder per domain: `routing/`, `scheduling/`, `graph-optimization/`, `assignment/` (none
yet) and `packing/`. Each domain folder's `index.md` gives an overview of the domain, its problem pages and its processed papers:
[routing](routing/index.md), [scheduling](scheduling/index.md), [graph optimization](graph-optimization/index.md) and
[packing](packing/index.md). Euclidean vs. non-Euclidean is a geometry category, on the
[taxonomy page](../taxonomy.md#geometry). A new problem page goes in the subfolder of its domain and is named after
its `problem/` tag, or after its family when several tags share it (`prize-collecting.md`).

[taxonomy.md](routing/taxonomy.md) classifies routing problems and papers by their characteristics (network, fleet, demand, time windows, information, objective).

| Page | Problem | Tag |
|---|---|---|
| [tsp.md](routing/tsp.md) | TSP: one closed tour, symmetric Euclidean distances | `problem/tsp` |
| [cvrp.md](routing/cvrp.md) | CVRP: depot, capacity, unsplit demand; one vehicle with reloads (≡ unbounded homogeneous fleet) | `problem/cvrp` |
| [sdvrp.md](routing/sdvrp.md) | SDVRP: split deliveries allowed | `problem/sdvrp` |
| [prize-collecting.md](routing/prize-collecting.md) | OP / PCTSP / SPCTSP: prize collection, nodes optional | `problem/op`, `problem/pctsp`, `problem/spctsp` |
| [optw.md](routing/optw.md) | OPTW: one time-bounded tour over optional locations with time windows, maximize the collected score | `problem/optw` |
| [svrp.md](routing/svrp.md) | Stochastic/dynamic VRP: customers, demands or travel times random or revealed online | `problem/svrp` |
| [knapsack.md](packing/knapsack.md) | 0-1 Knapsack: select items under a capacity (packing) | `problem/knapsack` |
| [mvc.md](graph-optimization/mvc.md) | Minimum Vertex Cover: smallest node set covering all edges (graph) | `problem/mvc` |
| [maxcut.md](graph-optimization/maxcut.md) | Maximum Cut: node set maximizing the cut weight (graph) | `problem/maxcut` |
| [scp.md](graph-optimization/scp.md) | Set Covering: smallest subset covering a universe, as a bipartite graph | `problem/scp` |
| [atsp.md](routing/atsp.md) | ATSP: asymmetric cost matrix, no coordinates | `problem/atsp` |
| [ffsp.md](scheduling/ffsp.md) | Flexible flow shop: jobs through stages of parallel machines, minimum makespan (scheduling) | `problem/ffsp` |
| [fjsp.md](scheduling/fjsp.md) | Flexible job shop: jobs with ordered operations on eligible machines, minimum makespan (scheduling) | `problem/fjsp` |
| [jssp.md](scheduling/jssp.md) | Job shop: jobs with ordered operations on fixed machines, minimum makespan (scheduling) | `problem/jssp` |
| [hcvrp.md](routing/hcvrp.md) | Min-max heterogeneous CVRP: vehicles with different capacities and speeds, minimize the longest route | `problem/hcvrp` |
| [mtvrp.md](routing/mtvrp.md) | Multi-task VRP: one trained model reported on several CVRP variants built from attributes (O, B, MB, L, TW, MD, A), listed per paper in `facets.variants` | `problem/mtvrp` |
| [vrptw.md](routing/vrptw.md) | VRPTW / ACVRPTW: CVRP with a time window on every customer; single-variant results | `problem/vrptw` |
| [team-op.md](routing/team-op.md) | TOP: a team of agents, each with a time-bounded route from a start to an end depot, collect the largest total prize; each place visited at most once | `problem/team-op` |

## Processed papers by problem

<!-- generated:begin papers-by-problem -->
| Page | Processed papers |
|---|---|
| [maxcut.md](graph-optimization/maxcut.md) | none yet |
| [mvc.md](graph-optimization/mvc.md) | none yet |
| [scp.md](graph-optimization/scp.md) | none yet |
| [knapsack.md](packing/knapsack.md) | none yet |
| [atsp.md](routing/atsp.md) | none yet |
| [cvrp.md](routing/cvrp.md) | none yet |
| [hcvrp.md](routing/hcvrp.md) | none yet |
| [mtvrp.md](routing/mtvrp.md) | none yet |
| [optw.md](routing/optw.md) | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) |
| [prize-collecting.md](routing/prize-collecting.md) | none yet |
| [sdvrp.md](routing/sdvrp.md) | none yet |
| [svrp.md](routing/svrp.md) | none yet |
| [team-op.md](routing/team-op.md) | [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) |
| [tsp.md](routing/tsp.md) | none yet |
| [vrptw.md](routing/vrptw.md) | none yet |
| [ffsp.md](scheduling/ffsp.md) | none yet |
| [fjsp.md](scheduling/fjsp.md) | none yet |
| [jssp.md](scheduling/jssp.md) | none yet |
<!-- generated:end papers-by-problem -->

Reported results by setup are in the section "Results by setup" of each problem page, and the [performance pages](../performance/index.md) rank them.
`tests/check_docs.sh` checks that every processed neuro-CO paper has at least one `problem/` tag and
appears on exactly the pages of its problems.
