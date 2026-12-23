---
type: performance
title: "Ranking of models by problem"
description: "Ranking of the processed models within each problem setup from their reported results, with the caveats that limit comparisons across papers."
section: performance
tags: [performance, ranking]
sources:
  - id: RLOPTW_Gama_2021
    resource: ../papers/RLOPTW_Gama_2021.md
    title: "A Reinforcement Learning Approach to the Orienteering Problem with Time Windows (Gama and Fernandes, 2021)"
  - id: TOPFormer_Fuertes_2025
    resource: ../papers/TOPFormer_Fuertes_2025.md
    title: "TOP-Former: A Multi-Agent Transformer Approach for the Team Orienteering Problem (Fuertes et al., 2025)"
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-13T02:12:18+00:00 }
verified:
  - { by: claude-code/claude-fable-5-2#scientific-validator, at: 2026-12-13T02:12:54+00:00 }
---

# Ranking of models by problem

**Generated** by `tools/build_views.py` from the results tables of the problem pages ("Results by setup"): every
setup whose paper pages give a `ranking` in `results_setups` takes part, and every column it names is ranked separately, once at
least two papers report on it.

- **Best reported configuration:** each paper's best row in the column, whatever its inference budget.
- **Single construction:** only the rows marked `single: true` in the paper's rows (one greedy construction per
  instance), which are closer in budget.
- The metric is the gap in parentheses (`gap`) or the reported value (`value`), as the spec says; ties share a rank.

Rankings are indicative only: unless a table says so, test sets differ between papers, inference budgets differ by
orders of magnitude, and hardware differs. Read each column with the setup notes on its problem page.

## Per problem and setup

<!-- generated:begin ranking-setups -->
No column is reported by two models yet.
<!-- generated:end ranking-setups -->

## Global summary

A single global score would average incomparable setups, so the global view counts columns instead: in how many
columns shared by at least two processed models a model ranks first, and on how many problems it reports results.

<!-- generated:begin ranking-global -->
No column is reported by two models yet. Models with a page so far: [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md).
<!-- generated:end ranking-global -->
