"""Print `1` if the change in this checkout touches what the rebuild workflow relies on, else `0`.

    uv run python tools/rehearsal_needed.py

The list of paths is the `paths` of .github/workflows/rehearsal.yml, so that a pull request and this command agree.
The change is the working tree against the merge base with `origin/main`, untracked files included. With no
`origin/main`, or no repository, the answer is `1`, the safe one. tools/check_all.sh uses it to decide whether to run
tests/tools/test_regenerate_rehearsal.py.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
WORKFLOW = ROOT / ".github" / "workflows" / "rehearsal.yml"


def watched() -> list[str]:
    on = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))[True]  # YAML reads `on` as true
    return on["pull_request"]["paths"]


def matches(path: str, pattern: str) -> bool:
    return path.startswith(pattern[:-2]) if pattern.endswith("/**") else path == pattern


def git(*args: str) -> list[str]:
    done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True)
    return done.stdout.split("\n")


def changed() -> list[str] | None:
    """The changed paths, or None when there is nothing to compare with."""
    try:
        base = git("merge-base", "HEAD", "origin/main")[0]
        return [
            p
            for p in git("diff", "--name-only", "--no-renames", base) + git("ls-files", "-o", "--exclude-standard")
            if p
        ]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def needed(paths: list[str] | None, patterns: list[str]) -> bool:
    return paths is None or any(matches(p, pattern) for p in paths for pattern in patterns)


if __name__ == "__main__":
    print(int(needed(changed(), watched())))
