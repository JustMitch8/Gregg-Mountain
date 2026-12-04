"""Apply manual-derived rules, directions, intro paragraphs and composition decisions to data/units.meta.jsonl. Run after seed.py (idempotent)."""
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));P=f'{ROOT}/data/units.meta.jsonl'
M=[json.loads(l) for l in open(P)];by={m['id']:m for m in M}
D=lambda travel=None,rotation=None,deep=None,src=None:dict(travel=travel,rotation=rotation,deep_end=deep,source=src)
R=lambda *a:list(a)
# rules, direction per variant, intro paragraph
for u in('k','g'):by[u]['rules']=R('dir-forward','curve-depth','kr-gl-combinations');by[u]['variants'][0]['direction']=D('ltr',None,'end','U1 para 3')
for u in('r','l'):by[u]['rules']=R('dir-forward','curve-depth','kr-gl-combinations','r-after-vowel');by[u]['variants'][0]['direction']=D('ltr',None,'start','U1 para 3')
for u in('n','m'):by[u]['rules']=R('dir-forward');by[u]['variants'][0]['direction']=D('ltr',None,None,'U1 para 3')
for u in('t','d'):by[u]['rules']=R('dir-forward','line-length');by[u]['variants'][0]['direction']=D('ltr-up',None,None,'U1 para 3')
by['th']['rules']=R('dir-forward','th-shape','th-select');by['th']['intro']=dict(unit=2,para=22)
by['th']['variants'][0].update(context='rule:th-select left motion (before/after o, r, l)',direction=D('ltr-up','left','start','U2 para 22'))
by['th']['variants'][1].update(context='rule:th-select right motion (all other cases)',direction=D('ltr-up','right',None,'U2 para 22'))
for u,deep in(('p','end'),('b','end'),('f','start'),('v','start')):by[u]['rules']=R('dir-down','downward-proportions','pr-pl-br-bl');by[u]['variants'][0]['direction']=D('down',None,deep,'U4 para 35');by[u]['intro']=dict(unit=4,para=35)
for u in('ch','j','sh'):by[u]['rules']=R('dir-down','downward-proportions');by[u]['variants'][0]['direction']=D('down',None,None,'U4 para 35');by[u]['intro']=dict(unit=4,para=35)
by['s']['rules']=R('dir-down','downward-proportions','s-select');by['s']['intro']=dict(unit=4,para=35)
by['s']['variants'][0]['direction']=D('down','left','end','U4 para 35');by['s']['variants'][1]['direction']=D('down','right','start','U4 para 35')
by['s']['variants'][0]['context']='rule:s-select left s (before/after p,b,r,l; after t,d,n,m,o)';by['s']['variants'][1]['context']='rule:s-select right s (all other cases)'
by['h']['rules']=R('written-by-sound','brief-forms');by['h']['intro']=dict(unit=1,para=3)
for u in('k','g','r','l','n','m','t','d'):by[u]['intro']=dict(unit=1,para=3)
# circles and composite vowels: counterclockwise when standalone
for u in('a','e'):
    by[u]['rules']=R('vowel-groups','circle-standalone','circle-single-curve','circle-single-straight','circle-between-angle','circle-no-angle','circle-same-straights','circle-opposite-curves','circle-acute-loop','r-after-vowel')
    by[u]['variants'][0]['direction']=D(None,'ccw',None,'U1 para 3');by[u]['flags']=[];by[u]['intro']=dict(unit=1,para=3)
for u in('a-dot','a-dash','e-dot','e-dash'):
    by[u]['rules']=R('vowel-groups','vowel-marking','circle-standalone');by[u]['variants'][0]['direction']=D(None,'ccw',None,'U1 para 3 (circle part)');by[u]['flags']=['mark-position-unverified'];by[u]['intro']=dict(unit=1,para=8)
for u in('mark-dot','mark-dash'):by[u]['rules']=R('vowel-marking');by[u]['flags']=['mark-position-unverified'];by[u]['intro']=dict(unit=1,para=8)
by['mark-dot']['rules']=R('vowel-marking','brief-forms')
by['o']['rules']=R('o-hook');by['o']['intro']=dict(unit=7,para=65);by['o']['composition_note']='Lower half of the small ellipse (U7 para 65).'
by['oo']['rules']=R('oo-hook');by['oo']['intro']=dict(unit=10,para=91);by['oo']['composition_note']='Upper part of the small ellipse (U10 para 91).'
for u in('o-dot','o-dash'):by[u]['rules']=R('o-hook','vowel-marking');by[u]['intro']=dict(unit=7,para=65);by[u]['flags']=['mark-position-unverified']
for u in('oo-dot','oo-dash'):by[u]['rules']=R('oo-hook','vowel-marking');by[u]['intro']=dict(unit=10,para=91);by[u]['flags']=['mark-position-unverified']
for u in('ng','nk'):by[u]['intro']=dict(unit=12,para=105)
# diphthongs: composed in sounded order, except the broken circle
for u,parts in(('diph-u',['e-dash','oo-dash']),('diph-ow',['a-dot','oo-dash']),('diph-oi',['o-dot','e-dash'])):
    by[u].update(compositional=True,parts=parts,composition_note='Joined in sounded order (U13 para 112). The join is smooth, so the compiled shape is a blend of the parts, not a literal concatenation.',rules=R('diphthongs'),intro=dict(unit=13,para=112))
by['diph-i'].update(compositional=False,rules=R('diphthongs','circle-same-straights'),intro=dict(unit=13,para=112),composition_note='The broken circle: a large circle with an indentation. It resembles a-dot + e-dash but is a distinct sign, and it is treated as a circle for joining (U13 para 112).')
for u in('ten-den','tem-dem'):by[u]['intro']=dict(unit=19,para=153)
for u in('ent-end','emt-emd'):by[u]['intro']=dict(unit=16,para=133)
for u in('def-tive','jent-pent'):by[u]['intro']=dict(unit=17,para=140)
# planned variants (shape to be traced from word plates) and the -ing dot
if not any(v['vid']=='o.mod' for v in by['o']['variants']):by['o']['variants'].append(dict(vid='o.mod',context='rule:o-hook slant modified before n, m, r, l (U7 para 67)',planned=True))
if not any(v['vid']=='oo.under' for v in by['oo']['variants']):by['oo']['variants'].append(dict(vid='oo.under',context='rule:oo-hook turned under after n, m; after k/g before r/l (U10 para 94)',planned=True))
if 'ing' not in by:M.append(dict(schema=1,id='ing',label='-ing',kind='affix',ipa=['ɪŋ'],parts=['mark-dot'],compositional=True,composition_note='A dot at the end of the word (U1 para 3).',intro=dict(unit=1,para=3),rules=['brief-forms'],flags=[],variants=[dict(vid='ing',context='dot at the end of the word',planned=True)]))
open(P,'w').write('\n'.join(json.dumps(m,ensure_ascii=False) for m in M)+'\n');print('patched',len(M),'units')
