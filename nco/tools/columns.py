"""The columns of the role and block tables: nco/columns.yaml and the `columns:` of a paper page.

The rules are in nco/rules/wiki-structure.md 4.11. A cell that is not written is unknown (nobody checked).
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
COLUMNS_FILE = ROOT / "nco" / "columns.yaml"
POLICY_FILE = ROOT / "nco" / "columns_policy.yaml"
# The reason a check gives when the cells still match and only the page was edited (the site matches this text).
PAGE_EDITED = "the page changed since the last check"
# Hosts of the addresses of a paper itself: the version read is part of the address.
PAPER_HOSTS = {"arxiv.org", "doi.org", "dx.doi.org", "openreview.net"}
BLOCKS = ROOT / "content" / "wiki" / "components" / "blocks"

COLUMN_FIELDS = {"belongs_to", "question", "answers", "needs", "provisional"}
# answers any column allows, besides its own
NOT_STATED, NOT_APPLICABLE, DISPUTED = "not stated", "not applicable", "disputed"
COMMON_ANSWERS = (NOT_STATED, NOT_APPLICABLE, DISPUTED)
CELL_FIELDS = {"answer", "source", "answers", "differs", "problems", "defers_to"}


def load_columns(roles: list[str], path: Path = COLUMNS_FILE) -> dict[str, dict]:
    """The columns file, checked."""
    text = path.read_text(encoding="utf-8")
    columns = yaml.safe_load(text) or {}
    if not isinstance(columns, dict):
        raise SystemExit(f"{path.name}: a mapping of column name to column")
    # yaml keeps the last of two equal names without a word
    names = [line.split(":")[0] for line in text.splitlines() if line[:1].isalpha()]
    if twice := sorted({n for n in names if names.count(n) > 1}):
        raise SystemExit(f"{path.name}: column written twice: {twice}")
    for name, column in columns.items():
        where = f"{path.name} `{name}`"
        if not isinstance(column, dict) or set(column) != COLUMN_FIELDS:
            raise SystemExit(f"{where}: a column has the fields {sorted(COLUMN_FIELDS)}")
        owner = column["belongs_to"]
        if not isinstance(owner, dict) or len(owner) != 1 or not set(owner) <= {"role", "block"}:
            raise SystemExit(f"{where}: `belongs_to` is {{role: …}} or {{block: …}}")
        if "role" in owner and owner["role"] not in roles:
            raise SystemExit(f"{where}: unknown role `{owner['role']}`")
        if "block" in owner and not (isinstance(owner["block"], str) and (BLOCKS / f"{owner['block']}.md").is_file()):
            raise SystemExit(f"{where}: unknown block `{owner['block']}` (a page of components/blocks/)")
        for field in ("question", "needs"):
            if not (isinstance(column[field], str) and column[field].strip()):
                raise SystemExit(f"{where}: `{field}` is a non-empty string")
        if not isinstance(column["provisional"], bool):
            raise SystemExit(f"{where}: `provisional` is true or false")
        answers = column["answers"]
        if not isinstance(answers, list) or not answers or not all(isinstance(a, str) for a in answers):
            raise SystemExit(f"{where}: `answers` is a list of quoted strings")
        if len(set(answers)) != len(answers):
            raise SystemExit(f"{where}: an answer is listed twice")
        if set(answers) & set(COMMON_ANSWERS):
            raise SystemExit(f"{where}: `answers` leaves out {list(COMMON_ANSWERS)}, which every column allows")
    return columns


def fills(fm: dict, owner: dict) -> bool:
    """Whether the paper's `components` facet has the role or the block a column belongs to."""
    components = (fm.get("facets") or {}).get("components") or {}
    if "role" in owner:
        return any(block != "n-a" for block in components.get(owner["role"]) or [])
    return any(owner["block"] in (blocks or []) for blocks in components.values())


def check_columns(where: str, fm: dict, columns: dict[str, dict]) -> None:
    """The `columns:` and `columns_model:` of one paper page, and the record of who filled and checked them."""
    check_cells(where, fm, columns)
    check_record(where, fm)


def check_cells(where: str, fm: dict, columns: dict[str, dict]) -> None:
    cells = fm.get("columns")
    model = fm.get("columns_model")
    if model is not None and (not cells or not isinstance(model, str) or not model.strip()):
        raise SystemExit(f"{where}: `columns_model` names the model the cells describe, and needs `columns`")
    if model is not None and set(model) & set("|[]<>\n"):
        raise SystemExit(f"{where}: `columns_model` is a plain name, without `|`, brackets or a line break")
    if cells is None:
        return
    if not isinstance(cells, dict):
        raise SystemExit(f"{where}: `columns` is a mapping of column name to cell")
    for name, cell in cells.items():
        at = f"{where} columns.{name}"
        if name not in columns:
            raise SystemExit(f"{at}: unknown column (nco/columns.yaml)")
        components = (fm.get("facets") or {}).get("components") or {}
        if not all(isinstance(blocks, list) for blocks in components.values()):
            raise SystemExit(f"{where}: every role of `facets.components` is a list")
        if not fills(fm, columns[name]["belongs_to"]):
            raise SystemExit(f"{at}: the paper's `components` do not have {columns[name]['belongs_to']}")
        check_cell(at, cell, columns[name]["answers"])
        facets = fm.get("facets") or {}
        known = [*(facets.get("problems") or []), *(facets.get("variants") or [])]
        if unknown := [p for p in cell.get("problems", []) if p not in known]:
            raise SystemExit(f"{at}: `problems` {unknown} are not problems or variants of this paper")


def check_cell(at: str, cell, answers: list[str]) -> None:
    if not isinstance(cell, dict) or "answer" not in cell or not set(cell) <= CELL_FIELDS:
        raise SystemExit(f"{at}: a cell has `answer` and others of {sorted(CELL_FIELDS - {'answer'})}")
    answer = cell["answer"]
    allowed = [*answers, *COMMON_ANSWERS]
    if answer not in allowed:
        hint = "" if isinstance(answer, str) else ' (write it in quotes: "yes", "no", "1")'
        raise SystemExit(f"{at}: answer {answer!r} is not one of {allowed}{hint}")
    for field in ("source", "differs", "defers_to"):
        if field in cell and not (isinstance(cell[field], str) and cell[field].strip()):
            raise SystemExit(f"{at}: `{field}` is a non-empty string")
    if answer in answers and "source" not in cell:
        raise SystemExit(f"{at}: `{answer}` needs a `source` (section, equation or page of the paper)")
    if "problems" in cell and not (isinstance(cell["problems"], list) and cell["problems"]):
        raise SystemExit(f"{at}: `problems` is a non-empty list")
    given = cell.get("answers")
    if answer != DISPUTED:
        if given is not None:
            raise SystemExit(f"{at}: `answers` records the two sides of a `{DISPUTED}` cell only")
    elif not (
        isinstance(given, list)
        and len(given) == 2
        and all(a in [*answers, NOT_STATED, NOT_APPLICABLE] for a in given)
        and given[0] != given[1]
    ):
        raise SystemExit(f"{at}: a `{DISPUTED}` cell records the two different answers in `answers`")


def block_name(owner: dict) -> str:
    """The generated block that shows the columns of a role or a block: `columns-role-decoder`."""
    ((kind, value),) = owner.items()
    return f"columns-{kind}-{value}"


def block_page(owner: dict, wiki: Path) -> Path:
    ((kind, value),) = owner.items()
    return wiki / "components" / f"{kind}s" / f"{value}.md"


def cell_text(cell: dict | None) -> str:
    """One table cell. `defers_to` stays on the paper page: a shared page names no paper that has no page
    (a listed paper by its key aside)."""
    if cell is None:
        return "unknown"
    if cell["answer"] == DISPUTED:
        return f"{DISPUTED}: " + " or ".join(cell["answers"])
    text = cell["answer"]
    if problems := cell.get("problems"):
        text += " for " + ", ".join(f"`{p}`" for p in problems)
    if differs := cell.get("differs"):
        text += f" (code differs: {' '.join(differs.split())})"
    return text


def owned(name: str, columns: dict[str, dict]) -> tuple[dict, dict[str, dict]]:
    """The owner and the columns of the block `name`, in the order of the columns file."""
    mine = {n: c for n, c in columns.items() if block_name(c["belongs_to"]) == name}
    if not mine:
        raise SystemExit(f"block `{name}`: no column of nco/columns.yaml belongs there")
    return next(iter(mine.values()))["belongs_to"], mine


def legend(mine: dict[str, dict]) -> list[str]:
    return [f"- `{n}`{' (provisional)' if c['provisional'] else ''}: {c['question']}" for n, c in mine.items()]


# ------------------------------------------------------------------------------------ the check of the cells
# nco/rules/wiki-structure.md 4.11: `columns_generated` (who filled the cells) and `columns_verified` (checks, each
# naming every filled cell by a fingerprint). A stale record is a state of the page, never a failure of the build;
# only a malformed one fails.
ACTOR = re.compile(r"^(?:[a-z][\w-]*:\S+|[\w.-]+/\S+)$")  # OKF 0.3 section 7, as core/tools/check_wiki.sh
FINGERPRINT = re.compile(r"^c[0-9a-f]{11}$")  # starts with a letter, so no reader takes it for a number
TIERS = ("unverified", "machine-confirmed", "human-reviewed")


def instant(value) -> datetime.datetime | None:
    """An OKF timestamp as a moment, or None when it is not one."""
    try:
        if isinstance(value, datetime.datetime):
            return value if value.tzinfo else value.replace(tzinfo=datetime.timezone.utc)
        if isinstance(value, datetime.date):
            return datetime.datetime(value.year, value.month, value.day, tzinfo=datetime.timezone.utc)
        return instant(datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00")))
    except ValueError:
        return None


def _plain(value):
    """A value in the form that is hashed: strings with their whitespace collapsed, lists sorted."""
    if isinstance(value, str):
        return " ".join(value.split())
    if isinstance(value, list):
        return sorted(_plain(v) for v in value)
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    return value


def load_policy(path: Path | None = None) -> dict:
    """The setting of how a check of cells behaves (nco/rules/wiki-structure.md 4.11), checked."""
    path = path or POLICY_FILE
    policy = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(policy, dict) or set(policy) != {"page_edit_cancels_check"}:
        raise SystemExit(f"{path.name}: the only setting is `page_edit_cancels_check`")
    if not isinstance(policy["page_edit_cancels_check"], bool):
        raise SystemExit(f"{path.name}: `page_edit_cancels_check` is true or false")
    return policy


def _is_paper_address(resource) -> bool:
    """An address on arXiv, DOI or OpenReview (a subdomain such as www. counts). Anything else, including an address
    that does not parse or has no scheme, is not the paper."""
    try:
        host = urlparse(str(resource)).hostname or ""
    except ValueError:
        return False
    return any(host == h or host.endswith("." + h) for h in PAPER_HOSTS)


def origin(fm: dict) -> dict:
    """What a cell was checked against, outside the cell: the addresses of the paper itself in the page's sources
    (arXiv, DOI, OpenReview: the version read is part of the address) and the official code's url and commit (its
    `checked` date only when it has no commit). Other sources (instances, a library) are not part of it."""
    sources = fm.get("sources") if isinstance(fm.get("sources"), list) else []
    addresses = sorted(
        str(s["resource"]) for s in sources if isinstance(s, dict) and _is_paper_address(s.get("resource"))
    )
    artifacts = fm.get("artifacts") if isinstance(fm.get("artifacts"), dict) else {}
    code = artifacts.get("official_code") if isinstance(artifacts.get("official_code"), dict) else {}
    pinned = code.get("commit") or str(code.get("checked", ""))
    return {"sources": addresses, "code": {"url": str(code.get("url", "")), "commit_or_date": str(pinned)}}


def fingerprint(key: str, name: str, column: dict, cell: dict, model, where: dict | None = None) -> str:
    """`c` and the first 11 hex digits of SHA-256 over the paper's key, the cell, the model it describes, the column's
    definition (not its `provisional` flag) and what the cell was checked against (`origin`): compact JSON, sorted
    keys, UTF-8."""
    payload = {
        "v": 2,
        "origin": _plain(where or origin({})),
        "paper": key,
        "column": name,
        "cell": _plain(cell),
        "columns_model": _plain(model),
        "belongs_to": column["belongs_to"],
        "question": _plain(column["question"]),
        "answers": _plain(column["answers"]),
        "needs": _plain(column["needs"]),
    }
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "c" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:11]


def fingerprints(key: str, fm: dict, columns: dict[str, dict]) -> dict[str, str]:
    """One fingerprint for each filled cell of a defined column."""
    cells = fm.get("columns") if isinstance(fm.get("columns"), dict) else {}
    model = fm.get("columns_model")
    where = origin(fm)
    return {
        n: fingerprint(key, n, columns[n], c, model, where)
        for n, c in cells.items()
        if n in columns and isinstance(c, dict)
    }


def has_offset(value) -> bool:
    """A time written with an offset (a date alone is not enough)."""
    if isinstance(value, datetime.datetime):
        return value.tzinfo is not None
    if isinstance(value, str):
        try:
            return datetime.datetime.fromisoformat(value.replace("Z", "+00:00")).tzinfo is not None
        except ValueError:
            return False
    return False


def check_record(where: str, fm: dict) -> None:
    """The shape of `columns_generated` and `columns_verified`; whether they are current is `columns_check`."""
    generated = fm.get("columns_generated")
    entries = fm.get("columns_verified")
    if fm.get("columns"):
        if not (
            isinstance(generated, dict)
            and set(generated) == {"by", "at"}
            and isinstance(generated["by"], str)
            and ACTOR.match(generated["by"])
            and has_offset(generated["at"])
        ):
            raise SystemExit(
                f"{where}: filled `columns` need `columns_generated: {{by: <actor>, at: <time with offset>}}`"
            )
    elif generated is not None:
        raise SystemExit(f"{where}: `columns_generated` is for a page with `columns`")
    if entries is None:
        return
    if not isinstance(entries, list):
        raise SystemExit(f"{where}: `columns_verified` is a list of checks")
    for n, entry in enumerate(entries, 1):
        at = f"{where} columns_verified[{n}]"
        if not (isinstance(entry, dict) and set(entry) == {"by", "at", "cells"}):
            raise SystemExit(f"{at}: a check is {{by, at, cells}}")
        if not (isinstance(entry["by"], str) and ACTOR.match(entry["by"])) or not has_offset(entry["at"]):
            raise SystemExit(f"{at}: `by` is an actor and `at` a time with an offset")
        if isinstance(generated, dict) and entry["by"] == generated.get("by"):
            raise SystemExit(f"{at}: `{entry['by']}` filled the cells and cannot check them")
        cells = entry["cells"]
        if not isinstance(cells, dict):
            raise SystemExit(f"{at}: `cells` maps a column to its fingerprint")
        for name, code in cells.items():
            if not (isinstance(code, str) and FINGERPRINT.match(code)):
                raise SystemExit(f"{at}: the fingerprint of `{name}` is `c` and 11 hex digits, written in quotes")


def columns_check(key: str, fm: dict, columns: dict[str, dict], policy: dict | None = None) -> dict:
    """Whether the checks of the cells are current: `{state, trust, reasons}`.

    A check counts when it names exactly the cells and fingerprints the page has now and, while the policy says a page
    edit cancels a check (`page_edit_cancels_check`, the default), is not older than `generated.at`. `state` is `none`
    (no cell and no check), `unchecked`, `outdated` or `current`.
    """
    policy = load_policy() if policy is None else policy
    present = fingerprints(key, fm, columns)
    entries = [e for e in fm.get("columns_verified") or [] if isinstance(e, dict)]
    if not present and not entries:
        return {"state": "none", "trust": None, "reasons": []}
    if not entries:
        return {"state": "unchecked", "trust": "unverified", "reasons": []}
    generated = (fm.get("generated") or {}).get("at")
    floor = instant(generated) if generated is not None and policy["page_edit_cancels_check"] else None
    counting = [e for e in entries if e["cells"] == present and (floor is None or instant(e["at"]) >= floor)]
    if counting:
        human = any(str(e["by"]).startswith("human:") for e in counting)
        return {"state": "current", "trust": TIERS[2] if human else TIERS[1], "reasons": []}
    newest = max(entries, key=lambda e: instant(e["at"]))["cells"]
    reasons = [f"`{c}` added since the last check" for c in present if c not in newest]
    reasons += [f"`{c}` changed since the last check" for c in present if c in newest and newest[c] != present[c]]
    reasons += [f"`{c}` removed since the last check" for c in newest if c not in present]
    return {"state": "outdated", "trust": "unverified", "reasons": reasons or [PAGE_EDITED]}


def lower(page_trust: str, check: dict) -> str:
    """The tier of a page whose cells have their own check: the lower of the two (unverified while either is stale)."""
    if check["state"] == "none":
        return page_trust
    return min(page_trust, check["trust"], key=TIERS.index)


def cells_line(key: str, fm: dict, columns: dict[str, dict]) -> str:
    """The `cells:` map of a page's fingerprints, ready to copy into a check."""
    return "cells: {" + ", ".join(f"{n}: '{c}'" for n, c in fingerprints(key, fm, columns).items()) + "}"


def main(argv: list[str]) -> int:
    """`uv run python nco/tools/columns.py <key>`: the `cells:` map of a page's fingerprints, for a checker's entry."""
    if len(argv) != 1:
        print(main.__doc__, file=sys.stderr)
        return 2
    sys.path.insert(0, str(ROOT))
    from nco.tools import build_views as bv

    page = bv.PAPERS / f"{argv[0]}.md"
    if not page.is_file():
        print(f"no paper page {page.relative_to(ROOT)}", file=sys.stderr)
        return 1
    fm = bv.parse_frontmatter(bv.split_frontmatter(page.read_text(encoding="utf-8"))[0], page)
    print(cells_line(argv[0], fm, load_columns(bv.COMPONENT_ROLES)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
