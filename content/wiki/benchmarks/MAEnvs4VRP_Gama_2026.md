---
type: benchmark
title: "MAEnvs4VRP: Multi-Agent Environments for Vehicle Routing Problems (Gama et al., INFORMS Journal on Computing 2026)"
description: PyTorch library of multi-agent vehicle routing environments with sequential agent decisions, swappable instance, observation, agent-selection and reward modules, and a random-policy speed measurement.
section: benchmarks
tags: [benchmark, kind/benchmark, scope/neuro-co, contrib/library, contrib/dataset, multi-agent, vrptw]
environments: [vrptw, mtvrp, MDVRPTW, sdvrptw, pcvrptw, pdptw, toptw, cvrpstw, dvrptw, dsvrptw, cvrp, hcvrp-minsum, pcvrp, team-op]
sources:
  - id: arxiv
    resource: https://arxiv.org/abs/2411.14411v2
    title: "arXiv:2411.14411v2, 6 Apr 2026 (10 pp.), CC BY 4.0; retrieved 2026-12-10"
    author: "Gama, Cunha, Fuertes, del-Blanco and Fernandes"
  - id: archive
    resource: https://github.com/INFORMSJoC/2025.1211/tree/05d19ea4cfa4c894005deee27feca973d86a00ed
    title: "INFORMSJoC/2025.1211 at commit 05d19ea (library version 0.2.0), MIT license; retrieved 2026-12-10"
  - id: code
    resource: https://github.com/MAL4VRP/maenvs4vrp/tree/4b01c966b2bb516d5c63a8e7221d614cb014e11d
    title: "MAL4VRP/maenvs4vrp at commit 4b01c96 (version 0.3.1, unreleased), MIT license; retrieved 2026-12-10"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-10T23:42:01+00:00 }
source_access: { route: arxiv, licence: CC BY 4.0 }
verified:
  - { by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T23:23:59+00:00 }
  - { by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T23:29:40+00:00 }
  - { by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T23:43:23+00:00 }
analysis_usage:
  - {by: claude-code/claude-sonnet-5-5, at: 2026-12-10T22:40:00+00:00, stage: analysis, source: not reported}
  - {by: claude-code/claude-sonnet-5-5, at: 2026-12-10T23:05:00+00:00, stage: integration, source: not reported}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T23:16:00+00:00, stage: validation, total_tokens: 190177, source: subagent usage report}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T23:23:59+00:00, stage: validation, total_tokens: 66549, source: 'subagent usage reports, 256726 cumulative minus 190177'}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T23:28:33+00:00, stage: validation, total_tokens: 79088, source: 'subagent usage reports, 335814 cumulative minus 256726'}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T23:29:40+00:00, stage: validation, source: not reported}
  - {by: claude-code/claude-sonnet-5-5#scientific-validator, at: 2026-12-10T23:43:23+00:00, stage: validation, total_tokens: 14304, source: 'subagent usage reports, 360362 cumulative minus 346058'}
status: stable
stale_after: 2027-06-10T00:00:00+00:00
---

# Gama et al. — MAEnvs4VRP

> **Scope:** a library of environments for training learned multi-agent solvers of vehicle routing problems. It
> proposes no model of its own and compares no solution quality, so it is a benchmark page, approved by the human on
> 2026-12-10. Contributions: a library (`contrib/library`) and instance generators and instance sets
> (`contrib/dataset`).
>
> **Screening:** read in arXiv v2. Venue: INFORMS Journal on Computing, published online 2026-06-23 (DOI
> 10.1287/ijoc.2025.1211, [Crossref record](https://api.crossref.org/works/10.1287/ijoc.2025.1211), retrieved
> 2026-12-10); the journal version was not read. Code: the journal's archive and the authors' repository, both
> inspected. This page was submitted by one of the paper's authors, and no review by this wiki's maintainers is independent of the authors.
>
> **BibTeX:** `Gama_2026`. Claims about the paper are L1. Those in "Paper vs. implementation consistency" are L2 and
> say whether they were reproduced by running the code or only read.

## What it provides (Sec. 2–3)

| Part | Content |
|---|---|
| Interaction model | Agent Environment Cycle: vehicles act one at a time, so each decision sees the effect of the earlier ones (Sec. 2) |
| Modules | Instance generator, observations, agent selector and reward, each replaceable on its own (Sec. 3.1) |
| Observations | Groups for static node features, dynamic node features, the current agent, the other agents and global features (Sec. 3.1) |
| Agent selectors | Sequential (one vehicle until it is done), smallest current time, and random (Sec. 3.1) |
| Rewards | A reward and a separate penalty at each step, in a dense (every step) or sparse (end of episode) form (Sec. 3.1) |
| Environments | 13: capacitated routing with hard and with soft time windows, dynamic and dynamic-stochastic routing with time windows, team orienteering, pickup and delivery, split delivery, prize collecting, multi-depot, and four multi-task environments (Sec. 3.2). In the archived code all of the single-task ones have time windows (see below) |
| Instances | Random generators, benchmark instance sets and instance augmentation, which at present copies each of $N$ instances $K$ times (Sec. 1, 3.1) |
| Implementation | PyTorch with TensorDict, batched, able to run on GPUs (Sec. 3.2) |

The problems include routing with [time windows](../problems/routing/vrptw.md) and
[multi-task](../problems/routing/mtvrp.md) variants of the [capacitated problem](../problems/routing/cvrp.md).

RL4CO is one of the libraries in its comparison (Table 2.1), and its multi-task
environments follow RouteFinder (Sec. 3.2 cites that work).

## Training environment of the archived code

Read in the archive, in the CVRPTW environment unless said otherwise.

- **Reward.** Dense: minus the travel time of the last move. Sparse: minus the fleet's total travel time, given at the
  end of the episode.
- **Penalty.** At the end of the episode, $-10$ times the sum of the depot distances of the customers still active,
  in ten environments. The multi-depot environment uses $-2$ and sums each customer's distances to every depot. The
  team orienteering and prize-collecting environments return a zero penalty. The paper gives no value.
- **Episode.** A vehicle that returns to the depot is finished; the episode ends when all vehicles are.

## Experimental findings, as reported by the authors

Only simulation speed is measured, with a random policy on version 0.2.0, on an RTX 4090, over 1,000 rollouts of the
CVRPTW, DVRPTW, DSVRPTW and MTVRP environments (Sec. 4).

| Finding | Source |
|---|---|
| With 10 and 25 agents the medians are about 6,100 to 6,300 steps per second from 100 to 1,000 nodes, at batch sizes 256 and 512 (one exception: 25 agents, batch 512, 1,000 nodes, about 5,600) | Fig. 4.1, read from the plot |
| With 100 agents and 1,000 nodes it falls to about 4,300 (batch 256) and 2,900 (batch 512) | Fig. 4.1, read from the plot |

No script producing these timings is available (see [Paper vs. implementation consistency](#paper-vs-implementation-consistency)).
How the runs were done is **TODO: verify against source**.

## Cautions when using this library

| Point | Detail |
|---|---|
| PDPTW in 0.2.0 | A vehicle can return to the depot with a pickup it has not delivered; use the current repository (see below) |
| What the speed figure is | A random policy, with no neural network; it says nothing about solution quality or training time |
| Timing and device | In the archive, `reset` defaults to `device="cpu"` (read). The repository's changelog for 0.3.1 lists fixes to device handling, including the multi-task environments on CUDA (read). Whether this affected Fig. 4.1 is TODO: verify against source |
| Other fixes in 0.3.1 | Its changelog also lists stricter solution validators for the split delivery and dynamic-stochastic environments (read). Whether 0.2.0 has those flaws is TODO: verify against source |
| Other libraries | Table 2.1's statements about other libraries were not checked |

## Code repository

- **Official:** [MAL4VRP/maenvs4vrp](https://github.com/MAL4VRP/maenvs4vrp), MIT. The paper prints
  `github.com/ricgama/maenvs4vrp`, which redirects there (checked 2026-12-10).
- **Archive of the benchmarked version:**
  [INFORMSJoC/2025.1211](https://github.com/INFORMSJoC/2025.1211), version 0.2.0, MIT.

## Paper vs. implementation consistency

Inspected: the archive at `05d19ea` (0.2.0, the version Sec. 4 benchmarks) and the current repository at `4b01c96`
(0.3.1, unreleased). "Reproduced" means run on CPU (Python 3.12, PyTorch 2.15.0, TensorDict 0.15.7, not the versions
the archive pins); "read" means found by reading the code.

### PDPTW: returning to the depot with a load

| Statement | Version | How checked |
|---|---|---|
| After a pickup, the depot is still an allowed action | 0.2.0 | reproduced |
| Returning then deactivates the pending delivery, so the final penalty leaves it out (in the test, $-22.49$ instead of $-30.13$) | 0.2.0 | reproduced |
| The solution validator accepts that route | 0.2.0 | reproduced |
| The depot is not allowed while a delivery is pending | 0.3.1 | reproduced: **fixed** |
| The validator rejects a route that returns with a pending delivery | 0.3.1 | reproduced |

The test was one batch of 10 customers and 3 vehicles, seed 0, with one pickup followed by the depot. The paper does
not discuss this rule. Results obtained with 0.2.0 on PDPTW should not be taken as feasible pickup-and-delivery routes
without checking each route.

### Differences between the paper and the archive

| Paper | Archive (0.2.0) | How checked | Status |
|---|---|---|---|
| Code snippet 3.2 passes `instance_generator`, `obs_builder` and `agent_selector` | Raises `TypeError` in 0.2.0 and 0.3.1: the constructor's names end in `_object` | reproduced | confirmed mismatch |
| Team orienteering, pickup and delivery, split delivery, prize collecting, multi-depot, named without time windows (Sec. 3.2) | `toptw`, `pdptw`, `sdvrptw`, `pcvrptw`, `mdvrptw`: all with time windows, in line with Sec. 1, which says the environments are mainly centred on time windows | read | naming only |
| Two baseline policy models with training code (Sec. 4) | Three training folders under `learning/`, one of them a PPO example with its own network; the archive's README lists two | read | minor |
| Benchmark instance sets for each environment (Sec. 1) | The dynamic-stochastic environment has no benchmark loader | read | confirmed mismatch |
| Same claim | 0.2.0: the DVRPTW benchmark loader looks for `dvrptw/data/benchmark`, which is not shipped, and raises `FileNotFoundError`. 0.3.1: DVRPTW has no benchmark loader; `instances_generator.py` can load saved sets from `dvrptw/data/generated`, but none is shipped, its download method is never called, and the library's [Hugging Face dataset](https://huggingface.co/datasets/MAL4VRP/maenvs4vrp) has no DVRPTW files (revision `79e6bae`, listed 2026-12-10). Running that file as a script writes random validation sets locally | 0.2.0 failure and 0.3.1 failure to load a saved set: reproduced; rest read | confirmed mismatch |
| Same claim | The four multi-task loaders download their instances from the Hugging Face repository `ai4co/routefinder` on first use | reproduced | consistent, but not shipped in the archive |
| Three agent selectors (Sec. 3.1) | The team orienteering environment also has `RoundRobin` | read | minor |
| Step timings for four environments (Fig. 4.1) | No script producing these timings is in the code archive (0.2.0) or the current repository (0.3.1), and the authors do not have it. The current repository has a later step-timing script, `docs/tools/benchmark_step.py` (added 2026-11-03, after arXiv v2), with other settings (by default CVRP and CVRPTW with 20 to 100 customers) | read | TODO: verify against source (how the runs were done) |

Consistent with the paper (read): 13 environment folders, the four modules, the observation groups, augmentation by
copying instances, TensorDict data, and dense and sparse reward classes in every environment.

### The current repository (read, except where said)

- 17 environment folders, plus parallel versions of five of them.
- The baselines are an attention model and 2D-Ptr.
- The dynamic-stochastic environment has no benchmark loader (for DVRPTW, see the table above).

#### Environments added after the paper

These four are in neither the paper nor 0.2.0. They first appear in the repository's history at commit `b791a40`
(2026-07-21), after arXiv v2 and the journal's online publication. None of them has time windows. Rules, rewards and
loaders are read from the code; one random batch of each ran to the end and passed its validator (reproduced). The
problems they add are [capacitated routing](../problems/routing/cvrp.md), heterogeneous capacitated routing with a
total-time objective (this wiki's [HCVRP page](../problems/routing/hcvrp.md) is the min-max problem),
prize-collecting capacitated routing, and team orienteering, whose results this wiki keeps on the
[prize-collecting page](../problems/routing/prize-collecting.md).

| Environment | Problem | Rules | Reward (dense) | Benchmark loader |
|---|---|---|---|---|
| `cvrp` | Capacitated routing | Demands within capacity; a vehicle is finished once back at the depot | Minus travel time; unserved customers penalised | none |
| `hcvrp` | Capacitated routing, heterogeneous fleet | Capacity and speed differ by vehicle; the depot reloads, and two depot visits in a row finish a vehicle | Minus the fleet's total travel time, not the longest route as in this wiki's [min-max HCVRP](../problems/routing/hcvrp.md); unserved customers penalised | downloads from `ai4co/parco` |
| `pcvrp` | Prize-collecting capacitated routing | Customers are optional; capacity and a maximum route duration | Profit minus travel time, no penalty (the library's overview page states the objective as total profit only; its reward page matches the code) | none |
| `top` | Team orienteering | Customers are optional; maximum route duration, no capacity | Profit, no penalty | GTI instances |

### Some borrowed code (archive; not a complete list)

| Part | Source | Licence | How checked |
|---|---|---|---|
| `learning/madyam/policy_net_ma_ac.py` | Adapted from `cpwan/RLOR` (file header) | MIT | read, not compared |
| `learning/ppo/train_ma_ppo.py` | Adapted from CleanRL and a PettingZoo tutorial (file header) | CleanRL: MIT; tutorial: not checked | read, not compared |
| Multi-task instance generators | Adapted from `ai4co/routefinder` and `ai4co/rl4co` (headers) | MIT | read, not compared |
| `utils/utils.py` | `gather_by_index` credits `ai4co/rl4co`; `data_equivalence` is adapted from Gymnasium | MIT | read, not compared |

## Disagreements with the processed papers

None found. The comparison of libraries (Table 2.1) was not checked against the other libraries.

## Stated limitations and future work

Logged as I79 and I80 in [`ideas/from-papers.md`](../ideas/from-papers.md), both from Sec. 3.1: agent selection that
depends on the state or is learned, and geometric augmentations in place of instance copying. Sec. 5 names no further
specific direction.

## Citation

```bibtex
@article{Gama_2026,
 author = {Gama, Ricardo and Cunha, Ricardo and Fuertes, Daniel and del-Blanco, Carlos R. and Fernandes, Hugo L.},
 title = {Multiagent Environments for Vehicle Routing Problems},
 journal = {INFORMS Journal on Computing},
 publisher = {Institute for Operations Research and the Management Sciences (INFORMS)},
 doi = {10.1287/ijoc.2025.1211},
 year = {2026}
}
```
