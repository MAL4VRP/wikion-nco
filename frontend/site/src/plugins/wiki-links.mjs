// Rewrite the relative links of a wiki page for the site.
//   ../papers/AM_Kool_2019.md#code  ->  <base>/papers/AM_Kool_2019/#code      (a page of the wiki)
//   ../../code/AM_Kool_2019/model.py ->  <repo>/blob/main/content/code/AM_Kool_2019/model.py   (outside the wiki: GitHub)
//   ../../code/AM_Kool_2019/          ->  <repo>/tree/main/content/code/AM_Kool_2019
// Absolute URLs and in-page anchors are left alone. The wiki's own rule is "relative Markdown links only".
import path from 'node:path';

export default function wikiLinks({ base, repo, wikiDir, repoDir }) {
  const wiki = path.resolve(wikiDir);
  const repoRoot = path.resolve(repoDir);
  const inside = (p, dir) => p === dir || p.startsWith(dir + path.sep);
  const route = (rel) => {                                     // 'papers/index' -> 'papers', 'index' -> 'wiki'
    rel = rel.replace(/\.md$/, '');
    if (rel === 'index') return 'wiki';          // the wiki's front page lives at /wiki/; / is the Home of the data views
    return rel.endsWith('/index') ? rel.slice(0, -'/index'.length) : rel;
  };
  const rewrite = (url, file) => {
    if (!url || /^([a-z][a-z0-9+.-]*:|\/\/|#|\/)/i.test(url)) return url;
    const [target, hash = ''] = url.split('#');
    const abs = path.resolve(path.dirname(file), target);
    const suffix = hash ? '#' + hash : '';
    if (inside(abs, wiki) && abs.endsWith('.md')) {
      const r = route(path.relative(wiki, abs).split(path.sep).join('/'));
      return `${base}/${r}${r ? '/' : ''}${suffix}`;
    }
    if (inside(abs, repoRoot)) {
      const rel = path.relative(repoRoot, abs).split(path.sep).join('/');
      const kind = target.endsWith('/') || !path.extname(abs) ? 'tree' : 'blob';
      return `${repo}/${kind}/main/${rel}${suffix}`;
    }
    return url;
  };
  const walk = (node, file) => {
    if (node.type === 'link' || node.type === 'definition') node.url = rewrite(node.url, file);
    for (const c of node.children ?? []) walk(c, file);
  };
  return (tree, file) => { if (file.path) walk(tree, file.path); };
}
