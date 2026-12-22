#!/usr/bin/env bash
# Run every check of the repository in one command (docs/ARCHITECTURE.md, section "Checks").
# Usage: bash tools/check_all.sh [--full]   (--full also runs the short training runs of nco/tests/test_code.py)
set -u
ROOT="$(cd "$(dirname "$0")" && { while [ ! -f wikion.yaml ] && [ "$PWD" != "$(cd .. && pwd)" ]; do cd .. || break; done; [ -f wikion.yaml ] && pwd; })" || { echo "$0: no wikion.yaml in or above its folder" >&2; exit 1; }
cd "$ROOT" || exit 1
status=0
step() { printf '\n== %s\n' "$1"; shift; "$@" || { printf 'FAILED: %s\n' "$*"; status=1; }; }

step "Environment (uv sync)" uv sync --quiet
step "Wiki consistency and generated views (tests/check_docs.sh)" bash tests/check_docs.sh
step "Markdown lint (rumdl check, files from .rumdl.toml)" uv run rumdl check --no-cache
step "Markdown format (rumdl fmt --check)" uv run rumdl fmt --check --no-cache
step "Records of sources (tools/check_sources.py)" uv run python tools/check_sources.py
step "Code rules (nco/tools/validate_code.py)" uv run python nco/tools/validate_code.py
step "Lint (ruff)" uv run ruff check
step "Format (ruff format --check)" uv run ruff format --check
# The rehearsal of the rebuild workflow (about 90 s) runs only when the change touches what that workflow relies on
REHEARSAL=$(uv run python tools/rehearsal_needed.py 2>/dev/null || echo 1)
export REHEARSAL
if [ "${1:-}" = "--full" ]; then
  step "Tests, including short training runs (pytest; rehearsal of the rebuild: $REHEARSAL)" uv run pytest -q
else
  step "Fast tests (pytest -m 'not slow')" uv run pytest -q -m "not slow"
  # marked slow, so only the full run has it, unless the change calls for it
  [ "$REHEARSAL" = "1" ] && step "Rehearsal of the rebuild after a merge" uv run pytest -q tests/tools/test_regenerate_rehearsal.py
fi

[ $status -eq 0 ] && printf '\nAll checks passed.\n' || printf '\nSome checks FAILED.\n'
exit $status
