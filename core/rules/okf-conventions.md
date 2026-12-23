# OKF conventions and wiki layout

These rules are as binding as `AGENTS.md`; an agent
reads this file before the task it covers. Paths are relative to the repository root unless they are links. Parts that
each topic writes for itself have fixed names here; `AGENTS.md`, "Topic parts", gives their files.

## Folder roles

- `content/wiki/` — the wiki itself (Open Knowledge Format): one concept per page, browsable, cross-linked, kept current.
- `docs/` — documentation about the project itself (vision, platform, architecture). It is not part of
  the OKF bundle, holds no knowledge about papers, and is not covered by `tests/check_docs.sh`.
- `content/wiki/papers/` — one page per *analyzed* source paper: full citation, scope, and a short,
  source-confirmed summary. Every factual claim elsewhere in the wiki that comes from a paper
  must be traceable to its `content/wiki/papers/*.md` entry, or, for a listed paper (paper link policy,
  rule (c)), to the source its entry gives. `content/meta/backlog.md` is the lighter-weight
  backlog of papers not yet analyzed (brief note only); the registry of `content/wiki/papers/index.md` cross-references analyzed
  papers, the problem(s) they address, and their code-repo links.
  See [paper-workflow.md](../workflows/paper-analysis.md).
- `content/wiki/ideas/from-papers.md` — a registry of open questions/limitations/future-work pointers *the papers
  themselves* raise, confronted, in a separate idea review, against newer papers to see if one tests or validates
  it. See [paper-workflow.md](../workflows/paper-analysis.md).
- `content/wiki/ideas/from-agents.md` — research ideas **suggested by the agent** from the current docs, kept apart
  from `content/wiki/ideas/from-papers.md`. Each is grounded in specific docs pages, and the whole list is re-reviewed
  by a separate idea review, not by the agent that processes a paper.
- `core/rules/verification-checklist.md` — the checklist, with the topic's checklist, for a paper's docs entry, its
  links and its extracted claims.
- `tests/` — `tests/check_docs.sh`, an automated consistency check of the paper registry
  and the link policy. **Run `bash tests/check_docs.sh` after any change to `content/wiki/`; it must pass
  before committing.** It needs only bash and perl.
- `content/wiki/reviews/` — one page per analyzed survey, review or tutorial; `content/wiki/reviews/index.md` is their
  registry. A benchmark (a paper whose contribution is a dataset, a library or a measured comparison, and no model of
  its own) is not a review: it has its own page type, `benchmark`, in the folder that the topic's folder roles name.
- The topic has more folders, in `content/wiki/` and outside it: see the topic's folder roles.

## Per-paper bookkeeping fields

A paper page's frontmatter holds what the shared bookkeeping is built from;
[wiki-structure.md](wiki-structure.md), section 4.6, shows the fields.

- `changelog`: what was done and when (`at`, `by`, `summary`); it ends up in `content/wiki/log.md`.
- `ideas_from_papers`: the ideas the paper itself states, as `I<n>` rows with the exact `source`, `status` and `addressed_by`.
- `ideas_from_agents`: the ideas an agent proposes, as `A<n>` rows with `grounding`, `status` and `last_change`.
- `ideas_review`: a dated note of a review of the agents' ideas, for the log of `content/wiki/ideas/from-agents.md`.

`tools/build_views.py --assemble` is idempotent. In a paper page it changes only three things: a processed paper, review
or benchmark key written in code becomes a link (rule (b)), the derived `tags`, and the text inside generated blocks.
Everything else it writes is derived bookkeeping and generated views.

## Open Knowledge Format

- `content/wiki/` is an OKF bundle. Each folder that the topic's folder roles list under "The bundle's folders" has an
  `index.md`, and `content/wiki/index.md` is the entry point.
- The bundle follows **OKF v0.3** (spec: <https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md>; the
  `GoogleCloudPlatform` copies are deprecated or frozen at v0.2), declared by `okf_version: "0.3"` in `content/wiki/index.md`,
  which also carries the bundle `title` and `description` (OKF 0.3 §8.1).
- **Paths.** A path without a leading `/` resolves from the directory of its file; a leading `/` resolves from the
  bundle root, `content/wiki/` (OKF 0.3 §6.2). Write relative paths; `tests/check_docs.sh` reports a path that only resolves
  from the bundle root.
- **Extension keys.** Wikion's own frontmatter keys are `facets`, `keywords`, `rows`, `artifacts`, `training_summary`,
  `environment_summary`, `analysis_usage`, `changelog`, `ideas_from_papers`, `ideas_from_agents`, `ideas_review` and
  `section`. OKF 0.3 §4.1 recommends `x-<producer>-<name>` names for such keys; renaming them to `x-wikion-…` is
  deferred. Tools that edit a page keep every key they do not know.
- **YAML.** OKF 0.3 reads frontmatter as YAML 1.2 (core schema); PyYAML reads YAML 1.1. Quote values the two read
  differently: `yes`/`no`/`on`/`off` and `h:mm` times (`tools/build_views.py` refuses them unquoted on paper pages).
- **Reserved files.** `index.md` has no frontmatter (only the root one carries `okf_version`). `log.md`
  has no frontmatter, and its `## YYYY-MM-DD` sections run **newest first**: new dated sections go at the top.
  `tools/build_views.py --assemble` writes `log.md` and the idea rows from the paper pages' `changelog`, `ideas_from_papers`,
  `ideas_from_agents` and `ideas_review`, so a
  paper PR leaves these shared files as they are.
- One concept per file. YAML frontmatter: `type` (required), `title`, `description`, `section`, `tags`,
  `generated`, `sources`, and, where they apply, `status`, `stale_after` and `verified`. Quote any value
  containing `: `.
- **Provenance — `sources`.** A list of entries, each with `resource` (a URL, or a path relative to the
  containing file) and usually `id`, `title`, `author`, `last_modified` (ISO 8601 datetime with offset).
  - A comparative page lists the `content/wiki/papers/*.md` pages it draws on, with `id` = the paper key. For a listed paper it is the source its entry gives.
  - A paper page lists its external sources: the PDF(s) and, when confronted, the repository at the
    inspected commit.
  - Omit `sources` when a page has none.
  - **Per-claim attribution:** in comparative tables, each paper row ends with a footnote `[^<id>]`, with
    a matching `[^<id>]: …` definition at the end of the page. A paper page may keep inline
    section/equation references to its own source; use a footnote when a claim comes from one of
    several sources, e.g. paper vs. code.
- **Trust — `generated` and `verified`.**
  - `generated: { by: <actor>, at: <ISO 8601 datetime with offset> }` records who last produced the
    content and when it last *meaningfully* changed. Metadata-only edits do not change it. `at` is read from the clock when the content
    is written or last changed in that way. A time handed to the writer beforehand, or later than the time of writing, is not used.
    - **Bump `generated` (content):** prose, facets, `rows:`, `artifacts`, `training_summary` /
      `environment_summary`, sources, and anything a reader of the page sees as a claim.
    - **Do not bump it (bookkeeping):** `changelog`, `analysis_usage`, `source_access`, `ideas_*`, `verified`, the derived `tags`,
      `sources` entries added by the generator, box tags (`<!-- box: … -->`), adding a generated block that the topic's structure
      requires on a shared page, with the fixed `##` heading above it (the block holds only what the build writes), and
      formatting-only changes.
      - **A path changed after a move.** Changing in a page the path of a repository file that was moved or split is a
        content change, unless the page's diff changes nothing but such paths and a person approves it as bookkeeping by
        writing so in the pull request; merging does not count by itself.
        - Where a page says a check was run and gives its command, the path in that command is read as naming the check, not
          as the words typed at the time. After the file moves, that path is changed to the present one under the same
          conditions as above, and the date of the run stays as written. Nothing else in the command is changed this way,
          and a sentence that states where a file was at a date is left as it is.
    - Bumping it makes earlier `verified` events stale (next item), so a content change to a verified page needs a
      new validation.
    - **A part with its own record.** The topic's structure may give a named part of the front matter its own
      `<part>_generated` and `<part>_verified`. A change to that part alone does not move `generated.at` and makes only
      that part's check stale; any other content change makes both stale, unless the topic's structure sets that a part's
      check survives an edit of the rest of the page. The page's tier is the lower of the two, and
      unverified while either is stale. The independence and `human:` rules below apply to both records.
    - Agent actors are `claude-code/<model-id>`, e.g. `claude-code/claude-opus-5-5`, or the equivalent
      `<producer>/<version>`.
    - Use `unrecorded-agent/unknown` when the producer cannot be established.
  - `verified: [ { by, at } ]` records **independent** confirmation against the sources. Absence means
    *unverified*, which is the honest default.
    - An agent **never** adds itself to `verified` on a page it generated.
    - A different agent that re-checks the page against the sources reports the exact entry
      `<producer>/<version>#scientific-validator` (tier: machine-confirmed); the author applies it after review.
      The checker writes no repository file, so `verified.by` names the checker even when the author mechanically
      applies the entry. A same-model check in a fresh, read-only context is independent; a page the checker
      generated is not.
    - `human:<id>` is added **only when that human explicitly confirms that page** (tier:
      human-reviewed). Approving the post-reading summary, passing `tests/check_docs.sh`, or merging a
      PR does not count by itself.
    - `verified` is separate from the claim-level L0/L1/L2 levels below.
    - **Only current events count** (OKF 0.3 §5.3): an event counts if its `at` is not older than `generated.at`;
      older events stay in the list as history. `content/meta/papers.json` reports `verified_current` and the `trust` tier
      (`human-reviewed`, `machine-confirmed`, `unverified`); `tests/check_docs.sh` warns about a `status: stable`
      page with no current event.
    - Actors are `<producer>/<version>` or `<scheme>:<id>` (`human:`, `team:`, `process:`, …); only `human:` gives
      the human-reviewed tier.
- **Lifecycle and freshness.**
  - `status: draft` while a required workflow step is outstanding (e.g. code not yet confronted), then
    `stable`; `deprecated` when superseded, keeping the page. Every paper page states its status.
  - `stale_after` is an absolute ISO 8601 datetime, set on pages that depend on the outside world (e.g.
    repository links, external paper lists) and renewed after re-checking them. Pages summarizing a
    fixed paper version do not need it.
- `type: Attested Computation` is not used: this bundle publishes no computed values with a sanctioned
  query or runtime. It is a candidate shape for reproduction runs.
- Relative Markdown links only inside the wiki.
- **Display formulas.** A formula on one line is `$$…$$` on that line. A formula over several lines has `$$` alone on
  its first line and `$$` alone on its last line. A closing `$$` on a line with text does not
  close the block, and the rest of the page is shown as raw text; text after an opening `$$` is dropped without an error.
- **Never include a hyperlink to a non-existent `.md` file.** Before adding or changing a link, verify
  the target path exists. Do not create placeholder links (or placeholder pages) for planned content.
  Mention a planned page as plain text marked `(planned)`. This applies to index pages,
  cross-references, tables and paper pages.
- **Paper link policy. The rules are mandatory, and none may be broken:**
  - **The processed registry.** [the registry of `content/wiki/papers/index.md`](../../content/wiki/papers/index.md#registry) is the single
    source of truth for which papers are *processed*.
    - A paper is processed only once a human has explicitly asked for it to be analyzed, and it has been
      read against its PDF (and its code, when a repo exists) per
      [paper-workflow.md](../workflows/paper-analysis.md).
    - Its `content/wiki/papers/<key>.md` page must be up to date, and it must have a row in the paper registry.
    - `content/wiki/papers/` holds pages **only** for processed papers, plus its index pages. Never create a draft or stub page for an unprocessed
      paper; it lives only as a brief row in `content/meta/backlog.md` or as an
      entry in `content/meta/listed.yaml`.
  - **(a) An unprocessed paper must never be hyperlinked.** Do not link it to its `content/wiki/papers/<key>.md`
    path, nor to any architecture/component/problem/other wiki page as if it were integrated. Mention
    it as plain text, by its authors and year ("Kwon et al., 2020"). The only permitted hyperlink is to its reference in
    `content/meta/backlog.md`, or, in a citation, the source address its reference gives (the build leaves that link
    alone). Rule (c) is the one exception for a key. A key written as code in the body of a page names only a
    processed or a listed paper, and the build refuses one that names none. A name that only looks like a key (a
    dataset or a code name) is written inside a double-backtick span or a code block.
  - **(b) A processed paper must always be hyperlinked when referenced.**
    - Every occurrence of its key or page path written as code (`` `AM_Kool_2019` ``,
      `` `papers/AM_Kool_2019.md` ``) must be a link to its page.
    - In prose ("Kool et al."), at least the first mention in each page must be a link.
    - A table row or cell that identifies the paper must link it.
    - A paper's own page is exempt from linking to itself. BibTeX keys (`Kool2019a`) are not docs keys
      and are not linked.
  - When a paper becomes processed, re-check every page that mentions it and add the links rule (b)
    now requires.
  - **(c) A listed paper.** A listed paper has an entry in `content/meta/listed.yaml` and no page. It has been read
    against its source and the entry has been checked by the validator. Hand-written text may name it by its key
    written as code, and the build links that key to the source the entry gives (the build sets these links; nobody
    writes them by hand). Changing the address in the entry changes every link. When the paper gets a page, the build
    leaves its entry out of every list and links each of those keys to the page, so no key on a hand-written page has to
    change; a mention in prose ("Kwon et al.") then follows rule (b). Any other paper is an ordinary citation (authors
    and year), which may link its source where the reference list gives an address; the build leaves it alone. A benchmark
    that has no page can be listed in the same way, in `content/meta/listed-benchmarks.yaml`; the same conditions apply,
    but only the generated blocks that the topic's structure names may name it.
- **Stable paper keys, named `<Model>_<Author>_<Year>`.**
  - **Format.** e.g. `AM_Kool_2019`.
    - `<Model>` is the model's name as the paper gives it, written without spaces or hyphens. When the
      paper names no model, use a short label from the title, or a named benchmark or library.
    - `<Author>` is the first author's surname.
    - `<Year>` is the year of the published version, or of the first preprint when there is none.
  - **Surveys, reviews, tutorials and guidelines** use `<Author>_<Year>_Survey`, e.g. `Smith_2024_Survey`.
  - **Unverified parts.** A key is chosen when the paper enters the backlog, before it is read. If its model
    name, author or year is not confirmed, the backlog note says so ("Key year unverified.").
  - **The key is fixed** when the paper first enters the backlog and never changes afterwards, unless a
    human approves a rename.
  - It is the same key in the backlog, the paper registry, the page filename, the tables, the tags, the code
    folder and the commit messages.
- **Every processed paper has a verified BibTeX entry.** The entry is in a fenced `bibtex` block on its `content/wiki/papers/<key>.md` page.
- **Backlog notes carry no unverified technical claims.**
  - A backlog note says *why the paper is listed* and *how another processed paper uses it*, in one or two lines.
  - Do not describe the paper's method or results from memory. If a technical detail is genuinely needed
    to remember the paper, mark it `(unverified)`.
  - Never copy a backlog note into a page as if it were confirmed.
- **Keep `generated` current.** Whenever a concept page's content changes, update `generated.by` and
  `generated.at`. If the change invalidates a past confirmation, remove the affected `verified` entry.
- When a page changes, update its section `index.md` row, and do what the topic's folder roles ask for a changed page.
