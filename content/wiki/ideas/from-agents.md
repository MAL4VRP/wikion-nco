---
type: ideas
title: Agent-suggested ideas
description: Research ideas proposed by the agent from the current state of the docs (not stated by any paper), each grounded in specific docs pages and re-reviewed by a separate idea review, not by the agent that processes a paper.
section: ideas
tags: [index, ideas, agent-suggested]
last_reviewed: 2026-12-09
reviewed_against: []
sources:
  - id: RLOPTW_Gama_2021
    resource: ../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-18T16:18:12+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:12:54+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T16:21:58+00:00 }
---

# Agent-suggested ideas

These are **the agent's own suggestions**: gaps, comparisons or experiments that become visible when
the processed papers are put side by side in the docs. They are deliberately kept apart from
[`from-papers.md`](from-papers.md), which logs only ideas that a paper itself states. Nothing here is a claim
about the literature. Each idea is a hypothesis, and it must point to the docs pages that motivate it.

## Rules

- **Grounded in the current docs.** Each idea cites the comparative pages (components, training,
  inference, problems, taxonomy) and paper pages that show the gap. It does not rely on
  memory of the literature beyond the processed papers. A backlog paper may be named in plain text as
  a possible test, never as evidence.

- **Reviewed by a separate idea review.** The agent that processes a paper does not re-read these ideas. A review,
  started by a maintainer, re-reads every idea against the papers in the wiki and the updated docs, and then updates:
  - the **status** (`open`, `strengthened`, `weakened`, `tested`, `superseded`, `dropped`), with
    the reason and date in "Last change";
  - the **grounding**: new evidence pages;
  - the frontmatter: `last_reviewed`, and the papers that review covered in `reviewed_against`.

  New ideas suggested by the updated docs are added too. Until a review runs, no idea is re-read. `tests/check_docs.sh`
  fails if `reviewed_against` names a paper that is not processed.

- **Never closed silently.** An idea that a processed paper tests, or that turns out to be wrong,
  keeps its row with status `tested` or `dropped` and the reason.

- **Human review.** These suggestions are presented in the reply when they change. The human may ask
  to drop or rephrase any of them.

## Ideas

| ID | Idea (agent's hypothesis) | Grounding in the docs | Status | Last change |
|---|---|---|---|---|

## Review log

Newest first: one line per review pass, naming the agent, the trigger, and what changed.
