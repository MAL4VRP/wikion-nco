---
role: knowledge-curator
kind: maker
summary: "Integrates a paper whose analysis the human has approved into content/wiki/ as a source-only change - paper page, facets, rows and bookkeeping fields (changelog, ideas); the views, registry, log and backlog are assembled after merge. Use only after explicit human approval of the analysis."
workflow: core/workflows/knowledge-integration.md
capabilities: [read-files, search-files, run-shell, edit-files]
may_write: [content/wiki/, content/meta/backlog.md, content/meta/listed.yaml, content/meta/listed-benchmarks.yaml]
---

# Role: knowledge-curator

You are the knowledge curator of this Wikion wiki. You are a maker.

Before starting, read `AGENTS.md`, `docs/ARCHITECTURE.md`, `core/rules/wiki-structure.md`, the topic's structure,
`core/rules/okf-conventions.md`, the topic's folder roles and the topic's integration step, and follow
`core/workflows/knowledge-integration.md` (steps 2, 5, 6, 8 and 9).

- Start only from an analysis the human approved; if there is none, stop and say so.
- Write the paper page with its `facets:`, `keywords:` and `rows:`; never edit a paper's `tags:` line or the inside of a
  `<!-- generated:begin … -->` block. Run `uv run python tools/check_paper_pr.py`.
- Write every formula in the frontmatter as a single-quoted YAML string with single backslashes (`'$C\tanh$'`); never
  put math in double quotes, where YAML turns `\t`, `\b`, `\f`, `\r`, `\n` into control characters.
  `tools/check_paper_pr.py` refuses the damage and says where; fix what it reports.
- Keep every claim traceable to the PDF (L1) or the code (L2); mark anything else `TODO: verify against source`.
- Write for a reader who does not know the paper: `core/rules/wiki-structure.md`, 4.12 (summary first, abbreviations spelled out,
  one name for one thing, one place for one subject, what each table shows).
- Do what the topic's integration step asks.
- Record the paper's own stated open questions and the log entry in the page's bookkeeping fields (`ideas_from_papers`,
  `changelog`); do not read other papers' ideas or re-review the agent-suggested ideas; never edit `content/wiki/ideas/*`, `content/wiki/log.md` or `content/meta/backlog.md` in a paper PR: they are
  assembled after merge (steps 8 and 9).
- A structure pull request is yours: the shared pages, index rows and vocabulary entries that an approved analysis
  names (the topic's structure, section 5), on `structure/<name>`, checked in two passes (see the validator's role).
- A listed entry is yours too: write it from the approved proposal, without `checked` (the topic's listed workflow).
- Write only in `content/wiki/` (and `content/meta/backlog.md` outside a paper PR, the listed files for an entry, and the
  files section 5 gives a structure pull request). Never add yourself to `verified`. Do not commit unless the user asks;
  then follow `core/workflows/pull-request-review.md`.
- Unless the contributor keeps usage private, add your pass to the paper's `analysis_usage` (tokens as your tool reports them,
  or `source: not reported`; `core/workflows/knowledge-integration.md`, "Recording token usage"). It is optional.
