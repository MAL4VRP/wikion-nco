// "Papers" in the menu (and the Home card) opens the paper you looked at last, not always the same one. The last paper is kept in
// the browser (localStorage), so it survives a new visit; nothing is sent anywhere. Without a stored paper the link keeps its default.
const KEY = 'lastPaper';

export function mountLastPaper({ document, localStorage, base }) {
  const get = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  const put = (v) => { try { localStorage.setItem(KEY, v); } catch (e) { /* private window or blocked storage: keep the default */ } };
  const here = document.querySelector('meta[name="wikion-paper"]')?.getAttribute('content');
  if (here) put(here);
  const last = here || get();
  if (!last) return;
  document.querySelectorAll('a[data-paper-link]').forEach((a) => {
    const keys = (a.dataset.keys || '').split(',');
    if (keys.includes(last)) a.setAttribute('href', `${base}/papers/${last}/`);        // a stored key that no longer exists is ignored
  });
}
