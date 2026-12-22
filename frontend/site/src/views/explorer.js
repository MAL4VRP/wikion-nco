// Explorer: filter the processed papers and benchmarks by what they give and by facet. Filters live in the URL (?Problem=tsp).
import { helpers } from './common.js';
export function mountExplorer(D, base, { document, location, history }) {
  const { P, arr, esc, safeUrl, tier, bdg, statusBadge, unchecked } = helpers(D, base);
  const chips = document.getElementById('chips'), count = document.getElementById('count'), rows = document.getElementById('rows');


// A benchmark page has no facets, code folder or result rows; it gives what its `contrib/` tags say, a paper page always a method.
const NO_COV={code_files:[],result_rows:0,repro:{reproduced:0,partial:0}};
// Listed papers and benchmarks have an entry and no page (nco/rules/wiki-structure.md 4.8, 4.9): tags and a source, and nothing else is claimed.
const LISTED=[...(D.listed||[]).map(l=>({...l,listed:true,cov:NO_COV})),...(D.listed_benchmarks||[]).map(b=>({...b,listed:true,bench:true,facets:{domains:b.domains,problems:b.problems},cov:NO_COV}))];
const PAGES=[...P,...(D.benchmarks||[]).map(b=>({...b,bench:true,facets:{domains:b.domains,problems:b.problems},cov:NO_COV}))];
const SHOWS=[['pages','pages only'],['all','pages and listed'],['listed','listed only']];
const sel=new URLSearchParams(location.search),show=()=>SHOWS.some(([k])=>k===sel.get('Show'))&&LISTED.length?sel.get('Show'):'pages';
const pool=()=>({pages:PAGES,all:[...PAGES,...LISTED],listed:LISTED})[show()].slice().sort((a,b)=>a.key<b.key?-1:a.key>b.key?1:0);
let ALL=pool();
const DIMS={Contribution:p=>p.bench?arr(p.contrib):p.listed?['method']:['method',...arr(p.facets.contrib)],Domain:p=>arr(p.facets.domains),Problem:p=>arr(p.facets.problems),Geometry:p=>arr(p.facets.geometry),Agents:p=>arr(p.facets.agents),Role:p=>arr(p.facets.solver?.role),Learner:p=>arr(p.facets.solver?.learner),Paradigm:p=>arr(p.facets.training?.paradigm),Inference:p=>arr(p.facets.inference),Trust:p=>p.listed?['listed']:[tier(p)[0],...(u=>u?[u==='outdated'?'check outdated':u==='cells'?(p.columns_check.state==='outdated'?'cells outdated':'cells not checked'):'never checked']:[])(unchecked(p))],Code:p=>p.bench||p.listed?[]:[p.cov.code_files.length?'has code':'no code']};
const on=(d,v)=>sel.getAll(d).includes(v);
const match=p=>Object.entries(DIMS).every(([d,f])=>{const w=sel.getAll(d);return !w.length||w.some(v=>f(p).includes(v))});
function toggle(d,v){const cur=sel.getAll(d),was=cur.includes(v);sel.delete(d);(was?cur.filter(x=>x!==v):[...cur,v]).forEach(x=>sel.append(d,x));history.replaceState(null,'','?'+sel);render()}
// which kinds of entries are listed: the wiki's pages (default), pages and listed ones, or only the listed ones; offered only when some are listed
const showRow=()=>{const n={pages:PAGES.length,all:PAGES.length+LISTED.length,listed:LISTED.length};
 return LISTED.length?`<div class="chips"><span class="lab">Show</span>`+SHOWS.map(([k,l])=>`<button class="chip ${show()===k?'on':''}" data-show="${k}">${l}<small>${n[k]}</small></button>`).join('')+'</div>':''};
const BASIC=['Contribution','Domain','Problem','Trust'];
// Only the facets are filters: the URL also carries ?palette and ?q.
const filterKeys=()=>[...sel.keys()].filter(k=>Object.hasOwn(DIMS,k));
let more=filterKeys().some(k=>!BASIC.includes(k)),allProb=false;
const matchExcept=(p,dim)=>Object.entries(DIMS).every(([d,f])=>{if(d===dim)return true;const w=sel.getAll(d);return !w.length||w.some(v=>f(p).includes(v))});
const chip=(d,v,n)=>`<button class="chip ${on(d,v)?'on':''}" data-d="${esc(d)}" data-v="${esc(v)}">${esc(v)}<small>${n}</small></button>`;
// a value from the URL that no paper has is not turned into a chip
const counts=(d,f)=>{const c={};ALL.filter(p=>matchExcept(p,d)).forEach(p=>f(p).forEach(v=>c[v]=(c[v]||0)+1));const known=new Set(ALL.flatMap(f));sel.getAll(d).forEach(v=>{if(known.has(v))c[v]=c[v]||0});return Object.entries(c).sort((a,b)=>b[1]-a[1])};
function problemRow(){const all=counts('Problem',DIMS.Problem),anyOther=filterKeys().some(k=>k!=='Problem');
 const keep=([v,n])=>allProb||anyOther||n>=2||on('Problem',v),shownP=all.filter(keep),rest=all.length-shownP.length;
 return `<div class="chips"><span class="lab">Problem</span>`+shownP.map(([v,n])=>chip('Problem',v,n)).join('')+(rest>0?`<button class="chip" id="moreprob">+${rest} more</button>`:allProb?`<button class="chip" id="moreprob">fewer</button>`:'')+'</div>'}
function render(){ALL=pool();const shown=ALL.filter(match);
 const hiddenActive=filterKeys().filter(k=>!BASIC.includes(k)).length;
 const dimRow=(d,f)=>`<div class="chips"><span class="lab">${d}</span>`+counts(d,f).map(([v,n])=>chip(d,v,n)).join('')+'</div>';
 chips.innerHTML=showRow()+Object.entries(DIMS).filter(([d])=>more||BASIC.includes(d)).map(([d,f])=>d==='Problem'?problemRow():dimRow(d,f)).join('')+`<button class="chip" id="moref" style="margin:2px 0 8px">${more?'Fewer filters':'More filters'+(hiddenActive?' ('+hiddenActive+' active)':'')}</button>`;
 chips.querySelectorAll('.chip[data-d]').forEach(b=>b.onclick=()=>toggle(b.dataset.d,b.dataset.v));
 chips.querySelectorAll('.chip[data-show]').forEach(b=>b.onclick=()=>{b.dataset.show==='pages'?sel.delete('Show'):sel.set('Show',b.dataset.show);history.replaceState(null,'','?'+sel);render()});
 document.getElementById('moref').onclick=()=>{more=!more;render()};
 {const mp=document.getElementById('moreprob');if(mp)mp.onclick=()=>{allProb=!allProb;render()}}
 count.textContent=`${shown.length} of ${ALL.length} papers`;
 rows.innerHTML=shown.map(p=>{const m=p.title.match(/^(.*) \((.*)\)$/),c=p.cov;
  const href=p.listed?esc(safeUrl(p.source)):`${base}/${p.bench?'benchmarks':'papers'}/${esc(p.key)}/`,ext=p.listed?' target="_blank" rel="noopener"':'';
  const trustCell=p.listed?'<span class="cell b-mut" title="Read against its source and checked by a second agent; it has no page, so no trust level, code or reproduction is recorded">listed, no page yet</span>':`${bdg(p)} ${statusBadge(p)}`;
  return `<tr><td><a class="t" href="${href}"${ext}>${esc(m?m[1]:p.title)}</a>${p.bench?' <span class="tag">benchmark</span>':''}<div class="k">${esc(m?m[2]:'')}</div></td>
  <td>${arr(p.facets.problems).map(x=>`<span class="tag">${esc(x)}</span>`).join('')}</td>
  <td>${esc(arr(p.facets.solver?.role).join(', '))}<div class="k">${esc(arr(p.facets.solver?.learner).join(', '))}</div></td>
  <td>${esc(arr(p.facets.training?.paradigm).join(', '))}</td><td>${trustCell}</td>
  <td>${c.result_rows?`<span class="cell ${c.repro.reproduced?'b-ok':'b-mut'}">${c.repro.reproduced} of ${c.result_rows}</span>${c.repro.partial?` <span class="k" style="color:var(--mut)" title="partial: not every column or not the whole test set">+${c.repro.partial} partial</span>`:''}`:'—'}</td></tr>`}).join('')||'<tr><td colspan=6>No paper matches all selected facets.</td></tr>'}
render();

  return { render, sel };
}
