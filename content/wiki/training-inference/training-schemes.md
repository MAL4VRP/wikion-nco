---
type: training
title: Training schemes
description: Taxonomy of how neural routing solvers are trained — supervised learning, reinforcement learning, self-improvement — with the algorithm and baseline details of every processed paper.
section: training-inference
tags: [training, taxonomy, supervised, rl, self-improvement]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-opus-5-6, at: 2026-12-30T20:32:28+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:10:46+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-30T00:36:26+00:00 }
  - { by: claude-code/claude-opus-5-6#scientific-validator, at: 2026-12-30T20:37:49+00:00 }
---

# Training schemes

Every processed paper is classified by **training paradigm**, with the details specific to that
paradigm. A paper can use more than one paradigm, e.g. a supervised comparison, or a different
algorithm for one problem. Each paradigm has its own comparative page with one row per paper:

| Paradigm | Page | Tag | What is learned from |
|---|---|---|---|
| Supervised learning (SL) | [supervised-learning.md](supervised-learning.md) | `train/supervised` | Target solutions given in advance (from exact solvers, heuristics or reference data) |
| Reinforcement learning (RL) | [reinforcement-learning.md](reinforcement-learning.md) | `train/rl` | A cost/reward signal from the environment, with no target solutions |
| Self-improvement | [self-improvement.md](self-improvement.md) | `train/self-improvement` | The model's own improved solutions, used as new training targets |

## Detail tags

They go in the paper page's frontmatter, next to the paradigm tag.

| Axis | Tags | Meaning |
|---|---|---|
| SL — where targets come from | `sl/exact-solver`, `sl/heuristic-solver`, `sl/reference-data` | Optimal solutions (e.g. Held–Karp, Concorde, Gurobi); approximate/heuristic solutions; human-made reference outputs (non-routing) |
| RL — algorithm | `rl/reinforce`, `rl/a3c`, `rl/ppo`, `rl/dqn`, `rl/preference-optimization` | Monte-Carlo policy gradient with a baseline; asynchronous advantage actor-critic; proximal policy optimization; Q-learning with a neural network, experience replay and a target network (value-based, off-policy); training on which of two sampled solutions is better, not on by how much |
| RL — baseline (variance reduction for REINFORCE) | `baseline/none`, `baseline/exponential`, `baseline/critic`, `baseline/greedy-rollout`, `baseline/shared`, `baseline/not-stated` | none; exponential moving average of costs; learned value network; cost of a greedy rollout of a (frozen) policy; mean over several rollouts of the same instance; the paper uses RL and does not say which baseline (stands alone) |
| Self-improvement — target generation | `si/sampling`, `si/search` | Best of the model's own samples; solutions improved by a search procedure |

Tags that no processed paper uses yet are part of the vocabulary only. Their meanings will be confirmed when a
paper that uses them is processed.

## Matrix of processed papers

<!-- generated:begin training-schemes -->
| Paper | Paradigm | Algorithm / target source | Baseline | Notes |
|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | RL | REINFORCE (Alg. 1) | Mean score of the 32 solutions of the same tourist | Also transfer learning and per-region fine-tuning of a global model (Sec. 4.6) [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | RL | REINFORCE (Eqs. 9-10) | Greedy decoding of the policy (Eq. 10); the code uses a greedy rollout of a frozen copy | Adam, lr $10^{-4}$, 100 epochs |
<!-- generated:end training-schemes -->

`tests/check_docs.sh` checks that every processed paper has a row here and on its paradigm pages, and
that its tags are consistent.

## Training budgets

Optimizer, learning rate, batch size and budget of each processed paper, one row per problem (and size or base model
when they differ), from the papers' `training_summary`. `paper` rows give what the paper states, `code` rows the
official code where it differs; "not stated" means the paper page gives no value. The prose behind each row is on the
paradigm pages and the paper page.

<!-- generated:begin training-budget -->
| Paper | Problems (sizes) | Origin | Optimizer | Learning rate | Batch | Epochs × instances per epoch | Source |
|---|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | OPTW | paper | adam | $10^{-4}$ | 32 | 500,000 × 1 (one generated tourist per step; decayed ×0.96 every 5,000 steps to 1e-5) | Training (Sec. 4.4) [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | TEAM-OP | paper | adam | $10^{-4}$ | not stated | 100 × not stated (more than a million instances generated at random in every epoch) | Sec. 5.1 [^TOPFormer_Fuertes_2025] |
| [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | TEAM-OP | code | adam | $10^{-4}$ | 2,048 | 100 × 1,280,000 (gradient norm clipped at 1.0; rollout baseline; the default batch size of utils/options.py is 512) | args.json of the released checkpoints; utils/options.py [^TOPFormer_Fuertes_2025] |
<!-- generated:end training-budget -->

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md).

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md).
