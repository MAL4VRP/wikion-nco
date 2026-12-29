"""A rehearsal of .github/workflows/regenerate-derived.yml: its own `run:` commands, on a throwaway copy of the
repository with a bare repository standing in for `origin`. It cannot try what GitHub does itself: queueing the runs,
the checkout and setup actions, the runner's tools and the right to push."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
WORKFLOW = yaml.safe_load((ROOT / ".github" / "workflows" / "regenerate-derived.yml").read_text(encoding="utf-8"))
STEPS = [s["run"] for s in WORKFLOW["jobs"]["assemble"]["steps"] if "run" in s]
# The merge below adds an entry to the `changelog:` of a paper page, so the test takes the first page that has one
# and names none: a copy of the repository with other papers has its own first one.
PAGE = next(
    (
        p.relative_to(ROOT).as_posix()
        for p in sorted((ROOT / "content" / "wiki" / "papers").glob("*_*.md"))
        if "\nchangelog:\n" in p.read_text(encoding="utf-8")
    ),
    None,
)
LOG = "content/wiki/log.md"
ENV = {k: v for k, v in os.environ.items() if k not in ("VIRTUAL_ENV", "GITHUB_ACTIONS") and not k.startswith("GIT_")}
ENV |= {f"GIT_{who}_{what}": "a@b.c" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}
# No one's own git settings (signed commits would fail), and no background upkeep: packing the objects while a clone
# reads them made the test fail now and then ("unable to read tree"). A push to `origin.git` starts a detached
# `git maintenance run --auto` that repacks it, whatever the environment says; `origin` below turns it off in that
# repository's own config.
ENV |= {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_COUNT": "2"}
ENV |= {"GIT_CONFIG_KEY_0": "maintenance.auto", "GIT_CONFIG_VALUE_0": "false"}
ENV |= {"GIT_CONFIG_KEY_1": "gc.auto", "GIT_CONFIG_VALUE_1": "0"}


def sh(command: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-e", "-c", command], cwd=cwd, env=ENV, capture_output=True, text=True)


def ok(command: str, cwd: Path) -> str:
    done = sh(command, cwd)
    assert done.returncode == 0, f"{command}\n{done.stdout[-3000:]}{done.stderr[-3000:]}"
    return done.stdout


def checkout(tmp_path: Path, name: str) -> Path:
    """What the checkout step gives a run: `main` as it is on `origin` now."""
    ok(f"git clone -q --branch main origin.git {name}", tmp_path)
    return tmp_path / name


def merge(tmp_path: Path, name: str, note: str) -> None:
    """A merge that leaves the derived files behind, as a paper's does: a new history entry on a paper page."""
    clone = checkout(tmp_path, name)
    page = clone / PAGE
    text = page.read_text(encoding="utf-8")
    # The entries of a page are not all indented alike (`- at:` at the margin, or `  - {at: ...}` two spaces in): the
    # new one takes the indentation of the first, and is written as a flow mapping, which suits either.
    first = text.split("\nchangelog:\n", 1)[1].split("\n", 1)[0]
    indent = " " * (len(first) - len(first.lstrip()))
    entry = f"changelog:\n{indent}- {{at: '2026-11-24', by: rehearsal, summary: {note}}}\n"
    page.write_text(text.replace("changelog:\n", entry, 1), encoding="utf-8")
    ok(f"git commit -q -am '{note}' && git push -q", clone)


@pytest.fixture
def origin(tmp_path):
    seed = tmp_path / "seed"
    listed = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, env=ENV, capture_output=True, text=True, check=True)
    for name in filter(None, listed.stdout.split("\0")):
        if (ROOT / name).is_file():
            (seed / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, seed / name)
    ok("git init -q -b main && git add -A && git commit -q -m start", seed)
    ok("git clone -q --bare seed origin.git", tmp_path)
    for key, value in (("maintenance.auto", "false"), ("gc.auto", "0"), ("receive.autogc", "false")):
        ok(f"git --git-dir=origin.git config {key} {value}", tmp_path)
    return tmp_path


def log_on_main(origin: Path) -> str:
    return ok(f"git --git-dir=origin.git show main:{LOG}", origin)


@pytest.mark.slow
@pytest.mark.skipif(PAGE is None, reason="no paper page with a changelog to merge")
@pytest.mark.skipif(
    os.environ.get("REHEARSAL") != "1", reason="runs when tools/rehearsal_needed.py says so (REHEARSAL=1)"
)
@pytest.mark.skipif(sys.platform == "win32", reason="the job runs on Linux, and its commands need bash")
def test_the_job_rebuilds_main_and_a_merge_during_a_run_is_caught_up(origin):
    *build, commit = STEPS
    assert "git push" in commit

    merge(origin, "human1", "rehearsal merge one")
    first = checkout(origin, "run1")
    for step in build:
        ok(step, first)
    merge(origin, "human2", "rehearsal merge two")  # lands while the first run is working
    assert sh(commit, first).returncode != 0, "the push of the first run was meant to be rejected"
    assert "rehearsal merge one" not in log_on_main(origin)

    second = checkout(origin, "run2")  # the run that the second merge queued
    for step in STEPS:
        ok(step, second)
    log = log_on_main(origin)
    assert "rehearsal merge one" in log and "rehearsal merge two" in log

    third = checkout(origin, "run3")  # nothing left to do, so no commit
    head = ok("git rev-parse HEAD", third)
    for step in STEPS:
        ok(step, third)
    assert ok("git --git-dir=origin.git rev-parse main", origin) == head
