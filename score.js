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
function score(strokes,target){
  strokes=strokes.filter(s=>s.length);const all=strokes.flat();
  if(target.length<3){ /* a dot: any small tap or short mark counts, wherever it lands */
    if(!all.length)return null;const b=box(all);return b.size<=30?{sc:90,fault:null,dx:0,dy:0}:{sc:30,fault:'dot',dx:0,dy:0}}
  if(all.length<5)return null;
  const u=[];for(const p of all)if(!u.length||dist(p,u[u.length-1])>3)u.push(p);
  const bt=box(target),bu=box(u),dx=bu.cx-bt.cx,dy=bu.cy-bt.cy,move=p=>[p[0]+dx,p[1]+dy],tt=target.map(move);
  /* dense copy of the ink, so fast strokes with few samples are not penalised */
  const ink=resample(strokes,Math.max(64,u.length));
  let sc=Math.round(100*Math.max(0,1-(nearest(tt,ink)+nearest(u,tt))/2/26)),fault=null;
  const ratio=bu.size/(bt.size||1);
  if(bt.size>=30){ /* too tiny to judge direction below this */
    const lifts=[[]];target.forEach((p,i)=>{if(i&&dist(p,target[i-1])>8)lifts.push([]);lifts[lifts.length-1].push(move(p))});
    const a=resample(strokes),b=resample(lifts),tol=Math.max(9,Math.min(24,.15*bt.size)),fwd=ordered(a,b);
    if(sc>=60&&fwd>tol){fault=ordered(a.slice().reverse(),b)<fwd*.6?'backwards':'order';sc=Math.min(sc,45)}}
  const len=ss=>ss.reduce((t,s)=>t+s.reduce((a,p,i)=>a+(i&&dist(p,s[i-1])<(ss==model?8:1e9)?dist(p,s[i-1]):0),0),0),model=[target];
  if(bt.size>=30&&len(strokes)<.65*len(model)){fault='part';sc=Math.min(sc,45)}
  if(!fault&&(ratio<.75||ratio>1.35))fault=ratio<1?'small':'big';
  if(fault=='small'||fault=='big'){if(bt.size>=30)sc=Math.min(sc,ratio<.65||ratio>1.55?45:sc)}
  if(!fault&&sc<60)fault='shape';
  return{sc,fault,dx,dy}}
g.Scorer={score,resample};
})(typeof window!='undefined'?window:globalThis);
