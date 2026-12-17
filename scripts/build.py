"""Compile data/units.meta.jsonl + data/events.jsonl -> data/units.jsonl (+ preview/units_overview.png).
units.jsonl is GENERATED. Never hand-edit it. Human work lives in events.jsonl (append-only) and units.meta.jsonl."""
import os,json,math,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stroke_order as SO
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(p):return [json.loads(l) for l in open(f'{ROOT}/{p}') if l.strip()]
def bez(p):
    if len(p)==1:return f'M{p[0][0]} {p[0][1]}'
    s=f'M{p[0][0]} {p[0][1]}'
    for i in range(len(p)-1):
        p0=p[max(i-1,0)];p1=p[i];p2=p[i+1];p3=p[min(i+2,len(p)-1)]
        c1=[p1[k]+(p2[k]-p0[k])/6 for k in(0,1)];c2=[p2[k]-(p3[k]-p1[k])/6 for k in(0,1)]
        s+=f' C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]} {p2[1]}'
    return s
def ang(a,b):return round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),1)
def thin(p,step=0.75):
    if len(p)<8:return p
    d=[0.0]
    for a,b in zip(p,p[1:]):d.append(d[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    if d[-1]<step*3:return [p[0],p[-1]]
    n=int(d[-1]/step)+1;out=[];j=0
    for k in range(n+1):
        t=min(d[-1],k*d[-1]/n)
        while j<len(d)-2 and d[j+1]<t:j+=1
        u=(t-d[j])/((d[j+1]-d[j]) or 1);out.append([round(p[j][0]+(p[j+1][0]-p[j][0])*u,2),round(p[j][1]+(p[j+1][1]-p[j][1])*u,2)])
    return out
def join_strokes(sts,thr):
    """Merge line strokes whose end is within thr source px of another's start (skeleton gaps), keeping dots. Returns (strokes, merges)."""
    lines=[dict(s) for s in sts if not s['dot']];dots=[s for s in sts if s['dot']];m=0
    while len(lines)>1:
        best=None
        for i,a in enumerate(lines):
            for j,b in enumerate(lines):
                if i==j:continue
                d=math.hypot(a['pts'][-1][0]-b['pts'][0][0],a['pts'][-1][1]-b['pts'][0][1])
                if best is None or d<best[0]:best=(d,i,j)
        if best[0]>thr:break
        _,i,j=best;lines[i]=dict(lines[i],pts=lines[i]['pts']+lines[j]['pts']);lines.pop(j);m+=1
    return lines+dots,m
def compile_shape(tr,join=0,order=False):
    raw=tr['strokes'];merged=0
    if join:raw,merged=join_strokes(raw,join)
    if order:raw=SO.order_strokes(raw)   # sounds in the order they occur: h-dot first, dot between sounds splits the outline, ing-dot last
    sts=[dict(s,pts=s['pts'] if s['dot'] else thin(s['pts'])) for s in raw];ox,oy=([q for q in sts if not q['dot']] or sts)[0]['pts'][0]   # origin = first point of the outline (never a dot); frame 'image-px-rel'
    rel=[dict(pts=[[round(x-ox,2),round(y-oy,2)] for x,y in s['pts']],dot=s['dot']) for s in sts]
    sl=lambda q:sum(math.hypot(q[i+1][0]-q[i][0],q[i+1][1]-q[i][1]) for i in range(len(q)-1))
    tot=sum(sl(q['pts']) for q in rel if not q['dot']);cum=0.0
    for q in rel:   # progress 0 (start, green) -> 1 (end, red) across the whole word; a dot written after the stroke keeps the value reached
        if q['dot']:q['progress']=[round(cum/tot,4)]*2 if tot else [0,0]
        else:
            l=sl(q['pts']);q['progress']=[round(cum/tot,4),round((cum+l)/tot,4)] if tot else [0,1];cum+=l
    allp=[p for s in rel for p in s['pts']];xs=[p[0] for p in allp];ys=[p[1] for p in allp]
    ln=[q for q in rel if not q['dot']] or rel;m=ln[0]['pts'];m2=ln[-1]['pts'];k=min(4,len(m)-1);k2=min(4,len(m2)-1)
    anchors=dict(start=dict(pt=m[0],angle=ang(m[0],m[k]) if k else None),end=dict(pt=m2[-1],angle=ang(m2[-1-k2],m2[-1]) if k2 else None))
    return dict(frame='image-px-rel',merged_gaps=merged,strokes=rel,path=' '.join(bez(s['pts']) for s in rel),bbox=[min(xs),min(ys),max(xs),max(ys)]),anchors
def main():
    meta=load('data/units.meta.jsonl');ev=load('data/events.jsonl');cur={};stat={};flags={}
    for i,e in enumerate(ev):
        k=(e.get('entity','unit'),e['id'],e['vid'])
        if e['ev']=='trace':cur[k]=(i,e);stat[k]=e['by'].split(':')[0] if e['by'].startswith('auto') else 'corrected'
        elif e['ev']=='status':stat[k]=e['status']
        elif e['ev']=='flag':flags.setdefault(k,[]).append(e['note'])
    out=[]
    for m in meta:
        u=dict(m);vs=[]
        for v in m['variants']:
            k=('unit',m['id'],v['vid'])
            if k not in cur:vs.append(dict(v,status='planned' if v.get('planned') else 'missing'));continue
            i,e=cur[k];shape,anchors=compile_shape(e['trace'])
            vs.append(dict(v,shape=shape,anchors=anchors,src=e['src'],trace_event=i,traced_by=e['by'],status=stat[k],notes=flags.get(k,[])))
        u['variants']=vs;out.append(u)
    with open(f'{ROOT}/data/units.jsonl','w') as f:
        for u in out:f.write(json.dumps(u,ensure_ascii=False)+'\n')
    PR={2:['brief-forms','written-by-sound'],11:['circle-single-curve'],12:['circle-single-straight'],14:['circle-between-angle'],15:['circle-no-angle'],16:['omit-obscure-vowel'],17:['circle-same-straights'],18:['circle-opposite-curves'],23:['brief-forms'],26:['blend-ted-ded-det'],27:['blend-men-mem'],29:['brief-forms']}
    wm=load('data/words.meta.jsonl') if os.path.exists(f'{ROOT}/data/words.meta.jsonl') else [];wout=[]
    for w in wm:
        k=('word',w['id'],w['id']);r=dict(w);r['rules']=PR.get(w['intro']['para'],[])
        if k in cur:
            i,e=cur[k];shape,anchors=compile_shape(e['trace'],join=14 if str(e['src'].get('source','')).startswith('book') else 0,order=True);r.update(shape=shape,anchors=anchors,src=e['src'],trace_event=i,traced_by=e['by'],status=stat[k],notes=flags.get(k,[]))
        else:
            r['status']='missing'
            if 'src_hint' in r:r['src']=r['src_hint']
        wout.append(r)
    if wout:
        with open(f'{ROOT}/data/words.jsonl','w') as f:
            for r in wout:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    print('compiled',len(out),'units',len(wout),'words')
    if '--preview' in sys.argv:preview(out);preview_words(wout)
def preview(units):
    from PIL import Image,ImageDraw
    cells=[(u,v) for u in units for v in u['variants'] if 'shape' in v];C=6;cw,ch=300,190;rows=(len(cells)+C-1)//C
    W=Image.new('RGB',(C*cw,rows*ch),'white');d=ImageDraw.Draw(W)
    for n,(u,v) in enumerate(cells):
        gx,gy=(n%C)*cw,(n//C)*ch;src=v['src'];im=Image.open(f"{ROOT}/data/{src['crop']}").convert('RGB');cs=src['crop_scale']
        s=min(130/ max(im.size),3.0) if False else min(180/im.size[0],110/im.size[1],1.0);im2=im.resize((max(1,int(im.size[0]*s)),max(1,int(im.size[1]*s))))
        W.paste(im2,(gx+8,gy+24));k=s*cs;X0,Y0=src['bbox'][0],src['bbox'][1]
        for st in v['shape']['strokes']:
            ox=st['pts'][0][0]
        # overlay: redraw from relative pts back to absolute using first-point origin stored in trace event
        ev=[json.loads(l) for l in open(f'{ROOT}/data/events.jsonl')][v['trace_event']]
        for st in ev['trace']['strokes']:
            pts=[((x-X0)*k+gx+8,(y-Y0)*k+gy+24) for x,y in st['pts']]
            if st['dot']:d.ellipse([pts[0][0]-3,pts[0][1]-3,pts[0][0]+3,pts[0][1]+3],fill='red')
            else:
                d.line(pts,fill='red',width=1);d.ellipse([pts[0][0]-3,pts[0][1]-3,pts[0][0]+3,pts[0][1]+3],fill='green')
        d.text((gx+8,gy+4),v['vid'],fill='blue')
    W.save(f'{ROOT}/data/preview/units_overview.png');print('preview',W.size)

def preview_words(words,per=60,C=6):
    from PIL import Image,ImageDraw
    evs=[json.loads(l) for l in open(f'{ROOT}/data/events.jsonl')];ws=[w for w in words if 'shape' in w]
    for part in range(0,len(ws),per):
        cells=ws[part:part+per];cw,ch=280,150;rows=(len(cells)+C-1)//C;W=Image.new('RGB',(C*cw,rows*ch),'white');d=ImageDraw.Draw(W)
        for n,w in enumerate(cells):
            gx,gy=(n%C)*cw,(n//C)*ch;src=w['src'];im=Image.open(f"{ROOT}/data/{src['crop']}").convert('RGB');s=min((cw-12)/im.size[0],(ch-26)/im.size[1],1.0)
            im2=im.resize((max(1,int(im.size[0]*s)),max(1,int(im.size[1]*s))));W.paste(im2,(gx+6,gy+20));k=s*src['crop_scale'];X0,Y0=src['bbox'][0],src['bbox'][1]
            for st in evs[w['trace_event']]['trace']['strokes']:
                pts=[((x-X0)*k+gx+6,(y-Y0)*k+gy+20) for x,y in st['pts']]
                if st['dot']:d.ellipse([pts[0][0]-3,pts[0][1]-3,pts[0][0]+3,pts[0][1]+3],fill='red')
                else:d.line(pts,fill='red',width=1);d.ellipse([pts[0][0]-3,pts[0][1]-3,pts[0][0]+3,pts[0][1]+3],fill='green')
            d.text((gx+6,gy+4),w['id'],fill='blue')
        W.save(f"{ROOT}/data/preview/words_{part//per+1}.png")
    print('word previews',(len(ws)+per-1)//per)
if False:pass
if __name__=='__main__':main()
