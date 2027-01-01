/* The Mountain: 12 peaks (chapters) x 3 camps (units). Unlocked words live in P.m, so backups carry them. */
(()=>{P.m=P.m||{};P.mc=P.mc||{};
const get=f=>fetch('data/mountain/'+f).then(r=>{if(!r.ok)throw 0;return r.json()});
const esc=s=>s.replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const md=s=>esc(s);let U,n,back;
const css=document.createElement('style');css.textContent='.mt img{max-width:100%;background:#fff;border-radius:6px}.mt .w{margin:3px}.mt .w.ok{border-color:var(--ok)}#tr{position:fixed;inset:0;z-index:50;background:#fff;color:#111;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 8px env(safe-area-inset-bottom)}#tr .bx{position:relative;margin:auto;width:min(100%,600px);height:min(65vh,400px)}#tr img,#tr canvas{position:absolute;inset:0;width:100%;height:100%}#tr img{object-fit:contain;padding:12%;box-sizing:border-box;opacity:.28}#tr canvas{touch-action:none}#tr button{margin:8px 4px;padding:10px 16px}';document.head.append(css);
/* Hand-made components per unit. "before" = the paragraph the component sits in front of. */
const SIGNS=[['k','K','can'],['g','G','go,good'],['r','R','are,our,hour'],['l','L','will,well'],['n','N','in,not'],['m','M','am,more'],['t','T','it,at'],['d','D','would'],['h','H (dot)','a,an'],['th','Th (left)','the'],['th2','Th (right)','there,their'],['a','Large circle','I'],['e','Small circle','he']].map(([id,l,w])=>({id,l,w:w.split(',')}));
const GW={"ray": 12267, "law": 8231, "day": 3219, "there": 15674, "go": 5891, "hear": 6290, "head": 6261, "hay": 6248};
const rv=(t,l)=>l.map(x=>'rev:'+x+'@'+t),wd=l=>l.split(' ').map(x=>'word:'+x),gw=l=>l.split(' ').map(x=>'gw:'+x),cp=f=>['copy:'+f];
/* at = the card follows these words in the text; img = the card follows that plate */
const LESSON={1:[
 {img:'gregg002',title:'Learn the signs',note:'Trace each sign, then write it freehand. Passing it unlocks its brief-form words.',items:SIGNS.map(x=>'sign:'+x.id),words:1},
 {at:'from the line of writing.',title:'Upward strokes: th, t, d',note:'These are struck upwards from the line.',items:rv('up',['th','th2','t','d'])},
 {at:'gem, magic.',title:'Hard g',note:'Write g (“gay”).',items:rv('gay',['g']),quiz:['Which word has this g?',['game','gem','magic'],'game']},
 {at:'placed over the vowel.',title:'Aspirate h',note:'A dot over the vowel.',items:[...rv('asp',['h']),...gw('hay')]},
 {at:'by a small circle.',title:'Dots and circles',note:'a/an is a dot; I is a large circle, he a small one.',items:wd('a an I he')},
 {img:'sd001',title:'The curves: k, g, r, l',note:'Deep at the end for k and g, at the beginning for r and l. k matches r in size, g matches l.',items:rv('curve',['k','g','r','l'])},
 {img:'sd014',title:'The straight lines: n, m, t, d',note:'Watch the lengths.',items:rv('line',['n','m','t','d'])},
 {img:'gregg003',title:'Phrasing',note:'Copy the joined phrases.',items:cp('gregg003')},
 {img:'gregg004',title:'Punctuation',note:'Copy each mark.',items:cp('gregg004')},
 {img:'gregg005',title:'Sentence drill',note:'Copy the sentences.',items:cp('gregg005')},
 {img:'gregg008',title:'A and E groups',note:'Large circle for the a group, small circle for the e group.',items:rv('vow',['a','e']),quiz:['The short i of “din” belongs to which group?',['A group','E group'],'E group']},
 {at:'they are seldom used.',title:'Marking vowels',note:'',items:[],quiz:['How is the medium sound marked?',['A dot','A dash','Not marked'],'A dot']},
 {img:'gregg010',title:'Writing motion',note:'Copy both motions.',items:cp('gregg010'),quiz:['Right motion is…',['clockwise','counterclockwise'],'clockwise']},
 {img:'sd002',title:'Circle on a curve',note:'The circle goes inside the curve. Copy a-k, a-g, r-a, l-a.',items:[...cp('sd002'),...gw('ray law')]},
 {img:'gregg011',title:'Movement drill',note:'Copy the drill.',items:cp('gregg011')},
 {at:'He cannot hear Lee.',title:'Sentences: circles and curves',note:'Write the sentences from the key, then practise single words.',items:[...cp('sd004'),...wd('he I will not there'),...gw('there go hear ray')]},
 {img:'sd003',title:'Circle on a straight line',note:'Right motion. Copy a-d, d-a, a-m, m-a.',items:[...cp('sd003'),...gw('day')]},
 {img:'gregg012',title:'Movement drill',note:'Keep straight lines straight.',items:cp('gregg012')},
 {at:'He hit me in the head.',title:'Sentences: circles and straight lines',note:'Write the sentences from the key, then practise single words.',items:[...cp('sd005'),...wd('I am in at the he'),...gw('head')]},
 {img:'gregg013',title:'Reading and dictation',note:'Read the plate, then write it out.',items:cp('gregg013')}]};
const PLATE=f=>'https://greggshorthand.github.io/images/'+f+(f.startsWith('sd')?'.gif':'.gif');
const need=u=>(LESSON[u]||[]).flatMap((c,i)=>[...c.items,...(c.words?SIGNS.flatMap(x=>x.w.map(w=>'word:'+w)):[]),...(c.quiz?['quiz:'+u+':'+c.title]:[])]);
const sg=id=>SIGNS.find(x=>x.id==id);
const btn=(key,ok,label,off)=>`<button class="w ${ok?'ok':''}" ${off?'disabled':''} data-k="${key}">${ok?'✓':off?'🔒':'✎'} ${label}</button>`;
function comp(c,i){let h=`<div class="tip"><h3>${c.title}</h3><p>${c.note}</p>`;
 for(const key of c.items){const[kind,v]=key.split(':'),ok=P.mc[key];
  h+=c.words?`<div>${btn(key,ok,sg(v).l)}${sg(v).w.map(w=>btn('word:'+w,P.mc['word:'+w],w,!ok)).join('')}</div>`:btn(key,ok,kind=='copy'?'Copy practice':kind=='rev'?sg(v.split('@')[0]).l:v)}
 if(c.quiz){const q=c.quiz;h+=`<p>${q[0]} ${P.mc['quiz:'+n+':'+c.title]?'✓':''}</p>${q[1].map(o=>`<button class="w" data-q="${i}">${o}</button>`).join('')}`}
 return h+'</div>'}
function overlay(title,body){const d=document.createElement('div');d.id='tr';d.style.overflow='auto';d.innerHTML=`<h2>${title}</h2>${body}<p class="msg" style="text-align:center"></p><div class="bt" style="text-align:center"></div>`;document.body.append(d);return d}
function ink(c,strokes,locked){const r=c.getBoundingClientRect(),z=devicePixelRatio||1,x=c.getContext('2d');c.width=r.width*z;c.height=r.height*z;x.scale(z,z);x.lineWidth=3;x.lineCap=x.lineJoin='round';let cur;
 const pt=e=>{const b=c.getBoundingClientRect();return[e.clientX-b.left,e.clientY-b.top]};c.style.touchAction='none';
 c.onpointerdown=e=>{if(locked())return;c.setPointerCapture(e.pointerId);cur=[pt(e)];strokes.push(cur);x.fillRect(cur[0][0]-2,cur[0][1]-2,4,4)};
 c.onpointermove=e=>{if(!cur)return;const q=pt(e);x.beginPath();x.moveTo(...cur[cur.length-1]);x.lineTo(...q);x.stroke();cur.push(q)};
 c.onpointerup=c.onpointercancel=()=>cur=null}
function bar(d,list){const bt=d.querySelector('.bt');bt.innerHTML='';for(const[t,f]of list){const b=document.createElement('button');b.textContent=t;b.onclick=f;bt.append(b)}}
/* plates have no single model: copy underneath and mark yourself */
function copy(key,then){const f=key.split(':')[1],d=overlay('Copy practice',`<img src="${PLATE(f)}" style="max-width:100%;max-height:35vh;object-fit:contain;margin:auto"><canvas style="width:100%;height:40vh;flex:none;border:1px dashed #999"></canvas>`),strokes=[];
 const c=d.querySelector('canvas');ink(c,strokes,()=>false);const end=ok=>{if(ok){P.mc[key]=Date.now();save()}d.remove();then()};
 bar(d,[['Close',()=>end(false)],['Clear',()=>{strokes.length=0;c.getContext('2d').clearRect(0,0,9999,9999)}],['Still learning',()=>end(false)],['I got it right',()=>{if(strokes.length)end(true)}]])}
/* dataset words are pictures: rough score from how closely the ink and the picture cover each other, size ignored */
const norm=p=>{const X=p.map(q=>q[0]),Y=p.map(q=>q[1]),a=Math.min(...X),b=Math.max(...X),c=Math.min(...Y),e=Math.max(...Y),k=Math.max(b-a,e-c)||1;return p.map(q=>[(q[0]-(a+b)/2)/k,(q[1]-(c+e)/2)/k])};
const gap=(a,b)=>a.reduce((t,p)=>{let m=9;for(const q of b){const v=(p[0]-q[0])**2+(p[1]-q[1])**2;if(v<m)m=v}return t+Math.sqrt(m)},0)/a.length;
function pixels(im){const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(im,0,0);const a=x.getImageData(0,0,c.width,c.height).data,o=[];for(let i=0;i<a.length;i+=4)if(a[i]<128)o.push([i/4%c.width,i/4/c.width|0]);return o.filter((_,i)=>i%Math.ceil(o.length/500)==0)}
function gdrill(key,then){const w=key.split(':')[1],row=GW[w],strokes=[];let trace=true,done=false,d;
 const end=ok=>{if(ok){P.mc[key]=Date.now();P.m[w]={word:w,row,gw:1,t:Date.now()};save()}d.remove();then()};
 function view(){d&&d.remove();strokes.length=0;done=false;d=overlay(`${trace?'Trace':'Write'} “${w}”`,`<div class="bx"><img src="data/mountain/img/${row}.png" alt="" ${trace?'':'hidden'}><canvas></canvas></div>`);
  const im=d.querySelector('img');ink(d.querySelector('canvas'),strokes,()=>done);
  bar(d,[['Close',()=>end(false)],['Clear',view],trace?['Now freehand →',()=>{trace=false;view()}]:['Check',()=>{const p=[];for(const s of strokes)s.forEach((q,i)=>{const a=s[i-1]||q,m=Math.ceil(Math.hypot(q[0]-a[0],q[1]-a[1])/3)||1;for(let j=1;j<=m;j++)p.push([a[0]+(q[0]-a[0])*j/m,a[1]+(q[1]-a[1])*j/m])});
   const ref=pixels(im);if(p.length<5||!ref.length)return;const A1=norm(p),B=norm(ref),sc=Math.round(100*Math.max(0,1-(gap(A1,B)+gap(B,A1))/2/.12)),ok=sc>=60;done=true;im.hidden=false;
   d.querySelector('.msg').textContent=`${sc}% (rough score) · ${ok?'Looks right':'Not quite'}`;
   bar(d,[['Retry',view],[ok?'Still learning':'I got it right',()=>end(!ok)],[ok?'Next ✓':'Still learning →',()=>end(ok)]])}]])}
 view()}
/* trace, then freehand, scored; the learner has the last word on the score */
function drill(key,then){if(key.startsWith('copy:'))return copy(key,then);if(key.startsWith('gw:'))return gdrill(key,then);
 const[kind,tag]=key.split(':'),v=tag.split('@')[0],s=kind=='word'?SIGNS.find(x=>x.w.includes(v)):sg(v),it=I[s.id];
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
 const card=i=>{used.add(i);return comp(L[i],i)},para=t=>`<p>${md(t)}</p>`;
 const text=t=>{let h='',p=0;(L||[]).map((c,i)=>[c.at?t.indexOf(c.at):-1,c,i]).filter(x=>x[0]>=0).sort((a,b)=>a[0]-b[0]).forEach(([at,c,i])=>{const e=at+c.at.length;if(e>p)h+=para(t.slice(p,e));p=e;h+=card(i)});return h+(t.slice(p).trim()?para(t.slice(p)):'')};
 const after=b=>(L||[]).map((c,i)=>c.img&&b.img.includes(c.img)?card(i):'').join('');
 A.innerHTML=`<div class="mt"><button onclick="Mountain.peaks()">Peaks</button><h1>Unit ${n}</h1><p>${got} of ${all.length} done</p>`+U.blocks.map(b=>b.t?text(b.t):`<p><img loading="lazy" src="${b.img}" alt="${esc(b.alt)}"><br>${(L?[]:b.w||[]).map(w=>`<button class="w ${P.m[w]?'ok':''}" data-w="${esc(w)}">✎ ${esc(U.words[w].word)}</button>`).join('')}</p>`+after(b)).join('')+(L||[]).map((c,i)=>used.has(i)?'':comp(c,i)).join('')+`<button class="p" ${got<all.length?'disabled':''} onclick="Mountain.finish()">Complete camp</button></div>`;
 A.querySelectorAll('[data-w]').forEach(e=>e.onclick=()=>trace(e.dataset.w,U.words[e.dataset.w],draw));
 A.querySelectorAll('[data-k]').forEach(e=>e.onclick=()=>drill(e.dataset.k,draw));
 A.querySelectorAll('[data-q]').forEach(e=>e.onclick=()=>{const i=e.dataset.q;if(e.textContent==L[i].quiz[2]){P.mc['quiz:'+n+':'+L[i].title]=Date.now();save();draw()}else e.disabled=true});scrollTo(0,y)}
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
 A.querySelectorAll('[data-a]').forEach(e=>e.onclick=()=>P.m[e.dataset.a].u||P.m[e.dataset.a].gw?drill((P.m[e.dataset.a].u?'word:':'gw:')+e.dataset.a,window.almanac):trace(e.dataset.a,P.m[e.dataset.a],window.almanac))};
map();})();
