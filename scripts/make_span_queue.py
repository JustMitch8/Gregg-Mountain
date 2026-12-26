#!/usr/bin/env python3
"""Choose the words to check by hand and write the queue the boundary page (spans.html) reads.

  python scripts/make_span_queue.py --parquet train-00000-of-00001.parquet --traces grascii-traces.jsonl.gz \
      --stage1 run1/spans_stage1.jsonl --stage2 run1/spans_stage2.jsonl [--n-random 60 --n-targeted 140] [--exclude data/grascii/spans.gold.jsonl]

Two kinds of words go in the queue, mixed together so you cannot tell them apart:
  random    an unbiased sample: how good are the boundaries really?
  targeted  where the two model stages disagree, spans that look implausible (a circle taking over 30% of the word, a stroke under 4%),
            and the units the model finds hardest (TH, I, O, SH, V, U, ...), at least 10 words each.
Single-stroke forms only (the model's training set). Words already in --exclude are skipped.
Writes data/grascii/span-queue.jsonl and one small PNG per word in data/sources/grascii-words/.
"""
import os, sys, json, gzip, random, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import _miniparquet as MP

HARD = ['TH', 'I', 'O', 'SH', 'V', 'U', 'TN', 'F', 'E', 'J', "A&'", 'TD', 'SS', 'NG', 'NK', 'MN', 'LD', 'X', 'XS', 'A&E', 'PNT', 'DF', 'AU', 'OE', 'EU']


def opn(p):
    return gzip.open(p, 'rt', encoding='utf-8') if p.endswith('.gz') else open(p, encoding='utf-8')


def jl(p, want=None):
    out = {}
    for l in opn(p):
        r = json.loads(l)
        if want is None or r['id'] in want:
            out[r['id']] = r
    return out


def implaus(r):
    n = 0
    for s in r['spans']:
        L = s['to'] - s['from']
        if s['token'] in ('A', 'E') and L > 0.30:
            n += 1
        elif s['token'] not in ('A', 'E') and L < 0.04:
            n += 1
    return n


def shift(a, b):
    return max([abs(x['from'] - y['from']) for x, y in zip(a['spans'][1:], b['spans'][1:])] or [0])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--parquet', required=True); ap.add_argument('--traces', required=True)
    ap.add_argument('--stage1', required=True); ap.add_argument('--stage2', required=True)
    ap.add_argument('--n-random', type=int, default=60); ap.add_argument('--n-targeted', type=int, default=140)
    ap.add_argument('--seed', type=int, default=11); ap.add_argument('--exclude', default='')
    ap.add_argument('--out', default=os.path.join(ROOT, 'data', 'grascii', 'span-queue.jsonl'))
    ap.add_argument('--images', default=os.path.join(ROOT, 'data', 'sources', 'grascii-words'))
    a = ap.parse_args()
    S1, S2 = jl(a.stage1), jl(a.stage2)
    skip = set(json.loads(l)['id'] for l in open(a.exclude)) if a.exclude and os.path.exists(a.exclude) else set()
    ids = [i for i in sorted(S2) if i in S1 and i not in skip and 3 <= len(S2[i]['spans']) <= 8]
    rng = random.Random(a.seed)
    rand = rng.sample(ids, a.n_random)
    rest = [i for i in ids if i not in set(rand)]
    score = {i: 3 * min(shift(S1[i], S2[i]) / 0.2, 1) + min(implaus(S2[i]), 3) + rng.random() * 0.01 for i in rest}
    toks = {i: [s['token'] for s in S2[i]['spans']] for i in ids}
    chosen = []
    for t in HARD:
        have = sum(1 for i in chosen if t in toks[i])
        for i in sorted((i for i in rest if t in toks[i] and i not in chosen), key=lambda i: -score[i]):
            if have >= 10 or len(chosen) >= a.n_targeted:
                break
            chosen.append(i); have += 1
    for i in sorted((i for i in rest if i not in chosen), key=lambda i: -score[i]):
        if len(chosen) >= a.n_targeted:
            break
        chosen.append(i)
    want = set(rand) | set(chosen)
    T = jl(a.traces, want)
    lab = {}
    for l in open(os.path.join(ROOT, 'data', 'grascii', 'anniversary.jsonl'), encoding='utf-8'):
        r = json.loads(l)
        if r['id'] in want:
            lab[r['id']] = r
    imgs = MP.read(a.parquet)['image.bytes']
    os.makedirs(a.images, exist_ok=True)
    order = list(want); rng.shuffle(order)
    kind = {i: 'random' for i in rand}; kind.update({i: 'targeted' for i in chosen})
    with open(a.out, 'w', encoding='utf-8') as f:
        for i in order:
            t, l = T[i], lab[i]
            body = [s for s in t['strokes'] if not s['dot']]
            if len(body) != 1:
                continue
            fn = os.path.join(a.images, i.replace('/', '_') + '.png')
            open(fn, 'wb').write(imgs[l['row']])
            f.write(json.dumps(dict(id=i, word=l['word'], grascii=l['grascii'], tokens=[x['token'] for x in S2[i]['spans']], kind=kind[i], size=t['image'],
                                    image='data/sources/grascii-words/' + os.path.basename(fn), strokes=[dict(pts=s['pts'], dot=s['dot']) for s in t['strokes']],
                                    proposal=[dict(unit=s['token'], **{'from': s['from'], 'to': s['to']}) for s in S2[i]['spans']],
                                    proposal_stage1=[dict(unit=s['token'], **{'from': s['from'], 'to': s['to']}) for s in S1[i]['spans']]), ensure_ascii=False, separators=(',', ':')) + '\n')
    print(f'queue: {len(rand)} random + {len(chosen)} targeted = {len(want)} words -> {a.out}')
    print('tokens covered (targeted+random):', {t: sum(1 for i in want if t in toks[i]) for t in HARD[:12]})


if __name__ == '__main__':
    main()
