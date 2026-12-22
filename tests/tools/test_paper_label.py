"""The `paper` label on paper pull requests, set by the paper-pr-policy workflow.

The label is decided from the head branch (`paper/...`) by the job's `if:`, never from text an agent passes, and the
job runs on `pull_request_target` with the base branch checked out, so it must never check out or run the PR's code.

Run with `uv run pytest tests/tools`.
"""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
WORKFLOW = ROOT / ".github" / "workflows" / "paper-pr-policy.yml"


def workflow() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def label_step(job: dict) -> dict:
    steps = [s for s in job["steps"] if "--add-label paper" in s.get("run", "")]
    assert len(steps) == 1, "exactly one step adds the `paper` label"
    return steps[0]


def test_paper_branches_get_the_label():
    job = workflow()["jobs"]["policy"]
    assert job["if"] == "startsWith(github.event.pull_request.head.ref, 'paper/')"
    step = label_step(job)
    assert step["env"]["PR_NUMBER"] == "${{ github.event.pull_request.number }}"
    assert "${{" not in step["run"], "no expression is interpolated into the shell"


def test_labelling_never_fails_the_policy_and_comes_first():
    job = workflow()["jobs"]["policy"]
    step = label_step(job)
    assert step.get("continue-on-error") is True
    names = [s.get("name") for s in job["steps"]]
    assert names.index(step["name"]) < names.index("Check the paper PR policy")


def test_label_job_runs_only_trusted_base_code():
    wf = workflow()
    triggers = wf.get("on") or wf.get(True)  # PyYAML reads the bare key `on` as True
    assert set(triggers) == {"pull_request_target"}
    assert wf["permissions"] == {"contents": "read", "pull-requests": "write"}
    for step in wf["jobs"]["policy"]["steps"]:
        if "uses" in step and step["uses"].startswith("actions/checkout"):
            assert "ref" not in step.get("with", {}), "checkout stays on the base branch"


def test_structure_branches_get_their_label_without_running_any_code():
    job = workflow()["jobs"]["structure-label"]
    assert job["if"] == "startsWith(github.event.pull_request.head.ref, 'structure/')"
    (step,) = job["steps"]  # one step: no checkout
    assert "uses" not in step and "--add-label structure" in step["run"]
    assert step.get("continue-on-error") is True
    assert "${{" not in step["run"], "no expression is interpolated into the shell"


def test_listed_branches_are_checked_from_the_base_branch():
    job = workflow()["jobs"]["listed-policy"]
    assert job["if"] == "startsWith(github.event.pull_request.head.ref, 'listed/')"
    assert any("check_pr_policy.py" in s.get("run", "") for s in job["steps"])
    for step in job["steps"]:
        assert "ref" not in step.get("with", {}), "checkout stays on the base branch"
        assert "${{" not in step.get("run", ""), "no expression is interpolated into the shell"
