"""Training and inference for the recurrent Pointer Network on the OPTW (Secs. 4.4-4.6, Algorithms 1 and 2).

Code reference: RLOPTW_Gama_2021 (docs key RLOPTW_Gama_2021).

Paper: Gama and Fernandes, "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows",
arXiv 2011.03647v2.
Wiki page: content/wiki/papers/RLOPTW_Gama_2021.md (Training; Inference / decoding).

Usage:  python content/code/RLOPTW_Gama_2021/train.py --instance-files <region>.txt
        python content/code/RLOPTW_Gama_2021/train.py --n-pois 20 --epochs 200 --print-every 50   (quick run)
        Several comma-separated files train one model on several regions (Sec. 4.6). `--checkpoint <run>.pt
        --epochs 50000 --lr 1e-5 --lr-min 1e-5` fine-tunes (Sec. 4.4).

Status: smoke-tested on 2026-12-10 with Python 3.14.0 and PyTorch 2.15.0 on CPU (uv environment of the repository):
every smoke test and a short training run pass (nco/tests/test_code.py). No full training run.
Depends only on PyTorch, NumPy and the standard library.

Upstream licence: MIT (https://github.com/mustelideos/optw_rl at a21f701), approved by a person 2026-12-10.
Copyright (c) 2020 mustelideos.
"""

from __future__ import annotations

import argparse
import dataclasses
import os
import random
import time
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import torch

from env_optw import OPTWEnv, load_region, random_region
from model import ModelConfig, RecurrentPointerNetwork


@dataclass
class Args:
    """Hyperparameters of the paper (Sec. 4.4) as defaults, overridable from the command line."""

    instance_files: str = ""  # benchmark files, comma separated; empty = one synthetic region of n_pois
    n_pois: int = 20  # size of the synthetic region (DEVIATION: env_optw.random_region)
    score_sampling: str = "uniform"  # uniform | correlated; correlated for Gavalas regions (Sec. 4.2)
    seed: int = 2925  # NOT STATED: OFFICIAL CODE: train_optw_rl.py
    device: str = "cuda" if torch.cuda.is_available() else "cpu"
    d_model: int = 128
    n_heads: int = 8
    n_layers: int = 2
    ff_hidden: int = 256
    tanh_clipping: float = 10.0
    epochs: int = 500_000  # gradient steps, one tourist each
    batch_size: int = 32  # solutions sampled for that tourist
    lr: float = 1e-4
    lr_min: float = 1e-5
    lr_decay: float = 0.96
    lr_decay_every: int = 5000
    # Difference 1 on the wiki page: Alg. 1 has neither term. The official code uses 0.01 and 1.
    beta: float = 0.0  # entropy bonus
    max_grad_norm: float = 0.0  # 0 = no clipping
    val_size: int = 64  # tourists per region (Sec. 4.2)
    val_seed: int = 4321  # NOT STATED: the validation seed
    print_every: int = 2500
    save_every: int = 10_000
    checkpoint: str = ""  # start from these weights (fine-tuning)
    max_beams: int = 128  # Sec. 4.5
    # The two active-search settings are for active_search(), which results.py runs; training ignores them.
    active_search_epochs: int = 128  # Sec. 4.5
    active_search_lr: float = 1e-5  # NOT STATED: OFFICIAL CODE: inference_optw_rl.py
    save_dir: str = "runs"


def parse_args() -> Args:
    """Read Args from the command line (one flag per field)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for f in dataclasses.fields(Args):
        choices = ("uniform", "correlated") if f.name == "score_sampling" else None
        flag = "--" + f.name.replace("_", "-")
        parser.add_argument(flag, type=type(f.default), default=f.default, choices=choices)
    return Args(**vars(parser.parse_args()))


def make_envs(args: Args, device: torch.device) -> list[OPTWEnv]:
    """One environment per training region."""
    correlated = args.score_sampling == "correlated"
    files = [f for f in args.instance_files.split(",") if f]
    regions = [load_region(f) for f in files] or [random_region(args.n_pois, seed=0)]
    return [OPTWEnv(region, device, correlated) for region in regions]


def first_pass(model: RecurrentPointerNetwork, env: OPTWEnv) -> tuple[torch.Tensor, tuple]:
    """Encode every tour before its first choice. Returns (static features [B, n, 7], memory)."""
    static = env.static_features()
    inputs = model.embedding(static, env.dynamic_features())
    h = model.set_encoder(inputs, None, env.attention_graph())
    env.leave_start()
    return static, (h, model.sequence_encoder.start(static.size(0)))


def decode_step(
    model: RecurrentPointerNetwork, env: OPTWEnv, static: torch.Tensor, memory: tuple
) -> tuple[torch.Tensor, tuple]:
    """Log-probabilities of the next node [B, n] for the environment's current state, and the new memory."""
    inputs = (static, env.dynamic_features(), env.attention_graph(), env.mask())
    return model.step(inputs, memory, env.current)


# wiki: M7
def rollout(model: RecurrentPointerNetwork, env: OPTWEnv, inst: dict, greedy: bool) -> tuple:
    """One tour per row of inst. Returns (cost [B], sum of log-probabilities [B], sum of entropies [B])."""
    env.reset(inst)
    static, memory = first_pass(model, env)
    logp_sum = torch.zeros(static.size(0), device=static.device)
    entropy_sum = torch.zeros_like(logp_sum)
    while not env.all_done():
        logp, memory = decode_step(model, env, static, memory)
        action = logp.argmax(-1) if greedy else torch.multinomial(logp.exp(), 1).squeeze(1)
        active = ~env.done
        logp_sum = logp_sum + logp.gather(1, action[:, None]).squeeze(1) * active
        p = logp.exp()
        entropy_sum = entropy_sum - (p * logp.masked_fill(p == 0, 0)).sum(-1) * active
        env.step(action)
    return env.cost(), logp_sum, entropy_sum


def _keep(memory: tuple, index: torch.Tensor) -> tuple:
    h, (hx, cx) = memory
    return h[index], (hx[index], cx[index])


# wiki: M7
@torch.no_grad()
def beam_search(model: RecurrentPointerNetwork, env: OPTWEnv, inst: dict, width: int) -> tuple[float, list[int]]:
    """Keep the `width` most probable partial tours of one instance; return the best finished score and its route.

    Sec. 4.5. OFFICIAL CODE: src/solution_construction.py caps the width by the number of admissible
    (partial tour, node) pairs and takes finished tours out of the beam.
    """
    env.reset(inst)
    static, memory = first_pass(model, env)
    total = torch.zeros(1, device=static.device)
    routes = [[0]]
    best_score, best_route = -1.0, [0]
    while routes:
        logp, memory = decode_step(model, env, static, memory)
        scores = (total[:, None] + logp).masked_fill(~env.mask(), float("-inf")).flatten()
        k = min(width, int(env.mask().sum()))
        total, flat = scores.topk(k)
        parent, node = flat // env.n, flat % env.n
        env.select(parent)
        env.step(node)
        static, memory = static[parent], _keep(memory, parent)
        routes = [[*routes[p], v] for p, v in zip(parent.tolist(), node.tolist(), strict=True)]
        for row in env.done.nonzero().flatten().tolist():
            if float(env.score[row]) > best_score:
                best_score, best_route = float(env.score[row]), routes[row]
        alive = (~env.done).nonzero().flatten()
        env.select(alive)
        static, memory, total = static[alive], _keep(memory, alive), total[alive]
        routes = [routes[row] for row in alive.tolist()]
    return best_score, [0 if v == env.n - 1 else v for v in best_route]


# wiki: M6
def reinforce_step(
    model: RecurrentPointerNetwork, env: OPTWEnv, inst: dict, optimizer: torch.optim.Optimizer, args: Args
) -> float:
    """One REINFORCE update on `batch_size` tours of one tourist (Alg. 1). Returns their mean score."""
    batch = {k: v.expand(args.batch_size, *v.shape[1:]) for k, v in inst.items()}
    cost, logp, entropy = rollout(model, env, batch, greedy=False)
    score = -cost
    advantage = score - score.mean()  # the baseline is the batch mean score (Sec. 4.4)
    loss = -(advantage.detach() * logp + args.beta * entropy).mean()
    optimizer.zero_grad()
    loss.backward()
    if args.max_grad_norm > 0:
        torch.nn.utils.clip_grad_norm_(model.parameters(), args.max_grad_norm)
    optimizer.step()
    return float(score.mean())


# wiki: M7
def active_search(model: RecurrentPointerNetwork, env: OPTWEnv, inst: dict, args: Args) -> tuple[float, list[int]]:
    """Train on the one instance, then beam search (Alg. 2). The model's weights are changed."""
    optimizer = torch.optim.Adam(model.parameters(), lr=args.active_search_lr)
    for _ in range(args.active_search_epochs):
        reinforce_step(model, env, inst, optimizer, args)
    return beam_search(model, env, inst, args.max_beams)


@torch.no_grad()
def mean_greedy_score(model: RecurrentPointerNetwork, envs: list[OPTWEnv], val_sets: list[dict]) -> float:
    """Mean greedy score over the fixed validation tourists of every region (Sec. 4.2)."""
    scores = [-rollout(model, env, inst, greedy=True)[0] for env, inst in zip(envs, val_sets, strict=True)]
    return float(torch.cat(scores).mean())


# ----- entry points (nco/rules/code-rules.md, "Entry points"; nco/tools/model_entry.py) -----
def build_model(args: Args | None = None) -> RecurrentPointerNetwork:
    """The network as main() builds it, from Args() by default."""
    a = args or Args()
    return RecurrentPointerNetwork(ModelConfig(a.d_model, a.n_heads, a.n_layers, a.ff_hidden, a.tanh_clipping))


def example_step(
    model: RecurrentPointerNetwork, args: Args | None = None
) -> tuple[Callable[..., torch.Tensor], tuple[torch.Tensor, ...], str]:
    """The first decoding step on two tourists of the synthetic region."""
    a = args or Args()
    env = make_envs(a, torch.device("cpu"))[0]
    env.reset(env.generate(2, generator=torch.Generator().manual_seed(0)))
    with torch.no_grad():
        static, (h, (hx, cx)) = first_pass(model, env)

    def step(*tensors: torch.Tensor) -> torch.Tensor:
        static, dynamic, graph, mask, previous = tensors
        return model.step((static, dynamic, graph, mask), (previous, (hx, cx)), env.current)[0]

    return (
        step,
        (static, env.dynamic_features(), env.attention_graph(), env.mask(), h),
        "the first decoding step on 2 tourists: set encoder, LSTM and pointer (log-probabilities over nodes)",
    )


# wiki: M6
def main() -> None:
    """Train with REINFORCE (Sec. 4.4); checkpoints go to runs/."""
    args = parse_args()
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = torch.device(args.device)
    run_dir = os.path.join(args.save_dir, f"RLOPTW_Gama_2021_{int(time.time())}")
    os.makedirs(run_dir, exist_ok=True)

    envs = make_envs(args, device)
    val_sets = [env.generate(args.val_size, torch.Generator().manual_seed(args.val_seed)) for env in envs]
    model = build_model(args).to(device)
    if args.checkpoint:
        model.load_state_dict(torch.load(args.checkpoint, map_location=device, weights_only=True)["model"])
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)

    start = time.time()
    for epoch in range(1, args.epochs + 1):
        for group in optimizer.param_groups:
            group["lr"] = max(args.lr * args.lr_decay ** (epoch // args.lr_decay_every), args.lr_min)
        env = random.choice(envs)  # one region per step (Sec. 4.6)
        score = reinforce_step(model, env, env.generate(1), optimizer, args)
        if epoch % args.print_every == 0 or epoch == args.epochs:
            val = mean_greedy_score(model, envs, val_sets)
            print(f"epoch {epoch}: sampled score {score:.1f}, validation greedy score {val:.2f}, "
                  f"{time.time() - start:.0f}s")  # fmt: skip
        if epoch % args.save_every == 0 or epoch == args.epochs:
            state = {"model": model.state_dict(), "args": dataclasses.asdict(args), "epoch": epoch}
            torch.save(state, os.path.join(run_dir, "model.pt"))

    env = envs[0]
    score, route = beam_search(model, env, env.pack(env.region.nodes[None]), args.max_beams)
    print(f"{env.region.name}: beam search score {score:.0f}, route {route}")


if __name__ == "__main__":
    main()
