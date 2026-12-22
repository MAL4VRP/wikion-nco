// Highlight the link of the section being read in the paper page's row of section links.
export function mountScrollSpy({ document, window }) {
  const getComputedStyle = window.getComputedStyle.bind(window);
  const links = [...document.querySelectorAll('#toc a[href^="#"]')], ids = links.map((a) => a.getAttribute('href').slice(1));
  const line = () => (parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--header-h')) || 64) + 36;
  let tick = false;
  const update = () => {
    tick = false;
    const vis = ids.map((id) => document.getElementById(id)).filter((e) => e && e.getClientRects().length);
    let cur = vis.length ? vis[0].id : null;
    vis.forEach((e) => { if (e.getBoundingClientRect().top <= line()) cur = e.id; });
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4 && vis.length) cur = vis[vis.length - 1].id;
    links.forEach((a) => a.classList.toggle('on', a.getAttribute('href') === '#' + cur));
  };
  const req = () => { if (!tick) { tick = true; window.requestAnimationFrame(update); } };
  window.addEventListener('scroll', req, { passive: true });
  window.addEventListener('resize', req);
  window.addEventListener('load', update);
  update();
}
