"""Three lists say what the site's data is made from: the paths that start its workflow (.github/workflows/site.yml),
the files whose fingerprint marks the data old (`INPUTS` in frontend/site/scripts/data.mjs) and the files whose
uncommitted changes the site reports (frontend/tools/build_data.sh). A file left out of one fails nothing by itself."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from tests.tools.test_check_docs_halves import READ  # what the wiki's checks read; the site shows their results

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
# What the data generators run beside what the checks read.
GENERATORS = ("frontend/tools", "pyproject.toml", "uv.lock")
# What the workflow must start on besides the inputs: the whole site, and the workflow itself.
ALWAYS = ("frontend", ".github/workflows/site.yml")
# Inputs that do not start the site's workflow, each with its reason.
NO_RUN = {"AGENTS.md": "only the wiki's checks read it, and checks.yml runs them on every pull request"}


def entries(array: str) -> list[str]:
    """The quoted names of a JavaScript array's inside, without those commented out."""
    return re.findall(r"'([^']+)'", re.sub(r"//[^\n]*", "", array))


def lists() -> tuple[list[str], list[str], list[str], list[str]]:
    """The workflow's paths on a push and on a pull request, the fingerprint's inputs and the reported files."""
    on = yaml.safe_load((ROOT / ".github/workflows/site.yml").read_text(encoding="utf-8"))[True]  # YAML reads `on` so
    script = (ROOT / "frontend/site/scripts/data.mjs").read_text(encoding="utf-8")
    inputs = entries(re.search(r"(?s)export const INPUTS = \[(.*?)\];", script).group(1))
    build = (ROOT / "frontend/tools/build_data.sh").read_text(encoding="utf-8")
    reported = re.search(r"git status --porcelain -- (.*?) ':\(exclude", build).group(1).split()
    return on["push"]["paths"], on["pull_request"]["paths"], inputs, reported


def starts(name: str, paths: list[str]) -> bool:
    return name in paths or any(p.endswith("/**") and f"{name}/".startswith(p[:-2]) for p in paths)


def faults(push: list[str], pull: list[str], inputs: list[str], reported: list[str], read: tuple) -> list[str]:
    found = [] if push == pull else ["site.yml: a push and a pull request are filtered differently"]
    hashed = [*inputs, *(f"{n}/**" for n in inputs)]  # an input folder covers what is in it
    found += [f"data.mjs: {n} is missing" for n in sorted({*read, *GENERATORS, *reported}) if not starts(n, hashed)]
    found += [f"build_data.sh: {n} is missing" for n in read if n not in reported]
    run = [*(n for n in inputs if n not in NO_RUN), *ALWAYS]
    found += [f"site.yml: {n} does not start it" for n in run if not starts(n, push)]
    return found


def test_the_three_lists_name_what_the_site_is_made_from():
    assert faults(*lists(), READ) == []


def test_every_name_in_the_lists_exists():
    push, pull, inputs, reported = lists()
    names = {*inputs, *reported, *(p.removesuffix("/**") for p in push + pull)}
    assert sorted(n for n in names if not (ROOT / n).exists()) == []
    assert sorted(p for p in {*push, *pull} if (ROOT / p).is_dir()) == [], "a folder starts the workflow as `folder/**`"


MADE_FROM = ["content", *GENERATORS]
PATHS = ["content/**", "frontend/**", "pyproject.toml", "uv.lock", ".github/workflows/site.yml"]


@pytest.mark.parametrize(
    ("push", "pull", "inputs", "reported", "found"),
    [
        (PATHS, PATHS, MADE_FROM, ["content"], []),
        (PATHS, PATHS[1:], MADE_FROM, ["content"], ["site.yml: a push and a pull request are filtered differently"]),
        (PATHS, PATHS, MADE_FROM[1:], [], ["data.mjs: content is missing", "build_data.sh: content is missing"]),
        (PATHS, PATHS, MADE_FROM, ["content", "notes"], ["data.mjs: notes is missing"]),
        (PATHS, PATHS, MADE_FROM, ["content", "content/wiki/papers"], []),
        (PATHS[1:], PATHS[1:], MADE_FROM, ["content"], ["site.yml: content does not start it"]),
        (PATHS, PATHS, [*MADE_FROM, "AGENTS.md"], ["content"], []),
        (PATHS[:-1], PATHS[:-1], MADE_FROM, ["content"], ["site.yml: .github/workflows/site.yml does not start it"]),
        (
            ["frontend/tools/**", PATHS[0], *PATHS[2:]],
            ["frontend/tools/**", PATHS[0], *PATHS[2:]],
            MADE_FROM,
            ["content"],
            ["site.yml: frontend does not start it"],
        ),
    ],
    ids=[
        "complete",
        "two filters",
        "an input left out",
        "reported only",
        "inside an input",
        "no run",
        "the exception",
        "not itself",
        "part of the site",
    ],
)
def test_a_file_left_out_of_a_list_is_found(push, pull, inputs, reported, found):
    assert faults(push, pull, inputs, reported, ("content",)) == found


def test_a_commented_out_input_does_not_count():
    assert entries("'wiki', // 'code',\n  // 'meta',\n  'frontend/tools'") == ["wiki", "frontend/tools"]
