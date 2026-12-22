# Code rules

These rules are as binding as `AGENTS.md`; an agent
reads this file before the task it covers. Paths are relative to the repository root unless they are links.

Each processed `scope/neuro-co` paper gets a reimplementation in `content/code/<Model>_<Author>_<Year>/`. It is
written after the human approves the analysis, in the same pass as the wiki update.

- **Naming.** The folder is named after the paper's docs key, which already has the form
  `<Model>_<Author>_<Year>` (see "Stable paper keys"), e.g. `content/code/RLOPTW_Gama_2021/`. The key prefixes run
  names and appears in every script's docstring as `Code reference: <key> (docs key <key>)`.
- **Files.** The folder holds exactly these scripts, plus one data file:
  - `env_<problem>.py`, one per environment the paper studies, named after its `problem/` tag, e.g.
    `env_tsp.py`, `env_cvrp.py`;
  - `model.py`, the network;
  - `train.py`, the training script;
  - `results.py`, if the folder compares itself with the reported results (see "Results script");
  - `train.json`: the very small training runs that `nco/tests/test_code.py` makes for this folder, as `cases` (a list of
    argument lists) and, if needed, `timeout` (seconds).
- **Self-contained, CleanRL style.**
  - In PyTorch. Each folder stands alone: no shared library and no imports across papers.
  - `train.py` imports only its sibling files, PyTorch, NumPy and the standard library. No `sys.path`
    changes.
  - The code reads top to bottom: no config framework, no registries, no class hierarchies beyond
    `torch.nn.Module`.
  - Hyperparameters live in one `Args` dataclass at the top of `train.py`, overridable from the command
    line, with the paper's values as defaults.
  - Every file has an `if __name__ == "__main__":` block: a smoke test for the env and model files, the
    training run for `train.py`.
- **Faithful and traceable.**
  - Each file starts with a docstring naming the paper key and its wiki page.
  - Non-obvious choices cite the paper's section or equation in a comment.
  - Where the paper is silent, or the code deliberately departs from it, say so in a comment and in the
    page's `## Code` section. The paper's description on the page is never changed to match the code.
  - Mark such comments with fixed prefixes so they can be searched: `NOT STATED:` for a choice the paper
    leaves open, `DEVIATION:` for a deliberate departure, and `OFFICIAL CODE:` for a detail taken from the
    authors' repository rather than the paper, with the file and commit.
  - The code follows the wiki page, which follows the PDF. Never write code from memory of a paper or of a
    third-party reimplementation.
- **Environments.**
  - Each environment file holds the instance generator, with the paper's distribution, and a batched
    environment with the same interface in every file of the folder: `generate`, `reset`, `mask`, `step`,
    `all_done` and `cost`. The mask is `True` for feasible actions.
  - `cost` is the quantity the training minimizes, with the sign stated in a comment.
  - The smoke test checks feasibility: it rolls out random feasible actions and asserts that the solution
    satisfies the problem's constraints.
- **Model.** The smoke test runs a forward pass on a small random batch, checks the output shapes and
  checks that masked actions get zero probability.
- **Entry points.** `train.py` defines, at the top level, the two functions tools use to build the model and run it:
  - `build_model(args: Args | None = None) -> torch.nn.Module`: the network exactly as `main()` builds it, from
    `Args()` by default; `main()` calls it, so there is one way to build the model.
  - `example_step(model, args: Args | None = None) -> (fn, inputs, description)`: `fn(*inputs)` runs one
    representative forward step on a tiny random instance with the mask and context supplied, e.g. the encoder plus
    the first decoding step. Use the model's own methods; when the model has no one-step method (its decoding loop
    is inside `forward()`), run that forward on a tiny instance and say so in `description`, rather than copying
    the loop. `inputs` holds the tensors the step reads, so a tracer can follow them. A whole rollout cannot be
    drawn: prefer splitting the loop into a one-step method that the loop calls (a `start()` and a `decode_step()`),
    checked to give identical results. A folder whose step is still a whole
    forward is listed, with the reason, in `WHOLE_FORWARD` in `nco/tests/test_code.py`, which
    fails for any other step whose `description` says "whole" or "decoding loop".
  - `nco/tools/model_entry.py` calls both for every problem of the folder (one per `env_<problem>.py` when `Args` has a
    `problem` field) on the CPU; `nco/tests/test_code.py` runs it for every folder and `nco/tools/validate_code.py`
    checks that the functions exist with these signatures. `nco/tools/model_trees.py` writes the module tree and
    parameter counts to `content/meta/models/<key>.json`; rerun it after changing the folder's scripts, or the tests fail.
- **Decomposition markers.** Every box of the modular decomposition (the M columns of the `modular-decomposition`
  table: M1, M2, M3.1–M3.4, M4–M8) is tied to the code that implements it, with a comment line in any
  script of the folder:
  - `# wiki: M3.2` on the line directly above the `class` or `def` (or its decorators) that implements the box;
    `# wiki: M3.4, M4` when one class or function implements several. A box may be marked on several places (one
    environment class per problem, encoder and its layers).
  - `# wiki: M8 none: <reason>` for a box with no code in this folder, e.g. no encoder (Remark 2) or no composition.
    A box is either `none` or marked on code, not both.
  - Typical places: M1 the environment class, M2 its feature method, M3.x the model's modules, M4 the method that
    returns the choice, M5 the environment's `mask`, M6 the loss or training loop, M7 the decoding and evaluation
    functions.
  - `nco/tools/validate_code.py` checks the markers (nco/tools/code_boxes.py reads the box codes from the wiki table), and
    `nco/tools/model_trees.py` exports them to `content/meta/models/<key>.json` with the file, name and lines, plus the module
    paths of marked classes.
- **Training script.**
  - `Args` has a `seed`, and the script seeds Python, NumPy and PyTorch from it.
  - The device is chosen by an argument, defaulting to CUDA when available; the code also runs on CPU.
  - Validation instances are generated once, with a fixed seed different from the training seed, so that
    runs are comparable.
  - Instances are generated locally. The scripts never download data or weights.
  - Checkpoints and logs go to `runs/`, which git ignores.
  - The docstring of `train.py` lists the tested Python and PyTorch versions, or says the code is untested.
- **Trained weights first.** When the authors release trained weights, the reimplementation must be able to load
  them, and this takes precedence over a freer reading of the paper:
  - `model.py` mirrors the official module structure: module names (or a documented one-to-one key mapping),
    parameter shapes, and the forward computation the weights were trained with, including the input features and
    preprocessing they expect (e.g. distance normalization) and the decoding rule of the official test script. Mark
    those parts `OFFICIAL CODE:` with the file and commit; the paper's description stays on the wiki page and its
    differences go to "Paper vs. implementation consistency".
  - `results.py --official` downloads the weights and the official test sets into `runs/cache/<key>/`, loads the
    weights with `strict=True` (no missing, unexpected or reshaped tensor) and follows the official evaluation
    protocol. Checkpoints that are pickles (e.g. Lightning `.ckpt`) are read with a restricted unpickler that only
    rebuilds tensors and never imports or runs code from the file.
  - Only when loading is impossible (e.g. the weights depend on a component that cannot be reimplemented) may the
    folder evaluate local checkpoints only; the paper page then says why, and the gap is listed in `content/meta/todo.md`.
  - For code with no licence this applies only under one of the two exceptions of "Licensing"; otherwise the page
    records `loads: not-tried` and the reason.
- **Results script.** Each folder may hold `results.py`, which evaluates a model on the paper's test setup and
  compares it with the values the paper reports:
  - with `--official`, when the authors release trained weights and "Licensing" allows loading them, it downloads them from the source named on the
    paper page and loads them into this folder's model (see "Trained weights first");
  - otherwise it evaluates a local checkpoint written by `train.py`;
  - the test instances reproduce the paper's test set where its generator and seed are known (e.g. the official
    data-generation script), or are generated from the same distribution, which the output says;
  - it holds the reported values in a `REPORTED` table, each with its table or section, and writes the comparison to
    `runs/<key>/results-*.json` and prints a Markdown row;
  - the agent records the measured values in the `reproduction:` entry of the paper's row in the results table of the
    matching problem page (`rows: results-<problem>-<n>`; `nco/rules/wiki-structure.md` 4.4): status, values per
    column, weights, test set, decoding and date. The "Reproduction" cell is generated from it; the reported values are
    never replaced.
- **Running the code.** After changing `content/code/`, agents run `uv run pytest`, or on a paper branch only
  `uv run pytest nco/tests/test_code.py -k "<key> or model_trees or training_case"` (CI runs every folder), and record the outcome (status,
  date, Python and PyTorch versions) in the docstrings and on the paper page. Installing software beyond the uv
  environment needs the human's approval.
- **Licensing.** The code is written for this repo. If any part is adapted from another repository,
  record its URL, commit and licence in the file's docstring, and do not reuse code whose licence does
  not allow it.
  - A folder that follows official code (`OFFICIAL CODE:` marks) has a docstring line `Upstream licence: <SPDX
    identifier> (<url> at <commit>)`, read from the licence file at that commit (`none found` when there is none; see
    "Code with no licence"), and keeps the notices that licence asks for.

  - Stop and ask a person when the licence is not `MIT`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `0BSD`,
    `Unlicense` or `CC0-1.0` (copyleft, or limits on use such as non-commercial or research only), and
    when a file to be followed credits an author or source other than its repository. An approval is written on the same
    line as `approved by a person <date>`. Code with no licence is not approved this way: the next bullet decides it.

  - **Code with no licence.** No licence statement anywhere in the repository at the inspected commit (licence file,
    README, file headers, package metadata) is not permission. By default the folder is written by a context that has not
    read that repository, from the paper and its wiki page only; the page states what the code does in words and values
    and quotes no code. A value the page took from the code is marked `OFFICIAL CODE:`, and the docstring has
    `Upstream licence: none found (<url> at <commit>); written from the paper`. The folder mirrors no official names and
    loads no official weights, and the page says so. Two exceptions; under either, the folder may be written by a context
    that has read the repository:
    - **The author's permission.** The pull request is opened by, or carries a comment from, the GitHub account of one of
      the paper's authors, with the permission sentence of the pull-request template. The folder may then follow the code
      and load the weights, and the line is `Upstream licence: none found (<url> at <commit>); author's permission <date>`,
      where the date is that of the author's answer. The person who merges confirms the author by merging; without the
      sentence from such an account the folder is not merged as it is.
    - **Released weights, no author's permission.** The person at the analysis gate may approve, before the code is
      written, reading the code for the parts "Trained weights first" lists, and nothing else. Those parts are marked
      `OFFICIAL CODE:`, no code text is copied, and everything else is written from the paper. The line is
      `Upstream licence: none found (<url> at <commit>); approved by a person <date>`, where the date is that of the answer
      at the gate. The pull request body names that person's GitHub account and lists the parts taken, and the page says
      the same. The person who merges checks that the authors released weights, that the body carries the approval, and
      that the `OFFICIAL CODE:` marks stay within those parts; they confirm by merging, and may instead ask for the folder
      written from the paper.
- **Linked from the wiki.** The paper page names the licence of the official code its folder follows, or says that none
  was found and, for code with no licence, which exception of "Licensing" was used, if any. It has a `## Code` section that:
  - links every script by relative path, e.g. `[model.py](../../code/<Model>_<Author>_<Year>/model.py)`;
  - states which environments are implemented, and the differences from the paper;
  - gives a status: `untested`, `smoke-tested` (each file's main block ran) or `reproduced` (results
    compared with the paper, with the numbers and settings stated).
- **Honest status.** Never state a status beyond what was actually run. Figures from these scripts never
  replace the paper's reported results on the wiki.
- `tests/check_docs.sh` checks each folder's files, its key and its links, that each script names its
  paper page and has a main block, and that every `scope/neuro-co` paper page has the trained-weights
  and validation-data lines.
