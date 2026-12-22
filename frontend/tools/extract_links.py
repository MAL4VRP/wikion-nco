"""Build frontend/site/src/data/link-data.json: for every paper, its decomposition boxes with the code that implements them and, when a graph
was drawn, the modules to highlight. Run from the repository root:  uv run python frontend/tools/extract_links.py

Everything comes from files the wiki checks; nothing is typed in here:
  - content/meta/models/<key>.json (nco/tools/model_trees.py): where each box is implemented (`# wiki:` markers) and
    which modules of the model implement it (`box_modules`), per problem;
  - frontend/model-data/model-graphs.json (model_graphs.py): the drawing and its node names, when torchview could draw it;
  - content/wiki/papers/<key>.md and the header of content/wiki/methods/modular-decomposition.md: the paper's own text for each box.
"""
import json, pathlib, re, yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "frontend" / "site" / "src" / "data" / "link-data.json"
BOXES = {"M3.1": "Embeddings", "M3.2": "Encoder", "M3.3": "Decoder", "M3.4": "Pointer", "M5": "Feasibility"}
strip = lambda s: re.sub(r"\[\^[^\]]+\]", "", str(s)).strip()      # footnote marks go; the $...$ math stays, the page renders it

table = (ROOT / "content/wiki/methods/modular-decomposition.md").read_text()
header = [c.strip() for c in re.search(r"<!-- generated:begin modular-decomposition -->\n(\|[^\n]*)\n", table).group(1).strip().strip("|").split("|")]
column = {h.split()[0]: i - 1 for i, h in enumerate(header)}      # "M3.2" -> position in the paper's `modular-decomposition` row (Paper is not in it)
graphs = json.loads((ROOT / "frontend/model-data/model-graphs.json").read_text())["models"]

result = {}
for meta_file in sorted((ROOT / "content" / "meta" / "models").glob("*.json")):
    key = meta_file.stem
    meta = json.loads(meta_file.read_text())
    g = graphs.get(key) or {}
    problem = g.get("problem") or ("tsp" if "tsp" in meta["problems"] else next(iter(meta["problems"])))
    fm = yaml.safe_load((ROOT / "content" / "wiki" / "papers" / f"{key}.md").read_text().split("---", 2)[1])
    row = (fm.get("rows", {}).get("modular-decomposition") or [[]])[0]
    mods = {c: set(v) for c, v in (meta["problems"][problem].get("box_modules") or {}).items()}   # modules of marked classes
    for c, names in (g.get("box_modules_traced") or {}).items():                                   # modules that run inside marked functions
        mods.setdefault(c, set()).update(names)
    steps = []
    for code, label in BOXES.items():
        snips, note = [], ""
        for e in meta["boxes"].get(code, []):
            if "none" in e:
                note = e["none"]; continue
            if e["file"].startswith("env_") and e["file"] != f"env_{problem}.py":
                continue                                              # another problem's environment
            a, b = e["lines"]
            lines = (ROOT / "content" / "code" / key / e["file"]).read_text().split("\n")
            snips.append({"file": f"content/code/{key}/{e['file']}", "start": a, "label": e["name"], "code": "\n".join(lines[a - 1:b])})
        steps.append({"code": code, "label": label, "cell": strip(row[column[code]]) if len(row) > column[code] else "",
                      "paths": sorted(p for p in mods.get(code, set()) if p != "(root)"), "note": note, "snips": snips})
    result[key] = {"code_sha256": meta["code_sha256"], "graph_code_sha256": g.get("code_sha256"), "problem": problem, "nodes": g.get("nodes"), "graph": g.get("file"), "graph_error": g.get("error"), "steps": steps}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(result, separators=(",", ":")))
print({k: ("graph" if v["graph"] else "no graph") + ", boxes with code: " + ",".join(s["code"] for s in v["steps"] if s["snips"]) for k, v in result.items()})
