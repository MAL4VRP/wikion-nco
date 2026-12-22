// Read-only site for the wiki. It reads ../../content/wiki in place; nothing here writes to it.
import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import { execSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import wikiLinks from './src/plugins/wiki-links.mjs';
import wrapTables from './src/plugins/wrap-tables.mjs';
import pagefindIgnoreMath from './src/plugins/pagefind-ignore-math.mjs';
import { repoUrl } from './scripts/repo-url.mjs';

const here = fileURLToPath(new URL('.', import.meta.url));
const root = fileURLToPath(new URL('../../', import.meta.url));          // the repository root
// WIKI_DIR / REPO_DIR / SITE_OUT / SITE_CACHE point the build at another wiki (the test fixture) and keep its output apart.
const wikiDir = path.resolve(here, process.env.WIKI_DIR ?? '../../content/wiki') + '/';
const repoDir = path.resolve(here, process.env.REPO_DIR ?? '../..') + '/';
const base = (process.env.SITE_BASE ?? '/').replace(/\/+$/, '');          // '' at the domain root, '/wikion-nco' under GitHub Pages
// `git config` fails when there is no origin; repoUrl then says what to set. It drops any user, password or token.
const origin = () => { try { return execSync('git config remote.origin.url', { cwd: root, stdio: ['ignore', 'pipe', 'ignore'] }).toString(); } catch { return ''; } };
const repo = repoUrl(process.env.SITE_REPO ?? origin());
// SITE_DATA_DIR points the build at other generated files (the tests' sample data) in place of src/data.
const dataDir = process.env.SITE_DATA_DIR && path.resolve(here, process.env.SITE_DATA_DIR);
const otherData = {
  name: 'site-data-dir', enforce: 'pre',
  resolveId(id) { const m = dataDir && id.match(/\/data\/(data|tips|link-data)\.json$/); return m ? path.join(dataDir, `${m[1]}.json`) : null; },
};

export default defineConfig({
  base: base || '/',
  outDir: process.env.SITE_OUT ?? './dist',
  cacheDir: process.env.SITE_CACHE ?? './node_modules/.astro',
  trailingSlash: 'always',
  markdown: {
    processor: unified({
      remarkPlugins: [remarkMath, [wikiLinks, { base, repo, wikiDir, repoDir }]],
      // throwOnError off: a formula KaTeX cannot parse becomes a `.katex-error` span that scripts/check-build.mjs counts.
      rehypePlugins: [[rehypeKatex, { throwOnError: false, strict: 'ignore' }], pagefindIgnoreMath, wrapTables],
    }),
  },
  vite: { server: { fs: { allow: ['../..'] } }, define: { __SITE_REPO__: JSON.stringify(repo) }, plugins: [otherData] },
});
