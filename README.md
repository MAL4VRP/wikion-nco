<div align="center">
  <p>
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wikion-nco-dark.svg">
      <img src="assets/brand/wikion-nco-light.svg" alt="Wikion · NCO" width="420">
    </picture>
  </p>
  <p><em>From papers to knowledge: a reference wiki on neural combinatorial optimization.</em></p>
  <p>
    <a href="https://mal4vrp.github.io/wikion-nco/"><strong>Browse the site</strong></a> ·
    <a href="content/wiki/index.md">Read it here</a> ·
    <a href="#adding-a-paper">Add your paper</a> ·
    <a href="#what-to-trust-and-how-far">What to trust</a> ·
    <a href="CONTRIBUTING.md">Contribute</a>
  </p>
</div>

<p align="center">
  <a href="https://mal4vrp.github.io/wikion-nco/">
    <img src="assets/screenshots/home-graph.png" width="720"
      alt="The site's graph: papers, the problems they solve and the role of their solver, drawn as linked dots.">
  </a>
  <br><em>On the site: papers, the problems they solve and the role of their solver. Hover a node to see its links.</em>
</p>

Wikion · NCO reads papers on neural combinatorial optimization and takes each model apart into the same modules. It links every part to the components, methods and problems it shares with other models, so that one paper becomes an entry point into the field and models can be compared part by part.

This [modular decomposition](content/wiki/methods/modular-decomposition.md) is the wiki's own synthesis and its main view. Around it are pages on the problems, the components and the training and inference methods, with a PyTorch reimplementation next to each processed model that has one, and the [ideas](content/wiki/ideas/index.md) the papers state and the agents propose.

The pages are written by AI agents from the primary papers, and no page is marked as reviewed by a person yet
([what to trust](#what-to-trust-and-how-far)). Coverage is early: the
[home page](https://mal4vrp.github.io/wikion-nco/) counts the models and libraries that have a full page, other papers and libraries are listed with a link and tags, and the comparison fills up as pages are added.

<details>
<summary><strong>The eight modules, and how a paper page links them to the network and the code</strong></summary>

| | Module | The question it answers |
|---|---|---|
| M1 | Problem and environment | What are the state, action, transition and reward? |
| M2 | Input representation | What does the model see? |
| M3 | Architecture | Which network blocks compute the output? (embeddings, encoder, decoder, pointer) |
| M4 | Decision | What does the learned part output, and which rule does it replace? |
| M5 | Feasibility | How are constraints enforced? |
| M6 | Learning | How are the parameters obtained? |
| M7 | Search and inference | What happens around the trained model at test time? |
| M8 | Composition | How are parts of the problem or several solvers combined? |

The [modular decomposition](content/wiki/methods/modular-decomposition.md) compares the covered models module by module.

<p align="center">
  <a href="https://mal4vrp.github.io/wikion-nco/papers/RLOPTW_Gama_2021/">
    <img src="assets/screenshots/linked-view.png" width="800"
      alt="A paper page on the site: one box per module, the network drawing and the code, linked. The embeddings box is selected.">
  </a>
  <br><em>On a paper page, click a module to see it in the network and in the code.</em>
</p>

</details>

## What you will find

| If you want to | Go to |
|---|---|
| start from a problem | [problems](content/wiki/problems/index.md) |
| understand a building block | [components](content/wiki/components/index.md) |
| browse by facet | [taxonomy](content/wiki/taxonomy.md) |
| see the open questions and limitations the papers state | [ideas from papers](content/wiki/ideas/from-papers.md) |
| look up a paper | [registry of processed papers](content/wiki/papers/index.md#registry) |
| find a dataset, a library or a measured comparison | [benchmarks](content/wiki/benchmarks/index.md) and [libraries](content/wiki/benchmarks/libraries.md) |

The [site](https://mal4vrp.github.io/wikion-nco/) is the easier way to read: on GitHub a page opens with its metadata
table, which is long on paper pages.

## How a paper gets in

```mermaid
flowchart LR
  a(you name<br>a paper):::person --> r(an agent reads it<br>and proposes):::writer --> y(you<br>approve):::person --> w(it writes the<br>page and code):::writer --> c(another agent<br>checks them):::checker --> m(a maintainer<br>merges):::person
  classDef person fill:#e0a458,stroke:#e0a458,stroke-width:2px,color:#0b1020
  classDef writer fill:#7b9bff,stroke:#7b9bff,stroke-width:2px,color:#0b1020
  classDef checker fill:transparent,stroke:#7b9bff,stroke-width:3px
```

The submitter's own coding agent reads the paper and proposes what to write, and the submitter approves that. Another
agent then checks the page, and a maintainer can change or reject it before merging. The paper stays the source: the wiki
summarises it in its own words and cites it. It does not replace the original papers or code: if you use a method, read
its authors' work and cite them.

Which agent does what is in the [agent roles](core/agents/README.md) and the
[architecture diagrams](docs/ARCHITECTURE.md#how-it-works); the paths into the wiki are in
[What can you do?](docs/ARCHITECTURE.md#what-can-you-do).

## What to trust, and how far

- **The pages and the code are written by AI agents, and no page is marked as reviewed by a person yet (December
  2026).** The workflow asks a person to approve each paper's analysis before it is written into the wiki, and a person
  merges the change. Neither means that a person has checked the page.
- **On a paper page, verified means checked again by another agent.** A page marked machine-confirmed was re-read
  against its sources by an agent that did not write it, which can be the same model in a fresh context. A paper page can also be
  unverified, or have changed since its last check. A paper page's level is the `trust` field of its entry in
  [`content/meta/papers.json`](content/meta/papers.json), and a generated page's frontmatter names the model that wrote
  it.

<details>
<summary>Other pages, claims, the code, coverage and the maintainers' own papers</summary>

- **On other pages the check covers the text, not the papers' results.** The hand-written text of the pages on methods,
  components and problems has been checked by an agent, and many of them show the date in a "Text last checked" line.
  Their generated tables draw on paper pages and on listed entries, whose tags an agent checked against the source; the
  ranking draws on paper pages.
- **Claims should be traceable.** The rules require a source for every claim, and ask that a detail that could
  not be checked against its source be marked on its page as still to verify.
- **The code is a reimplementation**, and a folder may follow the authors' official code in places (see the
  [Disclaimer](#disclaimer)). Not every processed paper has one, and each paper page says what was run: untested,
  smoke-tested or reproduced. A reproduced result states its weights, test set
  and decoding. Those reproduced so far use the authors' released weights, so they check the inference code. Training a model from scratch to reproduce the paper's results has not been done.
- **Coverage is partial**, and deepest on routing problems.
- **Maintainers' own papers** get the same agent check as any other, and the page says when an author submitted it. The first full pages, [OPTW](content/wiki/papers/RLOPTW_Gama_2021.md) and [MAEnvs4VRP](content/wiki/benchmarks/MAEnvs4VRP_Gama_2026.md), are of work that maintainers wrote or co-wrote.

</details>

If you find an error, please open an issue that names the page and the source.

## Adding a paper

Open the repository with a coding agent that reads [`AGENTS.md`](AGENTS.md) and send it the request in
[the paper pipeline prompts](content/meta/paper-analysis-prompt.md). It names one paper, by arXiv link, DOI, PDF or
title; the agent reads the paper and its code, shows you a short analysis and stops, and writes the page only after you
approve. You then open the pull requests, from your own fork of this repository: only the maintainers can push branches to it. This takes a while and uses your own agent's tokens. A page, with its code, is
added by the paper's authors, or by a maintainer with their authorization or where there is no rights issue
([who may add a page](nco/workflows/paper-steps.md#who-may-add-a-page)). Anyone may list a paper that has no page.

If the paper needs a problem, component or results table that has no page yet, that page goes first, in its own pull request, and the paper's pull request follows once a maintainer has merged it. The agent says so in its analysis, before you approve.

<details>
<summary>The request, the steps and listing a paper</summary>

The request looks like this, with your paper in the brackets:

```text
Run the paper-pipeliner role on https://arxiv.org/abs/[arXiv number], key [Model_Author_Year].
Commit: do not commit.
```

The agent writes the page after you approve, with the second message of the same file. You then open the pull requests:
a new problem page, component page or results table goes first, then the paper's own page and code.

It works for a paper that is not in the [backlog](content/meta/backlog.md) yet: the agent first asks you to confirm that
it should be added. If you do not know the paper's key, ask the agent to propose one. Only arXiv copies, or publisher copies under a Creative Commons licence, are read.

Before you start, look for an open pull request or issue on the same paper, and if there is none open an issue naming
it. A maintainer frees a claim that has gone quiet.

**Listing a paper.** A listed paper has no page: a link and tags, checked against the paper. Send your agent the third
message of [the same file](content/meta/paper-analysis-prompt.md). To correct an entry, list the paper again the same way; to correct a page, see
[the pull request rules](nco/workflows/paper-steps.md#pull-request-rules); to ask for a removal, see
[Reporting a problem](RIGHTS.md#reporting-a-problem).

</details>

Other ways to help, and how the agents are set up, are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Run it

<details>
<summary>Set up, smoke test, build the site</summary>

The code and checks use [uv](https://docs.astral.sh/uv/), Python 3.11 or later and CPU PyTorch. Windows is not tested.

```bash
uv sync
uv run python content/code/RLOPTW_Gama_2021/model.py    # smoke test of one reimplementation
bash tools/check_all.sh                             # every check; needs a bash newer than the 3.2 that macOS ships
```

To build the site on your machine (also needs Node 22.23.4 or later and Graphviz's `dot`):

```bash
cd frontend/site
npm ci --ignore-scripts
npm run build
npx astro preview                                   # http://localhost:4321
```

</details>

## What is where

<details>
<summary>The folders of the repository</summary>

| Folder | Holds |
|---|---|
| [`content/wiki/`](content/wiki/index.md) | the knowledge base, an OKF bundle of Markdown pages; [where each kind of source goes](docs/ARCHITECTURE.md#where-does-it-go) |
| `content/code/` | one self-contained reimplementation per folder, named after its paper |
| `content/meta/` | bookkeeping: the paper backlog and the registry data |
| `core/` | rules, agent roles, workflows and checks that any Wikion can use |
| `nco/` | what belongs to this topic: vocabulary, rules, code roles, generator and tests |
| `frontend/` | the read-only site built from the wiki and the code |
| `tools/`, `tests/` | repository commands and checks ([what each check covers](tests/README.md)) |
| `docs/` | project documentation, starting with the [architecture map](docs/ARCHITECTURE.md) |

How the parts fit together, which agent does what and what each path looks like are in the
[architecture map](docs/ARCHITECTURE.md). Read it, and `AGENTS.md`, before changing rules or code.

</details>

## Disclaimer

Wikion may contain errors, inaccuracies or omissions, and it is provided "as is", without warranty of any kind. As far as
the law allows, the maintainers and contributors accept no liability for any use of it. It does not replace the original
papers, which remain the authoritative source.

The code in `content/code/` is a reimplementation for study and reference. It is not published or endorsed by the papers'
authors. A folder may follow the authors' official code in places, sometimes closely; those places are meant to be marked
`OFFICIAL CODE`, and the marks may be incomplete. Some scripts download weights and test data from the authors' sources
when you run them; none of that is stored here.

Before you use, adapt or redistribute any of this code, check the licence and copyright terms of the original repository named in the file or on the paper page. Those terms may apply to parts of this code and to the downloads, and may limit use, for example to research or non-commercial use. We grant no rights over material that belongs to others, and where the original has no licence, you should not assume you may reuse it. As far as the law allows, the maintainers and contributors accept no liability for any use that does not comply with those terms.

**Rights holders.** If you believe content here infringes your rights, or you see a wrong or missing credit, tell us:
see [Reporting a problem](RIGHTS.md#reporting-a-problem). We aim to review it and to remove or correct the content where that is right.

## Licence

Everything outside `content/`, and the code in `content/code/`, is under the [MIT licence](LICENSE); the text and data
elsewhere in `content/` are under [CC BY 4.0](LICENSE-CC-BY-4.0). Third-party material keeps its own terms and is covered
by neither. Where a folder follows code for which no licence was found, we license only what is our own in it.
Code that follows another repository names its source in the
file. The details, and what is not yet solved, are in [RIGHTS.md](RIGHTS.md#licence). Notices for third-party material are in [THIRD-PARTY.md](THIRD-PARTY.md). To report a copyright or
attribution concern, see [Reporting a problem](RIGHTS.md#reporting-a-problem).
