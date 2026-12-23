// Check a built site (dist/) against the wiki it was built from. Node built-ins only.
//   npm run build && npm run check          (SITE_BASE=/Wikion for a build under a subpath)
// The command fails (exit 1) on: a page of the wiki that was not built, a link or anchor that does not resolve, a relative link
// that was not rewritten, a `.md` link left in a page, a formula whose source has a TAB or a doubled backslash (broken math escapes:
// KaTeX accepts them but they render wrongly; the wiki's own build refuses them too). It reports, without failing,
// formulas KaTeX could not parse and formulas that read like prose (two dollar amounts in one paragraph).
// `checkBuild()` returns the same findings as an object, for tests/site.test.mjs.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
  const p = path.join(dir, e.name);
  return e.isDirectory() ? walk(p) : [p];
});

export function checkBuild({ dist, wiki, base = '' }) {
  base = base.replace(/\/+$/, '');
  const mdFiles = walk(wiki).filter((f) => f.endsWith('.md')).map((f) => path.relative(wiki, f).split(path.sep).join('/').replace(/\.md$/, ''));
  const routeOf = (id) => (id === 'index' ? '/wiki/' : '/' + id.replace(/\/index$/, '') + '/');   // / is the Home of the data views
  const pages = new Map();                                   // route -> { html, ids }
  for (const f of walk(dist).filter((f) => f.endsWith('index.html') && !f.includes(path.sep + 'pagefind' + path.sep))) {
    const rel = path.relative(dist, path.dirname(f)).split(path.sep).filter(Boolean).join('/');
    const html = fs.readFileSync(f, 'utf8');
    pages.set(rel ? `/${rel}/` : '/', { html, ids: new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1])) });
  }

  const wikiRoutes = new Set(mdFiles.map(routeOf));
  const r = { pages: pages.size, viewPages: [...pages.keys()].filter((k) => !wikiRoutes.has(k)), wikiPages: mdFiles.length, missing: mdFiles.filter((id) => !pages.has(routeOf(id))),
              internal: 0, github: 0, external: 0, broken: [], brokenViews: [], rawRelative: [], mdLeft: [], noTitle: [], katexErrors: [], badMath: [], proseMath: [] };
  for (const [route, page] of pages) {
    if (!/<h1[\s>]/.test(page.html)) r.noTitle.push(route);
    // With throwOnError off, KaTeX does not throw: it prints the part it cannot parse in its error colour (#cc0000), and rehype-katex's
    // `katex-error` class only appears when something does throw. Look for both.
    for (const m of page.html.matchAll(/<math[\s\S]*?<\/math>/g))
      if (m[0].includes('mathcolor="#cc0000"')) r.katexErrors.push([route, (m[0].match(/<annotation[^>]*>([^<]*)</)?.[1] ?? '').slice(0, 90)]);
    for (const m of page.html.matchAll(/<span class="katex-error"[^>]*title="([^"]*)"/g)) r.katexErrors.push([route, m[1].slice(0, 90)]);
    // KaTeX accepts a TAB inside `\tanh` and a doubled backslash (a line break glued to a word), so neither is a KaTeX error:
    // read the TeX source that KaTeX keeps in each formula's <annotation>.
    for (const m of page.html.matchAll(/<annotation encoding="application\/x-tex">([\s\S]*?)<\/annotation>/g))
      if (/[\x00-\x08\x09\x0b-\x1f]|\\\\[A-Za-z]/.test(m[1])) r.badMath.push([route, JSON.stringify(m[1]).slice(0, 60)]);
    // A formula that reads like prose: two dollar amounts in one paragraph ("costs $100 and then $200") are paired by remark-math into
    // the formula `100 and then `. Words inside \text{} / \mathrm{} and command names are not counted.
    for (const m of page.html.matchAll(/<annotation encoding="application\/x-tex">([\s\S]*?)<\/annotation>/g)) {
      const bare = m[1].replace(/\\(?:text|mathrm|mathbf|mathit|operatorname|mathbb|mathcal)\{[^}]*\}/g, '').replace(/\\[A-Za-z]+/g, '');
      if (/(?<![\\A-Za-z_^])[A-Za-z]{3,}\s+[A-Za-z]{3,}/.test(bare)) r.proseMath.push([route, JSON.stringify(m[1]).slice(0, 60)]);
    }
    const markup = page.html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '')
      .replace(/<footer class="site-foot">[\s\S]*?<\/footer>/, '');   // a template string in a script is not a link; the footer is the same on every page and has its own test
    for (const m of markup.matchAll(/\shref="([^"]*)"/g)) {
      const href = m[1].replace(/&amp;/g, '&');
      if (/^https?:\/\/github\.com\//.test(href) && /\/(blob|tree)\/main\//.test(href)) { r.github++; continue; }
      if (/^(https?:|mailto:|\/\/)/.test(href)) { r.external++; continue; }
      if (href.endsWith('.md') || href.includes('.md#')) r.mdLeft.push([route, href]);
      if (!href.startsWith('/') && !href.startsWith('#')) { r.rawRelative.push([route, href]); continue; }
      r.internal++;
      const bad = wikiRoutes.has(route) ? r.broken : r.brokenViews;   // a data view linking to a missing paper page is its own finding
      const [p, hash] = href.split('#');
      // under a subpath every site link carries it; without it the link leaves the site, whatever file the build holds
      if (base && p !== '' && p !== base && !p.startsWith(base + '/')) { bad.push([route, href, `lacks the base path ${base}`]); continue; }
      const target = p === '' ? route : p.slice(base.length) || '/';
      const tp = pages.get(target.endsWith('/') ? target : target + '/');
      if (!tp) {
        if (!fs.existsSync(path.join(dist, target))) bad.push([route, href, 'no such page or file']);
      } else if (hash && wikiRoutes.has(target.endsWith('/') ? target : target + '/') && !tp.ids.has(decodeURIComponent(hash))) bad.push([route, href, 'no such anchor']);
      // an anchor into a data view (/views/#Results) is a tab name that the page's script opens, not an element id: not checkable here
    }
    // Images, scripts and other files a page loads. The opening <script> tags stay (they carry src); what is inside a script does not.
    const loads = page.html.replace(/(<script\b[^>]*>)[\s\S]*?<\/script>/g, '$1</script>');
    for (const m of loads.matchAll(/\ssrc="([^"]*)"/g)) {
      const src = m[1].replace(/&amp;/g, '&');
      if (/^(https?:|data:|\/\/)/.test(src)) continue;
      if (!src.startsWith('/')) { r.rawRelative.push([route, src]); continue; }
      const bad = wikiRoutes.has(route) ? r.broken : r.brokenViews, p = src.split(/[?#]/)[0];
      if (base && !p.startsWith(base + '/')) bad.push([route, src, `lacks the base path ${base}`]);
      else if (!fs.existsSync(path.join(dist, p.slice(base.length)))) bad.push([route, src, 'no such page or file']);
    }
  }
  r.failures = [
    r.missing.length && `pages of the wiki that were not built: ${r.missing.join(', ')}`,
    r.broken.length && `${r.broken.length} broken internal links`,
    r.brokenViews.length && `${r.brokenViews.length} broken links on the data views (a paper page that does not exist?)`,
    r.rawRelative.length && `${r.rawRelative.length} relative links not rewritten`,
    r.mdLeft.length && `${r.mdLeft.length} links still end in .md`,
    r.badMath.length && `${r.badMath.length} formulas with a TAB or a doubled backslash in their source (broken math escapes)`,
    r.katexErrors.length && `${r.katexErrors.length} formulas that KaTeX could not render (shown as red text on the page)`,
  ].filter(Boolean);
  return r;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const here = path.dirname(fileURLToPath(import.meta.url));
  const r = checkBuild({
    dist: path.resolve(here, '..', process.env.SITE_OUT ?? 'dist'),
    wiki: path.resolve(here, '..', process.env.WIKI_DIR ?? '../../content/wiki'),
    base: process.env.SITE_BASE ?? '/',
  });
  console.log(`pages: ${r.pages} built = ${r.wikiPages} of the wiki + ${r.viewPages.length} data views (${r.viewPages.join(' ')})`);
  console.log(`links: ${r.internal} internal, ${r.github} to GitHub (outside the wiki), ${r.external} external`);
  console.log(`formulas with a TAB or a doubled backslash in their source: ${r.badMath.length}`);
  for (const [p, t] of r.badMath.slice(0, 14)) console.log(`  ${p}  ${t}`);
  console.log(`formulas that read like prose (probably two dollar amounts): ${r.proseMath.length}`);
  for (const [p, t] of r.proseMath.slice(0, 8)) console.log(`  ${p}  ${t}`);
  console.log(`math errors reported by KaTeX: ${r.katexErrors.length}`);
  for (const [p, t] of r.katexErrors.slice(0, 12)) console.log(`  ${p}  ${t}`);
  console.log(`pages with no <h1>: ${r.noTitle.length}${r.noTitle.length ? ' (' + r.noTitle.slice(0, 5).join(', ') + ')' : ''}`);
  for (const b of [...r.broken, ...r.brokenViews].slice(0, 15)) console.log('  BROKEN', ...b);
  for (const b of r.rawRelative.slice(0, 8)) console.log('  RELATIVE', ...b);
  for (const b of r.mdLeft.slice(0, 8)) console.log('  MD', ...b);
  if (r.failures.length) { console.log('\nFAIL: ' + r.failures.join('; ')); process.exit(1); }
  console.log('\nOK');
}
