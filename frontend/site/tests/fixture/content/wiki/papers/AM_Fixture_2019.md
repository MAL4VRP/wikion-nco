---
type: paper
title: "Fixture: R&D <Attention> Model (Fixture et al., ICLR 2019)"
description: A page with every feature the real papers use.
section: papers
status: stable
generated: { by: claude-code/claude-opus-5-5, at: 2026-11-17T22:12:00+00:00 }
verified:
  - { by: claude-code/claude-opus-5-5#scientific-validator, at: 2026-11-17T22:15:24+00:00 }
facets:
  scope: neuro-co
  problems: [tsp]
rows:
  results-tsp-1:
  - cells: ['RL, greedy', '3.85 (0.34%)', 'Table 1 [^AM_Fixture_2019]']
---

# Fixture: R&D <Attention> Model

**Scope:** `scope/neuro-co`. Cited as [^AM_Fixture_2019] here and on another page.

## Code repository

- Official: [fixture/repo](https://github.com/fixture/repo). Our code: [`model.py`](../../code/AM_Fixture_2019/model.py) and the folder [`AM_Fixture_2019/`](../../code/AM_Fixture_2019/).
- A link to another page with an anchor: [the TSP page](../problems/routing/tsp.md#setup-a), and a valid anchor on this page: [notes](#notes-1).

## Reported results

<!-- generated:begin results-tsp-1 -->
| Paper | Method | $n=20$ | $n=50$ | Source |
|---|---|---|---|---|
| [`AM_Fixture_2019`](AM_Fixture_2019.md) | RL, greedy | 3.85 (0.34%) | 5.80 (1.76%) | Table 1 [^AM_Fixture_2019] |
| [`NoTitle_Fixture_2020`](NoTitle_Fixture_2020.md) | a long method name that makes this table wider than the page so that it has to scroll inside its own box rather than widen the page | 3.84 | 5.70 | Table 2 |
<!-- generated:end results-tsp-1 -->

## Math

Inline $h_i = \mathrm{BN}(x_i + \mathrm{MHA}_i(x))$ and display:

$$
\text{softmax}(q^\top k / \sqrt{d_k})
$$

Currency in text is not math: it costs $100 and then $200 more.

## Notes

First notes section.

## Notes

Second notes section, which gets the anchor `notes-1`.

## Heading with math $O(n^2)$ and an accent: é, and an emoji 🚀

Raw HTML: line one<br>line two.

[^AM_Fixture_2019]: Fixture et al., ICLR 2019, a footnote shared with another page.
