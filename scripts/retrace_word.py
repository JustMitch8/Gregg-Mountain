"""Re-trace one word from the book page with the continuous-pen tracer.

  python scripts/retrace_word.py day:full 5 350 724            # prints the event
  python scripts/retrace_word.py day:full 5 350 724 --write    # appends it to data/events.jsonl and rewrites the crop

The last two numbers are any point ON (or very near) the correct outline, in page pixels
(the page image is data/sources/book5000/p05.png for page 5).  Use this for 'wrong snippet' flags.
"""
import sys,os,json,datetime,re
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import trace_v2 as T,scipy.ndimage as nd
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def seed_hint(g,seed,gap=3,reach=70):
    a=g<175;sx,sy=int(seed[0]),int(seed[1]);y0,y1,x0,x1=sy-reach,sy+reach,sx-reach*2,sx+reach*3
    sub=a[y0:y1,x0:x1];Lb,n=nd.label(nd.binary_dilation(sub,iterations=3),structure=np.ones((3,3),int))
    ys,xs=np.nonzero(sub);d=np.hypot(xs-(sx-x0),ys-(sy-y0));k=d.argmin();lab=Lb[ys[k],xs[k]]
    grp=nd.binary_dilation(Lb==lab,iterations=gap);pts=[]
    for j in set(np.unique(Lb[grp&(Lb>0)])):
        yy,xx=np.nonzero((Lb==j)&sub);pts+=list(zip(xx[::2]+x0,yy[::2]+y0))
    return np.array(pts,float)
def main():
    a=[x for x in sys.argv[1:] if not x.startswith('--')];wid,pg,x,y=a[0],int(a[1]),float(a[2]),float(a[3])
    g=T.page(f'{ROOT}/data/sources/book5000/p{pg:02d}.png');S=T.trace_word(g,[dict(pts=seed_hint(g,(x,y)).tolist(),dot=False)])
    if not S:sys.exit('no outline found near that point')
    P=np.vstack([np.array(s['pts']) for s in S]);fn=f"sources/words/{re.sub(r'[^a-z0-9]+','_',wid)}.png"
    bb=[int(P[:,0].min()-230),int(P[:,1].min()-20),int(P[:,0].max()+35),int(P[:,1].max()+20)]
    ev=dict(ev='trace',schema=1,entity='word',id=wid,vid=wid,by='auto:wordseed-v2',at=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            src=dict(source=f'book5000-p{pg:02d}',sha256='',bbox=bb,crop=fn,crop_scale=4),trace=dict(frame='image-px',strokes=S))
    for l in open(f'{ROOT}/data/events.jsonl'):
        e=json.loads(l)
        if e.get('ev')=='trace' and e['src']['source']==ev['src']['source']:ev['src']['sha256']=e['src']['sha256'];break
    if '--write' in sys.argv:
        im=Image.open(f'{ROOT}/data/sources/book5000/p{pg:02d}.png').convert('L').crop(tuple(bb));im=im.resize((im.size[0]*4,im.size[1]*4),Image.LANCZOS);im.save(f'{ROOT}/data/{fn}')
        open(f'{ROOT}/data/events.jsonl','a',encoding='utf-8').write(json.dumps(ev,ensure_ascii=False)+'\n');print('appended trace for',wid,'and rewrote',fn)
    else:print(json.dumps(ev)[:400],'...')
main()
