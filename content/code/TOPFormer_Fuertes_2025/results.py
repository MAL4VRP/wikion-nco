"""Evaluate the released TOP-Former checkpoints on the synthetic test sets (Tables 1-3).

Code reference: TOPFormer_Fuertes_2025 (docs key TOPFormer_Fuertes_2025).
Wiki page: content/wiki/papers/TOPFormer_Fuertes_2025.md (Code repository; Results).

Usage:  python content/code/TOPFormer_Fuertes_2025/results.py --official 1 --prize-type const --setting small
        python content/code/TOPFormer_Fuertes_2025/results.py --official 1 --prize-type all --setting all
        python content/code/TOPFormer_Fuertes_2025/results.py --checkpoint runs/<run>/model.pt --setting small

Weights: with --official 1 the authors' `pretrained.zip` is downloaded from the link in the README of
danifuertes/top-former at 8522847 (a OneDrive share; about 500 MB) into runs/cache/, and the `model` entry of
`top_<prizes><n>/attention_rollout_<m>agents_L2.0/epoch-99.pt` is loaded with strict=True. The checkpoints are pickles
that also hold the training baseline as objects; they are read with a restricted unpickler that rebuilds tensors and
dictionaries only and imports nothing from the file.
Test sets: the 10,000 instances that the README's test command of the official repository draws (generate_data.py,
NumPy, seed 1234, every prize kind and size in one run), drawn here in the same order.
Medium is n = 50 with m = 3, as in the caption of Fig. 7 and the released checkpoints; Sec. 5.1 gives n in {40, 60}
for the medium setting. With n = 50 the three medium values of Tables 1-3 are reproduced.

Status: run on 2026-12-23 (Python 3.11.15, PyTorch 2.15.0, CPU) with the official weights, every prize kind and
setting: the nine TOP-Former values of Tables 1-3 are reproduced to three decimals.

Upstream licence: MIT (https://github.com/danifuertes/top-former at 8522847), approved by a person 2026-12-23.
Copyright (c) 2018 Wouter Kool (the repository adapts wouterkool/attention-learn-to-route, MIT).
"""

from __future__ import annotations

import argparse
import collections
import dataclasses
import http.cookiejar
import json
import os
import pickle
import time
import urllib.request
import zipfile
from dataclasses import dataclass

import numpy as np
import torch

from env_team_op import PRIZE_TYPES, TeamOPEnv
from model import TOPFormer
from train import Args as TrainArgs
from train import build_model, evaluate

SHARE = (
    "https://upm365-my.sharepoint.com/:u:/g/personal/d_fcoiras_upm_es/"
    "ESsdHv4PULNAlN2lqA9bThIBjrzr_rMHZCLqIG7Ar3HkOg?e=ko9IE5"
)  # OFFICIAL CODE: README.md at 8522847
# Setting -> (places, agents) of the test sets and of the released checkpoints (Fig. 7).
SETTINGS = {"small": (20, 2), "medium": (50, 3), "large": (100, 5)}
# Tables 1-3, TOP-Former with greedy decoding: average collected prize (small, medium, large), T = 2.
REPORTED = {
    "const": {"small": 15.779, "medium": 38.295, "large": 82.788},  # Table 1
    "unif": {"small": 8.266, "medium": 20.268, "large": 43.309},  # Table 2
    "dist": {"small": 8.527, "medium": 19.572, "large": 41.256},  # Table 3
}
# OFFICIAL CODE: the test command of the README at 8522847: every prize kind, then these sizes and time limits.
README_SIZES = [n for n in (20, 35, 50, 75, 100) for _ in range(3)]
README_LIMITS = [1.5, 2.0, 2.5] * 5


@dataclass
class Args:
    """Command-line options of the evaluation."""

    official: int = 0  # 1 = download and use the authors' weights
    checkpoint: str = ""  # or a checkpoint written by train.py
    prize_type: str = "const"  # const | unif | dist | all
    setting: str = "small"  # small | medium | large | all
    n_instances: int = 10_000  # Sec. 5.1
    eval_batch_size: int = 1024
    device: str = "cuda" if torch.cuda.is_available() else "cpu"
    cache_dir: str = "runs/cache/TOPFormer_Fuertes_2025"
    out_dir: str = "runs/TOPFormer_Fuertes_2025"


def parse_args() -> Args:
    """Read Args from the command line (one flag per field)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    choices = {"prize_type": (*PRIZE_TYPES, "all"), "setting": (*SETTINGS, "all")}
    for f in dataclasses.fields(Args):
        flag = "--" + f.name.replace("_", "-")
        parser.add_argument(flag, type=type(f.default), default=f.default, choices=choices.get(f.name))
    return Args(**vars(parser.parse_args()))


def download_weights(cache_dir: str) -> str:
    """The released archive in the cache; a OneDrive share sets a cookie on the first request, then serves the file."""
    path = os.path.join(cache_dir, "pretrained.zip")
    if not os.path.exists(path):
        os.makedirs(cache_dir, exist_ok=True)
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        opener.open(SHARE).read()
        with opener.open(SHARE + "&download=1") as response, open(path + ".part", "wb") as f:
            while chunk := response.read(1 << 20):
                f.write(chunk)
        os.replace(path + ".part", path)
    return path


class _Ignored:
    """Stands for any object of the checkpoint other than tensors and dictionaries; keeps nothing."""

    def __init__(self, *args: object, **kwargs: object) -> None:
        pass

    def __setstate__(self, state: object) -> None:
        pass


def load_tensors(archive: zipfile.ZipFile, member: str) -> dict:
    """Unpickle a torch checkpoint inside the archive, rebuilding only tensors and dictionaries."""
    inner = zipfile.ZipFile(archive.open(member))
    pkl = next(name for name in inner.namelist() if name.endswith("data.pkl"))
    root, storages = pkl[: -len("data.pkl")], {}
    dtypes = {"FloatStorage": torch.float32, "LongStorage": torch.int64, "ByteStorage": torch.uint8}

    def rebuild(flat: torch.Tensor, offset: int, size: tuple, stride: tuple, *_: object) -> torch.Tensor:
        return flat.as_strided(size, stride, offset).clone()  # requires_grad, hooks and metadata are dropped

    allowed = {
        ("collections", "OrderedDict"): collections.OrderedDict,
        ("torch._utils", "_rebuild_tensor_v2"): rebuild,
        ("torch._utils", "_rebuild_parameter"): lambda data, *_: data,
    }

    class Unpickler(pickle.Unpickler):
        def find_class(self, module: str, name: str) -> object:
            if module == "torch" and name in dtypes:
                return name
            return allowed.get((module, name), _Ignored)

        def persistent_load(self, pid: tuple) -> torch.Tensor:
            _, kind, key, _, _ = pid
            if key not in storages:
                data = bytearray(inner.read(f"{root}data/{key}"))
                storages[key] = torch.frombuffer(data, dtype=dtypes[kind])
            return storages[key]

    return Unpickler(inner.open(pkl)).load()


def draw_official(rng: np.random.RandomState, size: int, n: int, prize_type: str, limit: float) -> dict:
    """One test set drawn with NumPy as generate_data.py (generate_top_data) draws it. OFFICIAL CODE: at 8522847."""
    depot = rng.uniform(size=(size, 2))
    loc = rng.uniform(size=(size, n, 2))
    if prize_type == "const":
        prize = np.ones((size, n))
    elif prize_type == "unif":
        prize = (1 + rng.randint(0, 100, size=(size, n))) / 100.0
    else:
        distance = np.linalg.norm(depot[:, None, :] - loc, axis=-1)
        prize = (1 + (distance / distance.max(axis=-1, keepdims=True) * 99).astype(int)) / 100.0
    data = {"depot": depot, "loc": loc, "prize": prize, "max_length": np.full(size, limit)}
    return {k: torch.tensor(v, dtype=torch.float32) for k, v in data.items()}  # as the official loader reads them


def test_set(n: int, prize_type: str, size: int) -> dict:
    """The README's test set of n places with T = 2: the sets before it are drawn and dropped, to keep the order."""
    rng = np.random.RandomState(1234)
    for kind in PRIZE_TYPES:
        for graph_size, limit in zip(README_SIZES, README_LIMITS, strict=True):
            data = draw_official(rng, size, graph_size, kind, limit)
            if (kind, graph_size, limit) == (prize_type, n, 2.0):
                return data
    raise ValueError(f"no README test set for n = {n}, prizes {prize_type}, T = 2")


def load_model(args: Args, prize_type: str, setting: str) -> tuple[TOPFormer, int]:
    """The model with the chosen weights, and the number of agents it decodes."""
    trained_n, n_agents = SETTINGS[setting]
    if args.official:
        model = build_model(TrainArgs())
        with zipfile.ZipFile(download_weights(args.cache_dir)) as archive:
            member = f"pretrained/top_{prize_type}{trained_n}/attention_rollout_{n_agents}agents_L2.0/epoch-99.pt"
            model.load_state_dict(load_tensors(archive, member)["model"], strict=True)
    else:
        state = torch.load(args.checkpoint, map_location="cpu", weights_only=True)
        model = build_model(TrainArgs(**{**state["args"], "device": "cpu"}))
        model.load_state_dict(state["model"], strict=True)
        n_agents = state["args"]["n_agents"]
    return model.to(args.device).eval(), n_agents


def main() -> None:
    """Evaluate each chosen prize kind and setting greedily; print Markdown rows and write JSON."""
    args = parse_args()
    if not (args.official or args.checkpoint):
        raise SystemExit("give --official 1 or --checkpoint")
    kinds = PRIZE_TYPES if args.prize_type == "all" else (args.prize_type,)
    settings = tuple(SETTINGS) if args.setting == "all" else (args.setting,)
    out = {"weights": "official" if args.official else args.checkpoint, "torch": torch.__version__, "results": {}}
    for kind in kinds:
        for setting in settings:
            model, n_agents = load_model(args, kind, setting)
            n = SETTINGS[setting][0]
            env = TeamOPEnv(n, n_agents, kind, 2.0, torch.device(args.device))
            data = {k: v.to(args.device) for k, v in test_set(n, kind, args.n_instances).items()}
            start = time.time()
            prize = float(-evaluate(model, env, data, args.eval_batch_size).mean())
            seconds = round(time.time() - start, 1)
            out["results"][f"{kind}-{setting}"] = {"n": n, "agents": n_agents, "prize": prize, "seconds": seconds}
            reported = REPORTED[kind][setting]
            print(f"| {kind} | {setting} (n = {n}, m = {n_agents}) | {prize:.3f} | reported {reported:.3f} |")
    os.makedirs(args.out_dir, exist_ok=True)
    path = os.path.join(args.out_dir, f"results-{int(time.time())}.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("written to", path)


if __name__ == "__main__":
    main()
