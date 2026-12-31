/* The Mountain: 12 peaks (chapters) x 3 camps (units). Unlocked words live in P.m, so backups carry them. */
(()=>{P.m=P.m||{};P.mc=P.mc||{};
const get=f=>fetch('data/mountain/'+f).then(r=>{if(!r.ok)throw 0;return r.json()});
const esc=s=>s.replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const md=s=>esc(s);let U,n,back;
const css=document.createElement('style');css.textContent='.mt img{max-width:100%;background:#fff;border-radius:6px}.mt .w{margin:3px}.mt .w.ok{border-color:var(--ok)}#tr{position:fixed;inset:0;z-index:50;background:#fff;color:#111;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 8px env(safe-area-inset-bottom)}#tr .bx{position:relative;margin:auto;width:min(100%,600px);height:min(65vh,400px)}#tr img,#tr canvas{position:absolute;inset:0;width:100%;height:100%}#tr img{object-fit:contain;padding:12%;box-sizing:border-box;opacity:.28}#tr canvas{touch-action:none}#tr button{margin:8px 4px;padding:10px 16px}';document.head.append(css);
async function peaks(){const ix=await get('index.json').catch(()=>null);
 if(!ix){A.innerHTML='<h1>The Mountain</h1><p>Lessons are not built yet. Run the “Build dictionary” action, then reload.</p><button onclick="map()">Back</button>';return}
 const done=Object.keys(P.mc).length;let h=`<div class="mt"><button onclick="map()">Back</button><h1>${done==36?'Summit reached':'The Mountain'}</h1><p>${done} of 36 camps</p>`;
 for(let p=12;p>0;p--){h+=`<h3>${p==12?'▲ Summit · ':''}Peak ${p}</h3>`;for(let c=1;c<4;c++){const u=(p-1)*3+c;h+=`<button class="w ${P.mc[u]?'ok':''}" ${u==1||P.mc[u-1]?'':'disabled'} onclick="Mountain.camp(${u})">${P.mc[u]?'✓ ':''}Camp ${c} · Unit ${u}</button>`}}
 A.innerHTML=h+'</div>'}
async function camp(u){n=u;U=await get(`u${u}.json`);draw();scrollTo(0,0)}
function draw(){const all=Object.keys(U.words),got=all.filter(w=>P.m[w]).length;
 A.innerHTML=`<div class="mt"><button onclick="Mountain.peaks()">Peaks</button><h1>Unit ${n}</h1><p>${got} of ${all.length} words written</p>`+U.blocks.map(b=>b.t?`<p>${md(b.t)}</p>`:`<p><img loading="lazy" src="${b.img}" alt="${esc(b.alt)}"><br>${(b.w||[]).map(w=>`<button class="w ${P.m[w]?'ok':''}" data-w="${esc(w)}">✎ ${esc(U.words[w].word)}</button>`).join('')}</p>`).join('')+`<button class="p" ${got<all.length?'disabled':''} onclick="Mountain.finish()">Complete camp</button></div>`;
 A.querySelectorAll('[data-w]').forEach(e=>e.onclick=()=>trace(e.dataset.w,U.words[e.dataset.w],draw))}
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
 A.querySelectorAll('[data-a]').forEach(e=>e.onclick=()=>trace(e.dataset.a,P.m[e.dataset.a],window.almanac))};
map();})();
