"""Tests of the rule text that tells an agent what it may read (core/workflows/paper-analysis.md, "What you read").

The text is read, not run: a paper agent looks papers up with `--keys` and not in `papers.json`, reads no other
paper's page, and does not review the ideas.

Run with `uv run pytest nco/tests`.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
MAKERS = ["core/agents/research-analyst.md", "core/agents/literature-reviewer.md", "core/workflows/paper-analysis.md"]


def text(rel: str) -> str:
    return " ".join((ROOT / rel).read_text(encoding="utf-8").split())  # line breaks are not part of a sentence


def test_a_lookup_goes_through_the_keys_listing_not_papers_json():
    for rel in MAKERS:
        body = text(rel)
        assert "build_views.py --keys" in body, rel
        assert not re.search(r"look(?:ed)? (?:it |the paper )?up[^.\n]*papers\.json", body, re.I), rel


def test_the_analysis_says_what_the_agent_reads_and_lists_the_files():
    body = text("core/workflows/paper-analysis.md")
    assert "**What you read.**" in body and "List the files you read" in body
    assert "no other paper's page" in body
    assert "adds no row for any other paper" in body
    assert "the work it sets itself against" in body
    assert "relative to the processed papers" not in body


def test_the_integration_step_leaves_the_idea_review_to_a_separate_one():
    body = text("core/workflows/knowledge-integration.md")
    assert "Confront backward" not in body and "re-reviewed on every processed paper" not in body
    assert "separate idea review" in body
    assert "separate idea review" in text("content/wiki/ideas/from-agents.md")


def test_the_topic_asks_for_cells_and_described_in():
    body = text("nco/workflows/paper-integration.md")
    assert "the **columns**" in body and "described_in" in body and "columns_generated" in body
    assert "a new column" in text("nco/rules/wiki-structure.md")


def test_every_role_and_checklist_that_names_the_ideas_says_a_paper_agent_does_not_review_them():
    assert "do not read other papers' ideas or re-review" in text("core/agents/knowledge-curator.md")
    checklist = text("core/rules/verification-checklist.md")
    assert "did not read other papers' ideas" in checklist and "novelties" not in checklist
    assert "separate idea review" in text("content/wiki/ideas/from-papers.md")
    assert "confronting their stated gaps" not in text("core/agents/literature-reviewer.md")


def test_the_validator_is_given_and_checks_the_list_of_files_read():
    assert "list of the files read" in text("core/agents/paper-pipeliner.md")
    validator = text("core/agents/scientific-validator.md")
    assert "no other paper's page: yes / no (name it) / list not given" in validator


def test_the_cells_are_checked_by_hand_and_the_topic_checklist_runs_the_paper_check():
    body = text("nco/workflows/paper-integration.md")
    assert "check by hand that every column" in body and "to list the cells" not in body
    checklist = text("nco/rules/verification-checklist.md")
    assert "tools/check_paper_pr.py` accepts the page" in checklist
    assert "tools/build_views.py` accepts the page" not in checklist


def run_check_26(tmp_path, reviewed_against: str | None) -> str:
    """Run the core checks on a copy whose from-agents.md has the given line (None: none); return the idea check."""
    root = tmp_path / "tree"
    for rel in ("content/wiki", "content/meta", "core/tools", "AGENTS.md", "wikion.yaml"):
        src, dst = ROOT / rel, root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dst) if src.is_dir() else shutil.copy(src, dst)
    page = root / "content/wiki/ideas/from-agents.md"
    lines = [x for x in page.read_text(encoding="utf-8").split("\n") if not x.startswith("reviewed_against:")]
    if reviewed_against is not None:
        lines.insert(1, f"reviewed_against: {reviewed_against}")
    page.write_text("\n".join(lines), encoding="utf-8")
    out = subprocess.run(
        ["bash", str(root / "core/tools/check_wiki.sh"), str(root)], capture_output=True, text=True, cwd=root
    )
    return next(x for x in out.stdout.split("\n") if "ideas/from-agents.md" in x)


def test_check_26_wants_the_list_and_refuses_an_unprocessed_paper(tmp_path):
    index = (ROOT / "content/wiki/papers/index.md").read_text(encoding="utf-8")
    processed = re.findall(r"^\|\s*\[?`([^`]+)`", index, re.M)  # the keys the script reads
    if not processed:
        pytest.skip("no processed paper to name")
    processed = processed[0]
    for good in ("[]", "[ ]", f"[{processed}]"):
        assert run_check_26(tmp_path / "ok", good).lstrip().startswith("ok"), good
        shutil.rmtree(tmp_path / "ok")
    for bad in (None, "nonsense", "[Not_Processed_2099]"):
        assert run_check_26(tmp_path / "no", bad).lstrip().startswith("FAIL"), bad
        shutil.rmtree(tmp_path / "no")
