"""Markdown format of content/wiki/, docs/, AGENTS.md and the READMEs with rumdl (.rumdl.toml, version pinned in
pyproject.toml).

- The committed files (`include` in .rumdl.toml) pass `rumdl check` and `rumdl fmt --check`.
- Formatting never changes what the generator and the readers depend on: math, frontmatter, headings and generated
  blocks. mdformat breaks all four (doubled backslashes in math, re-dumped YAML, re-padded tables), so this guards
  against a rumdl upgrade or a config change that starts doing the same.
- The rules that fight the generator or the site stay off (MD013 line length, MD025 frontmatter title as H1,
  MD067 footnote order, MD038 which rewrites code spans), and the regenerate-derived workflow pins the same rumdl
  version as pyproject.toml.

Run with `uv run pytest tests/tools`.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
RUMDL = Path(sys.executable).parent / "rumdl"
pytestmark = pytest.mark.skipif(not RUMDL.exists(), reason="rumdl is not installed (uv sync installs the dev group)")

# A page in the wiki's own style, written with the spacing rumdl corrects.
MESSY = """---
type: paper
title: "Example (Author, 2020)"
rows:
  results-tsp-1:
  - ['Greedy, $C\\tanh$ with $C=10$', 'Table 1 [^Example_Author_2020]']
---
# Example
## Results


Gap $\\sigma(x)=1/(1+e^{-x})$ and $\\lVert x \\rVert_2$; see https://example.org/paper.
A pattern ending in ` *` also matches `git log`.
- one
- two

- three
<!-- generated:begin results-tsp-1 -->
| Paper | Method | $n=20$ | Source |
|---|---|---|---|
| [`Example_Author_2020`](Example_Author_2020.md) | Greedy | 3.85 (0.34%) | Table 1 [^Example_Author_2020] |
<!-- generated:end results-tsp-1 -->
[^Example_Author_2020]: [`Example_Author_2020`](Example_Author_2020.md).
"""


def rumdl(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run([str(RUMDL), *args, "--no-cache"], cwd=cwd, capture_output=True, text=True)


def invariants(text: str) -> dict[str, object]:
    end = text.find("\n---\n", 4)
    frontmatter, body = text[: end + 5], text[end + 5 :]
    return {
        "frontmatter": frontmatter,
        "math": re.findall(r"\$[^$\n]+\$", body),
        "headings": [line for line in body.splitlines() if re.match(r"#{1,6} ", line)],
        "generated": re.findall(r"<!-- generated:begin \S+ -->\n.*?<!-- generated:end", body, re.S),
        "code spans": re.findall(r"`[^`\n]+`", body),
    }


def test_markdown_is_formatted():
    lint, fmt = rumdl("check"), rumdl("fmt", "--check")
    hint = "run `uv run rumdl fmt <file>` (on a paper branch: only content/wiki/papers/<key>.md, without the generator)"
    assert lint.returncode == 0, f"{lint.stdout}\n{hint}"
    assert fmt.returncode == 0, f"{fmt.stdout}\n{hint}"


def test_formatting_keeps_math_frontmatter_headings_and_generated_blocks(tmp_path: Path):
    shutil.copy(ROOT / ".rumdl.toml", tmp_path / ".rumdl.toml")
    page = tmp_path / "content" / "wiki" / "Example_Author_2020.md"
    page.parent.mkdir(parents=True)
    page.write_text(MESSY, encoding="utf-8")
    assert rumdl("fmt", "--quiet", "content/wiki", cwd=tmp_path).returncode == 0
    formatted = page.read_text(encoding="utf-8")
    assert formatted != MESSY, "the fixture should need formatting"
    assert invariants(formatted) == invariants(MESSY)
    assert formatted.count("\\\\") == MESSY.count("\\\\")
    assert rumdl("fmt", "--check", "content/wiki", cwd=tmp_path).returncode == 0  # a second run changes nothing


def test_rules_that_fight_the_generator_stay_off():
    disabled = set(tomllib.loads((ROOT / ".rumdl.toml").read_text(encoding="utf-8"))["global"]["disable"])
    assert {"MD013", "MD025", "MD067", "MD038"} <= disabled


def test_docs_and_readmes_are_covered():
    include = tomllib.loads((ROOT / ".rumdl.toml").read_text(encoding="utf-8"))["global"]["include"]
    assert {
        "content/wiki/**/*.md",
        "docs/**/*.md",
        "core/**/*.md",
        "nco/**/*.md",
        "AGENTS.md",
        "README.md",
        "tests/README.md",
    } <= set(include)


def test_workflow_pins_the_project_rumdl_version():
    pin = re.search(r'"rumdl==([\d.]+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8")).group(1)
    workflow = (ROOT / ".github" / "workflows" / "regenerate-derived.yml").read_text(encoding="utf-8")
    assert re.findall(r"rumdl==([\d.]+)", workflow) == [pin]
    installed = rumdl("--version").stdout.split()[-1]
    assert installed == pin, f"uv sync installs rumdl {installed}, pyproject.toml pins {pin}"
