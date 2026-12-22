"""Tests that every reimplementation in content/code/ runs: smoke tests, tiny training runs, and the static validator.

Usage:  uv run pytest                 (everything)
        uv run pytest -m "not slow"   (smoke tests and validator only)

Each script is run as a subprocess from its own folder, as a user would run it, on the CPU.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
CODE = ROOT / "content" / "code"
FOLDERS = sorted(p for p in CODE.iterdir() if p.is_dir() and not p.name.startswith((".", "__")))
SMOKE = [(f.name, p.name) for f in FOLDERS for p in sorted(f.glob("*.py")) if p.name not in ("train.py", "results.py")]

TRAIN: dict[str, list] = {}
TIMEOUTS: dict[str, int] = {}
for folder in FOLDERS:
    config = json.loads((folder / "train.json").read_text(encoding="utf-8"))
    TRAIN[folder.name] = config["cases"]
    TIMEOUTS[folder.name] = int(config.get("timeout", 1800))


def run(folder: str, script: str, args: list[str], timeout: int) -> subprocess.CompletedProcess:
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="")
    return subprocess.run(
        [sys.executable, script, *args], cwd=CODE / folder, env=env, capture_output=True, text=True, timeout=timeout
    )


@pytest.mark.parametrize("folder,script", SMOKE, ids=[f"{a}/{b}" for a, b in SMOKE])
def test_smoke(folder: str, script: str) -> None:
    """Each environment and model file's own smoke test (feasibility, shapes, masks)."""
    r = run(folder, script, [], timeout=600)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-4000:]


CASES = [(f, i, a) for f, runs in TRAIN.items() for i, a in enumerate(runs)]


@pytest.mark.slow
@pytest.mark.parametrize("folder,i,args", CASES, ids=[f"{f}-{i}" for f, i, _ in CASES])
def test_train_runs(folder: str, i: int, args: list[str], tmp_path: Path) -> None:  # noqa: ARG001 (i: case id)
    """A few training steps on tiny instances must run end to end and write a checkpoint."""
    r = run(folder, "train.py", [*args, "--device", "cpu", "--save-dir", str(tmp_path)], timeout=TIMEOUTS[folder])
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-4000:]
    assert any(tmp_path.rglob("*.pt")), "no checkpoint written"


@pytest.mark.parametrize("folder", [f.name for f in FOLDERS])
def test_entry_points(folder: str) -> None:
    """build_model() and example_step() of train.py run one step for every problem of the folder
    (nco/rules/code-rules.md, "Entry points"), through nco/tools/model_entry.py in a fresh process."""
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="")
    r = subprocess.run(
        [sys.executable, str(ROOT / "nco" / "tools" / "model_entry.py"), str(CODE / folder)],
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-4000:]
    out = json.loads(r.stdout)
    assert out["key"] == folder and out["problems"], out
    for problem, entry in out["problems"].items():
        assert entry["parameters"] > 0 and entry["outputs"] and entry["step"], (problem, entry)


# Folders whose example_step runs a whole forward because the model has no one-step method (its decoding loop is
# inside forward()), with the reason. Adding a folder here is a conscious choice: first look for a one-step method in
# the model, or split its loop into one (a start() and a decode_step() that the loop calls).
WHOLE_FORWARD: dict[str, str] = {}
WHOLE_STEP = re.compile(r"\bwhole\b|decoding loop|rollout loop", re.IGNORECASE)


@pytest.mark.parametrize("folder", [f.name for f in FOLDERS])
def test_example_step_is_one_step(folder: str) -> None:
    """example_step runs one step (encoder plus the first decoding step), not a whole rollout, unless the folder is
    a listed exception (nco/rules/code-rules.md, "Entry points"): a whole rollout cannot be drawn."""
    path = ROOT / "content" / "meta" / "models" / f"{folder}.json"
    if not path.is_file():
        pytest.skip(f"{path.name} missing: test_model_trees_are_current reports it")
    steps = {p: e["step"] for p, e in json.loads(path.read_text(encoding="utf-8"))["problems"].items()}
    whole = {p: s for p, s in steps.items() if WHOLE_STEP.search(s)}
    if folder in WHOLE_FORWARD:
        assert whole, (f"{folder} is listed in WHOLE_FORWARD but its step is one step: remove it from the list", steps)
    else:
        assert not whole, (
            f"{folder}: example_step runs a whole forward; use the model's one-step method, or add "
            "the folder to WHOLE_FORWARD with the reason",
            whole,
        )


def test_model_trees_are_current() -> None:
    """content/meta/models/<key>.json exists for every folder and matches its scripts (nco/tools/model_trees.py
    --check)."""
    r = subprocess.run(
        [sys.executable, str(ROOT / "nco" / "tools" / "model_trees.py"), "--check"], capture_output=True, text=True
    )
    assert r.returncode == 0, r.stdout


def test_every_folder_has_a_training_case() -> None:
    missing = [f.name for f in FOLDERS if not (f / "train.json").is_file()]
    assert not missing, f"missing train.json: {missing}"
    assert sorted(TRAIN) == sorted(f.name for f in FOLDERS)


def test_validator() -> None:
    validator = str(ROOT / "nco" / "tools" / "validate_code.py")
    r = subprocess.run([sys.executable, validator], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
