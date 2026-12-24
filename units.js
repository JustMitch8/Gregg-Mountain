/* The units a learner is taught: the core Grascii units. Everything else stays in data/ but is never required.
   Ids are unchanged so saved progress carries over. Loaded after extras.js. */
const GRASCII={k:'K',g:'G',r:'R',l:'L',n:'N',m:'M',t:'T',d:'D',th:'TH 1',th2:'TH 2',p:'P',b:'B',f:'F',v:'V',ch:'CH',j:'J',ls:'S left',rs:'S right',sh:'SH',ng:'NG',nk:'NK',
  a:'A',e:'E',o:'O',oo:'U','diph-u':'EU','diph-ow':'AU','diph-oi':'OE','diph-i':'I','ent-end':'NT','ten-den':'TN','tem-dem':'TM','emt-emd':'MT','jent-pent':'PNT','def-tive':'DF',h:"' (h / -ing)",
  'ted-ded':'TD','men-mem':'MN',ld:'LD',ss:'SS',x:'X',xs:'XS'};
const SOUNDS={a:['cat','father','day'],e:['sit','bed','see'],o:['hot','law','no'],oo:['cup','book','food'],'diph-u':['unit','few'],'diph-ow':['owl','out'],'diph-oi':['oil','boy'],'diph-i':['isle','my'],h:['he (dot before the vowel)','sing (dot at the end)']};
const normUnit=u=>u=='ing'||u=='mark-dot'?'h':u.replace(/^(a|e|o|oo)-(dot|dash)$/,'$1');
const normList=l=>[...new Set((l||[]).map(normUnit))].filter(u=>!u.startsWith('mark-'));
function applyUnits(){
  if(I.ing){I.h=I.h||{...I.ing,id:'h'};OVR.h=OVR.h||OVR.ing;delete I.ing}
  for(const[id,x]of Object.entries(I)){
    if(x.kind=='word'){x.tk=normList(x.tk);if(x.needs)x.needs=normList(x.needs);continue}
    if(!GRASCII[id]){delete I[id];continue}
    x.name=GRASCII[id];
    const s=SOUNDS[id];if(s){x.snd=s.join(' · ');x.tip=(id=='h'?'One dot, two readings: ':'One shape, several sounds: ')+s.join(', ')+'. Context tells you which. '+(x.tip&&!x.tip.startsWith('One ')?x.tip:'')}
  }
  CAMPS.forEach(c=>c.L.forEach(l=>l.new=normList(l.new).filter(u=>I[u])));
  if(P.p&&P.p.ing){P.p.h=P.p.h||P.p.ing;delete P.p.ing;if(P.i.ing){P.i.h=P.i.h||P.i.ing;delete P.i.ing}save()}
}
applyUnits();map();
