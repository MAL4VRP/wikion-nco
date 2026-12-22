# Site: the wiki's pages and its data views

A read-only, static site (Astro) for the wiki. It reads `../../content/wiki` in place and never writes to it. Nothing runs an LLM, at build
time or in the browser: every value is a field of the wiki or a deterministic script rule.

- **Wiki pages**: every page of `content/wiki/`, rendered (math, tables, footnotes), with a sidebar, links rewritten for the site, and search.
- **Home graph**: domain chips filter it (`?domain=routing`); its panel follows light, dark and the colour menu, and papers are in the wiki's accent.
- **Data views**: **Home** (`/`), **Explorer**, **Coverage** and **More views** (Results, Pipeline, Learning and environment, Ideas,
  Literature timeline), drawn from data the Python generators extract from the wiki.
- **Papers**: a processed paper's page (`/papers/<key>/`) shows its summary and, when its code has `# wiki:` markers, the
  **linked view**: the decomposition boxes, the network drawing and the code, linked. The wiki's own front page is at `/wiki/`.

You need Node, [uv](https://docs.astral.sh/uv/) and Graphviz's `dot`.

```bash
cd frontend/site
npm ci --ignore-scripts           # Node >= 22.23.4; the lock file pins every version (npm install also works)
npm run build                     # makes or refreshes the data if needed, then astro build and the Pagefind search index of dist/
npm run check                     # checks dist/ against the wiki
npm test                          # a fixture wiki + the data views + search + the paper page; Chrome is needed for the browser tests
npx astro preview                 # serve dist/ at http://localhost:4321
SITE_BASE=/wikion-nco npm run build && SITE_BASE=/wikion-nco npm run check    # as GitHub Pages would serve it
```

CI: `.github/workflows/site.yml` generates the data from the checkout, runs the data contract tests
(`uv run pytest frontend/tests/test_data_contract.py`), then build, check and test with Chrome required. It runs on every change
under `frontend/`, `content/wiki/`, `content/code/`, `content/meta/`, `core/`, `nco/`, `tools/` or `tests/`, or to `wikion.yaml` or the Python lock, and it
publishes `dist/` to GitHub Pages only on a push to `main` of `MAL4VRP/wikion-nco`, built under
`/wikion-nco`.

**A red `site` job means something is broken, possibly on `main` already.** The build check reads every page of the wiki on every
pull request, on purpose: a broken link or formula is seen at once, and a pull request that did not cause it can still turn red. The
message names the page. Fix it on `main` and rerun the job. (Seen once: a link on one paper's page, broken on `main`, would have failed
the next paper's pull request; it was fixed on `main` 12 minutes later.)

## How it is built

- **Content**: `src/content.config.ts` is a collection over `../../content/wiki/**/*.md`, ids kept as the file path (so `AM_Kool_2019` keeps its
  case); pages without frontmatter (the `index.md` files, `log.md`) are allowed.
- **Repository address**: the "on GitHub" links use `SITE_REPO`, else git's `origin`. Any user, password or token in it is dropped
  (`scripts/repo-url.mjs`); without a usable address (a local-path remote, say) the build stops and says to set `SITE_REPO`.
- **Links**: `src/plugins/wiki-links.mjs` turns relative links into site links (`../papers/X.md#a` -> `/papers/X/#a`); relative links that
  leave the wiki (`../../code/...`) become GitHub `blob`/`tree` links on `main`.
- **Math**: `remark-math` and `rehype-katex` (`throwOnError: false`). Pages with math preload the two main KaTeX fonts
  (`components/KatexPreload.astro`); I did not measure the benefit. Tables are wrapped so a wide table scrolls inside the page.
- **Search**: Pagefind indexes `dist/` after the Astro build (`scripts/build.mjs`); the box in the header (`/` focuses it, `?q=...` opens a
  search). KaTeX's visual copy of each formula is excluded. Only wiki pages are indexed. `astro dev` has no index.
- **Layouts**: `layouts/Base.astro` is the shell of every page (header: main menu, search, colour scheme).
  `Page.astro` adds the wiki sidebar, `Views.astro` the data-view container, `Paper.astro` the paper
  page (sections in a left column, a picker of every processed paper, links to the page in the Wikion repository and, when the wiki lists one, to the authors' code). The brand (logo, "Wikion" and
  the NCO tag; name and colour in `src/lib/brand.js`, the drawing in `src/lib/logo.js`, also the favicon) links to Home; the menu is Explorer, Papers, Benchmarks, Coverage, More views, Wiki.
- **Styles**: `styles/base.css` (tokens, colour schemes, header; global), `wiki.css` (sidebar, `.prose`, paper page), `views.css` (every rule
  scoped under `.views`, so a data-view component can sit inside a wiki page). Only processed papers and the data views load `views.css`.
- **Data views**: `src/views/*.js` take the data, the base path and the DOM they work on (no globals), so Node tests can run them.
  `src/pages/{index,explorer,coverage,views}.astro` are thin pages. Math there uses the installed KaTeX, not a CDN.
- **Papers and benchmarks**: benchmark and library pages have the same layout with their own fixed section list (`src/pages/benchmarks/[key].astro`). Processed papers (those `data.json` knows) have their own route, `src/pages/papers/[key].astro`; every other wiki page is
  `[...slug].astro`. `PaperGlance.astro` (facets and trust, rendered at build time) and `LinkedView.astro` (this paper's entry of
  `link-data.json`, linked by `src/views/linked.js`) go above the wiki text; the page's own heading is shown first and the article's copy
  is hidden but kept for search and anchors. The last paper visited is remembered in the browser (`localStorage`), and the menu's Paper
  page entry opens it (the default is the first paper with a drawing). The header's height is published as `--header-h` so sticky
  columns and scroll margins follow it when it wraps. The section links are the same list for every paper (`src/lib/sections.js`: Summary, Decomposition, graph and code, and the 14
  headings that most paper pages share, in their usual order); a section a paper lacks is grey and does not link, and a paper's other
  headings are listed below a line under "Paper-specific sections". A paper's heading is matched to an entry by its start ("Reported results
  — Table 1 (...)" is "Reported results"; the full heading is the tooltip). The list is a display convention, not a wiki rule (the rules
  fix only five of the headings); `npm test` fails if a wiki rename makes an entry match fewer than 60% of the papers, and only reports a
  single paper with many unmatched headings.

## Generated data

`frontend/tools/build_data.sh` runs the four generators in order and stops at the first failure:

| Generator | Writes |
|---|---|
| `tools/extract_data.py` | `src/data/data.json`: papers, results, ideas, backlog and counts; it also runs the wiki checks |
| `tools/extract_tips.py` | `src/data/tips.json`: role definitions, and which page each problem tag belongs to (from `content/wiki/problems/index.md`) |
| `tools/model_graphs.py` | the drawings, in `frontend/model-data/` (torchview, pinned in the script) |
| `tools/extract_links.py` | `src/data/link-data.json`: boxes, drawing and code of each paper |

`scripts/build.mjs` copies the drawings to `dist/model-data/graphs/` (`MODEL_DATA` points at another folder). None of these files is
committed (`frontend/.gitignore`).

**You do not have to remember to generate it.** `npm run build`, `npm run dev` and `npm test` first run `scripts/data.mjs`:

| The data is | What happens |
|---|---|
| missing, or its inputs changed (a pull, a branch switch, an edit, committed or not) | it is generated again (about half a minute), then the command goes on |
| current | nothing; the command goes on at once |
| not generatable here (no uv or Graphviz) | the command stops and says what is missing; `SITE_DATA=keep npm run build` uses the data there is and warns |

"Changed" is decided by content: a fingerprint of the input files (`INPUTS` in `scripts/data.mjs`) is stored with the data. Not covered:
edits made while `npm run dev` is already running (restart it, or `npm run data`), and `npx astro build` or `preview`, which skip the check.

**Paper pull requests.** A paper PR carries the paper's own files, not the wiki's derived files (`content/meta/papers.json`, the ideas tables, the
generated blocks), which are assembled after the merge. CI therefore runs `build_data.sh --assemble`, which assembles them in its
throwaway checkout first, as `tools/check_paper_pr.py` does on a copy. Without that step the generators succeed with wrong counts, and a
contract test fails. `--assemble` rewrites `content/wiki/` and `content/meta/`, so the script refuses it unless `CI=true`; to build a paper branch
locally, `content/meta/papers.json` must list the paper (`extract_data.py` stops and says so).

A model whose drawing fails is reported and shown without one; it does not stop the build. Only one generation runs at a time (a second one
waits, `tools/lock.sh`): two at once break each other's drawings.

## What `npm run check` verifies

- every page of the wiki was built, plus the 4 data views;
- every internal link and anchor in the built HTML resolves (a data view linking to a paper page that does not exist fails), as does every
  image and script a page loads; no `.md` link and no relative link is left (anchors into a data view, such as `/views/#Results`, are tab names opened by script and cannot be checked here);
- a formula whose source has a TAB or a doubled backslash fails it (broken math escapes: KaTeX accepts them, so they are not
  KaTeX errors, but they render wrongly; the wiki's own build refuses them too);
- it reports, without failing: formulas KaTeX could not parse (printed in its error colour; 0 today) and formulas that read like prose, such
  as two dollar amounts in one paragraph (0 today).

## Tests (`npm test`)

- `tests/fixture/` is a tiny repository (`content/wiki/` and `content/code/`) with deliberate quirks: pages without frontmatter or title, two broken links,
  links leaving the wiki, a footnote label shared by three pages, a wide table, broken math, currency, a long page. Three fixture pages
  carry real paper keys (the data is real, the pages are fixtures). `tests/site.test.mjs` builds it at the root and under `/Wikion`
  (`WIKI_DIR`, `REPO_DIR`, `SITE_OUT`, `SITE_CACHE` also point the build at any other wiki) and asserts what the site and the checker make of
  each quirk: links, titles, footnotes, math, scoped styles, the header, the menu, search, the paper layout and its section links.
- The browser tests drive headless Chrome over the DevTools protocol (Node's built-in WebSocket): each data view and paper page renders with
  no uncaught exception or console error; a click on a decomposition box lights modules in the drawing and shows code; search finds pages.
  They skip when Chrome is missing, unless `REQUIRE_CHROME=1` (set in CI).
- `tests/views.test.mjs` runs the data views' code against the real `data.json` with a small DOM stand-in (wrong numbers, junk text,
  filters, links under the base, the tab order, the last-paper memory, the linked view without a drawing, the problem-tag mapping).
- `tests/escaping.test.mjs` appends a hostile payload (`"><u>PWN</u>'`) to every string of the real data (and to the Explorer's URL parameters),
  renders every data view and the linked view against a stand-in DOM, and fails if the raw payload appears in any HTML they write; it also
  fails on a `javascript:` link taken from `official_code.url`. A new place that writes wiki data into HTML without `esc()` (from
  `src/views/common.js`, which escapes `& < > " '`) fails here. Links from the data go through `safeUrl()` (http and https only). The JSON
  embedded in a `<script>` tag goes through `jsonForScript()` (`src/lib/json.js`).
- `tests/lib.test.mjs` tests the section-link label rule, the section list and `jsonForScript`.
- Not tested: hovering and dragging on the Home graph.

## Not done yet

- Box tags on paper pages are on `main`: annotated blocks (wiki text beside code) can now be built from the wiki's own
  pairing; the site does not have them.
- Traced box modules are not on `main`: `model_graphs.py` still traces the example step itself; when they land,
  `extract_links.py` reads `box_modules_traced` from `content/meta/models` and that code goes.

## Notes

- Astro 7's default Markdown processor is not unified, so remark/rehype plugins need `@astrojs/markdown-remark` (installed).
- One early headless screenshot showed blank formulas. I first blamed KaTeX's `font-display: block`; later screenshots, with and without
  preloaded fonts and with waits from 0.2 to 30 s, all showed them, so the cause is not established.
