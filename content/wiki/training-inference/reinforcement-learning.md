---
type: training
title: Reinforcement learning
description: RL training of neural routing solvers — algorithm (REINFORCE, A3C, PPO, preference optimization), baseline (critic, exponential, greedy rollout, shared), reward, optimizer and budget.
section: training-inference
tags: [training, rl, train/rl]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-opus-5-6, at: 2026-12-30T20:32:28+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:10:48+00:00 }
  - { by: claude-code/claude-opus-5-6#scientific-validator, at: 2026-12-30T20:37:49+00:00 }
---

# Reinforcement learning

The policy is trained from a **cost/reward signal only**, typically the negative tour length, without
target solutions. Many constructive solvers use **REINFORCE**,
$\nabla J=\mathbb E[(L(\pi)-b(s))\nabla\log p_\theta(\pi|s)]$. The main design choice is the
**baseline** $b(s)$, which reduces gradient variance. See the [training schemes](training-schemes.md)
overview for the tag vocabulary.

## Processed papers

<!-- generated:begin training-rl -->
| Paper | Algorithm | Baseline | Reward / cost | Optimizer & schedule | Data & budget | Notes | Source |
|---|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | REINFORCE (Alg. 1) | Batch-mean score; the batch holds 32 solutions of one generated tourist | Total score | Adam, $10^{-4}$ decayed ×0.96 every 5000 steps to $10^{-5}$; fine-tuning $10^{-5}$ | One tourist per step, generated on the fly; 500,000 steps (fine-tuning 50,000) | The released code adds an entropy bonus (0.01) and gradient clipping (1) | Sec. 4.4; official code [^RLOPTW_Gama_2021] |
| [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | REINFORCE (Eqs. 9-10, Sec. 4.1) | **Greedy rollout**: $b(\alpha)$ is the cost of the greedy routes for the instance (Eq. 10). The code trains with a frozen baseline policy replaced after a paired t-test (`--baseline rollout`) | Negative total prize collected by all agents (Eq. 9) | Adam, lr $10^{-4}$; batch not stated (512 by default in the code, 2048 in the released checkpoints); two Titan Xp GPUs | More than a million random instances generated in every epoch, 100 epochs; validation and test sets of 10,000 instances | Sampling during training, greedy for inference and the baseline (Sec. 4.4) | Secs. 4.1, 4.4, 5.1 [^TOPFormer_Fuertes_2025] |
<!-- generated:end training-rl -->

## Algorithms and baselines

| Term | Role | Definition |
|---|---|---|
| REINFORCE | Algorithm | Monte Carlo policy gradient: sample complete solutions and weight the gradient of their log-probability by the cost minus a baseline. |
| A3C | Algorithm | Asynchronous advantage actor-critic: a policy (actor) and a value network (critic) are trained together, the critic's estimate gives the advantage, and several workers update shared parameters asynchronously. |
| PPO | Algorithm | Proximal policy optimization: a policy-gradient method that limits, by a clipped objective, how far one update moves the policy from the policy that produced the samples. |
| Preference optimization | Algorithm | Sample several solutions of an instance, compare them in pairs by cost, and train the policy to raise the probability of the better one of each pair relative to the other. A preference model gives the probability that one solution is preferred, from the difference of the two log-probabilities under the policy. Only the order of the costs is used, not their size, and there is no baseline. |
| Exponential | Baseline | An exponential moving average of the costs seen during training; it does not depend on the instance. |
| Critic | Baseline | A value network, trained alongside the policy, that predicts the expected cost of the instance. |
| Greedy rollout | Baseline | The cost of the solution that a frozen copy of the model (its best version so far) builds greedily on the same instance; samples that beat it are made more likely. |
| Shared | Baseline | The mean cost of several rollouts of the same instance (for example one per starting node), used as the baseline of each of them. |

## What changes across papers

The algorithm and the baseline of each processed paper are in the *Algorithm* and *Baseline* columns of the
table under [Processed papers](#processed-papers).

[^RLOPTW_Gama_2021]: [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md).

[^TOPFormer_Fuertes_2025]: [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md).
