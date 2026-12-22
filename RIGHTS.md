# Sources, rights and AI services

How this repository handles other people's work and the AI services used on it, what is checked, and what is not.
It records what we do. It is not legal advice, it promises no result, and the licence terms are in the licence files
named under "Licence".

**State: approved by the maintainers** (December 2026). It was written by an AI agent, and so were the pages and much of the code.

## At a glance

A summary. The sections below hold the conditions and reasons, and they decide when the two differ. If your case is not
here, ask before you start.

| Sources | OK? |
|---|---|
| An arXiv paper | yes |
| A publisher copy under a Creative Commons licence, confirmed on the source page or DOI record | yes |
| A copy from a library or personal subscription | no |
| A copy an author or colleague sent, with no open licence | no |
| A page that is only free to read | no |

| Writing | OK? |
|---|---|
| Facts and results in your own words, with their place in the paper | yes |
| A short quotation (at most 50 words, once per page) where the wording matters | yes |
| The table values needed to compare | yes |
| Long quotations, sentences lightly reworded, whole tables | no |
| Committing a figure, a source file, or a file of text extracted from a source | no |

| Code | OK? |
|---|---|
| Your own reimplementation from the paper | yes |
| Following official code under MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, 0BSD, Unlicense or CC0-1.0 (written that way), naming repository, commit and licence | yes |
| Following code under any other licence or with limited use | only with a person's approval, written on the licence line |
| Code with no licence, written from the paper | yes: the folder is written from the paper and its equations, and does not follow that code |
| Following code with no licence, the author's permission | yes: one of the paper's authors allows it in the pull request (the template's sentence), and the line records it |
| Following code with no licence, to load released weights, without the author's permission | only the parts the weights need, approved by the contributor at the analysis step and confirmed by the maintainer who merges |
| Committing upstream weights or datasets | no |

## What this repository holds

- **Two works that the maintainers wrote or co-wrote:** the page and reimplementation of `RLOPTW_Gama_2021` (both authors
  are maintainers), and the page of the library paper `MAEnvs4VRP_Gama_2026` (five authors, three of them maintainers; no code
  of the library is stored here). The co-authors were told by a short message before publication; no written agreement is required.
- **Pages on problems, components, methods, training and inference, and the lists under `performance/` and `ideas/`,**
  written for this wiki. They were written by AI agents, and each has a check by an independent validator agent on
  record; no person has validated them in full.
- **Listed papers.** An entry holds the paper's title and year, a link to its source, the sections where the paper
  describes each problem, and tags. AI agent runs compared the sections and the tags with that source; a few tags, for parts a paper takes from a model it says it builds on, rest on that statement. No person has checked them. An entry holds no figure, table or result of the paper,
  and no passage of its text apart from the title. A listed paper has no page of its own. Two libraries or benchmarks are
  listed the same way (`RL4CO_Berto_2025`, read in its main text and the appendices that list its environments, not in
  full; `SVRPBench_Heakl_2025`); their entries also say, in our words, which environments the source lists and how much of
  it was read. If you are an author and want an entry corrected or removed,
  see "Reporting a problem".
- **The site** that is built from the pages, with its disclaimer and links to these licences.

## Licence

`LICENSE` names "the Wikion authors" as the copyright holder. [`AUTHORS.md`](AUTHORS.md) lists them. The pages and much of the code were written by AI agents. Whether such work is
protected by copyright, and so can be licensed, is an open legal question; the licences apply as far as rights exist.

The texts are in [`LICENSE`](LICENSE) (MIT) and [`LICENSE-CC-BY-4.0`](LICENSE-CC-BY-4.0).

| What | Licence |
|---|---|
| Everything outside `content/` that is not third-party material (structure, tools, rules, documents) | MIT |
| Code in `content/code/` that is not third-party material; every file there counts as code | MIT |
| Text and data elsewhere in `content/` that are not third-party material | CC BY 4.0 |
| Third-party material (quotations, parts that follow others' code, downloads) | its original terms; not covered by ours |

If you reuse our text under CC BY 4.0, credit "Wikion · NCO" and link to this repository.
Where a folder follows code with no licence, with an author's permission or for the parts the weights need, we license only what is our own in it.

## Sources

Only arXiv, and publisher copies under a Creative Commons licence, are read; any other copy is
refused ([`core/workflows/paper-analysis.md`](core/workflows/paper-analysis.md), "Rights to sources"). In December 2026 each listed paper was read again from the arXiv address in its entry. Each source page records where its source came from and
under which licence, and says which version was read; a listed entry gives only the address. Pages are written in the
agent's own words, quotations are at most 50 words with their place, and no source file or figure is committed. The
papers, their figures, tables and text remain their authors' or publishers'. Most arXiv papers carry arXiv's
non-exclusive distribution licence, which gives readers no reuse rights by itself; we read them and describe them in our
own words.

## Code

Reimplementations name the repository and commit they follow, and the paper page names that code's licence. A folder
that follows official code states the upstream licence and keeps the notices that licence asks for. A person's approval
is needed unless the licence is `MIT`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `ISC`, `0BSD`, `Unlicense` or
`CC0-1.0`, and also when a followed file credits an author or source other than its repository. Code with no licence is not treated as permission: by default the folder is written from the paper by a
context that has not read that repository, unless an author of the paper allows following it or, for released weights, a
person approves reading the parts the weights need ([`nco/rules/code-rules.md`](nco/rules/code-rules.md), "Licensing"). Upstream code, weights and datasets keep
their own terms; weights and datasets are not committed.

For the two works here:

- **`content/code/RLOPTW_Gama_2021/`** follows the authors' official repository
  [mustelideos/optw_rl](https://github.com/mustelideos/optw_rl) (MIT, commit `a21f701`). One file of that repository says
  its Transformer comes from [JayParks/transformer](https://github.com/JayParks/transformer), which had no licence file
  when it was checked on 2026-12-10 (and again on 2026-12-12), and from [jadore801120/attention-is-all-you-need-pytorch](https://github.com/jadore801120/attention-is-all-you-need-pytorch)
  (MIT). Our reimplementation does not copy that file: its attention is written from the paper's equations.
- When you run `results.py` with `--official 1`, it downloads trained weights and benchmark instance files from the official repository's
  `results/` and `data/` folders. They are not stored here. An AI agent looked on 19 December 2026 for the terms of the benchmark
  instance sets behind those data files. The official repository states none apart from its MIT licence. Not all of the
  sets' original sources could be reached (the Gavalas sets among them), so their terms are unknown.
- **`MAEnvs4VRP_Gama_2026`** is a library co-written by the maintainers; its page describes the journal archive at `05d19ea`
  (0.2.0) and the authors' repository at `4b01c96` (0.3.1), both MIT.
- The notices that MIT code asks for, and those of the libraries the site ships, are in
  [`THIRD-PARTY.md`](THIRD-PARTY.md).

## AI services

Contributors choose their own AI service; its terms apply to what they give it and what it produces, and each is
responsible for meeting them. Do not use a service whose terms bar publishing its output. Name the service and plan in the
pull request (for a tool such as OpenCode, whose key or which local model). Turning model training off is recommended, not
required. Pages name the tool and model that wrote them (`generated.by`); do not present AI-written text as
written by a person.

## What is checked, and what is not

| Check | By | Does not cover |
|---|---|---|
| `source_access` record present, with an allowed route, on new source pages | test (`tools/check_sources.py`) | whether it is true |
| Quotations of at most 50 words | test | paraphrase, block quotations and other marks, a quotation split in two, repeats, tables |
| `Upstream licence:` line in new folders that follow official code | test | whether the line is right, notices |
| Which AI service and plan was used | nobody; the pull request names it and the person who merges it reads it | whether it is true, data settings |
| Records against their sources | second agent at validation | pages never validated |
| Approval of each paper's analysis, and the merge | person (for the two works here, one of the authors) | a check of the page's content or rights |
| A listed paper's tags against its source | second agent run, recorded as `checked` in the entry; the test sees only that the field is filled | whether the check was done, whether the agent differed from the writer, which copy was read |
| That a listed paper, or a paper cited on a problem or component page, was read from an allowed copy | nobody; the entry gives only the address | route and licence |

**Files outside `content/` and the images:** an AI agent checked them on 19 December 2026 for material that belongs to
others, secrets and personal details, and found none. It opened some files and only searched the rest by pattern, so code
copied without any marker would not be caught. No person has reviewed the check. The text of pull requests and issues is
not examined.

## Purpose

Wikion · NCO is a reference wiki on neural combinatorial optimization, for research and teaching, with no
tie to a business, paid service or sponsorship.

## Reporting a problem

If you hold rights in something here, are the author of a source, or noticed a wrong or missing credit, tell us. We want
to hear it and fix it.

- **Public:** open an issue with the form "Copyright or attribution concern"
  ([the form](.github/ISSUE_TEMPLATE/copyright-or-attribution.yml)). Do not put private information in it.
- **Private:** if the repository's Security tab shows "Report a vulnerability", use it and say that it is a copyright or
  credit concern. The feature is GitHub's, made for security reports; we have not tested it for this use. If it is not there, open an issue that says only that
  you want to be contacted privately. You do not need to give details in public.

What we aim to do:

- Acknowledge within 14 days.
- While we look into a credible concern from a rights holder, take the disputed material out of the current files and
  the site.
- Say what we decided and why, and correct, credit, rewrite or remove as needed.

A paper's page can be taken down to a listed entry or removed, and a listed entry removed; the steps are in
[Removing a paper](nco/workflows/paper-steps.md#removing-a-paper). Removal covers the current files and the site we publish. Earlier versions can remain in the git history, in issues and
pull requests, and in copies other people made; ask if one of those matters to you. Reporting here does not limit any other step open to you.
