---
type: ideas
title: Ideas log
description: Open questions, limitations and future-work pointers extracted from analyzed papers, tracked until a later paper tests or validates them in an idea review.
section: ideas
tags: [index, ideas, evidence]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-18T16:18:12+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:11:36+00:00 }
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-18T16:22:08+00:00 }
---

# Ideas log

A registry of research ideas — not our own ideas, but ones the papers themselves raise: an explicit
"future work" pointer, a limitation the authors name, or a hypothesis they state but don't test. Each
one is evidence of a *gap*, logged here so it isn't lost, and confronted, in a separate idea review, against
newer papers to see whether anything has since tested or validated it. This is distinct from
`content/meta/todo.md` (our own work-in-progress on this wiki, not a tracked research idea).
Ideas the *agent* proposes from the docs live separately in [`from-agents.md`](from-agents.md).

**When analyzing a paper** (per `core/workflows/paper-analysis.md`):

1. Log any explicit future-work pointer, open limitation, or untested hypothesis the paper states,
   with the exact source (paper key + section/quote) — not an idea you inferred yourself.

**Idea review** (separate from analyzing a paper, started by a maintainer): check each `open` row below against the
papers in the wiki. Does one test, validate, partially address, or refute it? If so, update that row's status and
`addressed by`, citing the specific section/result that confronts it. This is the "evidence tracking" step, and it needs a
receipt (which section of which paper) exactly like a source-screening claim does, not just a status flip. The agent
that analyzes a paper does not do it.

| ID | Idea | Source | Status | Addressed by |
|---|---|---|---|---|
| I75 | Study more systematically how recursion in the set encoder and the lookahead graph mask affect performance, here and in other uses of pointer networks. | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), Sec. 6: "future work could offer a more systematic study on how these variations impact" | open | — |
| I76 | Warm up the model with supervised learning on heuristic solutions before reinforcement learning, or train a hybrid with real tour and tourist-feedback data. | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), Sec. 6 (supervised warm-up; hybrid supervised and reinforcement learning) | open | — |
| I77 | Try other exploration strategies in training than independent sampling, for example Monte Carlo tree search. | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), Sec. 6: "It would be interesting to try different exploration strategies" | open | — |
| I78 | Put more than one generated tourist in each training batch. | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), Sec. 6 (k > 1 in the sampling-with-replacement estimator) | open | — |
| I79 | Attention has quadratic cost in the number of nodes and a centralized model grows harder to coordinate as the number of agents increases; scaling to many more nodes and agents is left open | TOPFormer_Fuertes_2025, §5.3 and §6 | open | — |
| I80 | Decentralized models that exchange critical information could spread the computation, at the risk of worse global solutions | TOPFormer_Fuertes_2025, §5.3 | open | — |
| I81 | Balancing exploration and exploitation, and the GPU memory needed in training, become hard for very large TOP instances | TOPFormer_Fuertes_2025, §5.3 | open | — |
