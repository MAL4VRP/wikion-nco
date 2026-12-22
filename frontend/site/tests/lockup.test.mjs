// The README's name lockup (assets/brand/) is what scripts/lockup.mjs draws from the brand and logo code, and the README shows it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { OUT, SCHEMES, fileName, lockupSvg } from '../scripts/lockup.mjs';
import { BRAND, titleSuffix } from '../src/lib/brand.js';

const README = path.join(OUT, '..', '..', 'README.md');

for (const scheme of Object.keys(SCHEMES)) {
  test(`the committed ${scheme} lockup is current`, () => {
    assert.equal(fs.readFileSync(path.join(OUT, fileName(scheme)), 'utf8'), lockupSvg(scheme), 'run: node frontend/site/scripts/lockup.mjs');
  });
}

test('the lockup carries the name, the tag and the accent', () => {
  for (const [scheme, { accent }] of Object.entries(SCHEMES)) {
    const svg = lockupSvg(scheme);
    assert.ok(svg.includes(`aria-label="${titleSuffix}"`) && svg.includes(`>${BRAND.name}</text>`));
    assert.match(svg, new RegExp(`fill="${accent}">${BRAND.tag}</text>`));
  }
});

test('the README shows both lockups', () => {
  const text = fs.readFileSync(README, 'utf8');
  for (const scheme of Object.keys(SCHEMES)) assert.ok(text.includes(`assets/brand/${fileName(scheme)}`), scheme);
});
