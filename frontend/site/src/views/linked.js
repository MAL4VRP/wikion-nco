// The linked view of a paper: the five decomposition boxes, the data-flow graph and the code, linked.
// Click a box to light its modules in the graph and show its code; click a green module in the graph to go to a box.
// `LD` is this paper's entry of link-data.json (from the `# wiki:` markers and the drawing).
import { pyhl } from './pyhl.js';
import { esc } from './common.js';

const hit = (name, paths) => paths.some((p) => name === p || name.startsWith(p + '.') || p.startsWith(name + '.'));

export async function mountLinked(LD, { base, document, fetch, math }) {
  const $ = (id) => document.getElementById(id);
  const { steps } = LD, nodes = LD.nodes || {};
  $('pipe').innerHTML = steps.map((s, i) => `<button data-i="${i}" class="${(s.paths.length || s.snips.length) ? '' : 'dis'}" title="${esc(s.note)}"><b>${esc(s.code)} ${esc(s.label)}</b>${esc(s.cell)}</button>`).join('');
  math && math($('pipe'));
  let svg = null;
  const noDrawing = (why, title = '') => {
    $('link2').classList.add('nodraw');
    $('gwrap').innerHTML = `<p class="k" style="padding:12px;color:var(--mut)" title="${esc(title)}">${why} The boxes and code still come from the code markers.</p>`;
  };
  if (LD.graph) {
    // A drawing that cannot be fetched must not stop the page: the boxes are wired below either way.
    let drawing = '';
    try { const r = await fetch(`${base}/${LD.graph}`); if (r.ok) drawing = await r.text(); } catch { /* the network */ }
    if (drawing.includes('<svg')) { $('gwrap').innerHTML = drawing; svg = $('gwrap').querySelector('svg'); }
    if (!svg) noDrawing('The drawing could not be loaded.');
    else {
      svg.classList.add('invert');
      const tb = $('gtool'); tb.hidden = false;
      tb.innerHTML = `Drawing: <button data-m="fit">Fit width</button><button data-m="actual">Actual size</button> <a href="${esc(base + '/' + LD.graph)}" target="_blank" rel="noopener">open in a new tab</a>`;
      const mode = (m) => { svg.classList.toggle('actual', m === 'actual'); tb.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.m === m)); };
      tb.querySelectorAll('button').forEach((b) => (b.onclick = () => mode(b.dataset.m)));
      mode('fit');                                             // the whole drawing first; "Actual size" to read a large one
    }
  } else noDrawing("No drawing for this paper: torchview could not render this model's trace.", LD.graph_error || '');
  let cur = 0;
  const pick = (i) => {
    cur = i;
    const s = steps[i];
    $('pipe').querySelectorAll('button').forEach((b, k) => b.classList.toggle('on', k === i));
    let n = 0;
    if (svg) {
      svg.querySelectorAll('g.node.hl').forEach((g) => g.classList.remove('hl'));
      svg.querySelectorAll('g.node').forEach((g) => { const name = nodes[g.querySelector('title').textContent]; if (name && hit(name, s.paths)) { g.classList.add('hl'); n++; } });
    }
    const names = s.snips.map((x) => x.label).join(', ');
    $('msg').textContent = `${s.code} ${s.label}: ` + (s.paths.length
      ? `implemented by ${s.paths.slice(0, 4).join(', ')}${s.paths.length > 4 ? ' and ' + (s.paths.length - 4) + ' more' : ''}; ` + (svg ? `${n} box${n === 1 ? '' : 'es'} highlighted in the graph.` : 'no drawing to highlight.') + (s.note ? ' ' + s.note : '')
      : s.snips.length ? `implemented by ${names}. These are functions or methods, not modules, so nothing is highlighted in the graph.` + (s.note ? ' ' + s.note : '')
      : 'no code for this box. ' + (s.note || ''));
    $('codeb').querySelector('.chd').textContent = s.snips.length ? s.snips.map((x) => `${x.label} · ${x.file}:${x.start}`).join('  ·  ') : 'no code in the network for this box';
    $('codeb').querySelector('pre').innerHTML = s.snips.map((x) => x.code.split('\n').map((l, k) => `<span class="ln">${x.start + k}</span>${pyhl(l)}`).join('\n')).join('\n<span class="ln"></span>…\n');
    const hl = svg && svg.querySelector('g.node.hl');
    if (hl) {                                                  // scroll inside the graph panel only, never the page
      const box = $('gwrap'), r = hl.getBoundingClientRect(), g = box.getBoundingClientRect();
      box.scrollTo({ top: Math.max(0, box.scrollTop + (r.top - g.top) - g.height / 3), left: Math.max(0, box.scrollLeft + (r.left - g.left) - g.width / 2), behavior: 'auto' });
    }
  };
  $('pipe').querySelectorAll('button').forEach((b) => (b.onclick = () => pick(+b.dataset.i)));
  if (svg) svg.querySelectorAll('g.node').forEach((g) => {     // a module of the graph leads to the boxes that use it
    const name = nodes[g.querySelector('title').textContent];
    if (!name) return;
    const m = steps.map((s, i) => (hit(name, s.paths) ? i : -1)).filter((i) => i >= 0);
    if (!m.length) return;
    g.style.cursor = 'pointer';
    g.insertAdjacentHTML('beforeend', `<title>${esc(name)} · click: ${esc(m.map((i) => steps[i].code).join(' / '))}</title>`);
    g.addEventListener('click', () => pick(m[(m.indexOf(cur) + 1) % m.length]));
  });
  const first = steps.findIndex((s) => s.paths.length);
  pick(Math.max(0, first >= 0 ? first : steps.findIndex((s) => s.snips.length)));
  return { pick, steps };
}
