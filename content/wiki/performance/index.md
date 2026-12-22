# Performance

Reported results of the processed papers live on each **problem page**, section "Results by setup", grouped by **setup**:
the instance distribution and size, the test set, the reference solver and the metric. Two results are comparable only
within the same setup, and even then only as far as the test sets, budgets and hardware allow; every table says what
differs.

| Page | Covers |
|---|---|
| [datasets.md](datasets.md) | Datasets and benchmarks: training instances, released or generated test and validation sets per paper, public benchmark libraries |
| [ranking.md](ranking.md) | Ranking of the processed models per problem and setup, and a global summary |
| [benchmarks](../benchmarks/index.md) | Benchmark papers: datasets, libraries and measured comparisons with no model of their own |
| [libraries](../benchmarks/libraries.md) | Software libraries that processed papers and benchmarks build on |
| [optw](../problems/routing/optw.md#results-by-setup) | Orienteering with time windows: the only problem page with a processed paper so far |

**Rules.** Every number traces to the paper page named in its row, and from there to a table or section of the
paper; numbers read off plots are not transcribed. A gap marked "computed" is derived here from an objective and a
reference reported in the same paper. Results of this repository's reimplementations, when run, are kept apart in a
"Reproduction" column and never replace the reported ones.
