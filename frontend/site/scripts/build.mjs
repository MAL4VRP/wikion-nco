// astro build, then the Pagefind index of the result. SITE_OUT, SITE_BASE, WIKI_DIR... are read by astro.config.mjs.
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { dataState, GENERATE, missingData, OLD } from './data.mjs';

const site = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const run = (args) => { const r = spawnSync('npx', args, { cwd: site, stdio: 'inherit', env: process.env }); if (r.status !== 0) process.exit(r.status ?? 1); };
const other = process.env.SITE_DATA_DIR;                                   // other data (the tests' sample): nothing to make or age
const missing = other ? [] : missingData(site, process.env.MODEL_DATA);
if (missing.length) {
  console.error(`The site's data is generated, not committed. Missing: ${missing.join(', ')}\nRun from the repository root:  ${GENERATE}`);
  process.exit(1);
}
// `npm run build` has made or refreshed the data by now (prebuild); this matters when this file is run directly or with SITE_DATA=keep.
if (!other && dataState(site, undefined, process.env.MODEL_DATA) === 'old') process.on('exit', () => console.warn(`\n${OLD}`));   // after the build's output
run(['astro', 'build']);
// The drawings of the networks are generated files (frontend/tools/model_graphs.py); they are served as static files.
const out = path.resolve(site, process.env.SITE_OUT ?? 'dist');
const graphs = path.resolve(site, process.env.MODEL_DATA ?? '../model-data', 'graphs');
fs.mkdirSync(path.join(out, 'model-data', 'graphs'), { recursive: true });
fs.cpSync(graphs, path.join(out, 'model-data', 'graphs'), { recursive: true });
run(['pagefind', '--site', process.env.SITE_OUT ?? 'dist']);
