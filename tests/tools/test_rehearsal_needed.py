"""tools/rehearsal_needed.py decides whether the rebuild workflow is rehearsed. The list of paths it reads must
cover what the workflow's commands name, or a change to one of them would skip the rehearsal."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
sys.path.insert(0, str(ROOT / "tools"))
import rehearsal_needed as rn  # noqa: E402

PATTERNS = rn.watched()


def test_a_change_to_what_the_workflow_relies_on_needs_the_rehearsal():
    for path in ("tools/build_views.py", "nco/tools/build_views.py", "tests/check_docs.sh", "uv.lock", "wikion.yaml"):
        assert rn.needed([path], PATTERNS), path


def test_a_change_to_content_does_not():
    for path in ("content/wiki/papers/AM_Kool_2019.md", "content/code/AM_Kool_2019/model.py", "docs/ARCHITECTURE.md"):
        assert not rn.needed([path], PATTERNS), path
    assert not rn.needed([], PATTERNS)


def test_with_nothing_to_compare_with_it_is_needed():
    assert rn.needed(None, PATTERNS)


def test_the_paths_cover_every_file_the_workflow_commands_name():
    workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "regenerate-derived.yml").read_text(encoding="utf-8"))
    commands = "\n".join(s["run"] for s in workflow["jobs"]["assemble"]["steps"] if "run" in s)
    named = set(re.findall(r"\b(?:tools|tests|nco|core)/[\w./-]+\.(?:py|sh|yaml)\b", commands))
    assert named, "no file found in the commands, so nothing was checked"
    assert not [n for n in sorted(named) if not rn.needed([n], PATTERNS)]
    assert rn.needed([".github/workflows/regenerate-derived.yml"], PATTERNS)


def test_every_path_is_a_folder_or_an_existing_file():
    """The matcher knows `folder/**` and file names only; another glob would work on GitHub and never match here."""
    for pattern in PATTERNS:
        assert pattern.endswith("/**") or (ROOT / pattern).is_file(), pattern


def test_a_file_moved_out_of_a_watched_path_counts(tmp_path, monkeypatch):
    def git(*args):
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=tmp_path, check=True, capture_output=True
        )

    git("init", "-q", "-b", "main")
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "x.py").write_text("print(1)\n" * 20)
    git("add", "-A")
    git("commit", "-qm", "a")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    git("mv", "tools/x.py", "y.py")
    monkeypatch.setattr(rn, "ROOT", tmp_path)
    assert rn.changed() == ["tools/x.py", "y.py"] and rn.needed(rn.changed(), PATTERNS)
