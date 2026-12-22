"""Write content/meta/models/<key>.json: module tree, parameter counts and example step per code folder.

Each file is the output of nco/tools/model_entry.py for that folder: `boxes`, where each box of the modular
decomposition is implemented (file, qualified name and lines of every `# wiki:` marker, or the reason it has no code);
the model built by train.py's build_model() for every problem of the folder, its modules with the parameters each
owns, the description and output shapes of example_step(), `box_modules` (the module paths of the classes marked with
a box), and `code_sha256`, a hash of the folder's scripts. nco/tests/test_code.py fails when a
folder's scripts no longer match the hash, so the files are regenerated together with the code.

Usage:  uv run python nco/tools/model_trees.py            (all folders)
        uv run python nco/tools/model_trees.py RLOPTW_Gama_2021 (some folders)
        uv run python nco/tools/model_trees.py --check    (exit 1 if any file is missing or stale; writes nothing)
The data-flow drawings (torchview, Graphviz) are not made here: they need software outside the uv environment.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
CODE = ROOT / "content" / "code"
OUT = ROOT / "content" / "meta" / "models"
sys.path.insert(0, str(ROOT))
from nco.tools.model_entry import code_hash  # noqa: E402


def folders(names: list[str]) -> list[Path]:
    all_ = sorted(p for p in CODE.iterdir() if p.is_dir() and not p.name.startswith((".", "__")))
    return [p for p in all_ if not names or p.name in names]


def stale(folder: Path) -> str | None:
    target = OUT / f"{folder.name}.json"
    if not target.exists():
        return "missing"
    if json.loads(target.read_text(encoding="utf-8")).get("code_sha256") != code_hash(folder):
        return "stale (the folder's scripts changed)"
    return None


def generate(folder: Path) -> str:
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="")
    r = subprocess.run(
        [sys.executable, str(ROOT / "nco" / "tools" / "model_entry.py"), str(folder)],
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    if r.returncode != 0:
        raise SystemExit(f"{folder.name}: nco/tools/model_entry.py failed\n{r.stdout[-2000:]}{r.stderr[-4000:]}")
    return render(json.loads(r.stdout))


def render(d: dict) -> str:
    """Indented JSON with one line per module of each tree, so diffs show the modules that changed."""
    one = lambda v: json.dumps(v, ensure_ascii=False)
    lines = ["{", f' "key": {one(d["key"])},', f' "code_sha256": {one(d["code_sha256"])},', ' "boxes": {']
    boxes = list(d["boxes"].items())
    lines += [f"  {one(code)}: {one(es)}{',' if i < len(boxes) - 1 else ''}" for i, (code, es) in enumerate(boxes)]
    lines += [" },", ' "problems": {']
    items = list(d["problems"].items())
    for i, (problem, p) in enumerate(items):
        lines.append(f"  {one(problem)}: {{")
        for k in ("model", "parameters", "step", "outputs", "box_modules"):
            lines.append(f"   {one(k)}: {one(p[k])},")
        lines.append('   "tree": [')
        lines += [f"    {one(m)}{',' if j < len(p['tree']) - 1 else ''}" for j, m in enumerate(p["tree"])]
        lines.append("   ]")
        lines.append("  }" + ("," if i < len(items) - 1 else ""))
    lines += [" }", "}"]
    text = "\n".join(lines) + "\n"
    assert json.loads(text) == d
    return text


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("keys", nargs="*", help="code folders to process (default: all)")
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if any file is missing or stale")
    a = ap.parse_args()
    todo = folders(a.keys)
    if a.check:
        bad = [f"content/meta/models/{f.name}.json: {why}" for f in todo if (why := stale(f))]
        print("\n".join(bad) if bad else f"{len(todo)} model files up to date")
        if bad:
            print("run: uv run python nco/tools/model_trees.py")
        return 1 if bad else 0
    OUT.mkdir(parents=True, exist_ok=True)
    known = {f.name for f in folders([])}
    for old in OUT.glob("*.json"):
        if old.stem not in known:
            old.unlink()
            print(f"removed: {old.relative_to(ROOT).as_posix()}")
    for f in todo:
        (OUT / f"{f.name}.json").write_text(generate(f), encoding="utf-8")
        print(f"written: content/meta/models/{f.name}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
