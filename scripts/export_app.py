"""Write data/export/app-shapes.json: every traced unit variant and word as a path in the core app's 600x320 frame (centred at 300,170). Std-lib only."""
import os,sys,json,math,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from build import bez
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=f'{ROOT}/data';APP=6.5   # app units per canonical (alphabet-chart) pixel
load=lambda p:[json.loads(l) for l in open(p,encoding='utf-8') if l.strip()]
SJ=json.load(open(f'{D}/sources.json',encoding='utf-8'))
def resample(p,step):
    if len(p)<3:return p
    d=[0.0]
    for a,b in zip(p,p[1:]):d.append(d[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    if d[-1]<step:return [p[0],p[-1]]
    n=max(2,int(d[-1]/step)+1);out=[];j=0
    for k in range(n):
        t=d[-1]*k/(n-1)
        while j<len(d)-2 and d[j+1]<t:j+=1
        u=(t-d[j])/((d[j+1]-d[j]) or 1);out.append([p[j][0]+(p[j+1][0]-p[j][0])*u,p[j][1]+(p[j+1][1]-p[j][1])*u])
    return out
def conv(shape,source):
    s=SJ[source]['px_to_canonical']*APP;x0,y0,x1,y1=shape['bbox'];cx,cy=(x0+x1)/2,(y0+y1)/2;parts=[];dots=[]
    for st in shape['strokes']:
        pts=[[round((x-cx)*s+300,1),round((y-cy)*s+170,1)] for x,y in st['pts']]
        if st['dot']:dots.append([pts[0][0],pts[0][1],(st.get('progress') or [1])[0]])
        else:parts.append(bez([[round(a,1),round(b,1)] for a,b in resample(pts,8.0)]))
    return ' '.join(parts),dots
out={}
for u in load(f'{D}/units.jsonl'):
    for v in u['variants']:
        if 'shape' in v:d,dt=conv(v['shape'],v['src']['source']);out[v['vid']]=dict(kind='unit',unit=u['id'],label=u['label'],ipa=u.get('ipa',[]),intro=u.get('intro'),d=d,status=v['status'],**({'dots':dt} if dt else {}))
for w in load(f'{D}/words.jsonl'):
    if 'shape' in w:d,dt=conv(w['shape'],w['src']['source']);out[w['id']]=dict(kind='word',word=w['word'],form=w['form'],units=w.get('units',[]),intro=w.get('intro'),d=d,status=w['status'],**({'dots':dt} if dt else {}))
os.makedirs(f'{D}/export',exist_ok=True)
json.dump(dict(version=1,built=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),frame='app-600x320',shapes=out),open(f'{D}/export/app-shapes.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('exported',len(out),'shapes')

import sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
try:
    import mountain;mountain.main()
except BaseException as e:print('::warning::mountain not built:',e)
