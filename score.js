/* Handwriting scorer. strokes: arrays of [x,y] in the order written; target: points sampled along the model, in writing order.
   Returns {sc 0-100, fault: null|'dot'|'part'|'backwards'|'order'|'small'|'big'|'shape', dx, dy}. 60 or more passes. */
(function(g){
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const box=p=>{const x=p.map(q=>q[0]),y=p.map(q=>q[1]),a=Math.min(...x),b=Math.max(...x),c=Math.min(...y),d=Math.max(...y);return{cx:(a+b)/2,cy:(c+d)/2,size:Math.hypot(b-a,d-c)}};
const nearest=(a,b)=>a.reduce((s,p)=>{let m=1e9;for(const q of b){const d=dist(p,q);if(d<m)m=d}return s+m},0)/a.length;
/* n points evenly spaced along the ink; pen lifts add no length */
function resample(strokes,n=64){const seg=[];let L=0;for(const s of strokes)for(let i=1;i<s.length;i++){const l=dist(s[i-1],s[i]);if(l){seg.push([s[i-1],s[i],L,l]);L+=l}}
  if(!seg.length)return Array(n).fill(strokes[0][0]);const out=[];let j=0;
  for(let k=0;k<n;k++){const at=L*k/(n-1);while(j<seg.length-1&&seg[j][2]+seg[j][3]<at)j++;const[a,b,s,l]=seg[j],t=Math.min(1,(at-s)/l);out.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t])}return out}
/* mean distance between points matched in writing order (dynamic time warping, limited drift) */
function ordered(a,b,w=8){const n=a.length;let prev=Array(n+1).fill(null);prev[0]=[0,0];
  for(let i=1;i<=n;i++){const row=Array(n+1).fill(null);for(let j=Math.max(1,i-w);j<=Math.min(n,i+w);j++){let best=null;for(const c of[prev[j-1],prev[j],row[j-1]])if(c&&(!best||c[0]<best[0]))best=c;if(best)row[j]=[best[0]+dist(a[i-1],b[j-1]),best[1]+1]}prev=row}
  return prev[n][0]/prev[n][1]}
/* closed loops: the path returns to an earlier point after turning most of a circle */
function loops(path,tol){const p=resample(path,Math.max(8,Math.round(path.reduce((t,s)=>t+s.reduce((a,q,i)=>a+(i?dist(q,s[i-1]):0),0),0)/3)));
  let n=0,from=0;const h=i=>Math.atan2(p[i+1][1]-p[i][1],p[i+1][0]-p[i][0]);
  for(let i=6;i<p.length;i++)for(let j=i-5;j>=from;j--){if(dist(p[i],p[j])>tol)continue;
    let turn=0;for(let k=j+1;k<i;k++){let a=h(k)-h(k-1);a-=2*Math.PI*Math.round(a/(2*Math.PI));turn+=a}
    if(Math.abs(turn)>3.9){n++;from=i;break}}
  return n}
function score(strokes,target,dots=[]){
  strokes=strokes.filter(s=>s.length);let all=strokes.flat();
  if(target.length<3){ /* a dot: any small tap or short mark counts, wherever it lands */
    if(!all.length)return null;const b=box(all);return strokes.length==1&&b.size<=24?{sc:90,fault:null,dx:0,dy:0}:{sc:30,fault:'dot',dx:0,dy:0}}
  /* separate tiny marks are dots: judged by count and place, not as part of the outline */
  const isDot=s=>box(s).size<=14,marks=strokes.filter(isDot);
  if(box(target).size>=30){strokes=strokes.filter(s=>!isDot(s));all=strokes.flat()}
  if(all.length<5)return null;
  const u=[];for(const p of all)if(!u.length||dist(p,u[u.length-1])>3)u.push(p);
  const bt=box(target),bu=box(u),dx=bu.cx-bt.cx,dy=bu.cy-bt.cy,move=p=>[p[0]+dx,p[1]+dy],tt=target.map(move);
  /* dense copy of the ink, so fast strokes with few samples are not penalised */
  const ratio=bu.size/(bt.size||1);
  /* compare shape at the model's size; size itself is judged separately */
  const k=1/Math.max(.7,Math.min(1.45,ratio)),fit=p=>[bu.cx+(p[0]-bu.cx)*k,bu.cy+(p[1]-bu.cy)*k];
  strokes=strokes.map(s=>s.map(fit));const v=u.map(fit),ink=resample(strokes,Math.max(64,u.length));
  let sc=Math.round(100*Math.max(0,1-(nearest(tt,ink)+nearest(v,tt))/2/26)),fault=null;
  if(bt.size>=30){ /* too tiny to judge direction below this */
    const lifts=[[]];target.forEach((p,i)=>{if(i&&dist(p,target[i-1])>8)lifts.push([]);lifts[lifts.length-1].push(move(p))});
    const a=resample(strokes),b=resample(lifts),tol=Math.max(9,Math.min(24,.15*bt.size)),fwd=ordered(a,b);
    if(sc>=60&&fwd>tol){fault=ordered(a.slice().reverse(),b)<fwd*.6?'backwards':'order';sc=Math.min(sc,45)}}
  const len=ss=>ss.reduce((t,s)=>t+s.reduce((a,p,i)=>a+(i&&dist(p,s[i-1])<(ss==model?8:1e9)?dist(p,s[i-1]):0),0),0),model=[target];
  if(bt.size>=30&&len(strokes)<.65*len(model)){fault='part';sc=Math.min(sc,45)}
  if(bt.size>=30){
    const lifts=[[]];target.forEach((p,i)=>{if(i&&dist(p,target[i-1])>8)lifts.push([]);lifts[lifts.length-1].push(p)});
    if(loops(strokes,4)>loops(lifts,7)){fault='loop';sc=Math.min(sc,45)}
    const left=marks.map(m=>{const c=box(m);return[c.cx-dx,c.cy-dy]});
    for(const d of dots){const i=left.findIndex(c=>dist(c,d)<45);if(i<0){if(!fault)fault='nodot';sc=Math.min(sc,50)}else left.splice(i,1)}
    if(left.length){if(!fault)fault='extradot';sc=Math.min(sc,50)}}
  if(ratio<.7||ratio>1.45){fault=fault||(ratio<1?'small':'big');sc=Math.min(sc,45)}
  else sc=Math.max(0,sc-Math.round(Math.max(0,Math.abs(Math.log(ratio))-.2)*30));
  if(!fault&&sc<60)fault='shape';
  return{sc,fault,dx,dy}}
g.Scorer={score,resample};
})(typeof window!='undefined'?window:globalThis);
