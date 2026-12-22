"""tools/build_views.py is the command that rules, checks and workflows name: it starts the topic's builder from any
folder, and the workflow that runs only on `main` runs the commands the comparison runs."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from nco.tools import build_views as builder

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
COMMAND = ROOT / "tools" / "build_views.py"


def run(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(COMMAND), *args], cwd=cwd, capture_output=True, text=True, timeout=120)


def test_the_command_starts_the_topics_builder_from_another_folder(tmp_path):
    done = run("--shell-vocabulary", cwd=tmp_path)
    assert done.returncode == 0, done.stderr
    assert done.stdout == builder.shell_vocabulary() != ""


@pytest.mark.parametrize("option", ["--check", "--assemble", "--todo", "--trust-report", "--shell-vocabulary"])
def test_the_command_offers_every_option(tmp_path, option):
    done = run("--help", cwd=tmp_path)
    assert done.returncode == 0 and option in done.stdout, done.stderr


def test_the_command_exits_with_the_builders_status(tmp_path):
    """tests/check_docs.sh takes a status of 0 as "the views are current": the builder's status must reach it."""
    done = run("--todo", "No_Such_Paper_2000", cwd=tmp_path)
    assert done.returncode == 1, done.stdout + done.stderr
    assert "No_Such_Paper_2000" in done.stdout + done.stderr


def test_the_command_refuses_an_unknown_option(tmp_path):
    assert run("--no-such-option", cwd=tmp_path).returncode != 0
