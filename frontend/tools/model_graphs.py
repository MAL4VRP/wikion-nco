"""Draw the data flow of each reimplementation with torchview, as SVG, for the paper page's linked view.

What it does: for every code folder it builds the model with the folder's own `build_model()` and runs the folder's own
`example_step()` (nco/rules/code-rules.md, "Entry points") through torchview and Graphviz. There is no
per-paper wrapper in this file: a new paper needs nothing here. One problem per folder is drawn (`tsp` when the folder has
it, otherwise the first). The SVGs go to frontend/model-data/graphs/ and a description to frontend/model-data/model-graphs.json.

What it is not: it is this repository's reimplementation, one step (whatever the folder's `example_step` runs), not a whole
tour. A part of the model that does not depend on the input tensor is not drawn by torchview, so each graph is checked:
every leaf module that ran must appear in the drawing, and the ones that do not are recorded as `missing`.

Run from the repository root:  uv run --with torchview python frontend/tools/model_graphs.py [key ...]
(needs Graphviz's `dot` on the PATH; torchview is installed for this run only, not into the repository's environment)
"""
import dataclasses
import datetime
import importlib
import json
import re
import subprocess
import sys
from pathlib import Path

import torch
from torch import nn
from torchview import draw_graph

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / "content" / "code"
OUT_DIR = ROOT / "frontend" / "model-data"
GRAPHS = OUT_DIR / "graphs"
CPU = torch.device("cpu")
DEPTH = 2


class folder_on_path:
    """Import <key>/train.py in isolation (the folders share module names such as `model`)."""
    def __init__(self, key):
        self.folder = CODE / key
        self.names = {p.stem for p in self.folder.glob("*.py")}

    def __enter__(self):
        for n in self.names:
            sys.modules.pop(n, None)
        sys.path.insert(0, str(self.folder))
        return importlib.import_module("train")

    def __exit__(self, *exc):
        sys.path.remove(str(self.folder))
        for n in self.names:
            sys.modules.pop(n, None)


def pick_problem(key):
    """`tsp` when the folder has it, otherwise the first problem of content/meta/models/<key>.json."""
    return "tsp" if "tsp" in names_of(key) else names_of(key)[0]


def names_of(key):
    return list(json.loads((ROOT / "content" / "meta" / "models" / f"{key}.json").read_text())["problems"])


def code_sha(key):
    """The hash nco/tools/model_trees.py records for the folder's scripts; the drawing is stale when it changes."""
    return json.loads((ROOT / "content" / "meta" / "models" / f"{key}.json").read_text())["code_sha256"]


def leaf_ids(model):
    return {id(mod): (name or "(root)") for name, mod in model.named_modules() if not list(mod.children())}


def traced_boxes(key, model, wrapper, inputs):
    """Which leaf modules run inside the code each box is tied to, found by tracing the example step.

    A box's `# wiki:` markers tie it to classes, methods and functions (content/meta/models/<key>.json: file, name, lines), and a
    drawing can only highlight modules. So run the step once and, every time a module's forward starts, attribute that
    module to the innermost marked function that is executing. Only leaf modules are attributed (a container such as an
    nn.Sequential is not): AttentionModel.encode (M3.1) calls init_embed, and EncoderLayer.forward (M3.2) calls the attention
    layers, so init_embed lights M3.1 and the attention layers light M3.2. Returns {box code: [qualified module names]}.
    """
    import os
    meta = json.loads((ROOT / "content" / "meta" / "models" / f"{key}.json").read_text())
    folder = os.path.realpath(CODE / key)
    ranges = [(code, os.path.join(folder, e["file"]), e["lines"][0], e["lines"][1])
              for code, entries in meta["boxes"].items() for e in entries if "lines" in e]
    leaf = {id(m): n for n, m in model.named_modules() if n and not list(m.children())}
    found, stack = {}, []

    def prof(frame, event, arg):
        if event == "call":
            code = frame.f_code
            codes = tuple(c for c, f, a, b in ranges if f == os.path.realpath(code.co_filename) and a <= code.co_firstlineno <= b) \
                if code.co_filename.startswith(folder) else ()
            stack.append((frame, codes))
            if code.co_name == "forward":
                name = leaf.get(id(frame.f_locals.get("self")))
                if name:
                    for c in next((cs for _, cs in reversed(stack) if cs), ()):
                        found.setdefault(c, set()).add(name)
        elif event == "return" and stack and stack[-1][0] is frame:
            stack.pop()

    import sys
    old = sys.getprofile()
    sys.setprofile(prof)
    try:
        with torch.no_grad():
            wrapper(*inputs)
    finally:
        sys.setprofile(old)
    return {c: sorted(v) for c, v in found.items()}


def executed(model, wrapper, inputs):
    ran, hooks = set(), []
    for name, mod in model.named_modules():
        if not list(mod.children()):
            hooks.append(mod.register_forward_hook(lambda mod_, i, o: ran.add(id(mod_))))
    with torch.no_grad():
        wrapper(*inputs)
    for h in hooks:
        h.remove()
    return ran


def drawn_ids(graph):
    ids = set()
    for a, b in graph.edge_list:
        for n in (a, b):
            if type(n).__name__ == "ModuleNode":  # compute_unit_id is id(module); is_leaf() is False even for Linear
                ids.add(getattr(n, "compute_unit_id", None))
    return ids


def draw(wrapper, inputs, **opts):
    """torchview's draw_graph, retried with the inner tensors shown when it cannot render a trace (a KeyError in its edge
    bookkeeping): some models draw only that way. Raises the original error when nothing works."""
    try:
        return draw_graph(wrapper, input_data=inputs, device=CPU, save_graph=False, **opts)
    except KeyError as first:
        try:
            return draw_graph(wrapper, input_data=inputs, device=CPU, save_graph=False, hide_inner_tensors=False, **opts)
        except KeyError:
            raise first


def build(key):
    torch.manual_seed(0)
    problem = pick_problem(key)
    with folder_on_path(key) as train:
        has_problem = "problem" in {f.name for f in dataclasses.fields(train.Args)}
        args = train.Args(problem=problem) if has_problem else train.Args()
        if hasattr(args, "device"):
            args.device = "cpu"
        model = train.build_model(args).eval()
        fn, inputs, desc = train.example_step(model, args)

        class W(nn.Module):  # torchview needs a Module; the step stays the folder's own function
            def __init__(s):
                super().__init__(); s.m = model
            def forward(s, *x):
                return fn(*x)
        wrapper = W().eval()
        names = leaf_ids(model)
        ran = executed(model, wrapper, inputs)
        traced = traced_boxes(key, model, wrapper, inputs)
        try:
            full = draw(wrapper, inputs, depth=12)
            drawn = drawn_ids(full)
        except KeyError:  # torchview cannot render this trace in full; the coverage check is skipped and recorded
            drawn = set()
        check_ok = len(ran & drawn) > 0
        missing = sorted(names[i] for i in ran if i not in drawn) if check_ok else None
        all_names = {id(mod): name for name, mod in model.named_modules() if name}
        g = draw(wrapper, inputs, depth=DEPTH, expand_nested=True)
        stem = GRAPHS / f"{key}_{problem}_d{DEPTH}"
        # torchview asks for "Linux libertine", which few machines have: Graphviz then sizes the boxes with one fallback font
        # and the browser draws the text with another, so labels spill out. Times is one both sides know.
        for attrs in (g.visual_graph.graph_attr, g.visual_graph.node_attr, g.visual_graph.edge_attr):
            attrs["fontname"] = "Times-Roman"
        g.visual_graph.render(filename=str(stem), format="svg", cleanup=True)
        # SVG node title (a running number, from g.id_dict) -> the module's qualified name, for linking boxes to nodes.
        # Each mapped node is verified: its SVG text must show the module's class name.
        svg = Path(str(stem) + ".svg").read_text()
        blocks = {m.group(1): m.group(2) for m in re.finditer(r'<g id="node\d+" class="node">\s*<title>([^<]*)</title>(.*?)</g>', svg, re.S)}
        mapping, bad = {}, 0
        for a, b in g.edge_list:
            for n in (a, b):
                if type(n).__name__ != "ModuleNode" or n.compute_unit_id not in all_names:
                    continue
                title = str(g.id_dict.get(n.node_id))
                if title in blocks and n.name in blocks[title]:
                    mapping[title] = all_names[n.compute_unit_id]
                else:
                    bad += 1
        if bad:
            print(f"  {key}: {bad} module node(s) could not be matched to the drawing and are not linked")
        return {"code_sha256": code_sha(key), "problem": problem, "description": desc, "file": f"model-data/graphs/{key}_{problem}_d{DEPTH}.svg", "nodes": mapping,
                "executed": len(ran), "drawn": len(ran & drawn), "missing": missing, "coverage_checked": check_ok,
                "not_run_in_this_step": sorted(names[i] for i in names if i not in ran), "box_modules_traced": traced}


def main():
    GRAPHS.mkdir(parents=True, exist_ok=True)
    keys = sys.argv[1:] or sorted(p.stem for p in (ROOT / "content" / "meta" / "models").glob("*.json"))
    prev = OUT_DIR / "model-graphs.json"
    old = json.loads(prev.read_text())["models"] if sys.argv[1:] and prev.exists() else {}  # a partial run keeps the others
    out = {"generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
           "torch": torch.__version__,
           "note": "Traced with torchview from this repository's reimplementation (content/code/<key>/), through its own build_model and "
                   "example_step. Not the authors' code.", "models": old}
    for key in keys:
        try:
            r = out["models"][key] = build(key)
            print(f"{key} [{r['problem']}]: ok, drawn {r['drawn']}/{r['executed']} leaf modules that ran; missing: {r['missing']}")
        except Exception as e:
            out["models"][key] = {"error": f"{type(e).__name__}: {e}"[:300]}
            print(f"{key}: FAILED {type(e).__name__}: {e}")
    (OUT_DIR / "model-graphs.json").write_text(json.dumps(out, indent=1))
    print("wrote", OUT_DIR / "model-graphs.json")


if __name__ == "__main__":
    main()
