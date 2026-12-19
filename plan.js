/* "Continue learning": decides what the next session holds. items: {id, kind:'sym'|'word', unit, needs:[unit ids], order} */
(function(g){
const SIZE=12,MAX_NEW=3,MAX_SHAKY=8,SHAKY=.45;
function next(P,items,now=Date.now()){
  const by=new Map(items.map(x=>[x.id,x])),seen=Object.keys(P.p||{}).filter(id=>by.has(id));
  const info=seen.map(id=>{const v=k=>PF.get(P,id,k,now)||0,k=v('r')<v('w')?'r':'w';const raw=k=>P.p[id][k]?P.p[id][k].s:0;return{id,k,p:v(k),learnt:Math.min(raw('r'),raw('w'))>=SHAKY,last:Math.max(...Object.values(P.p[id]).map(x=>x.t))}});
  /* explore less while a lot is still shaky (including after a long break) */
  const unstuck=info.filter(x=>!x.learnt).length,backlog=info.filter(x=>x.p<SHAKY).length,limit=Math.max(20,seen.length*.4);
  const room=backlog>limit?0:Math.max(0,Math.min(MAX_NEW,MAX_SHAKY-unstuck));
  const have=new Set(seen.map(id=>by.get(id).unit)),fresh=items.filter(x=>!P.p?.[x.id]).sort((a,b)=>a.order-b.order);
  const units=fresh.filter(x=>x.kind=='sym'),words=fresh.filter(x=>x.kind=='word'&&x.needs.length&&x.needs.every(u=>have.has(u)));
  /* one new unit at a time once there are words to practise it in */
  const add=[...units.slice(0,1),...words.slice(0,2),...units.slice(1,words.length?1:2)].slice(0,room);
  const due=new Set(PF.due(P,now).map(x=>x.id)),rank=x=>!x.learnt?0:due.has(x.id)?1:2;
  const review=info.sort((a,b)=>rank(a)-rank(b)||(rank(a)==0?a.last-b.last:a.p-b.p)).slice(0,SIZE-3*add.length);
  return{fresh:add.map(x=>x.id),review:review.map(x=>({id:x.id,k:x.k.toUpperCase()}))}}
/* interleave: each new shape is traced then written at once, read later, with revision in between */
function queue({fresh,review}){const q=[],r=[...review],read=[];
  for(const id of fresh){q.push({k:'L',id},{k:'W',id},...r.splice(0,2));if(read.length)q.push(read.shift());read.push({k:'R',id})}
  return[...q,...r.splice(0,2),...read,...r]}
g.Plan={next,queue,SIZE,SHAKY,MAX_NEW};
})(typeof window!='undefined'?window:globalThis);
