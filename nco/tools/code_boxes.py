"""Read the `# wiki:` markers that tie a code folder to the boxes of the modular decomposition.

A marker is a comment line in any script of content/code/<key>/ (nco/rules/code-rules.md, "Decomposition markers"):
    # wiki: M3.2                       on the line directly above a `class` or `def` (or its decorators)
    # wiki: M3.4, M4                   several boxes implemented by the same class or function
    # wiki: M8 none: <reason>          a box with no code in this folder, with the reason
The box codes are the M columns of the generated `modular-decomposition` table in
content/wiki/methods/modular-decomposition.md, so the two cannot drift apart. Every box needs a code marker or a `none`.

Used by nco/tools/validate_code.py (the rules) and nco/tools/model_entry.py (exports the boxes to
content/meta/models/<key>.json).
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
TABLE = ROOT / "content" / "wiki" / "methods" / "modular-decomposition.md"
MARK = re.compile(r"^(?P<indent>\s*)# wiki:\s*(?P<body>.*?)\s*$")
CODE = re.compile(r"^M\d+(\.\d+)?$")


def box_codes() -> list[str]:
    """The M codes of the decomposition table header, in column order (M1, M2, M3.1, ..., M8)."""
    text = TABLE.read_text(encoding="utf-8")
    m = re.search(r"<!-- generated:begin modular-decomposition -->\n(\|[^\n]*)\n", text)
    if not m:
        raise SystemExit(f"{TABLE.relative_to(ROOT)}: no generated modular-decomposition table header")
    cells = [c.strip() for c in m.group(1).strip().strip("|").split("|")]
    return [c.split()[0] for c in cells if CODE.match(c.split()[0])]


def defs_by_line(tree: ast.Module) -> dict[int, tuple[str, ast.AST]]:
    """First line (decorators included) of every class and function -> (qualified name, node)."""
    out: dict[int, tuple[str, ast.AST]] = {}

    def walk(body, prefix):
        for node in body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                first = min([node.lineno] + [d.lineno for d in node.decorator_list])
                name = f"{prefix}{node.name}"
                out[first] = (name, node)
                walk(node.body, name + ".")

    walk(tree.body, "")
    return out


def parse_folder(folder: Path, codes: list[str] | None = None) -> tuple[dict, list[str]]:
    """({box: [{"file", "name", "lines": [first, last]} | {"none": reason}]}, errors)."""
    codes = codes if codes is not None else box_codes()
    boxes: dict[str, list[dict]] = {}
    errors: list[str] = []
    for path in sorted(folder.glob("*.py")):
        rel = f"content/code/{folder.name}/{path.name}"
        lines = path.read_text(encoding="utf-8").split("\n")
        defs = defs_by_line(ast.parse("\n".join(lines)))
        for i, line in enumerate(lines, 1):
            m = MARK.match(line)
            if not m:
                continue
            body = m.group("body")
            none = re.match(r"^(?P<code>\S+)\s+none:\s*(?P<why>.+)$", body)
            if none:
                code = none.group("code")
                if code not in codes:
                    errors.append(f"{rel}:{i}: unknown box `{code}` (known: {', '.join(codes)})")
                    continue
                boxes.setdefault(code, []).append({"none": none.group("why"), "file": path.name, "line": i})
                continue
            if re.search(r"\bnone\b", body):
                errors.append(f"{rel}:{i}: write `# wiki: <box> none: <reason>`, one box per `none` marker")
                continue
            marked = [c.strip() for c in body.split(",") if c.strip()]
            unknown = [c for c in marked if c not in codes]
            if unknown or not marked:
                errors.append(f"{rel}:{i}: unknown box {unknown or body!r} (known: {', '.join(codes)})")
                continue
            target = defs.get(i + 1)
            if target is None:
                errors.append(f"{rel}:{i}: a `# wiki: {body}` marker must sit directly above a class or def")
                continue
            name, node = target
            for c in marked:
                boxes.setdefault(c, []).append({"file": path.name, "name": name, "lines": [i + 1, node.end_lineno]})
    for code in codes:
        entries = boxes.get(code, [])
        if not entries:
            errors.append(
                f"content/code/{folder.name}: no `# wiki: {code}` marker (mark the class or def that implements "
                f"it, or write `# wiki: {code} none: <reason>`)"
            )
        elif any("none" in e for e in entries) and any("none" not in e for e in entries):
            errors.append(f"content/code/{folder.name}: box {code} is marked both `none` and on code")
    return {c: boxes.get(c, []) for c in codes}, errors
