#!/usr/bin/env bash
# Consistency checks for the content/wiki/ paper registry and link policy (see AGENTS.md, core/rules/okf-conventions.md and tests/README.md).
# Usage (from the repo root or anywhere):  bash tests/check_docs.sh
# Needs bash, grep, sort, uniq and perl, plus uv for the generated views and the vocabulary. Exits 1 if any check fails.
# The checks are in core/tools/check_wiki.sh (any Wikion) and nco/tools/check_topic.sh (this wiki's topic); this command
# runs them in one list.
set -u
ROOT="$(cd "$(dirname "$0")" && { while [ ! -f wikion.yaml ] && [ "$PWD" != "$(cd .. && pwd)" ]; do cd .. || break; done; [ -f wikion.yaml ] && pwd; })" || { echo "$0: no wikion.yaml in or above its folder" >&2; exit 1; }
. "$ROOT/core/tools/check_wiki.sh" || { echo "$0: core/tools/check_wiki.sh could not be read" >&2; exit 2; }
. "$ROOT/nco/tools/check_topic.sh" || { echo "$0: nco/tools/check_topic.sh could not be read" >&2; exit 2; }
core_setup "$ROOT"
topic_setup

run check_registry_lists
run check_backlog_scope
run check_registry_pages
run check_review_registry
run check_review_pages
run check_benchmark_pages
run check_bibtex
run check_categories
run check_components
run check_training
run check_inference
run check_agent_ideas
run check_problems
run check_methods
run check_generated_views
run check_code
run check_okf
run check_log_entries
run check_tool_paths AGENTS.md core/agents core/rules core/workflows nco/agents nco/rules nco/workflows
run check_trust
run check_links
run check_tables
run check_math
run check_writing
summary
exit $fail
