"""Hand-checked unit boundaries for Grascii dictionary forms (made on spans.html).

Events (entity 'form', ev 'span' or 'flag') arrive in data/inbox/*.jsonl like every other annotation. They are kept in their own
append-only file, data/grascii/span-events.jsonl, and compiled into data/grascii/spans.gold.jsonl: the latest span per form,
dropped again if a later flag says the form is wrong.
"""
import os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, 'data', 'grascii')
_forms = None


def forms():
    global _forms
    if _forms is None:
        _forms = {}
        p = os.path.join(G, 'anniversary.jsonl')
        if os.path.exists(p):
            for l in open(p, encoding='utf-8'):
                r = json.loads(l)
                _forms[r['id']] = dict(word=r['word'], grascii=r['grascii'], tokens=[t for t in r['tokens'] if t not in ("'", '^')])
    return _forms


def form_ok(e):
    """Is this a well-formed human span/flag event for a known form whose units match the label?"""
    F = forms()
    try:
        if e.get('entity') != 'form' or e['ev'] not in ('span', 'flag') or not str(e['by']).startswith('human:') or e['id'] not in F or e.get('vid') != e['id']:
            return False
        if e['ev'] == 'flag':
            return isinstance(e.get('note'), str)
        sp = e['spans']
        if [s['unit'] for s in sp] != F[e['id']]['tokens']:
            return False
        prev = 0.0
        for s in sp:
            if abs(s['from'] - prev) > 1e-3 or s['to'] <= s['from']:
                return False
            prev = s['to']
        return abs(prev - 1) < 1e-3
    except Exception:
        return False


def append_events(new):
    """append to span-events.jsonl, skipping exact repeats (the same export uploaded twice). -> number added"""
    p = os.path.join(G, 'span-events.jsonl')
    seen = set()
    if os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            if l.strip():
                e = json.loads(l)
                seen.add((e['ev'], e['id'], e['by'], e['at']))
    n = 0
    os.makedirs(G, exist_ok=True)
    with open(p, 'a', encoding='utf-8') as f:
        for e in new:
            k = (e['ev'], e['id'], e['by'], e['at'])
            if k in seen:
                continue
            seen.add(k)
            f.write(json.dumps(e, ensure_ascii=False) + '\n')
            n += 1
    return n


def compile_gold():
    """latest event per form wins (a later flag removes the form from the gold set). -> number of gold forms"""
    p = os.path.join(G, 'span-events.jsonl')
    if not os.path.exists(p):
        return 0
    ev = [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
    ev.sort(key=lambda e: e['at'])
    state = {}
    for e in ev:
        state[e['id']] = e
    kind = {}
    q = os.path.join(G, 'span-queue.jsonl')
    if os.path.exists(q):
        for l in open(q, encoding='utf-8'):
            r = json.loads(l)
            kind[r['id']] = r.get('kind')
    F = forms()
    out = [dict(id=i, word=F[i]['word'], grascii=F[i]['grascii'], kind=kind.get(i), by=e['by'], at=e['at'], via=e.get('via'), spans=e['spans'])
           for i, e in sorted(state.items()) if e['ev'] == 'span']
    with open(os.path.join(G, 'spans.gold.jsonl'), 'w', encoding='utf-8') as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    return len(out)
