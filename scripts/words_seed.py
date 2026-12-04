"""Seed words for Units 1-3 from '5,000 Most-Used Shorthand Forms' (Gregg Publishing 1931), pages 4-8 of the PDF.
Entry list, frequency digit, paragraph and column were transcribed by reading the page images. IPA is a DRAFT (General American, broad).
Outlines are traced automatically: label located by OCR (or interpolated by column order), outline = connected strokes right of the label."""
import sys,os,re,json,hashlib,datetime,shutil,numpy as np,scipy.ndimage as nd
from PIL import Image
from skimage.morphology import skeletonize
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import _wordlib as W,wordlist as WL1,wordlist2 as WL2,difflib,pytesseract
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));PG='/home/claude/pg';K8=np.ones((3,3),int);U=3
# page -> [(para, unit, form, {col: "freq|word|ipa;..."})]
D={4:[(2,1,'short',{0:"1|a|ə;1|am|æm;1|an|æn;1|are|ɑr;1|at|æt;1|can|kæn;1|cannot|kænɑt;1|can't|kænt;1|eye|aɪ",1:"1|go|ɡoʊ;1|good|ɡʊd;2|hay|heɪ;1|he|hi;1|hour|aʊər;1|I|aɪ;1|in|ɪn;1|it|ɪt;1|more|mɔr",2:"1|not|nɑt;1|our|aʊər;1|the|ðə;1|their|ðɛr;1|there|ðɛr;1|well|wɛl;1|will|wɪl;1|would|wʊd"}),
 (11,1,'full',{0:"5|ache|eɪk;4|acre|eɪkər;2|air|ɛr;3|ear|ɪr;2|egg|ɛɡ;4|gay|ɡeɪ",1:"5|glee|ɡli;2|gray|ɡreɪ;1|hair|hɛr;1|hear|hɪr;1|her|hɜr;1|here|hɪr",2:"3|hill|hɪl;2|hurry|hɜri;2|ill|ɪl;5|key|ki;2|lay|leɪ;3|tree|tri"})],
5:[(12,1,'full',{0:"1|add|æd;2|aid|eɪd;2|aim|eɪm;2|ate|eɪt;1|day|deɪ;1|eat|it",1:"1|had|hæd;1|hat|hæt;2|hate|heɪt;1|head|hɛd;3|heat|hit;5|hem|hɛm;3|hen|hɛn",2:"1|him|hɪm;3|hit|hɪt;4|knee|ni;1|may|meɪ;1|me|mi;2|tea|ti"}),
 (14,2,'full',{0:"2|cake|keɪk;4|calm|kɑm;1|came|keɪm;5|cane|keɪn;5|canning|kænɪŋ;3|cat|kæt;3|cattle|kætəl;1|claim|kleɪm;2|clean|klin;2|cream|krim;4|dairy|dɛri;2|dark|dɑrk;5|deem|dim",1:"5|drama|drɑmə;2|dream|drim;5|drill|drɪl;3|gain|ɡeɪn;1|game|ɡeɪm;4|gate|ɡeɪt;1|get|ɡɛt;3|grain|ɡreɪn;2|green|ɡrin;3|keen|kin;4|kick|kɪk;1|kid|kɪd;4|knit|nɪt",2:"5|lame|leɪm;5|lean|lin;3|limit|lɪmɪt;2|mad|mæd;1|made|meɪd;3|maid|meɪd;1|make|meɪk;2|mark|mɑrk;3|marry|mæri;5|mat|mæt;5|mate|meɪt;3|meal|mil;3|meat|mit"})],
6:[(14,2,'full',{0:"1|meet|mit;4|merry|mɛri;1|met|mɛt;3|mid|mɪd;2|middle|mɪdəl;2|milk|mɪlk;2|mill|mɪl;5|nail|neɪl",1:"4|neat|nit;3|neck|nɛk;1|need|nid;2|net|nɛt;4|rail|reɪl;1|rain|reɪn;4|rainy|reɪni;3|ran|ræn",2:"4|rare|rɛr;3|rear|rɪr;5|tail|teɪl;4|tale|teɪl;3|tan|tæn;2|team|tim;1|train|treɪn;5|turkey|tɜrki"}),
 (15,2,'full',{0:"3|attack|ətæk;4|dig|dɪɡ;4|dread|drɛd;4|greet|ɡrit;3|headache|hɛdeɪk;5|hurried|hɜrid;2|lading|leɪdɪŋ",1:"1|lady|leɪdi;2|laid|leɪd;1|late|leɪt;2|lead|lid;3|led|lɛd;1|married|mærid;1|rate|reɪt;1|read|rid",2:"1|ready|rɛdi;1|red|rɛd;2|retail|riteɪl;3|rid|rɪd;1|take|teɪk;2|ticket|tɪkɪt;3|treat|trit"}),
 (16,2,'full',{0:"4|career|kərɪr;4|eager|iɡər",1:"1|error|ɛrər;5|mayor|meɪər;3|metal|mɛtəl",2:"5|nickel|nɪkəl;1|taken|teɪkən"})],
7:[(17,2,'full',{0:"3|data|deɪtə;3|deed|did",1:"4|enemy|ɛnəmi;4|linen|lɪnɪn;2|main|meɪn",2:"1|man|mæn;1|mean|min"}),
 (18,2,'full',{0:"5|creek|krik;3|guilty|ɡɪlti;3|kill|kɪl;3|lack|læk",1:"2|lake|leɪk;4|league|liɡ;2|leg|lɛɡ;5|liquor|lɪkər;3|rag|ræɡ",2:"5|reckon|rɛkən;3|track|træk;5|trick|trɪk;4|wreck|rɛk"}),
 (23,2,'short',{0:"1|and|ænd;1|be|bi;1|but|bʌt;1|by|baɪ;1|desire|dɪzaɪr;1|end|ɛnd;1|great|ɡreɪt;1|hand|hænd;1|handle|hændəl",1:"3|handy|hændi;1|his|hɪz;1|is|ɪz;1|market|mɑrkɪt;1|Mr.|mɪstər;1|Mrs.|mɪsɪz;1|of|ʌv;1|sir|sɜr;1|than|ðæn;1|that|ðæt",2:"1|them|ðɛm;1|then|ðɛn;1|they|ðeɪ;1|this|ðɪs;1|to|tu;1|was|wʌz;1|with|wɪð;1|without|wɪðaʊt;1|you|ju"})],
8:[(26,3,'full',{0:"2|added|ædɪd;2|dead|dɛd;4|debt|dɛt",1:"2|detail|diteɪl;3|hated|heɪtɪd;5|headed|hɛdɪd;2|limited|lɪmɪtɪd",2:"2|needed|nidɪd;1|today|tədeɪ;3|treated|tritɪd"}),
 (27,3,'full',{0:"4|eliminate|ɪlɪmɪneɪt;1|many|mɛni;2|meant|mɛnt;3|memory|mɛməri",1:"1|men|mɛn;5|mend|mɛnd;4|mental|mɛntəl;3|minimum|mɪnɪməm",2:"2|minute|mɪnɪt;1|money|mʌni;1|month|mʌnθ;1|remain|rɪmeɪn"}),
 (29,3,'short',{0:"4|alike|əlaɪk;1|all|ɔl;1|any|ɛni;3|aware|əwɛr;1|come|kʌm;1|could|kʊd;1|country|kʌntri",1:"1|date|deɪt;1|did|dɪd;1|into|ɪntu;1|like|laɪk;1|little|lɪtəl;2|meantime|mintaɪm;1|my|maɪ;1|other|ʌðər",2:"1|those|ðoʊz;1|time|taɪm;2|truth|truθ;1|were|wɜr;1|what|wʌt;1|when|wɛn;1|where|wɛr"})]}
# ---- IPA -> unit sequence (Units 1-3 inventory only; None if a sound needs a unit not yet defined) ----
TOK=['eɪ','oʊ','aɪ','aʊ','ɔɪ','tʃ','dʒ']
CONS={'k':'k','ɡ':'g','r':'r','l':'l','n':'n','m':'m','t':'t','d':'d','θ':'th','ð':'th','h':'h','ŋ':'ing'}
def units_for(ipa):
    t=[];i=0
    while i<len(ipa):
        d=ipa[i:i+2]
        if d in TOK:t.append(d);i+=2
        else:t.append(ipa[i]);i+=1
    out=[]
    for j,p in enumerate(t):
        nxt=t[j+1] if j+1<len(t) else ''
        if p in CONS:out.append(CONS[p])
        elif p in('æ','ɑ','eɪ'):out.append('a')
        elif p=='ɛ':out.append('a' if nxt=='r' else 'e')
        elif p in('ɪ','i','ɜ'):out.append('e')
        elif p=='ə':continue                    # obscure vowel omitted (U2 para 16)
        else:return None
    return out
def page_gray(pg):return np.array(Image.open(f'{PG}/p-{pg:02d}.png').convert('L')).astype(float)
def col_of(x):return 0 if x<600 else 1 if x<1130 else 2
def norm(w):return re.sub(r"[^a-z]","",w.lower())
XEND={0:655,1:1180,2:1665}
def locate(pg,ents_by_col):
    png=f'{PG}/p-{pg:02d}.png';found={}
    for src in (WL2.page_entries(png)[0],WL1.page_entries(png)[0]):
        for e in src:found.setdefault((col_of(e['x']),norm(e['word'])),e)
    out={}
    for ci,seq in ents_by_col.items():
        loc=[found.get((ci,norm(w))) for w in seq]
        idx=[k for k,e in enumerate(loc) if e];yc=lambda k:loc[k]['y']+loc[k]['h']/2;best={};prev={}
        for a_,i in enumerate(idx):   # longest chain of labels that run top-to-bottom at a plausible row pitch; the rest are OCR mismatches
            best[i]=1;prev[i]=None
            for j in idx[:a_]:
                dy=yc(i)-yc(j);dk=i-j
                if 15*dk<=dy<=75*dk+260 and best[j]+1>best[i]:best[i]=best[j]+1;prev[i]=j
        keep=set()
        if best:
            t=max(best,key=best.get)
            while t is not None:keep.add(t);t=prev[t]
        loc=[e if k in keep else None for k,e in enumerate(loc)]
        gray=Image.open(png).convert('L');xs0=[e['x'] for e in loc if e];cx0=int(np.median(xs0)) if xs0 else [225,680,1205][ci]
        def scan(k,w,lo,hi):   # look for the known word by OCR in a vertical window range; accept a close fuzzy match
            best=(0,None)
            for y in range(int(lo),int(hi),8):
                crop=gray.crop((cx0-45,y,cx0+215,y+36));c2=crop.resize((crop.size[0]*2,crop.size[1]*2),Image.LANCZOS)
                t=pytesseract.image_to_string(c2,config='--psm 7').strip().lower()
                for tok in re.findall(r"[a-z']+",t):
                    r_=difflib.SequenceMatcher(None,norm(tok),norm(w)).ratio()
                    if r_>best[0]:best=(r_,y+18)
            return best
        yk=lambda k:loc[k]['y']+loc[k]['h']/2
        for k,w in enumerate(seq):
            if loc[k] or len(norm(w))<2:continue
            pv=[a_ for a_ in range(k) if loc[a_]];nx=[b_ for b_ in range(k+1,len(seq)) if loc[b_]]
            lo=(yk(pv[-1])+20) if pv else ((yk(nx[0])-39*(nx[0]-k)-60) if nx else 250);hi=(yk(nx[0])-20) if nx else ((yk(pv[-1])+39*(k-pv[-1])+90) if pv else 1900)
            if hi-lo>420:continue
            sc_,yc_=scan(k,w,lo-10,hi-26)
            if sc_>=0.8:loc[k]=dict(x=cx0,y=int(yc_-11),w=max(40,10*len(w)),h=22,conf=0,scanned=True)
        ys=[(k,e['y']+e['h']/2) for k,e in enumerate(loc) if e]
        xs=[e['x'] for e in loc if e];cx=int(np.median(xs)) if xs else [225,680,1205][ci]
        for k,w in enumerate(seq):
            if loc[k]:out[(ci,k)]=dict(loc[k],interp=False);continue
            prev=[(a,b) for a,b in ys if a<k];nxt=[(a,b) for a,b in ys if a>k]
            if prev and nxt:(a,ya),(b,yb)=prev[-1],nxt[0];yc=ya+(yb-ya)*(k-a)/(b-a)
            elif prev:a,ya=prev[-1];yc=ya+39.3*(k-a)
            elif nxt:b,yb=nxt[0];yc=yb-39.3*(b-k)
            else:yc=300+39.3*k
            out[(ci,k)]=dict(x=cx,y=int(yc-10),w=max(40,10*len(w)),h=20,interp=True,conf=0)
    return out

def _ratio(gray,x,yc,w,wd):
    crop=gray.crop((max(x-8,0),int(yc-18),x+max(w,10*len(wd))+45,int(yc+18)));c2=crop.resize((crop.size[0]*3,crop.size[1]*3),Image.LANCZOS)
    t=pytesseract.image_to_string(c2,config='--psm 7').lower();return max([difflib.SequenceMatcher(None,norm(k),norm(wd)).ratio() for k in re.findall(r"[a-z']+",t)]+[0])
def verify(gray,lab,wd):
    """Return a lab whose text really reads as the word, rescanning +-80px when it does not; None if no match found."""
    yc=lab['y']+lab['h']/2
    if len(norm(wd))<2:return lab
    if _ratio(gray,lab['x'],yc,lab['w'],wd)>=0.75:return lab
    best=(0,None)
    for dy in range(-80,81,6):
        r_=_ratio(gray,lab['x'],yc+dy,lab['w'],wd)
        if r_>best[0]:best=(r_,yc+dy)
    return dict(lab,y=int(best[1]-lab['h']/2),interp=False,rescanned=True) if best[0]>=0.8 else None
def extract(g,lab,ci):
    a=g<175;H,Wd=a.shape;x0=min(lab['x']+lab['w']+8,Wd-5);x1=XEND[ci];yc=lab['y']+lab['h']/2;band=24 if lab['interp'] else 15
    zone=np.zeros_like(a);zone[:,x0:x1]=a[:,x0:x1]
    L,n=nd.label(nd.binary_dilation(zone,iterations=2),structure=K8);cand=[]
    for i,sl in enumerate(nd.find_objects(L)):
        ys,xs=sl
        if ys.stop<yc-band or ys.start>yc+band or xs.start>x0+260:continue
        m=(L[sl]==i+1)&zone[sl];cand.append((int(m.sum()),i+1,sl))
    if not cand:return None
    main=max(cand,key=lambda c:c[0]*np.exp(-abs((c[2][0].start+c[2][0].stop)/2-yc)/28));ys0,xs0=main[2];bb=(xs0.start-14,ys0.start-14,xs0.stop+14,ys0.stop+14)
    sel=[c for c in cand if not(c[2][1].stop<bb[0] or c[2][1].start>bb[2] or c[2][0].stop<bb[1] or c[2][0].start>bb[3])]
    allow=np.zeros_like(a)
    for _,i,sl in sel:allow[sl]|=(L[sl]==i)
    allow=nd.binary_dilation(allow,iterations=2)
    ys=[c[2][0] for c in sel];xs=[c[2][1] for c in sel];Y0=min(s.start for s in ys)-3;Y1=max(s.stop for s in ys)+3;X0=min(s.start for s in xs)-3;X1=max(s.stop for s in xs)+3
    up=np.array(Image.fromarray(g[Y0:Y1,X0:X1].astype('uint8')).resize(((X1-X0)*U,(Y1-Y0)*U),Image.BICUBIC));cm=np.kron(allow[Y0:Y1,X0:X1],np.ones((U,U),bool))
    lab2,n2=nd.label((up<150)&cm,structure=K8);strokes=[]
    for i in range(1,n2+1):
        m=lab2==i;ar=m.sum()/U/U
        if ar<2.5:continue
        yy,xx=np.nonzero(m)
        if ar<45 and (xx.max()-xx.min())<7*U and (yy.max()-yy.min())<7*U:
            strokes.append(dict(pts=[[round(float(xx.mean()/U+X0),2),round(float(yy.mean()/U+Y0),2)]],dot=True));continue
        sk=skeletonize(m);ed,ce=W.chains(sk)
        if not ed:continue
        for s in W.walk(ed,ce):
            s=W.smooth(s,5)/U+[X0,Y0]
            if len(s)>2 and s[0,0]>s[-1,0] and abs(s[0,0]-s[-1,0])>abs(s[0,1]-s[-1,1]):s=s[::-1]
            p=W.resample(s,1.0);strokes.append(dict(pts=[[round(float(u),2),round(float(v),2)] for u,v in p],dot=False))
    # join fragments split by print gaps
    lines=[s for s in strokes if not s['dot']];dots=[s for s in strokes if s['dot']];hp=lambda p,q:float(np.hypot(p[0]-q[0],p[1]-q[1]));done=False
    while not done and len(lines)>1:
        done=True
        for i in range(len(lines)):
            for j in range(len(lines)):
                if i!=j and hp(lines[i]['pts'][-1],lines[j]['pts'][0])<8:lines[i]['pts']+=lines[j]['pts'];lines.pop(j);done=False;break
            if not done:break
    strokes=sorted(lines,key=lambda s:s['pts'][0][0])+dots
    return strokes,(X0,Y0,X1,Y1)
if __name__=='__main__':
    now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ');os.makedirs(f'{ROOT}/data/sources/book5000',exist_ok=True);os.makedirs(f'{ROOT}/data/sources/words',exist_ok=True)
    if os.environ.get('PAGES'):D={k:v for k,v in D.items() if str(k) in os.environ['PAGES'].split(',')}
    meta=[];ev=[];stats=dict(ok=0,interp=0,fail=0);ids=set();src_sha={}
    for pg,paras in D.items():
        shutil.copy(f'{PG}/p-{pg:02d}.png',f'{ROOT}/data/sources/book5000/p{pg:02d}.png');sha=hashlib.sha256(open(f'{ROOT}/data/sources/book5000/p{pg:02d}.png','rb').read()).hexdigest();src_sha[pg]=sha
        g=page_gray(pg);colseq={0:[],1:[],2:[]};order=[]
        for para,unit,form,cols in paras:
            for ci in(0,1,2):
                for k,en in enumerate(cols[ci].split(';')):
                    f,w,ipa=en.split('|');colseq[ci].append(w);order.append((para,unit,form,ci,len(colseq[ci])-1,int(f),w,ipa))
        cf=f'/home/claude/cache/loc_{pg}.json'
        if os.path.exists(cf):loc={tuple(map(int,k.split(','))):v for k,v in json.load(open(cf)).items()}
        else:
            loc=locate(pg,colseq);json.dump({f'{a},{b}':v for (a,b),v in loc.items()},open(cf,'w'))
        vf=f'/home/claude/cache/ver_{pg}.json';ver=json.load(open(vf)) if os.path.exists(vf) else {}
        if os.environ.get('ONLYCACHE'):
            gi=Image.fromarray(g.astype('uint8'))
            for para,unit,form,ci,k,freq,w,ipa in order:
                if f'{ci},{k}' not in ver:ver[f'{ci},{k}']=verify(gi,loc[(ci,k)],w)
            json.dump(ver,open(vf,'w'));continue
        for para,unit,form,ci,k,freq,w,ipa in order:
            lab=loc[(ci,k)];vl=ver.get(f'{ci},{k}')
            unverified=vl is None
            if vl is not None:lab=vl
            r=extract(g,lab,ci)
            if r and not r[0]:r=None
            wid=re.sub(r"[^a-z]","",w.lower())+':'+('short' if form=='short' and not(para==2 and w=='hay') else 'full');frm=wid.split(':')[1]
            if wid in ids:wid=wid+'2'
            ids.add(wid)
            u=units_for(ipa) if frm=='full' else None
            flags=[]
            if lab['interp']:flags.append('label-position-interpolated')
            if unverified:flags.append('label-unverified')
            if para==2:flags.append('form-uncertain')
            if frm=='short':flags.append('units-needed')
            if frm=='full' and u is None:flags.append('units-need-later-letters')
            meta.append(dict(schema=1,entity='word',id=wid,word=w,form=frm,freq=freq,ipa=[ipa],ipa_source='claude-draft',units=u,units_status='draft' if u else 'needs-annotation',
              spans=None,link=dict(full=None,short=None),intro=dict(unit=unit,para=para),page=pg,flags=flags))
            if not r:
                stats['fail']+=1;meta[-1]['flags'].append('no-outline-found');hx0=max(lab['x']-10,0);hy0=max(int(lab['y']-70),0);hx1=XEND[ci];hy1=int(lab['y']+lab['h']+70);fn=f"sources/words/{re.sub(r'[^a-z0-9]+','_',wid)}.png"
                Image.open(f'{PG}/p-{pg:02d}.png').convert('L').crop((hx0,hy0,hx1,hy1)).resize(((hx1-hx0)*4,(hy1-hy0)*4),Image.LANCZOS).save(f'{ROOT}/data/{fn}')
                meta[-1]['src_hint']=dict(source=f'book5000-p{pg:02d}',sha256=sha,bbox=[hx0,hy0,hx1,hy1],crop=fn,crop_scale=4);continue
            st,(X0,Y0,X1,Y1)=r;stats['interp' if lab['interp'] else 'ok']+=1
            cx0=min(X0,lab['x'])-6;cy0=min(Y0,lab['y'])-6;cx1=max(X1,lab['x']+lab['w'])+6;cy1=max(Y1,lab['y']+lab['h'])+6;cs=4
            fn=f"sources/words/{re.sub(r'[^a-z0-9]+','_',wid)}.png";Image.open(f'{PG}/p-{pg:02d}.png').convert('L').crop((cx0,cy0,cx1,cy1)).resize(((cx1-cx0)*cs,(cy1-cy0)*cs),Image.LANCZOS).save(f'{ROOT}/data/{fn}')
            ev.append(dict(ev='trace',schema=1,entity='word',id=wid,vid=wid,by='auto:wordseed-v1',at=now,src=dict(source=f'book5000-p{pg:02d}',sha256=sha,bbox=[cx0,cy0,cx1,cy1],crop=fn,crop_scale=cs),trace=dict(frame='image-px',strokes=st)))
    if os.environ.get('ONLYCACHE'):print('cached',list(D));sys.exit()
    open(f'{ROOT}/data/words.meta.jsonl','w').write('\n'.join(json.dumps(m,ensure_ascii=False) for m in meta)+'\n')
    ep=f'{ROOT}/data/events.jsonl';have={(json.loads(l)['id'],json.loads(l)['vid']) for l in open(ep) if '"word"' in l}
    with open(ep,'a') as f:
        for e in ev:
            if (e['id'],e['vid']) not in have:f.write(json.dumps(e,ensure_ascii=False)+'\n')
    sj=json.load(open(f'{ROOT}/data/sources.json'))
    for pg,sha in src_sha.items():sj[f'book5000-p{pg:02d}']=dict(file=f'sources/book5000/p{pg:02d}.png',sha256=sha,kind='book-page',edition='Anniversary',book='5,000 Most-Used Shorthand Forms, Gregg Publishing 1931 (plates by W. K. Richmond)',render='pdftoppm 200 dpi grayscale',px_to_canonical=0.377)
    json.dump(sj,open(f'{ROOT}/data/sources.json','w'),indent=1,ensure_ascii=False)
    print(len(meta),'words',stats)
