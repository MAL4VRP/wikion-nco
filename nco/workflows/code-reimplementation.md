# Workflow: code reimplementation

**Role:** `code-implementer`; see `nco/agents/`. **Input:** a paper whose page is written and approved
([knowledge-integration.md](../../core/workflows/knowledge-integration.md)). **Output:**
`content/code/<Model>_<Author>_<Year>/` with passing checks, a `## Code` section on the paper page with an honest status, and
reproduction values where the authors' weights exist.

These rules are as binding as `AGENTS.md`. The static rules the code must satisfy (files, style, traceability,
environment interface, licensing) are in [code-rules.md](../rules/code-rules.md); this file is the order of work. This
is step 7 of the paper pipeline (see [paper-analysis.md](../../core/workflows/paper-analysis.md) for the numbering).

## Steps

7. **Reimplement the paper in `content/code/<Model>_<Author>_<Year>/`** for a `scope/neuro-co` paper, following
   [code-rules.md](../rules/code-rules.md), and add the `## Code` section to its page. A background paper gets
   code only if the human asks for it.
   1. **Read the paper page, not memory.** The code follows the wiki page, which follows the PDF. Use the page's
      `## Paper vs. implementation consistency` section to decide where the official code is followed
      (`OFFICIAL CODE:`), where the paper is silent (`NOT STATED:`) and where the code departs on purpose (`DEVIATION:`).
      If the code has no licence and neither exception of "Licensing" (`nco/rules/code-rules.md`) applies, this step runs
      in a context that has not read the repository.
   2. **If the authors release trained weights and one exception of "Licensing" allows loading them, start from
      them** (`../rules/code-rules.md`, "Trained weights first"): read the official model code and the checkpoint's tensor names and shapes, and write `model.py` so
      that the weights load with `strict=True`; check this before writing the training script.
   3. **Write the files in this order:** `env_<problem>.py` (one per `problem` facet value the paper trains on),
      `model.py`, `train.py`, then `results.py` when the paper reports results the folder can be compared with.
   4. **Run the checks:**
      - `uv run python <file>` for each file's smoke test;
      - `uv run python nco/tools/model_trees.py <key>` after writing `build_model` and `example_step` in `train.py`
        (`nco/rules/code-rules.md`, "Entry points") and the `# wiki: <box>` markers of every box of the paper's
        modular-decomposition row ("Decomposition markers"); it also runs the entry points;
      - `uv run ruff format content/code/<key>`, then `uv run python nco/tools/validate_code.py`, `uv run ruff check content/code/<key>` and
        `uv run pytest nco/tests/test_code.py -k "<key> or model_trees or training_case"` (the folder's smoke tests and short training run; CI runs every
        folder).
      - Optional: `uvx pre-commit install` once, so `.pre-commit-config.yaml` runs `ruff --fix` and `ruff format`
        before every commit.
      - **Code review:** a `code-reviewer` pass (`nco/agents/code-reviewer.md`) in a separate context reads the
        folder against `nco/rules/code-style.md`. Fix its findings and ask for at most one more round; leave what
        is still open to the human.
   5. **Reproduce where possible.** When the authors release trained weights (the page's `**Trained weights:**` line)
      and "Licensing" allows loading them, run `results.py --official` on the paper's test set and record the measured values in the `reproduction:` entry
      of the paper's `rows: results-<problem>-<n>` (the results table of the problem page; `status`, `values` keyed by
      column header, `weights`, `test_set`, `decoding`, `date`, see `nco/rules/wiki-structure.md` 4.4), then check
      it with `uv run python tools/check_paper_pr.py`; the "Reproduction" cell is generated on `main` after the merge
      (on a paper branch never commit generated files). Use `partial` when a reported column
      or part of the test set was not run. Never replace a reported value. Set
      `artifacts.weights.loads` on the page to what was run: `strict` when every released checkpoint for the processed
      problems loads with no missing or unexpected tensors (after a documented name mapping), `partial` when only some
      do, `not-tried` otherwise.
   6. **Record the status honestly** in the `train.py` docstring and the page's `## Code` section: `untested`,
      `smoke-tested` or `reproduced` (with the numbers and settings). Never state more than what was run.
   7. **Hand over** to `scientific-validator` for an independent check, and to
      [pull-request-review.md](../../core/workflows/pull-request-review.md) for the commit.
