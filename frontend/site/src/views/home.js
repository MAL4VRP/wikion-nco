// Home: stat cards, the backlog bar and the wiki graph.
import { wikiGraph } from './wikigraph.js';
import { esc } from './common.js';

const list = (v) => (v == null ? [] : Array.isArray(v) ? v : [v]);
// What the graph shows for the chosen domains (none chosen: everything): the papers of those domains, and of their problems only those
// whose page the wiki files under one of them (problems/<domain>/<problem>.md). A problem without a page is kept: the wiki places it nowhere.
export function graphSelection(papers, tips, domains) {
  if (!domains.length) return { papers, keepProblem: () => true, hasPage: () => true };
  const hasPage = (tag) => !!tips.problems?.[tips.problem_tags?.[tag] ?? tag];
  const keepProblem = (tag) => { const page = tips.problems?.[tips.problem_tags?.[tag] ?? tag]; return !page || domains.includes(page.path.split('/')[1]); };
  return { papers: papers.filter((p) => list(p.facets.domains).some((d) => domains.includes(d))), keepProblem, hasPage };
}
// What else the graph draws, from the address: libraries and benchmarks and listed papers are both on unless the address says
// `?libraries=off` or `?listed=off`, and each is offered only when there is something to draw.
export function graphShow(query, hasLibs, hasListed) {
  return { libraries: hasLibs && query.get('libraries') !== 'off', listed: hasListed && query.get('listed') !== 'off' };
}
// The extra nodes of the graph, for the chosen domains (none chosen: all). `show.libraries` asks for the libraries and benchmarks, `show.listed` for
// what is only listed (no page). A listed paper needs `listed`; a listed library or benchmark needs both, so turning either option off removes it.
// Only those that name problems are drawn.
export function graphExtras(D, domains, show) {
  const inDomain = (xs) => !domains.length || list(xs).some((d) => domains.includes(d));
  const libs = [...(show.libraries ? (D.benchmarks || []).map((b) => ({ ...b, listed: false })) : []), ...(show.libraries && show.listed ? (D.listed_benchmarks || []).map((b) => ({ ...b, listed: true })) : [])]
    .filter((b) => b.problems.length && inDomain(b.domains));
  const listedPapers = show.listed ? (D.listed || []).filter((p) => inDomain(p.facets.domains)) : [];
  return { libs, listed: listedPapers };
}
// The numbers on the stat cards, each counted by script from the data, with the page it leads to. (Template strings: a quoted '${base}'
// is not interpolated, which is how these links once pointed nowhere.)
export function homeStats(D, base) {
  const P = D.papers;
  const ver = P.filter((p) => p.trust === 'human-reviewed' || p.trust === 'machine-confirmed').length, tot = P.reduce((s, p) => s + p.cov.result_rows, 0);
  const rep = P.reduce((s, p) => s + p.cov.repro.reproduced, 0), par = P.reduce((s, p) => s + p.cov.repro.partial, 0);
  const code = P.filter((p) => p.cov.code_files.length).length;
  const checks = D.checks.groups.flatMap((g) => g.items), pass = checks.filter((c) => c.state === 'ok').length;
  const warn = checks.filter((c) => String(c.state).startsWith('warn')).length;          // a warning is not a check that does not pass
  const L = D.listed || [], ready = L.filter((p) => !p.missing_blocks.length).length;
  // Listed papers are never counted as processed: they have an entry, no page, and no check of ours beyond the entry's.
  const listedCards = L.length ? [
    [L.length, 'papers listed: read against their source, no page yet', `${base}/explorer/?Show=listed`],
    [`${ready} of ${L.length}`, 'listed papers whose block pages all exist', `${base}/views/#Pipeline`],
  ] : [];
  return [
    [P.length + (D.benchmarks || []).length, 'papers processed', `${base}/explorer/`],
    [`${ver} of ${P.length}`, 'paper pages independently verified', `${base}/coverage/`],
    [code, 'code reimplementations', `${base}/coverage/`],
    [`${rep} of ${tot}`, `result rows fully reproduced, ${par} more partly`, `${base}/views/#Results`],
    [`${pass} of ${checks.length - warn}`, `checks the wiki runs on its pages pass${warn ? `, ${warn} warning${warn === 1 ? '' : 's'}` : ''} (run when the data was made)`, `${base}/coverage/#checks`],
    ...listedCards,
  ];
}

// The bar of the queue. `counts` holds only the statuses that occur, so each may be missing; an empty part is not drawn.
export function queueBar(D, base) {
  const c = D.counts, n = (k) => (k === 'listed' ? (D.listed || []).length : c[k] || 0);
  const parts = [['processed', 'processed', 'var(--c1)', 'papers processed'], ['processed-review', 'reviews', 'var(--c2)', 'survey papers reviewed'],
    ['processed-benchmark', 'benchmarks', 'var(--g-role)', 'benchmark and library papers processed'], ['listed', 'listed', '#7a4b00', 'papers read against their source and listed, no page yet'],
    ['backlog', 'backlog', 'var(--c3)', 'candidate papers queued']];
  const total = parts.reduce((s, [k]) => s + n(k), 0) || 1;
  const bars = parts.filter(([k]) => n(k)).map(([k, label, color, title]) => `<div style="width:${(n(k) / total * 100).toFixed(2)}%;background:${color}" title="${title}">${label} ${n(k)}</div>`).join('');
  return `<div class="stack">${bars}</div><p class="msg">Papers processed, survey papers reviewed, benchmarks processed, papers listed with no page, and candidates still queued. <a href="${base}/views/#Pipeline">Browse the queue →</a></p>`;
}

// The coverage sentence under the graph, counted from the data so that it cannot go stale when a page is added.
export function coverageNote(D) {
  const P = D.papers, libs = (D.benchmarks || []).length, code = P.filter((p) => p.cov.code_files.length).length;
  const parts = [];
  if (P.length) parts.push(`${P.length === 1 ? 'one model has' : `${P.length} models have`} a full page${code === P.length ? ' and code' : code === 0 ? ', none with code' : `, ${code} of them with code`}`);
  if (libs) parts.push(`${libs === 1 ? 'one library or benchmark has' : `${libs} libraries or benchmarks have`} a full page`);
  return `Coverage is early: ${parts.length ? `${parts.join(', ')}, and other` : 'other'} papers and libraries are listed with a link and tags.`;
}

export function mountHome(D, tips, base, { document, location, history }) {
  const P = D.papers;
  const g = document.getElementById('g'), stats = document.getElementById('stats'), queue = document.getElementById('queue');


stats.innerHTML=homeStats(D,base).map(([n,t,l])=>`<a class="stat" href="${l}" style="color:inherit;text-decoration:none"><div class="n">${n}</div><div class="t">${t}</div></a>`).join('');
queue.innerHTML=queueBar(D,base);
const note = document.getElementById('coverage-note');
if (note) note.textContent = coverageNote(D);
// the domain chips above the graph; the choice is kept in the URL (?domain=routing) so it can be shared
const countIn = (ps) => { const c = {}; ps.forEach((p) => list(p.facets.domains).forEach((d) => (c[d] = (c[d] || 0) + 1))); return c; };
const known = countIn([...P, ...(D.listed || [])]);      // a domain only listed papers have can still be chosen
const query = new URLSearchParams(location.search), chosen = new Set(query.getAll('domain').filter((d) => Object.hasOwn(known, d)));
const bar = document.getElementById('domains');
const chip = (d, label, n, on) => `<button class="chip ${on ? 'on' : ''}" aria-pressed="${on}" data-d="${esc(d)}">${esc(label)}<small>${n}</small></button>`;
let graph = null;
// What else the graph draws (kept in the URL: ?libraries=off, ?listed=off). Both are on by default.
const hasLibs = (D.benchmarks || []).some((b) => b.problems.length), hasListed = (D.listed || []).length > 0 || (D.listed_benchmarks || []).some((b) => b.problems.length);
const show = graphShow(query, hasLibs, hasListed);
const options = document.getElementById('graph-options'), legendLib = document.getElementById('leg-lib'), legendListed = document.getElementById('leg-listed'), legendListedLib = document.getElementById('leg-listed-lib');
const option = (key, label, on) => `<button class="chip ${on ? 'on' : ''}" aria-pressed="${on}" data-o="${key}">${esc(label)}</button>`;
const drawOptions = () => {
  options.innerHTML = (hasLibs || hasListed) ? '<span class="lab">Also show</span>' + (hasLibs ? option('libraries', 'libraries and benchmarks', show.libraries) : '') + (hasListed ? option('listed', 'listed (no page yet)', show.listed) : '') : '';
  legendLib.hidden = !show.libraries; legendListedLib.hidden = !(show.libraries && show.listed && (D.listed_benchmarks || []).some((b) => b.problems.length)); legendListed.hidden = !show.listed;
  options.querySelectorAll('.chip').forEach((b) => (b.onclick = () => {
    const k = b.dataset.o;
    show[k] = !show[k];
    if (show[k]) query.delete(k); else query.set(k, 'off');
    history.replaceState(null, '', String(query) ? '?' + query : location.pathname);
    drawOptions(); draw();
  }));
};
const draw = () => {
  const shown = [...P, ...(show.listed ? D.listed || [] : [])], counts = countIn(shown);          // the chips count what the graph can draw
  chosen.forEach((d) => (counts[d] ??= 0));                                                         // a chosen domain keeps its chip, so the choice shows and can be undone
  bar.innerHTML = '<span class="lab">Domain</span>' + chip('', 'all', shown.length, !chosen.size) +
    Object.entries(counts).sort((a, b) => b[1] - a[1]).map(([d, n]) => chip(d, d, n, chosen.has(d))).join('');
  bar.querySelectorAll('.chip').forEach((b) => (b.onclick = () => {
    const d = b.dataset.d;
    if (!d) chosen.clear(); else if (!chosen.delete(d)) chosen.add(d);
    query.delete('domain'); chosen.forEach((x) => query.append('domain', x));
    history.replaceState(null, '', String(query) ? '?' + query : location.pathname);
    draw();
  }));
  graph?.destroy();
  const view = graphSelection(P, tips, [...chosen]);
  const extras = graphExtras(D, [...chosen], show);
  graph = wikiGraph(g, view.papers, { height: 420, link: true, tips, base, document, keepProblem: view.keepProblem, hasPage: view.hasPage, ...extras });
};
drawOptions();
draw();

}
