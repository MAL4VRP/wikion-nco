#!/usr/bin/env bash
# Generate everything the site reads from the wiki and the code: data.json, tips.json, link-data.json and the network drawings.
# None of it is committed. `npm run build`, `npm run dev` and `npm test` in frontend/site run this by themselves when the data is
# missing or old (frontend/site/scripts/data.mjs), so it rarely needs to be run by hand.
#
#   bash frontend/tools/build_data.sh              from the repository root; never writes to content/wiki/ or content/meta/
#   bash frontend/tools/build_data.sh --assemble   CI only: first assemble the wiki's derived files (content/meta/papers.json and the
#                                                  generated views), so a paper pull request is read as main will be after the merge
#
# Needs uv, Node, the repository's environment (torch, installed by uv) and Graphviz's `dot` on the PATH. torchview is pinned here
# and installed for the drawing step only.
set -euo pipefail
cd "$(dirname "$0")/../.."

TORCHVIEW=0.2.7

ASSEMBLE=no
if [[ "${1:-}" == "--assemble" ]]; then
  if [[ "${CI:-}" != "true" ]]; then
    echo "--assemble rewrites files in content/wiki/ and content/meta/, so it only runs in CI's throwaway checkout (CI=true)." >&2
    exit 2
  fi
  ASSEMBLE=yes
elif [[ $# -gt 0 ]]; then
  echo "usage: bash frontend/tools/build_data.sh [--assemble]" >&2
  exit 2
fi

command -v uv >/dev/null || { echo "\`uv\` is not on the PATH (https://docs.astral.sh/uv/getting-started/installation/)." >&2; exit 1; }
command -v perl >/dev/null || { echo "\`perl\` is not on the PATH." >&2; exit 1; }
command -v node >/dev/null || { echo "\`node\` is not on the PATH." >&2; exit 1; }
command -v dot >/dev/null || { echo "Graphviz's \`dot\` is not on the PATH (macOS: brew install graphviz; Ubuntu: apt-get install graphviz)." >&2; exit 1; }

source frontend/tools/lock.sh
hold_lock frontend/.data.lock              # one generation at a time: a second one waits here
# A run that waited may find its work done. Generating again would delete the drawings and rewrite the data under the other
# run's build, so it stops here. (Run by hand with nothing to wait for, it always generates.)
if [[ "$LOCK_WAITED" == yes && "$ASSEMBLE" == no && "$(node frontend/site/scripts/data.mjs state)" == current ]]; then
  echo "The other run has just made the data: nothing to do."
  exit 0
fi

rm -f frontend/site/src/data/stamp.json      # until every generator has succeeded, the data does not count as current

# Whether the files the wiki's checks read differ from the commit, as they were before anything here touches them; the site says so.
if changes="$(git status --porcelain -- content core nco tools tests wikion.yaml AGENTS.md ':(exclude,glob)**/.DS_Store' 2>/dev/null)"; then
  if [[ -n "$changes" ]]; then export SITE_DATA_UNCOMMITTED=yes; else export SITE_DATA_UNCOMMITTED=no; fi
else
  unset SITE_DATA_UNCOMMITTED      # not a git checkout: unknown
fi

export SITE_DATA_ASSEMBLED="$ASSEMBLE"

if [[ "$ASSEMBLE" == yes ]]; then
  echo "== assemble the wiki's derived files (this checkout only)"
  uv run --quiet --no-project --with pyyaml python tools/build_views.py --assemble
fi
# of the files as the generators are about to read them, so an edit made while they run leaves the data marked old
fingerprint="$(node frontend/site/scripts/data.mjs fingerprint)"

echo "== data.json (runs the wiki's checks too)"
uv run python frontend/tools/extract_data.py
echo "== tips.json"
uv run python frontend/tools/extract_tips.py
echo "== network drawings"
rm -f frontend/model-data/graphs/*.svg frontend/model-data/model-graphs.json   # no drawing survives from an older commit
uv run --with "torchview==${TORCHVIEW}" python frontend/tools/model_graphs.py
echo "== link-data.json"
uv run python frontend/tools/extract_links.py
node frontend/site/scripts/data.mjs stamp "$fingerprint"
