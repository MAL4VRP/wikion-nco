"""The workflow that rebuilds the derived files after a merge (.github/workflows/regenerate-derived.yml) runs only on
`main`, where nothing tries it before the merge. Two quick merges could lose a rebuild, and what it committed
was never checked."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
WORKFLOW = yaml.safe_load((ROOT / ".github" / "workflows" / "regenerate-derived.yml").read_text(encoding="utf-8"))
JOB = WORKFLOW["jobs"]["assemble"]


def test_one_rebuild_runs_at_a_time_and_ends():
    assert WORKFLOW["concurrency"] == {"group": "regenerate-derived", "cancel-in-progress": False}
    assert 0 < JOB["timeout-minutes"] <= 30


def test_a_run_starts_from_the_latest_main():
    checkout = next(s for s in JOB["steps"] if s.get("uses", "").startswith("actions/checkout@"))
    assert checkout["with"]["ref"] == "main"


def test_the_rebuilt_wiki_is_checked_before_it_is_committed():
    runs = [s.get("run", "") for s in JOB["steps"]]
    check = next(i for i, r in enumerate(runs) if r.strip() == "bash tests/check_docs.sh")
    commit = next(i for i, r in enumerate(runs) if "git commit" in r)
    assembled = max(i for i, r in enumerate(runs) if "tools/build_views.py" in r)
    assert assembled < check < commit
    assert "if" not in JOB["steps"][check] and not JOB["steps"][check].get("continue-on-error")
