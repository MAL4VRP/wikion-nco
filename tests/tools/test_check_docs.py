"""Regression fixtures for tests/check_docs.sh: same-actor verification and tool-specific paths in the rules."""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
IGNORE = shutil.ignore_patterns(
    ".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", "*.pt", "*.pth", "*.ckpt"
)

pytestmark = pytest.mark.skipif(shutil.which("uv") is None or shutil.which("perl") is None, reason="needs uv and perl")


def test_same_actor_and_tool_paths_are_refused(tmp_path: Path) -> None:
    tree = tmp_path / "repo"
    shutil.copytree(ROOT, tree, ignore=IGNORE)

    # A page verified by the very actor that generated it.
    page = next(
        p
        for p in sorted((tree / "content" / "wiki" / "papers").glob("*.md"))
        if "\nverified:\n" in p.read_text(encoding="utf-8")
    )
    text = page.read_text(encoding="utf-8")
    generated_by = re.search(r"^generated: \{ by: (\S+?),", text, re.M).group(1)
    text = re.sub(r"(\nverified:\n  - \{ by: )[^,]+", lambda m: m.group(1) + generated_by, text, count=1)
    page.write_text(text, encoding="utf-8")

    # A tool adapter path in a canonical rule file.
    rules = [
        "core/rules/okf-conventions.md",
        "core/workflows/pull-request-review.md",
        "core/agents/README.md",
        "nco/agents/code-reviewer.md",
        "nco/rules/code-rules.md",
        "nco/workflows/code-reimplementation.md",
    ]
    for name in rules:
        rule = tree / name
        rule.write_text(
            rule.read_text(encoding="utf-8") + "\nAdapters live in `.opencode/agents/<role>.md`.\n", encoding="utf-8"
        )

    result = subprocess.run(["bash", "tests/check_docs.sh"], cwd=tree, capture_output=True, text=True)
    assert result.returncode == 1
    assert f"verified.by '{generated_by}' equals generated.by (not independent)" in result.stdout
    assert "tool-specific adapter paths in canonical rules" in result.stdout
    for name in rules:
        assert f"{name}:" in result.stdout


def benchmark_page(tree: Path) -> Path:
    """One benchmark page of the wiki, whichever it holds."""
    return next(iter(sorted((tree / "content" / "wiki" / "benchmarks").glob("*_*.md"))))


def test_unknown_environment_name_fails_the_checks(tmp_path: Path) -> None:
    tree = tmp_path / "repo"
    shutil.copytree(ROOT, tree, ignore=IGNORE)
    bench = benchmark_page(tree)
    text = re.sub(r"^environments:.*\n(?:[ \t]+.*\n)*", "", bench.read_text(encoding="utf-8"), flags=re.M)
    text = text.replace("\nstatus: ", "\nenvironments: [cvrp, nosuchproblem]\nstatus: ", 1)
    bench.write_text(text, encoding="utf-8")

    result = subprocess.run(["bash", "tests/check_docs.sh"], cwd=tree, capture_output=True, text=True)
    assert result.returncode == 1
    assert "`nosuchproblem`" in result.stdout


def test_benchmark_pages_are_checked(tmp_path: Path) -> None:
    """Benchmarks have their own page type and folder (nco/rules/wiki-structure.md 1.14): a benchmark filed as a
    review, a benchmark page without a contribution tag or with an unknown one, and an unlinked mention of a
    benchmark key are all refused."""
    tree = tmp_path / "repo"
    shutil.copytree(ROOT, tree, ignore=IGNORE)
    wiki = tree / "content" / "wiki"

    bench = benchmark_page(tree)
    key = bench.stem
    # every contribution tag is replaced by one that is not of the vocabulary
    text = bench.read_text(encoding="utf-8")
    tags = next(line for line in text.split("\n") if line.startswith("tags: ["))
    bogus = re.sub(r"contrib/[\w-]+, ", "", tags).replace("tags: [", "tags: [contrib/bogus, ")
    bench.write_text(text.replace(tags, bogus, 1), encoding="utf-8")

    review = wiki / "reviews" / "Example_Review_2020.md"
    review.parent.mkdir(exist_ok=True)
    review.write_text("---\ntype: benchmark\n---\n", encoding="utf-8")

    index = wiki / "performance" / "index.md"
    index.write_text(index.read_text(encoding="utf-8") + f"\nSee `{key}`.\n", encoding="utf-8")

    result = subprocess.run(["bash", "tests/check_docs.sh"], cwd=tree, capture_output=True, text=True)
    assert result.returncode == 1
    assert f"{key}(no contrib/ tag)" in result.stdout
    assert f"{key}(unknown contrib/ tag: contrib/bogus)" in result.stdout
    assert f"{review.stem}(benchmark filed in reviews/)" in result.stdout
    assert "./performance/index.md:" in result.stdout and f": {key}" in result.stdout
