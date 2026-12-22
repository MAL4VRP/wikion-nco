// Tab runner shared by Coverage and More views: buttons, the question line, the tab's HTML, then its `after` hook.
// The tab is kept in the URL hash (#Results) so a view can be linked to.
// `defer(fn)` runs fn once the page has loaded (the header grows when the menu's controls are added, so a scroll made earlier can land under it).
export function runTabs({ V, document, location, history, math, defer = (fn) => fn() }) {
  const $ = (id) => document.getElementById(id);
  const names = Object.keys(V);
  let cur = '';
  try { cur = decodeURIComponent((location.hash || '').slice(1)); } catch { /* not valid URL encoding (#100%): no tab was asked for */ }
  function show(n, keepHash = false) {
    cur = n;
    if (!keepHash) history.replaceState(null, '', '#' + encodeURIComponent(n));
    const sel = $('sel');
    sel.innerHTML = names.map((x) => `<button class="${x === n ? 'on' : ''}">${x}</button>`).join('');
    sel.querySelectorAll('button').forEach((b) => (b.onclick = () => show(b.textContent)));
    $('ask').textContent = V[n].ask;
    $('out').innerHTML = V[n].f();
    V[n].after && V[n].after();
    math && math($('out'));
  }
  // The hash is a tab name (#Results) or, for a link to a part of a tab, an element's id (#checks): in the second case open the first tab,
  // keep the hash, and scroll to that element once it exists (the tab's HTML is drawn by script, so the browser cannot do it).
  const wanted = cur, isTab = names.includes(wanted), isId = !isTab && wanted !== '';
  show(isTab ? wanted : names[0], isId);
  if (isId) defer(() => {
    const header = document.querySelector?.('header.top');
    if (header) document.documentElement.style.setProperty('--header-h', header.getBoundingClientRect().height + 'px');   // the real height, now
    $(wanted)?.scrollIntoView({ behavior: 'instant' });
  });
  return { show, names };
}
