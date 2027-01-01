/* The Mountain: 12 peaks (chapters) x 3 camps (units). Unlocked words live in P.m, so backups carry them. */
(()=>{P.m=P.m||{};P.mc=P.mc||{};
const get=f=>fetch('data/mountain/'+f).then(r=>{if(!r.ok)throw 0;return r.json()});
const esc=s=>s.replace(/[&<>"]/g,c=>'&#'+c.charCodeAt(0)+';');
const md=s=>esc(s);let U,n,back;
const css=document.createElement('style');css.textContent='.mt img{max-width:100%;background:#fff;border-radius:6px}.mt .w{margin:3px}.mt .w.ok{border-color:var(--ok)}.mt .w.right{border:2px solid var(--ok);animation:pop .4s}.mt .w.wrong{border:2px solid #c33;animation:shake .3s}@keyframes pop{50%{transform:scale(1.12)}}@keyframes shake{25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}#tr{position:fixed;inset:0;z-index:50;background:#fff;color:#111;display:flex;flex-direction:column;padding:env(safe-area-inset-top) 8px env(safe-area-inset-bottom)}#tr .bx{position:relative;margin:auto;width:min(100%,600px);height:min(65vh,400px)}#tr .bx img,#tr .bx canvas{position:absolute;inset:0;width:100%;height:100%}#tr .bx img{object-fit:contain;padding:12%;box-sizing:border-box;opacity:.28}#tr .bx canvas{touch-action:none}#tr button{margin:8px 4px;padding:10px 16px}';document.head.append(css);
/* Hand-made components per unit. "before" = the paragraph the component sits in front of. */
const SIGNS=[['k','K','can'],['g','G','go,good'],['r','R','are,our,hour'],['l','L','will,well'],['n','N','in,not'],['m','M','am,more'],['t','T','it,at'],['d','D','would'],['h','H (dot)','a,an'],['th','Th (left)','the'],['th2','Th (right)','there,their'],['a','Large circle','I'],['e','Small circle','he']].map(([id,l,w])=>({id,l,w:w.split(',')}));
const GW={"ray": 12267, "law": 8231, "day": 3219, "there": 15674, "go": 5891, "hear": 6290, "head": 6261, "hay": 6248, "here": 6383, "gay": 5753, "hill": 6454, "eke": "u1-eke", "egg": "u1-egg", "ache": "u1-ache", "key": "u1-key", "ear": 4252, "ill": "u1-ill", "air": "u1-air", "ail": "u1-ail", "array": "u1-array", "airy": "u1-airy", "alley": "u1-alley", "hack": "u1-hack", "hag": "u1-hag"};
const KEYS={"gregg005": "He can go there in an hour. I will not go. It would not go well in there. He will not go there will he? At the hour I am going. Good, I will go there. Will he not go? Are there more in there?", "sd004": "He lay there in the air. I cannot go. I will not go. Ray is ill. He cannot hear Lee.", "sd005": "I am aiming at him. I hit him in the knee. Eddy is aiming at me. He hit me in the head.", "gregg013": "A day here in the good air will aid her. I can not hear him well, can he hear me? The hat lay there an hour. Her gay air will not go well here. I am willing; Ema may go in an hour. Amy hid her hat in the tree. I can go there in a day. Ray will aid her at the hill. I am ill; I cannot go. Are there more going in the dray? I hear Eddy will aid me in Erie in May. Ella will not heat the tea. He can go there in an hour. He lay there an hour. A good aim will aid him, will it not? In an hour he will go. I will go in an hour. The tea tray lay there an hour."};
const SP={"aid": ["a", "d"], "aim": ["a", "m"], "aiming": ["a", "m", "ing"], "air": ["a", "r"], "amy": ["a", "m", "e"], "cannot": ["k", "n"], "dray": ["d", "r", "a"], "eddy": ["e", "d", "e"], "ella": ["e", "l", "a"], "ema": ["e", "m", "a"], "erie": ["e", "r", "e"], "going": ["g", "ing"], "hat": ["h", "a", "t"], "heat": ["h", "e", "t"], "her": ["h", "e", "r"], "hid": ["h", "e", "d"], "him": ["h", "e", "m"], "hit": ["h", "e", "t"], "ill": ["e", "l"], "knee": ["n", "e"], "lay": ["l", "a"], "lee": ["l", "e"], "may": ["m", "a"], "me": ["m", "e"], "tea": ["t", "e"], "tray": ["t", "r", "a"], "tree": ["t", "r", "e"], "willing": ["l", "ing"], "is": ["s"]};
const BRIEF=["can", "go", "good", "are", "our", "hour", "will", "well", "in", "not", "am", "more", "it", "at", "would", "a", "an", "the", "there", "their", "i", "he"];
const words=t=>[...new Set(t.toLowerCase().match(/[a-z]+/g))].map(w=>BRIEF.includes(w)?"word:"+(w=="i"?"I":w):GW[w]?"gw:"+w:"sp:"+w);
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
 {img:'gregg005',title:'Sentence drill',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('gregg005')},
 {img:'gregg008',title:'A and E groups',note:'Large circle for the a group, small circle for the e group.',items:rv('vow',['a','e']),quiz:['The short i of “din” belongs to which group?',['A group','E group'],'E group']},
 {at:'they are seldom used.',title:'Marking vowels',note:'',items:[],quiz:['How is the medium sound marked?',['A dot','A dash','Not marked'],'A dot']},
 {img:'gregg010',title:'Writing motion',note:'Copy both motions.',items:cp('gregg010'),quiz:['Right motion is…',['clockwise','counterclockwise'],'clockwise']},
 {img:'sd002',title:'New words: circle on a curve',note:'The circle goes inside the curve. Learn each word.',items:gw('eke egg ache key gay ear ill air ail ray array airy alley hack hag')},
 {img:'gregg011',title:'Movement drill',note:'Copy the drill.',items:cp('gregg011')},
 {at:'He cannot hear Lee.',title:'Sentences: circles and curves',note:'Write one sentence at a time. Tap a word for a clue.',items:[...cp('sd004')]},
 {img:'sd003',title:'Circle on a straight line',note:'Right motion. Copy a-d, d-a, a-m, m-a.',items:[...cp('sd003'),...gw('day')]},
 {img:'gregg012',title:'Movement drill',note:'Keep straight lines straight.',items:cp('gregg012')},
 {at:'He hit me in the head.',title:'Sentences: circles and straight lines',note:'Write one sentence at a time. Tap a word for a clue.',items:[...cp('sd005')]},
 {img:'gregg013',title:'Reading and dictation',note:'Write one sentence at a time. Tap a word for a clue.',items:cp('gregg013')}]};
const PLATE=f=>'https://greggshorthand.github.io/images/'+f+(f.startsWith('sd')?'.gif':'.gif');
const need=u=>[...new Set((LESSON[u]||[]).flatMap((c,i)=>[...c.items,...(c.words?SIGNS.flatMap(x=>x.w.map(w=>'word:'+w)):[]),...(c.quiz?['quiz:'+u+':'+c.title]:[])]))];
const sg=id=>SIGNS.find(x=>x.id==id);
const btn=(key,ok,label,off,lock)=>`<button class="w ${ok?'ok':''}" ${off?'disabled':''} ${lock?`data-lock="${lock}"`:''} data-k="${key}">${ok?'✓':off?'🔒':'✎'} ${label}</button>`;
function comp(c,i){let h=`<div class="tip"><h3>${c.title}</h3><p>${c.note}</p>`;
 for(const key of c.items){const[kind,v]=key.split(':'),ok=P.mc[key];
  h+=c.words?`<div>${btn(key,ok,sg(v).l)}${sg(v).w.map(w=>btn('word:'+w,P.mc['word:'+w],w,!ok,key)).join('')}</div>`:btn(key,ok,kind=='copy'?(KEYS[v]?'Write sentences':'Copy practice'):kind=='rev'?sg(v.split('@')[0]).l:v)}
 if(c.quiz){const q=c.quiz;h+=`<p>${q[0]} ${P.mc['quiz:'+n+':'+c.title]?'✓':''}</p>${q[1].map(o=>`<button class="w ${P.mc['quiz:'+n+':'+c.title]&&o==q[2]?'right':''}" data-q="${i}">${o}</button>`).join('')}`}
 return h+'</div>'}
function overlay(title,body){const d=document.createElement('div');d.id='tr';d.style.overflow='auto';d.innerHTML=`<h2>${title}</h2>${body}<p class="msg" style="text-align:center"></p><div class="bt" style="text-align:center"></div>`;document.body.append(d);return d}
function ink(c,strokes,locked){const r=c.getBoundingClientRect(),z=devicePixelRatio||1,x=c.getContext('2d');c.width=r.width*z;c.height=r.height*z;x.scale(z,z);x.lineWidth=3;x.lineCap=x.lineJoin='round';let cur;
 const pt=e=>{const b=c.getBoundingClientRect();return[e.clientX-b.left,e.clientY-b.top]};c.style.touchAction='none';
 c.onpointerdown=e=>{if(locked())return;c.setPointerCapture(e.pointerId);cur=[pt(e)];strokes.push(cur);x.fillRect(cur[0][0]-2,cur[0][1]-2,4,4)};
 c.onpointermove=e=>{if(!cur)return;const q=pt(e);x.beginPath();x.moveTo(...cur[cur.length-1]);x.lineTo(...q);x.stroke();cur.push(q)};
 c.onpointerup=c.onpointercancel=()=>cur=null}
function bar(d,list){const bt=d.querySelector('.bt');bt.innerHTML='';for(const[t,f]of list){const b=document.createElement('button');b.textContent=t;b.onclick=f;bt.append(b)}}
/* plates and sentences: controls stay at the top; keyed text goes one sentence at a time with word clues */
const mini=u=>`<figure style="display:inline-block;margin:0 4px;text-align:center"><svg viewBox="0 0 600 320" width="90" height="48"><g data-u="${u}"></g></svg><figcaption>${u=='h'?'h dot':u=='ing'?'-ing dot':u}</figcaption></figure>`;
function clue(box,w){const k=w.toLowerCase(),sign=SIGNS.find(x=>x.w.some(y=>y.toLowerCase()==k));
 if(GW[k]&&!sign){box.innerHTML=`<img src="data/mountain/img/${GW[k]}.png" alt="${k}" style="height:64px;background:#fff">`;return}
 const u=sign?[sign.id]:SP[k]||[];box.innerHTML=u.map(mini).join('');
 box.querySelectorAll('[data-u]').forEach(g=>{const it=I[g.dataset.u=='ing'?'h':g.dataset.u];if(it)drawGrad(g,D(it),{w:14,dots:DOTS(it)})})}
function copy(key,then,one){const f=key.split(':')[1],list=one?[one]:KEYS[f]?KEYS[f].match(/[^.?;]+[.?;]/g).map(x=>x.trim()):null,strokes=[];
 let i=0;while(list&&i<list.length-1&&P.mc[key+'#'+i])i++;
 const d=overlay(one?`Write “${one}”`:'Copy practice',(one?'':`<img src="${PLATE(f)}" ${list?'hidden':''} style="max-width:100%;max-height:25vh;flex:none;object-fit:contain;margin:auto">`)+`<div class="sen"></div><div class="cl" style="height:80px;flex:none;overflow:auto;text-align:center"></div><div style="position:relative;flex:1;min-height:160px;border:1px dashed #999"><canvas style="position:absolute;inset:0;width:100%;height:100%;touch-action:none"></canvas></div>`);
 d.insertBefore(d.querySelector('.bt'),d.children[1]);
 const c=d.querySelector('canvas'),cl=d.querySelector('.cl'),sen=d.querySelector('.sen'),plate=d.querySelector('img');
 const clear=()=>{strokes.length=0;c.getContext('2d').clearRect(0,0,9999,9999)};
 function show(){clear();cl.innerHTML='';if(!list)return;sen.innerHTML=(one?'':`<small>Sentence ${i+1} of ${list.length} ${P.mc[key+'#'+i]?'✓':''}</small><br>`)+list[i].split(' ').map(w=>`<button>${esc(w)}</button>`).join(' ');
  sen.querySelectorAll('button').forEach(b=>b.onclick=()=>clue(cl,b.textContent.replace(/\W/g,'')))}
 const close=()=>{d.remove();then()};
 const mark=ok=>{if(ok&&!strokes.length)return;const k=list&&!one?key+'#'+i:key;if(ok)P.mc[k]=Date.now();else delete P.mc[k];
  if(list&&!one){if(list.every((_,j)=>P.mc[key+'#'+j]))P.mc[key]=Date.now();save();if(i<list.length-1){i++;show();return}}save();d.remove();then(!!one)};
 bar(d,[['✕ Close',close],['Clear',clear],...(list&&!one?[['‹',()=>{if(i){i--;show()}}],['›',()=>{if(i<list.length-1){i++;show()}}],['Plate',()=>{plate.hidden=!plate.hidden}]]:[]),['Still learning',()=>mark(false)],['I got it right',()=>mark(true)]]);
 show();ink(c,strokes,()=>false)}
/* dataset words are pictures: rough score from how closely the ink and the picture cover each other, size ignored */
const norm=p=>{const X=p.map(q=>q[0]),Y=p.map(q=>q[1]),a=Math.min(...X),b=Math.max(...X),c=Math.min(...Y),e=Math.max(...Y),k=Math.max(b-a,e-c)||1;return p.map(q=>[(q[0]-(a+b)/2)/k,(q[1]-(c+e)/2)/k])};
const gap=(a,b)=>a.reduce((t,p)=>{let m=9;for(const q of b){const v=(p[0]-q[0])**2+(p[1]-q[1])**2;if(v<m)m=v}return t+Math.sqrt(m)},0)/a.length;
function pixels(im){const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(im,0,0);const a=x.getImageData(0,0,c.width,c.height).data,o=[];for(let i=0;i<a.length;i+=4)if(a[i]<170)o.push([i/4%c.width,i/4/c.width|0]);return o.filter((_,i)=>i%Math.ceil(o.length/500)==0)}
function gdrill(key,then){const w=key.split(':')[1],row=GW[w],strokes=[];let trace=true,done=false,d;
 const end=ok=>{if(ok){P.mc[key]=Date.now();P.m[w]={word:w,row,gw:1,t:Date.now()};save()}d.remove();then(true)};
 function view(){d&&d.remove();strokes.length=0;done=false;d=overlay(`${trace?'Trace':'Write'} “${w}”`,`<div class="bx"><img src="data/mountain/img/${row}.png" alt="" ${trace?'':'hidden'}><canvas></canvas></div>`);
  const im=d.querySelector('img');ink(d.querySelector('canvas'),strokes,()=>done);
  bar(d,[['Close',()=>{d.remove();then()}],['Clear',view],...(trace?[['Now freehand →',()=>{trace=false;view()}]]:[['Show shape',e=>{if(done)return;im.hidden=!im.hidden;e.target.textContent=im.hidden?'Show shape':'Hide shape'}],['Check',()=>{const p=[];for(const s of strokes)s.forEach((q,i)=>{const a=s[i-1]||q,m=Math.ceil(Math.hypot(q[0]-a[0],q[1]-a[1])/3)||1;for(let j=1;j<=m;j++)p.push([a[0]+(q[0]-a[0])*j/m,a[1]+(q[1]-a[1])*j/m])});
   const ref=pixels(im);if(p.length<5||!ref.length)return;const A1=norm(p),B=norm(ref),sc=Math.round(100*Math.max(0,1-(gap(A1,B)+gap(B,A1))/2/.12)),ok=sc>=60;done=true;im.hidden=false;
   d.querySelector('.msg').textContent=`${sc}% (rough score) · ${ok?'Looks right':'Not quite'}`;
   bar(d,[['Retry',view],[ok?'Still learning':'I got it right',()=>end(!ok)],[ok?'Next ✓':'Still learning →',()=>end(ok)]])}]])])}
 view()}
/* trace, then freehand, scored; the learner has the last word on the score */
function drill(key,then){if(key.startsWith('copy:'))return copy(key,then);if(key.startsWith('sp:'))return copy(key,then,key.slice(3));if(key.startsWith('gw:'))return gdrill(key,then);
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
   if(ok){P.mc[key]=Date.now();if(kind=='word')P.m[v]={word:v,u:s.id,t:Date.now()};save()}d.remove();then(true)};
  bar([['Close',()=>{d.remove();then()}],['Clear',again],...(trace?[['Now freehand →',()=>{trace=false;again()}]]:[['Show shape',e=>{const on=g.childElementCount>0;if(on)g.innerHTML='';else{peek=true;model()}e.target.textContent=on?'Show shape':'Hide shape'}],['Check',()=>{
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
 A.innerHTML=`<div class="mt"><button onclick="Mountain.peaks()">Peaks</button><h1>Unit ${n}</h1><p id="ct">${got} of ${all.length} done</p>`+U.blocks.map(b=>b.t?text(b.t):`<p><img loading="lazy" src="${b.img}" alt="${esc(b.alt)}"><br>${(L?[]:b.w||[]).map(w=>`<button class="w ${P.m[w]?'ok':''}" data-w="${esc(w)}">✎ ${esc(U.words[w].word)}</button>`).join('')}</p>`+after(b)).join('')+(L||[]).map((c,i)=>used.has(i)?'':comp(c,i)).join('')+`<button id="fin" class="p" ${got<all.length?'disabled':''} onclick="Mountain.finish()">Complete camp</button></div>`;
 A.querySelectorAll('[data-w]').forEach(e=>e.onclick=()=>trace(e.dataset.w,U.words[e.dataset.w],draw));
 A.querySelectorAll('[data-k]').forEach(e=>e.onclick=()=>open(e));
 A.querySelectorAll('[data-q]').forEach(e=>e.onclick=()=>{const c=L[e.dataset.q];e.parentNode.querySelectorAll('[data-q="'+e.dataset.q+'"]').forEach(o=>{o.classList.remove('right','wrong');if(o.textContent==c.quiz[2])o.classList.add('right')});if(e.textContent!=c.quiz[2])e.classList.add('wrong');P.mc['quiz:'+n+':'+c.title]=Date.now();save();refresh()})}
/* Next carries on through this card's exercises and stops at its end */
function open(b){drill(b.dataset.k,next=>{refresh();if(!next||b.dataset.k.startsWith('copy:'))return;const l=[...b.closest('.tip').querySelectorAll('[data-k]')],e=l.slice(l.indexOf(b)+1).find(x=>!x.disabled&&!x.dataset.k.startsWith('copy:'));if(e)open(e)})}
/* update marks without rebuilding the lesson, so the page never moves */
function refresh(){const all=LESSON[n]?need(n):Object.keys(U.words),got=all.filter(w=>LESSON[n]?P.mc[w]:P.m[w]).length;
 A.querySelectorAll('[data-k]').forEach(e=>{const ok=P.mc[e.dataset.k],off=e.dataset.lock&&!P.mc[e.dataset.lock];e.disabled=!!off;e.classList.toggle('ok',!!ok);e.textContent=e.textContent.replace(/^(✓|✎|🔒)/,ok?'✓':off?'🔒':'✎')});
 const ct=A.querySelector('#ct'),fin=A.querySelector('#fin');if(ct)ct.textContent=`${got} of ${all.length} done`;if(fin)fin.disabled=got<all.length}
window.Mountain={peaks,camp,finish(){P.mc[n]=Date.now();save();peaks()}};
const om=window.map;window.map=function(){om.apply(this,arguments);A.insertAdjacentHTML('afterbegin','<button class="les" onclick="Mountain.peaks()"><span class="sp">⛰ The Mountain<br><span class="mut sm">12 peaks, 36 camps: the Anniversary manual</span></span></button>')};
const oa=window.almanac;window.almanac=function(){oa.apply(this,arguments);const ids=Object.keys(P.m);if(!ids.length)return;
 A.insertAdjacentHTML('beforeend',`<div class="mt" id="mw"><h3>Words from the Mountain (${ids.length})</h3>${ids.map(w=>`<button class="w" data-a="${esc(w)}">${esc(P.m[w].word)}</button>`).join('')}</div>`);
 A.querySelectorAll('[data-a]').forEach(e=>e.onclick=()=>P.m[e.dataset.a].u||P.m[e.dataset.a].gw?drill((P.m[e.dataset.a].u?'word:':'gw:')+e.dataset.a,window.almanac):trace(e.dataset.a,P.m[e.dataset.a],window.almanac))};
map();})();
