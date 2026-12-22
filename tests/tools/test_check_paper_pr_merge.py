"""`tools/check_paper_pr.py --merge REF` checks the merge of a paper branch into HEAD, as git makes it.
Made-up repository."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from tools import check_paper_pr

GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]


def git(repo: Path, *args: str) -> str:
    return subprocess.run([*GIT, *args], cwd=repo, check=True, capture_output=True, text=True).stdout


def commit(repo: Path, message: str, **files: str | None) -> None:
    for name, text in files.items():
        if text is None:
            (repo / name).unlink()
        else:
            (repo / name).parent.mkdir(parents=True, exist_ok=True)
            (repo / name).write_text(text)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", message)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """`main` moves from A to B (a rule changes) while `paper/x`, cut at A, adds its page, renames a file and edits
    another; HEAD stays on `main`, the checkout where the check is run."""
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q", "-b", "main")
    commit(r, "A", **{"rule.txt": "old\n", "gone.txt": "x\n" * 30, "shared.txt": "1\n2\n3\n4\n5\n6\n7\n8\n"})
    git(r, "checkout", "-qb", "paper/x")
    commit(r, "paper", **{"page.md": "paper\n"})
    git(r, "mv", "gone.txt", "renamed.txt")
    commit(r, "rename", **{"shared.txt": "1\n2\n3\n4\n5\n6\n7\n8 paper\n"})
    git(r, "checkout", "-q", "main")
    commit(r, "B", **{"rule.txt": "new\n", "later.txt": "later\n", "shared.txt": "1 main\n2\n3\n4\n5\n6\n7\n8\n"})
    monkeypatch.setattr(check_paper_pr, "ROOT", r)
    return r


@pytest.mark.usefixtures("repo")
def test_the_tree_is_the_merge_git_would_make(tmp_path):
    tree = tmp_path / "tree"
    assert check_paper_pr.merged_tree("paper/x", tree) == (0, "")
    assert (tree / "rule.txt").read_text() == "new\n"  # main's change is there
    assert (tree / "later.txt").exists() and (tree / "page.md").read_text() == "paper\n"
    assert (tree / "shared.txt").read_text() == "1 main\n2\n3\n4\n5\n6\n7\n8 paper\n"  # an edit on both sides is merged
    assert (tree / "renamed.txt").exists() and not (
        tree / "gone.txt"
    ).exists()  # the rename does not leave the old file


def test_uncommitted_and_untracked_files_of_the_checkout_are_not_in_it(repo, tmp_path):
    (repo / "junk.txt").write_text("junk")
    (repo / "rule.txt").write_text("edited")
    tree = tmp_path / "tree"
    assert check_paper_pr.merged_tree("paper/x", tree) == (0, "")
    assert not (tree / "junk.txt").exists() and (tree / "rule.txt").read_text() == "new\n"


def test_a_conflict_is_a_failure_and_nothing_to_merge_is_not_a_pass(repo, monkeypatch, capsys):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr(check_paper_pr, "run", lambda *_args: 0)
    git(repo, "checkout", "-qb", "clash", "main~1")
    commit(repo, "clash", **{"rule.txt": "clash\n"})
    git(repo, "checkout", "-q", "main")
    assert check_paper_pr.main(["--merge", "clash"]) == 1
    assert "conflicts" in capsys.readouterr().err
    assert check_paper_pr.main(["--merge", "main"]) == 2  # main adds nothing to itself
    assert check_paper_pr.main(["--merge", "no-such-ref"]) == 1  # not checked, so not a pass
    assert check_paper_pr.main(["--merge", "conflicts-typo"]) == 1  # a name with "conflicts" in it is not a conflict
    assert check_paper_pr.main(["--bogus"]) == 2


def test_the_checks_run_in_the_merged_tree_and_the_checkout_is_left_alone(repo, monkeypatch, capsys):
    ran = []
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr(check_paper_pr, "run", lambda command, cwd: ran.append((command, cwd)) or 0)
    assert check_paper_pr.main(["--merge", "paper/x"]) == 0
    assert "Checking the merge of paper/x (" in capsys.readouterr().out
    trees = {cwd for _command, cwd in ran}
    assert len(trees) == 1 and repo not in trees
    assert any("check_docs.sh" in part for command, _ in ran for part in command)
    assert not any("check_pr_policy" in part for command, _ in ran for part in command)  # the workflow checks the PR
    assert (repo / "rule.txt").read_text() == "new\n" and not (repo / "page.md").exists()


def test_note_lines_of_a_step_are_repeated_at_the_end(tmp_path):
    check_paper_pr.NOTES.clear()
    script = (
        "print('a'); print('note: row I1 status a -> b, from X'); print('::notice::note: row A1 status c -> d, from Y')"
    )
    assert check_paper_pr.run([sys.executable, "-c", script], tmp_path) == 0
    assert check_paper_pr.NOTES == [
        "note: row I1 status a -> b, from X",
        "::notice::note: row A1 status c -> d, from Y",
    ]
    check_paper_pr.NOTES.clear()
