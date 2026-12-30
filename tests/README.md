# Automated checks

What the repository's automated checks cover. The checklist worked through by hand is
[core/rules/verification-checklist.md](../core/rules/verification-checklist.md), with this wiki's items in
[nco/rules/verification-checklist.md](../nco/rules/verification-checklist.md).

## Code checks

`uv run python nco/tools/validate_code.py`, `uv run ruff check`, `uv run ruff format --check` and `uv run pytest` check
`content/code/` (see AGENTS.md, "Environment and commands", and `nco/rules/code-style.md`; the ruff rules are in
`pyproject.toml`). `nco/tests/test_code.py` runs every file's smoke test and a short training run per
folder using the cases in `content/code/<key>/train.json`; `nco/tools/validate_code.py` checks the code rules statically.
`nco/tests/test_code.py` also runs each folder's `build_model()` and `example_step()` for every problem through
`nco/tools/model_entry.py`, and fails when `content/meta/models/<key>.json` is missing or no longer matches the
folder's scripts (`nco/tools/model_trees.py --check`; the hash ignores CRLF line endings, tested in
`nco/tests/test_model_entry.py`). It fails too when a step's description says it runs a whole forward ("whole",
"decoding loop") for a folder not listed in `WHOLE_FORWARD` with its reason: a whole rollout cannot be
drawn. `nco/tools/validate_code.py` also checks the `# wiki: <box>` markers:
every box of the decomposition is marked on a class or def, or `none` with a reason, with no unknown
box; `nco/tests/test_code_boxes.py` tests these rules.
`nco/tests/test_code_paths.py` fails when a file under `content/code/` names a path from the repository's root (`nco/…`, `content/wiki/…`
and the other top folders) that does not exist; it does not check relative paths, bare file names or section names.
`uv run pytest` also runs `nco/tests/test_build_views.py`, which checks that `tools/build_views.py` refuses a
`rows:` entry with the wrong number of cells, that the training and environment views take only named
`fields` (all required, none unknown, in column order, matching the table headers), and that every table in `content/wiki/`
has as many cells per row as its header, and that `artifacts:` is validated (keys, vocabularies, the url linked
from the `- **Official:**` bullet, `loads` against `content/code/<key>/`) and present on every `scope/neuro-co` page, and that every results row has a valid `reproduction:` entry
(status, values against the table's value columns, `partial` when columns or instances are missing, test set, date,
code folder and `artifacts` consistency) from which the "Reproduction" cell is generated, and a valid `reported:`
entry from which the value cells are generated (`nco/tests/test_reported.py`: one entry per value column,
numbers or null, a gap needs a `reference`, and a gap that does not match its value and the stated or implied
reference of the same variant is refused unless marked `as_printed`), and that every `rows:` view a paper stores is rendered by a
generated block somewhere in `content/wiki/`.

## Automated checks (run first)

Before a paper PR, run `uv run rumdl fmt content/wiki/papers/<key>.md`, then `uv run python tools/check_paper_pr.py`: it
checks the wiki with rumdl (`rumdl check` and `rumdl fmt --check`, `.rumdl.toml`), copies the repository, assembles
the derived files with `tools/build_views.py --assemble`, formats them with rumdl, refreshes the views and runs
`bash tests/check_docs.sh` (bash, perl and uv) there. On `main`
after the post-merge workflow, run `bash tools/check_all.sh`; `tests/check_docs.sh` exits non-zero if any check
fails. It checks:

- **Registry:**
  - no paper is both in the registry of `content/wiki/papers/index.md` and in `content/meta/backlog.md`;
  - no duplicate keys in either list;
  - every processed paper has its page;
  - `content/wiki/papers/` holds no page for an unprocessed paper;
  - every processed row records the agent and a date;
  - the registry of `content/wiki/papers/index.md` rows are exactly the processed papers.
- **BibTeX:** every processed paper page has a fenced `bibtex` block.
- **Scope:**
  - every backlog note starts with `in scope` or `background`;
  - every processed page has exactly one `scope/neuro-co` | `scope/background` tag and a `Scope:`
    line;
  - `scope/neuro-co` papers have a `domain/` tag, and `domain/routing` papers have real geometry and agent categories.
- **Categories:**
  - every processed paper has `geometry/…` and `agents/…` tags, and real-routing implies non-Euclidean;
  - the classification matrix of `content/wiki/taxonomy.md` matches the facets (its lists are generated).
- **Components:** every `content/wiki/components/` page has exactly one row per processed paper, and every
  processed paper page links the five component pages.
- **Training schemes:**
  - every processed paper has a `train/` paradigm tag with its detail tags (SL → `sl/`; RL → `rl/` +
    `baseline/`; SI → `si/`);
  - it has a row in `training-schemes.md` and on each matching paradigm page;
  - its page links `training-schemes.md`.
- **Problems:**
  - every `scope/neuro-co` paper has `problem/` tags whose pages exist and are linked from its page;
  - each problem page sits in a domain subfolder and lists exactly the processed papers tagged with its problem(s);
  - each domain folder's `index.md` lists exactly the papers with its `domain/` tag and links every problem page of
    the folder; a `domain/` tag without a folder (e.g. `assignment`) is carried by no processed paper.
- **Inference strategies:** every processed paper has `infer/` tags, rows on
  `decoding-strategies.md`, grid cells matching its tags, and a link from its page.
- **Agent-suggested ideas:** `content/wiki/ideas/from-agents.md` names only processed papers in `reviewed_against` (the papers whose page carries
  an `ideas_review` entry), and every idea has a valid status.
- **Reviews:** `content/wiki/reviews/index.md` rows have a page, an agent and a date; reviews are in neither the
  backlog nor the paper registry; each page has `kind/review`, one `scope/` tag and a `Scope:` line; each is registered in the index.
- **Benchmarks:** `content/wiki/benchmarks/index.md` rows have a page, an agent and a date; benchmarks are
  in neither the backlog, the paper registry nor the reviews; each page has `type: benchmark`, `kind/benchmark`, one
  `scope/` tag, at least one `contrib/` tag of `dataset`, `library`, `results` (no other) and a `Scope:` line; each is
  registered in the index; no page of `content/wiki/reviews/` is a benchmark. The link policy treats benchmark keys as
  it treats reviews. `tests/tools/test_check_docs.py` breaks each of these on a copy and expects the failure.
- **Methods and taxonomy:** every `scope/neuro-co` paper has a `method/` family tag, each `content/wiki/methods/solver-types/`
  page lists exactly its papers, `content/wiki/problems/routing/taxonomy.md` has one row per `domain/routing` paper, and
  `content/wiki/methods/modular-decomposition.md` has one row per `scope/neuro-co` paper, linked from its page.
- **OKF v0.3:**
  - `index.md` and `log.md` are in the reserved form (root `okf_version`; log newest first);
  - every concept has a non-empty `type`, a valid `generated`, and no legacy `timestamp`;
  - `sources` are structured entries whose local paths exist, and footnotes match source ids;
  - `status`, `stale_after` and `verified` are well formed, and paper pages state a status;
  - a `stale_after` date in the past is printed as a warning.
- **Performance:** every paper of a problem has a row in one of that problem page's results setups (checked by
  `tools/build_views.py`), `content/wiki/performance/` holds only its guide pages, and every `scope/neuro-co` paper appears in
  `content/wiki/performance/ranking.md`.
- **Code:** each `content/code/<Model>_<Author>_<Year>/` folder follows that naming, names its processed paper in a
  `Code reference` docstring line, has `env_*.py`, `model.py` and `train.py` and no other scripts, each with
  a main block, naming the paper page and not changing `sys.path`; the paper's `## Code` section links every
  script, and every `scope/neuro-co` page states its trained weights and validation data, and summarizes them in a valid
  `artifacts:` block (checked by `tools/build_views.py`).
- **Links:**
  - no broken internal links;
  - no links to unprocessed paper pages;
  - every code-style mention of a processed paper is linked.
- **Training and environment summaries** (checked by `tools/build_views.py`, tested in
  `nco/tests/test_summaries.py`): every `scope/neuro-co` page has `training_summary` and `environment_summary`
  entries covering each of its problems, with known keys, vocabularies (`optimizer`, `distribution`, `sampling`),
  positive numbers or `not-stated`, valid sizes and a `source`; the `distribution`/`sampling` facets equal the values
  used in `environment_summary`.
- **Box tags** (checked by `tools/build_views.py`, tested in `nco/tests/test_box_tags.py`): every
  `<!-- box: … -->` tag on a paper page names known boxes and sits directly above a block, and every `scope/neuro-co`
  page tags each box its modular-decomposition row fills (M8 optional).
- **Papers by problem** (generated by `tools/build_views.py`, tested in `nco/tests/test_problem_index.py`): the
  `papers-by-problem` block of `content/wiki/problems/index.md` lists the processed papers of every problem page, from
  `facets.problems`.
- **Columns** (`nco/tools/columns.py`, run by `tools/build_views.py`, tested in `nco/tests/test_columns.py`; rule 4.11
  of `nco/rules/wiki-structure.md`): `nco/columns.yaml` is well formed; a paper's `columns:` names known columns of a role
  or block it has; each answer is one the column allows; an answer of the column's own has a `source`; a `disputed` cell
  records two different answers. The build writes each role's and block's columns table and fails if its page lacks the
  block.
- **Results setups** (`all_setups` and `setups_view` in `nco/tools/build_views.py`, tested in `nco/tests/test_setups.py`;
  4.1 of `nco/rules/wiki-structure.md`): a paper's `results_setups` entries are well formed, every `results-` rows view has
  one and none lacks rows, papers sharing a setup define it alike, and the block `setups-<problem>` writes the section
  "Results by setup" (intro, headings, texts, tables; one line when no paper reports) and feeds `ranking.md`.
- **Key links** (`link_keys` and `check_key_mentions` in `nco/tools/build_views.py`, tested in `nco/tests/test_key_links.py`;
  rules (a) to (c) of the link policy): the build links every key written as code, to the page of a processed paper, review
  or benchmark or to the address of a listed entry, and sets the target again when a link has a different one; it leaves
  images, code, comments, generated blocks and links to anything but a page or a web address alone; it refuses a key that
  names no paper of the wiki. The leak check takes a listed key only as a link to its entry's address.
- **Check of the cells** (`nco/tools/columns.py`, tested in `nco/tests/test_columns_check.py`; 4.11): the record's shape;
  a check is current only for exactly the cells and fingerprints the page has and, while `nco/columns_policy.yaml` says a
  page edit cancels a check (the default), not older than `generated.at`; a cell filled, changed or removed, a reworded
  column, a new source version or code commit, and (by default) a body change make it stale and a new unfilled column does
  not; with the setting false a body change does not; the setting is one boolean; the
  checker is not the filler; the tier is the lower of the two; `papers.json` keeps the page's own `trust` fields.
- **Method and library** (checked by `tools/build_views.py`, tested in `nco/tests/test_contrib.py`): a paper's optional `facets.contrib` is a list of
  known values, none twice, and gives its `contrib/` tags; a page without it gets none.
- **Environments of a benchmark** (checked by `tools/build_views.py`, tested in `nco/tests/test_environments.py`): the
  `environments` list of a benchmark page is required (`[]` when the source names none) and holds problem tags, variant codes and names or aliases listed in
  `nco/vocabulary.yaml`, no problem twice; an unknown name, an alias claimed twice and a listed name that has a page by
  now are refused.
- **Draft of the listed papers** (`nco/tools/export_listed.py`, tested in `nco/tests/test_export_listed.py`; the entry
  made from a page is in `nco/tools/listed_entry.py`): the draft takes each paper page's key, title, facets, the year of the
  key, the arXiv address with its version and its `described_in`, and leaves `checked` as `TODO` (and `described_in`, for a
  page that has none); for every real paper page the facets it copies are values the builder accepts for an entry once the
  `TODO`s are filled, a `TODO` in any case or an empty `checked` still counts, `--check` runs the builder's check on a finished
  entry, `--out` does not overwrite without `--force`, and `--exclude` adds to the default. The builder's variant check asks a
  listed entry for no result rows (`nco/tests/test_listed.py`).
- **A page could be moved down** (`check_movable` in `nco/tools/build_views.py`, tested in `nco/tests/test_movable.py`; 4.8):
  the build makes the listed entry of every page written from 2026-12-18 on, or that has `described_in`, and refuses the page
  when it cannot be made; an older page without `described_in` is left alone.
- **What an agent reads** (`nco/tests/test_agent_rules.py`, `nco/tests/test_ideas_assembly.py`): the analysis workflow
  and the role files look papers up with `--keys` and not in `papers.json`, say what the agent reads and that it lists
  the files, add no backlog row for another paper; the integration step leaves the idea review to a separate one; the
  topic's workflow asks for the cells and `described_in`; `reviewed_against` lists only the papers that carry an
  `ideas_review` entry. Whether an agent really read no other page is not tested here: nothing records files read yet.
- **Optional usage, keys and `--todo`** (`nco/tests/test_usage_and_keys.py`, `nco/tests/test_todo.py`): a page with no
  `analysis_usage` passes and the registry says "not recorded" (an entry that exists is still checked); `--keys` prints key,
  status and source ids and nothing of a paper's rows; `--todo` prints nothing for the finished real paper and lists a lost
  row view or a problem with no results row (`tests/tools/test_check_pr_policy.py` also refuses a backlog row for a cited
  paper).
- **Removal of a paper, review or benchmark** (`nco/tools/remove_paper.py`, tested in `nco/tests/test_remove_paper.py`, which runs it on a
  clone of the repository): what it takes out, and that every refusal comes before any change.
- **Writing of paper pages** (`core/tools/check_writing.py`, tested in `tests/tools/test_check_writing.py`; run by
  `tests/check_docs.sh`): 4.12 of `core/rules/wiki-structure.md`, on a paper page whose `generated.at` is not earlier than the
  rule. Fails when the first `##` section is not `## Summary`, or it is empty or over 200 words. Notes, without failing, an
  abbreviation used twice or more that is never spelled out and is not in `nco/known_abbreviations.yaml`. Not checked: one
  name for one concept, one place for one subject, the sentence before a table, and whether the summary is right.
- **Shared pages** (`nco/tools/check_shared_pages.py`, tested in `nco/tests/test_check_shared_pages.py`, which also runs it
  on the repository): the checks of 4.10 of `nco/rules/wiki-structure.md` that a program can make, on a problem, role or
  block page whose `generated.at` is not earlier than the merge of rule 1.28 (or on the pages named). The `##` headings and
  their order; the generated blocks under `## Papers` (`problem-<page>` after `described-problem-<page>`, and `setups-<page>` under
  `## Results by setup`, on every problem page); no hand-written "Listed from N papers" line; no `et al.` and no arXiv number (a listed paper's key linked to exactly the source of its entry is not one) in the hand-written
  text; no digit in it, except the names of `nco/shared_text_names.yaml`; and a
  `generated.at` with an offset that is not in the future. A front matter that does not parse, or a code fence or generated
  block that is never closed, fails the page and the other pages are still checked. Hand-written text is the body without
  generated blocks, code, formulas, footnote references, `##` headings and links into `papers/`; the titles of other
  headings count. The tool goes beyond the text of 4.10 in three places: it leaves out `problems/<domain>/taxonomy.md`
  (not a problem page; 4.10 names only `index.md`), it asks for the order of the headings of a role or block page, and it
  asks for a generated block under `## Papers` on them. It does not find a size written in words and cannot tell whether
  a statement is true: the second reader and the validator do. The verdict never depends on which papers the wiki has.
- **Listed benchmarks** (checked by `tools/build_views.py`, tested in `nco/tests/test_listed_benchmarks.py`): each
  entry of `content/meta/listed-benchmarks.yaml` has exactly the fields of `nco/rules/wiki-structure.md` 4.9, with
  environments checked like a benchmark page's; an entry whose key has a page is left out but still checked; a key
  listed twice or also in `listed.yaml` is refused; a listed key is named only inside the blocks `libraries` and
  `listed-benchmarks`; the blocks, the swap to a page, the whole build and the export to `papers.json` do not
  change the counts of listed papers; the benchmark checks of `nco/tools/check_topic.sh` skip the rows of the block
  `listed-benchmarks`.
- **VRP variants** (checked by `tools/build_views.py`, tested in `nco/tests/test_variants.py`): every
  `facets.variants` code follows the grammar of `nco/vocabulary.yaml` and appears once; `problem/mtvrp` (multi-task
  models) needs two or more, and only those papers have rows in the family's tables; outside the family a
  listed ACVRP needs `problem/cvrp`; every listed variant with an attribute other than A has a row in a
  `results-mtvrp-<n>` table, whose `Variant` column comes from each row's `variant:`, or its own problem tag and page,
  and a variant problem without a page is refused; and a variant code named in a paper's registry, categories,
  taxonomy, problem or results rows is listed in its facet. That last check exists because RouteFinder was registered
  under `cvrp` alone although it reports 16 variants; the papers still waiting for their paper PR are in
  `VARIANTS_PENDING`.
- **Tags line** (checked by `tools/build_views.py`, tested in `nco/tests/test_tags_line.py`): every paper page has
  exactly one one-line `tags: [...]` in its frontmatter, which the build fills from the facets; a page without it is
  refused instead of passing with its tags silently missing (`tags: [paper]` is enough to start).
- **Markdown structure** (tested in `tests/tools/test_markdown_structure.py`): on every wiki page, no table row follows
  a paragraph (it would render as text), no blank line alone separates two blockquotes, every footnote definition is
  cited on its page, and every link fragment into the wiki names a heading of its target (GitHub anchors).
- **Markdown format** (`rumdl` 0.3.6, `.rumdl.toml`; run by `tools/check_paper_pr.py` for `content/wiki/`, by CI and
  `tools/check_all.sh` for every file its `include` lists, by the `regenerate-derived` workflow for the derived
  pages; tested in `tests/tools/test_markdown_format.py`): `content/wiki/`, `docs/`, `core/`, `nco/`, `AGENTS.md`, `README.md`,
  `CONTRIBUTING.md`, `RIGHTS.md`, `SECURITY.md` and `tests/README.md` pass `rumdl check` and `rumdl fmt --check` with MD013, MD025, MD067 and MD038 off (`CLAUDE.md` and
  `content/meta/` are not covered); formatting never changes math, frontmatter, headings, code spans or generated blocks;
  the workflow pins the same rumdl version as `pyproject.toml`.
- **The site's inputs** (tested in `tests/tools/test_site_inputs.py`): what the wiki's checks and the site's data
  generators read starts the `site` workflow (`AGENTS.md` excepted), marks the site's data old when it changes
  (`frontend/site/scripts/data.mjs`) and, if the checks read it, is reported when uncommitted
  (`frontend/tools/build_data.sh`).
- **Repeated diagrams** (`tests/tools/test_contributing_diagrams.py`): each Mermaid diagram of `CONTRIBUTING.md` is, character for
  character, one of `docs/ARCHITECTURE.md`, which is where it is changed.
- **Publishing the site** (`tests/tools/test_site_publish.py`): the `site` workflow publishes to GitHub Pages only on a
  push to `main` of `MAL4VRP/wikion-nco`.
- **Paper label** (tested in `tests/tools/test_paper_label.py`): the `paper-pr-policy` workflow adds the
  `paper` label to every PR from a `paper/…` branch, before the policy check and without failing it, and the
  `structure` label to every PR from a `structure/…` branch; it never checks out the PR's code. A `listed/…` PR gets
  the `listed` label and may change only the two listed files.
- **Text-check line** (`nco/tools/check_shared_pages.py`, tested in `nco/tests/`): every shared page has the
  `text-check` block first under "Papers".
- **Records of sources** (`tools/check_sources.py`, tested in `tests/tools/test_check_sources.py`, which also runs it
  on the repository): a paper, review or benchmark page without a `source_access` record of an arXiv or open-access source, a folder that follows official
  code without an `Upstream licence:` line (or with one outside the accepted names and neither a person's approval nor one of the two forms for code with no licence), and a quotation over 50
  words fail. A folder with no `OFFICIAL CODE` mark is not asked for the line, and the check cannot tell which case of
  "Licensing" a line belongs to. Pages and folders older than the rules are
  listed in `tests/sources_accepted.txt`. It cannot tell whether
  a record is true or compare a page with its source.
- **Reporting a concern** (`tests/tools/test_rights_form.py`): the copyright issue form keeps its required fields and
  its warning that issues are visible, and `RIGHTS.md` and the README lead to it.
- **The paper issue form** (`tests/tools/test_paper_form.py`): it asks for the paper and the person's relation to it, and
  offers as adding a page only an author or a maintainer.
- **Pull requests reach `main`** (`tools/check_pr_base.py`, run by the advisory `pr-base` workflow and
  tested in `tests/tools/test_check_pr_base.py`): an open stacked PR gets a warning, a paper PR off `main` and a PR
  merged with commits not on `main` fail; `--audit` lists recent merges whose commits never reached `main`.
- **Folder moves** (`tests/tools/test_moved_folders.py`): fails once a folder tracked under `content/` also has files at
  its old place in the root.
- **The rebuild after a merge** (`tests/tools/test_regenerate_workflow.py` reads the settings of
  `.github/workflows/regenerate-derived.yml`; `tests/tools/test_regenerate_rehearsal.py` runs its commands on a
  throwaway copy with a stand-in `origin`, including a merge during a run): the workflow runs one at a time, from the
  latest `main`, with a time limit, and checks the wiki before it commits. The rehearsal takes about 90 s, so it runs only
  when `tools/rehearsal_needed.py` says the change touches what the workflow relies on (the `paths` of
  `.github/workflows/rehearsal.yml`, which also starts it on a pull request), or with `REHEARSAL=1` (`tools/check_all.sh` runs it in both modes when the change calls for it);
  `tests/tools/test_rehearsal_needed.py` checks that list against the workflow's commands. It cannot try what GitHub
  does itself: queueing, the checkout step, the runner and the right to push.
- **Core never depends on the topic** (`tests/test_boundary.py`, `tests/boundary_accepted.txt`): the files of `core/`
  and the two pull request tools in `tools/` hold none of the topic's words (a fixed list and the words of
  `nco/vocabulary.yaml`, but three words that ordinary English uses); the list of accepted lines is empty.
- **Topic parts** (`tests/test_topic_names.py`): every "the topic's …" name in a Markdown file of `core/` has a row in
  `AGENTS.md`, "Topic parts", and every row gives a file of the topic. That it is the right file is for a reviewer.
- **Paper PRs are source-only** (`tools/check_pr_policy.py`, tested in
  `tests/tools/test_check_pr_policy.py`): on a `paper/<key>` branch, `tools/check_paper_pr.py` fails on any changed file
  outside `content/wiki/papers/<key>.md`, `content/code/<key>/` and `content/meta/models/<key>.json` (an uncommitted edit of
  the paper's own backlog row is accepted), and the `paper-pr-policy` workflow
  (`pull_request_target`, so it also runs on a PR that already conflicts) fails and comments with the files; commits, title and validator report
  are warnings.
- **A paper branch is checked as it would merge** (`tools/check_paper_pr.py --merge REF`, tested in
  `tests/tools/test_check_paper_pr_merge.py`): the merge of the branch into the checkout's `HEAD` is built as git makes
  it, so a pull request cut before a rule change is checked as it would merge now. It is run by hand (section 4 of
  `core/workflows/pull-request-review.md`); no workflow runs it.
- **Tables:** every Markdown table row has as many cells as its header, counting only unescaped `|` (write a literal
  `|` in a cell as `\|`, or `\lvert`/`\rvert` in math). `tools/build_views.py` also refuses a paper's `rows:` entry
  that would render a different number of cells, naming the paper, the view and the number of cells to store, and a
  training or environment row whose named `fields` are missing, unknown, empty or out of order.
- **Validation and log:** no `verified.by` equals the page's `generated.by`, and every processed paper has a
  `content/wiki/log.md` entry.
- **Tool-agnostic rules:** `AGENTS.md`, `core/agents/`, `core/rules/`,
  `core/workflows/`, `nco/agents/`, `nco/rules/` and `nco/workflows/` name no tool adapter path or config (`.claude/agents`,
  `.opencode/`, `opencode.jsonc`); tool bindings live in `docs/guides/`. A named file or folder that is missing fails
  the check.

`tests/tools/test_check_docs.py` keeps a fixture for each of these two checks.
