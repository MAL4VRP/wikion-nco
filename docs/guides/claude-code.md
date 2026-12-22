# Claude Code setup

Claude Code is optional: it reads `AGENTS.md` (through `CLAUDE.md`) and can take any role by name. Sub-agent
adapters only make the roles selectable with their own tools.

## Adapters

Write one local file per role, `.claude/agents/<role>.md` (ignored by git), with:

- frontmatter `name` (the role), `description` (the role's `summary`), `model: inherit` and `tools`, mapped from the
  role's `capabilities`:

  | Capability | Tools |
  |---|---|
  | read-files | Read |
  | search-files | Grep, Glob |
  | run-shell | Bash |
  | edit-files | Edit, Write |
  | web-fetch | WebFetch |
  | web-search | WebSearch |
  | delegate | none: only the main session can start sub-agents |

- body: "Follow `core/agents/<role>.md`." (for the code roles, "Follow `nco/agents/<role>.md`.")

The `scientific-validator` has no `edit-files`, so its adapter gets no Edit or Write: it returns the report of its
role file and the author applies the proposed entries.

## Orchestration

The main session can play `paper-pipeliner` and delegate each stage, including validation, to the role's sub-agent
(a separate context, as `core/agents/paper-pipeliner.md` stage 4 requires). As a sub-agent, `paper-pipeliner` plays
the roles in turn and leaves validation to a separate run.

Claude Code restricts tools, not paths: `may_write` is a rule the role follows, checked by `tests/check_docs.sh`,
`tools/check_paper_pr.py` and the review of the pull request.
