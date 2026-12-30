"""Generate the derived parts of the wiki from the paper facets.

The paper page is the source of truth: each content/wiki/papers/<key>.md carries a `facets:` mapping (and free
`keywords:`) in its frontmatter, as fixed by nco/rules/wiki-structure.md, section 4. This tool derives from them:

- the `tags:` list of every paper page (P3), so generic OKF consumers and tests/check_docs.sh keep working;
- the generated blocks inside hand-written pages (P4 onwards), between
  `<!-- generated:begin NAME -->` and `<!-- generated:end NAME -->`. Only the text between the markers is rewritten.
  Every paper a block cites is added to the page's `sources`, so its footnotes resolve; `generated` and `verified`
  are never touched, because they describe the hand-written prose.

This is the topic's builder; it is started through tools/build_views.py, the path rules and workflows name.

Usage (from the repository root):
    uv run python tools/build_views.py             # write
    uv run python tools/build_views.py --check     # exit 1 if anything is out of date (run by tests/check_docs.sh)
    uv run python tools/build_views.py --assemble  # assemble per-paper bookkeeping, then write
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import posixpath
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
WIKI = ROOT / "content" / "wiki"
PAPERS = WIKI / "papers"
# The words of the subject, as the topic declares them: the lists another subject would change.
VOCABULARY = yaml.safe_load((ROOT / "nco" / "vocabulary.yaml").read_text(encoding="utf-8"))

# facet path -> tag prefix. Order fixes the order of the derived tags.
FACET_TAGS = [
    (("scope",), "scope"),
    (("domains",), "domain"),
    (("problems",), "problem"),
    (("geometry",), "geometry"),
    (("agents",), "agents"),
    (("solver", "role"), "method"),
    (("solver", "improve_scope"), "improve"),
    (("solver", "assist_kind"), "assist"),
    (("solver", "learner"), "learner"),
    (("solver", "generation"), "gen"),
    (("solver", "composition"), "comp"),
    (("solver", "learned_output"), "out"),
    (("solver", "generality"), "general"),
    (("training", "paradigm"), "train"),
    (("training", "rl"), "rl"),
    (("training", "baseline"), "baseline"),
    (("training", "sl"), "sl"),
    (("training", "si"), "si"),
    (("inference",), "infer"),
    (("environment", "fleet"), "fleet"),
    (("environment", "demand"), "demand"),
    (("environment", "reward"), "reward"),
    (("environment", "dynamics"), "dynamics"),
    (("environment", "sampling"), "sampling"),
    (("environment", "distribution"), "distribution"),
    (("contrib",), "contrib"),
]

BEGIN = re.compile(r"<!-- generated:begin ([a-z0-9-]+) -->\n(.*?)<!-- generated:end \1 -->", re.S)


# ----------------------------------------------------------------------------------------------------- reading
def split_frontmatter(text: str) -> tuple[str, str]:
    if not text.startswith("---\n"):
        return "", text
    end = text.find("\n---", 4)
    return text[4 : end + 1], text[end + 5 :]


# Math escapes damaged by YAML quoting. In a double-quoted YAML string `\t`, `\b`, `\f`, `\r` and `\n`
# become control characters, so "$C\tanh$" loads as "C<TAB>anh"; in a single-quoted one `\\tanh` stays two
# backslashes (a LaTeX line break glued to a word). A real line break followed by a space or `[` is allowed.
CONTROL_CHAR = re.compile(r"[\x00-\x09\x0b-\x1f]")
DOUBLED_BACKSLASH = re.compile(r"\\\\[A-Za-z]")
MATH_FIX = "write math as a single-quoted YAML string with single backslashes: '$C\\tanh$'"


def math_escape_problems(value, where: str = "") -> list[str]:
    """Every string in a loaded frontmatter value that carries a damaged escape, with its path and the fix."""
    if isinstance(value, dict):
        return [p for k, v in value.items() for p in math_escape_problems(v, f"{where}/{k}")]
    if isinstance(value, list):
        return [p for i, v in enumerate(value) for p in math_escape_problems(v, f"{where}[{i}]")]
    if not isinstance(value, str):
        return []
    problems = []
    if m := CONTROL_CHAR.search(value):
        problems.append(
            f"{where or '/'}: a {'TAB' if m.group() == chr(9) else 'control character'} in "
            f"{value[max(0, m.start() - 20) : m.end() + 20]!r}, from a `\\t`, `\\b`, `\\f` or `\\r` in a "
            f"double-quoted YAML string; {MATH_FIX}"
        )
    if m := DOUBLED_BACKSLASH.search(value):
        problems.append(
            f"{where or '/'}: doubled backslash in {value[max(0, m.start() - 20) : m.end() + 20]!r}; in "
            f"a single-quoted YAML string write `\\tanh`, not `\\\\tanh` ({MATH_FIX})"
        )
    return problems


def double_quoted_math(fm_text: str) -> list[str]:
    """Double-quoted YAML strings with math and a backslash: YAML reads their escapes (`\\nabla` becomes a newline
    and `abla`, which no check on the loaded value can tell from a real line break), so math must be single-quoted."""
    found = []
    for token in yaml.scan(fm_text):
        if isinstance(token, yaml.ScalarToken) and token.style == '"' and "$" in token.value:
            source = fm_text[token.start_mark.index : token.end_mark.index]
            if "\\" in source:
                found.append(
                    f"line {token.start_mark.line + 1}: math in a double-quoted YAML string with a "
                    f"backslash, {source[:60]!r}; {MATH_FIX}"
                )
    return found


def parse_frontmatter(fm_text: str, path: Path) -> dict:
    """yaml.safe_load of a page's frontmatter, refusing damaged math escapes. Frontmatter that is not
    YAML stops with one line that names the page."""
    rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    try:
        fm = yaml.safe_load(fm_text) or {}
    except (yaml.YAMLError, ValueError) as error:  # ValueError: an impossible date
        mark = getattr(error, "problem_mark", None)
        where = f" (line {mark.line + 2})" if mark else ""  # the file's line: `---` is its line 1
        problem = getattr(error, "problem", None) or " ".join(str(error).split())
        raise SystemExit(f"{rel}: frontmatter does not parse{where}: {problem}") from None
    if problems := double_quoted_math(fm_text) + math_escape_problems(fm):
        raise SystemExit("\n".join(f"{rel}: frontmatter {p}" for p in problems))
    return fm


# 4.8, "Moving down": a paper page can always become a listed entry. Pages written before this rule keep the pages they
# are (they carry no `described_in`) until they are written again.
DESCRIBED_IN_FROM = datetime.datetime(2026, 12, 18, tzinfo=datetime.UTC)


def check_movable(path: Path, fm: dict) -> None:
    """Make the listed entry of a paper page and refuse the page when the entry cannot be made: a page that could not be
    moved down fails when it is written. The entry is not stored and no check is recorded."""
    where = path.relative_to(ROOT).as_posix()
    try:
        generated = (fm.get("generated") or {}).get("at")
        if "described_in" not in fm and (generated is None or to_instant(generated) < DESCRIBED_IN_FROM):
            return
    except (AttributeError, TypeError, ValueError):
        raise SystemExit(f"{where}: `generated` is {{by, at}}, with `at` a time") from None
    columns_module()  # puts the root on the path
    from nco.tools import listed_entry

    if "described_in" not in fm:
        raise SystemExit(
            f"{where}: no listed entry can be made from this page: it needs `described_in` (nco/rules 4.8)"
        )
    if not isinstance(fm["described_in"], dict):
        raise SystemExit(f"{where}: `described_in` maps each problem to the section of the source that states it")
    try:
        entry = listed_entry.entry_from_page(
            path.stem, fm, LISTED_FACETS, facet(fm, ("problems",)), listed_entry.STAND_IN_CHECK
        )
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(
            f"{where}: no listed entry can be made from this page ({type(error).__name__}: {error}); "
            "it needs a title, `facets` and a key that ends in a year (nco/rules 4.8)"
        ) from None
    for field in ("source", "described_in"):
        left = [entry[field]] if field == "source" else list(entry[field].values())
        if any(listed_entry.is_todo(v) for v in left):
            what = "an arXiv version (its address and title name one version)" if field == "source" else "its sections"
            raise SystemExit(f"{where}: no listed entry can be made from this page: it needs {what} (nco/rules 4.8)")
    try:
        check_listed_entry(where, entry)
    except SystemExit as stop:
        raise SystemExit(f"{stop.code}\nthis page could not be moved down to a listed entry (nco/rules 4.8)") from None


def columns_module():
    """nco/tools/columns.py, the one reader of nco/columns.yaml."""
    root = str(next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file()))
    if root not in sys.path:
        sys.path.insert(0, root)
    from nco.tools import columns

    return columns


def load_papers() -> dict[str, dict]:
    """Every processed paper page (the processed registry is the set of <key>.md files with a `facets:` key)."""
    papers = {}
    columns = columns_module()
    defined = columns.load_columns(VOCABULARY["component_roles"])
    for path in sorted(PAPERS.glob("*_*.md")):
        fm_text, _ = split_frontmatter(path.read_text(encoding="utf-8"))
        fm = parse_frontmatter(fm_text, path)
        if "facets" not in fm:
            raise SystemExit(
                f"{path.relative_to(ROOT)}: no `facets:` in frontmatter (nco/rules/wiki-structure.md, section 4)"
            )
        papers[path.stem] = fm
        check_solver(path, fm)
        check_components(path, fm)
        check_movable(path, fm)
        columns.check_columns(path.relative_to(ROOT).as_posix(), fm, defined)
        check_contrib(path, fm)
        check_usage(path, fm)
        check_artifacts(path, fm, path.read_text(encoding="utf-8"))
        check_summaries(path, fm)
        check_box_tags(path, fm, path.read_text(encoding="utf-8"))
        check_yaml_portability(path, fm_text)
        for view, rows in (fm.get("rows") or {}).items():
            if view.startswith("results-"):
                for n, row in enumerate(rows, 1):
                    stored_row(view, path.stem, n, row)
                    check_reproduction(row_where(view, path.stem, n), row["reproduction"], path.stem, fm)
                    check_reported(row_where(view, path.stem, n), row["reported"])
                check_reported_gaps(view, path.stem, rows)
        check_variants(path, fm)
    return papers


# `training_summary:` and `environment_summary:` (nco/rules/wiki-structure.md 4.3d): the numbers tools
# filter or compare on, one entry per problem (and size or model, when they differ), each with its source. The prose
# of the named training and environment rows stays for nuance. `not-stated` is written instead of a guess.
NOT_STATED = "not-stated"
SAMPLING = tuple(VOCABULARY["sampling"])
DISTRIBUTION = tuple(VOCABULARY["distribution"])
OPTIMIZERS = (*VOCABULARY["optimizers"], NOT_STATED)
TRAIN_KEYS = {
    "required": (
        "problems",
        "origin",
        "optimizer",
        "learning_rate",
        "batch_size",
        "epochs",
        "instances_per_epoch",
        "source",
    ),
    "optional": ("sizes", "model", "steps", "note"),
}
ENV_KEYS = {
    "required": ("problems", "distribution", "sampling", "train_sizes", "test_sizes", "source"),
    "optional": ("capacity", "note"),
}


def _positive(v, kind) -> bool:
    if v == NOT_STATED:
        return True
    if kind is int:
        return isinstance(v, int) and not isinstance(v, bool) and v > 0
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0


def _sizes(v) -> bool:
    """A list of sizes (int, or str such as `10×5` for jobs × machines), a {min, max} range, or not-stated."""
    if v == NOT_STATED:
        return True
    if isinstance(v, dict):
        return set(v) == {"min", "max"} and all(isinstance(x, int) for x in v.values()) and v["min"] < v["max"]
    return isinstance(v, list) and bool(v) and all(isinstance(x, (int, str)) and not isinstance(x, bool) for x in v)


def check_summaries(path: Path, fm: dict) -> None:
    neuro = "neuro-co" in facet(fm, ("scope",))
    problems = set(facet(fm, ("problems",)))
    for block, keys in (("training_summary", TRAIN_KEYS), ("environment_summary", ENV_KEYS)):
        where = f"{path.relative_to(ROOT).as_posix()} `{block}`"
        entries = fm.get(block)
        if entries is None:
            if neuro:
                raise SystemExit(f"{where}: missing on a scope: neuro-co page (nco/rules/wiki-structure.md 4.3d)")
            continue
        if not isinstance(entries, list) or not entries:
            raise SystemExit(f"{where}: a non-empty list of entries")
        covered: set[str] = set()
        for n, e in enumerate(entries, 1):
            w = f"{where} entry {n}"
            if not isinstance(e, dict):
                raise SystemExit(f"{w}: a mapping")
            missing = [k for k in keys["required"] if k not in e]
            unknown = [k for k in e if k not in keys["required"] + keys["optional"]]
            if missing or unknown:
                raise SystemExit(
                    f"{w}: "
                    + (f"missing {missing}; " if missing else "")
                    + (f"unknown keys {unknown}; " if unknown else "")
                    + f"keys: {list(keys['required'])}, optional {list(keys['optional'])}"
                )
            probs = e["problems"]
            if not isinstance(probs, list) or not probs or set(probs) - problems:
                raise SystemExit(f"{w}.problems: a list of the page's problems {sorted(problems)} (got {probs!r})")
            covered |= set(probs)
            if not str(e["source"]).strip() or e["source"] == NOT_STATED:
                raise SystemExit(f"{w}.source: where the values come from (section, table, or the official code file)")
            if "note" in e and not str(e["note"]).strip():
                raise SystemExit(f"{w}.note: empty")
            if block == "training_summary":
                if e["origin"] not in ("paper", "code"):
                    raise SystemExit(f"{w}.origin: paper | code (got {e['origin']!r})")
                if e["optimizer"] not in OPTIMIZERS:
                    raise SystemExit(f"{w}.optimizer: one of {list(OPTIMIZERS)} (got {e['optimizer']!r})")
                if not _positive(e["learning_rate"], float):
                    raise SystemExit(f"{w}.learning_rate: a positive number or not-stated (got {e['learning_rate']!r})")
                for k in ("batch_size", "epochs", "instances_per_epoch", "steps"):
                    if k in e and not _positive(e[k], int):
                        raise SystemExit(f"{w}.{k}: a positive integer or not-stated (got {e[k]!r})")
                if "sizes" in e and (e["sizes"] == NOT_STATED or not _sizes(e["sizes"])):
                    raise SystemExit(f"{w}.sizes: the sizes this entry applies to, as a list (got {e['sizes']!r})")
            else:
                for k, vocab in (("distribution", DISTRIBUTION), ("sampling", SAMPLING)):
                    vals = e[k] if isinstance(e[k], list) else [e[k]]
                    if not vals or any(v not in vocab + (NOT_STATED,) for v in vals):
                        raise SystemExit(f"{w}.{k}: one or a list of {list(vocab)}, or not-stated (got {e[k]!r})")
                for k in ("train_sizes", "test_sizes"):
                    if not _sizes(e[k]):
                        raise SystemExit(f"{w}.{k}: a list of sizes, {{min, max}}, or not-stated (got {e[k]!r})")
                if "capacity" in e and not (
                    isinstance(e["capacity"], str)
                    or (isinstance(e["capacity"], dict) and all(_positive(v, float) for v in e["capacity"].values()))
                ):
                    raise SystemExit(f"{w}.capacity: {{size: capacity}} or a short formula (got {e['capacity']!r})")
        if neuro and problems - covered:
            raise SystemExit(f"{where}: no entry for {sorted(problems - covered)}")
    envs = fm.get("environment_summary") or []
    for k in ("distribution", "sampling"):
        used = {v for e in envs for v in (e[k] if isinstance(e[k], list) else [e[k]]) if v != NOT_STATED}
        tagged = set(facet(fm, ("environment", k)))
        if envs and used != tagged:
            raise SystemExit(
                f"{path.relative_to(ROOT).as_posix()}: facets.environment.{k} {sorted(tagged)} must be "
                f"the values used in `environment_summary` {sorted(used)}"
            )


def jsonable(v):
    """Dates and other YAML scalars as JSON values (keys as strings)."""
    if isinstance(v, dict):
        return {str(k): jsonable(x) for k, x in v.items()}
    if isinstance(v, list):
        return [jsonable(x) for x in v]
    return v if isinstance(v, (int, float, str, bool)) or v is None else str(v)


# `artifacts:` (nco/rules/wiki-structure.md 4.3c): the machine-readable summary of the paper's
# `## Code repository` bullets. Required on `scope: neuro-co` pages, validated wherever it appears.
WEIGHTS_STATUS = ("released", "partial", "none", "not-applicable")
WEIGHTS_LOADS = ("strict", "partial", "not-tried", "not-applicable")
VALIDATION_DATA = ("provided", "linked", "generated-by-script", "none", "not-applicable")
COMMIT = re.compile(r"^[0-9a-f]{7,40}$")


# Box tags: `<!-- box: M3.2 -->` (or `<!-- box: M3.4, M4 -->`) on its own line, directly before the
# paragraph or list item of a paper page that describes that box of the modular decomposition. With the `# wiki:`
# markers of content/code/<key>/, a tool can show the text next to the code. The box codes are the M
# columns of the generated modular-decomposition table (nco/tools/code_boxes.py). On a scope: neuro-co page, every
# box that the paper's `rows: modular-decomposition` row does not mark "None" needs at least one tagged block; M8
# (composition) is optional.
BOX_TAG = re.compile(r"^<!--\s*box:\s*(.*?)\s*-->\s*$")
BOX_NONE = re.compile(r"^\s*(none|—|-|n/a)\b", re.IGNORECASE)
OPTIONAL_BOXES = {"M8"}


def box_codes() -> list[str]:
    sys.path.insert(0, str(ROOT))
    from nco.tools.code_boxes import box_codes as codes  # the one reader of the table header (nco/tools/code_boxes.py)

    return codes()


def box_tags(text: str, codes: list[str]) -> tuple[dict[str, list[dict]], list[str]]:
    """({box: [{"section", "lines": [first, last]}]}, errors) for the tags in the body of a page."""
    lines = text.split("\n")
    start = 0
    if lines and lines[0] == "---":
        start = next(i for i in range(1, len(lines)) if lines[i] == "---") + 1
    found: dict[str, list[dict]] = {}
    errors: list[str] = []
    section, fence = "", False
    for i in range(start, len(lines)):
        line = lines[i]
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if line.startswith("#"):
            section = line.lstrip("#").strip()
            continue
        m = BOX_TAG.match(line)
        if not m:
            continue
        where = f"line {i + 1}"
        tagged = [c.strip() for c in m.group(1).split(",") if c.strip()]
        unknown = [c for c in tagged if c not in codes]
        if not tagged or unknown:
            errors.append(f"{where}: unknown box {unknown or m.group(1)!r} (known: {', '.join(codes)})")
            continue
        first = i + 1
        if (
            first >= len(lines)
            or not lines[first].strip()
            or lines[first].startswith("#")
            or BOX_TAG.match(lines[first])
        ):
            errors.append(f"{where}: a box tag must sit directly above the paragraph or list item it tags")
            continue
        last = first
        item = lines[first].lstrip().startswith(("- ", "* ")) or re.match(r"^\s*\d+\.\s", lines[first])
        while last + 1 < len(lines) and lines[last + 1].strip() and not lines[last + 1].startswith("#"):
            nxt = lines[last + 1]
            if BOX_TAG.match(nxt) or (
                item
                and re.match(r"^(\s*)([-*]|\d+\.)\s", nxt)
                and len(nxt) - len(nxt.lstrip()) <= len(lines[first]) - len(lines[first].lstrip())
            ):
                break
            last += 1
        for c in tagged:
            found.setdefault(c, []).append({"section": section, "lines": [first + 1, last + 1]})
    return found, errors


def required_boxes(fm: dict, codes: list[str]) -> list[str]:
    """The boxes the paper's modular-decomposition row fills (not "None"), M8 excepted."""
    rows = (fm.get("rows") or {}).get("modular-decomposition") or []
    if not rows:
        return []
    cells = rows[0]["cells"] if isinstance(rows[0], dict) else rows[0]
    values = [re.sub(r"\[\^[^\]]+\]", "", str(c)).strip() for c in cells[1:]]
    return [c for c, v in zip(codes, values, strict=True) if not BOX_NONE.match(v) and c not in OPTIONAL_BOXES]


def check_box_tags(path: Path, fm: dict, text: str) -> None:
    codes = box_codes()
    found, errors = box_tags(text, codes)
    where = path.relative_to(ROOT).as_posix()
    if errors:
        raise SystemExit("\n".join(f"{where} {e}" for e in errors))
    if "neuro-co" in facet(fm, ("scope",)):
        missing = [c for c in required_boxes(fm, codes) if c not in found]
        if missing:
            raise SystemExit(
                f"{where}: no `<!-- box: ... -->` tag for {missing}; tag the paragraph that describes each box "
                "(nco/rules/wiki-structure.md 4.7)"
            )


# OKF 0.3: trust from current verification events, and YAML that reads the same under YAML 1.2.
def to_instant(value) -> datetime.datetime:
    """An OKF timestamp: date-time with offset, or date-only (UTC start of day, OKF 0.3 §5)."""
    if isinstance(value, datetime.datetime):
        return value if value.tzinfo else value.replace(tzinfo=datetime.UTC)
    if isinstance(value, datetime.date):
        return datetime.datetime(value.year, value.month, value.day, tzinfo=datetime.UTC)
    return to_instant(datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00")))


def trust(fm: dict) -> dict:
    """OKF 0.3 §5.3: only events with `at >= generated.at` count; `human:` events give the human-reviewed tier."""
    events = fm.get("verified") or []
    if isinstance(events, dict):
        events = [events]  # a single bare mapping is a one-item list (§5.2)
    events = [e for e in events if isinstance(e, dict) and e.get("by") and e.get("at")]
    generated = (fm.get("generated") or {}).get("at")
    current = [e for e in events if generated is None or to_instant(e["at"]) >= to_instant(generated)]
    if any(str(e["by"]).startswith("human:") for e in current):
        tier = "human-reviewed"
    else:
        tier = "machine-confirmed" if current else "unverified"
    return {"verified_events": len(events), "verified_current": bool(current), "trust": tier}


# YAML 1.1 (what PyYAML reads) and the YAML 1.2 core schema (OKF 0.3 §4) disagree on these unquoted scalars.
YAML11_ONLY = re.compile(r"(?:^|[\[{,]\s*|:\s+|-\s+)(yes|no|on|off|y|n|Yes|No|On|Off|YES|NO|ON|OFF)\s*(?=$|[,\]}#])")
SEXAGESIMAL = re.compile(r":\s+\d+:[0-5]\d(?::[0-5]\d)?\s*$")


def yaml_portability_errors(fm_text: str) -> list[str]:
    """Unquoted values that YAML 1.1 and YAML 1.2 read differently (booleans such as `on`, sexagesimal `1:20`)."""
    errors = []
    for n, line in enumerate(fm_text.split("\n"), 2):
        code = re.sub(r"'[^']*'|\"[^\"]*\"", "''", line)  # ignore quoted text
        m = YAML11_ONLY.search(code)
        if m:
            errors.append(
                f"line {n}: unquoted `{m.group(1)}` is a boolean in YAML 1.1 but a string in YAML 1.2; quote it"
            )
        if SEXAGESIMAL.search(code):
            errors.append(f"line {n}: an unquoted `h:mm` value is a number in YAML 1.1; quote it")
    return errors


def check_yaml_portability(path: Path, fm_text: str) -> None:
    errors = yaml_portability_errors(fm_text)
    if errors:
        where = path.relative_to(ROOT).as_posix()
        raise SystemExit("\n".join(f"{where} frontmatter {e} (OKF 0.3 §4)" for e in errors))


def page_trust(key: str, fm: dict) -> dict:
    """What a paper page says about its checks: the page's own and the cells' (nco/rules/wiki-structure.md 4.11).
    `trust` is the lower of the two; `verified_current` and `verified_events` stay the page's own."""
    columns = columns_module()
    own = trust(fm)
    check = columns.columns_check(key, fm, columns.load_columns(COMPONENT_ROLES))
    return {**own, "page_trust": own["trust"], "trust": columns.lower(own["trust"], check), "columns_check": check}


def trust_report(papers: dict) -> int:
    """Print a warning for every `status: stable` paper page with no current verification (OKF 0.3 §5.3)."""
    for key, fm in sorted(papers.items()):
        t = page_trust(key, fm)
        if fm.get("status") == "stable" and t["columns_check"]["state"] in ("unchecked", "outdated"):
            why = "; ".join(t["columns_check"]["reasons"]) or "no check of its cells yet"
            print(
                f"warn  content/wiki/papers/{key}.md: status stable, but the check of its cells is not current: {why}"
            )
        if fm.get("status") == "stable" and not t["verified_current"]:
            print(
                f"warn  content/wiki/papers/{key}.md: status stable, but none of its {t['verified_events']} verified "
                "event(s) is newer than generated.at; re-validate it (OKF 0.3 §5.3)"
            )
    return 0


def check_artifacts(path: Path, fm: dict, text: str) -> None:
    where = f"{path.relative_to(ROOT).as_posix()} `artifacts`"
    art = fm.get("artifacts")
    if art is None:
        if "neuro-co" in facet(fm, ("scope",)):
            raise SystemExit(
                f"{where}: missing; a scope: neuro-co page states official_code, weights and "
                "validation_data (nco/rules/wiki-structure.md 4.3c)"
            )
        return
    if not isinstance(art, dict) or set(art) != {"official_code", "weights", "validation_data"}:
        got = sorted(art) if isinstance(art, dict) else art
        raise SystemExit(f"{where}: needs exactly the keys official_code, weights, validation_data (got {got})")
    code = art["official_code"]
    if code != "none":
        if not isinstance(code, dict) or not set(code) <= {"url", "commit", "checked"} or "url" not in code:
            raise SystemExit(f"{where}.official_code: `none`, or {{url, commit?, checked?}} (got {code})")
        url = str(code["url"])
        if not url.startswith("https://"):
            raise SystemExit(f"{where}.official_code.url: must be an https URL (got {url})")
        if url not in text:
            raise SystemExit(
                f"{where}.official_code.url: {url} does not appear on the page; link it in "
                "`## Code repository` (or list it in `sources`)"
            )
        if "\n- **Official:**" not in text:
            raise SystemExit(
                f"{where}.official_code: the page has no `- **Official:** [...]({url})` bullet in `## Code repository`"
            )
        if "commit" not in code and "checked" not in code:
            raise SystemExit(f"{where}.official_code: give the inspected `commit`, the `checked` date, or both")
        if "commit" in code and not (isinstance(code["commit"], str) and COMMIT.match(code["commit"])):
            raise SystemExit(f"{where}.official_code.commit: a quoted 7-40 character hex hash (got {code['commit']!r})")
        if "checked" in code and not re.match(r"^\d{4}-\d{2}-\d{2}$", str(code["checked"])):
            raise SystemExit(f"{where}.official_code.checked: a YYYY-MM-DD date (got {code['checked']!r})")
    weights = art["weights"]
    if not isinstance(weights, dict) or set(weights) != {"status", "loads"}:
        raise SystemExit(f"{where}.weights: needs exactly {{status, loads}} (got {weights})")
    if weights["status"] not in WEIGHTS_STATUS:
        raise SystemExit(f"{where}.weights.status: one of {list(WEIGHTS_STATUS)} (got {weights['status']!r})")
    if weights["loads"] not in WEIGHTS_LOADS:
        raise SystemExit(f"{where}.weights.loads: one of {list(WEIGHTS_LOADS)} (got {weights['loads']!r})")
    has_weights = weights["status"] in ("released", "partial")
    if has_weights == (weights["loads"] == "not-applicable"):
        raise SystemExit(
            f"{where}.weights: loads is `not-applicable` exactly when status is none or not-applicable "
            f"(got status {weights['status']}, loads {weights['loads']})"
        )
    if weights["loads"] in ("strict", "partial") and not (ROOT / "content" / "code" / path.stem).is_dir():
        raise SystemExit(
            f"{where}.weights.loads: `{weights['loads']}` needs content/code/{path.stem}/, which does not exist"
        )
    if art["validation_data"] not in VALIDATION_DATA:
        raise SystemExit(f"{where}.validation_data: one of {list(VALIDATION_DATA)} (got {art['validation_data']!r})")


USAGE_STAGES = {
    "analysis",
    "integration",
    "code",
    "validation",
    "processing",
    "re-verification",
    "port to the migrated structure and integration check",
}
USAGE_KEYS = {"by", "at", "stage", "input_tokens", "output_tokens", "total_tokens", "source"}


def check_usage(path: Path, fm: dict) -> None:
    """`analysis_usage` (core/workflows/knowledge-integration.md), optional: an entry that exists is for one agent pass
    and holds no invented number."""
    where = path.relative_to(ROOT).as_posix()
    entries = fm.get("analysis_usage")  # optional: a contributor may keep the numbers, or the passes, private
    if entries is None:
        return
    if not isinstance(entries, list):
        raise SystemExit(f"{where}: `analysis_usage` is a list of entries")
    for e in entries:
        if not isinstance(e, dict):
            raise SystemExit(f"{where}: an analysis_usage entry is a mapping")
        unknown = sorted(str(key) for key in e if key not in USAGE_KEYS)
        if unknown:
            raise SystemExit(
                f"{where}: an analysis_usage entry has keys that 4.3b does not name: {unknown}. A comma inside an "
                "unquoted value of a `{...}` entry ends the value and starts a key: quote the `source` text."
            )
        for field in ("by", "stage", "source"):
            if not e.get(field):
                raise SystemExit(f"{where}: an analysis_usage entry lacks `{field}`")
        if not isinstance(e["stage"], str) or e["stage"] not in USAGE_STAGES:
            raise SystemExit(f"{where}: analysis_usage stage `{e['stage']}` is not one of {sorted(USAGE_STAGES)}")
        for field in ("input_tokens", "output_tokens", "total_tokens"):
            if field in e and (not isinstance(e[field], int) or isinstance(e[field], bool) or e[field] < 0):
                raise SystemExit(f"{where}: analysis_usage `{field}` must be an integer, not negative")


def check_components(path: Path, fm: dict) -> None:
    """Constructive and background papers carry every component role (nco/rules/wiki-structure.md 4.5)."""
    f = fm.get("facets", {})
    comp = f.get("components") or {}
    where = path.relative_to(ROOT).as_posix()
    unknown = set(comp) - set(COMPONENT_ROLES)
    if unknown:
        raise SystemExit(f"{where}: facets.components has unknown roles {sorted(unknown)}")
    needed = "construct" in ((f.get("solver") or {}).get("role") or []) or f.get("scope") == "background"
    missing = [r for r in COMPONENT_ROLES if r not in comp]
    if needed and missing:
        raise SystemExit(f"{where}: facets.components lacks roles {missing} (write `n-a` for an absent role)")
    check_not_stated(where, fm)


def check_not_stated(where: str, fm: dict) -> None:
    """`not-stated` (nco/rules/wiki-structure.md 4.3, 4.5) stands alone in the list of a baseline or a role."""
    lists = [(f"components.{role}", facet(fm, ("components", role))) for role in COMPONENT_ROLES]
    lists.append(("training.baseline", facet(fm, ("training", "baseline"))))
    for name, values in lists:
        if NOT_STATED in values and len(values) > 1:
            raise SystemExit(f"{where}: facets.{name} mixes `{NOT_STATED}` with other values; it stands alone")
    if NOT_STATED in facet(fm, ("training", "baseline")) and "rl" not in facet(fm, ("training", "paradigm")):
        raise SystemExit(f"{where}: facets.training.baseline is `{NOT_STATED}` only for a paper that trains with RL")


# What a paper contributes besides its method (nco/rules/wiki-structure.md 4). A paper page always counts as a method,
# so the facet only adds to that; the values are a subset of a benchmark page's `contrib/` tags.
PAPER_CONTRIB = ("library",)


def check_contrib(path: Path, fm: dict) -> None:
    """`facets.contrib` is optional; when written it is a non-empty list of known values, none twice."""
    facets = fm.get("facets", {})
    where = path.relative_to(ROOT).as_posix()
    # A misplaced or misspelt key would leave the paper a method only, without a word.
    if "contrib" in fm or "contribution" in fm or "contribution" in facets:
        raise SystemExit(f"{where}: write the key as facets.contrib (nco/rules/wiki-structure.md 4.1)")
    if "contrib" not in facets:
        return
    values = facets["contrib"]
    if not isinstance(values, list) or not values or any(v not in PAPER_CONTRIB for v in values):
        bad = f"is {values!r}; it must be a list of values from {list(PAPER_CONTRIB)}, or be left out"
    elif len(set(values)) != len(values):
        bad = f"lists a value twice: {values}"
    else:
        return
    raise SystemExit(f"{where}: facets.contrib {bad} (nco/rules/wiki-structure.md 4.1)")


# Neuro-solver taxonomy (content/wiki/methods/neuro-solver-taxonomy.md; nco/rules/wiki-structure.md, section 4.2).
SOLVER_AXES = {axis: set(values) for axis, values in VOCABULARY["solver_axes"].items()}
SOLVER_OPTIONAL = {axis: set(values) for axis, values in VOCABULARY["solver_optional"].items()}


def check_solver(path: Path, fm: dict) -> None:
    """Every neuro-CO paper carries every solver axis, with values from the controlled vocabulary."""
    if fm.get("facets", {}).get("scope") != "neuro-co":
        return
    solver = fm["facets"].get("solver") or {}
    where = path.relative_to(ROOT).as_posix()
    for axis, allowed in {**SOLVER_AXES, **SOLVER_OPTIONAL}.items():
        values = solver.get(axis)
        if values is None:
            if axis in SOLVER_AXES:
                raise SystemExit(f"{where}: facets.solver.{axis} is missing (nco/rules/wiki-structure.md 4.2)")
            continue
        for v in [values] if isinstance(values, str) else values:
            if v not in allowed:
                raise SystemExit(f"{where}: facets.solver.{axis} has unknown value `{v}`")


def facet(fm: dict, path: tuple[str, ...]) -> list[str]:
    value = fm.get("facets", {})
    for part in path:
        value = (value or {}).get(part) if isinstance(value, dict) else None
    if value is None:
        return []
    return [value] if isinstance(value, str) else list(value)


# ----------------------------------------------------------------------- VRP variants (nco/rules/wiki-structure.md 4.1)
# A paper that reports results on attribute variants of the CVRP (OVRP, VRPTW, ACVRP, ...) lists them in
# `facets.variants`. The family's problem tag is for a multi-task model, one set of weights reported on two or more
# variants, whose results-<family>-<n> rows name their variant; a variant reported without it belongs to its own
# problem (asymmetry alone stays under `cvrp`). Whether a model is multi-task is for the author and the validator to
# judge. Before this facet, multi-task papers were registered under `cvrp` alone and their other variants were lost
# (RouteFinder reports 16 variants in its Table 1); the check below finds a variant code the rows name but do not list.
VARIANT_FAMILY = VOCABULARY["variant_family"]
VARIANT_CODE = re.compile(VOCABULARY["variant_grammar"])
VARIANT_MENTION = re.compile(r"(?<![A-Za-z0-9_/-])" + VOCABULARY["variant_grammar"] + r"(?![A-Za-z0-9_/-])")
VARIANT_COLUMN = "Variant"
# Views whose rows say which problems a paper addresses; a variant code named there must be listed.
VARIANT_SCAN = ("registry", "categories", "routing-taxonomy", "problem-", "results-")
# Papers whose variants were not yet registered when the check was added; each paper PR that registers them makes its
# entry stale (a warning), and the next non-paper change removes it. Never add a paper here.
VARIANTS_PENDING: set[str] = set()


def variant_key(code: str) -> str:
    """The code without the optional C, so ACVRPTW and AVRPTW are the same variant."""
    return re.sub(r"C(?=VRP)", "", code)


def is_variant(code: str) -> bool:
    """A code with at least one attribute; VRP and CVRP are the base problem, not variants."""
    return variant_key(code) != "VRP"


def has_attributes(code: str) -> bool:
    """A variant with an attribute other than asymmetry; ACVRP results may stay on the CVRP page."""
    return variant_key(code).removeprefix("A") != "VRP"


def variant_page(code: str) -> str:
    """The problem a variant belongs to outside the family: asymmetry is a geometry and C is in every variant."""
    return variant_key(code).removeprefix("A").lower()


def is_variant_view(view: str) -> bool:
    return view.startswith(f"results-{VARIANT_FAMILY}-")


def mentioned_variants(fm: dict) -> set[str]:
    """Variant codes named in the rows that say which problems the paper addresses."""
    found = set()
    for view, rows in (fm.get("rows") or {}).items():
        if view.startswith(VARIANT_SCAN):
            found |= {m.group(0) for m in VARIANT_MENTION.finditer(str(rows)) if is_variant(m.group(0))}
    return found


def check_variants(path: Path, fm: dict) -> None:
    where = path.relative_to(ROOT).as_posix()
    variants = fm.get("facets", {}).get("variants") or []
    if not isinstance(variants, list) or not all(isinstance(v, str) for v in variants):
        raise SystemExit(f"{where}: facets.variants is a list of variant codes, e.g. [CVRP, OVRP, VRPTW]")
    bad = [v for v in variants if not VARIANT_CODE.fullmatch(v)]
    if bad:
        raise SystemExit(
            f"{where}: facets.variants {bad} do not follow the variant grammar {VOCABULARY['variant_grammar']} "
            f"(attributes {', '.join(VOCABULARY['variant_attributes'])}; nco/rules/wiki-structure.md 4.1)"
        )
    keys = [variant_key(v) for v in variants]
    if len(set(keys)) != len(keys):
        raise SystemExit(f"{where}: facets.variants lists a variant twice (C is optional): {variants}")
    problems = facet(fm, ("problems",))
    family = VARIANT_FAMILY in problems
    if family and len(variants) < 2:
        raise SystemExit(
            f"{where}: problem `{VARIANT_FAMILY}` is for a multi-task model: list its two or more variants in "
            "facets.variants (nco/rules/wiki-structure.md 4.1)"
        )
    listed = set(keys)
    with_rows = set()
    for view, rows in (fm.get("rows") or {}).items():
        if not is_variant_view(view):
            continue
        if not family:
            raise SystemExit(
                f"{where}: `rows: {view}` needs problem `{VARIANT_FAMILY}` in facets.problems: the "
                f"results-{VARIANT_FAMILY}-<n> tables are for multi-task models (nco/rules/wiki-structure.md 4.1)"
            )
        for n, row in enumerate(rows, 1):
            v = row.get("variant") if isinstance(row, dict) else None
            if not isinstance(v, str) or variant_key(v) not in listed:
                raise SystemExit(f"{row_where(view, path.stem, n)}: variant {v!r} is not in facets.variants {variants}")
            with_rows.add(variant_key(v))
    no_rows = []
    for v in variants:
        if not has_attributes(v):
            if is_variant(v) and not family and "cvrp" not in problems:
                raise SystemExit(
                    f"{where}: variant {v} keeps its results on cvrp.md: add problem `cvrp` to facets.problems "
                    "(nco/rules/wiki-structure.md 4.1)"
                )
            continue
        page = variant_page(v)
        own = page in problems
        if (own or (not family)) and find_problem(page) is None:
            raise SystemExit(
                f"{where}: variant {v} belongs to problem `{page}`, which has no page yet; propose the page "
                f"{page}.md (a structural change that needs human approval; nco/rules/wiki-structure.md 4.1)"
            )
        if not family and not own:
            raise SystemExit(
                f"{where}: variant {v} needs problem `{page}` in facets.problems, or `{VARIANT_FAMILY}` if a "
                "multi-task model reports it (nco/rules/wiki-structure.md 4.1)"
            )
        on_own_page = own and any(view.startswith(f"results-{page}-") for view in fm.get("rows") or {})
        if family and variant_key(v) not in with_rows and not on_own_page:
            no_rows.append(v)
    if no_rows and path != LISTED:  # a listed entry holds no result (4.8), so it has no row to ask for
        raise SystemExit(
            f"{where}: variants {no_rows} have no row in a results-{VARIANT_FAMILY}-<n> table "
            f"(content/wiki/problems/routing/{VARIANT_FAMILY}.md; one row per model and variant) or, for a "
            "single-variant "
            "result, on the variant's own problem page with its tag"
        )
    unlisted = sorted(v for v in mentioned_variants(fm) if variant_key(v) not in listed)
    if unlisted and path.stem not in VARIANTS_PENDING:
        raise SystemExit(
            f"{where}: its rows name the VRP variants {unlisted} but facets.variants does not list them; list them "
            "and put their results where they belong (nco/rules/wiki-structure.md 4.1)"
        )
    if not unlisted and path.stem in VARIANTS_PENDING:
        print(
            f"warning: {path.stem} now registers its variants; remove it from VARIANTS_PENDING in "
            "nco/tools/build_views.py",
            file=sys.stderr,
        )


VARIANT_PARTS = re.compile(r"^(A?)((?:MD)?)(O?)C?VRP((?:MB|B)?)(L?)((?:TW)?)$")


def variant_attributes(code: str) -> list[str]:
    """The attribute letters of a code, in grammar order (C left out: every variant has capacity)."""
    return [part for part in VARIANT_PARTS.match(code).groups() if part]


def variant_coverage(papers: dict, page: Path):
    """Every variant some paper lists, with its attributes and the papers that report it; ordered by number of
    attributes, then by attribute (asymmetric and multi-depot variants last)."""
    names: dict[str, str] = {}
    for fm in papers.values():
        for v in facet(fm, ("variants",)):
            names.setdefault(variant_key(v), v)
    letters = list(VOCABULARY["variant_attributes"])

    def sort_key(k: str):
        attrs = variant_attributes(k)
        return ("A" in attrs, "MD" in attrs, len(attrs), [letters.index(a) for a in attrs])

    lines = ["| Variant | Attributes | Papers |", "|---|---|---|"]
    cited: list[str] = []
    for k in sorted(names, key=sort_key):
        keys = sorted(
            (p for p, fm in papers.items() if k in {variant_key(v) for v in facet(fm, ("variants",))}),
            key=lambda p: (int(p.rsplit("_", 1)[1]), p),
        )
        cited += keys
        attrs = ", ".join(variant_attributes(k)) or "— (base CVRP)"
        lines.append(table_row([names[k], attrs, ", ".join(paper_link(p, page) for p in keys)]))
    if len(lines) == 2:
        lines.append("| none yet | | |")
    return "\n".join(lines), cited


# ------------------------------------------------------------------------------------------------------ tags (P3)
def derived_tags(fm: dict) -> list[str]:
    tags = ["paper"] + list(fm.get("keywords") or [])
    for path, prefix in FACET_TAGS:
        tags += [f"{prefix}/{v}" for v in facet(fm, path)]
    seen, out = set(), []
    for t in tags:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def update_tags(path: Path, fm: dict) -> str:
    """The page with its one-line `tags: [...]` regenerated from the facets.

    A page without that line used to pass unchanged, so its tags were silently missing until tests/check_docs.sh
    failed on the category checks; the build now refuses it.
    """
    text = path.read_text(encoding="utf-8")
    line = "tags: [" + ", ".join(derived_tags(fm)) + "]"
    fm_text, _ = split_frontmatter(text)
    found = len(re.findall(r"^tags: \[.*\]$", fm_text, flags=re.M))
    if found != 1:
        raise SystemExit(
            f"{path.relative_to(ROOT)}: the frontmatter needs exactly one one-line `tags: [...]` (found {found}); "
            "add `tags: [paper]` and rerun tools/build_views.py, which fills it from the facets "
            "(nco/rules/wiki-structure.md 4)"
        )
    return re.sub(r"^tags: \[.*\]$", line, text, count=1, flags=re.M)


# --------------------------------------------------------------------------------------------- blocks (P4 onwards)
# A view takes the papers and the page path, and returns (markdown, cited paper keys). Views are registered by block
# name; a page opts in by containing the markers.
VIEWS: dict = {}


def view(name):
    def register(fn):
        VIEWS[name] = fn
        return fn

    return register


def axis_view(axis: str):
    """`axis-<axis>` block: one row per value of a solver axis, with the neuro-CO papers that carry it."""

    def render(papers: dict, page: Path):
        lines = ["| Value | Papers |", "|---|---|"]
        cited: list[str] = []
        for value in AXIS_ORDER[axis]:
            keys = sorted(
                (k for k, fm in papers.items() if value in facet(fm, ("solver", axis))),
                key=lambda k: (int(k.rsplit("_", 1)[1]), k),
            )
            cited += keys
            lines.append(f"| `{value}` | " + (", ".join(paper_link(k, page) for k in keys) or "none yet") + " |")
        return "\n".join(lines), cited

    return render


VIEWS["variant-coverage"] = variant_coverage


@view("papers-by-problem")
def papers_by_problem(papers: dict, page: Path):
    """The processed papers of every problem page, from `facets.problems`. Generated because a paper pull request
    cannot edit the index that holds it."""
    lines = ["| Page | Processed papers |", "|---|---|"]
    cited: list[str] = []
    for problem in sorted((WIKI / "problems").glob("*/*.md"), key=lambda p: (p.parent.name, p.name)):
        if problem.stem in ("index", "taxonomy"):
            continue
        keys = sorted(
            (k for k, fm in papers.items() if problem.stem in {problem_page(t) for t in facet(fm, ("problems",))}),
            key=lambda k: (int(k.rsplit("_", 1)[1]), k),
        )
        cited += keys
        link = f"[{problem.name}]({posixpath.relpath(problem.as_posix(), page.parent.as_posix())})"
        lines.append(f"| {link} | " + (", ".join(paper_link(k, page) for k in keys) or "none yet") + " |")
    return "\n".join(lines), cited


AXIS_ORDER = VOCABULARY["axis_order"]
for _axis in AXIS_ORDER:
    VIEWS[f"axis-{_axis.replace('_', '-')}"] = axis_view(_axis)


# `facet-<name>` blocks of content/wiki/taxonomy.md: the papers on each value of one or several facets. Known values
# come first, in vocabulary order (nco/rules/wiki-structure.md, section 4); any other value in use follows.
FACET_VIEWS = {
    "facet-domains": [
        (
            "domains",
            ("domains",),
            [*VOCABULARY["domain_folders"], *VOCABULARY["domains_without_folder"]],
        )
    ],
    "facet-geometry": [("geometry", ("geometry",), VOCABULARY["geometry"])],
    "facet-agents": [("agents", ("agents",), VOCABULARY["agents"])],
    "facet-environment": [
        (name, ("environment", name), [])
        for name in ("fleet", "demand", "reward", "dynamics", "sampling", "distribution")
    ],
}


def facet_view(specs):
    def render(papers: dict, page: Path):
        multi = len(specs) > 1
        lines = [
            "| Facet | Value | Papers |" if multi else "| Value | Papers |",
            "|---|---|---|" if multi else "|---|---|",
        ]
        cited: list[str] = []
        for label, path, known in specs:
            used = []
            for fm in papers.values():
                used += [v for v in facet(fm, path) if v not in used]
            for value in known + sorted(v for v in used if v not in known):
                keys = sorted(
                    (k for k, fm in papers.items() if value in facet(fm, path)),
                    key=lambda k: (int(k.rsplit("_", 1)[1]), k),
                )
                cited += keys
                cells = ([f"`{label}`"] if multi else []) + [
                    f"`{value}`",
                    ", ".join(paper_link(k, page) for k in keys) or "none yet",
                ]
                lines.append(table_row(cells))
        return "\n".join(lines), cited

    return render


for _name, _specs in FACET_VIEWS.items():
    VIEWS[_name] = facet_view(_specs)


# Results by setup. A paper that reports on a problem defines each of its setups in `results_setups`, next to
# `rows: results-<problem>-<n>`: {title, text, columns, ranking}. `columns` is the header of the table after `Paper`
# (labels, value columns, Reproduction, Source); `ranking` is optional: {label, columns, metric: gap|value,
# better: lower|higher}, and the ranking page ranks each column it names. Every paper that reports on a setup carries
# the same definition (a paper that leaves must not change what another page says), and the build refuses two that
# differ. The block `setups-<problem>` on the problem page writes the headings, texts and tables of all its setups.
SETUP_VIEW = re.compile(r"results-(?P<problem>[a-z0-9-]+)-(?P<n>[1-9]\d*)")
SETUP_FIELDS = {"title", "text", "columns", "ranking"}
RANKING_FIELDS = {"label", "columns", "metric", "better"}
RESULTS_INTRO = (
    "Reported results of the processed papers on this problem, grouped by setup. The Reproduction column holds values "
    "measured with this repository's `results.py`, never replacing a reported value."
)
NO_RESULTS = "No processed paper reports results on this problem yet."
# The table of a problem page's `problem-<page>` block: the build writes its header, so the block can be empty.
PROBLEM_HEADER = [
    "| Paper | Formulation / assumptions | Instances | Reported results | Notes | Source |",
    "|---|---|---|---|---|---|",
]
LINE_BAD = re.compile(r"[\x00-\x1f\x7f\x85\u2028\u2029|]|<!--|-->|\]\(|\[\^|(?<![A-Za-z])generated:")
# what a paragraph of a setup text may not start with, or hold anywhere (it is checked after the whitespace inside the
# paragraph is collapsed, so a wrapped line that starts with `- ` or `2020. ` is fine)
TEXT_START = re.compile(r"[#|>]|[-*+]\s|\d+[.)]\s|```|~~~|[-*_=]{3,}|[-*+]$|\d+[.)]$|\[\^|\[[^\]]*\]:|<[A-Za-z/!]")
TEXT_BAD = re.compile(r"<!--|-->|\[\^|\]\((?!https?://)|<[A-Za-z/!][^>]*>|(?<![A-Za-z])generated:")


def setup_letter(n: int) -> str:
    """The letter that names setup `n` in headings: A for 1, up to Z; the number after that."""
    return chr(ord("A") + n - 1) if 1 <= n <= 26 else str(n)


def setup_text(text: str) -> str:
    """A setup's text with the whitespace inside each paragraph collapsed: the paragraphs and nothing else are kept."""
    return "\n\n".join(" ".join(p.split()) for p in re.split(r"\n[ \t]*\n", text.strip()) if p.strip())


def squash(value):
    """A setup definition in the form two papers' copies are compared and printed in."""
    if isinstance(value, dict):
        return {k: (setup_text(v) if k == "text" else squash(v)) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [squash(v) for v in value]
    return " ".join(value.split()) if isinstance(value, str) else value


def check_setup(where: str, view: str, d: object) -> None:
    """One `results_setups` entry: the fields, their types, and the header the table is built from. The text is plain
    paragraphs (no heading, list, table, quote, code block, footnote, comment or relative link), so that it cannot
    change the structure of the page it is written on."""
    at = f"{where} `results_setups: {view}`"
    if not isinstance(d, dict) or not SETUP_FIELDS - {"ranking"} <= set(d) <= SETUP_FIELDS:
        raise SystemExit(f"{at}: a mapping with title, text, columns and optionally ranking")
    if not isinstance(d["title"], str) or not d["title"].strip() or LINE_BAD.search(d["title"]):
        raise SystemExit(f"{at}: `title` is one line of plain text, not empty, without `|`, `](` or a comment")
    text = d["text"]
    paragraphs = [p for p in setup_text(text).split("\n\n") if p] if isinstance(text, str) else []
    if not paragraphs or any(TEXT_START.match(p) or TEXT_BAD.search(p) for p in paragraphs):
        raise SystemExit(
            f"{at}: `text` is plain paragraphs: no heading, list, table, quote, code block, footnote, comment or "
            "relative link"
        )
    cols = d["columns"]
    if (
        not isinstance(cols, list)
        or not all(isinstance(c, str) and c.strip() and not LINE_BAD.search(c) for c in cols)
        or len(set(cols)) != len(cols)
    ):
        raise SystemExit(f"{at}: `columns` is a list of distinct one-line names without `|`, `](` or a comment")
    value_cols = [c for c in cols if c not in LABEL_COLUMNS]
    labels = [c for c in cols[:-2] if c in LABEL_COLUMNS]
    if (
        "Paper" in cols
        or cols[-2:] != [REPRO_COLUMN, "Source"]
        or cols[: len(labels)] != labels
        or not labels
        or len(labels) + len(value_cols) != len(cols) - 2
        or not value_cols
    ):
        raise SystemExit(
            f"{at}: `columns` follows `Paper`: label columns first, then one or more value columns, then "
            f"`{REPRO_COLUMN}` and `Source`"
        )
    rank = d.get("ranking")
    if rank is None:
        return
    if (
        not isinstance(rank, dict)
        or set(rank) != RANKING_FIELDS
        or not isinstance(rank["label"], str)
        or not rank["label"].strip()
        or LINE_BAD.search(rank["label"])
        or rank["metric"] not in ("gap", "value")
        or rank["better"] not in ("lower", "higher")
        or not isinstance(rank["columns"], list)
        or not rank["columns"]
        or not all(c in value_cols for c in rank["columns"])
    ):
        raise SystemExit(
            f"{at}: `ranking` is {{label (one line), columns (value columns of the table), "
            "metric gap or value, better lower or higher}"
        )


def all_setups(papers: dict) -> dict[str, list[dict]]:
    """{problem: [setup, ...]} from the `results_setups` of the papers, checked: every `results-` rows view has a
    definition, no definition lacks rows, and papers that share a setup define it alike."""
    seen: dict[str, tuple[str, dict]] = {}
    for key, fm in sorted(papers.items()):
        where = f"{PAPERS.relative_to(ROOT).as_posix()}/{key}.md"
        given = fm.get("results_setups") or {}
        if not isinstance(given, dict):
            raise SystemExit(f"{where}: `results_setups` is a mapping from a results view to its setup")
        views = {v for v in (fm.get("rows") or {}) if v.startswith("results-")}
        if views - set(given):
            raise SystemExit(f"{where}: `rows` has {sorted(views - set(given))} with no `results_setups` entry")
        if set(given) - views:
            raise SystemExit(f"{where}: `results_setups` has {sorted(set(given) - views)} with no `rows`")
        for view, d in given.items():
            if not SETUP_VIEW.fullmatch(view):
                raise SystemExit(f"{where} `results_setups: {view}`: the name is results-<problem>-<n>")
            check_setup(where, view, d)
            if view in seen and squash(seen[view][1]) != squash(d):
                raise SystemExit(f"{where} `results_setups: {view}` differs from the definition in {seen[view][0]}")
            seen.setdefault(view, (f"{key}.md", squash(d)))
    out: dict[str, list[dict]] = {}
    for view, (_, d) in seen.items():
        m = SETUP_VIEW.fullmatch(view)
        out.setdefault(m["problem"], []).append(
            {**d, "view": view, "n": int(m["n"]), "letter": setup_letter(int(m["n"]))}
        )
    return {p: sorted(v, key=lambda s: s["n"]) for p, v in out.items()}


def setup_header(setup: dict) -> list[str]:
    """The two header lines of a setup's table."""
    return [table_row(["Paper", *setup["columns"]]), "|---" * (len(setup["columns"]) + 1) + "|"]


def setups_view(name: str, papers: dict, page: Path) -> tuple[str, list[str]]:
    """The body of `## Results by setup` of a problem page: an introduction, then each setup's heading, text, table."""
    problem = name[len("setups-") :]
    if page.stem != problem:
        raise SystemExit(f"{page.relative_to(ROOT).as_posix()}: block `{name}` belongs on the page {problem}.md")
    setups = all_setups(papers).get(problem, [])
    if not setups:
        return NO_RESULTS, []
    parts, cited = [RESULTS_INTRO], []
    for setup in setups:
        table, keys = row_view(setup["view"], papers, page, setup_header(setup))
        parts.append(f"### Setup {setup['letter']}: {setup['title']}\n\n{setup_text(setup['text'])}\n\n{table}")
        cited.extend(keys)
    return "\n\n".join(parts), cited


def ranking_tables(papers: dict, page: Path):
    out = []
    for problem, setups in sorted(all_setups(papers).items()):
        prob = next((p for d in DOMAIN_FOLDERS if (p := WIKI / "problems" / d / f"{problem}.md").is_file()), None)
        if prob is None:
            raise SystemExit(f"results_setups for `{problem}`: there is no problem page problems/<domain>/{problem}.md")
        for setup in setups:
            spec = setup.get("ranking")
            if not spec:
                continue
            link = f"[{spec['label']}]({posixpath.relpath(prob.as_posix(), page.parent.as_posix())}#results-by-setup)"
            lower = spec["better"] == "lower"
            for col in spec["columns"]:
                best, single = {}, {}
                for key, fm in papers.items():
                    for r in (fm.get("rows") or {}).get(setup["view"], []):
                        v = reported_number(r["reported"], col, spec["metric"])
                        if v is None:
                            continue
                        for target, ok in ((best, True), (single, isinstance(r, dict) and r.get("single"))):
                            if ok and (key not in target or (v < target[key] if lower else v > target[key])):
                                target[key] = v
                out.append((link, col, spec, best, single))
    return out


def ranked(values: dict, spec: dict) -> list[tuple[int, str, float]]:
    lower = spec["better"] == "lower"
    order = sorted(values.items(), key=lambda kv: (kv[1] if lower else -kv[1], kv[0]))
    res, rank, prev = [], 0, None
    for i, (k, v) in enumerate(order):
        if v != prev:
            rank, prev = i + 1, v
        res.append((rank, k, v))
    return res


def fmt_ranks(values: dict, spec: dict, page: Path) -> str:
    if len(values) < 2:
        return "—"
    unit = "%" if spec["metric"] == "gap" else ""
    items = ranked(values, spec)
    return "; ".join(f"{r}: {paper_link(k, page)} {v:g}{unit}" for r, k, v in items)


# Training budgets and environment sizes, generated from `training_summary` / `environment_summary`.
def fmt_number(v) -> str:
    """1e-4 -> $10^{-4}$, 3e-4 -> $3\\times10^{-4}$, 1024 -> 1,024; not-stated -> not stated."""
    if v == NOT_STATED:
        return "not stated"
    if isinstance(v, float) and v < 0.01:
        mant, exp = f"{v:e}".split("e")
        m = float(mant)
        return f"$10^{{{int(exp)}}}$" if m == 1 else f"${m:g}\\times10^{{{int(exp)}}}$"
    return f"{v:,}" if isinstance(v, int) else f"{v:g}"


def fmt_sizes(v) -> str:
    if v == NOT_STATED:
        return "not stated"
    if isinstance(v, dict):
        return f"{v['min']:,}–{v['max']:,}"
    return " / ".join(f"{x:,}" if isinstance(x, int) else str(x) for x in v)


def summary_papers(papers: dict, block: str) -> list[str]:
    return sorted((k for k, fm in papers.items() if fm.get(block)), key=lambda k: (int(k.rsplit("_", 1)[1]), k))


@view("training-budget")
def training_budget(papers: dict, page: Path):
    lines = [
        "| Paper | Problems (sizes) | Origin | Optimizer | Learning rate | Batch | Epochs × instances per epoch "
        "| Source |",
        "|---|---|---|---|---|---|---|---|",
    ]
    keys = summary_papers(papers, "training_summary")
    for k in keys:
        for e in papers[k]["training_summary"]:
            probs = ", ".join(p.upper() for p in e["problems"])
            if "sizes" in e:
                probs += f" ({fmt_sizes(e['sizes'])})"
            if "model" in e:
                probs += f", {e['model']}"
            budget = f"{fmt_number(e['epochs'])} × {fmt_number(e['instances_per_epoch'])}"
            if "steps" in e:
                budget += f"; {fmt_number(e['steps'])} steps"
            note = f" ({e['note']})" if "note" in e else ""
            lines.append(
                table_row(
                    [
                        paper_link(k, page),
                        probs,
                        e["origin"],
                        e["optimizer"].replace("-", " "),
                        fmt_number(e["learning_rate"]),
                        fmt_number(e["batch_size"]),
                        budget + note,
                        f"{e['source']} [^{k}]",
                    ]
                )
            )
    return "\n".join(lines), keys


@view("environment-sizes")
def environment_sizes(papers: dict, page: Path):
    lines = [
        "| Paper | Problems | Distribution | Sampling | Train sizes | Test sizes | Capacity | Source |",
        "|---|---|---|---|---|---|---|---|",
    ]
    keys = summary_papers(papers, "environment_summary")
    vals = lambda v: ", ".join(f"`{x}`" for x in (v if isinstance(v, list) else [v]))
    for k in keys:
        for e in papers[k]["environment_summary"]:
            cap = e.get("capacity", "—")
            if isinstance(cap, dict):
                cap = ", ".join(f"{fmt_number(c)} at {n}" for n, c in cap.items())
            note = f" ({e['note']})" if "note" in e else ""
            lines.append(
                table_row(
                    [
                        paper_link(k, page),
                        ", ".join(p.upper() for p in e["problems"]),
                        vals(e["distribution"]),
                        vals(e["sampling"]),
                        fmt_sizes(e["train_sizes"]),
                        fmt_sizes(e["test_sizes"]) + note,
                        str(cap),
                        f"{e['source']} [^{k}]",
                    ]
                )
            )
    return "\n".join(lines), keys


# A ranking needs someone to compare with: a column is listed once two papers report on it.
NOTHING_SHARED = "No column is reported by two models yet."


def shared_rankings(papers: dict, page: Path):
    return [t for t in ranking_tables(papers, page) if len(t[3]) > 1]


@view("ranking-setups")
def ranking_setups(papers: dict, page: Path):
    lines = [
        "| Setup | Column | Best reported configuration (rank: model, result) | Single construction |",
        "|---|---|---|---|",
    ]
    cited = set()
    tables = shared_rankings(papers, page)
    if not tables:
        return NOTHING_SHARED, []
    for link, col, spec, best, single in tables:
        cited |= set(best)
        better = "higher is better" if spec["better"] == "higher" else "lower is better"
        lines.append(
            table_row(
                [
                    link,
                    f"{col} ({spec['metric']}, {better})",
                    fmt_ranks(best, spec, page),
                    fmt_ranks(single, spec, page),
                ]
            )
        )
    return "\n".join(lines), sorted(cited)


@view("ranking-global")
def ranking_global(papers: dict, page: Path):
    tables = shared_rankings(papers, page)
    if not tables:
        # Every neuro-CO model stays named on the page, without a rank.
        keys = sorted(k for k in papers if facet(papers[k], ("scope",)) == ["neuro-co"])
        names = ", ".join(paper_link(k, page) for k in keys)
        return f"{NOTHING_SHARED} Models with a page so far: {names}." if keys else NOTHING_SHARED, keys
    stats: dict[str, dict] = {}
    for _link, _col, spec, best, single in tables:
        for name, values in (("best", best), ("single", single)):
            if len(values) < 2:
                continue
            for r, k, _v in ranked(values, spec):
                s = stats.setdefault(k, {"best": [0, 0], "single": [0, 0]})
                s[name][1] += 1
                s[name][0] += r == 1
    lines = [
        "| Model | Problems with results | Shared columns ranked first (best configuration) | "
        "Shared columns ranked first (single construction) |",
        "|---|---|---|---|",
    ]
    keys = sorted(papers, key=lambda k: (int(k.rsplit("_", 1)[1]), k))
    cited = []
    for k in keys:
        if facet(papers[k], ("scope",)) != ["neuro-co"]:
            continue
        probs = sorted(
            {
                v.split("-")[1] if v.count("-") == 2 else v[len("results-") :].rsplit("-", 1)[0]
                for v in (papers[k].get("rows") or {})
                if v.startswith("results-")
            }
        )
        s = stats.get(k, {"best": [0, 0], "single": [0, 0]})
        cell = lambda w, n: f"{w} of {n}" if n else "none shared"
        lines.append(
            table_row([paper_link(k, page), f"{len(probs)} ({', '.join(probs)})", cell(*s["best"]), cell(*s["single"])])
        )
        cited.append(k)
    return "\n".join(lines), cited


# Components (nco/rules/wiki-structure.md 4.5): fixed roles, open block vocabulary.
COMPONENT_ROLES = VOCABULARY["component_roles"]
BLOCKS = WIKI / "components" / "blocks"


def block_link(block: str, page: Path) -> str:
    target = BLOCKS / f"{block}.md"
    if block == "n-a" or not target.exists():
        return f"`{block}`"
    return f"[`{block}`]({posixpath.relpath(target.as_posix(), page.parent.as_posix())})"


@view("component-blocks")
def component_blocks(papers: dict, page: Path):
    """Every building block in use: the roles it fills, the papers and the solver types it appears in."""
    found: dict[str, dict] = {}
    for key, fm in papers.items():
        for role in COMPONENT_ROLES:
            for b in facet(fm, ("components", role)):
                if b in ("n-a", NOT_STATED):
                    continue
                e = found.setdefault(b, {"roles": [], "papers": [], "types": []})
                for lst, v in ((e["roles"], role), (e["papers"], key)):
                    if v not in lst:
                        lst.append(v)
                for r in facet(fm, ("solver", "role")) or (
                    ["background"] if facet(fm, ("scope",)) == ["background"] else []
                ):
                    if r not in e["types"]:
                        e["types"].append(r)
    lines = ["| Block | Roles | Papers | Solver types |", "|---|---|---|---|"]
    cited: list[str] = []
    order = lambda k: (int(k.rsplit("_", 1)[1]), k)
    for b in sorted(found):
        e = found[b]
        ks = sorted(e["papers"], key=order)
        cited += ks
        lines.append(
            table_row(
                [
                    block_link(b, page),
                    ", ".join(e["roles"]),
                    ", ".join(paper_link(k, page) for k in ks),
                    ", ".join(f"`{t}`" for t in e["types"]),
                ]
            )
        )
    return "\n".join(lines), cited


def paper_link(key: str, page: Path) -> str:
    rel = posixpath.relpath((PAPERS / f"{key}.md").as_posix(), page.parent.as_posix())
    return f"[`{key}`]({rel})"


def ensure_sources(text: str, page: Path, keys: list[str], papers: dict, listed: dict | None = None) -> str:
    """Append a `sources` entry for every cited paper the page does not list yet."""
    fm_text, body = split_frontmatter(text)
    if not fm_text:
        return text  # index.md pages have no frontmatter (OKF reserved) and therefore no footnotes
    fm = parse_frontmatter(fm_text, page)
    have = {s.get("id") for s in fm.get("sources") or []}
    missing = [k for k in keys if k not in have]
    if not missing:
        return text
    listed = listed or {}
    missing.sort(key=lambda k: k in listed)  # listed ones last, where `drop_listed_sources` and a rebuild put them
    rel = posixpath.relpath(PAPERS.as_posix(), page.parent.as_posix())
    prefix = "" if rel == "." else rel + "/"
    entries = "".join(
        f"  - id: {k}\n    resource: {listed[k]['source'] if k in listed else f'{prefix}{k}.md'}\n"
        f"    title: {json.dumps((listed.get(k) or papers[k])['title'], ensure_ascii=False)}\n"
        + ("    listed: true\n" if k in listed else "")
        for k in missing
    )
    fm_text = re.sub(r"^sources:[ \t]*\[\s*\][ \t]*$", "sources:", fm_text, flags=re.M)  # an empty inline list
    if re.search(r"^sources:\s*$", fm_text, re.M):
        lines = fm_text.rstrip("\n").split("\n")
        i = next(n for n, line in enumerate(lines) if line.startswith("sources:"))
        j = i + 1
        while j < len(lines) and (lines[j].startswith("  ") or not lines[j].strip()):
            j += 1
        lines.insert(j, entries.rstrip("\n"))
        fm_text = "\n".join(lines) + "\n"
    elif "\ngenerated:" in fm_text:
        fm_text = fm_text.replace("\ngenerated:", "\nsources:\n" + entries.rstrip("\n") + "\ngenerated:", 1)
    else:
        fm_text = fm_text.rstrip("\n") + "\nsources:\n" + entries.rstrip("\n") + "\n"  # neither key: append at the end
    return "---\n" + fm_text + "---\n" + body


def ensure_footnotes(text: str, page: Path, keys: list[str]) -> str:
    """Every `[^key]` a block cites needs a definition on the page; add a minimal one at the end when it is missing."""
    missing = [k for k in keys if f"[^{k}]" in text and not re.search(rf"^\[\^{re.escape(k)}\]:", text, re.M)]
    if not missing:
        return text
    return text.rstrip("\n") + "\n" + "".join(f"\n[^{k}]: {paper_link(k, page)}." for k in missing) + "\n"


# ------------------------------------------------------------------------------- listed papers (nco/rules 4.8)
# Papers read and checked that have no page here. `content/meta/listed.yaml` holds their facets and source, and only the
# blocks below name them: `described-problem-<page>`, `used-<kind>-<value>` and `papers-to-add`. Each lists every paper
# with that value, processed ones linked to their page, so a listed paper that gets a page swaps its link by itself.
LISTED = ROOT / "content" / "meta" / "listed.yaml"
LISTED_KEY = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*_[A-Za-z]+(?:-[A-Za-z]+)*_\d{4}")
LISTED_FIELDS = ("key", "title", "year", "source", "facets", "described_in", "checked")
# What an entry may hold where the vocabulary has no list (nco/rules/wiki-structure.md 4.3): checked here because a
# listed paper has no page where a person would see a misspelt value.
LISTED_VALUES = {
    "scope": ["neuro-co", "background"],
    "paradigm": ["supervised", "rl", "self-improvement", "unsupervised"],
    "inference": [
        "greedy",
        "sampling",
        "beam-search",
        "active-search",
        "augmentation",
        "ensemble",
        "multi-start",
        "constrained",
    ],
}
# facet path -> the values an entry may use
LISTED_ALLOWED = {
    ("scope",): LISTED_VALUES["scope"],
    ("domains",): [*VOCABULARY["domain_folders"], *VOCABULARY["domains_without_folder"]],
    ("geometry",): VOCABULARY["geometry"],
    ("agents",): VOCABULARY["agents"],
    ("training", "paradigm"): LISTED_VALUES["paradigm"],
    ("inference",): LISTED_VALUES["inference"],
}
# an address that stays whole in a table cell, a Markdown link and an unquoted YAML value
LISTED_ADDRESS = re.compile(r"https://[^\s|()<>\[\]\"'`#]*[^\s|()<>\[\]\"'`:.,#]")
LISTED_FACETS = (
    "scope",
    "domains",
    "problems",
    "variants",
    "geometry",
    "agents",
    "solver",
    "training",
    "inference",
    "components",
)
# kind of a `used-<kind>-<value>` block -> where the value is in the facets (`block` and `role` look at components)
USED_FACETS = {"solver": ("solver", "role"), "train": ("training", "paradigm"), "infer": ("inference",)}
NO_BLOCK_PAGE = ("n-a", NOT_STATED, "mask", "action-set")  # nco/rules/wiki-structure.md 4.5
LISTED_BLOCK = re.compile(
    r"described-problem-[a-z0-9-]+|used-(?:block|role|solver|train|infer)-[a-z0-9-]+|papers-to-add"
)
# a `sources` entry the builder added for a listed paper, marked so that a hand-written one is never touched
LISTED_SOURCE = re.compile(r'^  - id: \S+\n    resource: \S+\n    title: ".*"\n    listed: true\n', re.M)


# who made a check: a tool with its model (and role), or a named person (core/rules/okf-conventions.md, "Trust")
CHECKED_BY = re.compile(r"human:\S+|[\w.-]+/[^\s/]+")


def check_checked(where: str, e: dict) -> None:
    """The last test of an entry, so that a writer can run every other one before the check exists."""
    if "checked" not in e:
        raise SystemExit(
            f"{where}: the fields of this entry pass; `checked` is missing (the validator gives it). "
            "Nothing after this entry was checked: run again once it is written"
        )
    checked = e["checked"]
    if not isinstance(checked, dict) or set(checked) != {"by", "at"} or not checked["by"]:
        raise SystemExit(f"{where}: `checked` holds `by` and `at` of the validator's check")
    if not CHECKED_BY.fullmatch(str(checked["by"])):
        raise SystemExit(f"{where}: `checked.by` is `<tool>/<model-id>#<role>` or `human:<id>`")
    try:
        to_instant(checked["at"])
    except ValueError:
        raise SystemExit(f"{where}: `checked.at` is not a date") from None


def refuse_stand_in(where: str, e: dict) -> None:
    """A stand-in check is for trying an entry in memory; an entry read from a file may not hold one."""
    columns_module()  # puts the root on the path
    from nco.tools import listed_entry

    if e["checked"]["by"] in listed_entry.STAND_INS:
        raise SystemExit(f"{where}: {e['key']}: `checked.by` is a stand-in of the tools, not a check")


def check_listed_entry(where: str, e) -> None:
    if not isinstance(e, dict) or set(e) | {"checked"} != set(LISTED_FIELDS):
        raise SystemExit(f"{where}: each entry has exactly the fields {list(LISTED_FIELDS)} (nco/rules 4.8)")
    where = f"{where}: {e['key']}"
    if not LISTED_KEY.fullmatch(str(e["key"])):
        raise SystemExit(f"{where}: not a paper key (<Model>_<Author>_<Year>)")
    if not isinstance(e["title"], str) or not e["title"].strip() or not isinstance(e["year"], int):
        raise SystemExit(f"{where}: `title` is text and `year` a number")
    if not isinstance(e["source"], str) or not LISTED_ADDRESS.fullmatch(e["source"]):
        raise SystemExit(f"{where}: `source` is the https address of the version read")
    facets = e["facets"]
    if not isinstance(facets, dict) or not {"scope", "components"} <= set(facets) <= set(LISTED_FACETS):
        raise SystemExit(f"{where}: `facets` holds `scope`, `components` and others of {list(LISTED_FACETS)}")
    check_solver(LISTED, e)
    check_components(LISTED, e)
    for facets_path, allowed in LISTED_ALLOWED.items():
        unknown = [v for v in facet(e, facets_path) if v not in allowed]
        if unknown:
            raise SystemExit(f"{where}: facets.{'.'.join(facets_path)} has unknown values {unknown}")
    check_variants(LISTED, e)
    problems = facet(e, ("problems",))
    for problem in problems:
        if find_problem(problem_page(problem)) is None:
            raise SystemExit(f"{where}: problem `{problem}` has no problem page")
    described = e["described_in"] or {}
    if (
        not isinstance(described, dict)
        or set(described) != set(problems)
        or not all(isinstance(v, str) and v.strip() and "\n" not in v.strip() for v in described.values())
    ):
        raise SystemExit(f"{where}: `described_in` gives the section of the source for each problem: {problems}")
    check_checked(where, e)


def load_listed(papers: dict, path: Path = LISTED) -> dict[str, dict]:
    """The listed papers that have no page, by key. Every entry is checked; one whose paper has a page is left out."""
    if not path.exists():
        return {}
    where = LISTED.relative_to(ROOT).as_posix()
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not isinstance(entries, list):
        raise SystemExit(f"{where}: a list of entries")
    pages = {(kind, i): key for key, fm in papers.items() for kind, ids in external_ids(fm).items() for i in ids}
    others = {p.stem for folder in ("reviews", "benchmarks") for p in (WIKI / folder).glob("*_*.md")}
    listed: dict[str, dict] = {}
    seen: set[str] = set()
    for e in entries:
        check_listed_entry(where, e)
        refuse_stand_in(where, e)
        key = e["key"]
        if key in seen:
            raise SystemExit(f"{where}: {key} is listed twice")
        seen.add(key)
        if key in others:
            raise SystemExit(f"{where}: {key} has a review or benchmark page, which is not listed")
        if key in papers:
            continue
        for kind, ids in external_ids({"sources": [{"resource": e["source"]}]}).items():
            for i in ids:
                if (kind, i) in pages:
                    raise SystemExit(
                        f"{where}: content/wiki/papers/{pages[kind, i]}.md has the source of {key}: "
                        "one paper, so its page takes the listed key"
                    )
        listed[key] = e
    return listed


def check_listed_block(where: str, name: str, page: Path) -> None:
    """A listed block must name something: a misspelt one would only ever say that there is nothing."""
    if name == "papers-to-add":
        return
    if name.startswith("described-problem-"):
        kind, value = "problem", name[len("described-problem-") :]
    else:
        kind, value = name.split("-", 2)[1:]
    known = {
        "solver": SOLVER_AXES["role"],
        "train": LISTED_VALUES["paradigm"],
        "infer": LISTED_VALUES["inference"],
        "role": COMPONENT_ROLES,
    }.get(kind)
    if known is not None and value not in known:
        raise SystemExit(f"{where}: block `{name}` names no {kind} value; one of {sorted(known)}")
    if kind in ("problem", "block", "role") and page.stem != value:
        raise SystemExit(f"{where}: block `{name}` belongs on the page {value}.md")


def listed_view(name: str, papers: dict, listed: dict, page: Path) -> tuple[str, list[str]]:
    """The inside of a listed block and the keys it cites."""
    every = {**listed, **papers}
    order = sorted(every, key=lambda k: (int(k.rsplit("_", 1)[1]), k))

    def link(key: str) -> str:
        return paper_link(key, page) if key in papers else f"[`{key}`]({listed[key]['source']})"

    def note() -> str:
        count = f"{len(every)} paper" + ("s" if len(every) != 1 else "")
        return f"Listed from {count} ({len(papers)} with a page, {len(every) - len(papers)} without); not a survey."

    def blocks(key: str) -> list[str]:
        roles = (facet(every[key], ("components", role)) for role in COMPONENT_ROLES)
        return list(dict.fromkeys(b for values in roles for b in values if b not in ("n-a", NOT_STATED)))

    if name == "papers-to-add":
        users = Counter(b for key in every for b in blocks(key))  # 4.5: a page from the second user on
        todo = []
        for key in order:
            if key in listed:
                missing = [
                    b
                    for b in blocks(key)
                    if users[b] > 1 and b not in NO_BLOCK_PAGE and not (BLOCKS / f"{b}.md").exists()
                ]
                problems = ", ".join(f"`{p}`" for p in facet(listed[key], ("problems",))) or "none"
                todo.append((len(missing), key, problems, ", ".join(f"`{b}`" for b in missing) or "none"))
        todo.sort(key=lambda row: row[0])
        rows = [[link(key), problems, missing] for _, key, problems, missing in todo]
        lines = ["| Paper | Problems | Block pages still missing |", "|---|---|---|"]
        lines += [table_row(r) for r in rows] or [table_row(["none", "", ""])]
        return "\n".join(lines) + f"\n\n{note()}", [key for _, key, _, _ in todo]

    keys: list[str] = []
    rows = []
    if name.startswith("described-problem-"):
        wanted = name[len("described-problem-") :]
        lines = ["| Paper | Described in |", "|---|---|"]
        for key in order:
            tags = [t for t in facet(every[key], ("problems",)) if problem_page(t) == wanted]
            if tags:
                where = (
                    "its page"
                    if key in papers
                    else "; ".join(dict.fromkeys(listed[key]["described_in"][t] for t in tags))
                )
                keys.append(key)
                rows.append([link(key), where.replace("|", "\\|")])
    else:
        _, kind, value = name.split("-", 2)
        lines = ["| Paper |", "|---|"]
        for key in order:
            if kind == "block":
                has = value in blocks(key)
            elif kind == "role":
                has = any(b != "n-a" for b in facet(every[key], ("components", value)))
            else:
                has = value in facet(every[key], USED_FACETS[kind])
            if has:
                keys.append(key)
                rows.append([link(key)])
    lines += [table_row(r) for r in rows] or [table_row(["none yet"] + [""] * (count_cells(lines[0]) - 1))]
    return "\n".join(lines) + f"\n\n{note()}", keys


def drop_listed_sources(text: str) -> str:
    """Remove the `sources` entries of listed papers, so that `ensure_sources` writes the ones that still hold."""
    fm_text, body = split_frontmatter(text)
    if not LISTED_SOURCE.search(fm_text):
        return text
    fm_text = LISTED_SOURCE.sub("", fm_text)
    fm_text = re.sub(r"^sources:\n(?!  )", "", fm_text, flags=re.M)
    return "---\n" + fm_text + "---\n" + body


KEY_SPAN = re.compile(r"`(?:(?:papers|reviews|benchmarks)/)?([A-Za-z0-9]+_[A-Z][A-Za-z-]+_(?:19|20)\d\d)(?:\.md)?`")
HAND_WRITTEN_SKIPS = re.compile(
    r"^```.*?^```|<!-- generated:begin [^>]*-->.*?<!-- generated:end [^>]*-->|<!--.*?-->|``[^\n]*?``", re.S | re.M
)


def check_key_mentions(papers: dict, listed: dict, listed_benchmarks: dict, wiki: Path = WIKI) -> None:
    """A key written in code in hand-written text names a paper of this wiki: one with a page, a review or benchmark
    page, or a listed entry (rules (a) to (c) of the paper link policy). Any other paper is cited by its authors and
    year, so that no key stands for a paper the wiki knows nothing about. Only the body of a page is read; a name that
    only looks like a key (a dataset or code name) is written inside a double-backtick span or a fence."""
    others = {p.stem for folder in ("reviews", "benchmarks") for p in (wiki / folder).glob("*_*.md")}
    known = set(papers) | set(listed) | set(listed_benchmarks) | others
    found = []
    for path in sorted(wiki.rglob("*.md")):
        _, body = split_frontmatter(path.read_text(encoding="utf-8"))
        unknown = dict.fromkeys(k for k in KEY_SPAN.findall(HAND_WRITTEN_SKIPS.sub("", body)) if k not in known)
        found += [f"{path.relative_to(wiki).as_posix()}: {key}" for key in unknown]
    if found:
        raise SystemExit(
            "keys written in code that name no paper of this wiki (no page and no listed entry; cite it by its authors "
            "and year, core/rules/okf-conventions.md rule (a)): " + "; ".join(found)
        )


def check_listed_mentions(listed: dict, wiki: Path = WIKI) -> None:
    """Only listed blocks name a listed benchmark (rule (c) of the paper link policy), so that adding its page never
    needs a change on a page its pull request may not edit. A listed paper may be named by its key anywhere: the build
    links it to the address its entry gives."""
    if not listed:
        return
    names = re.compile(r"`(?:" + "|".join(map(re.escape, listed)) + r")`")
    found = []
    for path in sorted(wiki.rglob("*.md")):
        _, body = split_frontmatter(path.read_text(encoding="utf-8"))
        body = BEGIN.sub(
            lambda m: "" if LISTED_BLOCK.fullmatch(m.group(1)) or m.group(1) in BENCH_BLOCKS else m.group(0), body
        )
        found += [f"{path.name}: {m}" for m in dict.fromkeys(names.findall(body))]
    if found:
        raise SystemExit(
            "listed benchmarks named outside a listed block (core/rules/okf-conventions.md, rule (c)): "
            + "; ".join(found)
        )


# ------------------------------------------------------------------------------ listed benchmarks (nco/rules 4.9)
# Benchmarks and libraries read and checked that have no page here. `content/meta/listed-benchmarks.yaml` holds them;
# the blocks `libraries` (on benchmarks/libraries.md) and `listed-benchmarks` (on the benchmark index) name them.
LISTED_BENCHMARKS = ROOT / "content" / "meta" / "listed-benchmarks.yaml"
LISTED_BENCH_FIELDS = ("key", "title", "year", "source", "contrib", "environments", "stated_in", "read", "checked")
LISTED_CONTRIB = ("library", "dataset", "results")
BENCH_BLOCKS = {"libraries": "libraries", "listed-benchmarks": "index"}  # block -> the page stem it belongs on


def page_keys(papers: dict) -> set[str]:
    """The keys that have a page here: a paper, a review or a benchmark."""
    keys = set(papers)
    for folder in ("reviews", "benchmarks"):
        keys |= {p.stem for p in (WIKI / folder).glob("*_*.md")}
    return keys


def check_listed_benchmark(where: str, e, aliases: dict[str, str]) -> None:
    if not isinstance(e, dict) or set(e) | {"checked"} != set(LISTED_BENCH_FIELDS):
        raise SystemExit(f"{where}: each entry has exactly the fields {list(LISTED_BENCH_FIELDS)} (nco/rules 4.9)")
    where = f"{where}: {e['key']}"
    if not LISTED_KEY.fullmatch(str(e["key"])):
        raise SystemExit(f"{where}: not a paper key (<Model>_<Author>_<Year>)")
    if (
        not isinstance(e["title"], str)
        or not e["title"].strip()
        or not isinstance(e["year"], int)
        or isinstance(e["year"], bool)
    ):
        raise SystemExit(f"{where}: `title` is text and `year` a number")
    if not isinstance(e["source"], str) or not LISTED_ADDRESS.fullmatch(e["source"]):
        raise SystemExit(f"{where}: `source` is the https address of the version read")
    contrib = e["contrib"]
    if (
        not isinstance(contrib, list)
        or not contrib
        or not all(isinstance(c, str) for c in contrib)
        or len(set(contrib)) != len(contrib)
        or not set(contrib) <= set(LISTED_CONTRIB)
    ):
        raise SystemExit(f"{where}: `contrib` is a list, none twice, of {list(LISTED_CONTRIB)}")
    try:
        benchmark_environments(LISTED_BENCHMARKS, {"environments": e["environments"]}, aliases)
    except SystemExit as err:
        raise SystemExit(f"{err} (entry {e['key']})") from None
    for field in ("stated_in", "read"):
        text = e[field]
        if not isinstance(text, str) or not text.strip() or "\n" in text.strip():
            raise SystemExit(f"{where}: `{field}` is one line of text")
    check_checked(where, e)


def load_listed_benchmarks(
    papers: dict, path: Path | None = None, paper_entries: Path | None = None
) -> dict[str, dict]:
    """The listed benchmarks that have no page, by key. Every entry is checked; one whose key has a page is left out.

    A key that is also an entry of listed.yaml is refused, whether or not it has a page.
    """
    path, paper_entries = path or LISTED_BENCHMARKS, paper_entries or LISTED
    if not path.exists():
        return {}
    try:
        where = path.relative_to(ROOT).as_posix()
    except ValueError:
        where = path.as_posix()
    entries = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    if not isinstance(entries, list):
        raise SystemExit(f"{where}: a list of entries")
    raw = yaml.safe_load(paper_entries.read_text(encoding="utf-8")) if paper_entries.exists() else None
    paper_keys = {e.get("key") for e in raw or [] if isinstance(e, dict)}
    pages, aliases = page_keys(papers), environment_aliases()
    listed: dict[str, dict] = {}
    seen: set[str] = set()
    for e in entries:
        check_listed_benchmark(where, e, aliases)
        refuse_stand_in(where, e)
        key = e["key"]
        if key in seen:
            raise SystemExit(f"{where}: {key} is listed twice")
        seen.add(key)
        if key in paper_keys:
            raise SystemExit(
                f"{where}: {key} is also an entry of {paper_entries.name}: a paper or a benchmark, not both"
            )
        if key not in pages:
            listed[key] = e
    return listed


def environment_links(names: list[dict], page: Path) -> str:
    """Resolved environments as Markdown links to their problem pages (a name with no page stays plain text)."""
    out = [
        f"[{n['name']}]({posixpath.relpath((ROOT / n['page']).as_posix(), page.parent.as_posix())})"
        if n["page"]
        else n["name"]
        for n in names
    ]
    return ", ".join(out) or "none"


def listed_benchmark_view(name: str, listed: dict, page: Path) -> tuple[str, list[str]]:
    """The inside of the block `libraries` or `listed-benchmarks`. Neither cites a key, so no footnote is added."""
    aliases = environment_aliases()
    if name == "libraries":
        rows = []
        for path in sorted((WIKI / "benchmarks").glob("*_*.md")):
            fm = parse_frontmatter(split_frontmatter(path.read_text(encoding="utf-8"))[0], path)
            if "contrib/library" in (fm.get("tags") or []):
                link = posixpath.relpath(path.as_posix(), page.parent.as_posix())
                envs = benchmark_environments(path, fm, aliases)
                rows.append((path.stem, f"[`{path.stem}`]({link})", environment_links(envs, page)))
        for key, e in listed.items():
            if "library" in e["contrib"]:
                envs = benchmark_environments(LISTED_BENCHMARKS, {"environments": e["environments"]}, aliases)
                rows.append((key, f"[`{key}`]({e['source']}), no page yet", environment_links(envs, page)))
        rows.sort(key=lambda r: r[0].lower())
        lines = ["| Library | Paper | Environments |", "|---|---|---|"]
        lines += [table_row([key.split("_")[0], paper, envs]) for key, paper, envs in rows]
        return "\n".join(lines), []
    lines = ["| Benchmark | Contributes | Environments | Stated in |", "|---|---|---|---|"]
    for key in sorted(listed, key=str.lower):
        e = listed[key]
        envs = benchmark_environments(LISTED_BENCHMARKS, {"environments": e["environments"]}, aliases)
        said = f"{e['stated_in'].rstrip('.')}. Read: {e['read'].rstrip('.')}.".replace("|", "\\|")
        lines.append(
            table_row(
                [f"[`{key}`]({e['source']}), no page yet", ", ".join(e["contrib"]), environment_links(envs, page), said]
            )
        )
    if not listed:
        lines.append(table_row(["none yet", "", "", ""]))
    count = f"{len(listed)} benchmark" + ("s" if len(listed) != 1 else "")
    return "\n".join(lines) + f"\n\nListed from {count}, each read against its source, with no page here.", []


def check_bench_block(where: str, name: str, page: Path) -> None:
    if page.stem != BENCH_BLOCKS[name] or (name == "listed-benchmarks" and page.parent.name != "benchmarks"):
        raise SystemExit(f"{where}: block `{name}` belongs on the page {BENCH_BLOCKS[name]}.md")


# ---------------------------------------------------------------------------------------------- per-paper row views
# A row view renders one table: its header (the first two lines inside the block, kept as written) and one row per
# member paper, in (year, key) order. Text cells come from the paper's frontmatter `rows: {<view>: [[cell, ...], ...]}`;
# derived columns come from the facets. A member without rows, or rows on a non-member, is an error.
SOLVER_PAGES = {entry["role"]: (entry["label"], entry["page"]) for entry in VOCABULARY["solver_pages"]}
PROBLEM_PAGE = {problem: shared["page"] for shared in VOCABULARY["problem_pages"] for problem in shared["problems"]}
DOMAIN_FOLDERS = VOCABULARY["domain_folders"]
GRID = VOCABULARY["decoding_grid"]


def problem_page(tag: str) -> str:
    return PROBLEM_PAGE.get(tag, tag)


def find_problem(page_name: str) -> Path | None:
    for d in DOMAIN_FOLDERS:
        p = WIKI / "problems" / d / f"{page_name}.md"
        if p.exists():
            return p
    return None


def members(view_name: str, papers: dict) -> list[str]:
    def has(fm, path, value):
        return value in facet(fm, path)

    rules = {
        "modular-decomposition": lambda fm: has(fm, ("scope",), "neuro-co"),
        "datasets": lambda fm: has(fm, ("scope",), "neuro-co"),
        "routing-taxonomy": lambda fm: has(fm, ("domains",), "routing"),
        "solver-construct": lambda fm: has(fm, ("solver", "role"), "construct"),
        "training-rl": lambda fm: has(fm, ("training", "paradigm"), "rl"),
        "training-sl": lambda fm: has(fm, ("training", "paradigm"), "supervised"),
        "training-si": lambda fm: has(fm, ("training", "paradigm"), "self-improvement"),
    }
    if view_name.startswith("results-"):
        # results tables list the papers that report on the setup, which may include secondary experiments on a
        # problem the paper does not model (e.g. MatNet on the TSP); coverage is checked in check_results_coverage
        keys = [k for k, fm in papers.items() if view_name in (fm.get("rows") or {})]
        return sorted(keys, key=lambda k: (int(k.rsplit("_", 1)[1]), k))
    if view_name.startswith("component-"):
        # nco/workflows/paper-steps.md, "Depth by family": constructive and background papers
        rule = lambda fm: has(fm, ("solver", "role"), "construct") or has(fm, ("scope",), "background")
    elif view_name.startswith("problem-"):
        page = view_name[len("problem-") :]
        rule = lambda fm: page in {problem_page(p) for p in facet(fm, ("problems",))}
    elif view_name.startswith("domain-"):
        rule = lambda fm: has(fm, ("domains",), view_name[len("domain-") :])
    else:
        rule = rules.get(view_name, lambda _fm: True)  # the remaining views list every processed paper
    keys = [k for k, fm in papers.items() if rule(fm)]
    return sorted(keys, key=lambda k: (int(k.rsplit("_", 1)[1]), k))


MD_LINK = re.compile(r"\]\(([^)\s]+)\)")


def rebase_links(cell: str, from_dir: Path, to_dir: Path) -> str:
    """Rewrite relative Markdown links in `cell` from `from_dir` to `to_dir`. Stored cells keep their links relative
    to the paper page (content/wiki/papers/), so they resolve there too; they are rebased onto the page that renders
    them."""

    def fix(m):
        target = m.group(1)
        if re.match(r"^[a-z]+:|^#", target):
            return m.group(0)
        path, _, anchor = target.partition("#")
        absolute = posixpath.normpath(posixpath.join(from_dir.as_posix(), path))
        return "](" + posixpath.relpath(absolute, to_dir.as_posix()) + ("#" + anchor if anchor else "") + ")"

    return MD_LINK.sub(fix, cell)


def usage_summary(fm: dict) -> str:
    """Total tokens reported in `analysis_usage` (core/workflows/knowledge-integration.md); honest about gaps."""
    entries = fm.get("analysis_usage") or []
    total, counted, missing = 0, 0, 0
    for e in entries:
        n = e.get("total_tokens")
        if n is None and e.get("input_tokens") is not None and e.get("output_tokens") is not None:
            n = e["input_tokens"] + e["output_tokens"]
        if isinstance(n, int):
            total, counted = total + n, counted + 1
        else:
            missing += 1
    if not counted:
        return "not recorded"
    return f"{total:,}" + (f" ({missing} pass{'es' if missing > 1 else ''} not recorded)" if missing else "")


def table_row(cells: list[str]) -> str:
    return "|" + "|".join(f" {c} " if c else " " for c in cells) + "|"


CELL_SEP = re.compile(r"(?<!\\)\|")  # a `|` that splits table cells; a literal one inside a cell is written `\|`


def count_cells(line: str) -> int:
    """Number of cells in a Markdown table row `| a | b |`, counting only unescaped `|`."""
    return len(CELL_SEP.findall(line.strip())) - 1


def derived_cells(view_name: str, key: str, fm: dict, page: Path) -> tuple[list[str], list[str]]:
    """(cells placed before the stored ones, cells placed after them)."""
    mark = lambda ok: "●" if ok else ""
    if view_name == "categories":
        geo, ag = facet(fm, ("geometry",)), facet(fm, ("agents",))
        return [mark(g in geo) for g in ("euclidean", "non-euclidean", "real-routing")] + [
            mark(a in ag) for a in ("single", "multi")
        ], []
    if view_name == "registry":
        return [], [usage_summary(fm)]
    if view_name.startswith("component-"):
        return [", ".join(block_link(b, page) for b in facet(fm, ("components", view_name[len("component-") :])))], []
    if view_name == "datasets":
        return [
            ", ".join(
                f"`{v}`" for v in facet(fm, ("environment", "sampling")) + facet(fm, ("environment", "distribution"))
            )
            or "—"
        ], []
    if view_name == "decoding-grid":
        inf = facet(fm, ("inference",))
        cells = [mark(s in inf) for s in GRID]
        cells[-1] = (cells[-1] + f" [^{key}]").strip()
        return cells, []
    if view_name.startswith("domain-"):
        probs = sorted({problem_page(p) for p in facet(fm, ("problems",))})
        links = []
        for p in probs:
            target = find_problem(p)
            if target is not None:
                links.append(f"[{p}]({posixpath.relpath(target.as_posix(), page.parent.as_posix())})")
        st = []
        for r in facet(fm, ("solver", "role")):
            if r in SOLVER_PAGES:
                target = (WIKI / "methods" / "solver-types" / (SOLVER_PAGES[r][1] + ".md")).as_posix()
                st.append(f"[{SOLVER_PAGES[r][0]}]({posixpath.relpath(target, page.parent.as_posix())})")
        return [", ".join(links), ", ".join(st)], []
    return [], []


FULLY_DERIVED = ("categories-none", "decoding-grid")  # views with no stored cells at all

# Views whose rows are stored by field name, `- fields: {name: text, ...}`, not as a positional list.
# The names are the table's stored columns in order (after the paper link and any derived column); they are fixed
# here, not read from the header text, so a column can be retitled without touching the papers. Every name is
# required ("—" when the paper does not say or it does not apply), unknown names are refused, and the order must
# follow the columns. content/meta/papers.json exports these rows by name for tools.
VIEW_FIELDS = {
    "training-schemes": ("paradigm", "algorithm", "baseline", "notes"),
    "training-rl": ("algorithm", "baseline", "reward", "optimizer", "data", "notes", "source"),
    "training-sl": ("targets", "loss", "optimizer", "data", "notes", "source"),
    "training-si": ("generation", "selection", "loss", "iterations", "notes", "source"),
    "training-environments": ("train", "fleet", "episode", "transition", "reward", "instances"),
}
ROW_KEYS = {"cells", "fields", "suffix", "single", "reproduction", "reported", "variant"}


def row_where(view_name: str, key: str, n: int) -> str:
    return f"{PAPERS.relative_to(ROOT).as_posix()}/{key}.md `rows: {view_name}` row {n}"


# ------------------------------------------------------------------- results rows: `reproduction:`
# Every row of a results-<problem>-<n> view is `{cells: [...], reproduction: {...}}`. `cells` holds every column but
# "Reproduction", which is generated from the entry, so each measured number is written once and tools can read it.
REPRO_STATUS = ("reproduced", "partial", "not-run")
REPRO_WEIGHTS = ("official", "own-trained")
REPRO_RUN_KEYS = {"status", "values", "gaps", "decimals", "weights", "test_set", "decoding", "date", "note"}
REPRO_REQUIRED = {"status", "values", "weights", "test_set", "date"}
REPRO_COLUMN = "Reproduction"
# Results-table columns that label a row rather than hold a reported value (the rest, but Paper, Reproduction and
# Source, are value columns: the keys `values` may use).
LABEL_COLUMNS = {
    "Paper",
    "Method / inference",
    "Method",
    "Setup",
    "Problem (setup)",
    "Train → test",
    REPRO_COLUMN,
    "Source",
    "Variant",
}


def is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def check_reproduction(where: str, rep, key: str, fm: dict) -> None:
    """The header-independent rules of one `reproduction` entry."""
    where = f"{where} `reproduction`"
    if not isinstance(rep, dict) or rep.get("status") not in REPRO_STATUS:
        raise SystemExit(f"{where}: a mapping whose `status` is one of {list(REPRO_STATUS)} (got {rep!r})")
    if rep["status"] == "not-run":
        if set(rep) - {"status", "note"}:
            raise SystemExit(f"{where}: a not-run entry has only `status` and an optional `note` (got {sorted(rep)})")
        return
    missing, unknown = sorted(REPRO_REQUIRED - set(rep)), sorted(set(rep) - REPRO_RUN_KEYS)
    if missing or unknown:
        raise SystemExit(
            f"{where}: "
            + (f"missing {missing}; " if missing else "")
            + (f"unknown keys {unknown}; " if unknown else "")
            + f"allowed: {sorted(REPRO_RUN_KEYS)}"
        )
    values = rep["values"]
    if not isinstance(values, dict) or not values or not all(is_number(v) for v in values.values()):
        raise SystemExit(f"{where}.values: a non-empty mapping from column header to measured number (got {values!r})")
    gaps = rep.get("gaps", {})
    if not isinstance(gaps, dict) or not all(is_number(v) for v in gaps.values()) or set(gaps) - set(values):
        raise SystemExit(f"{where}.gaps: measured gaps in %, keyed by columns that are also in `values` (got {gaps!r})")
    if "decimals" in rep and not (isinstance(rep["decimals"], int) and 0 <= rep["decimals"] <= 6):
        raise SystemExit(f"{where}.decimals: an integer 0-6 (got {rep['decimals']!r})")
    if rep["weights"] not in REPRO_WEIGHTS:
        raise SystemExit(f"{where}.weights: one of {list(REPRO_WEIGHTS)} (got {rep['weights']!r})")
    ts = rep["test_set"]
    ok = (
        isinstance(ts, dict)
        and set(ts) <= {"name", "instances", "of"}
        and str(ts.get("name", "")).strip()
        and isinstance(ts.get("instances"), int)
        and ts["instances"] > 0
        and ("of" not in ts or (isinstance(ts["of"], int) and ts["of"] > ts["instances"]))
    )
    if not ok:
        raise SystemExit(
            f"{where}.test_set: {{name, instances, of?}}: instances run, `of` the full set when only "
            f"part of it was run (got {ts!r})"
        )
    if "of" in ts and rep["status"] == "reproduced":
        raise SystemExit(f"{where}: only {ts['instances']} of {ts['of']} test instances were run; mark it `partial`")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(rep["date"])):
        raise SystemExit(f"{where}.date: YYYY-MM-DD (got {rep['date']!r})")
    if not (ROOT / "content" / "code" / key).is_dir():
        raise SystemExit(f"{where}: a run needs content/code/{key}/, which does not exist")
    if rep["weights"] == "official":
        w = (fm.get("artifacts") or {}).get("weights") or {}
        if w.get("status") not in ("released", "partial") or w.get("loads") not in ("strict", "partial"):
            raise SystemExit(
                f"{where}: official weights were run, but the page's `artifacts.weights` says "
                f"{w or 'nothing'}; it needs status released|partial and loads strict|partial"
            )


def fmt_value(v, decimals) -> str:
    return f"{v:.{decimals}f}" if decimals is not None else f"{v:g}"


# ---------------------------------------------------------------------- results rows: `reported:`
# Every results row also carries `reported:`, the values the paper reports, one entry per value column of the table
# (the columns that are not in LABEL_COLUMNS), from which those cells are generated: each reported number is written
# once, as a number, and tools can compare it with `reproduction` or check a gap. `cells` then holds only the label
# columns and Source.
#   reported:
#     metric: length                      what `value` measures (METRICS); a value entry may override it
#     objective: min                      min (default) or max: the gap is (value/ref - 1) or (1 - value/ref), in %
#     reference: {to: Concorde, source: 'Table 1', values: {'$n=20$': 3.84}}   what a gap is relative to: `to` names
#                                         it (`not-stated` when the paper does not); `values` the reference's own
#                                         numbers when the page states them; `per_instance: true` when the gap is the
#                                         mean of per-instance gaps (not the gap of the mean value), so it is not
#                                         checked against the values. Needed when any entry has a gap.
#     decimals: {value: 2, gap: 2}        digits shown; an entry may override them
#     values:
#       '$n=20$': {value: 3.85, gap: 0.34}
#       '$n=10$': null                    not reported (rendered —)
# An entry has `value` and/or `gap` (a number, or a list of numbers for a cell that reports several, with `labels`
# naming them), and optionally `computed: true` (the wiki derived the gap from the paper's numbers), `note` (context
# shown in parentheses, never this row's own value), `metric` and `decimals`.
METRICS = {
    "length": "",
    "cost": "",
    "prize": "",
    "makespan": "",
    "value": "",
    "approximation-ratio": "",
    "demand": "",
    "share": "",
    "time-s": " s",
    "count": "",
}
REPORTED_KEYS = {"metric", "objective", "reference", "decimals", "values"}
REFERENCE_KEYS = {"to", "source", "values", "per_instance"}
ENTRY_KEYS = {"value", "gap", "labels", "computed", "as_printed", "note", "metric", "decimals"}


def _decimals_ok(d) -> bool:
    return (
        isinstance(d, dict)
        and set(d) <= {"value", "gap"}
        and all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 6 for v in d.values())
    )


def check_reported(where: str, rep) -> None:
    """The header-independent rules of one `reported` entry."""
    where = f"{where} `reported`"
    if not isinstance(rep, dict) or set(rep) - REPORTED_KEYS or "values" not in rep or "metric" not in rep:
        raise SystemExit(
            f"{where}: a mapping with `metric` and `values` (allowed keys: {sorted(REPORTED_KEYS)}; got {rep!r})"
        )
    if rep["metric"] not in METRICS:
        raise SystemExit(f"{where}.metric: one of {list(METRICS)} (got {rep['metric']!r})")
    if rep.get("objective", "min") not in ("min", "max"):
        raise SystemExit(f"{where}.objective: min or max (got {rep['objective']!r})")
    if "decimals" in rep and not _decimals_ok(rep["decimals"]):
        raise SystemExit(f"{where}.decimals: {{value: 0-6, gap: 0-6}} (got {rep['decimals']!r})")
    ref = rep.get("reference")
    if ref is not None:
        ok = (
            isinstance(ref, dict)
            and not set(ref) - REFERENCE_KEYS
            and str(ref.get("to", "")).strip()
            and ref.get("per_instance", True) is True
            and (not isinstance(ref.get("values"), dict) or all(is_number(v) and v > 0 for v in ref["values"].values()))
            and ("values" not in ref or isinstance(ref["values"], dict))
        )
        if not ok:
            raise SystemExit(
                f"{where}.reference: {{to, source?, values?: {{column: number}}}}; `to` names what the "
                f"gaps are relative to, `{NOT_STATED}` when the paper does not say (got {ref!r})"
            )
        unknown = set(ref.get("values") or {}) - set(rep["values"] or {})
        if unknown:
            raise SystemExit(f"{where}.reference.values: {sorted(unknown)} are not keys of `values`")
    values = rep["values"]
    if not isinstance(values, dict) or not values:
        raise SystemExit(f"{where}.values: a mapping from each value column to an entry or null (got {values!r})")
    for col, e in values.items():
        w = f"{where}.values[{col!r}]"
        if e is None:
            continue
        if not isinstance(e, dict) or set(e) - ENTRY_KEYS or not ({"value", "gap"} & set(e)):
            raise SystemExit(
                f"{w}: null, or a mapping with `value` and/or `gap` (allowed keys: {sorted(ENTRY_KEYS)}; got {e!r})"
            )
        lists = [k for k in ("value", "gap") if isinstance(e.get(k), list)]
        for k in ("value", "gap"):
            if k in e:
                xs = e[k] if isinstance(e[k], list) else [e[k]]
                if not xs or not all(is_number(x) for x in xs):
                    raise SystemExit(f"{w}.{k}: a number or a non-empty list of numbers (got {e[k]!r})")
        if lists:
            n = {len(e[k]) for k in lists}
            if len(n) > 1 or (len(lists) == 1 and len({"value", "gap"} & set(e)) == 2):
                raise SystemExit(f"{w}: `value` and `gap` are both numbers or both lists of the same length")
            if "labels" in e and (not isinstance(e["labels"], list) or len(e["labels"]) != n.pop()):
                raise SystemExit(f"{w}.labels: one label per listed number")
        elif "labels" in e:
            raise SystemExit(f"{w}.labels: only with listed numbers")
        if "gap" in e and ref is None:
            raise SystemExit(f"{w}: a gap needs `reference` on the row (what the gap is relative to)")
        if e.get("computed") and "gap" not in e:
            raise SystemExit(f"{w}.computed: only with a gap")
        if e.get("as_printed") and ("gap" not in e or "value" not in e or e.get("computed")):
            raise SystemExit(f"{w}.as_printed: only with a printed value and gap that do not agree with the reference")
        if "metric" in e and e["metric"] not in METRICS:
            raise SystemExit(f"{w}.metric: one of {list(METRICS)} (got {e['metric']!r})")
        if "decimals" in e and not _decimals_ok(e["decimals"]):
            raise SystemExit(f"{w}.decimals: {{value: 0-6, gap: 0-6}} (got {e['decimals']!r})")


def entry_decimals(rep: dict, e: dict) -> tuple[int | None, int | None]:
    d = {**(rep.get("decimals") or {}), **(e.get("decimals") or {})}
    return d.get("value"), d.get("gap")


def reported_text(rep: dict, col: str) -> str:
    """The generated cell of one value column."""
    e = rep["values"][col]
    if e is None:
        return "—"
    dv, dg = entry_decimals(rep, e)
    unit = METRICS[e.get("metric", rep["metric"])]
    listed = isinstance(e.get("value", e.get("gap")), list)
    vs = e.get("value") if listed or "value" not in e else [e["value"]]
    gs = e.get("gap") if listed or "gap" not in e else [e["gap"]]
    n = len(vs if vs is not None else gs)
    items = []
    for i in range(n):
        g = f"{fmt_value(gs[i], dg)}%" if gs is not None else None
        if vs is not None:
            inner = [g] if g else []
            if e.get("computed"):
                inner.append("computed")
            if e.get("as_printed"):
                inner.append("as printed")
            if not listed and e.get("note") and g:
                inner.append(e["note"])
            text = fmt_value(vs[i], dv) + unit + (f" ({', '.join(inner)})" if inner else "")
        else:
            text = g + (" (computed)" if e.get("computed") else "")
        if e.get("labels"):
            text += f" {e['labels'][i]}"
        items.append(text)
    text = ("; " if e.get("labels") else " / ").join(items)
    if e.get("note") and (listed or "gap" not in e or "value" not in e):
        text += f" ({e['note']})"
    return text


def implied_reference(v: float, g: float, dv, dg, objective: str) -> tuple[float, float]:
    """The interval of reference values consistent with a value and its gap, as rounded to the shown digits."""
    hv = 0.5 * 10**-dv if dv is not None else 0.0
    hg = 0.5 * 10**-dg if dg is not None else 0.0
    if objective == "max":  # gap = (1 - v/ref) * 100  ->  ref = v / (1 - g/100)
        return (v - hv) / (1 - (g - hg) / 100), (v + hv) / (1 - (g + hg) / 100)
    return (v - hv) / (1 + (g + hg) / 100), (v + hv) / (1 + (g - hg) / 100)


def _half_unit(x: float) -> float:
    s = repr(float(x))
    return 0.5 * 10 ** -(len(s.split(".")[1]) if "." in s and "e" not in s else 0)


def check_reported_gaps(view: str, key: str, rows: list) -> None:
    """Transcription check: every value with a gap implies a reference value; rows of one paper and table
    that name the same reference, for the same variant, must imply the same one, and it must match `reference.values`
    when stated. An entry marked `as_printed` (the paper's own numbers disagree) is not checked."""
    groups: dict[tuple, list[tuple[int, float, float]]] = {}
    for n, row in enumerate(rows, 1):
        rep = row["reported"]
        ref = rep.get("reference") or {}
        if ref.get("per_instance"):
            continue  # a mean of per-instance gaps is not the gap of the mean value
        for col, e in rep["values"].items():
            if not e or not is_number(e.get("value")) or not is_number(e.get("gap")) or e.get("as_printed"):
                continue
            dv, dg = entry_decimals(rep, e)
            lo, hi = implied_reference(e["value"], e["gap"], dv, dg, rep.get("objective", "min"))
            group = (
                str(ref.get("to")),
                str(ref.get("source", "")),
                rep.get("objective", "min"),
                e.get("metric", rep["metric"]),
                col,
                str(row.get("variant", "")),  # each variant of a variant table has its own reference
            )
            groups.setdefault(group, []).append((n, lo, hi))
            stated = (ref.get("values") or {}).get(col)
            if stated is not None:
                h = _half_unit(stated)
                if stated + h < lo or stated - h > hi:
                    raise SystemExit(
                        f"{row_where(view, key, n)} `reported`.values[{col!r}]: {e['value']} with a "
                        f"{e['gap']}% gap implies a reference in [{lo:.4g}, {hi:.4g}], but "
                        f"`reference.values` says {stated}; one of the three numbers is mistyped"
                    )
    for (to, _src, _obj, _metric, col, _variant), found in groups.items():
        lo, hi = max(f[1] for f in found), min(f[2] for f in found)
        if lo > hi:
            detail = "; ".join(f"row {n}: [{a:.4g}, {b:.4g}]" for n, a, b in found)
            raise SystemExit(
                f"{PAPERS.relative_to(ROOT).as_posix()}/{key}.md `rows: {view}`, column {col!r}: the "
                f"rows' values and gaps imply different {to!r} references ({detail}); a number or a gap "
                "is mistyped, or the rows are relative to different references"
            )


def reported_number(rep: dict, col: str, metric: str):
    """The number the ranking compares in one value column: the gap or the value, the first one of a list."""
    e = rep["values"].get(col)
    x = (e or {}).get("gap" if metric == "gap" else "value")
    return x[0] if isinstance(x, list) else x


def reproduction_text(where: str, rep: dict, header: list[str] | None = None, reported: dict | None = None) -> str:
    """The generated "Reproduction" cell. With the table header, also check `values` against the value columns."""
    if rep["status"] == "not-run":
        return "not run" + (f" ({rep['note']})" if rep.get("note") else "")
    values, gaps, d = rep["values"], rep.get("gaps", {}), rep.get("decimals")
    columns = list(values)
    if header is not None:
        value_cols = [h for h in header if h not in LABEL_COLUMNS]
        unknown = [c for c in values if c not in value_cols]
        if unknown:
            raise SystemExit(
                f"{where} `reproduction`.values: {unknown} are not value columns of the table {value_cols}"
            )
        columns = [c for c in value_cols if c in values]  # column order
        unmeasured = [
            c for c in value_cols if c not in values and str(reported.get(c, "—")).strip() not in ("—", "-", "")
        ]
        if unmeasured and rep["status"] == "reproduced":
            raise SystemExit(
                f"{where} `reproduction`: the paper reports {unmeasured} but they were not run; mark it `partial`"
            )
        complete = not unmeasured
    else:
        complete = True
    label = lambda c: c.replace("$", "")
    if complete:
        text = " / ".join(fmt_value(values[c], d) for c in columns)
    else:
        text = "; ".join(f"{label(c)}: {fmt_value(values[c], d)}" for c in columns)
    ts = rep["test_set"]
    size = f"{ts['instances']:,} of {ts['of']:,} instances" if "of" in ts else f"{ts['instances']:,} instances"
    parts = [
        f"{rep['weights']} weights",
        f"{ts['name']} test set, {size}" if ts["name"] == "official" else f"{ts['name']}, {size}",
    ]
    if rep.get("decoding"):
        parts.append(str(rep["decoding"]))
    if gaps:
        parts.append("measured gaps " + " / ".join(f"{gaps[c]:g}%" for c in columns if c in gaps))
    if rep.get("note"):
        parts.append(str(rep["note"]))
    parts.append(str(rep["date"]))
    return f"{text} ({', '.join(parts)})"


def results_rows(fm: dict) -> dict:
    """The results rows of one paper, for content/meta/papers.json: {view: [{label, single, reproduction}]}."""
    out = {}
    for view, rows in (fm.get("rows") or {}).items():
        if view.startswith("results-"):
            out[view] = [
                {
                    "label": str(r["cells"][0]),
                    **({"variant": r["variant"]} if "variant" in r else {}),
                    "single": bool(r.get("single")),
                    "reported": jsonable(r["reported"]),
                    "reproduction": {k: (str(v) if k == "date" else v) for k, v in r["reproduction"].items()},
                }
                for r in rows
            ]
    return out


def stored_row(view_name: str, key: str, n: int, row) -> tuple[str, list]:
    """(suffix, cells in column order) of row `n` of `rows: <view_name>` on paper `key`."""
    where = row_where(view_name, key, n)
    names = VIEW_FIELDS.get(view_name)
    results = view_name.startswith("results-")
    if not isinstance(row, dict):
        if names:
            raise SystemExit(f"{where}: this view stores rows by name; write `- fields: {{{': …, '.join(names)}: …}}`")
        if results:
            raise SystemExit(
                f"{where}: a results row is `{{cells: [...], reproduction: {{status: …}}}}` "
                "(nco/rules/wiki-structure.md 4.4)"
            )
        return "", row
    unknown = set(row) - ROW_KEYS
    if unknown:
        raise SystemExit(f"{where}: unknown row keys {sorted(unknown)}; allowed: {sorted(ROW_KEYS)}")
    if results != ("reproduction" in row):
        raise SystemExit(
            f"{where}: "
            + (
                "a results row needs `reproduction: {status: …}`"
                if results
                else "`reproduction` is only for results-<problem>-<n> rows"
            )
        )
    if results != ("reported" in row):
        raise SystemExit(
            f"{where}: "
            + (
                "a results row needs `reported: {metric: …, values: {…}}` with the paper's "
                "values (nco/rules/wiki-structure.md 4.4)"
                if results
                else "`reported` is only for results-<problem>-<n> rows"
            )
        )
    if is_variant_view(view_name) != ("variant" in row):
        raise SystemExit(
            f"{where}: "
            + (
                f"a {VARIANT_FAMILY} results row needs `variant: <code>` (nco/rules/wiki-structure.md 4.1)"
                if is_variant_view(view_name)
                else f"`variant` is only for results-{VARIANT_FAMILY}-<n> rows"
            )
        )
    suffix = row.get("suffix", "")
    if not names:
        if "fields" in row or "cells" not in row:
            raise SystemExit(
                f"{where}: this view stores rows as `cells: [...]` (named `fields` are only for "
                f"{', '.join(VIEW_FIELDS)})"
            )
        return suffix, row["cells"]
    fields = row.get("fields")
    if "cells" in row or not isinstance(fields, dict):
        raise SystemExit(f"{where}: this view stores rows by name; write `fields: {{{': …, '.join(names)}: …}}`")
    missing = [f for f in names if f not in fields]
    unknown = [f for f in fields if f not in names]
    if missing or unknown:
        raise SystemExit(
            f"{where}: "
            + (f"missing fields {missing} (write — when not stated); " if missing else "")
            + (f"unknown fields {unknown}; " if unknown else "")
            + f"expected {list(names)}"
        )
    if list(fields) != list(names):
        raise SystemExit(f"{where}: fields out of order {list(fields)}; write them in column order {list(names)}")
    empty = [f for f in names if fields[f] is None or not str(fields[f]).strip()]
    if empty:
        raise SystemExit(f"{where}: empty fields {empty}; write — when the paper does not say or it does not apply")
    return suffix, [fields[f] for f in names]


def named_rows(key: str, fm: dict) -> dict:
    """The rows of the named views of one paper, as {view: [{field: text}]}, for content/meta/papers.json."""
    out = {}
    for view, names in VIEW_FIELDS.items():
        rows = (fm.get("rows") or {}).get(view)
        if rows:
            out[view] = [
                dict(zip(names, (str(c) for c in stored_row(view, key, n, r)[1]), strict=True))
                for n, r in enumerate(rows, 1)
            ]
    return out


def row_view(view_name: str, papers: dict, page: Path, header: list[str]) -> tuple[str, list[str]]:
    keys = members(view_name, papers)
    stored_on = {k for k, fm in papers.items() if view_name in (fm.get("rows") or {})}
    needs_rows = not (view_name in FULLY_DERIVED or view_name.startswith("domain-"))
    if needs_rows:
        extra = stored_on - set(keys)
        missing = [k for k in keys if k not in stored_on]
        if extra or missing:
            raise SystemExit(
                f"{page.relative_to(ROOT)} block `{view_name}`: "
                + (f"rows on non-members {sorted(extra)}; " if extra else "")
                + (f"members without `rows: {{{view_name}: ...}}`: {missing}" if missing else "")
            )
    lines = list(header)
    columns = count_cells(header[0])
    head = [c.strip() for c in CELL_SEP.split(header[0].strip())[1:-1]]
    results = view_name.startswith("results-")
    if results and REPRO_COLUMN not in head:
        raise SystemExit(
            f"{page.relative_to(ROOT)} block `{view_name}`: a results table needs a "
            f"`{REPRO_COLUMN}` column (generated from each row's `reproduction`)"
        )
    variant_table = is_variant_view(view_name)
    if results and variant_table != (VARIANT_COLUMN in head):
        raise SystemExit(
            f"{page.relative_to(ROOT)} block `{view_name}`: "
            + (
                f"a {VARIANT_FAMILY} results table needs a `{VARIANT_COLUMN}` column "
                "(generated from each row's `variant`)"
                if variant_table
                else f"a `{VARIANT_COLUMN}` column is only for results-{VARIANT_FAMILY}-<n> tables"
            )
        )
    order: dict[str, int] = {}  # variant tables list rows by variant, in the order the variants first appear
    body: list[tuple[int, str]] = []
    for k in keys:
        fm = papers[k]
        before, after = derived_cells(view_name, k, fm, page)
        for n, raw in enumerate((fm.get("rows") or {}).get(view_name, [[]]) if needs_rows else [[]], 1):
            suffix, row = stored_row(view_name, k, n, raw) if needs_rows else ("", raw)
            if results:
                where = row_where(view_name, k, n)
                value_cols = [h for h in head[1:] if h not in LABEL_COLUMNS]
                rep = raw["reported"]
                if set(rep["values"]) != set(value_cols):
                    raise SystemExit(
                        f"{where} `reported`.values: one entry (or null) per value column "
                        f"{value_cols}; got {list(rep['values'])}"
                    )
                reported = {c: reported_text(rep, c) for c in value_cols}
                labels = iter(row)
                full = []
                for h in head[1:]:
                    if h == REPRO_COLUMN:
                        full.append(reproduction_text(where, raw["reproduction"], head, reported))
                    elif h == VARIANT_COLUMN:
                        full.append(raw["variant"])
                    elif h in reported:
                        full.append(reported[h])
                    else:
                        full.append(next(labels, None))
                rest = list(labels)
                if None in full or rest:
                    generated = (REPRO_COLUMN, VARIANT_COLUMN)
                    stored_cols = [h for h in head[1:] if h not in generated and h not in reported]
                    raise SystemExit(
                        f"{where}: `cells` holds the {len(stored_cols)} label and Source columns {stored_cols} "
                        f"(the value columns come from `reported`); got {len(row)} cells"
                    )
                row = full
            stored = [rebase_links(str(c), PAPERS, page.parent) for c in row]
            line = table_row(
                [paper_link(k, page) + rebase_links(suffix, PAPERS, page.parent)] + before + stored + after
            )
            if count_cells(line) != columns:
                expected = columns - 1 - len(before) - len(after)
                raise SystemExit(
                    f"{PAPERS.relative_to(ROOT).as_posix()}/{k}.md `rows: {view_name}` row {n}: renders "
                    f"{count_cells(line)} cells but the header of {page.relative_to(ROOT).as_posix()} has {columns}; "
                    f"store {expected} cells (got {len(stored)}). Quote a YAML cell that contains a comma, and write "
                    f"a literal `|` inside a cell as `\\|` (in math, `\\lvert`/`\\rvert`)."
                )
            rank = order.setdefault(variant_key(raw["variant"]), len(order)) if variant_table else 0
            body.append((rank, line))
    lines += [line for _, line in sorted(body, key=lambda item: item[0])]  # stable: paper and row order kept
    return "\n".join(lines), keys


def columns_view(name: str, papers: dict, page: Path) -> tuple[str, list[str]]:
    """The named columns of a role or a block, one row per paper with a page that has it (4.11)."""
    columns = columns_module()
    owner, mine = columns.owned(name, columns.load_columns(COMPONENT_ROLES))
    home = columns.block_page(owner, WIKI)
    if page != home:
        raise SystemExit(f"{page.name}: block `{name}` belongs on the page {home.relative_to(WIKI).as_posix()}")
    keys = sorted(
        (k for k, fm in papers.items() if columns.fills(fm, owner)), key=lambda k: (int(k.rsplit("_", 1)[1]), k)
    )
    lines = [table_row(["Paper", *(f"`{n}`" for n in mine)]), "|---" * (len(mine) + 1) + "|"]
    for key in keys:
        fm = papers[key]
        cells = fm.get("columns") or {}
        # no footnote and no `sources` entry: they would stay on the page after the paper leaves it
        first = paper_link(key, page)
        if model := fm.get("columns_model"):
            first += f" (cells describe {model})"
        # only the stored text is rebased: `first` is already written for this page
        stored = (rebase_links(columns.cell_text(cells.get(n)), PAPERS, page.parent) for n in mine)
        lines.append(table_row([first, *(CELL_SEP.sub(r"\\|", c) for c in stored)]))
    if not keys:
        lines.append(table_row(["no paper with a page yet", *[""] * len(mine)]))
    return "\n".join(lines) + "\n\n" + "\n".join(columns.legend(mine)), []


def check_column_blocks(wiki: Path = WIKI) -> None:
    """Every role and block with columns shows them: without its block a filled cell would be seen nowhere."""
    columns = columns_module()
    missing = set()
    for column in columns.load_columns(COMPONENT_ROLES).values():
        name, page = columns.block_name(column["belongs_to"]), columns.block_page(column["belongs_to"], wiki)
        if not page.is_file() or f"<!-- generated:begin {name} -->" not in page.read_text(encoding="utf-8"):
            missing.add(f"{page.name}: no `{name}` block")
    if missing:
        raise SystemExit("; ".join(sorted(missing)) + " (nco/rules/wiki-structure.md 4.11)")


# the block of a shared page that says when its hand-written text was last checked (4.10)
TEXT_CHECK = "text-check"


def text_check_view(fm: dict, keys: list[str], papers: dict, listed: dict, page: Path) -> str:
    """When the page's hand-written text was last checked, and which papers of its blocks were added or changed since:
    a paper page counts by the later of its `generated.at` and `columns_generated.at` (a changed cell does not move the
    former), a listed entry by its `checked.at`. Read from front matter only, so the same tree gives the same line."""
    events = fm.get("verified") or []
    events = [events] if isinstance(events, dict) else events
    generated = (fm.get("generated") or {}).get("at")
    current = [
        e
        for e in events
        if isinstance(e, dict)
        and e.get("by")
        and e.get("at")
        and (generated is None or to_instant(e["at"]) >= to_instant(generated))
    ]
    if not current:
        return "Text changed since its last check." if events else "Text not checked yet."
    last = max(current, key=lambda e: to_instant(e["at"]))
    when = to_instant(last["at"])
    who = "a person" if str(last["by"]).startswith("human:") else "an AI agent"
    line = f"Text last checked {when.astimezone(datetime.UTC).date().isoformat()} by {who}."
    since = []
    for key in sorted(dict.fromkeys(keys)):
        if key in papers:
            stamps = [(papers[key].get(f) or {}).get("at") for f in ("generated", "columns_generated")]
        else:
            stamps = [(listed.get(key, {}).get("checked") or {}).get("at")]
        if any(at is not None and to_instant(at) > when for at in stamps):
            since.append(paper_link(key, page) if key in papers else f"[`{key}`]({listed[key]['source']})")
    return line + (f" Papers added or changed since: {', '.join(since)}." if since else "")


def render_blocks(
    path: Path, text: str, papers: dict, listed: dict | None = None, listed_benchmarks: dict | None = None
) -> str:
    listed = listed or {}
    cited: list[str] = []

    def replace(m):
        name, content = m.group(1), m.group(2)
        if name == TEXT_CHECK:
            return m.group(0)  # filled last: it needs the keys of the other blocks
        if name in BENCH_BLOCKS:
            check_bench_block(path.name, name, path)
            markdown, keys = listed_benchmark_view(name, listed_benchmarks or {}, path)
        elif LISTED_BLOCK.fullmatch(name):
            check_listed_block(path.name, name, path)
            markdown, keys = listed_view(name, papers, listed, path)
        elif name.startswith("columns-"):
            markdown, keys = columns_view(name, papers, path)
        elif name.startswith("setups-"):
            markdown, keys = setups_view(name, papers, path)
        elif name in VIEWS:
            markdown, keys = VIEWS[name](papers, path)
        elif name == f"problem-{path.stem}" and path.is_relative_to(WIKI / "problems"):
            markdown, keys = row_view(name, papers, path, PROBLEM_HEADER)
        else:
            header = content.split("\n")[:2]
            if len(header) < 2 or not header[1].startswith("|---"):
                raise SystemExit(f"{path.relative_to(ROOT)}: block `{name}` must start with a table header")
            markdown, keys = row_view(name, papers, path, header)
        cited.extend(keys)
        return f"<!-- generated:begin {name} -->\n{markdown.rstrip()}\n<!-- generated:end {name} -->"

    if any(LISTED_BLOCK.fullmatch(m.group(1)) for m in BEGIN.finditer(text)):
        text = drop_listed_sources(text)
    new = BEGIN.sub(replace, text)
    if any(m.group(1) == TEXT_CHECK for m in BEGIN.finditer(new)):
        fm = yaml.safe_load(split_frontmatter(new)[0]) or {}
        line = text_check_view(fm, cited, papers, listed, path)
        block = f"<!-- generated:begin {TEXT_CHECK} -->\n{line}\n<!-- generated:end {TEXT_CHECK} -->"
        new = BEGIN.sub(lambda m: block if m.group(1) == TEXT_CHECK else m.group(0), new)
    if not cited:
        return new
    keys = list(dict.fromkeys(cited))
    return ensure_footnotes(ensure_sources(new, path, keys, papers, listed), path, keys)


# ------------------------------------------------------------------------------------------------------------ main
# ----------------------------------------------------------------------------- machine-readable registry
# (content/meta/)
REGISTRY = ROOT / "content" / "meta" / "papers.json"
BACKLOG = ROOT / "content" / "meta" / "backlog.md"
ID_PATTERNS = [
    ("arxiv", re.compile(r"arxiv\.org/(?:abs|pdf)/(\d{4}\.\d{4,5})")),
    ("doi", re.compile(r"doi\.org/(10\.[^\s)]+)")),
    ("openreview", re.compile(r"openreview\.net/(?:forum|pdf)\?id=([\w-]+)")),
]


def external_ids(fm: dict) -> dict:
    ids: dict[str, list[str]] = {}
    for src in fm.get("sources") or []:
        for name, pat in ID_PATTERNS:
            m = pat.search(str(src.get("resource", "")))
            if m and m.group(1) not in ids.setdefault(name, []):
                ids[name].append(m.group(1))
    return {k: v for k, v in ids.items() if v}


def backlog_rows() -> list[dict]:
    rows = []
    for line in BACKLOG.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"^\|\s*`([^`]+)`\s*\|", line)
        if not m:
            continue
        cells = [c.strip() for c in line.strip()[1:-1].split("|")]
        note = cells[2] if len(cells) > 2 else ""
        rows.append(
            {
                "key": m.group(1),
                "title": cells[1] if len(cells) > 1 else "",
                "status": cells[3] if len(cells) > 3 and cells[3] else "backlog",
                "scope": "background" if note.startswith("background") else "neuro-co",
                "where": "content/meta/backlog.md",
            }
        )
    return rows


def keys_listing(registry: list[dict], listed: dict, backlog: list[dict]) -> list[str]:
    """One line per paper the wiki knows: `key`, status, and the arXiv, DOI and OpenReview ids of its source. Nothing
    else about a paper (a listing to look keys up in; `papers.json` holds each processed paper's rows and results).
    `registry` is the `papers` list of `papers.json` (processed papers, reviews and benchmarks, listed benchmarks); a
    key that is also listed or in the backlog shows its most advanced status: processed, listed, backlog."""
    found: dict[str, tuple[str, dict]] = {r["key"]: ("backlog", {}) for r in backlog}
    found |= {k: ("listed", external_ids({"sources": [{"resource": e["source"]}]})) for k, e in listed.items()}
    found |= {  # the registry also holds the backlog rows, which have no ids and are given by `backlog`
        e["key"]: (e["status"], e.get("ids") or {}) for e in registry if e.get("where") != "content/meta/backlog.md"
    }
    lines = []
    for key in sorted(found, key=lambda k: (k.rsplit("_", 1)[-1], k)):
        status, ids = found[key]
        shown = " ".join(f"{name}:{i}" for name, values in ids.items() for i in values)
        lines.append("\t".join([key, status, shown]).rstrip("\t"))
    return lines


def artifacts_json(fm: dict) -> dict | None:
    """The page's `artifacts`, with dates as strings, for content/meta/papers.json."""
    art = fm.get("artifacts")
    if art is None:
        return None
    code = art["official_code"]
    if isinstance(code, dict):
        code = {k: str(v) for k, v in code.items()}
    return {"official_code": code, "weights": dict(art["weights"]), "validation_data": art["validation_data"]}


ENVIRONMENT_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")  # a listed name or alias
PROBLEM_NAMES = VOCABULARY.get("problem_names")  # problems with no page yet
PROBLEM_ALIASES = VOCABULARY.get("problem_aliases")  # other spellings of problems that have a page


def not_problems() -> tuple[str, ...]:
    """Names of files of the problem folders: no tag, listed name or alias."""
    return ("index", "taxonomy", *PROBLEM_PAGE.values())


def listed(value: object, kind: type, what: str) -> object:
    """A value of the two lists of names, of the expected YAML type; empty or absent is an empty one."""
    if value is None:
        return kind()
    if not isinstance(value, kind) or (kind is dict and not all(isinstance(k, str) for k in value)):
        shape = "a mapping with text keys" if kind is dict else "a list"
        raise SystemExit(f"nco/vocabulary.yaml: {what} must be {shape}; it is {value!r}")
    return value


def tag_page(tag: str) -> Path | None:
    """The page of a problem tag, written exactly. None for anything else, a page's own file name included."""
    if tag != tag.lower() or tag in not_problems():
        return None
    return find_problem(problem_page(tag)) if ENVIRONMENT_NAME.fullmatch(tag) else None


def environment_aliases() -> dict[str, str]:
    """Every listed spelling and the name it stands for, from `problem_names` and `problem_aliases` of the vocabulary.

    Refused: a listed name whose problem has a page by now, an alias of a problem with no page under that tag, a
    spelling that is a tag or a variant code, and a spelling claimed twice, which would merge two problems.
    """
    where = "nco/vocabulary.yaml"
    claims = []
    for name, entry in listed(PROBLEM_NAMES, dict, "problem_names").items():
        if tag_page(name):
            raise SystemExit(
                f"{where}: problem_names `{name}` has a problem page now: remove the entry, and move its aliases to "
                f"problem_aliases under `{name}`"
            )
        known = isinstance(entry, dict) and set(entry) <= {"name", "aliases"}
        if not known or not isinstance(entry.get("name"), str) or not entry["name"].strip():
            raise SystemExit(
                f"{where}: problem_names `{name}` needs a `name:` saying which problem it is, and may have `aliases:`; "
                f"it is {entry!r}"
            )
        aliases = listed(entry.get("aliases"), list, f"the aliases of `{name}`")
        claims += [(s, name) for s in [name, *aliases]]
    for tag, spellings in listed(PROBLEM_ALIASES, dict, "problem_aliases").items():
        if not tag_page(tag):
            raise SystemExit(f"{where}: problem_aliases `{tag}` is not the tag of a problem page")
        claims += [(s, tag) for s in listed(spellings, list, f"problem_aliases `{tag}`")]
    out: dict[str, str] = {}
    for spelling, name in claims:
        if not isinstance(spelling, str) or not ENVIRONMENT_NAME.fullmatch(spelling):
            raise SystemExit(f"{where}: `{spelling}` must be lowercase letters, digits and inner hyphens")
        if tag_page(spelling) or spelling in not_problems() or VARIANT_CODE.fullmatch(spelling.upper()):
            raise SystemExit(
                f"{where}: `{spelling}`, listed for `{name}`, is a problem tag, a variant code or the name of a page, "
                "so it cannot be listed; if its problem page is new, remove the spelling"
            )
        if spelling in out:
            raise SystemExit(f"{where}: `{spelling}` is listed twice, for `{out[spelling]}` and `{name}`")
        out[spelling] = name
    return out


def environment_page(name: str) -> Path | None:
    """The problem page a canonical name links to: a variant's own page, else the family's; else the tag's page."""
    if VARIANT_CODE.fullmatch(name):
        if not has_attributes(name):  # the base problem, written VRP or CVRP, or asymmetry alone
            return find_problem("cvrp")
        return find_problem(variant_page(name)) or find_problem(VARIANT_FAMILY)
    return tag_page(name)


def benchmark_environments(path: Path, fm: dict, aliases: dict[str, str]) -> list[dict]:
    """The problems a benchmark page says the benchmark provides environments for (nco/rules/wiki-structure.md 3).

    The key is required, `[]` when the source names none. A name is a variant code, a problem tag, or a spelling listed
    in the vocabulary; anything else is refused, so that one problem is not written two ways. A listed name with no
    page links by itself once the page exists.
    """
    where = path.relative_to(ROOT).as_posix()
    if any(k != "environments" and str(k).lower() in ("environment", "environments") for k in fm):
        raise SystemExit(f"{where}: write the key as `environments` (nco/rules/wiki-structure.md 3)")
    if "environments" not in fm:
        raise SystemExit(
            f"{where}: a benchmark page has `environments`, `[]` if its source names none "
            "(nco/rules/wiki-structure.md 3)"
        )
    names = fm["environments"]
    if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
        raise SystemExit(
            f"{where}: `environments` must be a list of problem names, `[]` if there are none; it is {names!r}"
        )
    out, seen = [], set()
    for written in names:
        name = written if VARIANT_CODE.fullmatch(written) or tag_page(written) else aliases.get(written)
        if name is None:
            raise SystemExit(
                f"{where}: `environments` names `{written}`, which is not a problem tag, a VRP variant code (in "
                "capitals) or a spelling listed in nco/vocabulary.yaml. List it there: in problem_names if it is a new "
                "problem, else as an alias of the name it already has"
            )
        identity = variant_key(name.upper()) if VARIANT_CODE.fullmatch(name.upper()) else name
        if identity in seen:
            raise SystemExit(f"{where}: `environments` lists one problem twice: {names}")
        seen.add(identity)
        page = environment_page(name)
        out.append({"name": name, "page": page.relative_to(ROOT).as_posix() if page else None})
    return out


def registry_json(papers: dict, listed_benchmarks: dict | None = None) -> str:
    """content/meta/papers.json: every paper the repository knows, processed or not, with the ids to look it up by."""
    if listed_benchmarks is None:
        listed_benchmarks = load_listed_benchmarks(papers)
    entries = []
    for key, fm in papers.items():
        f = fm["facets"]
        code = ROOT / "content" / "code" / key
        entries.append(
            {
                "key": key,
                "title": fm.get("title", ""),
                "status": "processed",
                "where": f"content/wiki/papers/{key}.md",
                "scope": f.get("scope"),
                "domains": facet(fm, ("domains",)),
                "problems": facet(fm, ("problems",)),
                **({"variants": facet(fm, ("variants",))} if facet(fm, ("variants",)) else {}),
                "solver_role": facet(fm, ("solver", "role")),
                "learner": facet(fm, ("solver", "learner")),
                "code": f"content/code/{key}/" if code.is_dir() else None,
                "ids": external_ids(fm),
                "page_status": fm.get("status"),
                **page_trust(key, fm),
                "analysis_tokens": usage_summary(fm),
                "artifacts": artifacts_json(fm),
                "rows": named_rows(key, fm),
                "box_text": box_tags((PAPERS / f"{key}.md").read_text(encoding="utf-8"), box_codes())[0],
                "training_summary": jsonable(fm.get("training_summary")),
                "environment_summary": jsonable(fm.get("environment_summary")),
                "results": results_rows(fm),
            }
        )
    for path in sorted((WIKI / "reviews").glob("*_*.md")):
        fm = parse_frontmatter(split_frontmatter(path.read_text(encoding="utf-8"))[0], path)
        entries.append(
            {
                "key": path.stem,
                "title": fm.get("title", ""),
                "status": "processed-review",
                "where": f"content/wiki/reviews/{path.name}",
                "ids": external_ids(fm),
            }
        )
    aliases = environment_aliases()
    for path in sorted((WIKI / "benchmarks").glob("*_*.md")):
        fm = parse_frontmatter(split_frontmatter(path.read_text(encoding="utf-8"))[0], path)
        environments = benchmark_environments(path, fm, aliases)
        entries.append(
            {
                "key": path.stem,
                "title": fm.get("title", ""),
                "status": "processed-benchmark",
                "where": f"content/wiki/benchmarks/{path.name}",
                "ids": external_ids(fm),
                **({"environments": environments} if environments else {}),
            }
        )
    for key, e in listed_benchmarks.items():
        environments = benchmark_environments(LISTED_BENCHMARKS, {"environments": e["environments"]}, aliases)
        entries.append(
            {
                "key": key,
                "title": e["title"],
                "status": "listed-benchmark",
                "where": "content/meta/listed-benchmarks.yaml",
                "contrib": list(e["contrib"]),
                "ids": external_ids({"sources": [{"resource": e["source"]}]}),
                **({"environments": environments} if environments else {}),
            }
        )
    known = {e["key"] for e in entries}
    entries += [r for r in backlog_rows() if r["key"] not in known]
    entries.sort(key=lambda e: e["key"].lower())
    counts: dict[str, int] = {}
    for e in entries:
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    doc = {
        "_about": "Generated by tools/build_views.py from content/wiki/papers/, "
        "content/wiki/reviews/, content/wiki/benchmarks/, content/meta/listed-benchmarks.yaml and "
        "content/meta/backlog.md; "
        "do not edit. Look a paper up by key or by arXiv / DOI / OpenReview id.",
        "counts": dict(sorted(counts.items())),
        "papers": entries,
    }
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n"


def todo(key: str, papers: dict) -> int:
    """List what a paper still needs: the `rows:` of every row view it belongs to, and a results row per problem."""
    if key not in papers:
        print(
            f"{key}: no content/wiki/papers/{key}.md with `facets:` yet; write the page first "
            "(core/workflows/knowledge-integration.md)"
        )
        return 1
    have = set(papers[key].get("rows") or {})
    need = []
    for path in sorted(WIKI.rglob("*.md")):
        for m in BEGIN.finditer(path.read_text(encoding="utf-8")):
            name = m.group(1)
            if (
                name in VIEWS
                or name in BENCH_BLOCKS
                or name == TEXT_CHECK
                or LISTED_BLOCK.fullmatch(name)
                or name.startswith(("domain-", "results-", "setups-", "columns-"))
                or name in FULLY_DERIVED
            ):
                continue  # written by the build, with no stored rows
            if key in members(name, papers) and name not in have:
                need.append(f"rows: {name}  ->  {path.relative_to(ROOT).as_posix()}")
    for p in sorted({problem_page(t) for t in facet(papers[key], ("problems",))}):
        if not any(v.startswith(f"results-{p}-") for v in have):
            need.append(
                f"rows: results-{p}-<n>  ->  results table <n> of {p}.md, with its `results_setups` entry "
                "(copy the definition of a setup another paper has, or add one)"
            )
    print("\n".join(need) if need else f"{key}: every row view it belongs to has its rows")
    return 0 if not need else 2


def check_results_coverage(papers: dict) -> None:
    """Every paper studying a problem has at least one row in that problem page's results blocks."""
    for d in DOMAIN_FOLDERS:
        for page in sorted((WIKI / "problems" / d).glob("*.md")):
            if page.stem in ("index", "taxonomy"):
                continue
            prefix = f"results-{page.stem}-"
            reported = {k for k, fm in papers.items() if any(v.startswith(prefix) for v in (fm.get("rows") or {}))}
            missing = sorted(set(members(f"problem-{page.stem}", papers)) - reported)
            if missing:
                raise SystemExit(
                    f"{page.relative_to(ROOT)}: no `rows: {prefix}<n>` for {missing} "
                    "(add the paper's reported results to a setup table)"
                )


LOG = WIKI / "log.md"
FROM_PAPERS = WIKI / "ideas" / "from-papers.md"
FROM_AGENTS = WIKI / "ideas" / "from-agents.md"


def write_if_changed(path: Path, text: str) -> bool:
    """Replace the content of `path` with `text` when they differ, and say whether it did."""
    data = text.encode("utf-8")
    if path.read_bytes() == data:
        return False
    path.write_bytes(data)
    return True


def frontmatter_end(lines: list[str]) -> int:
    """Line number of the `---` closing the frontmatter, or -1 without a complete frontmatter."""
    if len(lines) < 2 or lines[0] != "---":
        return -1
    return next((i for i in range(1, len(lines)) if lines[i] == "---"), -1)


def other_pages() -> dict[str, Path]:
    """{key: page} of the processed pages that are not method papers: reviews and benchmarks."""
    folders = (WIKI / "reviews", WIKI / "benchmarks")
    return {path.stem: path for folder in folders for path in sorted(folder.glob("*_*.md"))}


def source_lines(pages: dict[str, tuple[str, str]]) -> list[str]:
    """The `sources:` block for {key: (resource, title)}, in key order."""
    out = ["sources:"]
    for key, (resource, title) in sorted(pages.items()):
        out += [f"  - id: {key}", f"    resource: {resource}", f"    title: {json.dumps(title, ensure_ascii=False)}"]
    return out


def set_sources(text: str, papers: dict) -> str:
    """Rewrite an idea table's `sources:`: every paper, and each review or benchmark that the body links."""
    lines = text.split("\n")
    end = frontmatter_end(lines)
    if end < 0:
        raise SystemExit("an idea table needs a frontmatter to hold its `sources`")
    body = "\n".join(lines[end:])
    pages = {key: (f"../papers/{key}.md", str(fm.get("title", ""))) for key, fm in papers.items()}
    for key, path in other_pages().items():
        relative = path.relative_to(WIKI).as_posix()
        if f"](../{relative}" in body:
            fm_text, _ = split_frontmatter(path.read_text(encoding="utf-8"))
            pages[key] = (f"../{relative}", str(parse_frontmatter(fm_text, path).get("title", "")))
    head = lines[1:end]
    start = next((i for i, line in enumerate(head) if line.startswith("sources:")), None)
    if start is not None:
        stop = start + 1
        while stop < len(head) and (not head[stop].strip() or head[stop][0].isspace()):
            stop += 1
        del head[start:stop]
    at = next((i for i, line in enumerate(head) if line.startswith("generated:")), len(head))
    head[at:at] = source_lines(pages)
    out = "\n".join([lines[0], *head, *lines[end:]])
    return out if out.endswith("\n") else out + "\n"


def set_frontmatter_value(text: str, key: str, value: str) -> str:
    """Set one top-level `key: value` line of a page's frontmatter, adding it if it is missing."""
    lines = text.split("\n")
    end = frontmatter_end(lines)
    if end < 0:
        raise SystemExit(f"cannot set `{key}`: the page has no frontmatter")
    head = range(1, end)
    at = next((i for i in head if lines[i].startswith(f"{key}:")), None)
    if at is None:
        at = next((i for i in head if lines[i].startswith("generated:")), end)
        lines.insert(at, f"{key}: {value}")
    else:
        lines[at] = f"{key}: {value}"
    out = "\n".join(lines)
    return out if out.endswith("\n") else out + "\n"


def rebase_markdown_links(text: str, source: Path, target: Path) -> str:
    def replace(match: re.Match[str]) -> str:
        url = match.group(1)
        path = url.split("#", 1)[0]
        if not path or path.startswith(("http://", "https://", "mailto:", "/")):
            return match.group(0)
        resolved = (source.parent / path).resolve()
        if not resolved.exists():
            return match.group(0)
        relative = posixpath.relpath(resolved.as_posix(), target.parent.resolve().as_posix())
        return "](" + relative + url[len(path) :] + ")"

    return re.sub(r"\]\(([^)\s]+)\)", replace, text)


def listed_file_sources() -> dict[str, str]:
    """The source of every entry of the listed file, also of a paper that has a page since: its old links give way."""
    entries = yaml.safe_load(LISTED.read_text(encoding="utf-8")) if LISTED.exists() else None
    return {
        str(e["key"]): str(e["source"]) for e in entries or [] if isinstance(e, dict) and "key" in e and "source" in e
    }


def link_keys(
    papers: dict, listed: dict | None = None, write: bool = True, old_sources: dict[str, str] | None = None
) -> list[Path]:
    """Set the link of every key written in code (rules (b) and (c) of the paper link policy). A processed paper, review
    or benchmark links its page; a listed paper links the address its entry gives. A key already written as a link
    (`[`KEY`](...)`) gets the right target again when it pointed at the page of that key, at an arXiv or DOI address,
    or, for a listed key, at any web address, or at the address its entry gave (`old_sources`), so a changed address, or
    a paper that now has a page, changes it everywhere; an anchor on a page is kept. A page's body does not link
    itself; its frontmatter does, because what the assembly copies from there lands on shared pages, which must carry
    the link. Left alone: fenced code, comments, generated blocks (the build writes those), double-backtick spans,
    images, links to anything else (code, another page, a repository), and the text of any other link. With
    `write=False` nothing is written."""
    pages = {key: PAPERS / f"{key}.md" for key in papers} | other_pages()
    listed = {k: e for k, e in (listed or {}).items() if k not in pages}
    names = sorted(set(pages) | set(listed), key=len, reverse=True)
    if not names:
        return []
    keys = "|".join(map(re.escape, names))
    # `KEY` or `<folder>/KEY.md`; a bare `KEY.md` is the name of some other file, as check 10 of the wiki reads it
    mention = re.compile(
        r"(?P<skip>^```.*?^```|<!-- generated:begin [^>]*-->.*?<!-- generated:end [^>]*-->|<!--.*?-->|``[^\n]*?``)"
        rf"|(?P<old>(?<!!)\[`(?P<oldkey>{keys})`\]\((?P<target>[^()\s]+)\))"
        r"|(?P<link>\[[^\[\]\n]*\]\([^()\n]*\))"
        rf"|(?<!\[)`(?:(?:papers|reviews|benchmarks)/(?P<path>{keys})(?:\.md)?|(?P<key>{keys}))`(?!\])",
        re.S | re.M,
    )
    changed = []
    for page in sorted(WIKI.rglob("*.md")):
        text = page.read_text(encoding="utf-8")
        head = re.match(r"---\n(.*?\n)?---\n", text, re.S)
        fm_text, body = (head.group(1) or "", text[head.end() :]) if head else ("", text)

        def where(key: str, page: Path) -> str:
            if key in pages:
                return posixpath.relpath(pages[key].resolve().as_posix(), page.parent.resolve().as_posix())
            return listed[key]["source"]

        def link(m: re.Match[str], own: str, page: Path = page) -> str:
            if m.group("skip") or m.group("link"):
                return m.group(0)
            if m.group("old"):
                key = m.group("oldkey")
                path, _, fragment = m.group("target").partition("#")
                to = where(key, page)
                web = path.startswith("https://")
                shape = rf"(?:^|/)(?:papers|reviews|benchmarks)/{re.escape(key)}\.md$|^{re.escape(key)}\.md$"
                page_of_key = "://" not in path and re.search(shape, path)
                source_of_key = web and (
                    key in listed
                    or path == (old_sources or {}).get(key)
                    or re.match(r"https://(?:arxiv\.org|(?:dx\.)?doi\.org)/", path)
                )
                if key == own or path == to or not (page_of_key or source_of_key):
                    return m.group(0)
                anchor = "#" + fragment if fragment and page_of_key and not to.startswith("https://") else ""
                return f"[`{key}`]({to}{anchor})"
            key = m.group("path") or m.group("key")
            if key is None or key == own:
                return m.group(0)
            return f"[`{key}`]({where(key, page)})"

        updated = mention.sub(lambda m, own=page.stem: link(m, own), body)
        if head:
            updated = "---\n" + mention.sub(lambda m: link(m, ""), fm_text) + "---\n" + updated
        if updated != text:
            if write:
                page.write_text(updated, encoding="utf-8")
            changed.append(page)
    return changed


def assemble_backlog(papers: dict) -> str:
    """The backlog without the rows of the papers that now have a page."""
    text = BACKLOG.read_bytes().decode("utf-8")
    kept = []
    for line in re.findall(r"[^\n]*\n|[^\n]+$", text):
        row = re.match(r"\|\s*`([^`]+)`\s*\|", line)
        if not (row and row.group(1) in papers):
            kept.append(line)
    return "".join(kept)


def assemble_log(papers: dict) -> str:
    """The log with the `changelog` entries of the paper pages that it does not hold yet."""
    text = LOG.read_text(encoding="utf-8")
    first = re.search(r"^## ", text, re.M)
    old = text[first.start() :] if first else ""
    sections: dict[str, list[str]] = {}
    for block in re.split(r"^## ", old, flags=re.M)[1:]:
        heading, _, rest = block.partition("\n")
        sections.setdefault(heading.strip(), []).append(rest.strip("\n"))
    new: dict[str, list[tuple[str, str, str]]] = {}
    for key, fm in papers.items():
        for entry in fm.get("changelog") or []:
            summary = rebase_markdown_links(str(entry["summary"]).strip(), PAPERS / f"{key}.md", LOG)
            if summary not in old:
                at = str(entry["at"])
                new.setdefault(at[:10], []).append((at, key, f"- {summary} Agent: {entry['by']}."))
    out = ["# Log", ""]
    for date in sorted(set(sections) | set(new), reverse=True):
        bullets = [bullet for _, _, bullet in sorted(new.get(date, ()), reverse=True)]
        existing = [part for part in sections.get(date, []) if part]
        out += [f"## {date}", "", *bullets, *existing, ""]
    return "\n".join(out).rstrip("\n") + "\n"


def idea_rows(text: str, prefix: str) -> dict[str, list[str]]:
    """The cells of each table row whose id is `prefix` and a number, by id."""
    rows = {}
    for line in text.split("\n"):
        if m := re.match(rf"\|\s*({re.escape(prefix)}\d+)\s*\|", line):
            inner = line.strip()[1:].removesuffix("|")
            rows[m.group(1)] = [cell.strip() for cell in re.split(r"(?<!\\)\|", inner)]
    return rows


def replace_idea_rows(text: str, prefix: str, rows: dict[str, list[str]]) -> str:
    """Write the rows of one prefix, in number order, where the idea table has them."""
    lines = text.split("\n")
    row = re.compile(rf"\|\s*{re.escape(prefix)}\d+\s*\|")
    at = [i for i, line in enumerate(lines) if row.match(line)]
    rendered = [f"| {' | '.join(rows[i])} |" for i in sorted(rows, key=lambda i: int(i[len(prefix) :]))]
    if at:
        lines[at[0] : at[-1] + 1] = rendered
    else:
        header = next((i for i, line in enumerate(lines) if line.startswith("| ID | Idea")), None)
        if header is None:
            raise SystemExit(f"no idea table (a header row `| ID | Idea ...`) to take the {prefix} rows")
        lines[header + 2 : header + 2] = rendered
    out = "\n".join(lines)
    return out if out.endswith("\n") else out + "\n"


# Several paper pages may carry a copy of the same idea row, each taken from `main` when that paper was processed.
# Overwriting in key order would let an older copy win over a newer one. The newest copy wins instead, and the dated
# `last_change` history of agent ideas is the union of every copy, so no paper's entry is dropped.
CHANGE_SPLIT = re.compile(r";\s*(?=\d{4}-\d{2}-\d{2}:)")


def paper_date(fm: dict) -> str:
    """When a paper was processed: its first changelog date, else its generated date. A later correction to the page
    does not change it, so it does not bring its old copies of shared rows back (core/rules/wiki-structure.md 4.6)."""
    dates = [str(e.get("at", ""))[:10] for e in fm.get("changelog") or []]
    return min([d for d in dates if d] or [str((fm.get("generated") or {}).get("at", ""))[:10]])


def change_segments(text: str) -> list[str]:
    """`2026-11-06: created; 2026-11-19: …` -> its dated segments."""
    return [s.strip() for s in CHANGE_SPLIT.split(text) if s.strip()]


def merge_changes(texts: list[str]) -> str:
    """The union of dated segments of several `last_change` histories, in date order (stable), without repeats."""
    seen, segments = set(), []
    for text in texts:
        for s in change_segments(text):
            norm = re.sub(r"\s+", " ", s).rstrip(".; ")
            if norm not in seen:
                seen.add(norm)
                segments.append(s.rstrip("; "))
    return "; ".join(sorted(segments, key=lambda s: s[:10] if re.match(r"\d{4}-\d{2}-\d{2}", s) else ""))


def history_date(entry: dict) -> str:
    """The newest date that starts a segment of a copy's `last_change`; a date inside the prose does not count."""
    dates = (re.match(r"\d{4}-\d{2}-\d{2}(?=:|$)", s) for s in change_segments(str(entry.get("last_change", ""))))
    return max((m.group(0) for m in dates if m), default="")


def check_dates(path: Path, fm: dict, today: datetime.date) -> None:
    """No date a copy is ranked by lies in the future, where it would win over every later one. A day of slack allows
    for time zones."""
    latest = (today + datetime.timedelta(days=1)).isoformat()
    dates = [str(e.get("at") or "")[:10] for e in fm.get("changelog") or []]
    dates += [history_date(e) for e in fm.get("ideas_from_agents") or []]
    future = sorted({d for d in dates if d > latest})
    if future:
        raise SystemExit(f"{path.name}: changelog or `last_change` dates in the future: {', '.join(future)}")


def newest_copies(papers: dict, field: str) -> dict[str, tuple[str, dict]]:
    """{idea id: (paper key, entry)} with, for each id, the copy its text and status come from: of an agent row, the one
    whose history is newest; of a paper row, or on a tie, the one of the paper processed most recently."""
    best: dict[str, tuple[tuple[str, str, str], str, dict]] = {}
    for key, fm in papers.items():
        for entry in fm.get(field) or []:
            # only an agent row has a history of its own
            history = history_date(entry) if field == "ideas_from_agents" else ""
            rank = (history, paper_date(fm), key)
            ident = str(entry["id"])
            if ident not in best or rank > best[ident][0]:
                best[ident] = (rank, key, entry)
    return {ident: (key, entry) for ident, (_, key, entry) in best.items()}


def tied_copies(papers: dict, field: str, table: Path) -> list[str]:
    """A warning for each row with a copy that has the same date as the winning one and says something else."""

    def date(key: str, entry: dict) -> str:
        return history_date(entry) if field == "ideas_from_agents" else paper_date(papers[key])

    def said(key: str, entry: dict) -> tuple[str, ...]:
        parts = (str(entry.get(name, "")) for name in ("idea", "grounding", "source", "status"))
        return tuple(" ".join(rebase_markdown_links(p, PAPERS / f"{key}.md", table).split()) for p in parts)

    warnings = []
    for ident, (winner, chosen) in sorted(newest_copies(papers, field).items()):
        others = [
            key
            for key, fm in sorted(papers.items())
            for entry in fm.get(field) or []
            if str(entry["id"]) == ident
            and key != winner
            and date(key, entry) == date(winner, chosen)
            and said(key, entry) != said(winner, chosen)
        ]
        if others:
            warnings.append(f"warning: row {ident} taken from {winner}; {', '.join(others)} differ with the same date")
    return warnings


def status_changes(papers: dict, field: str, table: Path, prefix: str) -> list[str]:
    """Notes on the status of shared idea rows. A later paper that carries a row with another status wins
    (`newest_copies`), also when it only meant to add a clause. The assembly notes (a) each row whose status it changes
    against the table as it stands, and (b) each row where a paper it is adding says another status than the one kept,
    which is the other merge order: the earlier-dated paper merged second and loses. Only a paper that is not yet in the
    table's `sources` counts for (b), or rows whose older copies differ would be noted for ever."""
    text = table.read_text(encoding="utf-8")
    now = idea_rows(text, prefix)
    added = set(papers) - set(re.findall(r"^\s*-\s*id:\s*(\S+)", text.split("\n---", 1)[0], re.M))
    winners = newest_copies(papers, field)
    notes = []
    for ident, (key, entry) in sorted(winners.items(), key=lambda item: int(item[0][1:])):
        row = now.get(ident)
        if row and len(row) > 3 and row[3] != str(entry["status"]).strip():
            notes.append(f"note: row {ident} status {row[3]} -> {entry['status']}, from {key}")
        for other in sorted(added - {key}):
            for copy in papers[other].get(field) or []:
                if str(copy["id"]) == ident and str(copy["status"]).strip() != str(entry["status"]).strip():
                    notes.append(
                        f"note: row {ident} keeps status {entry['status']} from {key}; {other} says {copy['status']}"
                    )
    return notes


def merge_addressed(texts: list[str]) -> str:
    """The union of the `; `-separated clauses of several `addressed_by` texts, in first-seen order, without repeats.
    A leading "Partly:" or "Not tested." is kept once, from the first text that has one."""
    lead, seen, out = "", set(), []
    for text in texts:
        for clause in re.split(r";\s+", str(text).strip()):
            clause = clause.strip()
            m = re.match(r"^((?:partly|not tested)[:.])\s*", clause, flags=re.IGNORECASE)
            if m:
                lead = lead or m.group(1)
                clause = clause[m.end() :]
            body = clause.rstrip(". ")
            norm = re.sub(r"\s+", " ", body)
            if body and body != "—" and norm not in seen:
                seen.add(norm)
                out.append(body)
    if not out:
        return "—"
    return (lead + " " if lead else "") + "; ".join(out) + "."


def table_cell(text: str) -> str:
    """A value as one table cell holds it: on one line."""
    return re.sub(r"\s*\n\s*", " ", text.strip())


def idea_winners(papers: dict, field: str, prefix: str) -> list[tuple[str, tuple[str, dict]]]:
    """newest_copies in the order of the ids, refusing an id that is not the prefix and a number."""
    winners = newest_copies(papers, field)
    for ident, (key, _) in winners.items():
        if not re.fullmatch(rf"{prefix}\d+", ident):
            raise SystemExit(f"content/wiki/papers/{key}.md: `{field}` id {ident!r} is not of the form {prefix}<n>")
    return sorted(winners.items(), key=lambda item: int(item[0][1:]))


def assemble_from_papers(papers: dict) -> str:
    """The table of the ideas that papers state, brought up to date with the paper pages."""
    field = "ideas_from_papers"
    text = FROM_PAPERS.read_text(encoding="utf-8")
    rows = idea_rows(text, "I")
    order = sorted(papers, key=lambda k: (paper_date(papers[k]), k))
    for ident, (key, entry) in idea_winners(papers, field, "I"):
        row = rows.get(ident, [])
        addressed = row[4:5] + [
            rebase_markdown_links(str(copy.get("addressed_by") or "—"), PAPERS / f"{other}.md", FROM_PAPERS)
            for other in order
            for copy in papers[other].get(field) or []
            if str(copy["id"]) == ident
        ]
        source = PAPERS / f"{key}.md"
        rows[ident] = [
            ident,
            table_cell(rebase_markdown_links(str(entry["idea"]), source, FROM_PAPERS)),
            table_cell(rebase_markdown_links(str(entry["source"]), source, FROM_PAPERS)),
            table_cell(str(entry["status"])),
            table_cell(merge_addressed(addressed)),
        ]
    return set_sources(replace_idea_rows(text, "I", rows), papers)


def assemble_from_agents(papers: dict) -> str:
    """The table of the agent-suggested ideas and its review log, brought up to date with the paper pages."""
    field = "ideas_from_agents"
    text = FROM_AGENTS.read_text(encoding="utf-8")
    rows = idea_rows(text, "A")
    for ident, (key, entry) in idea_winners(papers, field, "A"):
        row = rows.get(ident, [])
        changes = row[4:5] + [
            rebase_markdown_links(str(copy["last_change"]), PAPERS / f"{other}.md", FROM_AGENTS)
            for other in sorted(papers)
            for copy in papers[other].get(field) or []
            if str(copy["id"]) == ident
        ]
        source = PAPERS / f"{key}.md"
        rows[ident] = [
            ident,
            table_cell(rebase_markdown_links(str(entry["idea"]), source, FROM_AGENTS)),
            table_cell(rebase_markdown_links(str(entry["grounding"]), source, FROM_AGENTS)),
            table_cell(str(entry["status"])),
            table_cell(merge_changes(changes)),
        ]
    reviews, dates, reviewed = [], [], []
    for key in sorted(papers):
        entries = papers[key].get("ideas_review") or []
        if entries:
            reviewed.append(key)
        for entry in entries:
            date = str(entry["at"])[:10]
            dates.append(date)
            summary = rebase_markdown_links(str(entry["summary"]).strip(), PAPERS / f"{key}.md", FROM_AGENTS)
            if summary not in text:
                reviews.append(f"- **{date}** — {entry['by']}. {summary}")
    out = replace_idea_rows(text, "A", rows)
    if reviews:
        lines = out.rstrip("\n").split("\n")
        heading = next((i for i, line in enumerate(lines) if line.startswith("## Review log")), None)
        if heading is None:
            raise SystemExit("content/wiki/ideas/from-agents.md: no `## Review log` heading")
        at = next((i for i in range(heading + 1, len(lines)) if lines[i].startswith("- ")), None)
        if at is None:
            lines += ["", *reviews]
        else:
            lines[at:at] = reviews
        out = "\n".join(lines) + "\n"
    out = set_sources(out, papers)
    out = set_frontmatter_value(out, "reviewed_against", f"[{', '.join(reviewed)}]")
    if present := re.search(r"^last_reviewed:\s*['\"]?(\d{4}-\d{2}-\d{2})", text.split("\n---", 1)[0], re.M):
        dates.append(present.group(1))
    return set_frontmatter_value(out, "last_reviewed", max(dates)) if dates else out


def assemble() -> int:
    """Assemble the shared bookkeeping files from the paper pages, then build the views."""
    papers = load_papers()
    today = datetime.datetime.now(datetime.UTC).date()
    for key, fm in papers.items():
        check_dates(PAPERS / f"{key}.md", fm, today)
    in_actions = os.environ.get("GITHUB_ACTIONS")
    tables = (("ideas_from_papers", FROM_PAPERS, "I"), ("ideas_from_agents", FROM_AGENTS, "A"))
    for field, table, _ in tables:
        for warning in tied_copies(papers, field, table):
            print(f"::warning::{warning}" if in_actions else warning)
    for field, table, prefix in tables:
        for note in status_changes(papers, field, table, prefix):
            print(f"::notice::{note}" if in_actions else note)
    linked = link_keys(papers, load_listed(papers), old_sources=listed_file_sources())
    if linked:  # what is copied to the shared pages must carry the links just written
        papers = load_papers()
    files = (
        (BACKLOG, assemble_backlog),
        (LOG, assemble_log),
        (FROM_PAPERS, assemble_from_papers),
        (FROM_AGENTS, assemble_from_agents),
    )
    for path, make in files:
        if write_if_changed(path, make(papers)):
            print(f"assembled: {path.relative_to(ROOT).as_posix()}")
    for path in linked:
        print(f"linked: {path.relative_to(ROOT).as_posix()}")
    return build(False)


def check_rendered_views(papers: dict) -> None:
    """Every `rows:` view a paper stores is rendered by a generated block somewhere in content/wiki/:
    rows for a table that does not exist are shown nowhere."""
    blocks = {m.group(1) for p in WIKI.rglob("*.md") for m in BEGIN.finditer(p.read_text(encoding="utf-8"))}
    blocks |= {  # a setups block renders every results table of its problem that a paper defines as a setup
        view
        for fm in papers.values()
        for view in (fm.get("rows") or {})
        if (m := SETUP_VIEW.fullmatch(view))
        and f"setups-{m['problem']}" in blocks
        and view in (fm.get("results_setups") or {})
    }
    orphans = sorted((view, key) for key, fm in papers.items() for view in (fm.get("rows") or {}) if view not in blocks)
    if orphans:
        raise SystemExit(
            "rows for views that no page renders (add the `<!-- generated:begin <view> -->` block, e.g. a "
            "new `setups-<problem>` block on the problem page, or fix the view name): "
            + "; ".join(f"content/wiki/papers/{k}.md `rows: {v}`" for v, k in orphans)
        )


def check_all_frontmatter() -> None:
    """Every wiki page's frontmatter loads without damaged math escapes, not only the paper pages."""
    for path in sorted(WIKI.rglob("*.md")):
        fm_text, _ = split_frontmatter(path.read_text(encoding="utf-8"))
        if fm_text:
            parse_frontmatter(fm_text, path)


def build(check: bool) -> int:
    check_all_frontmatter()
    papers = load_papers()
    check_column_blocks()
    all_setups(papers)  # checks every `results_setups` entry and that papers sharing a setup define it alike
    check_rendered_views(papers)
    check_results_coverage(papers)
    listed = load_listed(papers)
    listed_benchmarks = load_listed_benchmarks(papers)
    check_listed_mentions(listed_benchmarks)
    check_key_mentions(papers, listed, listed_benchmarks)
    stale = list(link_keys(papers, listed, write=not check, old_sources=listed_file_sources()))
    if stale and not check:  # the blocks below are rendered from what the pages say now
        papers = load_papers()
        listed = load_listed(papers)
    reg = registry_json(papers, listed_benchmarks)
    if not REGISTRY.exists() or REGISTRY.read_text(encoding="utf-8") != reg:
        stale.append(REGISTRY)
        if not check:
            REGISTRY.write_text(reg, encoding="utf-8")
    for key, fm in papers.items():
        path = PAPERS / f"{key}.md"
        new = update_tags(path, fm)
        if new != path.read_text(encoding="utf-8"):
            stale.append(path)
            if not check:
                path.write_text(new, encoding="utf-8")
    for path in sorted(WIKI.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if "<!-- generated:begin " not in text:
            continue
        new = render_blocks(path, text, papers, listed, listed_benchmarks)
        if new != text:
            stale.append(path)
            if not check:
                path.write_text(new, encoding="utf-8")
    for path in stale:
        print(("out of date: " if check else "updated: ") + path.relative_to(ROOT).as_posix())
    if check and stale:
        print("run `uv run python tools/build_views.py` and commit the result")
        return 1
    return 0


def shell_vocabulary() -> str:
    """The words tests/check_docs.sh needs, one list per line: its name, then its words."""
    lines = [
        ["domains", *DOMAIN_FOLDERS],
        ["domains-without-folder", *VOCABULARY["domains_without_folder"]],
        ["component-roles", *COMPONENT_ROLES],
        *(["problem-page", problem, page] for problem, page in PROBLEM_PAGE.items()),
    ]
    return "".join(" ".join(line) + "\n" for line in lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="do not write; exit 1 if any generated content is stale")
    ap.add_argument("--assemble", action="store_true", help="assemble per-paper bookkeeping, then write all views")
    ap.add_argument(
        "--todo", metavar="KEY", help="list the rows a paper still needs, and on which pages; write nothing"
    )
    ap.add_argument(
        "--keys", action="store_true", help="print each paper's key, status and source ids, nothing else; write nothing"
    )
    ap.add_argument("--trust-report", action="store_true", help="warn on stable pages without current verification")
    ap.add_argument("--shell-vocabulary", action="store_true", help="print the word lists tests/check_docs.sh reads")
    args = ap.parse_args()
    if args.keys and (args.check or args.assemble or args.todo or args.trust_report or args.shell_vocabulary):
        ap.error("--keys is used alone")
    if args.shell_vocabulary:
        print(shell_vocabulary(), end="")
        return 0
    if args.trust_report:
        return trust_report(load_papers())
    if args.keys:
        papers = load_papers()
        registry = json.loads(registry_json(papers))["papers"]
        print("\n".join(keys_listing(registry, load_listed(papers), backlog_rows())))
        return 0
    if args.todo:
        return todo(args.todo, load_papers())
    if args.assemble:
        return assemble()
    return build(args.check)


if __name__ == "__main__":
    sys.exit(main())
