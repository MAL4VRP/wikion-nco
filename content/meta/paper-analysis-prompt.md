---
type: note
title: Paper pipeline prompts
description: "The messages a human sends to have one paper processed (the request that opens the human gate, and the approval that lets the pipeline continue) and to list a paper. The steps themselves live in core/agents/paper-pipeliner.md and the workflows it names."
section: meta
tags: [prompt, papers, workflow]
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T09:50:33+00:00 }
---

# Prompts: process one paper

Agents may only add papers to the backlog ([`content/meta/backlog.md`](backlog.md)). Sending the first message below is the
**explicit human request** that lets an agent process a paper (`core/workflows/paper-analysis.md`, "Human gate").

These prompts deliberately contain **no steps**: the agent takes them from
[`core/agents/paper-pipeliner.md`](../../core/agents/paper-pipeliner.md) and the workflows it names, so the
prompts cannot drift from the rules. Fill in the `[...]` parts and send.

## 1. Request

```text
Run the paper-pipeliner role on [arXiv link / DOI / PDF / title], key [key].
Commit: [make one commit on paper/<key>, push it and open a PR | do not commit].
[Optional context: why it matters, which wiki section it relates to.]
```

The agent validates the scope, reads the PDF and the code, sets the paper to `awaiting approval` in the backlog,
presents its analysis, and stops.

## 2. Approval

After reading the analysis, either approve it:

```text
I approve the analysis of [key][, with these corrections: …]. Continue the pipeline.
```

or reject it (`I reject [key]: [reason].`), which leaves the paper in the backlog as `rejected` with the reason in its
note. If the analysis says that a problem, component or results table has no page yet, approving it includes writing that page, in its own `structure/<name>` pull request, which is merged before the paper's. After approval the agent integrates the paper, writes its code, has it validated in a separate context, and
commits only as the first message said.

## 3. List a paper only

```text
List [arXiv link / DOI], key [key], without a page. Commit: [make one commit on listed/<name> | do not commit].
```

The agent reads the paper, shows the entry it proposes and stops. Approve it with
`I approve the entry of [key][, with these corrections: …].` A second run of the agent checks the entry, and you push
the branch and open the pull request.
