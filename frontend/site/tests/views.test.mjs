// The data views (Home, Explorer, Coverage, More views) rendered with a small DOM stand-in: against made-up data (fixture/sample-data.mjs), so
// that no behaviour depends on which papers the wiki holds, and, where the test says "on the real data", against the generated data (REAL).
// Ported from frontend/tests/pages.test.mjs. They catch wrong numbers and junk text; layout and errors are checked in a browser
// by tests/site.test.mjs. Run: npm test
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { LEVELS, tabs as coverageTabs } from '../src/views/coverage.tabs.js';
import { tabs as viewsTabs } from '../src/views/views.tabs.js';
import { runTabs } from '../src/views/runner.js';
import { mountLastPaper } from '../src/views/lastpaper.js';
import { mountLinked } from '../src/views/linked.js';
import { graphExtras, graphSelection, graphShow, homeStats, queueBar } from '../src/views/home.js';
import { helpers } from '../src/views/common.js';
import { wikiGraph } from '../src/views/wikigraph.js';
import { mountExplorer } from '../src/views/explorer.js';
import { data as D, linkData as SAMPLE_LINKS, tips as SAMPLE_TIPS } from './fixture/sample-data.mjs';

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const REAL = JSON.parse(fs.readFileSync(path.join(site, 'src/data/data.json'), 'utf8'));
const BASE = '/Wikion';

function element(id) {
  return {
    id, hidden: false, style: {}, _h: '', _t: '', value: '', dataset: {},
    classList: { toggle() {}, add() {}, remove() {}, contains: () => false },
    set innerHTML(v) { this._h = v; }, get innerHTML() { return this._h; },
    set textContent(v) { this._t = v; }, get textContent() { return this._t; },
    querySelector() { return null; }, querySelectorAll: () => [], appendChild() {}, addEventListener() {},
  };
}
// The stand-in knows only the ids a real page would have: those written in the pages and layouts, and those a view has put in the HTML
// it wrote. An id that does not exist is null, as in a browser, so a mistyped id fails here. Handlers are tested in Chrome (site.test.mjs).
const PAGE_IDS = new Set(['pages/index.astro', 'pages/explorer.astro', 'pages/coverage.astro', 'pages/views.astro', 'layouts/Base.astro']
  .flatMap((f) => [...fs.readFileSync(path.join(site, 'src', f), 'utf8').matchAll(/\sid="([A-Za-z0-9_-]+)"/g)].map((m) => m[1])));
function dom() {
  const els = {};
  const written = (id) => Object.values(els).some((e) => e._h.includes(`id="${id}"`));
  const document = { getElementById: (id) => (els[id] ?? (PAGE_IDS.has(id) || written(id) ? (els[id] = element(id)) : null)), documentElement: {}, body: {}, createElement: () => element('x') };
  return { document, els };
}
const text = (html) => html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
const BAD = /undefined|NaN|\[object|\bnull\b/;
// Behaviour is tested on made-up records, built from the shape of a real one: a test must not depend on what today's wiki happens to say,
// or an ordinary wiki change (a renewed check, a finished draft, a new domain) would turn the site's CI red.
const paper = (key, change = {}) => { const p = structuredClone(D.papers[0]); return { ...p, ...change, key, facets: { ...p.facets, ...change.facets }, cov: { ...p.cov, ...change.cov } }; };
const only = (...papers) => ({ ...D, papers, benchmarks: [], listed: [], listed_benchmarks: [] });
const listed = (html) => (html.match(/<a class="t"/g) || []).length;      // Explorer rows; the "no paper matches" row is not one
const history = { replaceState() {} };

function runPage(V, hash = '') {
  const { document, els } = dom();
  const api = runTabs({ V, document, location: { hash }, history });
  return { api, els };
}

// Junk is looked for in the raw markup (an attribute such as style="width:NaN%" is invisible in the text) of every element a view writes.
const junk = (els) => Object.values(els).flatMap((e) => { const m = e._h.match(new RegExp(`.{0,40}(?:${BAD.source}).{0,40}`)); return m ? [`#${e.id}: ${m[0]}`] : []; });

// every tab of More views and Coverage, and the Explorer, rendered and searched for junk; returns the ids that were written to
function renderAll(D) {
  const seen = new Set(), checked = new Set();
  for (const [name, mk] of [['views', viewsTabs], ['coverage', coverageTabs]]) {
    const { document, els } = dom();
    const V = mk(D, BASE, document);
    const { show, names } = runTabs({ V, document, location: { hash: '' }, history });
    for (const n of names) {
      show(n);
      assert.ok(els.out._h.length > 200 || els.out._h.startsWith('<p class="msg">'), `${name} ${n}: nothing rendered`);   // or a note that there is nothing
      assert.deepEqual(junk(els), [], `${name} ${n}: undefined, NaN, null or [object`);
      for (const e of Object.values(els)) { assert.ok(!e._h.includes('\t'), `${name} ${n}: TAB in #${e.id}`); checked.add(e.id); if (e._h) seen.add(e.id); }
    }
  }
  const { document, els } = dom();
  mountExplorer(D, BASE, { document, location: { search: (D.listed ?? []).length ? '?Show=all' : '' }, history });
  assert.deepEqual(junk(els), [], 'Explorer');
  return { seen, checked };
}

test('every More views tab and Coverage render without junk, in their markup too, backlog rows and idea cards included', () => {
  const { seen, checked } = renderAll(D);
  for (const id of ['out', 'ib', 'bl']) assert.ok(seen.has(id), `#${id} was checked`);
  assert.ok(checked.has('rb'), '#rb was checked');                         // the Results rows: empty while nothing has been run
});

test('on the real data, every tab renders without junk', () => { renderAll(REAL); });

test('the junk check sees junk in an attribute and in a list that a tab fills afterwards', () => {
  assert.equal(junk({ a: { id: 'a', _h: '<div style="width:NaN%">ok</div>' } }).length, 1);
  assert.equal(junk({ a: { id: 'a', _h: '<a href="/x/undefined/">ok</a>' } }).length, 1);
  const { document, els } = dom();
  runTabs({ V: viewsTabs({ ...D, backlog: [{ title: 'x', scope: undefined }] }, BASE, document), document, location: { hash: '#Pipeline' }, history });
  assert.ok(junk(els).some((m) => m.startsWith('#bl:')), junk(els).join());
});

test('a tab name in the URL hash opens that tab', () => {
  const { document, els } = dom();
  const V = viewsTabs(D, BASE, document);
  runTabs({ V, document, location: { hash: '#Results' }, history });
  assert.equal(els.ask._t, V.Results.ask);
});

test('Coverage lists every paper with a link to its page under the base', () => {
  const { document, els } = dom();
  const V = coverageTabs(D, BASE, document);
  runTabs({ V, document, location: { hash: '' }, history });
  for (const p of D.papers) assert.ok(els.out._h.includes(`href="${BASE}/papers/${p.key}/"`), `Coverage misses ${p.key}`);
  assert.doesNotMatch(els.out._h, /paper\.html/);
});

test('partial runs are not counted as reproduced', () => {
  const some = paper('Some_Rows_2020', { cov: { repro: { reproduced: 2, partial: 3, 'not-run': 1 }, result_rows: 6 } });
  const none = paper('No_Rows_2021', { cov: { repro: { reproduced: 0, partial: 0, 'not-run': 0 }, result_rows: 0 } });
  const { document, els } = dom();
  mountExplorer(only(some, none), BASE, { document, location: { search: '' }, history });
  assert.match(text(els.rows._h), /2 of 6 \+3 partial/);
  assert.doesNotMatch(text(els.rows._h), /5 of 6/);
  assert.equal(listed(els.rows._h), 2);
  assert.match(els.count._t, /2 of 2/);
});

test('Explorer filters by a facet in the URL', () => {
  const data = only(paper('A_One_2020', { facets: { problems: ['tsp'] } }), paper('B_Two_2021', { facets: { problems: ['knapsack'] } }), paper('C_Both_2022', { facets: { problems: ['tsp', 'knapsack'] } }));
  const { document, els } = dom();
  mountExplorer(data, BASE, { document, location: { search: '?Problem=knapsack' }, history });
  assert.equal(listed(els.rows._h), 2);
  assert.doesNotMatch(els.rows._h, /A_One_2020/);
  for (const m of els.rows._h.matchAll(/href="([^"]+)"/g)) assert.match(m[1], new RegExp(`^${BASE}/papers/[A-Za-z0-9_]+/$`));
});

test('Learning shows the structured numbers as numbers (no learning rate of 0)', () => {
  const small = paper('Small_Rate_2020', { training_summary: [{ problems: ['tsp'], optimizer: 'adam', learning_rate: 0.0001, batch_size: 512, epochs: 100 }] });
  const { document, els } = dom();
  runTabs({ V: viewsTabs(only(small, ...D.papers), BASE, document), document, location: { hash: '#Learning and environment' }, history });
  const t = text(els.out._h);
  assert.match(t, /lr 0\.0001/);
  assert.doesNotMatch(t, /lr 0[ ,]/);
  for (const p of D.papers.filter((q) => q.training_summary.length)) {
    const short = p.key.split('_')[0] + ' ' + p.key.split('_')[2];
    assert.ok(t.includes(short), `Learning misses ${short}`);
  }
});

// The Results tab starts on TSP, the first setup, its last ranked column. Made-up rows keep the test off what today's wiki says.
const setupOf = (rows, extra = {}) => ({ view: 'results-tsp-1', label: 'TSP, uniform', columns: ['$n=20$', '$n=100$'], column: 1, rows, ...extra });
const row = (paper, change = {}) => ({ paper, method: 'RL, greedy', source: 'Table 1', metric: 'length', status: 'reproduced', weights: 'official',
  test_set: { name: 'official', instances: 10000 }, decoding: 'greedy', date: '2026-11-16',
  values: [{ text: '3.85 (0.34%)', value: 3.85, gap: 0.34, ours: 3.847, computed: false }, { text: '8.12 (4.53%)', value: 8.12, gap: 4.53, ours: 8.102, computed: false }], ...change });
const withResults = (...problems) => ({ ...D, results: { problems } });
const problem = (id, setups, title = id.toUpperCase()) => ({ id, domain: 'routing', title, setups });

test('Results shows one row per reproduced or partial row of the chosen problem, with our value and the difference', () => {
  const { document, els } = dom();
  const V = viewsTabs(D, BASE, document);
  runTabs({ V, document, location: { hash: '#Results' }, history });
  const tsp = D.results.problems.find((q) => q.id === 'tsp'), S = tsp.setups[0];
  const rows = S.rows.filter((r) => r.values[S.column].ours != null);
  assert.ok(rows.length > 0 && rows.length < S.rows.length, 'the real data has run and not-run rows to tell apart');
  // the table is filled by the tab's `after` hook into #rb; it starts on TSP, its first setup, the last column, with only what was run
  const html = els.rb._h;
  assert.equal((html.match(/<tr>/g) || []).length, rows.length);
  for (const r of rows) assert.ok(html.includes(String(r.values[S.column].ours)), `Results misses our value ${r.values[S.column].ours}`);
  const keys = new Set(D.papers.map((p) => p.key));
  for (const r of rows) assert.ok(html.includes(`<td><a href="${BASE}/papers/${r.paper}/">`), `the Paper cell of ${r.paper} links to its paper page`);
  for (const m of html.matchAll(/<td><a href="[^"]*\/papers\/([^/"]+)\/"/g)) assert.ok(keys.has(m[1]), `${m[1]} is not a processed paper`);
  assert.doesNotMatch(text(html), BAD);
  assert.ok(els.rp._h.includes('value="tsp" selected'), 'TSP is selected first');
  assert.ok(els.rc._h.includes(`value="${S.column}" selected`), 'the column of the data is selected first');
  // made-up rows: only the row that was run, with the difference to the reported value, and the rows without our value in this column
  const nothing = row('A_Two_2021', { status: 'not-run', weights: null, test_set: null, decoding: null, date: null, values: [row('x').values[0], { ...row('x').values[1], ours: null }] });
  const partial = row('B_Three_2022', { status: 'partial', values: [row('x').values[0], { ...row('x').values[1], ours: null }] });
  const two = dom(); runTabs({ V: viewsTabs(withResults(problem('tsp', [setupOf([row('A_One_2020'), nothing, partial])])), BASE, two.document), document: two.document, location: { hash: '#Results' }, history });
  assert.equal((two.els.rb._h.match(/<tr>/g) || []).length, 1, 'only the row that was run in this column');
  assert.ok(two.els.rb._h.includes('8.102') && two.els.rb._h.includes('−0.018') === false && two.els.rb._h.includes('-0.018'), 'our value and the difference (ours minus reported)');
  assert.ok(two.els.rt._t.includes('(1)') && two.els.ra._t.includes('(3)'), `${two.els.rt._t} / ${two.els.ra._t}`);
  two.els.ra.onclick();
  assert.equal((two.els.rb._h.match(/<tr>/g) || []).length, 3);
  assert.ok(two.els.rb._h.includes('not run in this column') && two.els.rb._h.includes('not run</span>'), 'a partial row without this column says so, a row not run says not run');
});

test('on the real data, Results offers every problem page that has a results table, with consistent setups', () => {
  const root = path.join(site, '../../content/wiki/problems');
  const withTable = fs.readdirSync(root, { recursive: true }).filter((f) => f.endsWith('.md') && /<!-- generated:begin setups-[a-z0-9-]+ -->\n(?:(?!<!-- generated:end)[\s\S])*### Setup /.test(fs.readFileSync(path.join(root, f), 'utf8')))
    .map((f) => path.basename(f, '.md')).sort();
  assert.deepEqual(REAL.results.problems.map((q) => q.id).sort(), withTable);
  for (const q of REAL.results.problems) for (const s of q.setups) assert.ok(s.columns[s.column] !== undefined && s.rows.every((r) => r.values.length === s.columns.length), `${q.id} ${s.view}: the column shown first is one of its columns, and every row has a value per column`);
});

test('Results shows another problem, setup and column when it is chosen', () => {
  const { document, els } = dom();
  runTabs({ V: viewsTabs(D, BASE, document), document, location: { hash: '#Results' }, history });
  const cvrp = D.results.problems.find((q) => q.id === 'cvrp');
  els.rp.onchange({ target: { value: 'cvrp' } });
  assert.ok(els.rs._h.includes(cvrp.setups[0].label.replace(/\$/g, '')), 'the setups of CVRP are offered');
  assert.ok(els.rn._h.includes(`${BASE}/problems/routing/cvrp/`), 'the note links to the CVRP page');
  els.rt.onclick(); els.ra.onclick();
  assert.equal((els.rb._h.match(/<tr>/g) || []).length, cvrp.setups[0].rows.length);
  els.rs.onchange({ target: { value: '3' } });
  assert.equal((els.rb._h.match(/<tr>/g) || []).length, cvrp.setups[3].rows.length);
  els.rc.onchange({ target: { value: '0' } });
  assert.doesNotMatch(text(els.rb._h + els.rn._h + els.rs._h + els.rc._h), BAD);
  const none = dom(); runTabs({ V: viewsTabs(withResults(problem('top', [setupOf([], { label: 'TOP' })])), BASE, none.document), document: none.document, location: { hash: '#Results' }, history });
  assert.ok(none.els.rb._h.includes('No processed paper reports this setup yet.'));
});

test('Results: a setup change resets the column, the Column select shows that column, and nothing the wiki states about a run is left out', () => {
  const val = (t, ours = null, extra = {}) => ({ text: t, value: 1, gap: null, ours, computed: false, ...extra });
  const two = [row('A_One_2020', { values: [val('first-A', 1.5), val('second-A', 2.5, { ours_gap: 0.959 })], note: 'the first 100 instances are harder', test_set: { name: 'the test files of Song et al. (2022)', instances: 1000, of: 10000 } }),
               row('B_Two_2021', { status: 'not-run', note: 'no weights released', weights: null, test_set: null, decoding: null, date: null, values: [val('first-B'), val('second-B')] })];
  const other = [row('C_Three_2022', { values: [val('third-C', 3.5), val('fourth-C', 4.5)] })];
  const maths = [];
  const { document, els } = dom();
  const V = viewsTabs(withResults(problem('tsp', [setupOf(two, { column: 1, columns: ['A', 'B'] }), setupOf(other, { column: 0, columns: ['C', 'D'], label: 'second' })])), BASE, document, (e) => maths.push(e));
  runTabs({ V, document, location: { hash: '#Results' }, history, math: (e) => maths.push(e) });
  const calls = maths.length;
  assert.ok(els.rb._h.includes('second-A') && !els.rb._h.includes('first-A'), 'it opens on the column the data names');
  assert.ok(els.rb._h.includes('gap 0.959%'), 'our measured gap is shown next to our value');
  assert.ok(els.rb._h.includes('the first 100 instances are harder') && els.rb._h.includes('the test files of Song et al. (2022), 1,000 of 10,000 instances'), 'the note and the test set as the wiki writes them');
  assert.ok(!els.rb._h.includes('first 1,000'), 'no "first" that the wiki does not write');
  els.rc.onchange({ target: { value: '0' } });
  assert.ok(els.rb._h.includes('first-A') && !els.rb._h.includes('second-A'), 'the Column select changes the cells');
  els.ra.onclick();
  assert.ok(els.rb._h.includes('no weights released'), 'a row that was not run shows the wiki note');
  els.rs.onchange({ target: { value: '1' } });
  assert.ok(els.rb._h.includes('third-C') && !els.rb._h.includes('fourth-C'), 'a setup change goes back to the column that setup names');
  assert.ok(els.rc._h.includes('value="0" selected'));
  assert.ok(maths.length > calls, 'the formulas in the new cells are drawn again');
});

test('Results: a setup where nothing was reproduced in the chosen column says so instead of showing an empty table', () => {
  const none = row('A_One_2020', { status: 'not-run', values: [row('x').values[0], { ...row('x').values[1], ours: null }] });
  const { document, els } = dom();
  runTabs({ V: viewsTabs(withResults(problem('tsp', [setupOf([none])])), BASE, document), document, location: { hash: '#Results' }, history });
  assert.ok(els.rb._h.includes('No row was reproduced in this column') && els.rb._h.includes('1 reported'), els.rb._h);
  assert.doesNotMatch(text(els.rb._h), BAD);
  const zero = row('A_One_2020', { values: [row('x').values[0], { ...row('x').values[1], ours: 8.1000001, value: 8.1 }] });
  const z = dom(); runTabs({ V: viewsTabs(withResults(problem('tsp', [setupOf([zero])])), BASE, z.document), document: z.document, location: { hash: '#Results' }, history });
  assert.ok(z.els.rb._h.includes('<td>0.000</td>') && !/[+-]0\.000/.test(z.els.rb._h), 'a difference that rounds to zero has no sign');
});

test('Results: a wiki where no processed paper reports a result says so instead of failing', () => {
  const { document, els } = dom();
  runTabs({ V: viewsTabs(withResults(), BASE, document), document, location: { hash: '#Results' }, history });
  assert.match(els.out._h, /No processed paper reports a result yet/);
});

test('Ideas has one card per idea from papers', () => {
  const { document, els } = dom();
  runTabs({ V: viewsTabs(D, BASE, document), document, location: { hash: '#Ideas' }, history });
  assert.equal((els.ib._h.match(/<details>/g) || []).length, D.ideas.from_papers.length);
  assert.doesNotMatch(text(els.ib._h), BAD);
});

// The data is generated by frontend/tools/build_data.sh; every paper in it must be a page of the wiki, or its link would be broken.
test('data.json lists exactly the papers of the wiki', () => {
  const wikiPapers = fs.readdirSync(path.join(site, '../../content/wiki/papers')).filter((f) => f.endsWith('.md') && f !== 'index.md')
    .filter((f) => /^type:\s*paper\s*$/m.test(fs.readFileSync(path.join(site, '../../content/wiki/papers', f), 'utf8').split('---')[1] ?? ''))
    .map((f) => f.replace(/\.md$/, '')).sort();
  assert.deepEqual(REAL.papers.map((p) => p.key).sort(), wikiPapers, 'data.json is out of date: run bash frontend/tools/build_data.sh');
});

test('More views has no Components tab, and its tabs come in this order (Results first)', () => {
  const { document } = dom();
  const V = viewsTabs(D, BASE, document);
  assert.equal(Object.keys(V).length, Object.keys(V).filter((k) => V[k]).length, 'every tab name in the order list exists');
  assert.deepEqual(Object.keys(V), ['Results', 'Pipeline', 'Learning and environment', 'Ideas', 'Literature timeline']);
});

// ---- "Paper page" remembers the last paper ----------------------------------------------------------------------------------------------
function lastPaperDom({ meta, stored, keys = 'A_x_2019,B_y_2020,C_z_2021', throws = false }) {
  const link = { dataset: { keys }, href: '/papers/A_x_2019/', setAttribute(k, v) { if (k === 'href') this.href = v; } };
  const store = { v: stored ?? null };
  const localStorage = throws ? { getItem() { throw new Error('blocked'); }, setItem() { throw new Error('blocked'); } }
    : { getItem: () => store.v, setItem: (k, v) => { assert.equal(k, 'lastPaper'); store.v = v; } };
  const document = { querySelector: () => (meta ? { getAttribute: () => meta } : null), querySelectorAll: () => [link] };
  mountLastPaper({ document, localStorage, base: '/Wikion' });
  return { link, store };
}

test('Paper page opens the last paper seen; a paper page stores itself; a stale or missing value keeps the default', () => {
  assert.equal(lastPaperDom({ stored: 'C_z_2021' }).link.href, '/Wikion/papers/C_z_2021/');        // visited earlier, now on another page
  const onPaper = lastPaperDom({ meta: 'B_y_2020', stored: 'C_z_2021' });
  assert.equal(onPaper.store.v, 'B_y_2020', 'the page being read becomes the last paper');
  assert.equal(onPaper.link.href, '/Wikion/papers/B_y_2020/');
  assert.equal(lastPaperDom({}).link.href, '/papers/A_x_2019/', 'nothing stored: the default stays');
  assert.equal(lastPaperDom({ stored: 'Gone_1_2000' }).link.href, '/papers/A_x_2019/', 'a paper that no longer exists is ignored');
  assert.equal(lastPaperDom({ stored: 'C_z_2021', throws: true }).link.href, '/papers/A_x_2019/', 'blocked storage: default, no error');
});

// ---- the linked view when a model has no drawing --------------------------------------------------------------------------------------
// No processed paper lacks a drawing today, but a new one can (torchview cannot trace every model), so the branch is tested with a made-up entry.
test('linked view without a drawing: says so, still lists the five boxes and shows the code of a box', async () => {
  const els = {};
  const mk = (id) => (els[id] ??= { id, _h: '', _t: '', hidden: false, style: {}, dataset: {}, classList: { add() {}, toggle() {}, remove() {} },
    set innerHTML(v) { this._h = v; }, get innerHTML() { return this._h; }, set textContent(v) { this._t = v; }, get textContent() { return this._t; },
    querySelector(sel) { return sel === 'svg' ? null : (this._q ??= {})[sel] ??= mk(id + sel); }, querySelectorAll: () => [], scrollTo() {}, insertAdjacentHTML() {} });
  const document = { getElementById: mk };
  const step = (code, paths, snips) => ({ code, label: code, cell: 'cell ' + code, paths, snips, note: '' });
  const LD = { graph: null, graph_error: 'torchview could not trace it', nodes: {}, steps: [
    step('M3.1', [], [{ file: 'code/X/model.py', start: 10, label: 'X.encode', code: 'def encode(self):\n    return 1' }]),
    step('M3.2', [], []), step('M3.3', [], []), step('M3.4', [], []), step('M5', [], []) ] };
  const { pick } = await mountLinked(LD, { base: '/Wikion', document, fetch: async () => { throw new Error('no fetch expected'); } });
  assert.match(els.gwrap._h, /No drawing for this paper/);
  assert.equal((els.pipe._h.match(/<button/g) || []).length, 5);
  assert.match(els.codeb._q['.chd']._t, /X\.encode · code\/X\/model\.py:10/);
  assert.match(els.codeb._q['pre']._h, /<span class="ln">10<\/span>/);
  assert.match(els.msg._t, /nothing is highlighted/);
  pick(1);
  assert.match(els.msg._t, /no code for this box/);
});

// The Home graph's tooltips name a problem's page. Which page a tag belongs to is stated by the wiki (content/wiki/problems/index.md) and read by
// extract_tips.py into tips.json; nothing is assumed in the graph code.
test('on the real data, problem tags lead to the pages the wiki states; a tag without a page is reported', (ctx) => {
  const tips = JSON.parse(fs.readFileSync(path.join(site, 'src/data/tips.json'), 'utf8'));
  const used = new Set(REAL.papers.flatMap((p) => [].concat(p.facets.problems ?? [])));
  assert.ok(Object.keys(tips.problem_tags).length > 0);
  // a tag the wiki's problem index lists leads to a page that exists; a tag it does not list yet (a new paper's problem, whose page is
  // added separately) is reported, and the graph says "no problem page yet"
  for (const [tag, page] of Object.entries(tips.problem_tags)) assert.ok(tips.problems[page], `${tag}: page ${page} is not a problem page`);
  const without = [...used].filter((tag) => !tips.problem_tags[tag]);
  if (without.length) ctx.diagnostic(`no problem page in content/wiki/problems/index.md for: ${without.join(', ')}`);
  assert.ok(!fs.readFileSync(path.join(site, 'src/views/wikigraph.js'), 'utf8').includes('assumed'), 'the graph no longer guesses a page');
});

// A click on a circle or square of the graph, without a drag. Returns where the page went, or null.
test('Home graph: a problem with a page opens it, from a paper and from a library; a problem without one goes nowhere', () => {
  const made = [];
  const el = () => ({ style: {}, setAttribute() {}, appendChild() {}, replaceChildren() {}, remove() {}, setPointerCapture() {} });
  const document = { body: el(), createElement: el, createElementNS: (ns, tag) => { const e = el(); if (tag === 'g') made.push(e); return e; } };
  const tips = { problems: { tsp: { title: 'TSP', path: 'problems/routing/tsp.md' }, vrptw: { title: 'VRPTW', path: 'problems/routing/vrptw.md' } }, problem_tags: { tsptag: 'tsp' }, roles: {} };
  const papers = [{ key: 'A_x_2019', title: 'A', facets: { problems: ['tsptag', 'nopage'] } }];
  const libs = [{ key: 'L_y_2020', title: 'L', problems: ['vrptw', 'other'], domains: ['routing'] }];
  const before = { frame: globalThis.requestAnimationFrame, location: globalThis.location };
  globalThis.requestAnimationFrame = () => {};
  try {
    const graph = wikiGraph(el(), papers, { link: true, tips, base: BASE, document, libs });
    const opened = made.map((g) => {
      globalThis.location = { href: null };
      g.onpointerdown({ pointerId: 1 });
      g.onpointerup();
      return [g.innerHTML.match(/>([^<>]+)<\/text>/)[1], globalThis.location.href];
    });
    graph.destroy();
    assert.deepEqual(Object.fromEntries(opened), {
      A: '/Wikion/papers/A_x_2019/', tsptag: '/Wikion/problems/routing/tsp/', nopage: null,
      L: '/Wikion/benchmarks/L_y_2020/', vrptw: '/Wikion/problems/routing/vrptw/', other: null,
    });
  } finally {
    globalThis.requestAnimationFrame = before.frame;
    globalThis.location = before.location;
  }
});

// The edges already say which problems a library or benchmark is for, so its tooltip gives its title only.
test('Home graph: the tooltip of a library does not list its problems', () => {
  const made = [];
  const el = () => ({ style: {}, setAttribute() {}, appendChild() {}, replaceChildren() {}, remove() {}, setPointerCapture() {} });
  const boxes = [];
  const document = { body: el(), createElement: () => { const e = el(); boxes.push(e); return e; }, createElementNS: (ns, tag) => { const e = el(); if (tag === 'g') made.push(e); return e; } };
  const libs = [{ key: 'L_y_2020', title: 'Library L', problems: ['vrptw', 'cvrp'], domains: ['routing'] }, { key: 'M_z_2021', title: 'Listed M', listed: true, source: 'https://example.org/m', problems: ['cvrp'], domains: ['routing'] }];
  const before = globalThis.requestAnimationFrame;
  globalThis.requestAnimationFrame = () => {};
  globalThis.innerWidth = 1000;
  try {
    const graph = wikiGraph(el(), [], { link: true, tips: { problems: {}, problem_tags: {}, roles: {} }, base: BASE, document, libs });
    const tipOf = (g) => { g.onmouseenter({ clientX: 0, clientY: 0 }); const t = boxes.at(-1).textContent; g.onmouseleave(); return t; };
    const text = (g) => g.innerHTML.match(/>([^<>]+)<\/text>/)[1];
    const tips = Object.fromEntries(made.map((g) => [text(g), tipOf(g)]));
    graph.destroy();
    assert.equal(tips.L, 'Library L');
    assert.equal(tips.M, 'Listed M (listed: read against its source, no page yet)');
  } finally { globalThis.requestAnimationFrame = before; delete globalThis.innerWidth; }
});

// ---- Coverage: a link to "What the wiki checks" at the top --------------------------------------------------------------------------------
test('Coverage has a link at the top to "What the wiki checks", and that heading has the id it points to', () => {
  const { document, els } = dom();
  runTabs({ V: coverageTabs(D, BASE, document), document, location: { hash: '' }, history });
  const html = els.out._h;
  assert.ok(html.indexOf('href="#checks"') >= 0 && html.indexOf('href="#checks"') < html.indexOf('Per paper</h3>'), 'the link comes before the table');
  assert.match(html, /<h3 id="checks"[^>]*>What the wiki checks<\/h3>/);
});

test('a hash that is an element id (not a tab) opens the first tab, keeps the hash and scrolls to the element', () => {
  const { document, els } = dom();
  const V = coverageTabs(D, BASE, document);
  let scrolled = null; const states = [];
  const target = { scrollIntoView: (o) => { scrolled = o; } };
  const doc = { getElementById: (id) => (id === 'checks' ? target : document.getElementById(id)) };
  const { names } = runTabs({ V, document: doc, location: { hash: '#checks' }, history: { replaceState: (a, b, u) => states.push(u) } });
  assert.deepEqual(names, ['Coverage']);
  assert.deepEqual(states, [], 'the hash #checks is not replaced by the tab name');
  assert.deepEqual(scrolled, { behavior: 'instant' });
  const second = [];
  runTabs({ V, document, location: { hash: '#Coverage' }, history: { replaceState: (a, b, u) => second.push(u) } });
  assert.deepEqual(second, ['#Coverage'], 'a tab name is still written to the hash');
});

// ---- Home stat cards ------------------------------------------------------------------------------------------------------------------------
test('Home stat cards: five numbers counted from the data, each linking to a real page under the base (no literal ${base})', () => {
  const stats = homeStats(D, BASE);
  assert.equal(stats.length, 5);
  assert.deepEqual(stats.map((s) => s[2]), [`${BASE}/explorer/`, `${BASE}/coverage/`, `${BASE}/coverage/`, `${BASE}/views/#Results`, `${BASE}/coverage/#checks`]);
  for (const [n, label, href] of stats) { assert.doesNotMatch(String(n) + label + href, /\$\{|undefined|NaN/); assert.ok(href.startsWith(BASE + '/')); }
  assert.equal(stats[0][0], D.papers.length + D.benchmarks.length);
  const items = D.checks.groups.flatMap((g) => g.items);
  assert.equal(stats[4][0], `${items.filter((i) => i.state === 'ok').length} of ${items.filter((i) => !i.state.startsWith('warn')).length}`);
  assert.deepEqual(homeStats(D, '').map((s) => s[2]).slice(0, 2), ['/explorer/', '/coverage/'], 'at the domain root the base is empty');
});

// ---- method or library -----------------------------------------------------------------------------------------------------------------------
const bench = (key, contrib, problems = [], domains = []) => ({ key, title: `${key} (Someone)`, status: 'stable', trust: 'unverified', verified: [], generated: { by: 'a/b', at: '2026-01-01T00:00:00+00:00' }, contrib, problems, domains });

test('Explorer: the Contribution filter separates methods from libraries, over papers and benchmark pages', () => {
  const data = { ...D, papers: [paper('Method_Only_2020', { facets: { contrib: undefined, problems: ['tsp'] } }), paper('Both_Ways_2021', { facets: { contrib: ['library'], problems: ['tsp'] } })],
    benchmarks: [bench('Lib_Bench_2022', ['library'], ['pdp'], ['routing']), bench('Data_Bench_2023', ['dataset'])] };
  const show = (search) => { const { document, els } = dom(); mountExplorer(data, BASE, { document, location: { search }, history }); return els; };
  const keys = (els) => [...els.rows._h.matchAll(/<a class="t" href="[^"]*\/([A-Za-z0-9_]+)\/">/g)].map((m) => m[1]);
  assert.deepEqual(keys(show('')), ['Both_Ways_2021', 'Data_Bench_2023', 'Lib_Bench_2022', 'Method_Only_2020']);
  assert.deepEqual(keys(show('?Contribution=method')), ['Both_Ways_2021', 'Method_Only_2020']);
  assert.deepEqual(keys(show('?Contribution=library')), ['Both_Ways_2021', 'Lib_Bench_2022']);
  assert.deepEqual(keys(show('?Contribution=dataset')), ['Data_Bench_2023']);
  assert.deepEqual(keys(show('?Problem=pdp')), ['Lib_Bench_2022'], 'a library is found by a problem it has environments for');
  const all = show('');
  assert.match(all.rows._h, new RegExp(`href="${BASE}/benchmarks/Lib_Bench_2022/"`));
  assert.match(all.rows._h, new RegExp(`href="${BASE}/papers/Method_Only_2020/"`));
  assert.equal(all.count._t, '4 of 4 papers');
  assert.deepEqual(junk({ rows: all.rows, chips: all.chips }), []);
});

test('Home counts benchmark pages as processed papers, and a wiki with none is not broken', () => {
  const data = { ...D, benchmarks: [bench('Lib_Bench_2022', ['library'])] };
  assert.equal(homeStats(data, BASE)[0][0], D.papers.length + 1);
  assert.equal(homeStats({ ...D, benchmarks: undefined }, BASE)[0][0], D.papers.length);
});

test('both pipeline bars stand a count that is missing: no review, no benchmark, no backlog, nothing processed', () => {
  for (const counts of [{}, { processed: 1 }, { backlog: 2 }, { 'processed-benchmark': 1 }]) {
    assert.doesNotMatch(queueBar({ ...D, counts }, BASE), BAD, JSON.stringify(counts));
    assert.doesNotMatch(queueBar({ ...D, counts }, BASE), / 0<\/div>/, `an empty part is not drawn: ${JSON.stringify(counts)}`);
    const { els } = (() => { const { document, els } = dom(); runTabs({ V: viewsTabs({ ...D, counts }, BASE, document), document, location: { hash: '#Pipeline' }, history }); return { els }; })();
    assert.deepEqual(junk(els), [], JSON.stringify(counts));
  }
});

// ---- trust: the wiki's tier, never worked out by the site ----------------------------------------------------------------------------------
// OKF 0.3: a check older than the page's current version does not count. The tier is the registry's; `verified` entries alone prove nothing.
test('a paper whose only checks are older than the page is shown unverified, and the badge says why', () => {
  const stale = { key: 'Old_Check_2020', status: 'stable', trust: 'unverified', verified: [{ by: 'x/y#scientific-validator', at: '2026-01-01T00:00:00+00:00' }], generated: { by: 'a/b', at: '2026-02-01T00:00:00+00:00' } };
  const { bdg, tier, flags } = helpers(D, BASE);
  assert.equal(tier(stale)[0], 'unverified');
  const html = text(bdg(stale));
  assert.doesNotMatch(html, /machine-confirmed|Checked by|Confirmed by/);
  assert.match(html, /The last check, by x\/y \(validator\) on 1 Jan 2026, 00:00 UTC, is older than the page's current version \(generated 1 Feb 2026, 00:00 UTC\), so it no longer counts\./);
  assert.match(html, /“stable”, is the page’s workflow state, not a check/);
  assert.ok(flags({ ...stale, cov: { code_files: [], result_rows: 0, todo_verify: 0 } }).some((f) => f[0] === 'unverified' && /older than/.test(f[1])));
  assert.equal(tier({ ...stale, trust: undefined })[0], 'unverified', 'without a stated tier a paper is not shown as checked');
  assert.equal(tier({ ...stale, trust: 'machine-confirmed' })[0], 'machine-confirmed');
});

test('on the real data every badge, the Home count and the Explorer filter follow the tier the wiki states', () => {
  const { bdg } = helpers(REAL, BASE);
  const trusted = REAL.papers.filter((p) => p.trust !== 'unverified');
  for (const p of REAL.papers) assert.match(text(bdg(p)), new RegExp(`^\\s*[✔!↻] ${p.trust} `), p.key);
  assert.equal(homeStats(REAL, BASE)[1][0], `${trusted.length} of ${REAL.papers.length}`);
  const { document, els } = dom();
  mountExplorer(REAL, BASE, { document, location: { search: '?Trust=unverified' }, history });
  const benchmarks = REAL.benchmarks.filter((b) => b.trust === 'unverified');                // listed beside the papers
  assert.equal(listed(els.rows._h), REAL.papers.length - trusted.length + benchmarks.length);
});

test('the reason for a tier is a sentence with the times, and is only said to be outdated when the check is older', () => {
  const { trustReason } = helpers(D, BASE);
  const base = { status: 'draft', generated: { at: '2026-11-17T22:30:00+00:00' } };
  const by = (who, at) => ({ by: who, at });
  assert.equal(trustReason({ ...base, trust: 'unverified', verified: [] }), 'No independent check is recorded for this page.');
  assert.match(trustReason({ ...base, trust: 'unverified', verified: [by('a/b', '2026-11-17T18:53:30+00:00')] }), /17 Nov 2026, 18:53 UTC, is older .*generated 17 Nov 2026, 22:30 UTC/);
  assert.match(trustReason({ ...base, trust: 'machine-confirmed', verified: [by('a/b', '2026-11-18')] }), /^Checked by a\/b on 18 Nov 2026, for the page's current version .*No person has confirmed this version\.$/);
  assert.match(trustReason({ ...base, trust: 'human-reviewed', verified: [by('human:someone', '2026-11-18T10:00:00+01:00'), by('a/b', '2026-11-19')] }), /^Confirmed by human:someone on 18 Nov 2026, 09:00 UTC/);
});

// A page shown as "check outdated": unverified for its own check (not for its cells), with a check recorded.
const ownCheckOutdated = (papers) => papers.filter((q) => q.trust === 'unverified' && (q.page_trust ?? q.trust) === 'unverified' && q.verified.length);

test('on the real data, a page shown as outdated has a last check older than the page', () => {
  for (const p of ownCheckOutdated(REAL.papers)) {
    const last = Math.max(...p.verified.map((v) => Date.parse(v.at)));
    assert.ok(last < Date.parse(p.generated.at), `${p.key}: the page says its last check is older; it must be`);
  }
});

test('a page unverified only for its cells is not one whose own check is outdated', () => {
  const cells = paper('Cells_Only_2024', { trust: 'unverified', page_trust: 'machine-confirmed', verified: [{ by: 'a/b', at: '2999-01-01' }] });
  const own = paper('Own_Old_2024', { trust: 'unverified', page_trust: 'unverified', verified: [{ by: 'a/b', at: '2020-01-01' }] });
  assert.deepEqual(ownCheckOutdated([cells, own]).map((p) => p.key), ['Own_Old_2024']);
});

test('Coverage explains the three verification levels, with the names the wiki uses and a link to its rule', () => {
  const { document } = dom();
  const html = coverageTabs(D, BASE, document, 'https://github.com/o/r').Coverage.f();
  const box = html.slice(html.indexOf('id="trust"'), html.indexOf('Per paper</h3>'));
  assert.deepEqual(LEVELS.map((l) => l[0]), ['human-reviewed', 'machine-confirmed', 'unverified']);
  for (const [name] of LEVELS) assert.ok(box.includes(`<b>${name}</b>`), name);
  assert.match(box, /href="https:\/\/github\.com\/o\/r\/blob\/main\/core\/rules\/okf-conventions\.md"/);
  assert.doesNotMatch(coverageTabs(D, BASE, document, 'javascript:x').Coverage.f(), /javascript:/);
  // if the wiki changes its rule, this explanation must be read again
  const rule = fs.readFileSync(path.join(site, '../../core/rules/okf-conventions.md'), 'utf8').replace(/\s+/g, ' ');
  for (const [name] of LEVELS) assert.ok(rule.includes(name), `the wiki no longer names the level ${name}`);
  assert.match(rule, /an event counts if its `at` is not older than `generated\.at`/);
});

test('an unverified badge says whether the page was never checked or its check is outdated; the level stays the wiki\'s', () => {
  const { bdg, unchecked, tier } = helpers(D, BASE);
  const base = { key: 'X_Y_2020', status: 'draft', generated: { at: '2026-11-17T22:30:00+00:00' } };
  const never = { ...base, trust: 'unverified', verified: [] };
  const old = { ...base, trust: 'unverified', verified: [{ by: 'a/b', at: '2026-11-17T18:53:00+00:00' }] };
  const ok = { ...base, trust: 'machine-confirmed', verified: [{ by: 'a/b', at: '2026-11-18' }] };
  assert.deepEqual([never, old, ok].map(unchecked), ['never', 'outdated', null]);
  assert.deepEqual([never, old].map((p) => tier(p)[0]), ['unverified', 'unverified']);
  assert.match(bdg(never), /<span class="cell b-no">! unverified · never checked</);
  assert.match(bdg(old), /<span class="cell b-old">↻ unverified · check outdated</);
  assert.match(bdg(ok), /<span class="cell b-ok">✔ machine-confirmed</);
});

test('a page whose own check is current but whose cells are not says so; the level stays the wiki\'s', () => {
  const { bdg, unchecked, tier, trustReason, flags, historySince } = helpers(D, BASE);
  const page = { key: 'X_Y_2020', status: 'draft', generated: { at: '2026-11-17T22:30:00+00:00' }, trust: 'unverified', page_trust: 'machine-confirmed',
    verified: [{ by: 'a/b', at: '2026-11-18' }], cov: { todo_verify: 0, code_files: [], repro: {}, result_rows: 0 } };
  const unchecked_ = { ...page, columns_check: { state: 'unchecked', trust: null, reasons: [] } };
  const outdated = { ...page, columns_check: { state: 'outdated', trust: null, reasons: ['`a` changed'] } };
  assert.deepEqual([unchecked_, outdated].map(unchecked), ['cells', 'cells']);
  assert.deepEqual([unchecked_, outdated].map((p) => tier(p)[0]), ['unverified', 'unverified']);
  assert.match(bdg(unchecked_), /<span class="cell b-old">↻ unverified · cells not checked</);
  assert.match(bdg(outdated), /<span class="cell b-old">↻ unverified · cells outdated</);
  assert.match(trustReason(outdated), /page itself has a current check.*changed after their last check: `a` changed/);
  assert.match(trustReason(unchecked_), /have no check yet/);
  const edited = { ...outdated, columns_check: { state: 'outdated', trust: null, reasons: ['the page changed since the last check'] } };
  assert.match(trustReason(edited), /edited after its cells were last checked, though no cell changed/);
  assert.doesNotMatch(trustReason(edited), /cells changed after their last check/);
  assert.equal(historySince(outdated, 'https://github.com/o/r'), '', 'the page history is not what changed');
  assert.ok(flags(unchecked_).some((f) => /cells of its role and block tables/.test(f[1])));
  // a page whose own check is the problem keeps the old wording, and a page with no cells check is untouched
  const own = { ...page, page_trust: 'unverified', columns_check: { state: 'outdated', trust: null, reasons: [] } };
  assert.equal(unchecked(own), 'outdated');
  assert.equal(unchecked({ ...page, trust: 'machine-confirmed', columns_check: { state: 'none', trust: null, reasons: [] } }), null);
  assert.equal(unchecked({ ...page, columns_check: undefined }), 'outdated', 'a benchmark has no cells check');
});

test('a cells-stale page: the reasons are escaped, a human page with machine-checked cells says so, the explorer and Coverage name the cells', () => {
  const { trustReason } = helpers(D, BASE);
  const stale = (state, key = 'Cells_Stale_2024') => paper(key, { trust: 'unverified', page_trust: 'machine-confirmed', verified: [{ by: 'a/b', at: '2999-01-01' }],
    generated: { by: 'x', at: '2026-11-17T22:30:00+00:00' }, columns_check: { state, trust: null, reasons: ['<img src=x onerror=alert(1)> changed'] } });
  assert.doesNotMatch(trustReason(stale('outdated')), /<img/);
  assert.match(trustReason(stale('outdated')), /&lt;img/);
  const human = paper('Human_Page_2024', { trust: 'machine-confirmed', page_trust: 'human-reviewed', verified: [{ by: 'human:x', at: '2999-01-01' }],
    generated: { by: 'x', at: '2026-11-17T22:30:00+00:00' }, columns_check: { state: 'current', trust: 'machine-confirmed', reasons: [] } });
  assert.match(trustReason(human), /confirmed by a person.*not made by one.*machine-confirmed/);
  const both = paper('Both_Human_2024', { trust: 'human-reviewed', page_trust: 'human-reviewed', verified: [{ by: 'human:x', at: '2999-01-01' }], generated: { by: 'x', at: '2026-11-17T22:30:00+00:00' } });
  assert.match(trustReason(both), /^Confirmed by/);
  const plain = paper('Plain_Machine_2024', { trust: 'machine-confirmed', page_trust: 'machine-confirmed', verified: [{ by: 'a/b', at: '2999-01-01' }], generated: { by: 'x', at: '2026-11-17T22:30:00+00:00' } });
  assert.doesNotMatch(trustReason(plain), /not made by one/);
  assert.match(trustReason(plain), /No person has confirmed this version/);
  const data = only(stale('unchecked'), stale('outdated', 'Cells_Old_2025'), paper('Old_Page_2021', { trust: 'unverified', page_trust: 'unverified', verified: [{ by: 'a/b', at: '2020-01-01' }], columns_check: { state: 'none', trust: null, reasons: [] } }), paper('Never_Seen_2022', { trust: 'unverified', verified: [], columns_check: { state: 'none', trust: null, reasons: [] } }));
  const show = (search) => { const { document, els } = dom(); mountExplorer(data, BASE, { document, location: { search }, history }); return els; };
  const chips = text(show('').chips._h);
  assert.match(chips, /cells not checked\s+1\b/);
  assert.match(chips, /cells outdated\s+1\b/);
  assert.match(chips, /never checked\s+1\b/);
  const rows = (els) => [...els.rows._h.matchAll(/<a class="t"/g)].length;
  assert.equal(rows(show('?Trust=cells+outdated')), 1);
  assert.match(show('?Trust=cells+outdated').rows._h, /Cells_Old_2025/);
  assert.match(show('?Trust=cells+not+checked').rows._h, /Cells_Stale_2024/);
  assert.equal(rows(show('?Trust=unverified')), 4);
  const cov = dom();
  runTabs({ V: coverageTabs(data, BASE, cov.document), document: cov.document, location: { hash: '' }, history });
  assert.equal((cov.els.out._h.match(/its cells have no current check<\/div>/g) ?? []).length, 2, 'the two cells-stale pages');
  assert.equal((cov.els.out._h.match(/outdated: older than the page<\/div>/g) ?? []).length, 1, 'the page whose own check is outdated');
  assert.match(cov.els.out._h, /↻ cells outdated<\/span> or|↻ cells outdated<\/span>\./, 'the legend names all four marks');
  assert.ok(LEVELS.some(([n, m]) => n === 'unverified' && /cells of its role and block tables/.test(m)));
  assert.match(cov.els.out._h, /outdated: older than the page/, 'a page whose own check is outdated keeps the old wording');
});

test('an outdated check links to the page history on GitHub from the day of the last check, and only then', () => {
  const { historySince } = helpers(D, BASE);
  const old = { key: 'X_Y_2020', trust: 'unverified', verified: [{ by: 'a/b', at: '2026-11-10' }, { by: 'a/b', at: '2026-11-17T23:30:00-02:00' }] };
  const link = historySince(old, 'https://github.com/o/r');
  assert.match(link, /href="https:\/\/github\.com\/o\/r\/commits\/main\/content\/wiki\/papers\/X_Y_2020\.md\?since=2026-11-18"/, 'the latest check, as a UTC day');
  assert.match(link, />page history since 18 Nov 2026</);
  assert.equal(historySince({ ...old, verified: [] }, 'https://github.com/o/r'), '', 'never checked: nothing to compare with');
  assert.equal(historySince({ ...old, trust: 'machine-confirmed' }, 'https://github.com/o/r'), '');
  assert.equal(historySince(old, ''), '');
  assert.equal(historySince(old, 'javascript:alert(1)'), '');
  assert.equal(historySince({ ...old, verified: [{ by: 'a/b', at: 'not a date' }] }, 'https://github.com/o/r'), '');
});

test('Coverage shows the history link for exactly the papers whose check is outdated', () => {
  const { document } = dom();
  const html = coverageTabs(D, BASE, document, 'https://github.com/o/r').Coverage.f();
  const linked = [...html.matchAll(/commits\/main\/content\/wiki\/papers\/([^.]+)\.md\?since=/g)].map((m) => m[1]).sort();
  assert.deepEqual(linked, D.papers.filter((p) => p.trust === 'unverified' && p.verified.length).map((p) => p.key).sort());
});

test('the DOM stand-in refuses an id that no page or view has', () => {
  const { document, els } = dom();
  assert.ok(document.getElementById('rows'));
  assert.equal(document.getElementById('rowz'), null);
  assert.equal(document.getElementById('rb'), null, 'before the Results tab is drawn');
  runTabs({ V: viewsTabs(D, BASE, document), document, location: { hash: '#Results' }, history });
  assert.ok(els.rb, 'after');
});

// ---- Coverage: the checks are those of the moment the data was made, not of now -----------------------------------------------------------
test('Coverage says when and on which commit the checks ran, not that they ran just now', () => {
  const { document } = dom();
  assert.ok(!Number.isNaN(Date.parse(D.checks.at)), 'data.json says when the checks ran');
  const html = text(coverageTabs({ ...D, checks: { ...D.checks, at: '2026-11-25T08:05:00+00:00', commit: 'abc1234' } }, BASE, document).Coverage.f());
  assert.doesNotMatch(html, /just now/i);
  assert.match(html, /Run when this site's data was generated, 25 Nov 2026, 08:05 UTC, on commit abc1234/);
  assert.ok(typeof D.checks.uncommitted === 'boolean', 'data.json says whether files were uncommitted');
  // only the sentence about the run: the wiki's own check descriptions below it may use any word
  const sentence = (checks) => { const t = text(coverageTabs({ ...D, checks: { ...D.checks, commit: 'abc1234', ...checks } }, BASE, document).Coverage.f()); return t.slice(t.indexOf('Run when'), t.indexOf('Not run here')); };
  const state = (uncommitted) => sentence({ uncommitted, assembled: false });
  assert.match(state(true), /on commit abc1234 plus changes that were not committed:/);
  assert.match(state(false), /on commit abc1234 with no uncommitted changes:/);
  assert.match(state(undefined), /on commit abc1234 :|on commit abc1234:/, 'unknown: nothing is claimed');
  assert.doesNotMatch(state(undefined), /uncommitted|not committed|assembl/);
  assert.ok(typeof D.checks.assembled === 'boolean', 'data.json says whether the derived files were assembled first');
  assert.ok(!Number.isNaN(Date.parse(REAL.checks.at)) && typeof REAL.checks.uncommitted === 'boolean' && typeof REAL.checks.assembled === 'boolean', 'the real data says it too');
  const built = sentence({ uncommitted: false, assembled: true });
  assert.match(built, /on commit abc1234 with no uncommitted changes, after assembling the wiki's derived files:/);
});

// ---- Explorer: only facet parameters are filters ------------------------------------------------------------------------------------------
test('parameters that are not facets (?palette, ?q) are not counted as filters', () => {
  const chipsFor = (search) => { const { document, els } = dom(); mountExplorer(D, BASE, { document, location: { search }, history }); return { chips: els.chips._h, rows: els.rows._h }; };
  const plain = chipsFor(''), other = chipsFor('?palette=warm&q=tour&onlywiki=1&toString=x');
  assert.equal(other.chips, plain.chips, 'same chips: no "More filters" opened, no active count, the same short problem row');
  assert.equal(other.rows, plain.rows);
  assert.doesNotMatch(other.chips, /active\)|Fewer filters/);
  assert.match(chipsFor('?Role=construct&palette=warm').chips, /Fewer filters/, 'a facet filter outside the basic three still opens the list');
});

// ---- a hash that is not valid URL encoding ----------------------------------------------------------------------------------------------
test('a broken hash (#%) opens the first tab instead of throwing', () => {
  for (const hash of ['#%', '#%E0%A4%A', '#100%']) {
    const { document, els } = dom();
    const V = viewsTabs(D, BASE, document);
    assert.doesNotThrow(() => runTabs({ V, document, location: { hash }, history }), hash);
    assert.equal(els.ask._t, V.Results.ask, hash);
  }
});

// ---- the linked view when the drawing cannot be loaded -----------------------------------------------------------------------------------
test('linked view whose drawing fails to load: says so, and the boxes and code still work', async () => {
  for (const [why, fetch] of [['not found', async () => ({ ok: false, status: 404, text: async () => '<h1>404 junk</h1><svg></svg>' })],
    ['network error', async () => { throw new TypeError('network'); }], ['not a drawing', async () => ({ ok: true, status: 200, text: async () => '<html>other page</html>' })]]) {
    const els = {};
    const mk = (id) => (els[id] ??= { id, _h: '', _t: '', hidden: false, style: {}, dataset: {}, classes: new Set(), buttons: null,
      classList: { add(c) { els[id].classes.add(c); }, toggle() {}, remove() {} },
      set innerHTML(v) { this._h = v; }, get innerHTML() { return this._h; }, set textContent(v) { this._t = v; }, get textContent() { return this._t; },
      querySelector(sel) { return sel === 'svg' ? (this._h.includes('<svg') ? {} : null) : (this._q ??= {})[sel] ??= mk(id + sel); },
      querySelectorAll() { return id === 'pipe' ? (this.buttons ??= Array.from({ length: 5 }, (_, k) => ({ dataset: { i: String(k) }, classList: { toggle() {} } }))) : []; }, scrollTo() {}, insertAdjacentHTML() {} });
    const step = (code, snips) => ({ code, label: code, cell: 'cell ' + code, paths: ['encoder'], snips, note: '' });
    const LD = { graph: 'model-data/graphs/x.svg', nodes: {}, steps: ['M3.1', 'M3.2', 'M3.3', 'M3.4', 'M5'].map((c, i) => step(c, [{ file: 'code/X/m.py', start: i + 1, label: 'X.' + c, code: 'pass' }])) };
    await mountLinked(LD, { base: '', document: { getElementById: mk }, fetch });
    assert.match(els.gwrap._h, /The drawing could not be loaded/, why);
    assert.doesNotMatch(els.gwrap._h, /junk|other page/, why);
    assert.ok(els.link2.classes.has('nodraw'), why);
    assert.equal(typeof els.pipe.buttons[2].onclick, 'function', `${why}: the boxes are wired`);
    els.pipe.buttons[2].onclick();
    assert.match(els.msg._t, /^M3\.3 .*no drawing to highlight/, why);
  }
});

// ---- the wiki's checks: a warning is not a failure ------------------------------------------------------------------------------------------
const CHECKS = (items, ok) => ({ ...D, checks: { ...D.checks, docs_ok: ok, groups: [{ name: 'G', items: items.map(([state, t]) => ({ state, text: t })) }] } });

test('Coverage shows a warning in orange and a failure in red, and counts them apart', () => {
  const { document } = dom();
  const render = (d) => { const h = coverageTabs(d, BASE, document).Coverage.f(); return h.slice(h.indexOf('id="checks"')); };
  const warned = render(CHECKS([['ok', 'a'], ['ok', 'b'], ['warn', 'stale page']], true));
  assert.match(warned, /<span class="cell b-old">! warning<\/span> stale page/);
  assert.match(warned, /<span class="cell b-ok">✔<\/span> a/);
  assert.doesNotMatch(warned, /b-no/, 'nothing failed, so nothing is red');
  assert.match(warned, /<span class="cell b-ok">✔ 2 document checks pass<\/span> <span class="cell b-old">! 1 warning<\/span>/);
  assert.doesNotMatch(text(warned), /all 3 document checks pass/);
  const failed = render(CHECKS([['ok', 'a'], ['FAIL', 'broken'], ['warn', 'w1'], ['warn', 'w2']], false));
  assert.match(failed, /<span class="cell b-no">✘ failed<\/span> broken/);
  assert.match(failed, /<span class="cell b-no">✘ 1 document check fails<\/span> <span class="cell b-old">! 2 warnings<\/span>/);
  assert.match(render(CHECKS([['ok', 'a']], false)), /b-no">✘ some document checks fail/, 'the run failed although no item says so');
  assert.match(text(warned), /Orange: a warning; the wiki's checks still pass\. Red: a check failed\./);
});

test('the Home card does not count a warning as a check that does not pass', () => {
  const card = (items) => homeStats(CHECKS(items, true), BASE)[4];
  assert.deepEqual(card([['ok', 'a'], ['ok', 'b'], ['warn', 'w']]).slice(0, 2), ['2 of 2', 'checks the wiki runs on its pages pass, 1 warning (run when the data was made)']);
  assert.deepEqual(card([['ok', 'a'], ['FAIL', 'f'], ['warn', 'w'], ['warn', 'x']]).slice(0, 2), ['1 of 2', 'checks the wiki runs on its pages pass, 2 warnings (run when the data was made)']);
  assert.deepEqual(card([['ok', 'a']]).slice(0, 2), ['1 of 1', 'checks the wiki runs on its pages pass (run when the data was made)']);
});

// ---- the page status (draft, stable): not a verification, and it says what it means ---------------------------------------------------------
test('the page status explains itself on hover, in Explorer and Coverage, and says the wiki records no reason', () => {
  const data = only(paper('Not_Done_2020', { status: 'draft' }), paper('All_Done_2021', { status: 'stable' }), ...D.papers);
  const explorer = dom(); mountExplorer(data, BASE, { document: explorer.document, location: { search: '' }, history });
  const coverage = coverageTabs(data, BASE, dom().document).Coverage.f();
  for (const html of [explorer.els.rows._h, coverage]) {
    for (const p of data.papers) assert.ok(html.includes(`<span class="pill">status: ${p.status}</span>`), p.status);
    assert.match(text(html), /draft A required step of the wiki’s workflow is still outstanding, for example the code has not been compared with the paper\. The wiki does not record which step\./);
    assert.match(text(html), /stable No required step of the wiki’s workflow is outstanding\. This is not a check: see the verification level\./);
  }
  const { statusBadge } = helpers(D, BASE);
  assert.doesNotMatch(statusBadge({ status: 'toString' }), /class="tip"/, 'an unknown status has no invented meaning');
  assert.match(coverage, /id="trust"[\s\S]*<b>draft<\/b>: [\s\S]*<b>stable<\/b>: [\s\S]*Per paper<\/h3>/);
  // if the wiki changes what the statuses mean, these sentences must be read again
  const rule = fs.readFileSync(path.join(site, '../../core/rules/okf-conventions.md'), 'utf8').replace(/\s+/g, ' ');
  assert.match(rule, /`status: draft` while a required workflow step is outstanding .{0,60}then `stable`; `deprecated` when superseded/);
});

// ---- counts in the site's own sentences come from the data -------------------------------------------------------------------------------
test('the Literature timeline counts the processed papers from the data', () => {
  for (const n of [D.papers.length, 3, 1]) {
    const { document, els } = dom();                                   // the sentence is the tab's question line, shown above it
    runTabs({ V: viewsTabs({ ...D, papers: D.papers.slice(0, n) }, BASE, document), document, location: { hash: '#Literature%20timeline' }, history });
    assert.match(els.ask._t, new RegExp(n === 1 ? 'only 1 paper is processed' : `only ${n} papers are processed`), `${n} papers`);
    assert.doesNotMatch(els.ask._t, /\$\{/);
  }
});

test('the Literature timeline draws no NaN when only one year is processed, and its bars then span the whole width', () => {
  const { document } = dom();
  const html = viewsTabs(only(D.papers[0]), BASE, document)['Literature timeline'].f();
  assert.doesNotMatch(html, /NaN|Infinity/);
  assert.match(html, /margin-left:0%;width:100%/);
});

test('the Literature timeline links processed papers to their page, shows benchmarks as orange squares, and outlines the listed ones', () => {
  const bench = { key: 'Bench_Author_2031', title: 'A benchmark (Author, 2031)' };
  const X = { ...D, benchmarks: [bench], listed: [lst('Listed_Author_2032', ['routing']), { ...lst('Bad_Author_2033', ['routing']), source: 'javascript:alert(1)' }, lst('NoYear_Author', ['routing'])],
    listed_benchmarks: [{ key: 'Lib_Author_2030', title: 'A library (Author, 2030)', source: 'https://arxiv.org/abs/2401.00002v1' }, { key: 'Bench_Author_2031', title: 'listed twin', source: 'https://arxiv.org/abs/2401.00003v1' }] };
  X.listed.push(lst('Empty_Author_', ['routing']));
  const { document, els } = dom();
  const V = viewsTabs(X, BASE, document);
  runTabs({ V, document, location: { hash: '#Literature%20timeline' }, history });
  assert.match(els.ask._t, /dashed outline are listed/);
  assert.match(els.ask._t, /Orange squares are libraries and benchmarks/);
  const html = V['Literature timeline'].f();
  const tags = (cls) => [...html.matchAll(new RegExp(`<(?:a|span) class="cell ${cls}"[^>]*>[^<]*</(?:a|span)>`, 'g'))].map((m) => m[0]);
  assert.ok(html.includes(`<a class="cell" style="display:block;margin:3px 0" href="${BASE}/papers/${D.papers[0].key}/"`), 'a processed paper links to its page');
  const [b] = tags('bench');
  assert.match(b, new RegExp(`href="${BASE}/benchmarks/Bench_Author_2031/"`));
  assert.match(b, /background:var\(--g-lib\)/);
  assert.match(b, /border-radius:0/);
  const listedPapers = tags('listed').filter((x) => !x.includes('bench'));
  assert.equal(listedPapers.length, 2);                                                  // the key with no year is left out, not a blank tab
  assert.ok(listedPapers.every((x) => /border:1px dashed currentColor/.test(x) && !/opacity/.test(x) && (x.startsWith('<span') || /aria-label=/.test(x))));
  const [good] = listedPapers.filter((x) => x.startsWith('<a'));
  assert.match(good, /href="https:\/\/arxiv\.org\/abs\/2401\.00001v1" target="_blank" rel="noopener"/);
  assert.ok(listedPapers.some((x) => x.startsWith('<span')), 'a source that is not a web address is not a link');
  assert.doesNotMatch(html, /javascript:/);
  assert.equal(tags('listed bench').length, 1, 'a benchmark with a page is not drawn again as listed; a key with no year is left out');
  const [lb] = tags('listed bench');
  assert.match(lb, /border-radius:0/);
  assert.match(lb, /href="https:\/\/arxiv\.org\/abs\/2401\.00002v1"/);
  for (const y of [2030, 2031, 2032]) assert.match(html, new RegExp(`<div class="k"[^>]*>${y}<`));
  // the components table does not move for papers and libraries that are not processed
  const tbl = (h) => h.slice(h.indexOf('Components: first appearance'));
  assert.equal(tbl(html), tbl(viewsTabs(D, BASE, document)['Literature timeline'].f()));
  const none = viewsTabs(D, BASE, document)['Literature timeline'].f();
  assert.doesNotMatch(none, /class="cell listed/);                                       // no listed entry: no outlined box
  assert.match(none, /class="cell bench"/);                                              // the benchmark pages of the data are orange squares
  const { document: d2, els: e2 } = dom();
  runTabs({ V: viewsTabs(D, BASE, d2), document: d2, location: { hash: '#Literature%20timeline' }, history });
  assert.doesNotMatch(e2.ask._t, /dashed outline/);
});

// A number of papers typed into a sentence goes stale with the next paper: it must be counted from the data.
test('no view, page or component has a typed number of papers or instances in its text', () => {
  const files = ['views', 'pages', 'components', 'layouts'].flatMap((d) => fs.readdirSync(path.join(site, 'src', d), { recursive: true })
    .filter((f) => /\.(js|astro)$/.test(f)).map((f) => path.join('src', d, f)));
  assert.ok(files.includes(path.join('src', 'views', 'views.tabs.js')));
  const typed = files.flatMap((f) => [...fs.readFileSync(path.join(site, f), 'utf8').matchAll(/\b\d[\d,]*\s+(?:(?:processed|surveyed|test)\s+)?(?:papers?|instances)\b/gi)].map((m) => `${f}: ${m[0]}`));
  assert.deepEqual(typed, []);
});

test('the Results tab takes its first column from the data and sends the reader to the wiki for the test sets', () => {
  const { document, els } = dom();
  runTabs({ V: viewsTabs(withResults(problem('tsp', [setupOf([row('A_One_2020')], { column: 0 })], 'Travelling Salesman Problem (TSP)')), BASE, document), document, location: { hash: '#Results' }, history });
  assert.ok(els.rc._h.includes('value="0" selected'), 'the first column is the one the data names');
  assert.ok(els.rb._h.includes('3.85 (0.34%)') && els.rb._h.includes('3.847'), 'the table shows that column');
  assert.match(els.rn._h, new RegExp(`<a href="${BASE}/problems/routing/tsp/">Travelling Salesman Problem \\(TSP\\)</a>`));
  assert.doesNotMatch(text(els.out._h + els.rn._h), /Bello and Nazari|Kool and MatNet/);
});

// Large drawings used to open at actual size. (The browser tests' sample drawings are all small, so the large case is made up here.)
test('a very large drawing also opens at "Fit width"', async () => {
  const els = {}, buttons = ['fit', 'actual'].map((m) => ({ dataset: { m }, classes: new Set(), classList: { toggle(c, on) { this.o[on ? 'add' : 'delete'](c); } } }));
  buttons.forEach((b) => (b.classList.o = b.classes));
  const svgClasses = new Set();
  const svg = { getAttribute: () => '99999pt', classList: { add: (c) => svgClasses.add(c), toggle: (c, on) => svgClasses[on ? 'add' : 'delete'](c) }, querySelector: () => null, querySelectorAll: () => [] };
  const mk = (id) => (els[id] ??= { id, _h: '', _t: '', hidden: true, clientWidth: 600, style: {}, dataset: {}, classList: { add() {}, toggle() {}, remove() {} },
    set innerHTML(v) { this._h = v; }, get innerHTML() { return this._h; }, set textContent(v) { this._t = v; }, get textContent() { return this._t; },
    querySelector(sel) { return sel === 'svg' ? svg : mk(id + sel); }, querySelectorAll: () => (id === 'gtool' ? buttons : []), scrollTo() {} });
  const step = (code) => ({ code, label: code, cell: code, paths: [], snips: [], note: '' });
  await mountLinked({ graph: 'g.svg', nodes: {}, steps: ['M3.1', 'M3.2', 'M3.3', 'M3.4', 'M5'].map(step) }, { base: '', document: { getElementById: mk }, fetch: async () => ({ ok: true, text: async () => '<svg></svg>' }) });
  assert.ok(!svgClasses.has('actual'));
  assert.deepEqual(buttons.map((b) => b.classes.has('on')), [true, false]);
});

// ---- the Home graph's domain filter ------------------------------------------------------------------------------------------------------
test('filtering the graph by domain keeps the papers of those domains and only the problems of those domains', () => {
  const tips = SAMPLE_TIPS;
  const list = (v) => [].concat(v ?? []);
  const all = graphSelection(D.papers, tips, []);
  assert.equal(all.papers.length, D.papers.length);
  assert.ok(D.papers.every((p) => list(p.facets.problems).every(all.keepProblem)));
  const domains = [...new Set(D.papers.flatMap((p) => list(p.facets.domains)))];
  for (const d of domains) {
    const view = graphSelection(D.papers, tips, [d]);
    assert.deepEqual(view.papers.map((p) => p.key), D.papers.filter((p) => list(p.facets.domains).includes(d)).map((p) => p.key), d);
  }
  // which problems a domain keeps: made-up pages, as the wiki files them (problems/<domain>/<problem>.md)
  const pages = { problem_tags: { h: 'h', f: 'f', k: 'k' }, problems: { h: { path: 'problems/routing/h.md' }, f: { path: 'problems/scheduling/f.md' }, k: { path: 'problems/packing/k.md' } } };
  const one = graphSelection([], pages, ['routing']), two = graphSelection([], pages, ['routing', 'scheduling']);
  assert.deepEqual(['h', 'f', 'k'].map(one.keepProblem), [true, false, false], 'a scheduling problem is not shown under routing');
  assert.deepEqual(['h', 'f', 'k'].map(two.keepProblem), [true, true, false]);
  assert.ok(one.keepProblem('a-problem-without-a-page'), 'the wiki says nothing about its domain: kept');
});

test('Explorer filters by the two kinds of unverified, next to the level itself', () => {
  const old = (key) => paper(key, { trust: 'unverified', verified: [{ by: 'a/b', at: '2026-01-01' }] });
  const data = only(old('Old_One_2020'), old('Old_Two_2021'), paper('Never_Seen_2022', { trust: 'unverified', verified: [] }), paper('Checked_Now_2023', { trust: 'machine-confirmed', verified: [{ by: 'a/b', at: '2027-01-01' }] }));
  const outdated = 2, never = 1, unverified = { length: 3 };
  const show = (search) => { const { document, els } = dom(); mountExplorer(data, BASE, { document, location: { search }, history }); return { rows: listed(els.rows._h), html: els.rows._h, chips: text(els.chips._h) }; };
  const all = show('');
  for (const [value, n] of [['unverified', unverified.length], ['check outdated', outdated], ['never checked', never]]) assert.match(all.chips, new RegExp(`${value}\\s+${n}\\b`), value);
  const o = show('?Trust=check+outdated');
  assert.equal(o.rows, outdated);
  assert.doesNotMatch(o.html, /never checked|machine-confirmed/);
  assert.equal(show('?Trust=never+checked').rows, never);
  assert.equal(show('?Trust=unverified').rows, unverified.length);
  assert.equal(show('?Trust=check+outdated&Trust=never+checked').rows, unverified.length);
});

test('the official code of a paper is linked only when the wiki gives a web address for it', () => {
  const { officialCode } = helpers(D, BASE);
  const p = (official_code) => ({ artifacts: { official_code } });
  assert.deepEqual(officialCode(p({ url: 'https://github.com/o/r' })), { url: 'https://github.com/o/r', name: 'o/r' });
  assert.deepEqual(officialCode(p({ url: 'https://github.com/o/r/', commit: 'abc1234' })), { url: 'https://github.com/o/r/', name: 'o/r' });
  assert.equal(officialCode(p({ url: 'https://git.example.org/o/r' })).name, 'git.example.org/o/r');
  for (const none of [p('none'), p(undefined), p({ url: 'javascript:alert(1)' }), p({}), { artifacts: null }, {}]) assert.equal(officialCode(none), null);
});

test('the Ideas board makes a column for any status the wiki writes', () => {
  const ideas = { ...D.ideas, from_papers: [{ id: 'I1', idea: 'x', status: 'weakened', papers: [] }, { id: 'I2', idea: 'y', status: 'a-new-one', papers: [] }] };
  const { document, els } = dom();
  runTabs({ V: viewsTabs({ ...D, ideas }, BASE, document), document, location: { hash: '#Ideas' }, history });
  assert.match(text(els.ib._h), /weakened · 1[\s\S]*a-new-one · 1/);
});

const lib = (key, problems, domains, change = {}) => ({ key, title: `${key} title`, problems, domains, contrib: ['library'], ...change });
const lst = (key, domains) => ({ key, title: `${key} (Author et al., 2024)`, source: 'https://arxiv.org/abs/2401.00001v1', missing_blocks: [], facets: { domains, problems: ['tsp'], solver: { role: ['construct'] } } });

test('with a domain chosen, graphSelection says which problems have a page, so a library spanning domains keeps only those', () => {
  const tips = { problems: { tsp: { path: 'problems/routing/tsp' }, jssp: { path: 'problems/scheduling/jssp' } }, problem_tags: {} };
  const none = graphSelection([], tips, []);
  assert.ok(none.hasPage('anything'));
  const v = graphSelection([], tips, ['routing']);
  assert.deepEqual(['tsp', 'jssp', 'pdp'].map(v.hasPage), [true, true, false]);
  assert.deepEqual(['tsp', 'jssp', 'pdp'].map(v.keepProblem), [true, false, true]);     // a problem with no page is kept: the library filter uses hasPage
});

test('the graph draws libraries and listed papers unless the address turns them off, and only when there are some', () => {
  const q = (s) => new URLSearchParams(s);
  assert.deepEqual(graphShow(q(''), true, true), { libraries: true, listed: true });
  assert.deepEqual(graphShow(q('listed=off'), true, true), { libraries: true, listed: false });
  assert.deepEqual(graphShow(q('libraries=off&listed=off'), true, true), { libraries: false, listed: false });
  assert.deepEqual(graphShow(q('listed=on'), true, true), { libraries: true, listed: true });      // the old address still works
  assert.deepEqual(graphShow(q(''), false, false), { libraries: false, listed: false });          // nothing to draw: nothing asked for
});

test('the graph also draws libraries and benchmarks that name problems, listed ones included, and listed papers when the graph asks for them', () => {
  const X = { ...D, benchmarks: [lib('Page_Author_2025', ['tsp'], ['routing']), lib('Bare_Author_2025', [], [])],
    listed_benchmarks: [lib('Listed_Author_2025', ['mis'], ['graph'])], listed: [lst('Paper_Author_2024', ['routing'])] };
  const none = graphExtras(X, [], { libraries: false, listed: false });
  assert.deepEqual([none.libs.length, none.listed.length], [0, 0]);
  const libs = graphExtras(X, [], { libraries: true, listed: false });
  assert.deepEqual(libs.libs.map((b) => [b.key, b.listed]), [['Page_Author_2025', false]]);     // a benchmark with no problem has no edge to draw; a listed one needs the listed option
  assert.deepEqual(graphExtras(X, [], { libraries: false, listed: true }).libs, []);                                          // a listed library needs both options
  assert.deepEqual(graphExtras(X, [], { libraries: true, listed: true }).libs.map((b) => [b.key, b.listed]), [['Page_Author_2025', false], ['Listed_Author_2025', true]]);
  assert.equal(libs.listed.length, 0);
  assert.deepEqual(graphExtras(X, ['routing'], { libraries: true, listed: true }).libs.map((b) => b.key), ['Page_Author_2025']);   // the listed one is in the graph domain
  assert.deepEqual(graphExtras(X, ['routing'], { libraries: true, listed: true }).listed.map((p) => p.key), ['Paper_Author_2024']);
  assert.deepEqual(graphExtras(X, ['graph'], { libraries: true, listed: true }).listed, []);
});

test('a wiki with no listed papers or benchmarks has nothing extra to draw, and the real data still has its libraries', () => {
  for (const data of [D, REAL]) {
    const { libs, listed } = graphExtras({ ...data, listed: undefined, listed_benchmarks: undefined }, [], { libraries: true, listed: true });
    assert.deepEqual(listed, []);
    assert.deepEqual(libs.map((b) => b.key), data.benchmarks.filter((b) => b.problems.length).map((b) => b.key));
  }
});

test('Explorer lists the listed papers and benchmarks only when asked, links them to their source and marks them as listed', () => {
  const entry = (key, change = {}) => ({ ...lst(key, ['routing']), title: `Name of ${key} (Author et al., 2024)`, ...change });
  const data = { ...only(paper('Page_One_2020', { facets: { problems: ['tsp'] } })),
    listed: [entry('Lst_Paper_2024', { facets: { domains: ['routing'], problems: ['cvrp'], solver: { role: ['improve'] }, training: { paradigm: ['rl'] }, inference: ['greedy'] } })],
    listed_benchmarks: [{ ...lib('Lst_Bench_2025', ['pdp'], ['routing']), source: 'https://arxiv.org/abs/2501.00001v1' }] };
  const run = (search, D2 = data) => { const { document, els } = dom(); mountExplorer(D2, BASE, { document, location: { search }, history }); return els; };
  const keys = (els) => [...els.rows._h.matchAll(/<a class="t" href="[^"]*"[^>]*>([^<]*)</g)].map((m) => m[1]);
  assert.equal(listed(run('').rows._h), 1, 'pages only by default');
  assert.equal(run('').count._t, '1 of 1 papers');
  assert.match(run('').chips._h, /data-show="all"/, 'the choice is offered when something is listed');
  const all = run('?Show=all');
  assert.equal(listed(all.rows._h), 3);
  assert.equal(all.count._t, '3 of 3 papers');
  assert.match(all.rows._h, /href="https:\/\/arxiv\.org\/abs\/2501\.00001v1" target="_blank" rel="noopener"/);
  assert.match(all.rows._h, /listed, no page yet/);
  assert.deepEqual(keys(run('?Show=listed')), ['Lst_Bench_2025 title', 'Name of Lst_Paper_2024']);
  assert.deepEqual(keys(run('?Show=all&Problem=pdp')), ['Lst_Bench_2025 title'], 'a listed library is found by a problem it has environments for');
  assert.deepEqual(keys(run('?Show=all&Role=improve')), ['Name of Lst_Paper_2024']);
  assert.deepEqual(keys(run('?Show=all&Contribution=library')), ['Lst_Bench_2025 title']);
  assert.deepEqual(keys(run('?Show=all&Trust=listed')), ['Lst_Bench_2025 title', 'Name of Lst_Paper_2024']);
  assert.deepEqual(junk({ rows: all.rows, chips: all.chips }), []);
  assert.doesNotMatch(run('', only(paper('A_One_2020'))).chips._h, /data-show/, 'a wiki with nothing listed has no such choice');
  assert.equal(listed(run('?Show=all', only(paper('A_One_2020'))).rows._h), 1, 'and ?Show=all is then ignored');
});

test('a listed source that is not a web address is not made a link', () => {
  const bad = { ...lst('Bad_Source_2024', ['routing']), source: 'javascript:alert(1)' };
  const { document, els } = dom();
  mountExplorer({ ...only(paper('A_One_2020')), listed: [bad] }, BASE, { document, location: { search: '?Show=listed' }, history });
  assert.match(els.rows._h, /<a class="t" href=""/);
});

const withMissing = (key, missing, change = {}) => ({ ...lst(key, ['routing']), missing_blocks: missing, ...change });

test('Home: listed papers get two cards and a part of the queue bar, are never counted as processed, and a wiki with none has neither', () => {
  const X = { ...D, listed: [withMissing('A_Ready_2024', []), withMissing('B_Wait_2024', ['block-x']), withMissing('C_Ready_2024', [])] };
  const cards = homeStats(X, BASE), plain = homeStats({ ...D, listed: undefined }, BASE);
  assert.equal(cards.length, plain.length + 2);
  assert.deepEqual(cards.slice(0, plain.length), plain, 'the existing cards are what they were, processed counts included');
  assert.deepEqual(cards.slice(-2).map((c) => [c[0], c[2]]), [[3, `${BASE}/explorer/?Show=listed`], ['2 of 3', `${BASE}/views/#Pipeline`]]);
  assert.match(queueBar(X, BASE), /listed 3/);
  assert.doesNotMatch(queueBar({ ...D, listed: [] }, BASE), /listed \d/);
  assert.doesNotMatch(text(queueBar(X, BASE)), BAD);
});

test('Pipeline lists the listed papers, closest to a page first, with the block pages each still needs, linked to their source', () => {
  const X = { ...D, listed: [withMissing('B_Wait_2024', ['block-x', 'block-y']), withMissing('A_Ready_2024', []), withMissing('C_Mid_2024', ['block-z'])] };
  const pipeline = (data) => { const { document, els } = dom(); runTabs({ V: viewsTabs(data, BASE, document), document, location: { hash: '#Pipeline' }, history }); return els; };
  const els = pipeline(X);
  const html = Object.values(els).map((e) => e._h).join('');
  const order = [...html.matchAll(/<a href="https:\/\/arxiv[^"]*" target="_blank" rel="noopener">([^<]*)</g)].map((m) => m[1].split(' ')[0]);
  assert.deepEqual(order, ['A_Ready_2024', 'C_Mid_2024', 'B_Wait_2024']);
  assert.match(html, /block-x[\s\S]*block-y/);
  assert.match(html, /Listed papers \(3\)/);
  assert.deepEqual(junk(els), []);
  const none = Object.values(pipeline({ ...D, listed: [] })).map((e) => e._h).join('');
  assert.doesNotMatch(none, /Listed papers \(/);
});

// ---- the sample data must keep the shape of the real data --------------------------------------------------------------------------------
// For each kind of record the generators always write the same fields. A field added, removed or renamed there must be in the sample
// too, or the tests above would go on passing on data the site no longer gets. A kind the real wiki has no record of is not compared.
test('the sample data has the same fields as the real data, record by record', () => {
  const realLinks = JSON.parse(fs.readFileSync(path.join(site, 'src/data/link-data.json'), 'utf8'));
  const realTips = JSON.parse(fs.readFileSync(path.join(site, 'src/data/tips.json'), 'utf8'));
  const setups = (d) => d.results.problems.flatMap((q) => q.setups), rows = (d) => setups(d).flatMap((s) => s.rows);
  const kinds = {
    top: (d) => [d], checks: (d) => [d.checks], paper: (d) => d.papers, coverage: (d) => d.papers.map((p) => p.cov), reproduction: (d) => d.papers.map((p) => p.cov.repro),
    benchmark: (d) => d.benchmarks, problem: (d) => d.results.problems, setup: setups, row: rows, value: (d) => rows(d).flatMap((r) => r.values), backlog: (d) => d.backlog,
  };
  const fields = (records) => [...new Set(records.flatMap((r) => Object.keys(r)))].sort();
  const same = (name, sample, real) => { if (real.length) assert.deepEqual(fields(sample), fields(real), `${name}: update tests/fixture/sample-data.mjs`); };
  for (const [name, of] of Object.entries(kinds)) same(name, of(D), of(REAL));
  const entries = (l) => Object.values(l), steps = (l) => entries(l).flatMap((e) => e.steps);
  same('linked view', entries(SAMPLE_LINKS), entries(realLinks));
  same('linked view box', steps(SAMPLE_LINKS), steps(realLinks));
  same('code snippet', steps(SAMPLE_LINKS).flatMap((x) => x.snips), steps(realLinks).flatMap((x) => x.snips));
  same('tooltips', [SAMPLE_TIPS], [realTips]);
});
