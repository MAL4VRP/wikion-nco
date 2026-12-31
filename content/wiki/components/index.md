# Components

Architectures are compared at two levels (`nco/rules/wiki-structure.md`, section 4.5):

- **Roles** are the fixed slots of an architecture, the sub-modules of M3 (and M5 for feasibility) of the
  [modular decomposition](../methods/modular-decomposition.md). Each role page says what the role is, lists the papers
  that use each block, and has one row per processed paper with the blocks that fill the role (from the paper's
  `components` facet) and the detail (from its `rows:`).
- **Blocks** are the building blocks that fill the roles. The same block may fill different roles in different
  methods, and some appear in one paper only; the table below shows which, derived from the facets.

## Roles

| Page | Role | Covers |
|---|---|---|
| [embedding.md](roles/embedding.md) | Embedding (M3.1) | Input features → vectors: affine map, convolution of width one, lookup table, matrix factorization, instance-level attributes, message passing, image encoder, raw input |
| [encoder.md](roles/encoder.md) | Encoder (M3.2) | Attention, recurrent and message-passing layers; normalization and feed-forward layers; what a layer reads, when it is applied, order, whole-instance vector |
| [decoder.md](roles/decoder.md) | Decoder (M3.3) | Context vector, glimpse, recurrent cell, feed-forward and stacked layers; what it reads, memory between steps, depth |
| [decision-head.md](roles/decision-head.md) | Decision head (M3.4) | What turns vectors into a decision: pointers (additive vs dot product), `C·tanh` clipping, added score terms, value per candidate; what is scored (elements, agent-task pairs, symbols) |
| [feasibility.md](roles/feasibility.md) | Feasibility (M5) | Mask, action set, attribute composition; what the rule reads; how far ahead a test looks |

## Blocks

Pages exist for [adaptive-node-embedding](blocks/adaptive-node-embedding.md),
[additive-pointer](blocks/additive-pointer.md),
[context-node](blocks/context-node.md),
[dot-product-pointer](blocks/dot-product-pointer.md),
[glimpse](blocks/glimpse.md),
[global-attribute-embedding](blocks/global-attribute-embedding.md),
[heavy-decoder](blocks/heavy-decoder.md),
[linear-projection](blocks/linear-projection.md),
[lookahead-graph-mask](blocks/lookahead-graph-mask.md),
[lstm](blocks/lstm.md),
[mixed-score-attention](blocks/mixed-score-attention.md),
[mixture-of-depths](blocks/mixture-of-depths.md),
[mixture-of-experts](blocks/mixture-of-experts.md),
[neural-adaptive-bias](blocks/neural-adaptive-bias.md),
[recurrent-key-attention](blocks/recurrent-key-attention.md),
[rms-norm](blocks/rms-norm.md),
[self-attention](blocks/self-attention.md),
[sinkhorn-normalization](blocks/sinkhorn-normalization.md),
[soft-clustering](blocks/soft-clustering.md),
[svd-initialization](blocks/svd-initialization.md),
[swiglu](blocks/swiglu.md) and
[tanh-clipping](blocks/tanh-clipping.md); other blocks have no page until one is written; `mask` and `action-set` have none by rule (section 4.5).

<!-- generated:begin component-blocks -->
| Block | Roles | Papers | Solver types |
|---|---|---|---|
| [`additive-pointer`](blocks/additive-pointer.md) | decision-head | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | `construct` |
| [`context-node`](blocks/context-node.md) | decoder | [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | `construct` |
| [`dot-product-pointer`](blocks/dot-product-pointer.md) | decision-head | [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | `construct` |
| [`glimpse`](blocks/glimpse.md) | decoder | [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | `construct` |
| [`linear-projection`](blocks/linear-projection.md) | embedding | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | `construct` |
| [`lookahead-graph-mask`](blocks/lookahead-graph-mask.md) | encoder | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | `construct` |
| [`lstm`](blocks/lstm.md) | decoder | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | `construct` |
| `mask` | feasibility | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | `construct` |
| [`recurrent-key-attention`](blocks/recurrent-key-attention.md) | encoder | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md) | `construct` |
| [`self-attention`](blocks/self-attention.md) | encoder | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | `construct` |
| [`tanh-clipping`](blocks/tanh-clipping.md) | decision-head | [`RLOPTW_Gama_2021`](../papers/RLOPTW_Gama_2021.md), [`TOPFormer_Fuertes_2025`](../papers/TOPFormer_Fuertes_2025.md) | `construct` |
<!-- generated:end component-blocks -->

Rows are filled when a paper is processed (`nco/workflows/paper-integration.md`). Each row summarizes the paper's
own page, which holds the section and equation references.
