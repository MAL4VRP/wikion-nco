"""Check a paper PR as main will see it after the merge.

A paper PR is source-only, so its page is checked on a throwaway tree where the derived files are first rebuilt, as
the regenerate-derived workflow will rebuild them. Nothing in the repository is checked out or written.

Usage:  uv run python tools/check_paper_pr.py [--merge REF]

Without `--merge` the tree is a copy of the checkout; with it, the merge of REF into HEAD as git makes it.
Exit 0: passed. Exit 1: a failed step, or a merge that cannot be made. Exit 2: nothing was checked.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
UV_PYTHON = ["uv", "run", "--quiet", "--no-project", "--with", "pyyaml", "python"]
BUILD = [*UV_PYTHON, "tools/build_views.py"]
NOT_COPIED = (".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".rumdl_cache", "*.pyc")
NOTES: list[str] = []
HINT = (
    "hint: run `uv run rumdl fmt content/wiki/papers/<key>.md` and commit; do not run the generator on a paper branch "
    "(core/workflows/pull-request-review.md)."
)


def run(command: list[str], cwd: Path) -> int:
    """Echo and run a command, stream its output, keep its `note:` lines in NOTES and return its exit code."""
    print("+ " + " ".join(command), flush=True)
    try:
        process = subprocess.Popen(
            command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace"
        )
    except OSError as error:
        print(error, flush=True)
        return 127
    with process:
        for line in process.stdout:
            print(line, end="", flush=True)
            if line.startswith(("note:", "::notice::note:")):
                NOTES.append(line.rstrip("\n"))
    return process.returncode


def rumdl() -> list[str]:
    """The command of the pinned rumdl: the one installed next to this Python, else through uvx."""
    installed = shutil.which("rumdl", path=str(Path(sys.executable).parent))
    if installed:
        return [installed]
    pin = re.search(r'"rumdl==([^"]+)"', (ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    if not pin:
        raise SystemExit("pyproject.toml does not pin rumdl (`rumdl==<version>`)")
    return ["uvx", f"rumdl=={pin.group(1)}"]


def step_name(command: list[str], md: list[str]) -> str:
    """A command without its launcher, the same on every machine."""
    if command[: len(md)] == md:
        return " ".join(["rumdl", *command[len(md) :]])
    for launcher in (UV_PYTHON, [sys.executable]):
        if command[: len(launcher)] == launcher:
            return " ".join(command[len(launcher) :])
    return " ".join(command)


def git(*args: str) -> subprocess.CompletedProcess:
    """Run git in ROOT and capture what it says."""
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")


def merged_tree(ref: str, dest: Path) -> tuple[int, str]:
    """Extract into `dest` the merge of `ref` into HEAD. Returns (exit code, why), (0, "") when it is there."""
    commits = []
    for name in ("HEAD", ref):
        found = git("rev-parse", "--verify", "--quiet", "--end-of-options", f"{name}^{{commit}}")
        if found.returncode:
            return 1, f"Cannot merge: {name} is not a commit of this repository (fetch it first?)."
        commits.append(found.stdout.strip())
    head, other = commits
    merge = git("merge-tree", "--write-tree", head, other)
    if merge.returncode == 1:
        listing = merge.stdout.split("\n", 1)[-1].strip()
        return 1, f"Merging {ref} into HEAD conflicts:\n{listing}"
    if merge.returncode:
        return 1, f"Cannot merge {ref} into HEAD (git 2.38 or newer is needed): {merge.stderr.strip()}"
    tree = merge.stdout.split("\n", 1)[0]
    if tree == git("rev-parse", f"{head}^{{tree}}").stdout.strip():
        return 2, f"Nothing to check: merging {ref} adds nothing to HEAD."
    with tempfile.TemporaryDirectory() as folder:
        archive = Path(folder) / "tree.tar"
        packed = git("archive", "--format=tar", f"--output={archive}", tree)
        if packed.returncode:
            return 1, f"Cannot extract the merged tree: {packed.stderr.strip()}"
        with tarfile.open(archive) as tar:
            tar.extractall(dest, filter="data")
    print(f"Checking the merge of {ref} ({other}) into HEAD ({head}).", flush=True)
    return 0, ""


def finish(failed: str | None = None) -> int:
    """Repeat the notes, then give the result."""
    if NOTES:
        print("\n".join(["Read before merging:", *NOTES]))
    sys.stdout.flush()
    if failed:
        print(f"Paper PR check FAILED at: {failed}", file=sys.stderr)
        return 1
    print("Paper PR source check passed.")
    return 0


def main(args: list[str] | None = None) -> int:
    """Run the check; `args` are the command-line arguments."""
    args = list(args or [])
    if args and not (len(args) == 2 and args[0] == "--merge" and not args[1].startswith("-")):
        print("usage: check_paper_pr.py [--merge REF]", file=sys.stderr)
        return 2
    if not shutil.which("uv"):
        print("check_paper_pr.py needs `uv` on PATH (https://docs.astral.sh/uv/).", file=sys.stderr)
        return 1
    ref = args[1] if args else None
    md = rumdl()
    NOTES.clear()
    # Skipped in CI and with --merge: the paper-pr-policy workflow checks the PR's file list there.
    if ref is None and not os.environ.get("GITHUB_ACTIONS") and (ROOT / ".git").exists():
        policy = [sys.executable, "tools/check_pr_policy.py"]
        if run(policy, ROOT):
            return finish(step_name(policy, md))
    with tempfile.TemporaryDirectory() as folder:
        tree = Path(folder) / "tree"
        if ref is not None:
            code, why = merged_tree(ref, tree)
            if code:
                print(why, file=sys.stderr)
                return code
        for command in (
            [*md, "check", "--no-cache", "content/wiki"],
            [*md, "fmt", "--check", "--no-cache", "content/wiki"],
        ):
            if run(command, ROOT if ref is None else tree):
                print(HINT, flush=True)
                return finish(step_name(command, md))
        if ref is None:
            shutil.copytree(ROOT, tree, symlinks=True, ignore=shutil.ignore_patterns(*NOT_COPIED))
        for command in (
            [*BUILD, "--assemble"],
            [*md, "fmt", "--quiet", "--no-cache", "content/wiki"],
            BUILD,
            ["bash", "tests/check_docs.sh"],
            [*md, "fmt", "--check", "--no-cache", "content/wiki"],
            [*UV_PYTHON, "tools/check_sources.py"],
        ):
            if run(command, tree):
                return finish(step_name(command, md))
    return finish()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
