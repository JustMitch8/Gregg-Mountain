"""One-off / idempotent: normalise duplicate points in human trace events already in data/events.jsonl (e.g. appended by hand)."""
import os,sys,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from _clean import clean
P=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'data','events.jsonl');n=b=a=0;out=[]
for l in open(P,encoding='utf-8'):
    if not l.strip():continue
    e=json.loads(l)
    if e['ev']=='trace' and str(e['by']).startswith('human:') and 'cleaned' not in e['trace']:
        before=sum(len(s['pts']) for s in e['trace']['strokes']);e=clean(e);n+=1;b+=before;a+=sum(len(s['pts']) for s in e['trace']['strokes'])
    out.append(json.dumps(e,ensure_ascii=False))
open(P,'w',encoding='utf-8').write('\n'.join(out)+'\n');print('compacted',n,'traces:',b,'->',a,'points')
