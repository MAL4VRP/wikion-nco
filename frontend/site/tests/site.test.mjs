// Build the site from the fixture wiki (tests/fixture) and check what it makes of its deliberate quirks.
//   npm test
// The fixture is a tiny repository: tests/fixture/content/wiki (the pages) and tests/fixture/content/code (a file they link to), with
// made-up generated data for the data views and paper pages (tests/fixture/sample-data.mjs). No test here depends on which papers the
// wiki holds, except the last ones, which build the real wiki and check only what must hold for any wiki.
import { test, before } from 'node:test';
import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import http from 'node:http';
import { checkBuild } from '../scripts/check-build.mjs';
import { coverageNote, graphExtras, graphSelection, homeStats } from '../src/views/home.js';
import { data as SAMPLE, linkData as SAMPLE_LINKS, tips as SAMPLE_TIPS, writeSample } from './fixture/sample-data.mjs';

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const wiki = path.join(site, 'tests', 'fixture', 'content', 'wiki');
const REPO = 'https://github.com/fixture/wikion';
const sample = writeSample(path.join(site, 'node_modules', '.sample-data'));

function build(base, { out = base ? 'dist-fixture-base' : 'dist-fixture', env = sample } = {}) {
  const r = spawnSync('node', ['scripts/build.mjs'], {
    cwd: site, encoding: 'utf8',
    env: { ...process.env, ...env, WIKI_DIR: 'tests/fixture/content/wiki', REPO_DIR: 'tests/fixture', SITE_OUT: out, SITE_CACHE: `node_modules/.astro-${out}`,
           SITE_REPO: REPO, SITE_BASE: base ?? '/' },
  });
  assert.equal(r.status, 0, `the build failed:\n${r.stdout}\n${r.stderr}`);
  return { output: `${r.stdout}\n${r.stderr}`, dist: path.join(site, out), report: checkBuild({ dist: path.join(site, out), wiki, base: base ?? '' }) };
}
const read = (dist, route) => fs.readFileSync(path.join(dist, route, 'index.html'), 'utf8');

let root, sub;
before(() => { root = build(); sub = build('/Wikion'); });

test('every page of the fixture is built, with the case of its key kept', () => {
  assert.equal(root.report.wikiPages, 16);
  assert.equal(root.report.pages - root.report.viewPages.length, 16);
  assert.deepEqual(root.report.missing, []);
  assert.ok(fs.existsSync(path.join(root.dist, 'papers', 'AM_Fixture_2019', 'index.html')));
});

test('exactly the two deliberate broken links are found, and nothing else is wrong with the links', () => {
  assert.deepEqual(root.report.broken.map((b) => b[1]).sort(), ['/papers/AM_Fixture_2019/#no-such-heading', '/papers/Missing_Page/']);
  assert.deepEqual(root.report.rawRelative, []);
  assert.deepEqual(root.report.mdLeft, []);
});

test('links that leave the wiki go to GitHub: a file as blob, a folder as tree', () => {
  assert.equal(root.report.github, 8);   // 2 in the AM_Fixture_2019 text, the home page's README link, and the 'source on GitHub' link of each of the 4 processed-paper pages and the benchmark page
  const html = read(root.dist, 'papers/AM_Fixture_2019');
  assert.ok(html.includes(`${REPO}/blob/main/content/code/AM_Fixture_2019/model.py`));
  assert.ok(html.includes(`${REPO}/tree/main/content/code/AM_Fixture_2019`));
  // https://github.com/fixture/repo, and the history link of each of the fixture's processed papers whose check is outdated
  const outdated = SAMPLE.papers
    .filter((p) => ['AM_Kool_2019', 'PQ_Sample_2025', 'PtrNet_Vinyals_2015', 'Transformer_Vaswani_2017'].includes(p.key) && p.trust === 'unverified' && p.verified.length).length;
  const withCode = SAMPLE.papers
    .filter((p) => ['AM_Kool_2019', 'PQ_Sample_2025', 'PtrNet_Vinyals_2015', 'Transformer_Vaswani_2017'].includes(p.key) && p.artifacts?.official_code?.url).length;
  assert.equal(root.report.external, 3 + outdated + withCode);   // 3 = one in the pages and the two repositories of the benchmark page; none is a blob/tree link
});

test('math: an unknown command is a KaTeX error, a TAB and a doubled backslash are reported', () => {
  assert.ok(root.report.failures.some((f) => /TAB or a doubled backslash/.test(f)), 'broken math escapes fail the check, they are not only reported');
  assert.equal(root.report.katexErrors.length, 1);
  assert.ok(root.report.failures.some((f) => /KaTeX could not render/.test(f)), 'a formula that KaTeX cannot render fails the check');
  assert.match(root.report.katexErrors[0][0], /math-problems/);
  assert.equal(root.report.badMath.length, 2);
  assert.ok(read(root.dist, 'papers/AM_Fixture_2019').includes('class="katex-display"'), 'display math rendered');
});

// remark-math pairs "$100 ... $200" into a formula, so currency in running text is mangled. The wiki has none today (checked by
// `npm run check`, which reports such formulas); this test records the behaviour and that the checker notices it.
test('a dollar amount followed by another in one paragraph becomes a formula, and the checker reports it', () => {
  assert.equal(root.report.proseMath.length, 1);
  assert.match(root.report.proseMath[0][1], /100 and then/);
});

test('titles: from the frontmatter, else the first heading, else the file name; HTML in a title is escaped', () => {
  assert.equal(root.report.noTitle.length, 0);                    // a page with no heading of its own gets one from its title
  assert.ok(read(root.dist, 'papers/AM_Fixture_2019').includes('<title>Fixture: R&#38;D &#60;Attention&#62; Model (Fixture et al., ICLR 2019) · Wikion · NCO</title>')
         || read(root.dist, 'papers/AM_Fixture_2019').includes('<title>Fixture: R&amp;D &lt;Attention&gt; Model (Fixture et al., ICLR 2019) · Wikion · NCO</title>'));
  assert.ok(read(root.dist, 'papers/NoTitle_Fixture_2020').includes('<title>The title comes from this heading · Wikion · NCO</title>'));
  const nofm = read(root.dist, 'papers/NoFrontmatter_Fixture_2021');
  assert.ok(nofm.includes('<title>NoFrontmatter_Fixture_2021 · Wikion · NCO</title>'));
  assert.match(nofm, /<h1>NoFrontmatter_Fixture_2021<\/h1>/);
  assert.match(read(root.dist, 'methods/empty'), /<h1>Empty page<\/h1>/);
});

test('footnotes with the same label on several pages stay on their own page', () => {
  for (const route of ['papers/AM_Fixture_2019', 'papers/NoTitle_Fixture_2020', 'problems/routing/tsp']) {
    const html = read(root.dist, route);
    assert.match(html, /id="user-content-fn-am_fixture_2019"/, `${route}: footnote definition (ids are lowercased)`);
  }
});

test('a wide table scrolls inside its own container', () => {
  assert.match(read(root.dist, 'papers/AM_Fixture_2019'), /<div class="tablewrap"><table>/);
});

test('under a subpath every link and asset carries the base, and nothing is broken beyond the two deliberate ones', () => {
  assert.equal(sub.report.pages - sub.report.viewPages.length, 16);
  assert.deepEqual(sub.report.broken.map((b) => b[1]).sort(), ['/Wikion/papers/AM_Fixture_2019/#no-such-heading', '/Wikion/papers/Missing_Page/']);
  assert.deepEqual(sub.report.rawRelative, []);
  const html = read(sub.dist, 'papers/AM_Fixture_2019');
  assert.ok(html.includes('href="/Wikion/papers/NoTitle_Fixture_2020/"'));
  assert.ok(/href="\/Wikion\/_astro\//.test(html), 'stylesheet and fonts under the base');
});

// ---- search (Pagefind), in a real browser -------------------------------------------------------------------------------------
const CHROME = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => fs.existsSync(p));
// In CI a missing Chrome must fail the run, not skip the browser tests (REQUIRE_CHROME=1); GitHub's Ubuntu runners need --no-sandbox.
if (!CHROME && process.env.REQUIRE_CHROME) throw new Error('REQUIRE_CHROME is set but no Chrome was found');
const CHROME_FLAGS = process.env.CI ? ['--no-sandbox'] : [];

// Serve a built folder, optionally under a prefix such as /Wikion, open `url` in headless Chrome over the DevTools protocol and poll
// `expr` until it returns something truthy (Pagefind fetches its index over the network, so a plain DOM dump would be a race).
// Returns { value, errors }: the value of `expr` ('' on timeout) and the uncaught exceptions and console errors the page raised.
// Chrome is driven with Node's built-in WebSocket, so no browser library is needed.
// The port Chrome chose, from the file it writes. The file can appear before its first line is complete (an empty port once sent the
// test to port 80, seen as an intermittent "fetch failed"), so wait for a whole line. The first start on a CI runner can be slow
// (more than 10 s seen), so wait a minute; if Chrome has stopped instead, fail at once with what it said.
const CHROME_START_MS = 60000;
async function devtoolsPort(file, { waitMs = CHROME_START_MS, exited = () => null, said = () => '' } = {}) {
  const output = () => (said() ? `\nChrome said:\n${said()}` : '');
  for (let waited = 0; waited < waitMs; waited += 100) {
    const line = fs.existsSync(file) ? fs.readFileSync(file, 'utf8').match(/^(\d+)\n/) : null;
    if (line) return line[1];
    const how = exited();
    if (how) throw new Error(`Chrome stopped before it was ready (${how})${output()}`);
    await new Promise((r) => setTimeout(r, 100));
  }
  throw new Error(`Chrome did not write its port to ${file} within ${waitMs / 1000} s${output()}`);
}
async function browse(dist, prefix, url, expr, scheme) {
  const server = http.createServer((req, res) => {
    let p = decodeURIComponent(req.url.split('?')[0]);
    if (prefix && p.startsWith(prefix)) p = p.slice(prefix.length) || '/';
    if (p.endsWith('/')) p += 'index.html';
    const f = path.join(dist, p);
    if (!f.startsWith(dist) || !fs.existsSync(f)) { res.writeHead(404).end(); return; }
    const type = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.wasm': 'application/wasm', '.json': 'application/json' }[path.extname(f)] ?? 'application/octet-stream';
    res.writeHead(200, { 'content-type': type }).end(fs.readFileSync(f));
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const profile = fs.mkdtempSync(path.join(site, 'node_modules', '.chrome-'));
  const chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', ...CHROME_FLAGS, '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  let said = '', ended = null;                                       // the end of what Chrome printed, for the error message
  chrome.stderr.on('data', (d) => (said = (said + d).slice(-2000)));
  chrome.on('error', (e) => (ended = e.message));
  chrome.on('exit', (code, signal) => (ended = signal ? `signal ${signal}` : `exit code ${code}`));
  try {
    const portFile = path.join(profile, 'DevToolsActivePort');
    const port = await devtoolsPort(portFile, { exited: () => ended, said: () => said });
    // the port file can appear a moment before Chrome accepts connections: retry for up to 5 s
    let target;
    for (let i = 0; i < 50 && !target; i++) {
      try { target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json(); }
      catch (e) { if (i === 49) throw e; await new Promise((r) => setTimeout(r, 100)); }
    }
    const ws = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
    let id = 0; const waiting = new Map(); const errors = [];
    ws.onmessage = (m) => {
      const d = JSON.parse(m.data);
      if (d.method === 'Runtime.exceptionThrown') errors.push(d.params.exceptionDetails.exception?.description ?? d.params.exceptionDetails.text);
      if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') errors.push(d.params.args.map((a) => a.value ?? a.description).join(' '));
      waiting.get(d.id)?.(d);
    };
    const send = (method, params = {}) => new Promise((r) => { waiting.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
    await send('Runtime.enable');
    if (scheme) await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] });
    await send('Page.navigate', { url: `http://127.0.0.1:${server.address().port}${url}` });
    for (let i = 0; i < 150; i++) {                                  // up to 15 s
      const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true });
      if (r.result?.result?.value) { ws.close(); return { value: r.result.result.value, errors }; }
      await new Promise((r) => setTimeout(r, 100));
    }
    ws.close();
    return { value: '', errors };
  } finally { chrome.kill(); server.close(); await new Promise((r) => setTimeout(r, 300)); fs.rmSync(profile, { recursive: true, force: true }); }
}
const dom = async (dist, prefix, url) => (await browse(dist, prefix, url,
  "(() => { const o = document.querySelector('.results'); return o && !o.hidden ? o.innerHTML : null; })()")).value;
const hits = (html) => [...html.replace(/<script[\s\S]*?<\/script>/g, '').matchAll(/<a class="hit" href="([^"]*)"><b>([^<]*)<\/b>/g)].map((m) => ({ href: m[1], title: m[2] }));

test('the search index covers every page of the fixture', () => {
  const entry = JSON.parse(fs.readFileSync(path.join(root.dist, 'pagefind', 'pagefind-entry.json'), 'utf8'));
  assert.equal(entry.languages.en.page_count, 16);
});

test('a search finds the page that holds the words, first', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const found = hits(await dom(root.dist, '', '/?q=' + encodeURIComponent('comes from this heading')));
  assert.equal(found[0]?.href, '/papers/NoTitle_Fixture_2020/');
  assert.equal(found[0]?.title, 'The title comes from this heading');
});

// Pagefind skips <nav> by itself, so the sidebar (which lists every title) does not make every page match every title.
test('a page title that the sidebar lists on every page finds only its own page', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const found = hits(await dom(root.dist, '', '/?q=' + encodeURIComponent('Travelling Salesman')));
  assert.deepEqual(found.map((h) => h.href), ['/problems/routing/tsp/']);
});

test('under a subpath the results link under the base', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const found = hits(await dom(sub.dist, '/Wikion', '/Wikion/?q=' + encodeURIComponent('comes from this heading')));
  assert.equal(found[0]?.href, '/Wikion/papers/NoTitle_Fixture_2020/');
});

test('a query with no match says so', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const html = await dom(root.dist, '', '/?q=' + encodeURIComponent('zzzqqqxxx'));
  assert.deepEqual(hits(html), []);
  assert.match(html.replace(/<script[\s\S]*?<\/script>/g, ''), /No page matches\./);
});

test('the browser harness waits for a complete port number, not just for the file', async () => {
  const dir = fs.mkdtempSync(path.join(site, 'node_modules', '.port-')), file = path.join(dir, 'DevToolsActivePort');
  try {
    fs.writeFileSync(file, '');
    setTimeout(() => fs.writeFileSync(file, '45'), 150);                       // half written
    setTimeout(() => fs.writeFileSync(file, '45123\n/devtools/browser/x'), 350);
    assert.equal(await devtoolsPort(file), '45123');
    await assert.rejects(devtoolsPort(path.join(dir, 'none'), { waitMs: 300 }), /did not write its port to .*none within 0\.3 s/);
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});

// A cold start on a busy CI runner has taken more than 10 s (seen on GitHub). Time is simulated, so the test stays fast.
test('the browser harness still waits after 20 s of a slow start, and stops at once, saying why, when Chrome has stopped', async (ctx) => {
  const dir = fs.mkdtempSync(path.join(site, 'node_modules', '.port-')), file = path.join(dir, 'DevToolsActivePort');
  try {
    ctx.mock.timers.enable({ apis: ['setTimeout'] });
    let port, failed;
    const pass = async (ms) => { for (let i = 0; i < ms / 100; i++) { ctx.mock.timers.tick(100); await new Promise(setImmediate); } };
    devtoolsPort(file).then((p) => (port = p), (e) => (failed = e));
    await pass(20000);
    assert.deepEqual([port, failed?.message], [undefined, undefined], 'still waiting');
    fs.writeFileSync(file, '45123\n');
    await pass(200);
    assert.equal(port, '45123');
    devtoolsPort(path.join(dir, 'never')).catch((e) => (failed = e));
    await pass(61000);
    assert.match(failed?.message ?? '', /within 60 s/, 'but not for ever');
    ctx.mock.timers.reset();
    await assert.rejects(devtoolsPort(path.join(dir, 'none'), { exited: () => 'exit code 21', said: () => 'no usable sandbox' }),
      /Chrome stopped before it was ready \(exit code 21\)[\s\S]*no usable sandbox/);
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});

// ---- the data views, in a real browser ----------------------------------------------------------------------------------------
// Each page must finish rendering its content with no uncaught exception and no console error, and carry no `undefined` or `NaN`.
const DATA = () => SAMPLE;
// the rows of the first tab, Results: TSP, its first setup, the column shown first, only what was run
const tspFirst = () => { const S = DATA().results.problems.find((q) => q.id === 'tsp').setups[0]; return { S, run: S.rows.filter((r) => r.values[S.column].ours != null).length }; };
const run = tspFirst().run;
const VIEWS = [
  ['/', "document.querySelectorAll('#stats .stat').length === 5 && document.querySelectorAll('#g circle').length > 0 && [...document.querySelectorAll('#stats .stat')].every((a) => a.getAttribute('href').startsWith(location.pathname.replace(/\\/$/, '') + '/') && !a.getAttribute('href').includes('$')) ? document.body.innerText : null"],
  ['/explorer/', `document.querySelectorAll('#rows tr').length === ${DATA().papers.length + DATA().benchmarks.length} ? document.body.innerText : null`],
  ['/coverage/', `document.querySelectorAll('#out tbody tr').length >= ${DATA().papers.length} ? document.body.innerText : null`],
  ['/views/', `document.querySelector('#rb') && document.querySelectorAll('#rb tr').length === ${run} ? document.body.innerText : null`],
];
for (const [route, ready] of VIEWS) {
  test(`the page ${route} renders in a browser without errors`, { skip: !CHROME && 'Chrome is not installed' }, async () => {
    for (const [dist, prefix] of [[root.dist, ''], [sub.dist, '/Wikion']]) {
      const { value, errors } = await browse(dist, prefix, prefix + route, ready);
      assert.ok(value, `${prefix + route}: the content never appeared`);
      assert.deepEqual(errors, [], `${prefix + route}: errors in the page`);
      assert.doesNotMatch(value, /undefined|NaN|\[object/, `${prefix + route}: junk in the text`);
    }
  });
}

// ---- one layout, two kinds of content: their styles must stay apart ----------------------------------------------------------------
// Astro links big stylesheets and inlines small ones, so collect both.
const css = (dist, route) => {
  const html = read(dist, route);
  const linked = [...html.matchAll(/rel="stylesheet" href="([^"]+)"/g)].map((m) => fs.readFileSync(path.join(dist, m[1].replace(/^\/[^/]*\/_astro\//, '/_astro/')), 'utf8'));
  return [...linked, ...[...html.matchAll(/<style[^>]*>([\s\S]*?)<\/style>/g)].map((m) => m[1])].join('\n');
};

// views.css is scoped under .views so that its components can sit inside a wiki page. Check the source: each selector must start with
// .views or .vmain (or the one body hook); and plain wiki pages must not carry it (processed papers have their own route for that).
test('every rule of views.css is scoped; only processed papers and data views load it; a data view does not load the wiki styles', () => {
  const src = fs.readFileSync(path.join(site, 'src/styles/views.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
  const selectors = [];
  const scan = (s) => { let i = 0; while (i < s.length) { const j = s.indexOf('{', i); if (j < 0) break; const head = s.slice(i, j).trim(); let d = 1, k = j + 1; while (k < s.length && d) { if (s[k] === '{') d++; else if (s[k] === '}') d--; k++; }
    if (head.startsWith('@media')) scan(s.slice(j + 1, k - 1)); else selectors.push(...head.split(/,(?![^(]*\))/).map((x) => x.trim())); i = k; } };
  scan(src);
  assert.ok(selectors.length > 100);
  const loose = selectors.filter((x) => !/^(\.views\b|\.vmain\b|body:has\(\.views\))/.test(x));
  assert.deepEqual(loose, [], 'unscoped selectors in views.css');
  const views = css(root.dist, 'explorer');
  assert.ok(views.includes('.vmain') && views.includes('.views .') && views.includes('.top{'));
  assert.ok(!views.includes('.prose') && !views.includes('.shell'), 'data view: wiki styles leaked in');
  const wiki = css(root.dist, 'papers/AM_Fixture_2019');
  assert.ok(wiki.includes('.prose') && wiki.includes('.shell') && wiki.includes('.top{'), 'wiki page: its own styles');
  assert.ok(!wiki.includes('.vmain') && !wiki.includes('.views .'), 'a plain wiki page loads the data view styles');
  const paper = css(root.dist, 'papers/AM_Kool_2019');
  assert.ok(paper.includes('.prose') && paper.includes('.views .pipe'), 'a processed paper loads both');
});

test('the header is the same on a wiki page and on a data view', () => {
  const header = (route) => read(root.dist, route).match(/<header class="top">([\s\S]*?)<\/header>/)[1].replace(/ aria-current="page"| class="on"/g, '');
  assert.equal(header('papers/AM_Fixture_2019'), header('explorer'));
});

// ---- the paper page: summary and linked view ------------------------------------------------------------------------------------------
test('a processed paper gets a summary and, when its code has markers, the linked view; other pages get neither', () => {
  const am = read(root.dist, 'papers/AM_Kool_2019'), tr = read(root.dist, 'papers/Transformer_Vaswani_2017');
  assert.match(am, /id="glance"/); assert.match(am, /id="linked-view"/);
  assert.match(tr, /id="glance"/); assert.doesNotMatch(tr, /id="linked-view"/, 'no code markers, no linked view');
  const plain = read(root.dist, 'papers/AM_Fixture_2019');
  assert.doesNotMatch(plain, /id="glance"|id="linked-view"/, 'a paper that is not in the data gets nothing extra');
  assert.ok(fs.existsSync(path.join(root.dist, 'model-data', 'graphs', 'AM_Kool_2019_tsp_d2.svg')), 'the drawings are copied to the site');
});

test('the title comes first on a processed paper: the page\'s own heading, shown once, with the article heading hidden', () => {
  const tr = read(root.dist, 'papers/Transformer_Vaswani_2017');
  assert.match(tr, /<h1 class="lead">Attention Is All You Need \(Vaswani et al\., NeurIPS 2017\)<\/h1>/);
  assert.ok(tr.indexOf('class="lead"') < tr.indexOf('id="glance"'));
  assert.match(tr, /<article class="prose haslead"/);
  assert.doesNotMatch(read(root.dist, 'papers/AM_Fixture_2019'), /class="lead"/);
});

// A processed paper's linked view in a browser: click a box, its modules light up in the drawing and its code appears.
// The state is read before and after: the view selects a box by itself when it loads, so only a change shows that the click did something.
const STATE = `(() => ({ hl: document.querySelectorAll('#gwrap g.node.hl').length, code: document.querySelector('#codeb pre').textContent, head: document.querySelector('#codeb .chd').textContent,
  msg: document.getElementById('msg').textContent, on: [...document.querySelectorAll('#pipe button')].map((b, i) => (b.classList.contains('on') ? i : -1)).filter((i) => i >= 0) }))`;
const READY = "const b = document.querySelectorAll('#pipe button'); if (b.length !== 5 || !document.querySelector('#gwrap svg') || !document.querySelector('#pipe button.on')) return null;";
const CLICK = (i) => `(() => { ${READY} const state = ${STATE}; const before = state(); b[${i}].click(); return JSON.stringify({ before, after: state() }); })()`;

for (const [dist, prefix] of [['root', ''], ['sub', '/Wikion']]) {
  test(`linked view ${prefix || 'at the root'}: clicking a box selects it, lights its modules in the drawing and shows its code`, { skip: !CHROME && 'Chrome is not installed' }, async () => {
    const d = (dist === 'root' ? root : sub).dist;
    const { value, errors } = await browse(d, prefix, `${prefix}/papers/AM_Kool_2019/`, CLICK(2));
    assert.ok(value, 'the linked view never rendered');
    const { before, after } = JSON.parse(value);
    assert.deepEqual(before.on, [0], 'M3.1 is selected on load');
    assert.deepEqual(after.on, [2], 'the clicked box is the selected one');
    assert.match(before.msg, /^M3\.1 /);
    assert.match(after.msg, /^M3\.3 /);
    assert.notEqual(after.head, before.head);
    assert.notEqual(after.code, before.code);
    assert.ok(after.hl > 0, `no module highlighted for M3.3: ${after.msg}`);
    assert.match(after.head, /model\.py:\d+/);
    assert.deepEqual(errors, []);
  });
}

// The whole drawing is shown first, however large it is; "Actual size" is the choice for reading the labels of a big one.
for (const key of ['AM_Kool_2019', 'PQ_Sample_2025', 'PtrNet_Vinyals_2015']) {
  test(`linked view of ${key}: the drawing opens at "Fit width", and the two buttons switch`, { skip: !CHROME && 'Chrome is not installed' }, async () => {
    const { value, errors } = await browse(root.dist, '', `/papers/${key}/`, `(() => { ${READY} const svg = document.querySelector('#gwrap svg'), wrap = document.getElementById('gwrap');
      const state = () => ({ on: [...document.querySelectorAll('#gtool button.on')].map((x) => x.textContent), actual: svg.classList.contains('actual'), wide: svg.getBoundingClientRect().width > wrap.clientWidth + 1 });
      const [fit, actual] = document.querySelectorAll('#gtool button'); const out = { load: state(), resized: [...svg.querySelectorAll('text')].filter((t) => parseFloat(getComputedStyle(t).fontSize) !== parseFloat(t.getAttribute('font-size'))).length, texts: svg.querySelectorAll('text').length }; actual.click(); out.actual = state(); fit.click(); out.fit = state(); return JSON.stringify(out); })()`);
    assert.ok(value, 'the linked view never rendered');
    const r = JSON.parse(value);
    assert.ok(r.texts > 0);
    assert.equal(r.resized, 0, 'the drawing keeps its own text size: the boxes were sized for it');
    assert.deepEqual(r.load, { on: ['Fit width'], actual: false, wide: false });
    assert.deepEqual([r.actual.on, r.actual.actual], [['Actual size'], true]);
    assert.deepEqual(r.fit, r.load);
    assert.deepEqual(errors, []);
  });
}

test('paper page header: its links stand apart, and neither breaks in the middle on a wide or a narrow header', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const expected = DATA().papers.find((p) => p.key === 'AM_Kool_2019').artifacts?.official_code?.url ? 2 : 1;
  const { value, errors } = await browse(root.dist, '', '/papers/AM_Kool_2019/', `(() => { const links = [...document.querySelectorAll('.pmain .crumb a')]; if (links.length !== ${expected}) return null; const crumb = document.querySelector('.pmain .crumb'), out = [];
    for (const width of [900, 520, 360]) { crumb.style.width = width + 'px'; const [a, b = a] = links.map((l) => l.getBoundingClientRect());
      out.push({ width, whole: links.map((l) => l.getClientRects().length === 1), inside: Math.max(a.right, b.right) <= crumb.getBoundingClientRect().right + 1, apart: links.length === 1 || a.bottom <= b.top + 1 || b.left - a.right >= 8 }); }
    return JSON.stringify(out); })()`);
  assert.ok(value, 'the two links never appeared');
  for (const r of JSON.parse(value)) assert.deepEqual([r.whole, r.inside, r.apart], [Array(expected).fill(true), true, true], `${r.width}px`);
  assert.deepEqual(errors, []);
});

test('linked view: clicking a module in the drawing selects a box that uses it', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const { value, errors } = await browse(root.dist, '', '/papers/AM_Kool_2019/', `(() => { ${READY} const state = ${STATE}; const before = state();
    const g = [...document.querySelectorAll('#gwrap g.node')].filter((n) => n.style.cursor === 'pointer').find((n) => !n.classList.contains('hl'));
    if (!g) return null; g.dispatchEvent(new MouseEvent('click', { bubbles: true })); return JSON.stringify({ before, after: state(), lit: g.classList.contains('hl') }); })()`);
  assert.ok(value, 'no clickable module outside the selected box');
  const { before, after, lit } = JSON.parse(value);
  assert.notDeepEqual(after.on, before.on);
  assert.ok(lit, 'the clicked module is lit now');
  assert.deepEqual(errors, []);
});

// ---- the controls of the data views, clicked in a real browser (the Node stand-in runs no handler) ---------------------------------------
const view = async (route, ready, script, scheme) => {
  const { value, errors } = await browse(root.dist, '', route, `(() => { if (!(${ready})) return null; const $ = (s) => document.querySelector(s), all = (s) => [...document.querySelectorAll(s)]; ${script} })()`, scheme);
  assert.ok(value, `${route}: the page never became ready, or the script failed`);
  assert.deepEqual(errors, [], route);
  return JSON.parse(value);
};

test('Explorer: a chip filters the table and the URL, again to undo; More filters and the problem list open', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const r = await view('/explorer/', `document.querySelectorAll('#rows tr').length === ${DATA().papers.length + DATA().benchmarks.length} && document.querySelector('.chip[data-d=Problem]')`, `
    const rows = () => all('#rows tr').length, out = { all: rows() };
    const chip = $('.chip[data-d=Problem]'); out.value = chip.dataset.v; out.want = +chip.querySelector('small').textContent;
    chip.click(); out.filtered = rows(); out.url = location.search; out.count = $('#count').textContent;
    $('.chip[data-d=Problem].on').click(); out.back = rows(); out.urlBack = location.search;
    const lines = () => all('#chips .chips').length, chips = () => all('.chip[data-d=Problem]').length;
    out.lines = lines(); $('#moref').click(); out.moreLines = lines();
    out.problems = chips(); $('#moreprob').click(); out.moreProblems = chips();
    return JSON.stringify(out);`);
  assert.ok(r.want > 0 && r.want <= r.all);
  assert.equal(r.filtered, r.want);
  assert.equal(r.url, `?Problem=${r.value}`);
  assert.match(r.count, new RegExp(`^${r.want} of ${r.all} `));
  assert.equal(r.back, r.all);
  assert.equal(r.urlBack, '');
  assert.ok(r.moreLines > r.lines, 'More filters adds rows of chips');
  assert.ok(r.moreProblems > r.problems, '"+N more" shows the other problems');
});

test('More views: each tab button shows its tab; the Results, Ideas and backlog controls change what is listed', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const r = await view('/views/', "document.querySelector('#rb') && document.querySelectorAll('#sel button').length === 5", `
    const tab = (n) => all('#sel button').find((b) => b.textContent === n).click(), out = { tabs: [] };
    for (const n of all('#sel button').map((b) => b.textContent)) { tab(n); out.tabs.push([n, decodeURIComponent(location.hash), $('#sel button.on').textContent, $('#ask').textContent.slice(0, 20)]); }
    tab('Results'); out.some = all('#rb tr').length; $('#ra').click(); out.every = all('#rb tr').length; $('#rt').click(); out.again = all('#rb tr').length;
    const choose = (s, v) => { $(s).value = v; $(s).dispatchEvent(new Event('change')); };
    choose('#rp', 'cvrp'); $('#ra').click(); out.cvrp = all('#rb tr').length; out.cvrpSetups = all('#rs option').length;
    const cell = () => all('#rb tr:first-child td')[2].textContent.trim();
    choose('#rs', '3'); out.cvrp4 = all('#rb tr').length; out.shown = [$('#rc').selectedIndex, cell()]; choose('#rc', '0'); out.cvrp4b = all('#rb tr').length; out.first = [$('#rc').selectedIndex, cell()];
    choose('#rp', 'tsp'); $('#rt').click();
    const type = (s, v) => { $(s).value = v; $(s).dispatchEvent(new Event('input')); };
    tab('Ideas'); out.papers = all('#ib details').length; $('#is2').click(); out.agents = all('#ib details').length; type('#iq', 'zzzqqq'); out.none = $('#ib').textContent;
    tab('Pipeline'); out.backlog = all('#bl tr').length; type('#q', 'zzzqqq'); out.backlogNone = all('#bl tr').length;
    return JSON.stringify(out);`);
  const data = SAMPLE;
  assert.equal(r.tabs.length, 5);
  for (const [name, hash, on] of r.tabs) assert.deepEqual([hash, on], [`#${name}`, name]);
  assert.equal(new Set(r.tabs.map((t) => t[3])).size, 5, 'five different tabs were shown');
  const { S, run: ran } = tspFirst();
  assert.equal(r.every, S.rows.length);
  assert.equal(r.some, ran);
  assert.equal(r.again, r.some);
  const cvrp = data.results.problems.find((q) => q.id === 'cvrp');
  assert.deepEqual([r.cvrp, r.cvrpSetups, r.cvrp4, r.cvrp4b], [cvrp.setups[0].rows.length, cvrp.setups.length, cvrp.setups[3].rows.length, cvrp.setups[3].rows.length], 'choosing a problem, a setup and a column changes what is listed');
  const S3 = cvrp.setups[3], text = (i) => S3.rows[0].values[i].text;
  assert.deepEqual(r.shown, [S3.column, text(S3.column)], 'a new setup opens on the column the data names, and its cells are that column');
  assert.deepEqual(r.first, [0, text(0)], 'the Column select shows another column\'s cells');
  assert.notEqual(text(0), text(S3.column), 'the two columns differ in the first row, or this check says nothing');
  assert.equal(r.papers, data.ideas.from_papers.length);
  assert.equal(r.agents, data.ideas.from_agents.length);
  assert.match(r.none, /No idea matches/);
  assert.equal(r.backlog, Math.min(40, data.backlog.length));
  assert.equal(r.backlogNone, 0);
});

// The "Only data the wiki states" switch is gone: it hid one column of one tab, while its name promised more.
test('the header controls: the colour menu sets the scheme; there is no other switch, and the Difference column always shows', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const r = await view('/views/?onlywiki=1', "document.querySelector('select.pal') && document.querySelector('#ra')", `
    $('#ra').click();                                  // every reported row, so the table has rows whatever has been run
    const palette = () => document.documentElement.getAttribute('data-palette');
    const cell = all('#rb tr:first-child td')[4], out = { boxes: all('header input[type=checkbox]').length, shown: getComputedStyle(cell).display !== 'none' && cell.textContent.length > 0 };
    const pick = (v) => { $('select.pal').value = v; $('select.pal').dispatchEvent(new Event('change')); return palette(); };
    out.warm = pick('warm'); out.none = pick('default'); return JSON.stringify(out);`);
  assert.deepEqual(r, { boxes: 0, shown: true, warm: 'warm', none: null });
});

// ---- the Home graph's panel follows light, dark and the colour menu; its dots and names stay readable on it in every combination ------------
const CONTRAST = `
  const rgb = (c) => { const m = c.match(/[0-9.]+/g).map(Number); return m.slice(0, 3); };
  const lum = (c) => { const [r, g, b] = rgb(c).map((v) => v / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };
  const ground = getComputedStyle($('#g').parentElement).backgroundColor, dots = all('.legend span:not([hidden]) i:not(.sq)').map((i) => getComputedStyle(i).backgroundColor);
  const fills = [...new Set(all('#g circle').map((c) => getComputedStyle(c).fill))];
  const glow = [...new Set(all('#g circle').map((c) => getComputedStyle(c).filter.replace(/rgb[^)]*[)]/g, 'colour')))];
  return JSON.stringify({ glow, ground, dots, fills: fills.sort(), page: getComputedStyle(document.body).backgroundColor, text: ratio(getComputedStyle($('#g text')).fill, ground), nodes: dots.map((d) => ratio(d, ground)) });`;
for (const scheme of ['light', 'dark']) {
  test(`Home graph in ${scheme} mode: the panel follows it, and dots and names are readable in every colour scheme`, { skip: !CHROME && 'Chrome is not installed' }, async () => {
    for (const palette of ['default', 'warm', 'cb', 'hc']) {
      const r = await view(`/?palette=${palette}`, "document.querySelectorAll('#g circle').length > 0", CONTRAST, scheme);
      const light = r.ground.match(/\d+/g).slice(0, 3).map(Number).reduce((a, b) => a + b) > 600;
      assert.equal(light, scheme === 'light', `${palette}: the panel is ${r.ground}`);
      assert.equal(r.nodes.length, 3);
      assert.ok(r.glow.length === 1 && /drop-shadow/.test(r.glow[0]), `${palette}: every dot glows in its own colour (${r.glow})`);
      assert.equal(new Set(r.dots).size, 3, `${palette}: three different colours`);
      assert.deepEqual(r.fills, [...r.dots].sort(), `${palette}: the graph uses the legend's colours`);
      for (const n of r.nodes) assert.ok(n >= 3, `${scheme} ${palette}: a dot has contrast ${n.toFixed(2)} on ${r.ground} (${r.dots.join(' ')})`);
      assert.ok(r.text >= 4.5, `${scheme} ${palette}: names have contrast ${r.text.toFixed(2)}`);
    }
  });
}

test('Home: the domain chips redraw the graph and the URL; the colours come from the mark', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const D = SAMPLE, tips = SAMPLE_TIPS;
  const nodes = (domains) => { const v = graphSelection(D.papers, tips, domains), list = (x) => [].concat(x ?? []);
    const libs = graphExtras(D, domains, { libraries: true, listed: true }).libs;                 // a library draws all the problems it names
    return v.papers.length + new Set([...v.papers.flatMap((p) => list(p.facets.problems)), ...libs.flatMap((b) => b.problems)].filter(v.keepProblem)).size + new Set(v.papers.flatMap((p) => list(p.facets.solver?.role))).size; };
  const count = {}; for (const p of D.papers) for (const d of [].concat(p.facets.domains ?? [])) count[d] = (count[d] || 0) + 1;
  const domains = Object.keys(count).sort((a, b) => count[a] - count[b]), [x, y] = domains;      // the two with the fewest papers
  assert.ok(y, 'the wiki has fewer than two domains: nothing to filter');
  const r = await view('/', "document.querySelectorAll('#g circle').length > 0 && document.querySelector('#domains .chip')", `
    const circles = () => all('#g circle').length, on = () => all('#domains .chip[aria-pressed=true]').map((c) => c.dataset.d), pick = (d) => $('#domains .chip[data-d="' + d + '"]').click();
    const state = () => ({ n: circles(), on: on(), url: location.search, tips: all('body > div[style*="position: fixed"]').length });
    const out = { chips: all('#domains .chip').map((c) => c.dataset.d), load: state() };
    pick(${JSON.stringify(x)}); out.one = state(); pick(${JSON.stringify(y)}); out.two = state(); pick(${JSON.stringify(x)}); out.back = state(); pick(''); out.all = state();
    return JSON.stringify(out);`);
  const q = (...d) => '?' + d.map((v) => 'domain=' + encodeURIComponent(v)).join('&');
  assert.equal(r.chips[0], '', '"all" comes first');
  assert.deepEqual(r.chips.slice(1).sort(), [...domains].sort());
  assert.deepEqual(r.load, { n: nodes([]), on: [''], url: '', tips: 1 });
  assert.deepEqual(r.one, { n: nodes([x]), on: [x], url: q(x), tips: 1 });
  assert.deepEqual([r.two.n, r.two.on.sort(), r.two.url], [nodes([x, y]), [x, y].sort(), q(x, y)]);
  assert.deepEqual([r.back.n, r.back.url], [nodes([y]), q(y)]);
  assert.deepEqual(r.all, r.load);
  assert.ok(r.one.n < r.load.n);
  for (const [scheme, want] of [['light', [BRAND.accentOnLight, '#0a1530', '#4f7fe0']], ['dark', [BRAND.accent, '#dbe9ff', '#7ea6ff']]]) {
    const dots = await view('/?palette=default', "document.querySelectorAll('.legend span:not([hidden]) i:not(.sq)').length === 3", `return JSON.stringify(all('.legend span:not([hidden]) i:not(.sq)').map((i) => '#' + getComputedStyle(i).backgroundColor.match(/\\d+/g).map((n) => (+n).toString(16).padStart(2, '0')).join('')));`, scheme);
    assert.deepEqual(dots, want, `${scheme}: papers in the wiki's accent, problems and roles in the mark's colours`);
  }
  const shared = await view(`/${q(y)}&domain=no-such&palette=default`, "document.querySelectorAll('#g circle').length > 0", `return JSON.stringify({ n: all('#g circle').length, on: all('#domains .chip[aria-pressed=true]').map((c) => c.dataset.d), junk: $('#domains').innerHTML.includes('no-such') });`);
  assert.deepEqual(shared, { n: nodes([y]), on: [y], junk: false });
});

// ---- the checker refuses a link without the base path --------------------------------------------------------------------------------------
test('under a subpath a link that lacks the base is broken, even though the file exists in the build', () => {
  const dir = fs.mkdtempSync(path.join(site, 'node_modules', '.check-'));
  try {
    const dist = path.join(dir, 'dist'), md = path.join(dir, 'wiki');
    const page = (route, body) => { fs.mkdirSync(path.join(dist, route), { recursive: true }); fs.writeFileSync(path.join(dist, route, 'index.html'), `<h1>x</h1>${body}`); };
    fs.mkdirSync(md); for (const f of ['a.md', 'b.md']) fs.writeFileSync(path.join(md, f), '# x');
    page('a', '<a href="/Wikion/b/">ok</a> <a href="#top">ok</a> <a href="/b/">no base</a> <a href="/Wikionb/">not the base</a>'); page('b', '<span id="top"></span><a href="/Wikion/a/">ok</a>');
    const r = checkBuild({ dist, wiki: md, base: '/Wikion' });
    assert.deepEqual(r.broken.filter((b) => b[1] !== '#top').map((b) => [b[1], b[2]]), [['/b/', 'lacks the base path /Wikion'], ['/Wikionb/', 'lacks the base path /Wikion']]);
    assert.deepEqual(checkBuild({ dist, wiki: md, base: '' }).broken.map((b) => b[1]).filter((h) => h === '/b/'), [], 'at the root the same link is right');
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});

test('under a subpath an image or script without the base, or one that is missing, is broken too', () => {
  const dir = fs.mkdtempSync(path.join(site, 'node_modules', '.check-'));
  try {
    const dist = path.join(dir, 'dist'), md = path.join(dir, 'wiki');
    fs.mkdirSync(path.join(dist, 'a'), { recursive: true }); fs.mkdirSync(md); fs.writeFileSync(path.join(md, 'a.md'), '# x'); fs.writeFileSync(path.join(dist, 'ok.js'), '');
    fs.writeFileSync(path.join(dist, 'a', 'index.html'), '<h1>x</h1><script src="/Wikion/ok.js?v=1"></script><script src="/ok.js"></script><img src="/Wikion/missing.png"><img src="pic.png">' +
      '<img src="data:image/png;base64,AA"><script src="https://example.org/x.js"></script><script>const s = \'<img src="/in-a-script.png">\';</script>');
    const r = checkBuild({ dist, wiki: md, base: '/Wikion' });
    assert.deepEqual(r.broken.map((b) => [b[1], b[2]]), [['/ok.js', 'lacks the base path /Wikion'], ['/Wikion/missing.png', 'no such page or file']]);
    assert.deepEqual(r.rawRelative.map((b) => b[1]), ['pic.png']);
    assert.ok(r.failures.length);
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});

// ---- the repository address in the links never carries a password ------------------------------------------------------------------------
test('a repository address with a user and password builds links without them', () => {
  const out = 'dist-fixture-secret';
  const r = spawnSync('node', ['scripts/build.mjs'], { cwd: site, encoding: 'utf8',
    env: { ...process.env, ...sample, WIKI_DIR: 'tests/fixture/content/wiki', REPO_DIR: 'tests/fixture', SITE_OUT: out, SITE_CACHE: `node_modules/.astro-${out}`, SITE_BASE: '/', SITE_REPO: 'https://someone:s3cr3t-token@github.com/fixture/wikion.git' } });
  try {
  assert.equal(r.status, 0, r.stderr);
  const files = fs.readdirSync(path.join(site, out), { recursive: true }).filter((f) => /\.(html|js|json|svg|css)$/.test(f));
  assert.deepEqual(files.filter((f) => fs.readFileSync(path.join(site, out, f), 'utf8').includes('s3cr3t')), []);
  assert.ok(read(path.join(site, out), 'papers/AM_Kool_2019').includes('href="https://github.com/fixture/wikion/blob/main/content/wiki/papers/AM_Kool_2019.md"'));
  } finally { fs.rmSync(path.join(site, out), { recursive: true, force: true }); }
});

test('the status label of a page says on hover what it means', () => {
  assert.match(read(root.dist, 'papers/AM_Kool_2019'), /<span class="pill" title="(No required step|A required step)[^"]+">status: (stable|draft)<\/span>/);
});

test('the build uses no deprecated configuration', () => {
  assert.doesNotMatch(root.output, /deprecat/i);
});

// The data the paper pages read is generated by frontend/tools: the drawing files it names must exist.
test('every drawing named in the real link-data.json exists, and its nodes are named', () => {
  const links = JSON.parse(fs.readFileSync(path.join(site, 'src/data/link-data.json'), 'utf8'));
  const dir = path.resolve(site, '../model-data');
  for (const [key, l] of Object.entries(links)) {
    if (l.graph) { assert.ok(fs.existsSync(path.join(dir, '..', l.graph)), `${key}: ${l.graph} is missing; run model_graphs.py`); assert.ok(Object.keys(l.nodes || {}).length > 0, `${key}: no node names`); }
    assert.equal(l.steps.length, 5, `${key}: expected 5 decomposition boxes`);
  }
});

// ---- the dedicated paper page --------------------------------------------------------------------------------------------------------
test('a paper page links to the page history on GitHub exactly when its check is outdated', () => {
  const papers = SAMPLE.papers;
  for (const key of ['AM_Kool_2019', 'PtrNet_Vinyals_2015', 'PQ_Sample_2025']) {
    const p = papers.find((q) => q.key === key);
    const linked = new RegExp(`<a class="since" href="[^"]+/commits/main/content/wiki/papers/${key}\\.md\\?since=\\d{4}-\\d\\d-\\d\\d"`).test(read(root.dist, `papers/${key}`));
    assert.equal(linked, p.trust === 'unverified' && p.verified.length > 0, key);
  }
});

test("a paper page names its two repository links: the page in Wikion, and the authors' code when the wiki lists one", () => {
  const papers = DATA().papers;
  for (const key of ['AM_Kool_2019', 'PQ_Sample_2025', 'PtrNet_Vinyals_2015']) {
    const crumb = read(root.dist, `papers/${key}`).match(/<div class="crumb">([\s\S]*?)<\/div>/)[1];
    assert.match(crumb, new RegExp(`<a href="${REPO}/blob/main/content/wiki/papers/${key}\\.md"[^>]*>This page in the Wikion repository</a>`), key);
    const code = papers.find((p) => p.key === key).artifacts?.official_code;
    if (code?.url) assert.ok(crumb.includes(`href="${code.url}"`) && crumb.includes(`Authors’ code: ${code.url.replace('https://github.com/', '')}</a>`), `${key}: ${crumb}`);
    else assert.doesNotMatch(crumb, /Authors’ code/, key);
    assert.doesNotMatch(crumb, /source on GitHub/);
  }
});

test('a paper page says in its text why it has its verification level, and links to the explanation', () => {
  const am = read(root.dist, 'papers/AM_Kool_2019');
  assert.match(am, /<p class="msg trustwhy">(No independent check|The last check|Checked by|Confirmed by)[^]*?<a href="\/coverage\/#trust">What the levels mean<\/a>/);
});

test('a processed paper has the paper layout (sections in the left column, a picker with every paper); other pages keep the wiki sidebar', () => {
  const am = read(root.dist, 'papers/AM_Kool_2019');
  assert.match(am, /<nav id="toc" class="side ptoc"/, 'the sections are in the left column, as the wiki sidebar is');
  assert.doesNotMatch(am, /<nav class="side"/, 'not the wiki sidebar');
  assert.match(am, /<li><a href="#glance">Summary<\/a><\/li><li><a href="#linked-view">Decomposition, graph and code<\/a><\/li>/);
  const options = [...am.matchAll(/<option value="([^"]+)"( selected)?>/g)];
  const links = SAMPLE.papers.map((p) => p.key).sort();
  assert.deepEqual(options.map((o) => o[1]), links, 'the picker lists every processed paper');
  assert.deepEqual(options.filter((o) => o[2]).map((o) => o[1]), ['AM_Kool_2019']);
  assert.match(am, /href="https:\/\/github\.com\/fixture\/wikion\/blob\/main\/content\/wiki\/papers\/AM_Kool_2019\.md"/);
  assert.match(read(root.dist, 'papers/AM_Fixture_2019'), /<nav class="side"/);
  assert.doesNotMatch(read(root.dist, 'papers/Transformer_Vaswani_2017'), /id="linked-view"/);
  assert.match(read(root.dist, 'papers/Transformer_Vaswani_2017'), /<a href="#glance">Summary<\/a>/);
});

test('the picker opens the chosen paper, and the section link of the part being read is highlighted', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const top = await browse(root.dist, '', '/papers/AM_Kool_2019/', "document.querySelector('#toc a.on')?.getAttribute('href') ?? null");
  assert.equal(top.value, '#glance');
  assert.deepEqual(top.errors, []);
  const sub1 = await browse(sub.dist, '/Wikion', '/Wikion/papers/AM_Kool_2019/',
    "(() => { const p = document.getElementById('picker'); if (!p) return null; p.value = 'PQ_Sample_2025'; p.dispatchEvent(new Event('change')); return null; })() || (location.pathname.endsWith('/PQ_Sample_2025/') ? location.pathname : null)");
  assert.equal(sub1.value, '/Wikion/papers/PQ_Sample_2025/');
});

test('the wiki sidebar puts the pages of a subfolder under a subheading that can be collapsed, open on its own pages', () => {
  const nav = (route) => read(root.dist, route).match(/<nav class="side"[^]*?<\/nav>/)[0];
  const routing = (html) => html.match(/<li class="sub"[^>]*>\s*<details( open)?[^>]*>\s*<summary[^>]*>\s*<span[^>]*>Routing<\/span>/);
  assert.match(nav('problems/routing/tsp'), /Routing<\/span>\s*<\/summary>\s*<ul[^>]*>[^]*?href="\/problems\/routing\/tsp\/"/);
  assert.equal(routing(nav('problems/routing/tsp'))[1], ' open');
  assert.equal(routing(nav('methods'))[1], undefined);
});

// ---- the menu and the Home cards ----------------------------------------------------------------------------------------------------
test('the menu has a Paper page entry that opens a built paper page, highlighted on every paper page; Home lists it as the second card, after Explorer', () => {
  const nav = (route) => read(root.dist, route).match(/<nav class="mainnav"[\s\S]*?<\/nav>/)[0];
  const labels = (route) => [...nav(route).matchAll(/<a href="[^"]*"[^>]*>([^<]+)<\/a>/g)].map((m) => m[1]);
  assert.deepEqual(labels('explorer'), ['Explorer', 'Papers', 'Benchmarks and libraries', 'Coverage', 'More views', 'Wiki']);
  const href = nav('explorer').match(/<a href="([^"]+)"[^>]*>Papers<\/a>/)[1];
  assert.match(href, /^\/papers\/[A-Za-z0-9_]+\/$/);
  assert.ok(fs.existsSync(path.join(root.dist, href, 'index.html')), 'the Paper page entry points at a page that was built');
  for (const route of ['papers/AM_Kool_2019', 'papers/PQ_Sample_2025']) assert.match(nav(route), /<a href="[^"]+" class="on"[^>]*>Papers<\/a>/);
  assert.match(nav('methods/math-problems'), /<a href="\/wiki\/" class="on">Wiki<\/a>/);       // a plain wiki page highlights Wiki, not Paper page
  const home = read(root.dist, '').match(/<div class="entries"[\s\S]*?<\/div>\s*<div class="stats"/)[0];
  assert.deepEqual([...home.matchAll(/class="h">([^<]+)</g)].map((m) => m[1]), ['Explorer', 'Papers', 'Coverage', 'Wiki'], 'Home cards (More views is in the menu only)');
  assert.match(home, /^<div class="entries"[^>]*><a class="entry" href="\/explorer\/"><div class="h">Explorer<\/div>[\s\S]*?<\/a><a class="entry" href="\/papers\/[^"]+"[^>]*><div class="h">Papers<\/div>/);
  assert.equal(labels('papers/AM_Kool_2019').length, 6);
  assert.match(read(root.dist, 'explorer'), /<a class="brand" href="\/"><span class="mark">[\s\S]*?<\/span>Wikion<\/a>/, 'the brand (logo and name) links to Home');
});

test('Home ends with a More views section: one card per tab, linking to that tab', () => {
  const home = read(root.dist, '');
  const sect = home.match(/<div class="entries" id="more-views">([\s\S]*?)<\/div>\s*<p class="note">/)[1];
  assert.deepEqual([...sect.matchAll(/class="h">([^<]+)</g)].map((m) => m[1]), ['Results', 'Pipeline', 'Learning and environment', 'Ideas', 'Literature timeline']);
  assert.deepEqual([...sect.matchAll(/href="([^"]+)"/g)].map((m) => m[1]),
    ['Results', 'Pipeline', 'Learning%20and%20environment', 'Ideas', 'Literature%20timeline'].map((n) => `/views/#${n}`));
  assert.ok(home.indexOf('id="more-views"') > home.indexOf('id="stats"'), 'below the stats');
});

test('the menu has a Benchmarks entry that opens a built benchmark page with the summary and the fixed section list', () => {
  const route = 'benchmarks/RL4CO_Berto_2025';
  assert.match(read(root.dist, 'explorer'), new RegExp(`<a href="/${route}/"[^>]*>Benchmarks and libraries</a>`));
  const html = read(root.dist, route);
  assert.match(html, /<a href="[^"]+" class="on"[^>]*>Benchmarks and libraries<\/a>/);
  assert.ok(html.includes('id="glance"'));
  assert.match(html, /<li class="dis"[^>]*><span>Experimental findings<\/span><\/li>/);       // missing: grey, no link
  assert.match(html, /<a href="#what-it-provides"/);
  const crumb = html.match(/<div class="crumb">[\s\S]*?<\/div>/)[0];
  assert.ok(crumb.indexOf('Authors’ code: someone/library') >= 0 && crumb.indexOf('Authors’ code: someone/library') < crumb.indexOf('Journal archive: INFORMSJoC/fixture'), crumb);
  assert.ok(crumb.includes('href="https://github.com/someone/library"'));
  // a page that carries several tags (prize-collecting: op, pctsp, spctsp) is the page of each of them, with its title as the description
  for (const tag of ['op', 'pctsp', 'spctsp']) assert.match(html, new RegExp(`<span class="cell">${tag}</span></td><td><a href="/problems/routing/prize-collecting/">Prize-collecting routing`), tag);
});

test('visiting a paper page remembers it for the Paper page link, in a real browser', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const { value, errors } = await browse(root.dist, '', '/papers/PQ_Sample_2025/',
    "(localStorage.getItem('lastPaper') === 'PQ_Sample_2025' && document.querySelector('a[data-paper-link]').getAttribute('href') === '/papers/PQ_Sample_2025/') ? 'ok' : null");
  assert.equal(value, 'ok');
  assert.deepEqual(errors, []);
});

test('the Paper page links carry the list of papers they may point at, and the default when nothing is stored', () => {
  for (const route of ['', 'explorer']) {
    const a = read(root.dist, route).match(/<a href="([^"]+)"[^>]*data-paper-link[^>]*data-keys="([^"]+)"/);
    assert.ok(a, `${route || 'home'}: a Paper page link with data-keys`);
    assert.match(a[1], /^\/papers\//);
    assert.ok(a[2].split(',').includes(a[1].split('/')[2]), 'the default is one of the listed papers');
  }
});

// Clicking a section link must bring the heading into view below the header (the sections are in the left column, so nothing else
// covers it), and the link of that section is the highlighted one.
// The scroll is made instant: the test is about where the heading lands, not about the animation, which can stall in a headless, unfocused window.
test('clicking a section link scrolls its heading just below the header and highlights the link', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const expr = `(() => {
    const a = [...document.querySelectorAll('#toc a')].find((x) => x.textContent === 'Long section two');
    if (!a) return null;
    const hh = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--header-h')), real = document.querySelector('header.top').getBoundingClientRect().height;
    if (!window.__clicked && !(Math.abs(hh - real) < 1)) return null;     // wait until --header-h follows the header's real height
    if (!window.__clicked) { window.__clicked = true; document.documentElement.style.scrollBehavior = 'auto'; window.__start = window.scrollY; window.__last = window.scrollY; window.__t0 = window.__moved = performance.now(); a.click(); return null; }
    const y = window.scrollY, now = performance.now();
    if (y !== window.__last) { window.__last = y; window.__moved = now; }
    const started = y !== window.__start;                                // a busy machine may start the smooth scroll late: wait for it
    if (now - window.__moved < 600 || (!started && now - window.__t0 < 5000)) return null;   // settled: moved, then still for 0.6 s
    const h = document.getElementById('long-section-two').getBoundingClientRect().top;
    return JSON.stringify({ top: h, on: document.querySelector('#toc a.on')?.textContent, header: document.querySelector('header.top').getBoundingClientRect().height });
  })()`;
  const { value, errors } = await browse(root.dist, '', '/papers/AM_Kool_2019/', expr);
  assert.ok(value, 'the page never settled');
  const r = JSON.parse(value);
  assert.ok(r.top >= r.header && r.top <= r.header + 60, `the heading is at ${r.top}px, the header is ${r.header}px tall`);
  assert.equal(r.on, 'Long section two');
  assert.deepEqual(errors, []);
});

test('pages with math preload the two main KaTeX fonts (wiki pages and processed papers); pages without math do not', () => {
  const preloads = (route) => (read(root.dist, route).match(/<link rel="preload" as="font"/g) || []).length;
  assert.equal(preloads('papers/AM_Fixture_2019'), 2, 'a wiki page with math');
  assert.equal(preloads('papers/AM_Kool_2019'), 2, 'a processed paper with math');
  assert.equal(preloads('log'), 0, 'a wiki page without math');
});

test('the section links are the same list for every paper; a section a paper lacks is grey and has no link; extra headings are listed apart', () => {
  const entries = (route) => {
    const nav = read(root.dist, route).match(/<nav id="toc"[\s\S]*?<\/nav>/)[0];
    const main = nav.split('Paper-specific sections')[0];
    return [...main.matchAll(/<li( class="dis")?[^>]*>(?:<a href="([^"]+)"[^>]*>([^<]+)<\/a>|<span>([^<]+)<\/span>)<\/li>/g)]
      .map((m) => ({ label: m[3] ?? m[4], disabled: !!m[1], href: m[2] ?? null }));
  };
  const am = entries('papers/AM_Kool_2019'), po = entries('papers/PQ_Sample_2025'), tr = entries('papers/Transformer_Vaswani_2017');
  assert.equal(am.length, 14);                                                    // Summary, Linked view and the 12 common sections
  assert.deepEqual(po.map((e) => e.label), am.map((e) => e.label));
  assert.deepEqual(tr.map((e) => e.label), am.map((e) => e.label));
  const get = (list, label) => list.find((e) => e.label === label);
  assert.equal(get(am, 'Citation').disabled, false); assert.equal(get(am, 'Citation').href, '#citation');
  assert.equal(get(am, 'Reported results').href.startsWith('#reported-results'), true, 'a long heading matched by its start');
  assert.equal(get(am, 'Components').disabled, true);
  assert.equal(get(am, 'Components').href, null);
  assert.equal(get(tr, 'Decomposition, graph and code').disabled, true, 'no linked view for a paper without code markers');
  const html = read(root.dist, 'papers/AM_Kool_2019');
  assert.match(html, /<p class="ptoc-other">Paper-specific sections<\/p>/);
  assert.match(html, /href="#long-section-two"/);
});

// /coverage/#checks must land on the heading, below the header, even though the page draws that part by script.
test('a link to /coverage/#checks scrolls to "What the wiki checks" below the header', { skip: !CHROME && 'Chrome is not installed' }, async () => {
  const expr = `(() => { const h = document.getElementById('checks'); if (!h) return null;
    const top = h.getBoundingClientRect().top, header = document.querySelector('header.top').getBoundingClientRect().height;
    if (window.scrollY === 0) return null;                              // not scrolled yet
    return JSON.stringify({ top, header, hash: location.hash, text: h.textContent }); })()`;
  const { value, errors } = await browse(root.dist, '', '/coverage/#checks', expr);
  assert.ok(value, 'the page never scrolled to the heading');
  const r = JSON.parse(value);
  assert.equal(r.text, 'What the wiki checks');
  assert.equal(r.hash, '#checks');
  assert.ok(r.top >= r.header - 1 && r.top <= r.header + 60, `the heading is at ${r.top}px, the header is ${r.header}px tall`);
  assert.deepEqual(errors, []);
});

// The linked view's data is embedded in the page as JSON inside a <script> tag: a `<` in it (a code snippet with `</script>` or `<!--`)
// must not be able to end the tag, and the page must still carry exactly the data.
test('the JSON embedded in the linked view has no raw "<" and parses back to the same data', () => {
  const html = read(root.dist, 'papers/PtrNet_Vinyals_2015');
  const m = html.match(/<script type="application\/json" id="linked-data">([\s\S]*?)<\/script>/);
  assert.ok(m, 'the embedded data is there');
  assert.ok(!m[1].includes('<'), 'a raw "<" inside the script block');
  const link = SAMPLE_LINKS.PtrNet_Vinyals_2015;
  assert.ok(JSON.stringify(link).includes('<'), 'the test is meaningful: this paper\'s data does contain "<"');
  assert.ok(m[1].includes('\\u003c'), 'the "<" was written as \\u003c');
  assert.deepEqual(JSON.parse(m[1]), link);
});

// ---- the brand: logo, tag, favicon, title ------------------------------------------------------------------------------------------------
import { BRAND, titleSuffix } from '../src/lib/brand.js';

test('every page has the favicon link, the logo and the wiki tag in the header, and the title ends with "Wikion · NCO"', () => {
  assert.equal(titleSuffix, 'Wikion · NCO');
  for (const route of ['', 'explorer', 'coverage', 'views', 'wiki', 'papers/AM_Kool_2019', 'papers/AM_Fixture_2019', 'methods/math-problems']) {
    const html = read(root.dist, route);
    assert.match(html, /<link rel="icon" type="image\/svg\+xml" href="\/favicon\.svg"/, `${route || 'home'}: favicon link`);
    assert.match(html, new RegExp(`<span class="wtag"[^>]*>${BRAND.tag}</span>`), `${route || 'home'}: the wiki tag`);
    assert.match(html, /<span class="mark"><svg [^>]*viewBox="0 0 64 64"/, `${route || 'home'}: the logo`);
    assert.match(html, new RegExp(`<title>[^<]* · ${titleSuffix}</title>`), `${route || 'home'}: title`);
  }
});

test('the favicon file is built from the same drawing as the logo, in the wiki\'s accent colour, and the accent in the CSS matches brand.js', () => {
  const svg = fs.readFileSync(path.join(root.dist, 'favicon.svg'), 'utf8');
  assert.match(svg, /^<svg [^>]*viewBox="0 0 64 64"/);
  assert.ok(svg.includes(`stroke="${BRAND.accent}"`) && svg.includes(`fill="${BRAND.accent}"`), 'the accent colour is used');
  const logo = read(root.dist, '').match(/<span class="mark">(<svg[\s\S]*?<\/svg>)<\/span>/)[1];
  assert.ok(logo.includes(`stroke="${BRAND.accent}"`), 'the header logo uses the same accent');
  const css = fs.readFileSync(path.join(site, 'src/styles/base.css'), 'utf8');
  assert.ok(css.includes(`--wiki-accent:${BRAND.accentOnLight}`), 'light-mode accent token equals BRAND.accentOnLight');
  assert.ok(css.includes(`--wiki-accent:${BRAND.accent}`), 'dark-mode accent token equals BRAND.accent');
  assert.ok(fs.existsSync(path.join(sub.dist, 'favicon.svg')), 'under a subpath too');
  assert.match(read(sub.dist, ''), /href="\/Wikion\/favicon\.svg"/);
});

// The last processed paper can be moved down to "listed", or removed: the site must still build, with nothing pointing at a paper.
test('with no processed paper the site builds, and has no "Papers" entry and no link to one', () => {
  const env = writeSample(path.join(site, 'node_modules', '.sample-data-empty'), { papers: [], problems: [], links: {} });
  const none = build(undefined, { out: 'dist-fixture-empty', env });
  assert.deepEqual(none.report.broken.map((b) => b[1]).sort(), ['/papers/AM_Fixture_2019/#no-such-heading', '/papers/Missing_Page/']);
  for (const route of ['', 'explorer', 'methods/math-problems']) assert.doesNotMatch(read(none.dist, route), /<a [^>]*data-paper-link|papers\/undefined/, route || 'home');
});

// ---- the real wiki, whatever it holds ------------------------------------------------------------------------------------------------------
// Everything above uses the fixture. Here the real wiki is built with the real generated data: only what must hold for any wiki.
test('the real wiki builds with no broken link, and its data views and a paper page render in a browser', { timeout: 600000 }, async () => {
  const out = 'dist-real', dist = path.join(site, out);
  const r = spawnSync('node', ['scripts/build.mjs'], { cwd: site, encoding: 'utf8', env: { ...process.env, SITE_OUT: out, SITE_CACHE: `node_modules/.astro-${out}`, SITE_BASE: '/', SITE_REPO: REPO } });
  assert.equal(r.status, 0, `the build failed:\n${r.stdout}\n${r.stderr}`);
  const report = checkBuild({ dist, wiki: path.resolve(site, '../../content/wiki'), base: '' });
  assert.deepEqual(report.broken, []);
  assert.deepEqual(report.failures, []);
  if (!CHROME) return;
  const real = JSON.parse(fs.readFileSync(path.join(site, 'src/data/data.json'), 'utf8')), links = JSON.parse(fs.readFileSync(path.join(site, 'src/data/link-data.json'), 'utf8'));
  const pages = [
    ['/', `document.querySelectorAll('#stats .stat').length === ${homeStats(real, '').length} && document.querySelectorAll('#g circle').length > 0`],
    ['/explorer/', `document.querySelectorAll('#rows tr').length === ${real.papers.length + real.benchmarks.length}`],
    ['/coverage/', `document.querySelectorAll('#out tbody tr').length >= ${real.papers.length}`],
    ['/views/', `document.querySelector('#rb, #out .msg')`],
  ];
  const linked = real.papers.map((p) => p.key).find((k) => links[k]);
  if (linked) pages.push([`/papers/${linked}/`, `document.querySelectorAll('#pipe button').length === 5 && ${links[linked].graph ? "document.querySelector('#gwrap svg g.node.hl')" : 'true'}`]);   // .hl: the drawing's names match
  for (const [route, ready] of pages) {
    const { value, errors } = await browse(dist, '', route, `(${ready}) ? document.body.innerText : null`);
    assert.ok(value, `${route}: the content never appeared`);
    assert.deepEqual(errors, [], `${route}: errors in the page`);
    assert.doesNotMatch(value, /\bundefined\b|\bNaN\b|\[object/, `${route}: junk in the text`);
  }
});

test('the coverage sentence on the home page is counted from the data, not typed in', () => {
  const paper = (files) => ({ cov: { code_files: files } });
  const note = (papers, benchmarks) => coverageNote({ papers, benchmarks });
  assert.match(note([paper(['a.py'])], [{}]), /^Coverage is early: one model has a full page and code, one library or benchmark has a full page, and other papers and libraries are listed/);
  assert.match(note([paper(['a.py']), paper(['b.py'])], [{}]), /2 models have a full page and code, one library or benchmark/);
  assert.match(note([paper(['a.py']), paper([])], []), /2 models have a full page, 1 of them with code, and other papers/);
  assert.match(note([paper([])], []), /^Coverage is early: one model has a full page, none with code, and other papers/);
  assert.equal(note([], []), 'Coverage is early: other papers and libraries are listed with a link and tags.');
});
