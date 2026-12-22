// The rule that shortens a heading for the paper page's section links (src/lib/papers.ts, written in TypeScript syntax that is plain JS).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { SECTIONS, BENCHMARK_SECTIONS, layoutSections } from '../src/lib/sections.js';
import { jsonForScript } from '../src/lib/json.js';
import { sidebarTree, folderLabel, holds } from '../src/lib/sidebar.js';
import os from 'node:os';
import { dataState, ensureData, GENERATE, missingData, STAMP, fingerprint } from '../scripts/data.mjs';
import { execFileSync, spawn } from 'node:child_process';

const src = fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'src/lib/papers.ts'), 'utf8');
const body = src.slice(src.indexOf('export const tocLabel')).replace('export const tocLabel = (text: string): string =>', 'const tocLabel = (text) =>').replace('let t', 'let t');
const tocLabel = new Function(body.replace(/: string/g, '') + '\nreturn tocLabel;')();

test('section link labels: cut before an em dash and a trailing parenthesis, then to 34 characters; short ones are unchanged', () => {
  assert.equal(tocLabel('Reported results — Table 1 (gap w.r.t. the best value across all methods; time for 10,000 instances)'), 'Reported results');
  assert.equal(tocLabel('Limitations / notes (paper-stated)'), 'Limitations / notes');
  assert.equal(tocLabel('Problem(s) addressed'), 'Problem(s) addressed');
  assert.equal(tocLabel('Training environment & reward'), 'Training environment & reward');
  assert.equal(tocLabel('Inference / decoding'), 'Inference / decoding');
  assert.equal(tocLabel('A heading with no dash or brackets that is far too long to fit').length, 34);
  assert.ok(tocLabel('A heading with no dash or brackets that is far too long to fit').endsWith('…'));
  assert.equal(tocLabel('(only a parenthesis)'), '(only a parenthesis)');          // nothing left after cutting: keep the text
});

// ---- the fixed list of sections on a paper page ---------------------------------------------------------------------------------------
const H = (...texts) => texts.map((text, i) => ({ text, slug: 's' + i }));

test('sections: variants of a heading go to the same entry; a plain "Training" heading is paper-specific', () => {
  const { items, other } = layoutSections(H('Reported results — Table 1 (gap w.r.t. the best value)', 'Training / optimization', 'Training environment & reward',
    'Inference strategies', 'Limitations and stated future work', 'Inputs and model architecture', 'Architecture', 'Code', 'Code repository'));
  const at = (label) => items.find((i) => i.label === label).heading?.text;
  assert.equal(at('Reported results'), 'Reported results — Table 1 (gap w.r.t. the best value)');
  assert.equal(at('Training environment & reward'), 'Training environment & reward');
  assert.deepEqual(other.map((h) => h.text), ['Training / optimization']);
  assert.equal(at('Inference / decoding'), 'Inference strategies');
  assert.equal(at('Limitations / notes'), 'Limitations and stated future work');
  assert.equal(at('Input features'), 'Inputs and model architecture');
  assert.equal(at('Architecture / structure'), 'Architecture');
  assert.equal(at('Code'), 'Code');
  assert.equal(at('Code repository'), 'Code repository');
});

test('sections: the list has the same entries in the same order for every paper; no heading is lost; a second match goes to Other', () => {
  const a = layoutSections(H());
  const b = layoutSections(H('Citation', 'Citation', 'Training', 'Something else'));
  assert.deepEqual(a.items.map((i) => i.label), SECTIONS.map((s) => s.label));
  assert.deepEqual(b.items.map((i) => i.label), a.items.map((i) => i.label));
  assert.ok(a.items.every((i) => i.heading === null) && a.other.length === 0);
  assert.deepEqual(b.other.map((h) => h.text), ['Citation', 'Training', 'Something else']);
  assert.equal(b.items.filter((i) => i.heading).length + b.other.length, 4);
});

test('sections: a benchmark page has its own fixed list, and no heading is lost', () => {
  const { items, other } = layoutSections(H('What it provides (Sec. 3-4)', 'Cautions when using this library', 'Stated limitations and future work', 'Something else'), BENCHMARK_SECTIONS);
  assert.deepEqual(items.map((i) => i.label), BENCHMARK_SECTIONS.map((s) => s.label));
  assert.deepEqual(items.filter((i) => i.heading).map((i) => i.label), ['What it provides', 'Cautions when using it', 'Stated limitations']);
  assert.deepEqual(other.map((h) => h.text), ['Something else']);
});

// The real wiki: the sections are a convention, so a rename in the wiki should show up here, not silently as grey entries.
test('sections: on the real paper pages every entry is matched by most papers and no heading is lost', (ctx) => {
  const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..', 'content', 'wiki', 'papers');
  const count = Object.fromEntries(SECTIONS.map((s) => [s.label, 0]));
  let papers = 0;
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith('.md') && x !== 'index.md')) {
    const t = fs.readFileSync(path.join(dir, f), 'utf8');
    if (!/^type:\s*paper\s*$/m.test(t.split('---')[1] ?? '')) continue;
    papers++;
    let fence = false; const hs = [];
    for (const line of t.split('---').slice(2).join('---').split('\n')) {
      if (/^```/.test(line)) fence = !fence;
      const m = !fence && line.match(/^## (.+)$/);
      if (m) hs.push({ text: m[1].trim(), slug: 'x' });
    }
    const { items, other } = layoutSections(hs);
    items.forEach((i) => { if (i.heading) count[i.label]++; });
    assert.equal(items.filter((i) => i.heading).length + other.length, hs.length, `${f}: a heading was lost`);
    // One paper with unusual headings is not a site failure (they are all listed under "Paper-specific sections"), and it must not turn a
    // paper PR red: report it. A rename across the wiki is caught below.
    if (other.length > 4) ctx.diagnostic(`${f}: ${other.length} headings match no section (${other.map((h) => h.text).join('; ')})`);
  }
  // A small wiki (one with two papers, say) has too few pages for a share to mean anything: the check is for a large one.
  if (papers < 15) return ctx.skip(`only ${papers} paper pages: the share of papers matching each section is not checked`);
  for (const [label, n] of Object.entries(count)) assert.ok(n >= 0.6 * papers, `"${label}" is matched by only ${n} of ${papers} papers: the wiki's headings changed, update src/lib/sections.js`);
});

test('jsonForScript: no raw "<" (so </script> and <!-- cannot break out of the tag) and it parses back to the same value', () => {
  const v = { code: 'x = a < b  # </script><!-- <img src=x onerror=alert(1)>', n: [1, 'a<b'], s: 'ok' };
  const out = jsonForScript(v);
  assert.ok(!out.includes('<'));
  assert.ok(out.includes('\\u003c/script>'));
  assert.deepEqual(JSON.parse(out), v);
  assert.equal(jsonForScript('plain'), '"plain"');
});

test('a build without the generated data says which files are missing and how to make them', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'need-data-'));
  const siteDir = path.join(dir, 'site');
  fs.mkdirSync(path.join(siteDir, 'src/data'), { recursive: true });
  assert.deepEqual(missingData(siteDir), ['src/data/data.json', 'src/data/tips.json', 'src/data/link-data.json', '../model-data/graphs']);
  for (const f of ['data.json', 'tips.json', 'link-data.json']) fs.writeFileSync(path.join(siteDir, 'src/data', f), '{}');
  fs.mkdirSync(path.join(dir, 'drawings/graphs'), { recursive: true });
  assert.deepEqual(missingData(siteDir, '../drawings'), []);
  assert.match(GENERATE, /build_data\.sh/);
  fs.rmSync(dir, { recursive: true });
});

test('data is made when missing, made again when its inputs change (committed or not), and otherwise left alone', () => {
  const repo = fs.mkdtempSync(path.join(os.tmpdir(), 'site-data-'));
  const siteDir = path.join(repo, 'frontend/site');
  const git = (...a) => execFileSync('git', ['-C', repo, ...a], { encoding: 'utf8' });
  const write = (file, text = 'x') => { fs.mkdirSync(path.dirname(path.join(repo, file)), { recursive: true }); fs.writeFileSync(path.join(repo, file), text); };
  let runs = 0, exit = 0, said = [];
  const generate = () => {                       // what build_data.sh does: the files, then the fingerprint, only on success
    runs += 1;
    if (exit) return exit;
    for (const f of ['data.json', 'tips.json', 'link-data.json']) write(`frontend/site/src/data/${f}`, '{}');
    fs.mkdirSync(path.join(repo, 'frontend/model-data/graphs'), { recursive: true });
    write(`frontend/site/${STAMP}`, JSON.stringify({ fingerprint: fingerprint(repo) }));
    return 0;
  };
  const ensure = (env = {}) => { said = []; return ensureData({ siteDir, repoDir: repo, env, generate, log: (m) => said.push(m) }); };
  const ran = (env) => { const before = runs; assert.equal(ensure(env), 0, said.join('\n')); return runs - before; };
  try {
    git('init', '-q');
    write('.gitignore', '__pycache__/\nfrontend/site/src/data/\n');
    write('content/wiki/a.md');
    assert.equal(dataState(siteDir, repo), 'missing');
    assert.equal(ran(), 1, 'missing data is generated');
    assert.equal(ran(), 0, 'current data is left alone');
    write('content/wiki/a.md', 'edited, not committed');
    assert.equal(dataState(siteDir, repo), 'old');
    assert.equal(ran(), 1, 'an uncommitted edit');
    write('content/wiki/papers/New_Paper_2026.md');
    assert.equal(ran(), 1, 'a new file that git does not track yet');
    fs.rmSync(path.join(repo, 'content/wiki/a.md'));
    assert.equal(ran(), 1, 'a deleted file');
    write('content/wiki/.DS_Store'); write('content/code/X/.DS_Store');
    assert.equal(ran(), 0, 'Finder files do not make the data old');
    write('content/code/X/__pycache__/m.pyc');
    write('frontend/site/src/pages/page.astro');
    assert.equal(ran(), 0, 'ignored files and the site\'s own pages are not what the data is made from');
    write('frontend/tools/extract_data.py');
    assert.equal(ran(), 1, 'a changed generator');

    write('content/code/y.py');
    assert.equal(ran({ SITE_DATA: 'keep' }), 0);
    assert.match(said.join('\n'), /OLD data[\s\S]*build_data\.sh/, 'keep: no generation, but a warning');
    exit = 3;
    assert.equal(ensure(), 3, 'a failed generation fails the command');
    assert.match(said.join('\n'), /could not be generated[\s\S]*SITE_DATA=keep/);
    assert.equal(dataState(siteDir, repo), 'old', 'and the data stays marked old');
    exit = 0;
    fs.rmSync(path.join(siteDir, 'src/data/data.json'));
    assert.equal(ensure({ SITE_DATA: 'keep' }), 1, 'keep cannot do without the data');
  } finally { fs.rmSync(repo, { recursive: true, force: true }); }
});

test('build, dev and test each make sure the data is current first', () => {
  const { scripts } = JSON.parse(fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), '../package.json'), 'utf8'));
  for (const name of ['predev', 'prebuild', 'pretest', 'data']) assert.equal(scripts[name], 'node scripts/data.mjs', name);
});

// Two generations at once delete each other's temporary files (seen: drawings failing while both runs reported success).
test('a second data generation waits until the first has finished, and a dead one does not block', async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'data-lock-'));
  const lock = path.join(path.dirname(fileURLToPath(import.meta.url)), '../../tools/lock.sh');
  const log = path.join(dir, 'log');
  const run = (name, hold) => new Promise((resolve) => {
    let err = '';
    const p = spawn('bash', ['-c', `set -euo pipefail; source "$1"; hold_lock "$2"; echo "${name} in" >> "$3"; sleep ${hold}; echo "${name} out" >> "$3"`, 'x', lock, path.join(dir, 'lock'), log]);
    p.stderr.on('data', (d) => (err += d));
    p.on('close', (code) => resolve({ code, err, p }));
  });
  try {
    const first = run('A', 1.5);
    for (let i = 0; i < 100 && !fs.existsSync(log); i++) await new Promise((r) => setTimeout(r, 50));
    const [a, b] = await Promise.all([first, run('B', 0)]);
    assert.deepEqual([a.code, b.code], [0, 0], a.err + b.err);
    assert.equal(fs.readFileSync(log, 'utf8'), 'A in\nA out\nB in\nB out\n');
    assert.match(b.err, /Another data generation is running: waiting for it\./);
    assert.doesNotMatch(a.err, /waiting/);
    const killed = spawn('bash', ['-c', 'source "$1"; hold_lock "$2"; exec sleep 30', 'x', lock, path.join(dir, 'lock')], { detached: true });
    await new Promise((r) => setTimeout(r, 500));
    process.kill(-killed.pid, 'SIGKILL');
    const c = await run('C', 0);
    assert.equal(c.code, 0, c.err);
    assert.doesNotMatch(c.err, /waiting/, 'the lock of a killed run is free');
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});

test('the repository address: every usual form of a remote becomes a plain web address, and nothing secret survives', async () => {
  const { repoUrl } = await import('../scripts/repo-url.mjs');
  const web = 'https://github.com/o/r';
  for (const remote of ['https://github.com/o/r', 'https://github.com/o/r.git', 'https://github.com/o/r/', 'git@github.com:o/r.git', 'ssh://git@github.com/o/r.git', 'ssh://git@github.com:22/o/r',
    'https://user:ghp_secret@github.com/o/r.git', 'https://ghp_secret@github.com/o/r', 'https://x-access-token:ghp_secret@github.com/o/r.git?x=ghp_secret#ghp_secret', 'user:ghp_secret@github.com:o/r.git', '  git@github.com:o/r.git\n']) {
    let got;
    try { got = repoUrl(remote); } catch (e) { got = `refused: ${e.message}`; }
    assert.doesNotMatch(got, /ghp_secret/, remote);
    if (!remote.startsWith('user:')) assert.equal(got, web, remote);
  }
  assert.equal(repoUrl('http://git.example.org:8080/o/r.git'), 'http://git.example.org:8080/o/r');
  for (const bad of ['', '/Users/someone/repo', '../repo', 'file:///tmp/repo', 'not a url', 'javascript:alert(1)']) {
    assert.throws(() => repoUrl(bad), /Set SITE_REPO=https:\/\/github\.com\/<owner>\/<repository>/, bad);
  }
  assert.throws(() => repoUrl('/home/ghp_secret/repo'), (e) => !e.message.includes('ghp_secret'), 'the message does not repeat what was given');
});

// N3: a generation that had to wait must not delete and remake what the other has just made, under the build that is using it.
test('build_data.sh: a run that waited for another does nothing when that one made current data; run alone it always generates', async () => {
  const repo = fs.mkdtempSync(path.join(os.tmpdir(), 'build-data-'));
  const here = path.dirname(fileURLToPath(import.meta.url));
  const copy = (from, to) => { fs.mkdirSync(path.dirname(path.join(repo, to)), { recursive: true }); fs.copyFileSync(path.join(here, from), path.join(repo, to)); };
  copy('../../tools/build_data.sh', 'frontend/tools/build_data.sh'); copy('../../tools/lock.sh', 'frontend/tools/lock.sh'); copy('../scripts/data.mjs', 'frontend/site/scripts/data.mjs');
  // stand-ins for the slow tools: `uv` records its call, is slow once, and writes what the generators would write
  const bin = path.join(repo, 'bin'), log = path.join(repo, 'calls.log');
  fs.mkdirSync(bin);
  const tool = (name, body) => { fs.writeFileSync(path.join(bin, name), `#!/usr/bin/env bash\n${body}\n`, { mode: 0o755 }); };
  tool('dot', 'exit 0');
  tool('uv', `echo "$*" >> "${log}"
case "$*" in *extract_data*) sleep 1.5 ;; esac
mkdir -p frontend/site/src/data frontend/model-data/graphs
for f in data tips link-data; do echo "{}" > frontend/site/src/data/$f.json; done`);
  execFileSync('git', ['-C', repo, 'init', '-q']);
  fs.writeFileSync(path.join(repo, '.gitignore'), 'bin/\ncalls.log\nfrontend/site/src/data/\nfrontend/model-data/\nfrontend/.data.lock\n');
  const run = () => new Promise((resolve) => {
    let out = '';
    const p = spawn('bash', ['frontend/tools/build_data.sh'], { cwd: repo, env: { ...process.env, PATH: `${bin}:${process.env.PATH}`, CI: '' } });
    p.stdout.on('data', (d) => (out += d)); p.stderr.on('data', (d) => (out += d));
    p.on('close', (code) => resolve({ code, out }));
  });
  const generations = () => (fs.existsSync(log) ? fs.readFileSync(log, 'utf8').split('\n').filter((l) => l.includes('extract_data')).length : 0);
  try {
    const first = run();
    for (let i = 0; i < 100 && !generations(); i++) await new Promise((r) => setTimeout(r, 50));
    const [a, b] = await Promise.all([first, run()]);
    assert.deepEqual([a.code, b.code], [0, 0], a.out + b.out);
    assert.equal(generations(), 1, 'one generation for both');
    assert.match(b.out, /waiting for it[\s\S]*The other run has just made the data/);
    assert.equal((await run()).code, 0);
    assert.equal(generations(), 2, 'run by hand on current data: it generates, as asked');
  } finally { fs.rmSync(repo, { recursive: true, force: true }); }
});

test('the footer of every page says that agents wrote the pages, and links the licences and where to report a problem', () => {
  const footer = fs.readFileSync(new URL('../src/components/Footer.astro', import.meta.url), 'utf8');
  const base = fs.readFileSync(new URL('../src/layouts/Base.astro', import.meta.url), 'utf8');
  assert.match(base, /<Footer \/>/, 'Base.astro, the shell of every page, includes it');
  assert.match(footer, /written by AI agents/);
  assert.match(footer, /not\s+complete/);
  for (const target of ['RIGHTS.md#reporting-a-problem', 'README.md#adding-a-paper`', 'RIGHTS.md`', 'LICENSE`', 'LICENSE-CC-BY-4.0`']) assert.ok(footer.includes(target), `links ${target}`);
});

// ---- the wiki sidebar ----------------------------------------------------------------------------------------------------------------
test('the sidebar lists the pages of each subfolder apart, under its index page or its name', () => {
  const ids = ['components/roles/encoder', 'components/index', 'components/blocks/lstm', 'components/about', 'components/blocks/additive-pointer'];
  const tree = sidebarTree(ids.map((id) => ({ id })), 'components');
  assert.equal(tree.index.id, 'components/index');
  assert.deepEqual(tree.pages.map((e) => e.id), ['components/about']);
  assert.deepEqual(tree.folders.map((f) => [f.name, f.index, f.pages.map((e) => e.id)]), [
    ['blocks', null, ['components/blocks/additive-pointer', 'components/blocks/lstm']],
    ['roles', null, ['components/roles/encoder']],
  ]);
  assert.equal(folderLabel('learned-solvers'), 'Learned solvers');
});

test('the sidebar keeps a folder inside a folder, with its index page as the heading; the root has no folder to strip', () => {
  const tree = sidebarTree(['methods/solver-types/learned-solvers/b', 'methods/solver-types/index'].map((id) => ({ id })), 'methods');
  assert.equal(tree.folders[0].index.id, 'methods/solver-types/index');
  assert.deepEqual(tree.folders[0].folders[0].pages.map((e) => e.id), ['methods/solver-types/learned-solvers/b']);
  assert.equal(sidebarTree([{ id: 'index' }], '').index.id, 'index');
});

test('a sidebar subfolder holds its index page, its pages and those of its subfolders, and no others', () => {
  const tree = sidebarTree(['m/a/index', 'm/a/b/page', 'm/c/other'].map((id) => ({ id })), 'm');
  const [a, c] = tree.folders;
  assert.ok(holds(a, 'm/a/index') && holds(a, 'm/a/b/page'));
  assert.ok(!holds(a, 'm/c/other') && !holds(c, 'm/a/b/page'));
});
