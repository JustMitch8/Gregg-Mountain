"""Run: python3 tests/test_plan.py  (needs playwright). Simulates a learner pressing only "Continue learning"."""
import subprocess,sys,time,os
from playwright.sync_api import sync_playwright
JS=r"""(skill=>{let seed=11;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const items=planItems(),by=new Map(items.map(x=>[x.id,x])),P={p:{}};let now=1e12,bad=[],n=0,cards=0,newCards=0,max=0,stall=0,worst=0;
const locked=items.filter(x=>x.kind=='word'&&(!x.needs.length||!x.needs.every(u=>items.some(y=>y.kind=='sym'&&y.unit==u)))).length;
while(n<1500&&Object.keys(P.p).length<items.length-locked){
  const plan=Plan.next(P,items,now),q=Plan.queue(plan);if(!q.length)break;
  const have=new Set(Object.keys(P.p).map(i=>by.get(i).unit));
  for(const id of plan.fresh){const x=by.get(id);if(x.kind=='word'&&!x.needs.every(u=>have.has(u)))bad.push('prereq '+id);if(P.p[id])bad.push('repeat '+id)}
  max=Math.max(max,plan.fresh.length);if(q.length>Plan.SIZE+2)bad.push('long session');
  stall=plan.fresh.length?0:stall+1;worst=Math.max(worst,stall);
  for(const c of q){cards++;if(plan.fresh.includes(c.id))newCards++;now+=20000;
    if(c.k=='L'){PF.rec(P,c.id,'r',{type:'see'},now);PF.rec(P,c.id,'w',{type:'trace'},now)}
    else PF.rec(P,c.id,c.k.toLowerCase(),{type:'recall',ok:rnd()<skill,q:.8},now)}
  n++;now+=n%3?6e5:8*36e5} /* three sittings a day */
const missing=[...new Set(items.filter(x=>x.kind=='word').flatMap(x=>x.needs).filter(u=>!items.some(y=>y.kind=='sym'&&y.unit==u)))];
return{missing,total:items.length,days:Math.ceil(n/3),found:Object.keys(P.p).length,locked,sessions:n,revisionShare:+(1-newCards/cards).toFixed(2),max,worst,bad:bad.slice(0,5)}})"""
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
srv=subprocess.Popen([sys.executable,'-m','http.server','8792'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);fail=0
try:
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page();err=[];g.on('pageerror',lambda e:err.append(str(e)))
        g.goto('http://localhost:8792/index.html');g.wait_for_timeout(1500)
        for skill in (.95,.75,.5):
            r=g.evaluate(JS,skill);print(skill,r)
            fail|=bool(r['bad']) or r['max']>3 or (skill>=.75 and r['found']+r['locked']<r['total'])
        g.click('text=Almanac');g.click('text=Continue learning')
        for i in range(2):g.evaluate("fin()");g.click('text=Continue learning')
        print('button ok',not err,err);fail|=bool(err);b.close()
finally: srv.kill()
print('FAILED' if fail else 'PASSED');sys.exit(int(fail))
