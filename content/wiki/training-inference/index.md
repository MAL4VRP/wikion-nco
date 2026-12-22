# Training & Inference

| Page | Covers |
|---|---|
| [training-schemes.md](training-schemes.md) | Overview: SL / RL / self-improvement taxonomy, detail tags (target source, RL algorithm, baseline), matrix of processed papers |
| [supervised-learning.md](supervised-learning.md) | Training on given targets: target source, loss, optimizer, data — one row per paper |
| [reinforcement-learning.md](reinforcement-learning.md) | RL: algorithm (REINFORCE, A3C, PPO), baseline (critic, exponential, greedy rollout, shared), reward, optimizer, budget — one row per paper |
| [self-improvement.md](self-improvement.md) | Learning from the model's own improved solutions (best samples, search-refined targets) |
| [decoding-strategies.md](decoding-strategies.md) | Inference strategies: greedy, ensemble, sampling, beam search, Active Search, multi-start, augmentation — tags, budgets and trade-offs, one row per paper |
| [code-snippets/index.md](code-snippets/index.md) | Short reference snippets (encoder, pointer decoder, baseline), illustrative and not executed here |

Every processed paper is classified here when it is processed. See also [training environments and rewards](../taxonomy.md#environment) for
what the agent interacts with during training.
