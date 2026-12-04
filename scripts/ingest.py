"""Append annotation events exported from the review tool.  Usage: python3 scripts/ingest.py < pasted_events.jsonl   (then build, validate, make_review)"""
import os,sys,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));units=[json.loads(l) for l in open(f'{ROOT}/data/units.jsonl')]
keys={(u['id'],v['vid']) for u in units for v in u['variants']};n=0;bad=0
with open(f'{ROOT}/data/events.jsonl','a') as f:
    for l in sys.stdin:
        l=l.strip()
        if not l:continue
        try:e=json.loads(l);assert (e['id'],e['vid']) in keys and e['ev'] in('trace','status','flag') and e['by'].startswith('human:')
        except Exception as ex:bad+=1;print('skipped:',l[:80]);continue
        f.write(json.dumps(e,ensure_ascii=False)+'\n');n+=1
print('appended',n,'skipped',bad)
