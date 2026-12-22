# Neural solver types

The primary axis of the [neuro-solver taxonomy](../neuro-solver-taxonomy.md): what role learning plays in producing a
solution. The leaf names L2C, L2I, L2P-O and L2P-M are those of the survey of Wu et al. (Table I there). The axes that cut
across the types (learner, generation, composition, learned output, generality) are on [axes.md](../axes.md).

Each processed neuro-CO paper has at least one `method/` value and a row on the page of every solver type it uses,
added when it is analyzed. `tests/check_docs.sh` checks that each page lists exactly the papers carrying its value.

| Level 1 | Page | Solver type | What the learned model does | Short name | Tag |
|---|---|---|---|---|---|
| Learned solver | [constructive.md](learned-solvers/constructive.md) | Learning to construct | Builds a solution from scratch, one decision at a time or in one shot (core of this wiki) | L2C | `method/construct` |
| Learned solver | [improvement.md](learned-solvers/improvement.md) | Learning to improve | Iteratively improves a complete solution: small or large neighbourhood, or population-based | L2I | `method/improve` |
| Learning-assisted search | [predict-once.md](learning-assisted-search/predict-once.md) | Learning to predict once for a solver | Predicts information once (heatmaps, candidate sets) that an OR or search algorithm then uses | L2P-O | `method/predict-once` |
| Learning-assisted search | [predict-repeatedly.md](learning-assisted-search/predict-repeatedly.md) | Learning to predict repeatedly for a solver | Assists an algorithm many times during its run: search guidance, latent search, heuristic generation | L2P-M | `method/predict-multi` |
| Learning-assisted search | learning-to-formulate.md (planned) | Learning to formulate | Writes the optimization model or solver code from a problem description; a solver then produces the solution | — | `method/formulate` |
| Learning in exact solvers | learning-in-exact-solvers.md (planned) | Learning inside exact solvers | Guides branching, selects cuts or columns, or reduces the search space of an exact algorithm | — | `method/exact-assist` |

Pages marked (planned) are created with their first processed paper. Divide and conquer is not a type: it is
the `divide-and-conquer` value of the composition axis.
