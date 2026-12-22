// The name lockup of the README (icon and "Wikion · NCO"), one file for dark pages and one for light ones, drawn from the same
// code as the site's header so the two cannot drift apart: tests/lockup.test.mjs fails if a committed file is stale.
//   node frontend/site/scripts/lockup.mjs      (from the repository root; writes assets/brand/)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { BRAND, titleSuffix } from '../src/lib/brand.js';
import { logoSvg } from '../src/lib/logo.js';

export const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..', 'assets', 'brand');
// `dark` is the file shown on a dark page (light text), `light` the one for a light page.
export const SCHEMES = { dark: { ink: '#eef3ff', accent: BRAND.accent }, light: { ink: '#0a1530', accent: BRAND.accentOnLight } };
export const fileName = (scheme) => `wikion-nco-${scheme}.svg`;

export function lockupSvg(scheme) {
  const { ink, accent } = SCHEMES[scheme];
  const mark = logoSvg({ accent: BRAND.accent, size: 96, id: `wk-lockup-${scheme}` }).replace('<svg ', '<svg x="0" y="0" ').replace(' aria-hidden="true"', '');
  // textLength fixes the width of each word, so the lockup keeps its shape whatever font the viewer has.
  const word = (x, length, fill, text) => `<text x="${x}" y="68" textLength="${length}" lengthAdjust="spacingAndGlyphs" fill="${fill}">${text}</text>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 96" width="520" height="96" role="img" aria-label="${titleSuffix}">${mark}` +
    `<g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="58" font-weight="700">` +
    `${word(120, 200, ink, BRAND.name)}${word(336, 16, ink, '·')}${word(368, 136, accent, BRAND.tag)}</g></svg>\n`;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  fs.mkdirSync(OUT, { recursive: true });
  for (const scheme of Object.keys(SCHEMES)) fs.writeFileSync(path.join(OUT, fileName(scheme)), lockupSvg(scheme));
}
