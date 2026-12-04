import numpy as np, scipy.ndimage as nd, math, json, pytesseract
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize
K8=np.ones((3,3),int)
def comp_pick(im,lab):
    a=np.array(im)<175;H,W=a.shape[:2]
    x0=lab['x']+lab['w']+14;cx=[223,677,1203]  # column starts
    nxt=[c for c in cx if c>lab['x']+50];x1=(min(nxt)-20) if nxt else 1640
    zone=np.zeros_like(a);zone[:,x0:x1]=a[:,x0:x1]
    L,n=nd.label(nd.binary_dilation(zone,iterations=2),structure=K8)
    yt,yb=lab['y']-12,lab['y']+lab['h']+12;best=None
    for i,sl in enumerate(nd.find_objects(L)):
        ys,xs=sl
        if ys.stop<yt or ys.start>yb or xs.start>x0+190:continue
        m=(L[sl]==i+1)&zone[sl];sc=m.sum()
        if best is None or sc>best[0]:best=(sc,sl,m,(ys.start,xs.start))
    if not best:return None
    # merge other comps overlapping band and close (dots)
    return best
def chains(sk):
    sk=sk.copy()
    for _ in range(3):
        deg=nd.convolve(sk.astype(int),K8,mode='constant')-1;deg[~sk]=0
        J=(deg>=3)&sk;E=(deg==1)&sk
        rest=sk&~nd.binary_dilation(J,structure=K8)
        L,n=nd.label(rest,structure=K8);Jl,jn=nd.label(nd.binary_dilation(J,structure=K8)&sk,structure=K8)
        pruned=False
        for i in range(1,n+1):
            m=L==i;ln=m.sum()
            touch=np.unique(Jl[nd.binary_dilation(m,structure=K8)&(Jl>0)])
            free=(m&E).sum()
            if ln<10 and len(touch)==1 and free>=1:sk[m]=False;pruned=True
        if not pruned:break
    deg=nd.convolve(sk.astype(int),K8,mode='constant')-1;deg[~sk]=0
    J=(deg>=3)&sk;JD=nd.binary_dilation(J,structure=K8)&sk
    Jl,jn=nd.label(JD,structure=K8);rest=sk&~JD;L,n=nd.label(rest,structure=K8)
    edges=[]
    for i in range(1,n+1):
        m=L==i;ys,xs=np.nonzero(m);pts=set(zip(ys,xs))
        nb=lambda p:[(p[0]+a,p[1]+b) for a in(-1,0,1) for b in(-1,0,1) if (a or b) and (p[0]+a,p[1]+b) in pts]
        ends=[p for p in pts if len(nb(p))<=1]
        s=ends[0] if ends else next(iter(pts));order=[s];seen={s}
        while True:
            c=[q for q in nb(order[-1]) if q not in seen]
            if not c:break
            c.sort(key=lambda q:abs(q[0]-order[-1][0])+abs(q[1]-order[-1][1]));order.append(c[0]);seen.add(c[0])
        mm=nd.binary_dilation(m,structure=K8)
        def jn_at(p):
            for a in range(-2,3):
                for b in range(-2,3):
                    q=(p[0]+a,p[1]+b)
                    if 0<=q[0]<Jl.shape[0] and 0<=q[1]<Jl.shape[1] and Jl[q]>0:return int(Jl[q])
            return 0
        edges.append(dict(pts=np.array([(x,y) for y,x in order],float),a=jn_at(order[0]),b=jn_at(order[-1]) if len(order)>1 else 0))
    cent={j:np.array(nd.center_of_mass(Jl==j))[::-1] for j in range(1,jn+1)}
    return edges,cent
def walk(edges,cent):
    # assign free-end nodes ids
    nid=1000;ends={}
    for e in edges:
        for k,p in(('a',e['pts'][0]),('b',e['pts'][-1])):
            if e[k]==0:e[k]=nid;cent[nid]=p;nid+=1
    used=[False]*len(edges);inc={}
    for i,e in enumerate(edges):
        inc.setdefault(e['a'],[]).append(i);inc.setdefault(e['b'],[]).append(i)
    free=[n for n in cent if n>=1000 and len(inc.get(n,[]))==1] or list(cent)
    cur=min(free,key=lambda n:cent[n][0]);subs=[];path=None;dirv=None
    while not all(used):
        c=[i for i in inc.get(cur,[]) if not used[i]]
        if not c:
            if path is not None:subs.append(path)
            path=None;un=[i for i in range(len(edges)) if not used[i]]
            best=min(((np.hypot(*(cent[edges[i][k]]-cent[cur])),i,k) for i in un for k in'ab'));cur=edges[best[1]][best[2]];continue
        def turn(i):
            e=edges[i];p=e['pts'] if e['a']==cur else e['pts'][::-1]
            if dirv is None or len(p)<4:return 0
            v=p[min(5,len(p)-1)]-p[0];return -float(np.dot(v,dirv)/(np.linalg.norm(v)*np.linalg.norm(dirv)+1e-9))
        i=min(c,key=turn);used[i]=True;e=edges[i]
        p=e['pts'] if e['a']==cur else e['pts'][::-1];nxt=e['b'] if e['a']==cur else e['a']
        path=p if path is None else np.vstack([path,p]);dirv=p[-1]-p[max(0,len(p)-6)];cur=nxt
    if path is not None:subs.append(path)
    return subs
def smooth(p,sig=2.5):
    if len(p)<6:return p
    q=p.copy();q[:,0]=nd.gaussian_filter1d(p[:,0],sig,mode='nearest');q[:,1]=nd.gaussian_filter1d(p[:,1],sig,mode='nearest');q[0]=p[0];q[-1]=p[-1];return q
def resample(p,step):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if d[-1]<1:return p[[0,-1]]
    n=max(2,int(d[-1]/step)+1);t=np.linspace(0,d[-1],n);return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
def extract(png,lab,U=3):
    im=Image.open(png).convert('L');r=comp_pick(im,lab)
    if not r:return None
    sc,sl,m,off=r;g=np.array(im).astype(float);full=np.zeros(g.shape,bool);full[sl]=m;full=nd.binary_dilation(full,iterations=2)
    pad=5;y0=max(sl[0].start-pad,0);y1=sl[0].stop+pad;x0=max(sl[1].start-pad,0);x1=sl[1].stop+pad
    up=np.array(Image.fromarray(g[y0:y1,x0:x1].astype('uint8')).resize(((x1-x0)*U,(y1-y0)*U),Image.BICUBIC))
    cm=np.kron(full[y0:y1,x0:x1],np.ones((U,U),bool));mm=(up<150)&cm
    sk=skeletonize(mm);ed,ce=chains(sk)
    if not ed:return None
    subs=[smooth(s_,5)/U+[x0,y0] for s_ in walk(ed,ce)];return [s_ for s_ in subs if len(s_)>6]
if __name__=='__main__':
    T={'me':'05','may':'05','tea':'05','day':'05','need':'06','date':'08'};out={}
    for pg in sorted(set(T.values())):
        im=Image.open(f'pg/p-{pg}.png');d=pytesseract.image_to_data(im,output_type=pytesseract.Output.DICT,config='--psm 11')
        for i,t in enumerate(d['text']):
            t=t.strip().lower()
            if T.get(t)==pg and int(d['conf'][i])>40 and t not in out:
                out[t]=extract(f'pg/p-{pg}.png',dict(x=d['left'][i],y=d['top'][i],w=d['width'][i],h=d['height'][i]))
    W=Image.new('RGB',(1500,420),'white');dr=ImageDraw.Draw(W)
    for k,(w,subs) in enumerate(out.items()):
        ox=20+k*240;
        for s in subs:
            q=s-s.min(0)+[ox,60];dr.line([tuple(p) for p in q],fill='black',width=2);dr.ellipse([q[0][0]-4,q[0][1]-4,q[0][0]+4,q[0][1]+4],fill='green')
        dr.text((ox,20),w+f' ({len(subs)} sub)',fill='red')
    W.save('words.png');print({k:(len(v),[int(len(s)) for s in v]) for k,v in out.items()})
