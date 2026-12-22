"""Static validator for the reimplementations in content/code/ (nco/rules/code-rules.md).

Usage:  uv run python nco/tools/validate_code.py        (exit code 1 if any rule fails)

Checks, for every folder content/code/<key>/:
- the folder name has the form <Model>_<Author>_<Year> and the scripts are env_*.py, model.py, train.py and
  optionally results.py;
- every script compiles, starts with a docstring holding "Code reference: <key> (docs key <key>)" and the path
  content/wiki/papers/<key>.md, and has an `if __name__ == "__main__":` block;
- imports are limited to the standard library, torch, numpy and sibling modules; no sys.path changes;
- train.py defines an `Args` dataclass with `seed` and `device` fields and states its status in the docstring;
- comments use the fixed prefixes "NOT STATED:", "DEVIATION:" and "OFFICIAL CODE:";
- train.py defines build_model(args=None) and example_step(model, args=None);
- every box of the modular decomposition has a `# wiki: <box>` marker on the class or def that implements it, or a
  `# wiki: <box> none: <reason>` (nco/tools/code_boxes.py).
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
CODE = ROOT / "content" / "code"
sys.path.insert(0, str(ROOT))
from nco.tools.code_boxes import box_codes, parse_folder  # noqa: E402

ALLOWED_THIRD_PARTY = {"torch", "numpy"}
NAME_RE = re.compile(r"^[A-Za-z0-9-]+_[A-Za-z-]+_[0-9]{4}$")
PREFIX_RE = re.compile(r"\b(NOT STATED|DEVIATION|OFFICIAL CODE)\b(?!:)")


def stdlib() -> set[str]:
    return set(getattr(sys, "stdlib_module_names", ())) | {"__future__"}


def check_file(path: Path, key: str, siblings: set[str], errors: list[str]) -> None:
    rel = path.relative_to(ROOT)
    src = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src, filename=str(rel))
    except SyntaxError as e:
        errors.append(f"{rel}: syntax error: {e}")
        return
    doc = ast.get_docstring(tree) or ""
    if f"Code reference: {key} (docs key {key})" not in doc:
        errors.append(f"{rel}: docstring lacks 'Code reference: {key} (docs key {key})'")
    if f"content/wiki/papers/{key}.md" not in doc:
        errors.append(f"{rel}: docstring does not name content/wiki/papers/{key}.md")
    if '__name__ == "__main__"' not in src:
        errors.append(f"{rel}: no main block")
    if "sys.path" in src:
        errors.append(f"{rel}: changes sys.path")
    allowed = stdlib() | ALLOWED_THIRD_PARTY | siblings
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name.split(".")[0] for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module.split(".")[0]]
        for n in names:
            if n not in allowed:
                errors.append(f"{rel}:{node.lineno}: import of '{n}' is not allowed")
    for i, line in enumerate(src.splitlines(), 1):
        if "#" in line or line.lstrip().startswith(("NOT", "DEVIATION", "OFFICIAL")):
            comment = line.split("#", 1)[1] if "#" in line else line
            if PREFIX_RE.search(comment):
                errors.append(f"{rel}:{i}: use the prefix with a colon (NOT STATED:, DEVIATION:, OFFICIAL CODE:)")
    if path.name == "train.py":
        args = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Args"]
        if not args:
            errors.append(f"{rel}: no Args dataclass")
        else:
            fields = {
                t.target.id for t in args[0].body if isinstance(t, ast.AnnAssign) and isinstance(t.target, ast.Name)
            }
            for f in ("seed", "device"):
                if f not in fields:
                    errors.append(f"{rel}: Args has no '{f}' field")
        if "Status:" not in doc:
            errors.append(f"{rel}: docstring states no Status")
        # Entry points (nco/rules/code-rules.md, "Entry points"), run by nco/tests/test_code.py.
        funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
        for name, n_args in (("build_model", 1), ("example_step", 2)):
            f = funcs.get(name)
            if f is None:
                errors.append(f"{rel}: no top-level `{name}` (nco/rules/code-rules.md, Entry points)")
            elif len(f.args.args) != n_args or len(f.args.defaults) < 1:
                want = "build_model(args=None)" if name == "build_model" else "example_step(model, args=None)"
                errors.append(f"{rel}: `{name}` must have the signature {want}")


def main() -> int:
    errors: list[str] = []
    folders = sorted(p for p in CODE.iterdir() if p.is_dir() and not p.name.startswith((".", "__")))
    codes = box_codes()
    for folder in folders:
        errors.extend(parse_folder(folder, codes)[1])
        key = folder.name
        if not NAME_RE.match(key):
            errors.append(f"content/code/{key}: folder name is not <Model>_<Author>_<Year>")
        scripts = sorted(folder.glob("*.py"))
        names = {p.name for p in scripts}
        for n in ("model.py", "train.py"):
            if n not in names:
                errors.append(f"content/code/{key}: missing {n}")
        if not any(n.startswith("env_") for n in names):
            errors.append(f"content/code/{key}: no env_*.py")
        siblings = {p.stem for p in scripts}
        for p in scripts:
            if not (p.name.startswith("env_") or p.name in ("model.py", "train.py", "results.py")):
                errors.append(f"content/code/{key}/{p.name}: unexpected script")
            check_file(p, key, siblings, errors)
    for e in errors:
        print("FAIL", e)
    print(f"{len(folders)} folders checked, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
