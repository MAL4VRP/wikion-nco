# OpenCode setup

OpenCode is optional: it reads `AGENTS.md` and can take any role by name. Which model service it connects to decides
whether its use is accepted: see [RIGHTS.md](../../RIGHTS.md#ai-services).

Written for OpenCode 1.x configuration (`permission`, an `agents/` folder); not re-tested since the template was removed. No template is versioned in this repository. Write the adapters locally, in `.opencode/` (ignored by git; never commit
it), from the mapping below. Set the model and any local PDF path in your own configuration. OpenCode loads its
configuration at startup, so restart it after changing an agent or `opencode.jsonc`.

## Adapters

Write one file per role, `.opencode/agents/<role>.md`, with:

- frontmatter: a `description` (the role's `summary`), a `mode` (`subagent` for a role you want to run in a fresh
  context, which the validator must), and `permission` rules that approximate the role's `may_write` (below);
- body: "Follow `core/agents/<role>.md`." (for the code roles, "Follow `nco/agents/<role>.md`.")

A role file never needs restating: the adapter only points to it. The roles are listed in
[`core/agents/`](../../core/agents/README.md) and [`nco/agents/`](../../nco/agents).

## Permissions

OpenCode uses the last matching rule. Approximate what the repository's rules ask of every role:

- shell commands ask first, except `git status`, `git diff` and `git log`;
- `git merge`, `gh pr merge`, `gh pr create` and every `git push` are denied. This is stricter than `AGENTS.md`, "Git",
  which lets an agent push a `paper/<key>` or `benchmark/<key>` branch: push and open the pull request yourself;
- directories outside the project ask first.

For `scientific-validator`, which has no `edit-files` capability: no `edit` (this also covers OpenCode's write and
patch tools), no delegation, no shell except the three Git inspection commands, and among those any `--output` or
redirect (`>`) denied, since `git diff --output=<file>` would write a file. It returns the report of its role file and
the author applies the proposed entries.

Path permissions cannot restrict an edit to a field of the frontmatter or a section of a page, so `may_write` stays a
rule the role follows. It is checked by `tests/check_docs.sh`, `tools/check_paper_pr.py` and the review of the pull
request.

## Orchestration

The main session can play `paper-pipeliner` and hand each stage, including validation, to the role's sub-agent (a
separate context, as `core/agents/paper-pipeliner.md` stage 4 requires). As a sub-agent, `paper-pipeliner` plays the
roles in turn and leaves validation to a separate run.
