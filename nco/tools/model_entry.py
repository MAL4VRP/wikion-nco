"""Build a reimplementation through its entry points and run one example step.

Every content/code/<key>/train.py defines (nco/rules/code-rules.md, "Entry points"):
    build_model(args: Args | None = None) -> torch.nn.Module
    example_step(model, args: Args | None = None) -> (fn, inputs, description)
This script imports one folder's train.py in a fresh process (the folders share module names such as model.py), builds
the model for every problem of the folder (one per env_<problem>.py when Args has a `problem` field, else the default
Args), runs fn(*inputs) once on the CPU without gradients, checks that no output holds NaN or +inf (-inf marks masked
actions), and prints JSON:
the module tree with parameter counts, the step description and the output shapes, plus a hash of the folder's
scripts so a stale copy can be detected.

Usage:  uv run python nco/tools/model_entry.py content/code/RLOPTW_Gama_2021            (JSON on stdout)
Used by nco/tests/test_code.py (every folder, in CI) and nco/tools/model_trees.py (writes
content/meta/models/<key>.json).
"""

from __future__ import annotations

import dataclasses
import hashlib
import importlib
import json
import os
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())


def code_hash(folder: Path) -> str:
    """sha256 of the folder's scripts (name and content), independent of commits and of the checkout's line endings
    (a Windows checkout with core.autocrlf has CRLF; the hash is taken over LF so it matches everywhere)."""
    h = hashlib.sha256()
    for p in sorted(folder.glob("*.py")):
        h.update(p.name.encode() + b"\0" + p.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


def problems(folder: Path, train) -> list[str | None]:
    fields = {f.name for f in dataclasses.fields(train.Args)}
    if "problem" not in fields:
        return [None]
    return [p.stem[len("env_") :] for p in sorted(folder.glob("env_*.py"))]


def tree(model) -> list[dict]:
    """Every module with its class and the number of parameters it owns directly."""
    return [
        {
            "name": name or "(root)",
            "type": type(m).__name__,
            "parameters": sum(p.numel() for p in m.parameters(recurse=False)),
        }
        for name, m in model.named_modules()
    ]


def box_modules(model, boxes: dict) -> dict:
    """For each box marked on a class of model.py, the paths of the modules of that class in this model."""
    classes: dict[str, list[str]] = {}
    for code, entries in boxes.items():
        for e in entries:
            if e.get("file") == "model.py" and "name" in e and "." not in e["name"]:
                classes.setdefault(e["name"], []).append(code)
    out: dict[str, list[str]] = {}
    for name, m in model.named_modules():
        if type(m).__module__ == "model" and type(m).__qualname__ in classes:
            for code in classes[type(m).__qualname__]:
                out.setdefault(code, []).append(name or "(root)")
    return out


def tensors(obj):
    import torch

    if isinstance(obj, torch.Tensor):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from tensors(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from tensors(v)


def run(folder: Path) -> dict:
    sys.path.insert(0, str(folder))  # train.py imports its sibling files
    os.chdir(folder)
    import torch

    torch.manual_seed(0)
    train = importlib.import_module("train")
    for name in ("build_model", "example_step"):
        if not callable(getattr(train, name, None)):
            raise SystemExit(f"{folder.name}/train.py: no `{name}` (nco/rules/code-rules.md, Entry points)")
    sys.path.insert(1, str(ROOT))  # after the code folder, so that its own modules come first
    from nco.tools.code_boxes import parse_folder

    boxes, errors = parse_folder(folder)
    if errors:
        raise SystemExit("\n".join(errors))
    out = {"key": folder.name, "code_sha256": code_hash(folder), "boxes": boxes, "problems": {}}
    for problem in problems(folder, train):
        args = train.Args(problem=problem) if problem else train.Args()
        if hasattr(args, "device"):
            args.device = "cpu"
        model = train.build_model(args)
        if not isinstance(model, torch.nn.Module):
            raise SystemExit(f"{folder.name}: build_model returned {type(model).__name__}, not a torch.nn.Module")
        model.eval()
        fn, inputs, description = train.example_step(model, args)
        if not (callable(fn) and isinstance(inputs, tuple) and isinstance(description, str) and description.strip()):
            raise SystemExit(f"{folder.name}: example_step must return (callable, tuple of inputs, description)")
        with torch.no_grad():
            result = fn(*inputs)
        outs = list(tensors(result))
        if not outs:
            raise SystemExit(f"{folder.name} [{problem}]: the example step returned no tensor")
        # -inf is allowed (masked logits); NaN and +inf are not
        bad = [tuple(t.shape) for t in outs if t.is_floating_point() and (t.isnan().any() or t.isposinf().any())]
        if bad:
            raise SystemExit(f"{folder.name} [{problem}]: non-finite values in step outputs of shape {bad}")
        out["problems"][problem or "default"] = {
            "model": type(model).__name__,
            "parameters": sum(p.numel() for p in model.parameters()),
            "step": description.strip(),
            "outputs": [list(t.shape) for t in outs],
            "tree": tree(model),
            "box_modules": box_modules(model, boxes),
        }
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(json.dumps(run(Path(sys.argv[1]).resolve()), indent=1))
