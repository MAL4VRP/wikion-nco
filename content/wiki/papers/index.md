# Papers

One page per **processed** paper: read against its PDF, and against its code when a repository exists, with the
full citation, problem, architecture, training, results and code, all confirmed against the sources. Every other
paper is either listed (an entry of `content/meta/listed.yaml`: read against its source, no page) or a brief row of the backlog, [`content/meta/backlog.md`](../../meta/backlog.md), and gets a page only when a human
explicitly asks for it (`core/workflows/paper-analysis.md`). `content/meta/papers.json` lists the processed papers, the benchmarks and the backlog,
with their status and arXiv / DOI ids.

## Registry

This table is the **source of truth for which papers count as processed** under the link policy
(`core/rules/okf-conventions.md`): a paper is processed exactly when it has a page here, and the table is generated
from those pages.

- **In this table ⇒ must be linked.** Every reference to the paper elsewhere in the wiki hyperlinks its page.
- **Not in this table ⇒ must not be linked.** The paper is mentioned as plain text only, optionally with a link to the
  backlog. A listed paper is named only in generated blocks, where its key links to its source (rule (c) of `core/rules/okf-conventions.md`). Unprocessed papers have no page in `content/wiki/papers/`.
- **Processed by** names the agent of each pass, with its date; a later pass appends a line instead of overwriting.
  **Analysis tokens** sums the tokens the paper's agents reported in its `analysis_usage` (see
  `core/workflows/knowledge-integration.md`).

<!-- generated:begin registry -->
| Key | Paper | Problem(s) | Verified against | Code confronted | Repo | Processed by (date) | Analysis tokens |
|---|---|---|---|---|---|---|---|
| [`RLOPTW_Gama_2021`](RLOPTW_Gama_2021.md) | Gama and Fernandes, *A RL Approach to the OPTW*, arXiv 2011.03647v2, 2021 (journal: C&OR 133:105357) | OPTW (tourist trip design) | arXiv 2011.03647v2 PDF | `mustelideos/optw_rl` @ `a21f701` | [mustelideos/optw_rl](https://github.com/mustelideos/optw_rl) (linked by the paper) | Claude Sonnet 5.5 (`claude-sonnet-5-5`), Claude Code (2026-12-10) | not recorded |
| [`TOPFormer_Fuertes_2025`](TOPFormer_Fuertes_2025.md) | Fuertes, del-Blanco, Jaureguizar and García, *TOP-Former: A Multi-Agent Transformer Approach for the TOP*, arXiv 2311.18662v4, 2025 (journal: IEEE T-ITS 26(9):13799-13810) | TOP (team orienteering) | arXiv 2311.18662v4 PDF | `danifuertes/top-former` @ `8522847` | [danifuertes/top-former](https://github.com/danifuertes/top-former) (by the first author) | Claude Opus 5.5 (`claude-opus-5-5`), Claude Code (2026-12-23) | not recorded |
<!-- generated:end registry -->
