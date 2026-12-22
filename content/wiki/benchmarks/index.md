# Benchmarks

One page per **analyzed benchmark**: a paper whose contribution is a dataset, a library or a measured comparison of
existing methods, and no model of its own (type `benchmark`, `core/rules/wiki-structure.md` section 3). Benchmarks
follow the same human gate as papers and reviews: they enter through the backlog
([`content/meta/backlog.md`](../../meta/backlog.md)) and are analyzed only on an explicit human request, against
their PDF.

Each page carries `kind/benchmark`, one `scope/` tag and at least one `contrib/` tag:

- `contrib/dataset`: instances or an instance generator that it releases;
- `contrib/library`: software that other papers build on (also listed on [`libraries.md`](libraries.md));
- `contrib/results`: its own measured comparison of existing methods.

A benchmark is the source for its own measurements only. What it says about another paper's method is treated like a
review's claim: disagreements are recorded on its page, and the paper page stands. For now benchmarks get no rows on
the datasets table or on the results tables of the problem pages; those rows are planned.

| Key | Title (short) | Contributions | Processed by (date) |
|---|---|---|---|
| [`MAEnvs4VRP_Gama_2026`](MAEnvs4VRP_Gama_2026.md) | MAEnvs4VRP: multi-agent routing environments (Gama et al., INFORMS J. Computing 2026) | `contrib/library`, `contrib/dataset`: multi-agent environments for routing with time windows and multi-task variants, instance generators and sets; speed measured with a random policy | Claude Sonnet 5.5 (`claude-sonnet-5-5`), Claude Code, 2026-12-10 |

## Listed benchmarks

Benchmarks and libraries read against their source that have no page here (`nco/rules/wiki-structure.md` 4.9). Each row
says only what its entry states.

<!-- generated:begin listed-benchmarks -->
| Benchmark | Contributes | Environments | Stated in |
|---|---|---|---|
| [`RL4CO_Berto_2025`](https://arxiv.org/abs/2306.17100v6), no page yet | library, results | [tsp](../problems/routing/tsp.md), [cvrp](../problems/routing/cvrp.md), [vrptw](../problems/routing/vrptw.md), [OVRP](../problems/routing/mtvrp.md), [VRPB](../problems/routing/mtvrp.md), [VRPL](../problems/routing/mtvrp.md), [OVRPTW](../problems/routing/mtvrp.md), [OVRPB](../problems/routing/mtvrp.md), [OVRPL](../problems/routing/mtvrp.md), [VRPBL](../problems/routing/mtvrp.md), [VRPBTW](../problems/routing/mtvrp.md), [VRPLTW](../problems/routing/mtvrp.md), [OVRPBL](../problems/routing/mtvrp.md), [OVRPBTW](../problems/routing/mtvrp.md), [OVRPLTW](../problems/routing/mtvrp.md), [VRPBLTW](../problems/routing/mtvrp.md), [OVRPBLTW](../problems/routing/mtvrp.md), [mtvrp](../problems/routing/mtvrp.md), [op](../problems/routing/prize-collecting.md), [pctsp](../problems/routing/prize-collecting.md), pdp, [jssp](../problems/scheduling/jssp.md), [fjsp](../problems/scheduling/fjsp.md), [ffsp](../problems/scheduling/ffsp.md), dpp, mdpp, flp, max-coverage, [atsp](../problems/routing/atsp.md), mtsp, skill-vrp, smtwtp, [spctsp](../problems/routing/prize-collecting.md) | as listed in arXiv v6, Section 4.1 and Appendix B; the paper counts 27 environments in four areas (routing, scheduling, electronic design automation, graph) and says that ATSP, mTSP, Skill-VRP, SMTWTP and SPCTSP (Appendix B.5) are implemented but not fully benchmarked and not in that count; the 16 VRP variants (including CVRP) are the one multi-task VRP environment of Appendix B.1.6; DPP (Appendix B.3.1) is described, and the paper does not say whether it is in the count. Read: abstract and Sections 1 to 7, Appendix B in full, and Appendices A, C, D and E searched for environment names and counts. |
| [`SVRPBench_Heakl_2025`](https://arxiv.org/abs/2505.21887v2), no page yet | dataset, results | [cvrp](../problems/routing/cvrp.md), [vrptw](../problems/routing/vrptw.md), [svrp](../problems/routing/svrp.md), [MDVRP](../problems/routing/mtvrp.md), [MDVRPTW](../problems/routing/mtvrp.md) | as stated in arXiv v2, Section 5 (opening paragraph): two problem types (CVRP and TWVRP, the source's name in Section 5 for the time-window problem; also written TWCVRP in Table 3 and VRPTW in Appendix D.1) crossed with single or multi depot and single or multi vehicle, all under the stochastic travel times of Section 2 (stated in Section 5.1); MDVRP and MDVRPTW are the multi-depot settings of those two, names the source does not use; Section 3 gives 1-2 depots for small and 2-3 for medium instances and no depot count for large; the RL baselines were trained on single-depot, single-vehicle cases only (Section 5, opening paragraph). Read: full text of arXiv v2 (HTML) including Appendices A to D; figures, the linked repository and the dataset not opened. |

Listed from 2 benchmarks, each read against its source, with no page here.
<!-- generated:end listed-benchmarks -->
