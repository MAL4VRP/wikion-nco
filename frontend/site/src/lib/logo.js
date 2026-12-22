// The mark: a "W" drawn as a graph inside a faint network (icon C), with the W's strokes and the lit node in the wiki's accent colour.
// One drawing for the header logo and the favicon (src/pages/favicon.svg.js). `small` is the favicon version: thicker strokes and no glow,
// so it holds at 16 px. `id` must be unique per page (it names the clip path).
const BG = '#0a1530', EDGE = '#7ea6ff', NODE = '#dbe9ff';
const W = [[10, 18], [21, 46], [32, 24], [43, 46], [54, 18]];
const FAINT = [[[10, 18], [32, 24]], [[54, 18], [32, 24]], [[21, 46], [43, 46]], [[10, 18], [21, 46]], [[54, 18], [43, 46]], [[10, 18], [22, 8]],
  [[54, 18], [44, 8]], [[21, 46], [12, 56]], [[43, 46], [54, 56]]];
const STRAY = [[22, 8], [44, 8], [12, 56], [54, 56]];

export function logoSvg({ accent, size = 32, small = false, id = 'wk-logo', title = '' }) {
  const line = ([a, b], extra) => `<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}"${extra ?? ''}/>`;
  const faint = FAINT.map((l) => line(l, ` stroke="${EDGE}" stroke-width="${small ? 1.8 : 1}" opacity="${small ? 0.55 : 0.45}"`)).join('');
  const stray = STRAY.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${small ? 2.6 : 1.8}" fill="${NODE}" opacity=".7"/>`).join('');
  const strokes = W.slice(0, 4).map((p, i) => line([p, W[i + 1]])).join('');
  const pts = [W[0], W[1], W[3], W[4]];
  const r = small ? 3.6 : 3.2;
  const halos = small ? '' : pts.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${(r * 2.6).toFixed(1)}" fill="${NODE}" opacity=".16"/>`).join('');
  const nodes = pts.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${r}"/>`).join('');
  const glow = small ? '' : `<circle cx="32" cy="24" r="10.4" fill="${accent}" opacity=".25"/>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="${size}" height="${size}"${title ? ` role="img" aria-label="${title}"` : ' aria-hidden="true"'}>` +
    `<defs><clipPath id="${id}"><rect width="64" height="64" rx="14"/></clipPath></defs><g clip-path="url(#${id})"><rect width="64" height="64" fill="${BG}"/>` +
    `${faint}${stray}<g stroke="${accent}" stroke-width="${small ? 3.2 : 2.4}" stroke-linecap="round" fill="none">${strokes}</g>${halos}<g fill="${NODE}">${nodes}</g>${glow}` +
    `<circle cx="32" cy="24" r="${small ? 5.2 : 4.2}" fill="${accent}"/></g></svg>`;
}
