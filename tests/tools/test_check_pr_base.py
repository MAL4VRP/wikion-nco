"""Tests of tools/check_pr_base.py and its workflow: reviewed work must reach main.

Run with `uv run pytest tests/tools`.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
_spec = importlib.util.spec_from_file_location("check_pr_base", ROOT / "tools" / "check_pr_base.py")
cpb = importlib.util.module_from_spec(_spec)
sys.modules["check_pr_base"] = cpb  # dataclasses look their module up in sys.modules
_spec.loader.exec_module(cpb)
WORKFLOW = ROOT / ".github" / "workflows" / "pr-base.yml"


@pytest.mark.parametrize(
    "base, head_ref, merged, on_main, level",
    [
        ("main", "fix/x", False, None, "ok"),
        ("main", "paper/AM_Kool_2019", False, None, "ok"),
        ("fix/a", "fix/b", False, None, "warning"),  # stacked: retarget before merging
        ("fix/a", "paper/AM_Kool_2019", False, None, "error"),  # a paper PR must target main
        ("main", "fix/x", True, True, "ok"),
        ("fix/a", "fix/b", True, True, "ok"),  # stacked, but the base already reached main
        ("fix/a", "fix/b", True, False, "error"),  # merged off main
        ("fix/a", "paper/AM_Kool_2019", True, False, "error"),
    ],
)
def test_judge(base, head_ref, merged, on_main, level):
    assert cpb.judge(base, head_ref, merged, on_main).level == level


def test_no_branch_is_excepted_from_targeting_main():
    """The exception that the reorganization needed is gone."""
    assert not hasattr(cpb, "COLLECTING") and not hasattr(cpb, "collects")


def test_error_message_names_the_follow_up():
    message = cpb.judge("fix/a", "fix/b", True, False).message
    assert "follow-up PR" in message and "keep its issue open" in message


def audit(monkeypatch, capsys, prs, branches):
    """Run the audit on made-up merged PRs; `branches` says which commits each branch of origin holds."""

    def run(argv, **_kwargs):
        if argv[0] == "gh":
            assert "headRefName" in argv[-1]
            return subprocess.CompletedProcess(argv, 0, json.dumps(prs), "")
        sha, branch = argv[-2], argv[-1].removeprefix("origin/")
        return subprocess.CompletedProcess(argv, 0 if sha in branches.get(branch, ()) else 1)

    monkeypatch.setattr(cpb.subprocess, "run", run)
    return cpb.audit(50), capsys.readouterr().out


def pr(number, base, head, sha):
    return {"number": number, "baseRefName": base, "headRefName": head, "headRefOid": sha}


@pytest.mark.parametrize(
    "merged, branches",
    [
        (pr(1, "fix/a", "fix/b", "aaa"), {}),  # the base is gone and main does not have the commit
        (pr(1, "fix/a", "fix/b", "aaa"), {"fix/a": ["aaa"]}),  # the base has it, main does not
        (pr(1, "fix/a", "paper/AM_Kool_2019", "aaa"), {"fix/a": ["aaa"]}),
    ],
)
def test_audit_lists_work_that_does_not_reach_main(monkeypatch, capsys, merged, branches):
    status, out = audit(monkeypatch, capsys, [merged], branches)
    assert status == 1, out
    assert "1 merged PR(s) whose commits are not on main" in out
    assert "waiting" not in out


def test_audit_is_silent_about_work_that_main_has(monkeypatch, capsys):
    status, out = audit(monkeypatch, capsys, [pr(1, "fix/a", "fix/b", "aaa")], {"main": ["aaa"]})
    assert status == 0, out
    assert "0 merged PR(s)" in out


def workflow() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def test_workflow_triggers_and_permissions():
    wf = workflow()
    on = wf.get("on", wf.get(True))  # PyYAML reads the key `on` as True
    assert {"opened", "edited", "synchronize", "reopened", "closed"} <= set(on["pull_request"]["types"])
    assert "pull_request_target" not in on
    assert wf["permissions"] == {"contents": "read", "pull-requests": "write"}
    job = wf["jobs"]["base"]
    assert job["timeout-minutes"] <= 10
    checkout = next(s for s in job["steps"] if str(s.get("uses", "")).startswith("actions/checkout"))
    assert checkout["with"]["fetch-depth"] == 0  # merge-base needs the history of main


def test_workflow_never_interpolates_untrusted_text():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "pull_request.title" not in text and "pull_request.body" not in text
    for step in workflow()["jobs"]["base"]["steps"]:
        assert "${{" not in step.get("run", ""), step  # event values reach the shell only through env
