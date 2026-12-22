// Values from the wiki (titles, statuses, URLs, notes) and from the page's own URL must never reach the page as markup. The test appends a
// hostile payload to EVERY string value of the real data, renders every data view against a stand-in DOM, and fails if the raw payload
// appears in any HTML the views wrote. A new place that forgets to escape fails here without anyone having to remember it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { helpers, esc } from '../src/views/common.js';
import { mountExplorer } from '../src/views/explorer.js';
import { runTabs } from '../src/views/runner.js';
import { tabs as coverageTabs } from '../src/views/coverage.tabs.js';
import { tabs as viewsTabs } from '../src/views/views.tabs.js';
import { mountLinked } from '../src/views/linked.js';
import { homeStats } from '../src/views/home.js';

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (f) => JSON.parse(fs.readFileSync(path.join(site, 'src/data', f), 'utf8'));
const PAYLOAD = `"><u>PWN</u>'`;
// A paper key (Model_Author_Year) is read apart by the views (year, short name), so the payload goes after its first character and the key
// keeps its three parts; the same rule everywhere a key appears keeps cross-references consistent. Every other string gets it appended.
const KEY = /^[A-Za-z0-9]+_[A-Za-z0-9]+_\d{4}$/;
const taintString = (v) => (KEY.test(v) ? v[0] + PAYLOAD + v.slice(1) : v + PAYLOAD);
const taint = (v) => (typeof v === 'string' ? taintString(v) : Array.isArray(v) ? v.map(taint) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, taint(x)])) : v);
const BASE = '/Wikion';

function dom() {
  const writes = [];
  const els = {};
  // textContent is plain text, not markup: a browser does not parse it, so those writes are not recorded as HTML
  const mk = (id) => (els[id] ??= {
    id, hidden: false, style: {}, dataset: {}, value: '', classList: { add() {}, toggle() {}, remove() {} },
    set innerHTML(v) { writes.push(v); this._h = v; }, get innerHTML() { return this._h ?? ''; },
    set textContent(v) { this._t = v; }, get textContent() { return this._t ?? ''; },
    querySelector(sel) { return sel === 'svg' ? null : (this._q ??= {})[sel] ??= mk(id + sel); }, querySelectorAll: () => [],
    insertAdjacentHTML(_w, h) { writes.push(h); }, scrollTo() {},
  });
  return { document: { getElementById: mk, documentElement: { style: { setProperty() {} } } }, writes };
}
const history = { replaceState() {} };
// every place where the raw payload appears, with the text around it, so a failure says what to fix
const leaks = (writes) => writes.flatMap((w) => [...w.matchAll(/<u>PWN/g)].map((m) => '…' + w.slice(Math.max(0, m.index - 60), m.index + 24) + '…'));

test('every data view escapes wiki values: a hostile payload on every string never appears as markup', () => {
  const D = taint(read('data.json'));
  D.papers.forEach((p) => { if (p.artifacts?.official_code && typeof p.artifacts.official_code === 'object') p.artifacts.official_code.url = 'javascript:alert(1)'; });
  // Explorer: once with hostile values in the URL (the chips), once unfiltered (every table row built from the tainted data)
  for (const search of ['?Problem=' + encodeURIComponent(PAYLOAD) + '&Trust=' + encodeURIComponent(PAYLOAD), '']) {
    const { document, writes } = dom();
    mountExplorer(D, BASE, { document, location: { search }, history });
    assert.ok(writes.length >= 2, 'Explorer wrote its chips and rows');
    if (search === '') assert.ok(writes.join('').length > 3000, 'the unfiltered Explorer rendered its rows');
    assert.deepEqual(leaks(writes), [], `Explorer (${search || 'no filter'}) wrote raw markup`);
  }
  // Coverage and every tab of More views (their `after` hooks too)
  for (const [name, mk] of [['coverage', coverageTabs], ['views', viewsTabs]]) {
    const { document, writes } = dom();
    const V = mk(D, BASE, document);
    const { show, names } = runTabs({ V, document, location: { hash: '' }, history });
    for (const n of names) show(n);
    assert.ok(writes.join('').length > 3000, `${name}: nothing rendered`);
    assert.deepEqual(leaks(writes), [], `${name} wrote raw markup`);
    assert.ok(!writes.some((w) => /href="javascript:/i.test(w)), `${name}: a javascript: link was written`);
  }
  // the trust badge and links that the paper page builds at build time (rendered there with set:html)
  const { bdg, plink } = helpers(D, BASE);
  for (const p of D.papers) for (const html of [bdg(p), plink(p)]) assert.ok(!html.includes('<u>PWN'), `${p.key}: helper wrote raw markup`);
  // the stat cards
  for (const [n, label, href] of homeStats(D, BASE)) assert.ok(!(String(n) + label + href).includes('<u>PWN'));
});

test('the linked view escapes box labels, cells, code and file names', async () => {
  const { document, writes } = dom();
  const step = (code) => ({ code: code + PAYLOAD, label: 'L' + PAYLOAD, cell: 'cell' + PAYLOAD, note: 'n' + PAYLOAD, paths: [],
    snips: [{ file: 'f.py' + PAYLOAD, start: 1, label: 'S' + PAYLOAD, code: 'x = "<u>PWN</u>"' }] });
  await mountLinked({ graph: null, nodes: {}, steps: [step('M3.1'), step('M3.2'), step('M3.3'), step('M3.4'), step('M5')] },
    { base: BASE, document, fetch: async () => { throw new Error('no fetch'); } });
  assert.deepEqual(leaks(writes), [], 'the linked view wrote raw markup');
});

test('esc handles all five characters that matter in text and in quoted attributes', () => {
  assert.equal(esc(`&<>"'`), '&amp;&lt;&gt;&quot;&#39;');
  assert.equal(esc(5), '5');
  assert.equal(esc(null), 'null');
});

test('Explorer ignores URL values that are not values of that facet (no chip is invented from the URL)', () => {
  const D = read('data.json');
  const { document, writes } = dom();
  mountExplorer(D, BASE, { document, location: { search: '?Problem=not-a-problem' }, history });
  assert.ok(!writes.join('').includes('not-a-problem'), 'an unknown value was shown');
});
