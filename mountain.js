/* The Mountain: 12 peaks (chapters) x 3 camps (units). Unlocked words live in P.m, so backups carry them. */
(()=>{P.m=P.m||{};P.mc=P.mc||{};
const get=f=>fetch('data/mountain/'+f).then(r=>{if(!r.ok)throw 0;return r.json()});
const esc=s=>s.replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const md=s=>esc(s);let U,n,back;
const css=document.createElement('style');css.textContent='.mt img{max-width:100%;background:#fff;border-radius:6px}.mt .w{margin:3px}.mt .w.ok{border-color:var(--ok)}#tr{position:fixed;inset:0;z-index:50;background:#fff;color:#111;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 8px env(safe-area-inset-bottom)}#tr .bx{position:relative;margin:auto;width:min(100%,600px);height:min(65vh,400px)}#tr img,#tr canvas{position:absolute;inset:0;width:100%;height:100%}#tr img{object-fit:contain;padding:12%;box-sizing:border-box;opacity:.28}#tr canvas{touch-action:none}#tr button{margin:8px 4px;padding:10px 16px}';document.head.append(css);
/* Hand-made components per unit. "before" = the paragraph the component sits in front of. */
const SIGNS=[['k','K','can'],['g','G','go,good'],['r','R','are,our,hour'],['l','L','will,well'],['n','N','in,not'],['m','M','am,more'],['t','T','it,at'],['d','D','would'],['h','H (dot)','a,an'],['th','Th (left)','the'],['th2','Th (right)','there,their'],['a','Large circle','I'],['e','Small circle','he']].map(([id,l,w])=>({id,l,w:w.split(',')}));
const LESSON={1:[{before:'3.',title:'Learn the signs',note:'Trace each sign, then write it freehand. Passing it unlocks its brief-form words.',ids:SIGNS.map(x=>x.id),words:1},
 {before:'Many frequently',title:'Practise direction and length',note:'From memory. All run left to right; t and d are struck upwards. Watch the length of each pair.',ids:['k','g','n','m','t','d'],rev:1,quiz:['Which word has the hard g (“gay”)?',['game','gem','magic'],'game']}]};
const need=u=>(LESSON[u]||[]).flatMap((c,i)=>[...c.ids.map(id=>c.rev?'rev:'+id:'sign:'+id),...(c.words?SIGNS.flatMap(x=>x.w.map(w=>'word:'+w)):[]),...(c.quiz?['quiz:'+u+':'+i]:[])]);
const sg=id=>SIGNS.find(x=>x.id==id);
function comp(c,i){let h=`<div class="tip"><h3>${c.title}</h3><p>${c.note}</p>`;
 for(const id of c.ids){const key=(c.rev?'rev:':'sign:')+id,ok=P.mc[key];h+=`<div><button class="w ${ok?'ok':''}" data-k="${key}">${ok?'✓':'✎'} ${sg(id).l}</button>${c.words?sg(id).w.map(w=>`<button class="w ${P.mc['word:'+w]?'ok':''}" ${ok?'':'disabled'} data-k="word:${w}">${P.mc['word:'+w]?'✓':ok?'✎':'🔒'} ${w}</button>`).join(''):''}</div>`}
 if(c.quiz)h+=`<p>${c.quiz[0]} ${P.mc['quiz:'+n+':'+i]?'✓':''}</p>${c.quiz[1].map(o=>`<button class="w" data-q="${i}">${o}</button>`).join('')}`;
 return h+'</div>'}
/* trace, then freehand, scored; the learner has the last word on the score */
function drill(key,then){const[kind,v]=key.split(':'),s=kind=='word'?SIGNS.find(x=>x.w.includes(v)):sg(v),it=I[s.id];
 let trace=kind=='sign',strokes=[],cur,res,peek=false;
 const d=document.createElement('div');d.id='tr';document.body.append(d);
 function view(){d.innerHTML=`<h2>${kind=='word'?'Write “'+v+'”':(trace?'Trace ':'Write ')+s.l}</h2><div class="bx"><svg viewBox="0 0 600 320" style="position:absolute;inset:0;width:100%;height:100%"><line x1="30" x2="570" y1="190" y2="190" stroke="#bbb" stroke-dasharray="4 6"/><g></g></svg><canvas></canvas></div><p class="msg" style="text-align:center">${trace?'Trace from the green dot.':'Write it from memory.'}</p><div class="bt" style="text-align:center"></div>`;
  const bx=d.querySelector('.bx');bx.style.height='auto';bx.style.aspectRatio='600/320';
  const g=d.querySelector('g'),c=d.querySelector('canvas'),r=c.getBoundingClientRect(),k=r.width/600,z=devicePixelRatio||1;
  c.width=r.width*z;c.height=r.height*z;const x=c.getContext('2d');x.scale(z*k,z*k);x.lineWidth=5;x.lineCap=x.lineJoin='round';
  const model=()=>{drawGrad(g,D(it),{w:5,dots:DOTS(it)});const m=document.getElementById('meas');m.setAttribute('d',D(it));const a=m.getPointAtLength(0);g.insertAdjacentHTML('beforeend',`<circle cx="${a.x}" cy="${a.y}" r="8" fill="#2a8a4a"/>`)};
  if(trace||peek)model();
  const pt=e=>{const b=c.getBoundingClientRect();return[(e.clientX-b.left)/k,(e.clientY-b.top)/k]};
  c.onpointerdown=e=>{if(res)return;c.setPointerCapture(e.pointerId);cur=[pt(e)];strokes.push(cur);x.fillRect(cur[0][0]-3,cur[0][1]-3,6,6)};
  c.onpointermove=e=>{if(!cur)return;const q=pt(e);x.beginPath();x.moveTo(...cur[cur.length-1]);x.lineTo(...q);x.stroke();cur.push(q)};
  c.onpointerup=c.onpointercancel=()=>cur=null;
  const bar=list=>{const bt=d.querySelector('.bt');bt.innerHTML='';for(const[t,f]of list){const b=document.createElement('button');b.textContent=t;b.onclick=f;bt.append(b)}};
  const again=()=>{strokes=[];res=null;view()};
  const done=ok=>{upd(s.id,ok,peek?1:0);note(s.id,'w',{type:'recall',ok,q:ok?Math.max(.5,(res.sc-40)/50):0,hint:peek?1:0});
   if(ok){P.mc[key]=Date.now();if(kind=='word')P.m[v]={word:v,u:s.id,t:Date.now()};save()}d.remove();then()};
  bar([['Close',()=>{d.remove();then()}],['Clear',again],...(trace?[['Now freehand →',()=>{trace=false;again()}]]:[['Show shape',()=>{peek=true;model()}],['Check',()=>{
   const m=document.getElementById('meas');m.setAttribute('d',D(it));const tp=[];for(let l=0,L=m.getTotalLength();l<=L;l+=4){const q=m.getPointAtLength(l);tp.push([q.x,q.y])}
   res=Scorer.score(strokes,tp,DOTS(it));if(!res)return;model();g.setAttribute('transform',`translate(${res.dx} ${res.dy})`);const ok=res.sc>=60;
   d.querySelector('.msg').textContent=`${res.sc}% · ${ok?'Looks right':'Not quite'}`;
   bar([['Retry',again],[ok?'Still learning':'I got it right',()=>done(!ok)],[ok?'Next ✓':'Still learning →',()=>done(ok)]])}]])])}
 view()}
async function peaks(){const ix=await get('index.json').catch(()=>null);
 if(!ix){A.innerHTML='<h1>The Mountain</h1><p>Lessons are not built yet. Run the “Build dictionary” action, then reload.</p><button onclick="map()">Back</button>';return}
 const done=Object.keys(P.mc).filter(k=>+k).length;let h=`<div class="mt"><button onclick="map()">Back</button><h1>${done==36?'Summit reached':'The Mountain'}</h1><p>${done} of 36 camps</p>`;
 for(let p=12;p>0;p--){h+=`<h3>${p==12?'▲ Summit · ':''}Peak ${p}</h3>`;for(let c=1;c<4;c++){const u=(p-1)*3+c;h+=`<button class="w ${P.mc[u]?'ok':''}" ${u==1||P.mc[u-1]?'':'disabled'} onclick="Mountain.camp(${u})">${P.mc[u]?'✓ ':''}Camp ${c} · Unit ${u}</button>`}}
 A.innerHTML=h+'</div>'}
async function camp(u){n=u;U=await get(`u${u}.json`);draw();scrollTo(0,0)}
function draw(){const L=LESSON[n],y=scrollY,all=L?need(n):Object.keys(U.words),got=all.filter(w=>L?P.mc[w]:P.m[w]).length,used=new Set();
 const at=t=>(L||[]).map((c,i)=>t.startsWith(c.before)?(used.add(i),comp(c,i)):'').join('');
 A.innerHTML=`<div class="mt"><button onclick="Mountain.peaks()">Peaks</button><h1>Unit ${n}</h1><p>${got} of ${all.length} done</p>`+U.blocks.map(b=>b.t?at(b.t)+`<p>${md(b.t)}</p>`:`<p><img loading="lazy" src="${b.img}" alt="${esc(b.alt)}"><br>${(L?[]:b.w||[]).map(w=>`<button class="w ${P.m[w]?'ok':''}" data-w="${esc(w)}">✎ ${esc(U.words[w].word)}</button>`).join('')}</p>`).join('')+(L||[]).map((c,i)=>used.has(i)?'':comp(c,i)).join('')+`<button class="p" ${got<all.length?'disabled':''} onclick="Mountain.finish()">Complete camp</button></div>`;
 A.querySelectorAll('[data-w]').forEach(e=>e.onclick=()=>trace(e.dataset.w,U.words[e.dataset.w],draw));
 A.querySelectorAll('[data-k]').forEach(e=>e.onclick=()=>drill(e.dataset.k,draw));
 A.querySelectorAll('[data-q]').forEach(e=>e.onclick=()=>{const i=e.dataset.q;if(e.textContent==L[i].quiz[2]){P.mc['quiz:'+n+':'+i]=Date.now();save();draw()}else e.disabled=true});scrollTo(0,y)}
function trace(id,x,then){const d=document.createElement('div');d.id='tr';d.innerHTML=`<h2>${esc(x.word)} <small>${esc(x.g)}</small></h2><div class="bx"><img src="data/mountain/img/${x.row}.png" alt=""><canvas></canvas></div><div style="text-align:center"><button>Close</button><button>Clear</button><button>Hide guide</button><button disabled>Done</button></div>`;document.body.append(d);
 const c=d.querySelector('canvas'),r=c.getBoundingClientRect(),k=devicePixelRatio||1;c.width=r.width*k;c.height=r.height*k;const g=c.getContext('2d');g.scale(k,k);g.lineWidth=3;g.lineCap=g.lineJoin='round';
 const[close,clear,hide,ok]=d.querySelectorAll('button'),img=d.querySelector('img');let last,ink=0;
 const pt=e=>{const b=c.getBoundingClientRect();return[e.clientX-b.left,e.clientY-b.top]};
 c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);last=pt(e)};
 c.onpointermove=e=>{if(!last)return;const q=pt(e);g.beginPath();g.moveTo(...last);g.lineTo(...q);g.stroke();ink+=Math.hypot(q[0]-last[0],q[1]-last[1]);last=q;ok.disabled=ink<15};
 c.onpointerup=c.onpointercancel=()=>last=null;
 clear.onclick=()=>{g.clearRect(0,0,r.width,r.height);ink=0;ok.disabled=true};
 hide.onclick=()=>{img.hidden=!img.hidden;hide.textContent=img.hidden?'Show guide':'Hide guide'};
 close.onclick=()=>d.remove();
 ok.onclick=()=>{P.m[id]={...x,t:Date.now(),n:(P.m[id]?.n||0)+1};save();d.remove();then()}}
window.Mountain={peaks,camp,finish(){P.mc[n]=Date.now();save();peaks()}};
const om=window.map;window.map=function(){om.apply(this,arguments);A.insertAdjacentHTML('afterbegin','<button class="les" onclick="Mountain.peaks()"><span class="sp">⛰ The Mountain<br><span class="mut sm">12 peaks, 36 camps: the Anniversary manual</span></span></button>')};
const oa=window.almanac;window.almanac=function(){oa.apply(this,arguments);const ids=Object.keys(P.m);if(!ids.length)return;
 A.insertAdjacentHTML('beforeend',`<div class="mt" id="mw"><h3>Words from the Mountain (${ids.length})</h3>${ids.map(w=>`<button class="w" data-a="${esc(w)}">${esc(P.m[w].word)}</button>`).join('')}</div>`);
 A.querySelectorAll('[data-a]').forEach(e=>e.onclick=()=>P.m[e.dataset.a].u?drill('word:'+e.dataset.a,window.almanac):trace(e.dataset.a,P.m[e.dataset.a],window.almanac))};
map();})();
