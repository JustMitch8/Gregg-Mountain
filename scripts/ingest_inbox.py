"""Merge annotation exports from data/inbox/*.jsonl into data/events.jsonl (append-only), then move them to data/inbox/processed/."""
import os,sys,json,glob,shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=f'{ROOT}/data'
load=lambda p:[json.loads(l) for l in open(p,encoding='utf-8') if l.strip()]
keys={('unit',u['id'],v['vid']) for u in load(f'{D}/units.meta.jsonl') for v in u['variants']}|{('word',w['id'],w['id']) for w in load(f'{D}/words.meta.jsonl')}
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from _clean import clean
files=sorted(f for f in glob.glob(f'{D}/inbox/*.jsonl'));n=bad=0
os.makedirs(f'{D}/inbox/processed',exist_ok=True)
with open(f'{D}/events.jsonl','a',encoding='utf-8') as out:
    for fp in files:
        for l in open(fp,encoding='utf-8'):
            l=l.strip()
            if not l:continue
            try:
                e=json.loads(l);assert e['ev'] in('trace','status','flag') and str(e['by']).startswith('human:') and (e.get('entity','unit'),e['id'],e['vid']) in keys
                if e['ev']=='trace':assert e['trace']['strokes'] and all(s['pts'] for s in e['trace']['strokes']) and all(k in e['src'] for k in('source','bbox','crop','crop_scale'))
            except Exception:bad+=1;print('skipped:',l[:100]);continue
            if e['ev']=='trace':e=clean(e)
            out.write(json.dumps(e,ensure_ascii=False)+'\n');n+=1
        shutil.move(fp,f'{D}/inbox/processed/'+os.path.basename(fp))
print('inbox files',len(files),'appended',n,'skipped',bad)
