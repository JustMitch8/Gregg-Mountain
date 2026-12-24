/* Almanac, backup/restore and writing grid. Loaded after the main script and shares its globals. */
/* ---------- grid ---------- */
const GR={on:false,size:3,...ld('gtgrid',{})};
/* cell size in the 600-wide shape frame, so the grid keeps the same proportion to the shapes on every screen */
const SIZES=[[15,'Very fine'],[22,'Fine'],[30,'Medium'],[45,'Large'],[60,'Very large']];
function paint(){const s=cv&&cv.parentElement;if(!s)return;if(!GR.on){s.style.backgroundImage='';return}
  const g=(SIZES[GR.size-1]||SIZES[2])[0]*s.clientWidth/600,base=s.clientHeight*190/320;
  s.style.backgroundImage='linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px)';
  s.style.backgroundSize=`${g}px ${g}px`;s.style.backgroundPosition=`${(s.clientWidth/2)%g}px ${base%g}px`}
function grid(){const s=cv.parentElement,c=document.createElement('div');c.className='gc';
  c.innerHTML=`<button aria-label="Grid lines" aria-pressed="${GR.on}">#</button><select aria-label="Grid size" ${GR.on?'':'hidden'}>${SIZES.map(([,t],i)=>`<option value="${i+1}" ${GR.size==i+1?'selected':''}>${i+1} · ${t}</option>`).join('')}</select>`;
  s.appendChild(c);const[b,l]=c.children;
  b.onclick=()=>{GR.on=!GR.on;l.hidden=!GR.on;b.setAttribute('aria-pressed',GR.on);sv('gtgrid',GR);paint()};
  l.onchange=()=>{GR.size=+l.value;sv('gtgrid',GR);paint()};paint()}
addEventListener('resize',()=>{if(cv&&document.body.contains(cv))paint()});
/* ---------- almanac ---------- */
const AL={kind:'all',sort:'weak',sel:new Set(),hidden:false};
const conf=(id,k)=>PF.get(P,id,k),weakness=id=>Math.min(conf(id,'r')||0,conf(id,'w')||0);
const seen=()=>Object.keys(P.p||{}).filter(id=>I[id]);
/* every shape in the app, in the order the course introduces them */
const catalog=()=>[...new Set([...CAMPS.flatMap(c=>c.L.flatMap(l=>l.new)),...Object.keys(I)])].filter(id=>I[id]);
const found=id=>!!(P.p&&P.p[id]),ofKind=id=>AL.kind=='all'||I[id].kind==AL.kind;
const shown_=()=>seen().filter(ofKind).sort((a,b)=>AL.sort=='weak'?weakness(a)-weakness(b):I[a].name.localeCompare(I[b].name));
function almanac(){const all=seen(),total=catalog().filter(ofKind),got=total.filter(found).length,
  ids=!AL.hidden?shown_():AL.sort=='az'?total.sort((a,b)=>I[a].name.localeCompare(I[b].name)):[...shown_(),...total.filter(id=>!found(id))],strong=all.filter(id=>ofKind(id)&&weakness(id)>=.7).length,n=AL.sel.size;
  const bar=(id,k,t)=>{const v=conf(id,k);return`<span class="ab sm"><span class="mut">${t}</span><span class="bar"><i style="width:${(v||0)*100}%;background:${gcol(1-(v||0))}"></i></span><span>${v==null?'–':Math.round(v*100)+'%'}</span></span>`};
  const tab=(key,v,t)=>`<button class="${AL[key]==v?'p':''}" onclick="AL.${key}='${v}';almanac()">${t}</button>`;
  A.innerHTML=`<div class="row"><button onclick="map()">← Map</button><h1>Almanac</h1></div>
  <p class="mut">${got} of ${total.length} discovered · ${total.length-got} to go · ${strong} strong (read and write 70%+)</p>
  <div class="bar"><i style="width:${total.length?got/total.length*100:0}%"></i></div>
  <p><button class="p" style="width:100%" onclick="keepGoing()">Continue learning →</button></p>
  <p><label class="sm"><input type="checkbox" ${AL.hidden?'checked':''} onchange="AL.hidden=this.checked;almanac()"> Show undiscovered</label></p>
  <div class="row">${tab('kind','all','All')}${tab('kind','sym','Units')}${tab('kind','word','Words')}<div class="sp"></div>${tab('sort','weak','Weakest')}${tab('sort','az','A–Z')}</div>
  <div class="row" style="margin:8px 0"><button onclick="AL.sel=new Set(shown_().sort((a,b)=>weakness(a)-weakness(b)).slice(0,10));almanac()">Select 10 weakest</button><button onclick="AL.sel.clear();almanac()" ${n?'':'disabled'}>Clear</button></div>
  ${ids.map(id=>!found(id)?`<button class="les" style="color:var(--mut)" ${D(I[id])=='M0 0'?'disabled':''} onclick="learn('${id}')"><svg viewBox="0 0 600 320" width="90" height="48"><path d="${D(I[id])=='M0 0'?'':D(I[id])}" fill="none" stroke="var(--mut)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg><b style="min-width:64px">${I[id].name}${I[id].form=='short'?' <span class="mut sm">brief</span>':''}</b><span class="sp mut sm">${D(I[id])=='M0 0'?'No shape yet':'Not discovered · tap to learn'}</span></button>`:`<button class="les ${AL.sel.has(id)?'on':''}" aria-pressed="${AL.sel.has(id)}" onclick="tog('${id}')"><svg viewBox="0 0 600 320" width="90" height="48"><path d="${D(I[id])}" fill="none" stroke="var(--fg)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg><b style="min-width:64px">${I[id].name}${I[id].form=='short'?' <span class="mut sm">brief</span>':''}</b><span class="sp">${bar(id,'r','Read')}${bar(id,'w','Write')}</span></button>`).join('')||'<p class="mut">Nothing here yet. Tap Continue learning to start.</p>'}
  <div class="foot row"><span class="sm">${n} selected</span><div class="sp"></div>${[['R','Read'],['W','Write'],['RW','Both']].map(([m,t])=>`<button class="p" onclick="test('${m}')" ${n?'':'disabled'}>${t}</button>`).join('')}</div>`}
function tog(id){const y=scrollY;AL.sel.has(id)?AL.sel.delete(id):AL.sel.add(id);almanac();scrollTo(0,y)}
/* trace it, write it from memory, then read it */
function learn(id){run(['L','W','R'].map(k=>({k,id})),null);se.al=true}
/* everything teachable, in course order first and textbook order after */
function planItems(){const course=CAMPS.flatMap(c=>c.L.flatMap(l=>l.new));
  return catalog().filter(id=>D(I[id])!='M0 0').map(id=>{const x=I[id],c=course.indexOf(id),b=x.intro;
    return{id,kind:x.kind,unit:x.unit||id,needs:x.needs||x.tk||[],order:c>=0&&x.kind=='sym'?c:1000+(b?b.unit*1000+(b.para||0):9e6)}})}
function keepGoing(){const q=Plan.queue(Plan.next(P,planItems()));if(!q.length)return almanac();run(q,null);se.al='go'}
function test(m){const q=[...AL.sel].flatMap(id=>[...m].map(k=>({k,id})));run(mix(q),null);se.al=true}
/* ---------- backup ---------- */
async function backup(){const name=`gregg-mountain-backup-${new Date().toISOString().slice(0,10)}.json`,
  f=new File([JSON.stringify({app:'gregg-mountain',v:1,progress:P,grid:GR})],name,{type:'application/json'});
  if(navigator.maxTouchPoints>1&&navigator.canShare&&navigator.canShare({files:[f]})){try{await navigator.share({files:[f]})}catch(e){}return}
  const a=document.createElement('a');a.href=URL.createObjectURL(f);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
function restore(){const i=document.createElement('input');i.type='file';i.accept='.json,application/json';
  i.onchange=async()=>{try{const b=JSON.parse(await i.files[0].text());
    if(b.app!='gregg-mountain'||!b.progress||!b.progress.i)throw 0;
    if(!confirm('Replace the progress on this device with this backup?'))return;
    sv('gt2',b.progress);if(b.grid)sv('gtgrid',b.grid);location.reload()}catch(e){alert('That is not a valid Gregg Mountain backup.')}};i.click()}
/* ---------- dictionary shapes: everything approved or retraced in Dictionary review ---------- */
const ALIAS={'th.1':'th','th.2':'th2','s.left':'ls','s.right':'rs','me:full':'me','day:full':'day','tea:full':'tea','need:full':'need','date:short':'date.s'};
/* shrink the few very long outlines that overflow the 600x320 frame */
function toFrame(d,dots=[]){const n=(d.match(/-?\d+(\.\d+)?/g)||[]).map(Number);let k=1;
  n.forEach((v,j)=>{const off=Math.abs(v-(j%2?170:300)),max=j%2?140:280;if(off*k>max)k=max/off});
  if(k==1)return{d,dots};const f=(v,c)=>+(c+(v-c)*k).toFixed(1);let j=0;
  return{d:d.replace(/-?\d+(\.\d+)?/g,v=>f(+v,j++%2?170:300)),dots:dots.map(([x,y,p])=>[f(x,300),f(y,170),p])}}
const getJSON=u=>fetch(u,{cache:'no-cache'}).then(r=>r.ok?r.json():{}).catch(()=>({}));
getJSON('data/export/app-shapes.json').then(dict=>{const found_={};
  for(const[key,s]of Object.entries(dict.shapes||{})){if(s.status!='reviewed'&&s.status!='corrected'||!s.d&&!(s.dots||[]).length)continue;
    const id=ALIAS[key]||key,t=toFrame(s.d,s.dots);const dd=t.d||(t.dots.length?'M300 170':'M0 0');found_[id]={d:dd,dots:t.dots,dv:''};
    if(!I[id])I[id]={id,name:s.kind=='word'?s.word:(s.label||key),tk:s.units||[],snd:s.ipa&&s.ipa.length?'/'+s.ipa.join(' ')+'/':'',tip:'',kind:s.kind=='word'?'word':'sym',form:s.form||'full',d:dd,dv:''};
    Object.assign(I[id],{unit:s.unit,needs:s.units,intro:s.intro})}
  /* -ing is a single dot at the end of a word; the dictionary has no trace for it yet */
  if(!found_.ing&&!OVR.ing){found_.ing={d:'M300 170',dots:[[300,170,0]],dv:''};I.ing={id:'ing',name:'-ing',tk:[],snd:'/ɪŋ/',tip:'',kind:'sym',form:'full',d:'M300 170',dv:'',unit:'ing',needs:[],intro:{unit:1,para:3}}}
  OVR={...BUILTIN,...found_};applyUnits();
  if(A.querySelector('h1')?.textContent=='Almanac')almanac()});
