"""Tests of tools/check_pr_policy.py: a paper PR is source-only.

Run with `uv run pytest tests/tools`.
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("check_pr_policy", ROOT / "tools" / "check_pr_policy.py")
cp = importlib.util.module_from_spec(_spec)
sys.modules["check_pr_policy"] = cp  # dataclasses look their module up
_spec.loader.exec_module(cp)

KEY = "Example_Author_2025"
SOURCE = [
    f"content/wiki/papers/{KEY}.md",
    f"content/code/{KEY}/model.py",
    f"content/code/{KEY}/train.json",
    f"content/meta/models/{KEY}.json",
]


def test_source_only_pr_passes():
    v = cp.judge(
        f"paper/{KEY}",
        SOURCE,
        commits=1,
        title=f"Process paper {KEY}: TOP solver",
        body="...\n## Validator report\n...",
    )
    assert v.key == KEY and not v.errors and not v.warnings


def test_derived_files_are_refused_and_named():
    """A paper PR: the paper page and code, plus derived files that main regenerates."""
    derived = [
        "content/meta/papers.json",
        "content/wiki/log.md",
        "content/wiki/ideas/from-papers.md",
        "content/wiki/components/roles/decoder.md",
        "content/wiki/performance/ranking.md",
        "content/wiki/components/blocks/centralized-agent-context.md",
    ]
    v = cp.judge(f"paper/{KEY}", SOURCE + derived)
    assert len(v.errors) == 1
    assert "6 file(s) outside" in v.errors[0] and "`content/meta/papers.json`" in v.errors[0]
    assert "git checkout origin/main -- <file>" in v.errors[0]


def test_another_papers_files_are_refused():
    others = [
        "content/wiki/papers/AM_Kool_2019.md",
        "content/code/AM_Kool_2019/model.py",
        "content/meta/models/AM_Kool_2019.json",
    ]
    v = cp.judge(f"paper/{KEY}", SOURCE + others)
    assert v.errors and "3 file(s) outside" in v.errors[0] and "`content/meta/models/AM_Kool_2019.json`" in v.errors[0]


def test_rebuilt_branch_keeps_its_key():
    assert cp.paper_key(f"paper/{KEY}-r2") == KEY
    assert not cp.judge(f"paper/{KEY}-r2", SOURCE).errors


def test_empty_paper_pr_is_refused():
    assert "does not change" in cp.judge(f"paper/{KEY}", []).errors[-1]


@pytest.mark.parametrize("branch", ["main", "fix/paper-pr-scope", "paper/not-a-key", "docs/paper/X_Y_2020"])
def test_other_branches_are_skipped(branch):
    v = cp.judge(branch, ["content/meta/papers.json"])
    assert v.key is None and not v.errors and "does not apply" in v.report()


def test_a_correction_title_is_accepted_on_a_later_branch_only():
    def title_warnings(branch):
        v = cp.judge(branch, SOURCE, commits=1, title=f"Correct paper {KEY}", body="## Validator report")
        return [w for w in v.warnings if w.startswith("title")]

    assert not title_warnings(f"paper/{KEY}-r2")
    assert title_warnings(f"paper/{KEY}")


def test_warnings_do_not_fail():
    v = cp.judge(f"paper/{KEY}", SOURCE, commits=3, title="Add Example", body="no report")
    assert not v.errors and len(v.warnings) == 3


@pytest.mark.skipif(shutil.which("git") is None, reason="needs git")
def test_local_mode_sees_committed_uncommitted_and_new_files(tmp_path: Path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.com")
    git("config", "user.name", "t")
    (tmp_path / "content" / "wiki" / "papers").mkdir(parents=True)
    (tmp_path / "content" / "meta").mkdir()
    (tmp_path / "content" / "meta" / "papers.json").write_text("{}\n")
    (tmp_path / "content" / "wiki" / "log.md").write_text("log\n")
    git("add", ".")
    git("commit", "-q", "-m", "base")
    git("switch", "-q", "-c", f"paper/{KEY}")
    (tmp_path / "content" / "wiki" / "papers" / f"{KEY}.md").write_text("page\n")
    git("add", ".")
    git("commit", "-q", "-m", f"Process paper {KEY}")

    def check():
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "check_pr_policy.py"), "--base", "main"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
        )

    r = check()
    assert r.returncode == 0, r.stdout
    (tmp_path / "content" / "meta" / "papers.json").write_text('{"x": 1}\n')  # what the plain generator does
    (tmp_path / "content" / "wiki" / "new-page.md").write_text("new\n")
    r = check()
    assert r.returncode == 1 and "`content/meta/papers.json`" in r.stdout and "`content/wiki/new-page.md`" in r.stdout


@pytest.mark.skipif(shutil.which("git") is None, reason="needs git")
def test_the_papers_own_backlog_row_may_stay_edited_but_not_staged(tmp_path: Path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True, timeout=60)

    own, other = f"| `{KEY}` | t | n | backlog |", "| `Other_Author_2020` | t | n | backlog |"
    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.invalid")
    git("config", "user.name", "t")
    git("config", "commit.gpgsign", "false")
    backlog = tmp_path / "content" / "meta" / "backlog.md"
    backlog.parent.mkdir(parents=True)
    page = tmp_path / "content" / "wiki" / "papers" / f"{KEY}.md"
    page.parent.mkdir(parents=True)
    backlog.write_text(f"| Key |\n|---|\n{other}\n{own}\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-q", "-m", "base")
    git("switch", "-q", "-c", f"paper/{KEY}")
    page.write_text("page\n", encoding="utf-8")

    def check():
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "check_pr_policy.py"), "--base", "main"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def write(*rows):
        backlog.write_text("".join(f"{r}\n" for r in ("| Key |", "|---|", *rows)), encoding="utf-8")

    waiting = own.replace("| backlog |", "| awaiting approval |")
    write(other, waiting)
    r = check()
    assert r.returncode == 0 and "leave it out of the commit" in r.stdout, r.stdout
    write(other.replace("backlog", "rejected"), waiting)  # another paper's row too
    assert check().returncode == 1
    write(other, waiting)
    git("add", "content/meta/backlog.md")  # staged: it would go into the commit
    assert check().returncode == 1
    git("commit", "-q", "-m", "x")
    assert check().returncode == 1
    git("checkout", "-q", "main", "--", "content/meta/backlog.md")  # restored, but the commit still holds the edit
    r = check()
    assert r.returncode == 1 and "`content/meta/backlog.md`" in r.stdout, r.stdout


@pytest.mark.skipif(shutil.which("git") is None, reason="needs git")
def test_a_new_papers_added_backlog_row_is_accepted(tmp_path: Path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True, timeout=60)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.invalid")
    git("config", "user.name", "t")
    git("config", "commit.gpgsign", "false")
    backlog = tmp_path / "content" / "meta" / "backlog.md"
    backlog.parent.mkdir(parents=True)
    backlog.write_text("| Key |\n|---|\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-q", "-m", "base")
    git("switch", "-q", "-c", f"paper/{KEY}")
    page = tmp_path / "content" / "wiki" / "papers" / f"{KEY}.md"
    page.parent.mkdir(parents=True)
    page.write_text("page\n", encoding="utf-8")
    backlog.write_text(f"| Key |\n|---|\n| `{KEY}` | t | n | in analysis |\n", encoding="utf-8")
    r = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "check_pr_policy.py"), "--base", "main"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert r.returncode == 0, r.stdout


@pytest.mark.skipif(shutil.which("git") is None, reason="needs git")
def test_a_row_for_another_paper_the_paper_cites_is_refused(tmp_path: Path):
    """Decision 7: a paper agent adds no row to the pending list for a paper it comes across; only its own row may be
    added, in the working tree."""

    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True, timeout=60)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.invalid")
    git("config", "user.name", "t")
    git("config", "commit.gpgsign", "false")
    backlog = tmp_path / "content" / "meta" / "backlog.md"
    backlog.parent.mkdir(parents=True)
    backlog.write_text("| Key |\n|---|\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-q", "-m", "base")
    git("switch", "-q", "-c", f"paper/{KEY}")
    page = tmp_path / "content" / "wiki" / "papers" / f"{KEY}.md"
    page.parent.mkdir(parents=True)
    page.write_text("page\n", encoding="utf-8")
    own, cited = f"| `{KEY}` | t | n | in analysis |", "| `Cited_Author_2019` | t | n | backlog |"

    def check():
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "check_pr_policy.py"), "--base", "main"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=60,
        )

    backlog.write_text(f"| Key |\n|---|\n{own}\n", encoding="utf-8")
    assert check().returncode == 0
    backlog.write_text(f"| Key |\n|---|\n{own}\n{cited}\n", encoding="utf-8")
    r = check()
    assert r.returncode == 1 and "`content/meta/backlog.md`" in r.stdout, r.stdout
    backlog.write_text(f"| Key |\n|---|\n{cited}\n", encoding="utf-8")  # only the cited paper's row
    assert check().returncode == 1


def test_a_listed_pr_holds_the_listed_files_only():
    v = cp.judge("listed/two-papers", ["content/meta/listed.yaml", "content/meta/listed-benchmarks.yaml"])
    assert v.listed and not v.errors and "only the listed files" in v.report()


def test_a_listed_pr_with_anything_else_is_refused():
    v = cp.judge("listed/x", ["content/meta/listed.yaml", "content/meta/papers.json"])
    assert len(v.errors) == 1 and "content/meta/papers.json" in v.errors[0]
    assert cp.judge("listed/x", ["README.md"]).errors[-1] == "the PR changes neither listed file"
