// The colour scheme menu of every page, and the header height.
// ?palette=cb in the URL lets a view be shared.
const PAL = [['default', 'Default (blue)'], ['warm', 'Warm'], ['cb', 'Colour-blind safe'], ['hc', 'High contrast']];
// The header wraps on narrow screens, so its height varies; publish it so sticky elements and scroll margins can follow it.
function trackHeaderHeight(document, window) {
  const h = document.querySelector('header.top');
  if (!h) return;
  const set = () => document.documentElement.style.setProperty('--header-h', h.getBoundingClientRect().height + 'px');
  set();
  if (window.ResizeObserver) new window.ResizeObserver(set).observe(h); else window.addEventListener('resize', set);
}

export function mountChrome({ document, location, localStorage, window = globalThis.window }) {
  if (window) trackHeaderHeight(document, window);
  const get = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const put = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* private window */ } };
  const qs = new URLSearchParams(location.search);
  let pal = qs.get('palette') || get('palette') || 'default';
  if (!PAL.some((p) => p[0] === pal)) pal = 'default';
  const applyPal = (v) => { if (v === 'default') document.documentElement.removeAttribute('data-palette'); else document.documentElement.setAttribute('data-palette', v); put('palette', v); };
  applyPal(pal);
  const right = document.getElementById('hright');
  if (!right) return;
  right.innerHTML = `<select class="pal" title="Colour scheme" aria-label="Colour scheme">${PAL.map(([v, t]) => `<option value="${v}" ${v === pal ? 'selected' : ''}>${t}</option>`).join('')}</select>`;
  right.querySelector('select').onchange = (e) => applyPal(e.target.value);
}
