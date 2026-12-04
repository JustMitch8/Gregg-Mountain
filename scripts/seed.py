"""Seed units from the Anniversary alphabet chart.
Writes data/units.meta.jsonl (authored metadata) and appends seed trace events to data/events.jsonl (idempotent)."""
import sys,os,json,hashlib,datetime,numpy as np,scipy.ndimage as nd
from PIL import Image
from skimage.morphology import skeletonize
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import _wordlib as W
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));IMG=f'{ROOT}/data/sources/alphabet-chart.gif'
G=np.array(Image.open(IMG).convert('L')).astype(float);SHA=hashlib.sha256(open(IMG,'rb').read()).hexdigest()
U=4;F=(155,182);D=(238,286);K8=np.ones((3,3),int)
R=lambda x0,x1,y0,y1:(x0,y0,x1,y1)
# (id, label, kind, ipa, parts, compositional, (intro unit, para), [(vid, context, bbox, start_rule)])
UN=[
('k','k','stroke',['k'],[],False,(1,2),[('k',None,R(39,69,*F),'L')]),
('g','g','stroke',['g'],[],False,(1,2),[('g',None,R(82,139,*F),'L')]),
('r','r','stroke',['r'],[],False,(1,2),[('r',None,R(153,182,*F),'L')]),
('l','l','stroke',['l'],[],False,(1,2),[('l',None,R(197,250,*F),'L')]),
('n','n','stroke',['n'],[],False,(1,2),[('n',None,R(267,281,*F),'L')]),
('m','m','stroke',['m'],[],False,(1,2),[('m',None,R(300,346,*F),'L')]),
('t','t','stroke',['t'],[],False,(1,2),[('t',None,R(372,390,*F),'L')]),
('d','d','stroke',['d'],[],False,(1,2),[('d',None,R(409,447,*F),'L')]),
('th','th','stroke',['θ','ð'],[],False,(2,None),[('th.1','unverified:left-or-right-motion',R(459,477,*F),'L'),('th.2','unverified:left-or-right-motion',R(511,527,*F),'L')]),
('p','p','stroke',['p'],[],False,(4,34),[('p',None,R(64,86,*D),'T')]),
('b','b','stroke',['b'],[],False,(4,34),[('b',None,R(115,154,*D),'T')]),
('f','f','stroke',['f'],[],False,(4,34),[('f',None,R(173,197,*D),'T')]),
('v','v','stroke',['v'],[],False,(4,34),[('v',None,R(218,255,*D),'T')]),
('ch','ch','stroke',['tʃ'],[],False,(4,34),[('ch',None,R(295,315,*D),'T')]),
('j','j','stroke',['dʒ'],[],False,(4,34),[('j',None,R(354,384,*D),'T')]),
('s','s','stroke',['s','z'],[],False,(4,34),[('s.left','rule:s-left (Unit 5 para 49)',R(425,437,*D),'T'),('s.right','rule:s-right (Unit 5 para 49)',R(470,481,*D),'T')]),
('sh','sh','stroke',['ʃ'],[],False,(4,34),[('sh',None,R(516,529,*D),'T')]),
('h','h','mark',['h'],[],False,(1,2),[('h',None,R(208,217,330,339),'L')]),
('ng','ng','stroke',['ŋ'],[],False,(12,105),[('ng',None,R(291,311,327,341),'L')]),
('nk','nk','stroke',['ŋk'],[],False,(12,105),[('nk',None,R(359,393,327,347),'L')]),
('a','a (cat)','circle',['æ'],[],False,(1,2),[('a',None,R(151,172,375,392),'L')]),
('e','i (sit)','circle',['ɪ'],[],False,(1,2),[('e',None,R(261,271,381,390),'L')]),
('o','o (hot)','hook',['ɒ','ɑ'],[],False,(7,65),[('o',None,R(380,394,378,389),'L')]),
('oo','u (cup)','hook',['ʌ'],[],False,(10,91),[('oo',None,R(492,505,378,388),'L')]),
('mark-dot','dot mark','mark',[],[],False,(1,None),[('mark-dot',None,R(155,168,425,431),'L')]),
('mark-dash','dash mark','mark',[],[],False,(1,None),[('mark-dash',None,R(155,170,459,471),'L')]),
('a-dot','ah (father)','vowel',['ɑ'],['a','mark-dot'],True,(1,None),[('a-dot',None,R(151,172,407,430),'L')]),
('a-dash','ay (day)','vowel',['eɪ'],['a','mark-dash'],True,(1,None),[('a-dash',None,R(151,172,439,470),'L')]),
('e-dot','e (bed)','vowel',['ɛ'],['e','mark-dot'],True,(1,None),[('e-dot',None,R(259,269,412,429),'L')]),
('e-dash','ee (see)','vowel',['i'],['e','mark-dash'],True,(1,None),[('e-dash',None,R(257,269,445,468),'L')]),
('o-dot','aw (law)','vowel',['ɔ'],['o','mark-dot'],True,(7,None),[('o-dot',None,R(379,392,410,427),'L')]),
('o-dash','oh (go)','vowel',['oʊ'],['o','mark-dash'],True,(7,None),[('o-dash',None,R(373,388,442,464),'L')]),
('oo-dot','oo (book)','vowel',['ʊ'],['oo','mark-dot'],True,(10,None),[('oo-dot',None,R(490,503,409,427),'L')]),
('oo-dash','oo (food)','vowel',['u'],['oo','mark-dash'],True,(10,None),[('oo-dash',None,R(487,501,441,465),'L')]),
('diph-u','u (unit)','diphthong',['ju'],['e-dash','oo-dash'],None,(13,112),[('diph-u',None,R(238,256,553,569),'L')]),
('diph-ow','ow (owl)','diphthong',['aʊ'],['a-dot','oo-dash'],None,(13,112),[('diph-ow',None,R(231,255,582,603),'L')]),
('diph-oi','oi (oil)','diphthong',['ɔɪ'],['o-dot','e-dash'],None,(13,112),[('diph-oi',None,R(508,523,550,566),'L')]),
('diph-i','i (isle)','diphthong',['aɪ'],['a-dot','e-dash'],None,(13,112),[('diph-i',None,R(504,523,582,599),'L')]),
('ten-den','ten, den','blend',['tɛn','dɛn'],['t','n'],False,(19,153),[('ten-den',None,R(134,164,750,772),'L')]),
('tem-dem','tem, dem','blend',['tɛm','dɛm'],['t','m'],False,(19,153),[('tem-dem',None,R(136,191,782,819),'L')]),
('ent-end','ent, end','blend',['ɛnt','ɛnd'],['n','t'],False,(16,133),[('ent-end',None,R(300,332,746,770),'L')]),
('emt-emd','emt, emd','blend',['ɛmt','ɛmd'],['m','t'],False,(16,133),[('emt-emd',None,R(306,353,782,817),'L')]),
('def-tive','def, v, tive','blend',['dɛf','dɪv','tɪv'],['d','f'],False,(17,140),[('def-tive',None,R(502,547,740,772),'L')]),
('jent-pent','jent, pent','blend',['dʒɛnt','pɛnt'],['j','n','t'],False,(17,140),[('jent-pent',None,R(503,542,789,820),'L')]),
]
def tidy(strokes,absorb):
    """Join line fragments split by print gaps; drop dot fragments sitting on a stroke end."""
    lines=[s for s in strokes if not s['dot']];dots=[s for s in strokes if s['dot']];hp=lambda a,b:float(np.hypot(a[0]-b[0],a[1]-b[1]))
    done=False
    while not done and len(lines)>1:
        done=True
        for i in range(len(lines)):
            for j in range(len(lines)):
                if i!=j and hp(lines[i]['pts'][-1],lines[j]['pts'][0])<(10 if absorb else 4.5):
                    lines[i]['pts']=lines[i]['pts']+lines[j]['pts'];lines.pop(j);done=False;break
            if not done:break
    keep=[d for d in dots if not (absorb and lines and any(hp(d['pts'][0],q)<5 for s in lines for q in (s['pts'][0],s['pts'][-1])))]
    return sorted(lines,key=lambda s:s['pts'][0][0])+keep
def trace(bb,rule,absorb=False,ringify=False,dashify=False,ccw=False):
    x0,y0,x1,y1=bb;pad=2;X0,Y0,X1,Y1=x0-pad,y0-pad,x1+pad,y1+pad
    crop=G[Y0:Y1,X0:X1];up=np.array(Image.fromarray(crop.astype('uint8')).resize(((X1-X0)*U,(Y1-Y0)*U),Image.BICUBIC))
    lab,n=nd.label(up<150,structure=K8);strokes=[]
    for i in range(1,n+1):
        m=lab==i;ar=m.sum()/U/U
        if ar<2.5:continue
        ys,xs=np.nonzero(m)
        if ar<45 and (xs.max()-xs.min())<7*U and (ys.max()-ys.min())<7*U and max(xs.max()-xs.min(),ys.max()-ys.min())<1.7*max(U,min(xs.max()-xs.min(),ys.max()-ys.min())):
            strokes.append(dict(pts=[[round(xs.mean()/U+X0,2),round(ys.mean()/U+Y0,2)]],dot=True,_w=(xs.max()-xs.min())/U,_h=(ys.max()-ys.min())/U,_ar=ar));continue
        sk=skeletonize(m);ed,ce=W.chains(sk)
        if not ed:continue
        for s in W.walk(ed,ce):
            s=W.smooth(s,4)/U+[X0,Y0]
            if len(s)>2 and ((rule=='L' and s[0,0]>s[-1,0]) or (rule=='T' and s[0,1]>s[-1,1])):s=s[::-1]
            p=W.resample(s,0.75);strokes.append(dict(pts=[[round(float(a),2),round(float(b),2)] for a,b in p],dot=False))
    strokes=tidy(strokes,absorb)
    if ringify:
        bl=[s_ for s_ in strokes if s_['dot']]
        if bl:   # the e circle is only ~6px wide in the chart: rebuild it as a ring from the blob's centre and size
            b=max(bl,key=lambda s_:s_['_ar']);cx_,cy_=b['pts'][0];r=max(1.6,(b['_w']+b['_h'])/4-0.8)
            ring=[[round(cx_+r*np.cos(t+np.pi),2),round(cy_+r*np.sin(t+np.pi),2)] for t in np.linspace(0,-2*np.pi,25)]
            strokes=[dict(pts=ring,dot=False,synth='ring-from-blob')]+[s_ for s_ in strokes if s_ is not b]
        if dashify:   # dash is a ~3px slash in the chart: rebuild as a '/' line from the blob's centre and extents
            for s_ in strokes:
                if s_['dot']:
                    c_,d_=s_['pts'][0];w_=max(1.2,s_['_w']/2);h_=max(1.2,s_['_h']/2)
                    s_['pts']=[[round(c_-w_,2),round(d_+h_,2)],[round(c_+w_,2),round(d_-h_,2)]];s_['dot']=False;s_['synth']='dash-from-blob'
    if ccw:   # manual U1 para 3: a standalone circle is written counterclockwise (negative shoelace area in y-down image coordinates)
        for s_ in strokes:
            p_=s_['pts']
            if not s_['dot'] and len(p_)>8 and np.hypot(p_[0][0]-p_[-1][0],p_[0][1]-p_[-1][1])<2.6:
                A_=sum(p_[i][0]*p_[(i+1)%len(p_)][1]-p_[(i+1)%len(p_)][0]*p_[i][1] for i in range(len(p_)))
                if A_>0:s_['pts']=p_[::-1];s_['synth']=(s_.get('synth','')+' reversed-to-ccw').strip()
    for s_ in strokes:
        for k_ in('_w','_h','_ar'):s_.pop(k_,None)
    cs=8;big=Image.open(IMG).convert('L').crop((X0,Y0,X1,Y1)).resize(((X1-X0)*cs,(Y1-Y0)*cs),Image.LANCZOS)
    return strokes,big,(X0,Y0,X1,Y1,cs)
if __name__=='__main__':
    now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ');meta=[];ev=[]
    for id_,label,kind,ipa,parts,comp,intro,vs in UN:
        meta.append(dict(schema=1,id=id_,label=label,kind=kind,ipa=ipa,parts=parts,compositional=comp,intro=dict(unit=intro[0],para=intro[1]),
          variants=[dict(vid=v[0],context=v[1]) for v in vs],flags=['direction-unverified'] if kind in('circle','hook','vowel','diphthong','blend','mark') else []))
        for vid,ctx,bb,rule in vs:
            st,big,(X0,Y0,X1,Y1,cs)=trace(bb,rule,kind in('stroke','blend'),id_ in('e','e-dot','e-dash'),id_=='e-dash',id_ in('a','e','a-dot','a-dash','e-dot','e-dash'));fn=f'sources/alphabet-chart/{vid}.png';big.save(f'{ROOT}/data/{fn}')
            ev.append(dict(ev='trace',schema=1,entity='unit',id=id_,vid=vid,by='auto:seed-v7',at=now,
              src=dict(source='alphabet-chart',sha256=SHA,bbox=[X0,Y0,X1,Y1],crop=fn,crop_scale=cs),trace=dict(frame='image-px',strokes=st)))
    open(f'{ROOT}/data/units.meta.jsonl','w').write('\n'.join(json.dumps(m,ensure_ascii=False) for m in meta)+'\n')
    ep=f'{ROOT}/data/events.jsonl';old=[json.loads(l) for l in open(ep)] if os.path.exists(ep) else []
    seen={(e['id'],e['vid']) for e in old if e.get('by')=='auto:seed-v7'}
    with open(ep,'a') as f:
        for e in ev:
            if (e['id'],e['vid']) not in seen:f.write(json.dumps(e,ensure_ascii=False)+'\n')
    print(len(meta),'units',len(ev),'variants')
