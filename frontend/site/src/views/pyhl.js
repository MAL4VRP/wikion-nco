// Tiny Python highlighter (no library, works offline), one line at a time.
/* Tiny Python highlighter: no CDN, works offline. Per line, so multi-line strings are not tracked. */

 const KW=new Set('def class return self for in if else elif import from as not and or is None True False assert with lambda while super raise pass try except yield'.split(' '));
 const RE=/(#.*$)|("""[^"]*"""|'[^']*'|"[^"]*")|\b(\d+\.?\d*(?:e-?\d+)?)\b|\b([A-Za-z_]\w*)\b(\s*\()?/g;
 const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
 export function pyhl(line){let out='',i=0,m;RE.lastIndex=0;
  while((m=RE.exec(line))){out+=esc(line.slice(i,m.index));const t=m[0];
   if(m[1])out+=`<span class="tk-c">${esc(t)}</span>`;else if(m[2])out+=`<span class="tk-s">${esc(t)}</span>`;else if(m[3])out+=`<span class="tk-n">${esc(t)}</span>`;
   else if(KW.has(m[4]))out+=`<span class="tk-k">${esc(m[4])}</span>`+esc(m[5]||'');
   else if(m[5])out+=`<span class="tk-f">${esc(m[4])}</span>${esc(m[5])}`;else out+=esc(t);
   i=m.index+t.length}
  return out+esc(line.slice(i))}
