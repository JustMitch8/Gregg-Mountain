"""Compare our unit sequences with the Grascii labels. Writes data/reports/grascii-vs-ours.json / .md and data/grascii/proposed-units.jsonl.
Nothing in words.jsonl / words.meta.jsonl is changed; review the proposals, then apply them with patch_meta.py."""
import os,json,collections as C
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=f'{ROOT}/data'
G={};
for l in open(f'{D}/grascii/anniversary.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if '~' not in r['id']:G.setdefault(r['id'],r)
W=[json.loads(l) for l in open(f'{D}/words.jsonl',encoding='utf-8')]
VOW={'a','e','o','oo','diph-u','diph-ow','diph-oi','diph-i','a-dot','a-dash','e-dot','e-dash','o-dot','o-dash','oo-dot','oo-dash'}
def skel(u):return [x for x in u if x not in VOW and not x.startswith('mark')]
cat=C.defaultdict(list);prop=[]
for w in W:
    if w['form']!='full':continue
    k=w['id'].split(':')[0];ours=w.get('units')
    g=G.get(k)
    if not g:cat['not in dataset'].append(k);continue
    gu=g['units']
    if ours is None:c='we have no units yet'
    elif ours==gu:c='match'
    elif any(x.startswith('?') for x in gu):c='Grascii uses a unit we lack (%s)'%','.join(sorted({x for x in gu if x.startswith('?')}))
    elif skel(ours)==skel(gu):c='same consonants, vowels differ'
    else:c='consonants differ'
    cat[c].append((k,ours,g['grascii']))
    if c!='match':prop.append(dict(id=w['id'],ours=ours,grascii=g['grascii'],proposed_units=gu,reason=c))
n=sum(len(v) for v in cat.values());inds=sum(len(v) for kk,v in cat.items() if kk!='not in dataset')
summary={kk:len(v) for kk,v in sorted(cat.items(),key=lambda t:-len(t[1]))}
os.makedirs(f'{D}/reports',exist_ok=True)
json.dump(dict(full_words=n,in_dataset=inds,summary=summary,details={kk:v[:400] for kk,v in cat.items()}),open(f'{D}/reports/grascii-vs-ours.json','w'),indent=1)
with open(f'{D}/grascii/proposed-units.jsonl','w') as f:
    for p in prop:f.write(json.dumps(p)+'\n')
L=['# Grascii vs our unit sequences\n',f'{n} full-form words; {inds} are in the dataset ({100*inds//n}%). The dictionary leaves out many short, simple words.\n','| result | words |','|---|---|']
for kk,v in summary.items():L.append(f'| {kk} | {v} |')
for kk,v in cat.items():
    if kk in('match','not in dataset'):continue
    L.append(f'\n## {kk}\n')
    for k,o,g in v[:40]:L.append(f"- {k}: ours `{'-'.join(o) if o else '-'}` | Grascii `{g}`")
    if len(v)>40:L.append(f'- ... and {len(v)-40} more (see the json)')
L.append('\n## Not in the dataset\n');L.append(', '.join(cat['not in dataset']))
open(f'{D}/reports/grascii-vs-ours.md','w').write('\n'.join(L)+'\n')
print(json.dumps(summary,indent=1))
