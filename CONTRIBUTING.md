# Contributing

Wikion · NCO is written by AI agents under written rules, and people decide what goes in. There are several ways to
help; adding a paper is only one of them.

## Ways to help

```mermaid
flowchart TD
  Q(I want to...):::person
  Q --> A("A · add a paper's page"):::none
  Q --> L("B · list a paper: link and tags only"):::none
  Q --> C("C · correct a page"):::none
  Q --> R("D · ask for a removal"):::none
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef none fill:transparent,stroke:#8a9099,stroke-width:2px
```

A to D are the paths in the [architecture map](docs/ARCHITECTURE.md#what-can-you-do), which also shows each one step by step, and a new shared page (E) and a benchmark or review page (F).

| You want to | Do this |
|---|---|
| tell us a page or a number is wrong | open an issue that names the page and the source; for a copyright or credit concern, see [Reporting a problem](RIGHTS.md#reporting-a-problem) |
| add a paper with its page and code | follow [Adding a paper](README.md#adding-a-paper); who may add a page is in [paper-steps](nco/workflows/paper-steps.md#who-may-add-a-page) |
| list a paper that has no page | anyone may: a link and tags, checked against the paper ([Listing a paper](nco/workflows/paper-steps.md#listing-a-paper)) |
| correct a page that is already merged | anyone may propose it; the rules are in [Correcting a merged paper](nco/workflows/paper-steps.md#pull-request-rules) |
| read a page and say whether it is right | a person's check counts only when that person explicitly confirms the page ([how checks are recorded](core/rules/okf-conventions.md)); open an issue that names the page, and a maintainer will tell you how it is recorded |
| change a rule, a check or the structure | open an issue first and describe the change; the rules are in `AGENTS.md`, `core/` and `nco/`, and a rules change is reviewed on its own |
| work on the agents or the site | read the [architecture map](docs/ARCHITECTURE.md) first |

Open pull requests from your own fork of this repository: only the maintainers can push branches to it. The main checks of a pull request from a fork wait until a maintainer approves the run; the file-policy check of a paper or listed pull request runs at once.

Before you open a pull request, run `bash tools/check_all.sh`, and for a paper `uv run python tools/check_paper_pr.py`.
A paper pull request holds only that paper's page, its code folder and its model file. By opening a pull request you
confirm that you have the right to contribute the work and agree that it is published under the repository's licences
([RIGHTS.md](RIGHTS.md#licence)). Only arXiv copies, or publisher copies under a Creative Commons licence, are read as
sources.

## The agents

The work is divided between roles that do not depend on any agent tool: any coding agent that reads
[`AGENTS.md`](AGENTS.md) can play them. The roles are defined in [`core/agents/`](core/agents/README.md) and, for the
code, in [`nco/agents/`](nco/agents).

A person starts each one. The letters under a role are the paths it works on (A to F, above).

```mermaid
flowchart LR
  a("<b>research-analyst</b><br/>proposes what to add<br/>A B C"):::writer ~~~ b("<b>knowledge-curator</b><br/>writes the pages<br/>A B C E"):::writer ~~~ c("<b>code-implementer</b><br/>writes the code<br/>A C"):::writer ~~~ d("<b>literature-reviewer</b><br/>reviews, benchmarks<br/>F"):::writer
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
```

```mermaid
flowchart LR
  e("<b>scientific-validator</b><br/>checks against the paper<br/>A B C E F"):::checker ~~~ f("<b>code-reviewer</b><br/>checks code is readable<br/>A C"):::checker ~~~ g("<b>paper-pipeliner</b><br/>runs the others for one paper<br/>A B C F"):::writer
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
```

The outline boxes check and change nothing; the last box runs the others, stopping where you approve.

| Role | Kind | What it does |
|---|---|---|
| [research-analyst](core/agents/research-analyst.md) | maker | reads one paper and prepares the short analysis a person approves |
| [literature-reviewer](core/agents/literature-reviewer.md) | maker | sorts candidate papers into the backlog and analyses surveys, reviews and benchmarks |
| [knowledge-curator](core/agents/knowledge-curator.md) | maker | writes an approved paper into the wiki |
| [code-implementer](nco/agents/code-implementer.md) | maker | writes and runs the PyTorch reimplementation |
| [scientific-validator](core/agents/scientific-validator.md) | checker | re-checks a page against the paper and its official code; never the author of what it checks |
| [code-reviewer](nco/agents/code-reviewer.md) | checker | reviews the readability of the code, not the science |
| [paper-pipeliner](core/agents/paper-pipeliner.md) | orchestrator | runs the roles in order for one paper |

[How the agents are used, who runs what and when](docs/ARCHITECTURE.md#how-it-works) is in the architecture map, and
the per-tool setup is in the [guides](docs/guides/README.md). More roles can be added the same way, for example auditors
that look for stale pages or librarians that keep the lists in order; if you want one, open an issue that says what it
would read, what it may write and who would run it.
