import { esc, safeUrl } from './common.js';
/* Wiki graph: papers linked to their problems and solver roles. Shared by the home page and the graphs page.
   derived: an edge wherever a paper has that problem or role (from its facets).
   opt.libs: libraries and benchmarks (squares, dashed edges to the problems they provide environments for, drawn as a paper's problems are; with a domain chosen, a library that spans several domains keeps only the problems that have a page; the hover text lists them all).
   opt.listed: listed papers, with no page (hollow dots, an edge to their problems and roles; a click opens the source). */
export function wikiGraph(svg,papers,opt){
 opt=opt||{};const W=1000,H=opt.height||560,NS='http://www.w3.org/2000/svg',arr=v=>v==null?[]:Array.isArray(v)?v:[v];
 svg.setAttribute('viewBox',`0 0 ${W} ${H}`);
 const N=[],E=[],ix={},TIPS=opt.tips||{problems:{},roles:{}},document=opt.document,base=opt.base||'';
 const add=(id,label,kind)=>{if(!(id in ix)){ix[id]=N.length;N.push({id,label,kind,x:W/2+(Math.random()-.5)*160,y:H/2+(Math.random()-.5)*160,vx:0,vy:0,deg:0})}return ix[id]};
 // a problem's name and, when the wiki has a page for it, the link there
 const problemNode=(i,x,name)=>{const T=TIPS.problems[(TIPS.problem_tags||{})[x]||x];
  if(T){N[i].tip=T.title+' (page: '+T.path+')';N[i].href=base+'/'+T.path.replace(/\.md$/,'')+'/'}
  else N[i].tip=name?name+' ('+x+', no problem page yet)':'problem '+x+' (no problem page yet)'};
 papers.forEach(p=>{const a=add(p.key,p.key.split('_')[0],'paper');N[a].tip=p.title+(arr(p.facets.variants).length?' (VRP variants: '+arr(p.facets.variants).join(', ')+')':'');N[a].href=base+'/papers/'+p.key+'/';
  arr(p.facets.problems).filter(opt.keepProblem||(()=>true)).forEach(x=>{const b=add('p:'+x,x,'problem');problemNode(b,x);E.push([a,b])});
  arr(p.facets.solver?.role).forEach(x=>{const b=add('r:'+x,x,'role');N[b].tip='Solver role "'+x+'": '+((TIPS.roles||{})[x]||'see content/wiki/methods/neuro-solver-taxonomy.md');E.push([a,b])})});
 (opt.listed||[]).forEach(p=>{const a=add(p.key,p.key.split('_')[0],'listed');N[a].tip=p.title+' (listed: read against its source, no page yet'+(p.missing_blocks.length?'; block pages still missing: '+p.missing_blocks.join(', '):'')+')';N[a].href=safeUrl(p.source);N[a].external=true;N[a].ready=!p.missing_blocks.length;
  arr(p.facets.problems).filter(opt.keepProblem||(()=>true)).forEach(x=>{const b=add('p:'+x,x,'problem');problemNode(b,x);E.push([a,b])});
  arr(p.facets.solver?.role).forEach(x=>{const b=add('r:'+x,x,'role');N[b].tip='Solver role "'+x+'": '+((TIPS.roles||{})[x]||'see content/wiki/methods/neuro-solver-taxonomy.md');E.push([a,b])})});
 // a library's edges are dashed; it draws the problems it names, as a paper does; with a domain chosen, a library that spans several domains keeps only the problems that have a page, and its tooltip no longer lists the others
 (opt.libs||[]).forEach(b=>{const a=add(b.key,b.key.split('_')[0],'lib');N[a].listed=!!b.listed;N[a].tip=b.title+(b.listed?' (listed: read against its source, no page yet)':'');N[a].href=b.listed?safeUrl(b.source):base+'/benchmarks/'+b.key+'/';N[a].external=!!b.listed;
  b.problems.filter(x=>(opt.keepProblem||(()=>true))(x)&&(!opt.hasPage||opt.hasPage(x)||arr(b.domains).length<2)).forEach(x=>{const known='p:'+x in ix,c=add('p:'+x,x,'problem');if(!known)problemNode(c,x,(b.problem_names||{})[x]);E.push([a,c,true])})});
 E.forEach(([a,b])=>{N[a].deg++;N[b].deg++});
 const col={paper:'var(--g-paper)',problem:'var(--g-problem)',role:'var(--g-role)',lib:'var(--g-lib)',listed:'var(--c3)'};
 const L=E.map(e=>{const l=document.createElementNS(NS,'line');l.setAttribute('opacity','.45');if(e[2])l.setAttribute('stroke-dasharray','5 4');svg.appendChild(l);return l});
 const tipbox=document.createElement('div');tipbox.hidden=true;tipbox.style.cssText='position:fixed;max-width:280px;background:#0a0d16;color:#dfe6fa;border:1px solid #2a3558;border-radius:8px;padding:8px 10px;font-size:12.5px;line-height:1.45;pointer-events:none;z-index:9;box-shadow:0 6px 24px #0008';document.body.appendChild(tipbox);
 const tip=(n,e)=>{tipbox.textContent=n.tip||n.label;tipbox.hidden=false;tipbox.style.left=Math.min(e.clientX+14,innerWidth-300)+'px';tipbox.style.top=(e.clientY+14)+'px'};
 let energy=300,stopped=false;
 const hl=i=>{const nb=new Set([i]);E.forEach(([a,b])=>{if(a===i)nb.add(b);if(b===i)nb.add(a)});G.forEach((g,k)=>g.style.opacity=i<0||nb.has(k)?1:.15);L.forEach((l,k)=>l.style.opacity=i<0?.45:(E[k][0]===i||E[k][1]===i)?.8:.04)};
 const G=N.map((n,i)=>{const g=document.createElementNS(NS,'g');g.style.cursor=n.href&&opt.link?'pointer':'grab';
  const c=col[n.kind],r=n.kind==='paper'?8:n.kind==='listed'?5:5+Math.sqrt(n.deg)*1.6;
  const shape=n.kind==='lib'?`<rect x="-8" y="-8" width="16" height="16" style="color:${c};fill:${n.listed?'var(--card)':c};stroke:${c};stroke-width:2.5"${n.listed?' stroke-dasharray="4 2"':''}/>`
   :n.kind==='listed'?`<circle r="${r}" style="color:${c};fill:var(--card);stroke:${n.ready?'var(--c2)':c};stroke-width:${n.ready?3:1.5}"${n.ready?'':' stroke-dasharray="3 2"'}/>`
   :`<circle style="color:${c};fill:${c}" r="${r}"/>`;
  g.innerHTML=`${shape}<text y="-11" text-anchor="middle" font-size="11">${esc(n.label)}</text>`;svg.appendChild(g);
  g.onmouseenter=e=>{hl(i);tip(n,e)};g.onmousemove=e=>tip(n,e);g.onmouseleave=()=>{hl(-1);tipbox.hidden=true};
  let moved=false;g.onpointerdown=e=>{moved=false;n.fix=true;energy=200;g.setPointerCapture(e.pointerId);g.onpointermove=ev=>{moved=true;const r=svg.getBoundingClientRect();n.x=(ev.clientX-r.left)*W/r.width;n.y=(ev.clientY-r.top)*H/r.height;energy=200};g.onpointerup=()=>{n.fix=false;g.onpointermove=null;if(!moved&&opt.link&&n.href){if(n.external)window.open(n.href,'_blank','noopener');else location.href=n.href}}};
  return g});
 const step=()=>{if(stopped)return;for(let i=0;i<N.length;i++)for(let j=i+1;j<N.length;j++){const a=N[i],b=N[j];let dx=a.x-b.x,dy=a.y-b.y,d=Math.hypot(dx,dy)||1,f=2200/(d*d);dx/=d;dy/=d;a.vx+=dx*f;a.vy+=dy*f;b.vx-=dx*f;b.vy-=dy*f}
  E.forEach(([i,j])=>{const a=N[i],b=N[j],dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy)||1,f=(d-90)*.02;a.vx+=dx/d*f;a.vy+=dy/d*f;b.vx-=dx/d*f;b.vy-=dy/d*f});
  N.forEach(n=>{n.vx+=(W/2-n.x)*.004;n.vy+=(H/2-n.y)*.006;if(!n.fix){n.x+=n.vx;n.y+=n.vy}n.vx*=.82;n.vy*=.82;n.x=Math.max(30,Math.min(W-30,n.x));n.y=Math.max(20,Math.min(H-20,n.y))});
  E.forEach(([a,b],k)=>{L[k].setAttribute('x1',N[a].x);L[k].setAttribute('y1',N[a].y);L[k].setAttribute('x2',N[b].x);L[k].setAttribute('y2',N[b].y)});
  G.forEach((g,i)=>g.setAttribute('transform',`translate(${N[i].x},${N[i].y})`));
  if(energy-->0)requestAnimationFrame(step);else setTimeout(function w(){if(stopped)return;if(energy>0)step();else setTimeout(w,200)},200)};
 step();
 // so the graph can be drawn again: stops the animation and removes what this call added
 return {destroy(){stopped=true;tipbox.remove();svg.replaceChildren()}};
}
