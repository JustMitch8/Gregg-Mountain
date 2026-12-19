"""Run: python3 tests/test_scoring.py  (needs playwright). Scores synthetic handwriting against every shape the app loads."""
import subprocess,sys,time,os
from playwright.sync_api import sync_playwright
JS=r"""(()=>{let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const m=document.getElementById('meas'),sample=id=>{m.setAttribute('d',D(I[id]));const L=m.getTotalLength(),a=[];for(let k=0;k<=L;k+=4){const q=m.getPointAtLength(k);a.push([q.x,q.y])}return a};
const lifts=t=>{const o=[[]];t.forEach((p,i)=>{if(i&&Math.hypot(p[0]-t[i-1][0],p[1]-t[i-1][1])>8)o.push([]);o[o.length-1].push(p)});return o};
const map=(s,f)=>s.map(x=>x.map(f)),scale=(s,k)=>map(s,([x,y])=>[300+(x-300)*k,170+(y-170)*k]);
const wobble=(s,a)=>s.map(x=>{let ox=0,oy=0;return x.map(([px,py])=>{ox=ox*.7+(rnd()-.5)*a;oy=oy*.7+(rnd()-.5)*a;return[px+ox,py+oy]})});
const C={exact:s=>s,moved:s=>map(s,([x,y])=>[x+40,y-25]),wobbly:s=>wobble(s,6),smaller:s=>scale(s,.88),bigger:s=>scale(s,1.12),
 fast:s=>s.map(x=>x.filter((p,i)=>i%3==0||i==x.length-1)),lifted:s=>s.flatMap(x=>x.length>9?[x.slice(0,x.length>>1),x.slice(x.length>>1)]:[x]),
 backwards:s=>s.slice().reverse().map(x=>x.slice().reverse()),half:s=>{const f=s.flat();return[f.slice(0,f.length>>1)]},
 doubleSize:s=>scale(s,2),scribble:s=>{const f=s.flat();return[f.map(()=>[260+rnd()*80,140+rnd()*60])]}};
const good=['exact','moved','wobbly','smaller','bigger','fast','lifted'],out={};
const ids=Object.keys(I).filter(id=>{if(D(I[id])=='M0 0')return false;const t=sample(id);return t.length>=8});
for(const id of ids){const t=sample(id),xs=t.map(p=>p[0]),ys=t.map(p=>p[1]),size=Math.hypot(Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys));
 for(const[n,f]of Object.entries(C)){const r=Scorer.score(f(lifts(t)),t);if(!r)continue;const pass=r.sc>=60,right=pass==good.includes(n);
  const o=out[n]||(out[n]={n:0,right:0,n_big:0,right_big:0,bad:[]});o.n++;o.right+=right;if(size>=60){o.n_big++;o.right_big+=right}if(!right&&o.bad.length<6)o.bad.push(id)}}

const alike=[['n','m'],['t','d'],['k','g'],['r','l'],['p','b'],['f','v'],['a','e']].flatMap(([a,b])=>[[a,b],[b,a]]).filter(([a,b])=>I[a]&&I[b]).map(([a,b])=>[a+' as '+b,Scorer.score(lifts(sample(a)),sample(b)).sc]);
const H=36e5,now=Date.now(),P={p:{}},rec=(id,s,age)=>P.p[id]={r:{s,h:2,t:now-age*H,n:1},w:{s:s/2,h:2,t:now-age*H,n:1}};
rec('new',.9,0);rec('faded',.9,240);rec('weak',.3,2);rec('strong',1,2);P.p.strong.w.s=.95;
const due=PF.due(P,now).map(x=>x.id+':'+x.k);
return{shapes:ids.length,out,alike,due}})()"""
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8790'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page();g.goto('http://localhost:8790/index.html');g.wait_for_timeout(1500)
        r=g.evaluate(JS);b.close()
finally: srv.kill()
print('shapes',r['shapes'])
for n,o in r['out'].items():print(f"{n:11} all {o['right']}/{o['n']}  larger {o['right_big']}/{o['n_big']}  {o['bad']}")
# minimum share judged correctly, larger shapes
NEED=dict(exact=1,moved=1,wobbly=.95,smaller=.95,bigger=.95,fast=.95,lifted=.97,backwards=.97,half=.95,doubleSize=1,scribble=.97)
print('look-alikes',r['alike']);print('review queue',r['due'])
fail=[n for n,o in r['out'].items() if o['right_big']/max(1,o['n_big'])<NEED[n]]
if any(sc>=60 for _,sc in r['alike']): fail.append('look-alikes')
if r['due']!=['faded:w','weak:w']: fail.append('review queue')
print('FAILED: '+', '.join(fail) if fail else 'PASSED');sys.exit(bool(fail))
