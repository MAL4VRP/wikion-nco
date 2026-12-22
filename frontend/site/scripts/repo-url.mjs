// The web address of the repository, for the site's "on GitHub" links. It comes from SITE_REPO or from git's remote, which may be written
// in several ways and may hold a user name, password or token: only the host and the path are kept, so nothing secret is published.
const HELP = 'Set SITE_REPO=https://github.com/<owner>/<repository> (the address the site\'s links should point to).';

export function repoUrl(remote) {
  let text = String(remote ?? '').trim();
  // git@github.com:owner/repo. The host needs a dot: "javascript:..." is not a remote, and an ssh alias has no web address.
  const short = !text.includes('://') && text.match(/^(?:[^/]*@)?([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+):(?!\/)(.+)$/);
  if (short) text = `https://${short[1]}/${short[2]}`;
  let url;
  try { url = new URL(text); } catch { url = null; }
  // The message never repeats what was given: it may be the secret.
  if (!url || !['http:', 'https:', 'ssh:', 'git:'].includes(url.protocol) || !url.hostname) throw new Error(`No usable repository address. ${HELP}`);
  const web = url.protocol === 'http:' || url.protocol === 'https:';
  const origin = web ? `${url.protocol}//${url.host}` : `https://${url.hostname}`;              // an ssh port is not a web port
  return origin + url.pathname.replace(/\/+$/, '').replace(/\.git$/, '');
}
