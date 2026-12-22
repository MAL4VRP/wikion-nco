"""Build frontend/site/src/data/data.json from the wiki's structured fields. Run from the repository root:
    uv run python frontend/tools/extract_data.py

Nothing here reads prose to find a fact. Every value comes from a field the wiki checks:
  facets, artifacts, results rows with `reported` and `reproduction`, named training and environment rows,
  training_summary and environment_summary, generated/verified/status, and content/meta/papers.json (counts, backlog, trust).
The trust tier is the registry's (OKF 0.3: only a check dated on or after the page's last generation counts), never worked out here
(benchmark pages are not in the registry's trust, so the same rule, `trust`, is applied to them here),
and the text of a reported value is the wiki's own (nco/tools/build_views.py). content/meta/papers.json must therefore be current: on a tree
where a paper is not in it yet, run `uv run python tools/build_views.py --assemble` first (the generator stops and says so).
Two small things are worked out by a script and are not wiki fields; the pages say so:
  - the number of `TODO: verify` markers in a page (a literal marker string);
  - the check results, which come from running tests/check_docs.sh and nco/tools/validate_code.py when the data is generated.
"""
import datetime, json, os, pathlib, re, subprocess, sys, yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "frontend" / "site" / "src" / "data" / "data.json"
iso = lambda v: v.isoformat() if hasattr(v, "isoformat") else v

sys.path.insert(0, str(ROOT))
from nco.tools import build_views as wiki  # noqa: E402  the wiki's own builder: the text and numbers of a `reported` entry
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from check_output import parse_checks  # noqa: E402
from hand_checks import hand_checked  # noqa: E402
from benchmark_records import contributions, problems_and_domains  # noqa: E402


def frontmatter(path):
    t = path.read_text()
    return yaml.safe_load(t.split("---", 2)[1]) if t.startswith("---") else {}


def results_header(problem_page, view):
    """The column titles of a generated results table, so `reproduction.values` keys can be matched to cells."""
    m = re.search(r"<!-- generated:begin " + re.escape(view) + r" -->\n\|([^\n]*)\|\n", problem_page.read_text())
    return [c.strip() for c in m.group(1).split("|")] if m else []


# ---------------------------------------------------------------- the registry (trust, counts and the backlog)
reg = json.loads((ROOT / "content/meta/papers.json").read_text())
registered = {x["key"]: x for x in reg["papers"] if x.get("status") != "backlog"}

# ---------------------------------------------------------------- papers
papers = []
for p in sorted((ROOT / "content/wiki/papers").glob("*.md")):
    fm = frontmatter(p)
    if fm.get("type") != "paper":
        continue
    body = p.read_text()
    entry = registered.get(p.stem)
    if entry is None or "trust" not in entry:
        raise SystemExit(f"{p.stem}: not in content/meta/papers.json (or without a trust tier): the derived files are stale. "
                         "On a paper branch this is expected before the merge. To see the paper here, run `uv run python "
                         "tools/build_views.py --assemble` and build again; it rewrites files in content/wiki/ and content/meta/ that must NOT be "
                         "committed on a paper branch (afterwards: `git restore wiki meta`, only if you have no other edits there).")
    g = fm.get("generated") or {}
    rows = fm.get("rows") or {}
    results = {k: [{"cells": (r.get("cells") if isinstance(r, dict) else r), "reported": (r.get("reported") if isinstance(r, dict) else None),
                    "reproduction": (r.get("reproduction") if isinstance(r, dict) else None),
                    "variant": (r.get("variant") if isinstance(r, dict) else None)}
                   for r in v] for k, v in rows.items() if k.startswith("results-")}
    status = {"reproduced": 0, "partial": 0, "not-run": 0}
    for view in results.values():
        for r in view:
            status[(r["reproduction"] or {}).get("status", "not-run")] += 1
    cdir = ROOT / "content" / "code" / p.stem
    named = {k: [r["fields"] for r in v if isinstance(r, dict) and "fields" in r] for k, v in rows.items() if k.startswith("training-")}
    papers.append({
        "key": p.stem, "title": fm["title"], "status": fm.get("status"), "facets": fm["facets"],
        "trust": entry["trust"], "verified_current": entry["verified_current"],
        "page_trust": entry["page_trust"], "columns_check": entry["columns_check"],
        "generated": {"by": g.get("by"), "at": iso(g.get("at"))},
        "verified": [{"by": v["by"], "at": iso(v["at"])} for v in fm.get("verified") or []],
        "artifacts": fm.get("artifacts"), "training_summary": fm.get("training_summary") or [],
        "environment_summary": fm.get("environment_summary") or [], "named_rows": named, "results": results,
        "cov": {"code_files": sorted(f.name for f in cdir.glob("*.py")) if cdir.is_dir() else [],
                "has_train_json": (cdir / "train.json").exists(), "todo_verify": len(re.findall(r"TODO: verify", body)),
                "repro": status, "result_rows": sum(status.values()), "repro_rows": status["reproduced"] + status["partial"]},
    })

# ---------------------------------------------------------------- benchmark pages (the Explorer lists them beside the papers)
# Their own list: they have no facets, code folder or result rows. What they give is their `contrib/` tags; their problems are the
# `environments` of the page as the registry resolves them (nco/rules/wiki-structure.md, section 3). Their trust is the wiki's
# own rule (`trust`), applied here because the registry states none for them.
# the full names the wiki records for problems that have no page yet
PROBLEM_NAMES = (yaml.safe_load((ROOT / "nco" / "vocabulary.yaml").read_text()) or {}).get("problem_names") or {}


def benchmark(entry):
    fm = frontmatter(ROOT / entry["where"])
    problems, domains = problems_and_domains(entry.get("environments", []))
    g = fm.get("generated") or {}
    return {"key": entry["key"], "title": fm["title"], "status": fm.get("status"), **wiki.trust(fm),
            "generated": {"by": g.get("by"), "at": iso(g.get("at"))},
            "verified": [{"by": v["by"], "at": iso(v["at"])} for v in fm.get("verified") or []],
            "contrib": contributions(fm.get("tags")),
            "problem_names": {p: PROBLEM_NAMES[p]["name"] for p in problems if p in PROBLEM_NAMES},
            "problems": problems, "domains": domains}


benchmarks = [benchmark(x) for x in reg["papers"] if x["status"] == "processed-benchmark"]

# ---------------------------------------------------------------- listed papers and benchmarks (no page; nco/rules 4.8 and 4.9)
# Entries of content/meta/listed.yaml and listed-benchmarks.yaml, as the builder loads them: an entry whose key has a page is left out.
# The files may not exist (this repository has none): then both lists are empty and nothing shows.
from listed_records import block_users, listed_benchmark, listed_paper  # noqa: E402

page_frontmatter = wiki.load_papers()
listed_entries = wiki.load_listed(page_frontmatter)
listed_bench_entries = wiki.load_listed_benchmarks(page_frontmatter)
_users = block_users([{"facets": p["facets"]} for p in papers], list(listed_entries.values()))
listed = [listed_paper(e, _users) for e in sorted(listed_entries.values(), key=lambda e: e["key"].lower())]
_aliases = wiki.environment_aliases()
listed_benchmarks = [listed_benchmark(e, wiki.benchmark_environments(wiki.LISTED_BENCHMARKS, {"environments": e["environments"]}, _aliases))
                     for e in sorted(listed_bench_entries.values(), key=lambda e: e["key"].lower())]

# ---------------------------------------------------------------- the results of every problem page (Results tab)
# One entry per problem page, one setup per generated `results-<problem>-<n>` table of it, one row per row of that table, in the
# order the wiki prints them (papers by year, then key). What the page says comes from the same fields the wiki's own table is made
# from: the text of a value is `reported_text`, our value is the row's `reproduction.values`. The setups, their columns and their label,
# metric and direction are the papers' `results_setups` (the ranking page reads the same entries).
clean = lambda t: re.sub(r"\[\^[^\]]+\]|`", "", str(t)).strip()
by_year = sorted(papers, key=lambda p: (int(p["key"].rsplit("_", 1)[1]), p["key"]))
number = lambda v: v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def result_row(p, row, header, columns):
    rep = row["reproduction"] or {}; shown = row["reported"]; ran = rep.get("status") in ("reproduced", "partial")
    generated = (wiki.REPRO_COLUMN, wiki.VARIANT_COLUMN)          # columns the wiki fills from `reproduction` and `variant`
    labels = [clean(c) for c, h in zip(row["cells"], [h for h in header[1:] if h in wiki.LABEL_COLUMNS and h not in generated])]
    labels = ([row["variant"]] if row.get("variant") else []) + labels   # a variant table's rows are named by their variant first
    values = []                                                   # one entry per column, in the order of the setup's `columns`
    for col in columns:
        e = (shown.get("values") or {}).get(col)
        values.append({"text": clean(wiki.reported_text(shown, col)),
                       "value": number(e.get("value")) if e else None, "gap": wiki.reported_number(shown, col, "gap") if e else None,
                       "ours": number((rep.get("values") or {}).get(col)) if ran else None,
                       "ours_gap": number((rep.get("gaps") or {}).get(col)) if ran else None, "computed": bool(e and e.get("computed"))})
    return {"paper": p["key"], "method": " · ".join(labels[:-1]), "source": labels[-1], "metric": shown.get("metric"),
            "status": rep.get("status", "not-run"), "weights": rep.get("weights"), "test_set": rep.get("test_set"),
            "decoding": rep.get("decoding"), "note": rep.get("note"), "date": iso(rep.get("date")), "values": values}


problems = []
for domain in wiki.DOMAIN_FOLDERS:
    for page in sorted((ROOT / "content/wiki/problems" / domain).glob("*.md")):
        setups = []
        for setup in wiki.all_setups(page_frontmatter).get(page.stem, []):
            header = ["Paper", *setup["columns"]]
            columns = [h for h in setup["columns"] if h not in wiki.LABEL_COLUMNS]
            spec = setup.get("ranking") or {}
            shown = spec.get("columns") or columns
            setups.append({"view": setup["view"], "label": spec.get("label") or f"Setup {setup['letter']}: {clean(setup['title'])}",
                           "columns": columns, "column": columns.index(shown[-1]), "ranked": spec.get("metric"), "better": spec.get("better"),
                           "rows": [result_row(p, r, header, columns) for p in by_year for r in p["results"].get(setup["view"], [])]})
        if setups:
            problems.append({"id": page.stem, "domain": domain, "title": frontmatter(page)["title"], "setups": setups})
results_all = {"problems": problems}

# ---------------------------------------------------------------- ideas (the two tables of content/wiki/ideas/)
# Read by column name, not by position. Papers that carry `ideas_from_papers` in their frontmatter are assembled into the
# same tables by tools/build_views.py; the older rows are hand-written there, so the tables are the one place with all of them.
def idea_rows(path, want):
    """{field: value} per row of the first table whose header starts with ID; `want` maps a header to a field name."""
    lines = path.read_text().split("\n"); header = None; rows = []
    cell = lambda l: [c.strip() for c in re.split(r"(?<!\\)\|", l.strip())[1:-1]]
    for ln in lines:
        if header is None and ln.startswith("| ID"):
            header = cell(ln); missing = [h for h in want if h not in header]
            if missing: raise SystemExit(f"{path}: the ideas table no longer has the column(s) {missing}; update frontend/tools/extract_data.py")
        elif header and re.match(r"\| [IA]\d+ ", ln):
            c = cell(ln); rows.append({want[h]: c[header.index(h)] for h in want})
    return rows


def clean(t):
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)             # [text](link) -> text
    return re.sub(r"\[\^[^\]]+\]|\*\*|`", "", t).strip()


keys = {p["key"] for p in papers}
def prep(rows, text_fields):
    for r in rows:
        r["papers"] = sorted({k for f in text_fields for k in re.findall(r"[A-Za-z0-9]+_[A-Za-z0-9]+_\d{4}", r.get(f, "")) if k in keys})
        for f in list(r):
            if f not in ("papers",): r[f] = clean(r[f])
        r["status"] = re.sub(r"[*`]", "", r["status"]).split(" ")[0].lower().strip(".,;") or "unknown"
    return rows


ideas = {"from_papers": prep(idea_rows(ROOT / "content/wiki/ideas/from-papers.md", {"ID": "id", "Idea": "idea", "Source": "source", "Status": "status", "Addressed by": "addressed_by"}), ["source", "addressed_by"]),
         "from_agents": prep(idea_rows(ROOT / "content/wiki/ideas/from-agents.md", {"ID": "id", "Idea (agent's hypothesis)": "idea", "Grounding in the docs": "grounding", "Status": "status", "Last change": "last_change"}), ["grounding", "last_change"])}

# ---------------------------------------------------------------- the backlog (from the registry read above)
backlog = [{"key": x["key"], "title": x["title"], "scope": x.get("scope")} for x in reg["papers"] if x["status"] == "backlog"]


# ---------------------------------------------------------------- the checks, run now
def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=900)
    return r.returncode, r.stdout + r.stderr


rc, out = run(["bash", "tests/check_docs.sh"])
groups = parse_checks(out)
rc2, out2 = run(["uv", "run", "python", "nco/tools/validate_code.py"])
code_line = next((l for l in out2.splitlines() if "folders checked" in l), out2.strip().splitlines()[-1] if out2.strip() else "no output")
by_hand = hand_checked((ROOT / "core/rules/verification-checklist.md").read_text())
sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
# Were files the checks read different from that commit? build_data.sh asks before it assembles (which itself rewrites files).
checks = {"commit": sha, "uncommitted": {"yes": True, "no": False}.get(os.environ.get("SITE_DATA_UNCOMMITTED")), "assembled": os.environ.get("SITE_DATA_ASSEMBLED") == "yes", "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "docs_ok": rc == 0, "groups": groups, "code_ok": rc2 == 0, "code_line": code_line.strip(), "by_hand": by_hand,
          "not_run": ["ruff", "pytest (smoke tests and short training runs)"]}

data = {"checks": checks, "papers": papers, "benchmarks": benchmarks, "listed": listed, "listed_benchmarks": listed_benchmarks, "results": results_all, "backlog": backlog, "counts": reg["counts"], "ideas": ideas}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(data, default=str, separators=(",", ":")))
print({"papers": len(papers), "benchmarks": len(benchmarks), "listed": len(listed), "listed benchmarks": len(listed_benchmarks), "problems": len(problems), "setups": sum(len(q["setups"]) for q in problems), "result rows": sum(len(u["rows"]) for q in problems for u in q["setups"]), "check groups": len(groups), "docs ok": rc == 0, "code": code_line.strip(),
       "reproduction": {k: sum(p["cov"]["repro"][k] for p in papers) for k in ("reproduced", "partial", "not-run")}})
