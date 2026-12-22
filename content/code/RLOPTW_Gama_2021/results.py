"""Evaluate the reimplementation on the two regions with released weights (Tables B.1 and B.2).

Code reference: RLOPTW_Gama_2021 (docs key RLOPTW_Gama_2021).

Wiki page: content/wiki/papers/RLOPTW_Gama_2021.md (Code repository; Reported results).

Usage:  python content/code/RLOPTW_Gama_2021/results.py --instance t101 --official 1
        python content/code/RLOPTW_Gama_2021/results.py --instance pr01 --official 1 --active-search 1 --generated 64
        python content/code/RLOPTW_Gama_2021/results.py --instance pr01 --official 1 \
                --tourists <optw_rl>/data/generated/pr01/inp_val_uni_samp.pt
        python content/code/RLOPTW_Gama_2021/results.py --checkpoint runs/<run>/model.pt \
                --instance-file <t101.txt>

Weights and instances: with --official 1 the authors' `model_500000.pkl` of pr01 or t101 and the benchmark file are
downloaded from mustelideos/optw_rl at commit a21f701 into runs/cache/ and the weights are mapped onto model.py.
--generated draws tourists with env_optw.py, which follows the paper; they are not the tourists of the paper's tables.
The paper's 64 tourists per region are not released. The official generator writes a set whose beam search means are
the paper's, and --tourists scores such a file: run, in the official repository at a21f701 (it needs pandas < 2, and
with it numpy < 2; run here with Python 3.11), `python generate_instances.py --instance pr01 --sample_type uni_samp
--device cpu` (t101 with corr_samp).

Status: run on 2026-12-10 (Python 3.14.0, PyTorch 2.15.0, CPU) with the official weights, on pr01 and t101: beam
search 308 and 399 on the benchmark instances, the beam scores the official README gives; greedy 306 and 397 and
active search 308 and 399 are this run's own. On 64 tourists drawn by env_optw.py, beam search means 193.78 and
318.20 (paper: 199.64 and 339.16, on other tourists). Run on 2026-12-19 (Python 3.14.0, PyTorch 2.15.0, CPU) with
--tourists on the files of the official generator (Python 3.11.14, PyTorch 2.2.2, seed 2925, --device cpu): beam search
means 199.64 and 339.16, the paper's; greedy 193.61 and 330.64. Checkpoints are
read with weights_only=True (PyTorch's restricted unpickler).

Upstream licence: MIT (https://github.com/mustelideos/optw_rl at a21f701), approved by a person 2026-12-10.
Copyright (c) 2020 mustelideos.
"""

from __future__ import annotations

import argparse
import copy
import dataclasses
import json
import os
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import torch

from env_optw import OPTWEnv, load_region
from model import from_official
from train import Args as TrainArgs
from train import active_search, beam_search, build_model, rollout

COMMIT = "a21f70183b6a92bbfa71fa67b8cbb36b59888dcf"
URL = f"https://raw.githubusercontent.com/mustelideos/optw_rl/{COMMIT}/"
SAMPLING = {"pr01": "uni_samp", "t101": "corr_samp"}  # OFFICIAL CODE: README.md, the two released models
# Table B.1 (benchmark instance) and Table B.2 (mean of 64 generated tourists): beam search, with active search.
REPORTED = {
    "pr01": {"benchmark": (308, 308), "generated": (199.64, 199.48), "ils": (304, 191.72), "best_known": 308},
    "t101": {"benchmark": (399, 399), "generated": (339.16, 339.78), "ils": (387, 320.44), "best_known": 387},
}


@dataclass
class Args:
    """Command-line options of the evaluation."""

    instance: str = "t101"  # pr01 | t101, the released model used with --official 1
    official: int = 0  # 1 = download and use the authors' weights and instance
    checkpoint: str = ""
    instance_file: str = ""
    generated: int = 0  # also evaluate this many generated tourists
    tourists: str = ""  # also evaluate the tourists of this file of the official generate_instances.py
    active_search: int = 0  # 1 = also run active search (slow on CPU)
    active_search_epochs: int = TrainArgs.active_search_epochs
    active_search_lr: float = TrainArgs.active_search_lr
    # With --checkpoint: uniform | correlated tourists for --generated; empty = the region's own scheme.
    score_sampling: str = ""
    seed: int = 4321  # NOT STATED: seed of the generated tourists and of active search
    device: str = "cuda" if torch.cuda.is_available() else "cpu"
    cache_dir: str = "runs/cache/RLOPTW_Gama_2021"
    out_dir: str = "runs/RLOPTW_Gama_2021"


def parse_args() -> Args:
    """Read Args from the command line (one flag per field)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for f in dataclasses.fields(Args):
        choices = {"instance": tuple(SAMPLING), "score_sampling": ("", "uniform", "correlated")}.get(f.name)
        flag = "--" + f.name.replace("_", "-")
        parser.add_argument(flag, type=type(f.default), default=f.default, choices=choices)
    return Args(**vars(parser.parse_args()))


def download(args: Args, path: str) -> str:
    """Fetch one file of the official repository into the cache and return its local path."""
    local = os.path.join(args.cache_dir, os.path.basename(path) if path.startswith("data") else f"{args.instance}.pkl")
    if not os.path.exists(local):
        os.makedirs(args.cache_dir, exist_ok=True)
        urllib.request.urlretrieve(URL + path, local + ".part")
        os.replace(local + ".part", local)
    return local


def default_sampling(region: str) -> str:
    """The paper's scheme for a region: correlated for Gavalas files (t*), as in SAMPLING, else uniform."""
    return "correlated" if region.startswith("t") else "uniform"


def load(args: Args) -> tuple[torch.nn.Module, OPTWEnv]:
    """The model with the chosen weights and the environment of the instance."""
    model = build_model(TrainArgs())
    if args.official:
        sample = SAMPLING[args.instance]
        weights = download(args, f"results/{args.instance}/model_w/model_article_{sample}/model_500000.pkl")
        state = torch.load(weights, map_location="cpu", weights_only=True)
        model.load_state_dict(from_official(state, TrainArgs.n_layers), strict=True)
        path = download(args, f"data/benchmark/{args.instance}.txt")
        correlated = sample == "corr_samp"
    elif args.checkpoint and args.instance_file:
        model.load_state_dict(torch.load(args.checkpoint, map_location="cpu", weights_only=True)["model"])
        path = args.instance_file
        sampling = args.score_sampling or default_sampling(Path(path).stem)
        correlated = sampling == "correlated"
    else:
        raise SystemExit("give --official 1, or --checkpoint with --instance-file")
    return model.to(args.device), OPTWEnv(load_region(path), torch.device(args.device), correlated)


def evaluate(args: Args, model: torch.nn.Module, env: OPTWEnv, instances: list[dict]) -> dict[str, float]:
    """Mean score per decoding over single-row instances."""
    search = dataclasses.replace(
        TrainArgs(),
        device=args.device,
        active_search_epochs=args.active_search_epochs,
        active_search_lr=args.active_search_lr,
    )
    scores = {"greedy": [], "beam search": []}
    if args.active_search:
        scores["active search"] = []
    for inst in instances:
        with torch.no_grad():
            scores["greedy"].append(float(-rollout(model, env, inst, greedy=True)[0][0]))
        scores["beam search"].append(beam_search(model, env, inst, search.max_beams)[0])
        if args.active_search:
            torch.manual_seed(args.seed)
            scores["active search"].append(active_search(copy.deepcopy(model), env, inst, search)[0])
    return {name: sum(values) / len(values) for name, values in scores.items()}


def main() -> None:
    """Score the benchmark instance and any tourists asked for (--generated, --tourists); write JSON and Markdown."""
    args = parse_args()
    model, env = load(args)
    name_of_region = env.region.name
    reported = REPORTED.get(name_of_region, {})
    sets = {"benchmark": [env.pack(env.region.nodes[None])]}
    if args.generated:
        g = torch.Generator().manual_seed(args.seed)
        sets["generated"] = [env.generate(1, g) for _ in range(args.generated)]
    if args.tourists:
        sets["official tourists"] = env.load_tourists(args.tourists)
    out = {"instance": name_of_region, "weights": "official" if args.official else args.checkpoint, "sets": {}}
    out.update({"tourists": args.tourists, "device": args.device, "torch": torch.__version__})
    for name, instances in sets.items():
        start = time.time()
        scores = evaluate(args, model, env, instances)
        out["sets"][name] = {"scores": scores, "n": len(instances), "seconds": round(time.time() - start, 1)}
        row = " | ".join(f"{k} {v:.2f}" for k, v in scores.items())
        paper = reported.get("generated" if name == "official tourists" else name)
        if paper:
            row += " | reported beam {}, active search {}".format(*paper)
        print(f"| {name_of_region} {name} (n={len(instances)}) | {row} |")
    os.makedirs(args.out_dir, exist_ok=True)
    path = os.path.join(args.out_dir, f"results-{name_of_region}-{int(time.time())}.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("written to", path)


if __name__ == "__main__":
    main()
