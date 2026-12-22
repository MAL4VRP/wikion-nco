// Helpers shared by the Coverage and More views tabs. `base` is the site's base path.
// The one escaping function: text and quoted attributes alike. Every value that comes from the wiki, the generated data or the URL goes
// through it before it is written as HTML (tests/escaping.test.mjs taints every string of the data and fails on raw markup).
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
export const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ESC[c]);
// A link target taken from the data: only http(s) is kept, anything else (javascript:, data:, a relative path) is dropped.
export const safeUrl = (u) => (typeof u === 'string' && /^https?:\/\//i.test(u.trim()) ? u.trim() : '');

// What a page's status means (the wiki's rule, core/rules/okf-conventions.md). It is the state of the wiki's workflow, not a
// verification. The wiki records no reason, so none is given for a particular page.
export const STATUS = {
  draft: 'A required step of the wiki’s workflow is still outstanding, for example the code has not been compared with the paper. The wiki does not record which step.',
  stable: 'No required step of the wiki’s workflow is outstanding. This is not a check: see the verification level.',
  deprecated: 'Superseded; the page is kept.',
};

export function helpers(D, base) {
const P=D.papers,arr=v=>v==null?[]:Array.isArray(v)?v:[v];
const flags=p=>{const c=p.cov,w=(p.artifacts||{}).weights,f=[];if(p.status==='draft')f.push(['draft','Page is still a draft']);if(tier(p)[0]==='unverified')f.push(['unverified',cellsStale(p)?'The cells of its role and block tables have no current check':p.verified.length?'The last independent check is older than the current page':'No independent verification yet']);if(c.todo_verify)f.push([c.todo_verify+' TODO verify',c.todo_verify+' claim(s) marked TODO: verify against source']);if(c.code_files.length&&c.result_rows&&!c.repro_rows)f.push(['no reproduction','Our code exists but no result row has been reproduced']);if(w&&(w.status==='partial'||w.loads==='partial'||w.loads==='not-tried'))f.push(['weights not fully usable','Released weights: '+w.status+'; load into our code: '+w.loads]);return f};
const short=p=>p.key.split('_')[0]+' '+p.key.split('_')[2];
const plink=p=>`<a href="${base}/papers/${esc(p.key)}/">${esc(short(p))}</a>`;
// The trust tier is the one the wiki states (content/meta/papers.json): a check older than the page's current version does not count, so a page can
// have `verified` entries and still be unverified. Nothing here works the tier out; without one a paper counts as unverified.
const tier=p=>p.trust==='human-reviewed'?['human-reviewed','b-ok']:p.trust==='machine-confirmed'?['machine-confirmed','b-ok']:['unverified','b-no'];
// The check of the cells of the role and block tables (`columns_check`, from the registry). The tier already counts it (the lower of the
// page's and the cells'); this only says that it is the cells, not the page, that have no current check. null when the page itself is the reason.
const cellsStale=p=>{const c=p.columns_check;return c&&(c.state==='unchecked'||c.state==='outdated')&&p.page_trust&&p.page_trust!=='unverified'?c:null};
// the latest `verified` entry (for a human-reviewed page, the latest human one)
const lastCheck=p=>{const v=(p.verified||[]).filter(x=>p.trust!=='human-reviewed'||String(x.by).startsWith('human:'));return [...v].sort((a,b)=>Date.parse(a.at)-Date.parse(b.at)).pop()};
const checker=v=>esc(String(v.by).replace('#scientific-validator',' (validator)'));
// A timestamp of the wiki, in UTC and to the minute: two events of one day must not look simultaneous. A bare date stays a date.
const MONTHS=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const when=at=>{if(!at)return 'unknown date';const s=String(at),d=new Date(s);if(isNaN(d))return esc(s);const day=d.getUTCDate()+' '+MONTHS[d.getUTCMonth()]+' '+d.getUTCFullYear();
return s.includes('T')?day+', '+String(d.getUTCHours()).padStart(2,'0')+':'+String(d.getUTCMinutes()).padStart(2,'0')+' UTC':day};
// Why a page has its tier, in one or two sentences of HTML, from the wiki's own fields (the tier itself is the wiki's, see above).
const trustReason=p=>{const t=tier(p)[0],v=lastCheck(p),page='generated '+when(p.generated.at);
const cs=cellsStale(p),page0='the page changed since the last check'/* = PAGE_EDITED in nco/tools/columns.py (a test pins it) */,generic=cs&&(cs.reasons||[]).length===1&&cs.reasons[0]===page0,
cellsWhy=!cs?'':cs.state==='unchecked'?'its cells have no check yet':generic?'the page was edited after its cells were last checked, though no cell changed':`its cells changed after their last check${(cs.reasons||[]).length?': '+esc(cs.reasons.join('; ')):''}`,
why=cs&&t==='unverified'?`The page itself has a current check (${checker(v)}, ${when(v.at)}), but ${cellsWhy}, so it counts as unverified.`
:!v?'No independent check is recorded for this page.'
:t==='unverified'?`The last check, by ${checker(v)} on ${when(v.at)}, is older than the page's current version (${page}), so it no longer counts.`
:t==='machine-confirmed'&&p.page_trust==='human-reviewed'?`The page was confirmed by a person for its current version (${page}), but the check of its cells was not made by one, so it counts as machine-confirmed.`
:t==='human-reviewed'?`Confirmed by ${checker(v)} on ${when(v.at)}, for the page's current version (${page}).`
:`Checked by ${checker(v)} on ${when(v.at)}, for the page's current version (${page}). No person has confirmed this version.`;
return t==='unverified'&&p.status==='stable'?why+' Its status, “stable”, is the page’s workflow state, not a check.':why};
// Why an unverified page is unverified: 'never' (no check recorded) or 'outdated' (checks exist, all older than the page); else null.
// Both are the wiki's one level, "unverified"; the badge only says which of the two it is.
const unchecked=p=>tier(p)[0]!=='unverified'?null:cellsStale(p)?'cells':p.verified.length?'outdated':'never';
const bdg=p=>{const[t,c]=tier(p),u=unchecked(p);
const cls=u==='outdated'||u==='cells'?'b-old':c,label=u==='cells'?'↻ unverified · cells '+(cellsStale(p).state==='unchecked'?'not checked':'outdated'):u==='outdated'?'↻ unverified · check outdated':u==='never'?'! unverified · never checked':'✔ '+t;
return `<span class="bd"><span class="cell ${cls}">${label}</span><span class="tip"><b>${t}</b><div>${trustReason(p)}<br>page generated by ${esc(p.generated.by||'?')}<br>status: ${esc(p.status)}</div></span></span>`};
// For an outdated check: the page's file history on GitHub from the day of that check, so a reader can see what changed. GitHub filters by
// day only, so commits of that day made before the check are listed too. '' when it does not apply or cannot be linked.
const historySince=(p,repo,folder='papers')=>{if(unchecked(p)!=='outdated'||!safeUrl(repo))return '';const d=new Date(lastCheck(p).at);if(isNaN(d))return '';
return `<a class="since" href="${esc(safeUrl(repo))}/commits/main/content/wiki/${folder}/${esc(encodeURIComponent(p.key))}.md?since=${d.toISOString().slice(0,10)}" target="_blank" rel="noopener">page history since ${when(d.toISOString().slice(0,10))}</a>`};
// The status label, with its meaning in a hover card.
const statusBadge=p=>{const s=String(p.status||'not stated'),label=`<span class="pill">status: ${esc(s)}</span>`;
return Object.hasOwn(STATUS,s)?`<span class="bd">${label}<span class="tip"><b>${esc(s)}</b><div>${esc(STATUS[s])}</div></span></span>`:label};
// The authors' repository, when the wiki lists one with a web address (artifacts.official_code; "none" and anything else give null).
const officialCode=p=>{const url=safeUrl((p.artifacts||{}).official_code?.url);
return url?{url,name:url.replace(/^https?:\/\/(github\.com\/)?/,'').replace(/\/+$/,'')}:null};
  return { P, arr, esc, safeUrl, flags, short, plink, tier, bdg, lastCheck, checker, trustReason, unchecked, historySince, when, statusBadge, officialCode };
}
