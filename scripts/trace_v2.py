"""Continuous-pen tracer (v2) for the Gregg Mountain word crops.

Rules it encodes (taken from the hand-verified traces):
  * a word is ONE continuous stroke from the left end to the right end - loops, circles and joins
    are walked in sequence along the pen's direction, never added afterwards;
  * the only pen lifts are dots (h-dots, ing-dots), written after the stroke.

The outline is skeletonised, turned into a graph, and the shortest smooth trail that covers every
edge is chosen (a minimal Chinese-postman walk with a turning penalty), starting at the left.
"""
"""Continuous-pen tracer v2: one stroke for the whole outline (loops and circles walked in sequence), dots as separate taps."""
import numpy as np, scipy.ndimage as nd, heapq, math, sys, os
from PIL import Image
from skimage.morphology import skeletonize
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import _wordlib as W
import stroke_order as SO
K8=np.ones((3,3),int);U=3
def page(png):return np.array(Image.open(png).convert('L')).astype(float)
def mask_region(g,x0,y0,x1,y1):
    x0,y0=max(int(x0),0),max(int(y0),0);x1,y1=min(int(x1),g.shape[1]),min(int(y1),g.shape[0])
    up=np.array(Image.fromarray(g[y0:y1,x0:x1].astype('uint8')).resize(((x1-x0)*U,(y1-y0)*U),Image.BICUBIC))
    return up<150,(x0,y0,x1,y1)
def split_components(m,hint_up,minpix):
    """hint_up: boolean mask (same shape as m) where we expect ink. returns main mask, dot list [(x,y) up-px]"""
    L,n=nd.label(m,structure=K8);main=np.zeros_like(m);dots=[]
    for i,sl in enumerate(nd.find_objects(L),1):
        cm=L[sl]==i;ar=cm.sum()/U/U
        if ar<2.0:continue
        ys,xs=np.nonzero(cm);ext=(xs.max()-xs.min())/U,(ys.max()-ys.min())/U
        hit=(hint_up[sl]&cm).sum()
        isdot=ar<100 and ext[0]<10.5 and ext[1]<10.5 and min(ext)/max(ext)>0.55
        if isdot:
            if ar>=8.0:dots.append((hit>0,(xs.mean()+sl[1].start,ys.mean()+sl[0].start),ar))
            continue
        if hit>=minpix:main[sl]|=cm
    return main,dots
def build_graph(sk):
    ed,ce=W.chains(sk)
    if not ed:return None
    nid=1000
    for e in ed:
        for k,p in(('a',e['pts'][0]),('b',e['pts'][-1])):
            if e[k]==0:e[k]=nid;ce[nid]=np.array(p,float);nid+=1
    return ed,ce
def elen(p):return float(np.hypot(*np.diff(p,axis=0).T).sum()) if len(p)>1 else 0.0
def simplify(ed,ce,spur=5*U,dt=None,r0=None,dotout=None):
    """prune short spurs at junctions, merge degree-2 nodes"""
    changed=True
    while changed:
        changed=False
        inc={}
        for i,e in enumerate(ed):inc.setdefault(e['a'],[]).append(i);inc.setdefault(e['b'],[]).append(i)
        for i,e in enumerate(ed):
            if e['a']==e['b']:continue
            for end,other in(('a','b'),('b','a')):
                if len(inc.get(e[end],[]))==1 and len(inc.get(e[other],[]))>=3:
                    p=e['pts'] if end=='a' else e['pts'][::-1]   # p[0] is the free end
                    ln=elen(e['pts']);blob=False
                    if dt is not None and 5.5*U<=ln<15*U:
                        # a short spur that ends in a fat blob is a dot (touching the outline), not part of the pen path
                        yy,xx=int(round(p[0][1])),int(round(p[0][0]));yy=min(max(yy,0),dt.shape[0]-1);xx=min(max(xx,0),dt.shape[1]-1)
                        y0_,y1_,x0_,x1_=max(yy-4,0),yy+5,max(xx-4,0),xx+5;win=dt[y0_:y1_,x0_:x1_];k=np.unravel_index(win.argmax(),win.shape)
                        if win.max()>=1.45*r0 and win.max()>=5.5:
                            blob=True
                            if dotout is not None:dotout.append((float(x0_+k[1]),float(y0_+k[0])))
                    if blob or ln<spur:
                        ed.pop(i);changed=True;break
            if changed:break
        if changed:continue
        inc={}
        for i,e in enumerate(ed):inc.setdefault(e['a'],[]).append(i);inc.setdefault(e['b'],[]).append(i)
        for n,l in inc.items():
            if len(l)==2 and l[0]!=l[1]:
                e1,e2=ed[l[0]],ed[l[1]]
                p1=e1['pts'] if e1['b']==n else e1['pts'][::-1];a1=e1['a'] if e1['b']==n else e1['b']
                p2=e2['pts'] if e2['a']==n else e2['pts'][::-1];b2=e2['b'] if e2['a']==n else e2['a']
                new=dict(pts=np.vstack([p1,p2]),a=a1,b=b2)
                for j in sorted(l,reverse=True):ed.pop(j)
                ed.append(new);changed=True;break
            if len(l)==2 and l[0]==l[1]:pass
    return ed
def tang(p,atstart,k=8):
    k=min(k,len(p)-1)
    v=(p[k]-p[0]) if atstart else (p[-1]-p[-1-k])
    n=np.linalg.norm(v);return v/n if n>1e-9 else np.array([1.0,0.0])
def solve_trail(ed,ce,start,lam=60.0,retrace=1.6):
    E=len(ed);full=(1<<E)-1
    inc={}
    for i,e in enumerate(ed):inc.setdefault(e['a'],[]).append((i,0));inc.setdefault(e['b'],[]).append((i,1))
    # traversal options: (edge, direction) ; dir 0: a->b ; 1: b->a  (for a==b both directions are separate options)
    def opts(n):
        out=[]
        for i,e in enumerate(ed):
            if e['a']==n:out.append((i,0))
            if e['b']==n:out.append((i,1))
        return out
    L=[elen(e['pts']) for e in ed]
    def pts_of(i,d):return ed[i]['pts'] if d==0 else ed[i]['pts'][::-1]
    T={}
    for i in range(E):
        for d in(0,1):p=pts_of(i,d);T[(i,d)]=(tang(p,True),tang(p,False))
    start_state=(start,0,None)
    dist={start_state:0.0};prev={};pq=[(0.0,0,start_state)];cnt=0
    best=None
    while pq:
        c,_,s=heapq.heappop(pq)
        if dist.get(s,1e18)<c-1e-9:continue
        node,mask,last=s
        if mask==full:best=(c,s);break
        for (i,d) in opts(node):
            tin=T[last][1] if last is not None else None;tout=T[(i,d)][0]
            turn=0.0 if tin is None else lam*(1-float(np.dot(tin,tout)))/2*2   # 0 straight, lam*1 at 90deg... 2*lam at reverse
            step=L[i]*(retrace if (mask>>i)&1 else 1.0)+turn
            e=ed[i];nxt=e['b'] if d==0 else e['a']
            ns=(nxt,mask|(1<<i),(i,d));nc=c+step
            if nc<dist.get(ns,1e18)-1e-9:dist[ns]=nc;prev[ns]=(s,(i,d));cnt+=1;heapq.heappush(pq,(nc,cnt,ns))
        if cnt>400000:return None
    if not best:return None
    seq=[];s=best[1]
    while s in prev:p,m=prev[s];seq.append(m);s=p
    return seq[::-1]
def trail_to_path(seq,ed,ce):
    out=[]
    for (i,d) in seq:
        p=ed[i]['pts'] if d==0 else ed[i]['pts'][::-1];n0=ed[i]['a'] if d==0 else ed[i]['b']
        if out:out.append(ce[n0][None,:])
        out.append(p)
    return np.vstack(out)
def smooth_path(p,sig):
    if len(p)<6:return p
    q=p.copy();q[:,0]=nd.gaussian_filter1d(p[:,0],sig,mode='nearest');q[:,1]=nd.gaussian_filter1d(p[:,1],sig,mode='nearest');q[0]=p[0];q[-1]=p[-1];return q
def trace_word(g,hint_strokes,pad=10,xmin=None):
    allp=np.vstack([np.array(s['pts'],float) for s in hint_strokes if not s.get('dot')] or [np.array(s['pts'],float) for s in hint_strokes])
    bx0,by0=allp.min(0)-pad;bx1,by1=allp.max(0)+pad
    mx0,my0,mx1,my1=allp.min(0)[0]-16,allp.min(0)[1]-28,allp.max(0)[0]+16,allp.max(0)[1]+14
    m,(x0,y0,x1,y1)=mask_region(g,min(bx0,mx0),min(by0,my0),max(bx1,mx1),max(by1,my1))
    hint=np.zeros(m.shape,bool)
    for s in hint_strokes:
        P=(np.array(s['pts'],float)-[x0,y0])*U
        for q in P:
            xi,yi=int(round(q[0])),int(round(q[1]))
            if 0<=xi<m.shape[1] and 0<=yi<m.shape[0]:hint[yi,xi]=True
    hint=nd.binary_dilation(hint,iterations=6*U)
    main,dots=split_components(m,hint,minpix=30)
    if main.sum()<30:return None
    sk=skeletonize(main);dtm=nd.distance_transform_edt(main);r0=float(np.median(dtm[sk]));spur_dots=[];gr=build_graph(sk)
    if gr is None:return None
    ed,ce=gr;ed=simplify(ed,ce,dt=dtm,r0=r0,dotout=spur_dots)
    if not ed:return None
    # closed ring components without nodes: handled by chains as an edge with distinct free ends
    deg={}
    for e in ed:deg[e['a']]=deg.get(e['a'],0)+1;deg[e['b']]=deg.get(e['b'],0)+1
    free=[n for n,dg in deg.items() if dg==1]
    pool=free or list(deg)
    # start = leftmost free end (writing runs left to right)
    start=min(pool,key=lambda n:ce[n][0])
    # disconnected pieces (gaps in the print): bridge nearest ends so there is a single graph
    comp=lambda:None
    import itertools
    def components():
        par={}
        def f(x):
            while par.setdefault(x,x)!=x:par[x]=par[par[x]];x=par[x]
            return x
        for e in ed:par[f(e['a'])]=f(e['b'])
        g_={}
        for n in set(sum(([e['a'],e['b']] for e in ed),[])):g_.setdefault(f(n),[]).append(n)
        return list(g_.values())
    cs=components()
    while len(cs)>1:
        best=None
        for A,B in itertools.combinations(range(len(cs)),2):
            for a in cs[A]:
                for b in cs[B]:
                    d=float(np.hypot(*(ce[a]-ce[b])))
                    if best is None or d<best[0]:best=(d,a,b)
        d,a,b=best
        if d>18*U:break
        ed.append(dict(pts=np.vstack([ce[a],ce[b]]),a=a,b=b));cs=components()
    # only the component of the start
    cs=components();keep=[c for c in cs if start in c][0];ed=[e for e in ed if e['a'] in keep]
    ed=simplify(ed,ce)
    deg={}
    for e in ed:deg[e['a']]=deg.get(e['a'],0)+1;deg[e['b']]=deg.get(e['b'],0)+1
    odd=[n for n,dg in deg.items() if dg%2==1]
    cands=odd if odd else list(deg)
    xmin=min(ce[n][0] for n in deg);best=None
    for st in cands:
        sq=solve_trail(ed,ce,st)
        if sq is None:continue
        endn=None
        i,d=sq[-1];endn=ed[i]['b'] if d==0 else ed[i]['a']
        pth=trail_to_path(sq,ed,ce);cost=sum(elen(ed[i]['pts'])*(1.0) for i,d in sq)
        cost+=0.4*(ce[st][0]-xmin)*1.0
        if ce[endn][0]<ce[st][0]-4:cost+=400      # writing runs left to right
        if best is None or cost<best[0]:best=(cost,sq)
    seq=best[1] if best else None
    if seq is None:return None
    path=trail_to_path(seq,ed,ce)
    path=smooth_path(path,5.0)
    path=W.resample(path,U*1.0)   # ~1 orig px
    pts=[[round(float(u/U+x0),2),round(float(v/U+y0),2)] for u,v in path]
    strokes=[dict(pts=pts,dot=False)]
    px0,py0=path.min(0);px1,py1=path.max(0)
    near=lambda d:(px0-10*U<=d[0]<=px1+16*U) and (py0-26*U<=d[1]<=py1+12*U) and min(float(np.hypot(d[0]-q[0],d[1]-q[1])) for q in path[::3])<26*U
    dots=list(dots)+[(True,d,12.0) for d in spur_dots]
    if xmin is not None:dots=[d for d in dots if d[1][0]/U+x0>=xmin]
    for hit,(dx,dy),ar in sorted(dots,key=lambda t:t[1][0]):
        if near((dx,dy)):strokes.append(dict(pts=[[round(float(dx/U+x0),2),round(float(dy/U+y0),2)]],dot=True))
    return SO.order_strokes(strokes)
