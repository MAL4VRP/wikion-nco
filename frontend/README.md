# Frontend

A read-only site for the wiki. Nothing here writes to `content/wiki/`.

| Folder | What is in it |
|---|---|
| [`site/`](site/README.md) | the site (Astro): how to build, check and test it |
| `tools/` | the scripts that generate the site's data from the wiki and the code |
| `tests/` | contract tests on the generated data |
| `model-data/` | the network drawings, generated and not committed |

## Where the data comes from

Every value comes from a field the wiki checks; nothing is read out of prose to find a fact. The site's commands generate the
data when needed. To generate it by hand, from the repository root:

```bash
bash frontend/tools/build_data.sh       # all four generators; needs uv, Node and Graphviz's `dot`
```

The generated files (`site/src/data/` and `model-data/`) are not committed.

| On the pages | Source in the wiki |
|---|---|
| Facets, status, who generated and verified a page | paper frontmatter |
| Method, library or dataset (the Explorer's Contribution filter) | a paper page's `contrib` facet; a benchmark page's `contrib/` tags and `environments` list |
| Official code, trained weights, whether they load, validation data | `artifacts` |
| Reproduced, partial and not-run result rows; our values, weights, test set, date | `reproduction` on each results row |
| The Results tab: which problems, setups and columns can be chosen, and in which order | the `results_setups` of the paper pages (title, columns and the optional `ranking`: label and the column shown first) with each paper's `results-<problem>-<n>` rows; every setup is offered, with or without a `ranking` |
| Optimizer, learning rate, batch, epochs; distribution, sampling, sizes, capacity | `training_summary` and `environment_summary`, named training rows |
| Which code implements each decomposition box, and which modules | `# wiki:` markers, exported to `content/meta/models/<key>.json` |
| The drawing of the network | the folder's own `build_model` and `example_step`, through torchview |
| The checks on Coverage | the output of `tests/check_docs.sh` and `nco/tools/validate_code.py`, run when `extract_data.py` runs |
| Counts and the backlog | `content/meta/papers.json` |
| Ideas (open questions and agent hypotheses) | the two tables of `content/wiki/ideas/`, read by column name |

What is still worked out by a script, not read from a wiki field:

- the Difference column in Results (our measured value minus the reported one, both fields of the results row, only where the row reports a value and not just a gap);
- the number of `TODO: verify` markers in a page, and the "Open issues" column on Coverage (draft, unverified, TODO,
  no reproduction, weights not fully usable);
- the role definitions in `tips.json` (a regex on the taxonomy page's table). Which page each problem tag belongs to is read
  from the table of `content/wiki/problems/index.md`.

`model_graphs.py` draws each paper's own `build_model` and `example_step`; a model that fails is reported and shown without a
drawing, with its boxes and code. A model that draws only with torchview's inner tensors shown is retried that way
automatically. Only modules can be highlighted in a drawing, so the script traces the example step: every time a leaf module's
`forward` starts, the module is attributed to the innermost function that carries a `# wiki:` marker. A box tied to a
method such as `AttentionModel.encode` then lights the modules that run inside it. A box can light nothing: the paper defines it as
having no module (the environment's mask, M5), or its code does not run in the step.

## Tests

```bash
bash frontend/tools/build_data.sh                # first: the tests read the generated data
uv run pytest frontend/tests/test_data_contract.py frontend/tests/test_check_output.py frontend/tests/test_hand_checks.py -q
cd frontend/site && npm test                     # the site's own tests (see site/README.md)
```

| Test | Catches |
|---|---|
| `test_data_contract.py` | a wiki change the frontend depends on: data made from a wiki that was not assembled or fails its checks, a paper missing from `data.json`, trust or reported values that differ from the wiki's, reproduction counts that no longer match the wiki, a neuro-CO paper without `artifacts` or the two summaries, code or drawings older than the code they show (by `code_sha256`), snippets that no longer match the file, a drawing where no box highlights anything |
| `test_check_output.py` | the printed results of `tests/check_docs.sh` no longer being read correctly |
| `test_hand_checks.py` | the checklist's list of what is checked by hand no longer being found under its sentence |

CI (`site.yml`) runs all three, and the site's own tests.

## Limits

Read "Where the data comes from" before trusting a number: a few columns are worked out by a script.
