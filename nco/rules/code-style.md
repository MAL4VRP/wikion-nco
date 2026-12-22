# Code style

How the code in `content/code/` reads. `nco/rules/code-rules.md` fixes *what* a folder contains and how it
traces to the paper; this file fixes *how* it is written. The mechanical part is checked by tools; the rest is checked
by the `code-reviewer` role (`nco/agents/code-reviewer.md`). The exemplar folder is
[`content/code/RLOPTW_Gama_2021/`](../../content/code/RLOPTW_Gama_2021/): copy its shape.

## Checked by tools

- **Format:** `uv run ruff format`; CI runs `uv run ruff format --check` (line length 120). Do not format by hand.
- **Lint:** `uv run ruff check` with the rule set in `pyproject.toml`. It covers pyflakes, pycodestyle, bugbear, modern
  py310 syntax (`UP`), simpler constructs (`SIM`, `C4`, `RET`, `PIE`), unused arguments of functions (`ARG`) and,
  in `content/code/`, docstrings (`D101`, `D103`) and annotations (`ANN001`, `ANN201`).
- `zip(..., strict=True)` wherever the lengths must match, which is almost always.

## Names

- Use the paper's notation where the code computes a formula of the paper: `q`, `k`, `v`, `h`, `b` (batch), `n`
  (nodes), `d` (width). Cite the equation in a comment at first use.

  ```python
  # Eq. 6: compatibility u_j = q^T k_j / sqrt(d_k)
  u = q @ k.transpose(-1, -2) / math.sqrt(d_k)
  ```

- Use descriptive names everywhere else: `args`, not `a`; `instance`, not `inst2`; `start_step`, not `s`.

- A condition that needs a comment gets a name instead:

  ```python
  # bad
  if start is not None:
      if (env.problem == "cvrp" and env.selected_count == 1) or (env.problem != "cvrp" and env.selected_count == 0):
          forced = start
  # good
  start_step = 1 if env.problem == "cvrp" else 0  # the CVRP rollout first visits the depot
  if start is not None and env.selected_count == start_step:
      forced = start
  ```

## Shapes and types

- Every function that returns tensors states their shapes, in its docstring or as a comment on the `return`:
  `# [B, N, d]`. Do not use heavy shape annotations (jaxtyping and similar are not dependencies).
- Annotate public signatures (`env_*.py`, `model.py`, `train.py`). When several environment classes share an
  interface, state it once as a `typing.Protocol` instead of
  leaving `env` untyped.

## Docstrings and comments

- One line on every public class and function, saying what it is or does, with the paper section when it applies:
  `"""Mean greedy cost over a dataset, decoded in batches (Sec. 5, Table 1)."""`. No docstring on a `forward` whose
  module's docstring already says it.
- Comments explain *why*: the paper reference, `NOT STATED:`, `DEVIATION:` or `OFFICIAL CODE:` (`code-rules.md`).
  Do not restate the code.

## Size and structure

- About 50 lines per function and at most 6 arguments. Beyond that, split the function or pass a config dataclass
  (the `ModelConfig` of `content/code/RLOPTW_Gama_2021/model.py`).
- Do not duplicate logic. When two functions run the same decoding step (`rollout` and `example_step`, for example),
  factor it into one helper that both call.
- Prefer a comprehension to a loop that only appends, and a conditional expression to an `if`/`else` that only
  assigns, when it stays on one readable line. Keep an explicit loop when it collects messages under conditions.
- No dead parameters: remove an argument nobody reads, unless the signature must match an official module (weight
  loading) or the environment interface.
