"""Validate data files: JSON Schema + referential checks. Exit code 1 on problems."""
import os,json,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bad=[]
def load(p):return [json.loads(l) for l in open(f'{ROOT}/{p}') if l.strip()]
try:
    import jsonschema;us=json.load(open(f'{ROOT}/data/schema/unit.schema.json'));es=json.load(open(f'{ROOT}/data/schema/event.schema.json'))
    chk=lambda o,s,w:[bad.append(f'{w}: {e.message}') for e in jsonschema.Draft202012Validator(s).iter_errors(o)]
except ImportError:
    chk=lambda o,s,w:None;print('jsonschema not installed: structural checks skipped')
units=load('data/units.jsonl');rules={r['id'] for r in load('data/rules.jsonl')};events=load('data/events.jsonl');ids={u['id'] for u in units}
for u in units:
    chk(u,us if 'us' in dir() else None,u['id'])
    for p in u['parts']:
        if p not in ids:bad.append(f"{u['id']}: part '{p}' is not a unit")
    for r_ in u.get('rules',[]):
        if r_ not in rules:bad.append(f"{u['id']}: unknown rule '{r_}'")
    if u['compositional'] is True and not u['parts']:bad.append(f"{u['id']}: compositional but no parts")
    vids=[v['vid'] for v in u['variants']]
    if len(vids)!=len(set(vids)):bad.append(f"{u['id']}: duplicate variant ids")
    for v in u['variants']:
        if v['status']=='missing':bad.append(f"{u['id']}/{v['vid']}: no trace")
        elif v['status']=='planned':continue
        elif not os.path.exists(f"{ROOT}/data/{v['src']['crop']}"):bad.append(f"{u['id']}/{v['vid']}: crop file missing")
words=load('data/words.jsonl') if os.path.exists(f'{ROOT}/data/words.jsonl') else [];wids=set();nm=0
for w in words:
    if w['id'] in wids:bad.append(f"word {w['id']}: duplicate id")
    wids.add(w['id'])
    for un in (w.get('units') or []):
        if un not in ids:bad.append(f"word {w['id']}: unknown unit '{un}'")
    for r_ in w.get('rules',[]):
        if r_ not in rules:bad.append(f"word {w['id']}: unknown rule '{r_}'")
    if w['status']=='missing':nm+=1
    elif not os.path.exists(f"{ROOT}/data/{w.get('src',{}).get('crop','')}"):bad.append(f"word {w['id']}: crop missing")
print(len(words),'words,',nm,'without a trace (crop provided for hand tracing)')
vkeys={(u['id'],v['vid']) for u in units for v in u['variants']}|{(w['id'],w['id']) for w in words}
for i,e in enumerate(events):
    chk(e,es if 'es' in dir() else None,f'event {i}')
    if (e['id'],e['vid']) not in vkeys:bad.append(f"event {i}: unknown unit/variant {e['id']}/{e['vid']}")
print(len(units),'units,',len(events),'events,',len(bad),'problems')
[print(' -',b) for b in bad[:30]];sys.exit(1 if bad else 0)
