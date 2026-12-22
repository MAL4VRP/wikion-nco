"""Build the site's tips.json: role definitions, and the title, path and tags of each problem page. Read-only on content/wiki/."""
import glob, json, pathlib, re, yaml
root = pathlib.Path(__file__).resolve().parents[2]
roles = {}
for ln in (root / "content/wiki/methods/neuro-solver-taxonomy.md").read_text().splitlines():
    m = re.search(r"\(`method/([a-z-]+)`\) \| ([^|]+)\|", ln)
    if m: roles[m.group(1)] = m.group(2).strip()
probs = {}
for f in glob.glob(str(root / "content/wiki/problems/*/*.md")):
    t = pathlib.Path(f).read_text()
    if not t.startswith("---"): continue
    fm = yaml.safe_load(t.split("---", 2)[1])
    if fm.get("type") == "problem":
        probs[pathlib.Path(f).stem] = {"title": fm["title"], "path": str(pathlib.Path(f).relative_to(root / "content" / "wiki"))}
# Which page a problem tag belongs to is stated by the wiki: the table of content/wiki/problems/index.md ("| [page.md](path) | ... | `problem/a`, `problem/b` | ...").
# One page can carry several tags (prize-collecting.md: op, pctsp, spctsp). Read it, do not guess it.
tags = {}
for ln in (root / "content/wiki/problems/index.md").read_text().splitlines():
    m = re.match(r"\| \[([a-z0-9-]+)\.md\]\([^)]*\) \|[^|]*\| ([^|]*)\|", ln)
    if m:
        for tag in re.findall(r"`problem/([a-z0-9-]+)`", m.group(2)):
            tags[tag] = m.group(1)
if not tags:
    raise SystemExit("content/wiki/problems/index.md: no table rows found; the format changed, update frontend/tools/extract_tips.py")
missing = sorted(set(tags.values()) - set(probs))
if missing:
    raise SystemExit(f"content/wiki/problems/index.md names pages without a problem page: {missing}")
tips = {"roles": roles, "problems": probs, "problem_tags": tags}
out = root / "frontend" / "site" / "src" / "data" / "tips.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(tips))
print(len(roles), "roles,", len(probs), "problem pages")
