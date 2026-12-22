# Agent roles

The canonical definitions of the agent roles, **independent of any agent tool or service**; the topic's own stage may
add roles of its own. Each file states the role, whether it is a maker or the checker, the workflow it follows, the
capabilities it needs, what it may write, and its instructions. The rules themselves live in `AGENTS.md`, `core/rules/`,
`core/workflows/` and the files listed under "Topic parts" in `AGENTS.md`; a role
file only points to them.

| Role | Kind | Workflow | May write |
|---|---|---|---|
| [research-analyst](research-analyst.md) | maker | [paper-analysis.md](../workflows/paper-analysis.md) | the paper's status in `content/meta/backlog.md` |
| [literature-reviewer](literature-reviewer.md) | maker | [paper-analysis.md](../workflows/paper-analysis.md) | `content/meta/backlog.md`; review pages and `content/wiki/ideas/from-papers.md` after approval |
| [knowledge-curator](knowledge-curator.md) | maker | [knowledge-integration.md](../workflows/knowledge-integration.md) | `content/wiki/`, `content/meta/backlog.md`, the listed files |
| [scientific-validator](scientific-validator.md) | checker | [pull-request-review.md](../workflows/pull-request-review.md) | no repository file; it reports the exact metadata the author applies |
| [paper-pipeliner](paper-pipeliner.md) | orchestrator | the workflows in order, with the topic's own stage | what the role it is playing may write; never `verified` on its own work |

The roles of the topic's own stage are listed with it.

## Format

```yaml
---
role: knowledge-curator              # the role's name, used in workflows and in `verified` (#role)
kind: maker                          # maker | checker | orchestrator
summary: "…"                         # when to use the role
workflow: core/workflows/…           # the workflow it follows
capabilities: [read-files, search-files, run-shell, edit-files, web-fetch, web-search, delegate]   # generic, not tool names
may_write: [content/wiki/, content/meta/backlog.md]  # write limits the role follows
---
# Role: … (instructions)
```

## Using a role with a given tool

A tool binds a role through a **thin adapter**: a file in the tool's own format whose only content is the tool's
settings and the instruction to follow the role file (`core/agents/<role>.md`, or the file that the topic's own stage
names). An adapter never restates rules, so the role is defined once and every tool stays in sync. Adapters live in the
tool's own folder, are local to whoever uses that tool, and are not part of the rules.

- **Tool bindings:** each tool follows its own adapter convention. The format, paths, capability mapping and
  permissions of each binding live in that tool's guide under [`docs/guides/`](../../docs/guides/README.md), never in a
  canonical role or workflow file; every adapter only points to its role file.
- **Orchestrators:** the [paper-pipeliner](paper-pipeliner.md) role chains analysis → human approval → integration → the
  topic's own stage → validation, as long as its adapter only points to the role and workflow files. Validation always
  runs in a context separate from the one that wrote the page (a sub-agent or a separate session, as `paper-pipeliner.md`
  stage 4 says); since the checker is report-only, delegating to it cannot change a file.
- **Any tool that reads `AGENTS.md`** (Codex, Gemini CLI, Cursor, …): no adapter needed; ask the agent to take a role
  by name, e.g. "act as `knowledge-curator`".
- **A single session without sub-agents** may take every role in turn, following the same workflows, but never
  validates (`verified`) a page it wrote.

Tools restrict capabilities differently, and some can narrow writes by path but not to a YAML field or a
Markdown section: `may_write` remains a rule the role follows, enforced by tool permissions where possible, by
`tests/check_docs.sh` and by the review of the pull request. The checker therefore reports metadata instead of
writing it.
