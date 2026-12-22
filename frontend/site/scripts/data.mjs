// The site is built from generated data that is not committed. `npm run build`, `npm run dev` and `npm test` run this file first
// (package.json), so the data is made when it is missing and made again when the files it comes from have changed.
//
//   node scripts/data.mjs                   make the data if it is missing or old
//   SITE_DATA=keep node scripts/data.mjs    use the data that is there, with a warning if it is old (where it cannot be generated)
//
// "Old" is decided by content: frontend/tools/build_data.sh stores a fingerprint of the input files next to the data.
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const GENERATE = 'bash frontend/tools/build_data.sh';
export const STAMP = 'src/data/stamp.json';
// What the data is made from, relative to the repository root (the generators, and the wiki's checks whose results the site shows).
export const INPUTS = ['content', 'core', 'nco', 'tools', 'tests', 'wikion.yaml', 'AGENTS.md', 'pyproject.toml', 'uv.lock',
  'frontend/tools'];

export function missingData(siteDir, modelData = '../model-data') {
  const needed = ['src/data/data.json', 'src/data/tips.json', 'src/data/link-data.json', path.join(modelData, 'graphs')];
  return needed.filter((f) => !fs.existsSync(path.resolve(siteDir, f)));
}

// A hash of the names and contents of the input files: tracked and new ones, committed or not; ignored files (caches, checkpoints)
// do not count. null outside a git checkout, where nothing can be said.
export function fingerprint(repoDir) {
  const r = spawnSync('git', ['-C', repoDir, 'ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', ...INPUTS],
    { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  if (r.status !== 0) return null;
  const hash = createHash('sha256');
  const names = r.stdout.split('\0').filter((n) => n && path.basename(n) !== '.DS_Store');   // macOS's Finder writes these; nothing reads them
  for (const name of [...new Set(names)].sort()) {
    const file = path.join(repoDir, name);
    const body = fs.existsSync(file) && fs.statSync(file).isFile() ? fs.readFileSync(file) : null;
    hash.update(`${name}\0${body ? body.length : 'absent'}\0`);
    if (body) hash.update(body);
  }
  return hash.digest('hex');
}

// 'missing' | 'old' | 'current' | 'unknown' (the data is there and cannot be compared)
export function dataState(siteDir, repoDir = path.resolve(siteDir, '../..'), modelData = undefined) {
  if (missingData(siteDir, modelData).length) return 'missing';
  const now = fingerprint(repoDir);
  if (now === null) return 'unknown';
  let made;
  try { made = JSON.parse(fs.readFileSync(path.join(siteDir, STAMP), 'utf8')).fingerprint; } catch { return 'old'; }
  return made === now ? 'current' : 'old';
}

export const OLD = `WARNING: the site may show OLD data: the wiki, the code or the generators changed since it was generated.\nRun from the repository root:  ${GENERATE}`;

// Returns the exit code. `generate` runs the generators and returns their exit code.
export function ensureData({ siteDir, repoDir = path.resolve(siteDir, '../..'), env = process.env, log = console.log, generate }) {
  const state = dataState(siteDir, repoDir, env.MODEL_DATA);
  if (state === 'current' || state === 'unknown') return 0;
  if (env.SITE_DATA === 'keep') {
    if (state === 'missing') { log(`SITE_DATA=keep, but the data is missing: ${missingData(siteDir, env.MODEL_DATA).join(', ')}`); return 1; }
    log(OLD);
    return 0;
  }
  log(`The site's data is ${state === 'missing' ? 'missing' : 'old'}: generating it now (about half a minute).`);
  const code = generate(repoDir);
  if (code !== 0) log(`\nThe data could not be generated (see above). Fix that, or build with the data you have:  SITE_DATA=keep npm run build`);
  return code;
}

const here = fileURLToPath(import.meta.url);
if (process.argv[1] && path.resolve(process.argv[1]) === here) {
  const siteDir = path.resolve(path.dirname(here), '..');
  const [command, value] = process.argv.slice(2);
  if (command === 'fingerprint') console.log(fingerprint(path.resolve(siteDir, '../..')) ?? '');
  else if (command === 'state') console.log(dataState(siteDir, undefined, process.env.MODEL_DATA));
  else if (command === 'stamp') fs.writeFileSync(path.join(siteDir, STAMP), JSON.stringify({ fingerprint: value || null }));
  else process.exit(ensureData({ siteDir, generate: (cwd) => spawnSync('bash', ['frontend/tools/build_data.sh'], { cwd, stdio: 'inherit' }).status ?? 1 }));
}
