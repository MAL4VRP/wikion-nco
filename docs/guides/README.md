# Tool guides

Optional, per-tool setup for binding the canonical roles of [`core/agents/`](../../core/agents/README.md) and
`nco/agents/` to a given agent tool. A guide never restates a rule: it only says how the tool's adapters point to the
role files and which local permissions approximate each role's `may_write`. Every rule stays in `AGENTS.md`,
`core/agents/`, `core/workflows/`, `core/rules/`, `nco/rules/`, `nco/agents/` and
`nco/workflows/`; a tool without a guide needs no setup beyond reading `AGENTS.md`.

| Tool | Guide | Versioned template |
|---|---|---|
| Claude Code | [claude-code.md](claude-code.md) | none (adapters are written locally from the mapping) |
| OpenCode | [opencode.md](opencode.md) | none (adapters are written locally from the mapping) |
| Codex, Gemini CLI, Cursor, … | none | none: ask the agent to "act as `<role>`" |

Adapter folders (`.claude/`, `.opencode/`, …) stay local and ignored by git.
