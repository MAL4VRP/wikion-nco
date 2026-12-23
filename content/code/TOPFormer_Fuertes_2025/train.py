"""Training and greedy inference for TOP-Former (Secs. 4.4 and 5.1).

Code reference: TOPFormer_Fuertes_2025 (docs key TOPFormer_Fuertes_2025).

Paper: Fuertes, del-Blanco, Jaureguizar and Garcia, "TOP-Former: A Multi-Agent Transformer Approach for the Team
Orienteering Problem", arXiv 2311.18662v4.
Wiki page: content/wiki/papers/TOPFormer_Fuertes_2025.md (Training environment & reward; Results).

Usage:  python content/code/TOPFormer_Fuertes_2025/train.py --n 20 --n-agents 2 --prize-type const
        python content/code/TOPFormer_Fuertes_2025/train.py --n 10 --epochs 2 --epoch-size 2048 --batch-size 256 \
               --val-size 512   (quick run)

Status: smoke-tested on 2026-12-23 with Python 3.11.15 and PyTorch 2.15.0 on CPU (uv environment of the
repository): every smoke test and a short training run pass (nco/tests/test_code.py). No full training run.
Depends only on PyTorch, NumPy and the standard library.

Upstream licence: MIT (https://github.com/danifuertes/top-former at 8522847), approved by a person 2026-12-23.
Copyright (c) 2018 Wouter Kool (the repository adapts wouterkool/attention-learn-to-route, MIT).
"""

from __future__ import annotations

import argparse
import copy
import dataclasses
import math
import os
import random
import time
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import torch

from env_team_op import PRIZE_TYPES, TeamOPEnv
from model import DecoderCache, ModelConfig, TOPFormer, select_actions


@dataclass
class Args:
    """Hyperparameters of the paper (Sec. 5.1) as defaults, overridable from the command line."""

    n: int = 20  # places
    n_agents: int = 2  # m
    prize_type: str = "const"  # const | unif | dist (Sec. 5.1)
    max_length: float = 2.0  # T
    seed: int = 1234  # NOT STATED: OFFICIAL CODE: utils/options.py at 8522847
    device: str = "cuda" if torch.cuda.is_available() else "cpu"
    d_model: int = 128
    n_heads: int = 8
    n_layers: int = 3
    ff_hidden: int = 512
    tanh_clipping: float = 10.0
    epochs: int = 100
    # NOT STATED: "more than a million" instances per epoch (Sec. 5.1). OFFICIAL CODE: utils/options.py at 8522847.
    epoch_size: int = 1_280_000
    # NOT STATED: "the largest allowed by the GPU memory" (Sec. 5.1). OFFICIAL CODE: args.json of the released
    # checkpoints (the default of utils/options.py is 512).
    batch_size: int = 2048
    lr: float = 1e-4
    lr_decay: float = 1.0  # per epoch; NOT STATED: OFFICIAL CODE: utils/options.py at 8522847
    max_grad_norm: float = 1.0  # NOT STATED: OFFICIAL CODE: utils/options.py at 8522847; 0 = no clipping
    # greedy: Eq. 10, a greedy decoding of the current policy. rollout: a frozen copy, replaced when a paired t-test
    # finds the policy better (item G on the wiki page). OFFICIAL CODE: README and run.py at 8522847 use rollout.
    baseline: str = "rollout"
    bl_alpha: float = 0.05  # significance of the t-test (rollout baseline)
    exp_beta: float = 0.8  # moving average of the first epoch's baseline (rollout baseline)
    val_size: int = 10_000  # Sec. 5.1
    val_seed: int = 4321  # OFFICIAL CODE: README at 8522847
    eval_batch_size: int = 1024
    print_every: int = 100
    save_dir: str = "runs"


def parse_args() -> Args:
    """Read Args from the command line (one flag per field)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    choices = {"prize_type": PRIZE_TYPES, "baseline": ("greedy", "rollout")}
    for f in dataclasses.fields(Args):
        flag = "--" + f.name.replace("_", "-")
        parser.add_argument(flag, type=type(f.default), default=f.default, choices=choices.get(f.name))
    return Args(**vars(parser.parse_args()))


def make_env(args: Args, device: torch.device) -> TeamOPEnv:
    """The environment of the training distribution."""
    return TeamOPEnv(args.n, args.n_agents, args.prize_type, args.max_length, device)


def decode_step(model: TOPFormer, env: TeamOPEnv, cache: DecoderCache) -> torch.Tensor:
    """Log-probabilities of every agent's next node [B, m, N] in the environment's current state."""
    return model.step(cache, env.current, env.remaining(), env.mask())


# wiki: M7
def rollout(
    model: TOPFormer, env: TeamOPEnv, instance: dict[str, torch.Tensor], greedy: bool
) -> tuple[torch.Tensor, torch.Tensor]:
    """All routes of every instance, the agents moving at the same steps (Sec. 4.4).

    Returns (cost [B], sum over steps and agents of the log-probabilities of the actions [B]).
    """
    env.reset(instance)
    cache = model.start(instance)
    logp_sum = env.total.new_zeros(env.total.shape)
    while not env.all_done():
        actions, logp = select_actions(decode_step(model, env, cache), greedy)
        logp_sum = logp_sum + logp.sum(dim=1)  # an agent at the end depot stays there with probability 1
        env.step(actions)
    return env.cost(), logp_sum


@torch.no_grad()
def evaluate(model: TOPFormer, env: TeamOPEnv, dataset: dict[str, torch.Tensor], batch_size: int) -> torch.Tensor:
    """Greedy cost of every instance of a dataset [N], decoded in batches in evaluation mode (Sec. 4.4)."""
    was_training = model.training
    model.eval()
    size = dataset["loc"].size(0)
    costs = [
        rollout(model, env, {k: v[i : i + batch_size] for k, v in dataset.items()}, greedy=True)[0]
        for i in range(0, size, batch_size)
    ]
    model.train(was_training)
    return torch.cat(costs)


def paired_t_test(candidate: torch.Tensor, baseline: torch.Tensor) -> tuple[float, float]:
    """t statistic and one-sided p-value that the candidate's costs are lower, for paired costs [N].

    DEVIATION: the official code uses scipy.stats.ttest_rel; the p-value here takes the normal distribution for
    Student's t, which is close for the 10,000 instances of the baseline set.
    """
    diff = (candidate - baseline).double()
    t = float(diff.mean() / (diff.std() / math.sqrt(diff.numel())))
    return t, 0.5 * math.erfc(-t / math.sqrt(2))


class RolloutBaseline:
    """A frozen copy of the policy, decoded greedily, and its costs on its own set of instances.

    OFFICIAL CODE: utils/reinforce_baselines.py (RolloutBaseline) at 8522847, after Kool et al. (2019).
    """

    def __init__(self, model: TOPFormer, env: TeamOPEnv, args: Args) -> None:
        self.env, self.args = env, args
        self.update(model, epoch=0)

    def update(self, model: TOPFormer, epoch: int) -> None:
        """Copy the policy and draw a new baseline set, so that the policy does not fit one set."""
        self.model, self.epoch = copy.deepcopy(model), epoch
        self.dataset = self.env.generate(self.args.val_size)
        self.costs = evaluate(self.model, self.env, self.dataset, self.args.eval_batch_size)

    def __call__(self, instance: dict[str, torch.Tensor]) -> torch.Tensor:
        """Greedy cost of the frozen copy [B]."""
        return evaluate(self.model, self.env, instance, self.args.eval_batch_size)

    def challenge(self, model: TOPFormer, epoch: int) -> None:
        """Replace the copy when the policy is better on the baseline set (one-sided paired t-test)."""
        candidate = evaluate(model, self.env, self.dataset, self.args.eval_batch_size)
        if candidate.mean() < self.costs.mean():
            t, p = paired_t_test(candidate, self.costs)
            print(f"  baseline challenge: t = {t:.2f}, p = {p:.4f}")
            if p < self.args.bl_alpha:
                self.update(model, epoch)


# wiki: M6
def train_epoch(
    model: TOPFormer, env: TeamOPEnv, optimizer: torch.optim.Optimizer, baseline: Callable | None, args: Args
) -> float:
    """One epoch of REINFORCE on new random instances (Sec. 4.4, Eq. 10). Returns the mean collected prize.

    baseline maps a batch of instances to baseline costs [B]; None means a moving average of the mean cost, the
    first epoch of the rollout baseline (OFFICIAL CODE: utils/reinforce_baselines.py, WarmupBaseline).
    """
    model.train()
    prizes, moving = [], None
    for batch in range(args.epoch_size // args.batch_size):
        instance = env.generate(args.batch_size)
        cost, logp = rollout(model, env, instance, greedy=False)
        if baseline is None:
            mean = cost.mean().detach()
            moving = mean if moving is None else args.exp_beta * moving + (1 - args.exp_beta) * mean
        baseline_cost = moving if baseline is None else baseline(instance)  # [B]
        loss = ((cost - baseline_cost) * logp).mean()
        optimizer.zero_grad()
        loss.backward()
        if args.max_grad_norm > 0:
            torch.nn.utils.clip_grad_norm_(model.parameters(), args.max_grad_norm)
        optimizer.step()
        prizes.append(float(-cost.mean()))
        if (batch + 1) % args.print_every == 0:
            print(f"  batch {batch + 1}: sampled prize {prizes[-1]:.3f}")
    return sum(prizes) / len(prizes)


# ----- entry points (nco/rules/code-rules.md, "Entry points"; nco/tools/model_entry.py) -----
def build_model(args: Args | None = None) -> TOPFormer:
    """The network as main() builds it, from Args() by default."""
    a = args or Args()
    return TOPFormer(ModelConfig(a.d_model, a.n_heads, a.n_layers, a.ff_hidden, a.tanh_clipping))


def example_step(
    model: TOPFormer, args: Args | None = None
) -> tuple[Callable[..., torch.Tensor], tuple[torch.Tensor, ...], str]:
    """The encoder and the first decoding step of every agent on two instances."""
    a = args or Args()
    env = make_env(a, torch.device("cpu"))
    instance = env.generate(2, generator=torch.Generator().manual_seed(0))
    env.reset(instance)

    def step(*tensors: torch.Tensor) -> torch.Tensor:
        depot, loc, prize, current, remaining, mask = tensors
        cache = model.start({"depot": depot, "loc": loc, "prize": prize})
        return model.step(cache, current, remaining, mask)

    inputs = (instance["depot"], instance["loc"], instance["prize"], env.current, env.remaining(), env.mask())
    return step, inputs, "the encoder and the first decoding step of every agent on 2 instances (log-probabilities)"


def main() -> None:
    """Train with REINFORCE (Sec. 5.1); checkpoints go to runs/."""
    args = parse_args()
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = torch.device(args.device)
    run_dir = os.path.join(args.save_dir, f"TOPFormer_Fuertes_2025_{int(time.time())}")
    os.makedirs(run_dir, exist_ok=True)

    env = make_env(args, device)
    val_set = {
        k: v.to(device) for k, v in env.generate(args.val_size, torch.Generator().manual_seed(args.val_seed)).items()
    }
    model = build_model(args).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lambda epoch: args.lr_decay**epoch)
    rollout_baseline = RolloutBaseline(model, env, args) if args.baseline == "rollout" else None

    start = time.time()

    def greedy_baseline(instance: dict[str, torch.Tensor]) -> torch.Tensor:
        return evaluate(model, env, instance, args.eval_batch_size)  # [B]

    for epoch in range(args.epochs):
        # rollout: one warm-up epoch, then the frozen copy (OFFICIAL CODE: run.py at 8522847)
        warmup = args.baseline == "rollout" and epoch == 0
        baseline = rollout_baseline
        if args.baseline == "greedy":
            baseline = greedy_baseline
        elif warmup:
            baseline = None
        prize = train_epoch(model, env, optimizer, baseline, args)
        val = float(-evaluate(model, env, val_set, args.eval_batch_size).mean())
        print(
            f"epoch {epoch}: sampled prize {prize:.3f}, validation greedy prize {val:.3f}, {time.time() - start:.0f}s"
        )
        state = {"model": model.state_dict(), "args": dataclasses.asdict(args), "epoch": epoch}
        torch.save(state, os.path.join(run_dir, "model.pt"))
        if rollout_baseline is not None:
            rollout_baseline.challenge(model, epoch)
        scheduler.step()


if __name__ == "__main__":
    main()
