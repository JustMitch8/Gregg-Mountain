/* Learner profile: per shape, two confidences (r = read, w = write) that decay on a forgetting curve.
   Stored in P.p[id][skill] = {s: confidence at time t, h: half-life in days, t, n}.  Current value = s * 2^(-age/h). */
(function(g){
const DAY=864e5,LOG_MAX=2000,clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const get=(P,id,k,now=Date.now())=>{const r=P.p&&P.p[id]&&P.p[id][k];return r?r.s*Math.pow(2,-Math.max(0,now-r.t)/DAY/r.h):null};
/* ev: {type:'see'|'trace'|'recall', ok, q:0..1 quality, hint:0..3, ms:time to start/answer, weight:0..1} */
function rec(P,id,k,ev,now=Date.now()){
  P.p=P.p||{};const e=P.p[id]||(P.p[id]={}),r=e[k]||{s:0,h:1,t:now,n:0},cur=get(P,id,k,now)||0,w=ev.weight==null?1:ev.weight;
  const fresh=r.s?cur/r.s:0; /* 1 = just practised, near 0 = long gap */
  let s=cur,h=r.h,type=ev.type,hint=ev.hint||0;if(type=='recall'&&hint>=3)type='trace';
  if(type=='see')s=Math.max(cur,Math.min(.2,cur+.05*w));
  else if(type=='trace')s=Math.max(cur,Math.min(.35,cur+.1*w*(1-cur)));
  else if(ev.ok){
    const speed=ev.ms==null?1:ev.ms<4000?1:ev.ms<10000?.8:.6, q=clamp(ev.q==null?1:ev.q,0,1)*[1,.6,.35][hint]*speed;
    const cap=1-.5/(1+h/3); let base; /* cramming alone cannot go much past 0.6 */
    base=cur+Math.max(0,r.s-cur)*q*w; /* succeeding after a gap shows the memory survived */
    s=Math.max(cur,Math.min(cap,base+.3*w*q*(1-base)));
    if(!hint)h=Math.min(180,h*(1+2*w*q*(1-fresh)));   /* spaced success slows forgetting */
  }else{s=cur*(1-.45*w);h=Math.max(.5,h*(1-.5*w))}
  e[k]={s:+s.toFixed(4),h:+h.toFixed(3),t:now,n:r.n+1};
  if(w==1){P.log=P.log||[];P.log.push([now,id,k,type,ev.ok?1:0,ev.q==null?null:+ev.q.toFixed(2),hint,ev.ms==null?null:Math.round(ev.ms)]);if(P.log.length>LOG_MAX)P.log.splice(0,P.log.length-LOG_MAX)}
}
/* one-off: give existing learners a starting profile from their Leitner boxes */
function migrate(P){if(P.p)return;P.p={};const IV=[0,1,3,7,16,35],S=[.15,.3,.45,.6,.72,.8];
  for(const id in P.i||{}){const{box,due}=P.i[id],t=due-(box?IV[box]*DAY:36e5),x={s:S[box],h:Math.max(1,IV[box]),t,n:0};P.p[id]={r:{...x},w:{...x}}}}
g.PF={get,rec,migrate};
})(typeof window!='undefined'?window:globalThis);
/* what daily review should ask: each seen shape's weaker skill, if it has faded below the target and was not just practised */
PF.due=(P,now=Date.now(),target=.7)=>Object.keys(P.p||{}).map(id=>{const v=k=>PF.get(P,id,k,now)||0,k=v('r')<v('w')?'r':'w',last=Math.max(...Object.values(P.p[id]).map(x=>x.t));
  return{id,k,p:v(k),age:now-last}}).filter(x=>x.p<target&&x.age>=36e5).sort((a,b)=>a.p-b.p);
