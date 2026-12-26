#!/usr/bin/env python3
"""Turn data/grascii/traces.jsonl(.gz) into training sequences for the trace -> units model.

  python scripts/ml/prepare_dataset.py --traces data/grascii/traces.jsonl.gz --out ml_data.pkl [--min-score 0.6] [--all-strokes]

One example per form: a pen path resampled at equal arc length (so frame i ~ position along the pen path) with 8 features per
point, and the unit tokens as the target. Dots and the '^' marks are not targets (a dot is not part of the outline; '^' is the pen lift).
By default only single-stroke forms are used: for forms with several strokes the order of the pieces is not verified yet
(align_ctc.py settles it later, trying the orders and keeping the most likely one).

Splits never leak: forms are grouped (same first five letters = same word family; identical Grascii = identical outline) and
whole groups go to train / val / test (80 / 10 / 10).
"""
import os, sys, json, gzip, math, hashlib, pickle, argparse, collections
import numpy as np

FEATURES = ['x', 'y', 'cos', 'sin', 'turn', 'arc', 'lift', 'log_extent', 'x_abs', 'y_abs', 'arc_abs', 'dot_dist', 'n_dots']
# x..log_extent: shape of the path scaled to the word (as before). x_abs, y_abs, arc_abs: the same in real size (dictionary pixels / 80),
# so 'long vs short' (B/P, T/D, S/SS) can be told apart. dot_dist, n_dots: where the dots are (the dot is the only difference between A and A&').
STEPS = 96          # resampling: this many points per word-extent of path (finer than 64, so small circles keep enough frames)
SKIP_TOKENS = {"'", '^'}


def open_any(p):
    return gzip.open(p, 'rt', encoding='utf-8') if p.endswith('.gz') else open(p, encoding='utf-8')


def resample(P, step):
    P = np.asarray(P, float)
    if len(P) < 2:
        return P
    seg = np.hypot(*np.diff(P, axis=0).T)
    keep = np.r_[True, seg > 1e-6]
    P = P[keep]
    seg = np.hypot(*np.diff(P, axis=0).T)
    cum = np.r_[0, np.cumsum(seg)]
    n = max(int(round(cum[-1] / step)) + 1, 2)
    t = np.linspace(0, cum[-1], n)
    return np.c_[np.interp(t, cum, P[:, 0]), np.interp(t, cum, P[:, 1])]


def features(strokes, dots=(), pen_order=None):
    """strokes: list of point lists (no dots). -> (T, 8) float32 array, plus the stroke index of every frame"""
    allp = np.vstack([np.asarray(s, float) for s in strokes])
    lo, hi = allp.min(0), allp.max(0)
    ext = float(max((hi - lo).max(), 1.0))
    c = (lo + hi) / 2
    step = 1.0 / STEPS
    seqs, owner = [], []
    for k, s in enumerate(strokes if pen_order is None else [strokes[i] for i in pen_order]):
        q = resample((np.asarray(s, float) - c) / ext, step)
        seqs.append(q)
        owner += [k] * len(q)
    P = np.vstack(seqs)
    T = len(P)
    d = np.zeros_like(P)
    d[1:-1] = P[2:] - P[:-2]
    d[0] = P[1] - P[0]
    d[-1] = P[-1] - P[-2]
    n = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)
    cos, sin = d[:, 0] / n, d[:, 1] / n
    ang = np.arctan2(sin, cos)
    turn = np.r_[0, np.diff(np.unwrap(ang))] / math.pi
    lift = np.zeros(T)
    pos = 0
    for q in seqs[:-1]:
        pos += len(q)
        lift[pos] = 1.0                     # first point after a pen lift
    cum = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    arc = cum / max(cum[-1], 1e-9)
    logext = np.full(T, math.log(ext / 80.0))
    scale = ext / 80.0
    if len(dots):
        D = (np.asarray(dots, float) - c) / ext
        dd = np.min(np.hypot(P[:, None, 0] - D[None, :, 0], P[:, None, 1] - D[None, :, 1]), axis=1)
        dd = np.clip(dd, 0, 1)
    else:
        dd = np.ones(T)
    X = np.c_[P[:, 0], P[:, 1], cos, sin, np.clip(turn, -1, 1), arc, lift, logext,
              P[:, 0] * scale, P[:, 1] * scale, arc * cum[-1] * scale, dd, np.full(T, float(len(dots)))].astype(np.float32)
    return X, np.array(owner)


def groups(rows):
    """union-find over word families and identical outlines -> group id per row"""
    parent = list(range(len(rows)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    first = {}
    for i, r in enumerate(rows):
        for key in (('f', r['word'].lower()[:5]), ('g', r['grascii'])):
            if key in first:
                union(i, first[key])
            else:
                first[key] = i
    return [find(i) for i in range(len(rows))]


def split_of(group_id, rows):
    h = int(hashlib.md5(str(rows[group_id]['id']).encode()).hexdigest(), 16) % 10
    return 'test' if h == 0 else ('val' if h == 1 else 'train')


def build(traces, min_score=0.6, all_strokes=False):
    rows = [json.loads(l) for l in open_any(traces)]
    vocab = collections.Counter(t for r in rows for t in r['tokens'] if t not in SKIP_TOKENS)
    itos = ['<blank>'] + sorted(vocab)
    stoi = {t: i for i, t in enumerate(itos)}
    gid = groups(rows)
    data = {'train': [], 'val': [], 'test': []}
    skipped = collections.Counter()
    for r, g in zip(rows, gid):
        body = [s['pts'] for s in r['strokes'] if not s['dot']]
        if not body:
            skipped['no strokes'] += 1; continue
        if r['qa']['score'] < min_score:
            skipped['low score'] += 1; continue
        if len(body) > 1 and not all_strokes:
            skipped['multi-stroke'] += 1; continue
        y = [stoi[t] for t in r['tokens'] if t not in SKIP_TOKENS]
        if not y:
            skipped['no tokens'] += 1; continue
        X, owner = features(body, [q['pts'][0] for q in r['strokes'] if q['dot']])
        if len(X) < len(y) * 2:
            skipped['too short for CTC'] += 1; continue
        data[split_of(g, rows)].append(dict(id=r['id'], word=r['word'], grascii=r['grascii'], x=X, y=y, strokes=len(body), score=r['qa']['score']))
    return dict(data=data, itos=itos, features=FEATURES, skipped=dict(skipped), n_rows=len(rows), groups=len(set(gid)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--traces', required=True)
    ap.add_argument('--out', default='ml_data.pkl')
    ap.add_argument('--min-score', type=float, default=0.6)
    ap.add_argument('--all-strokes', action='store_true')
    a = ap.parse_args()
    d = build(a.traces, a.min_score, a.all_strokes)
    pickle.dump(d, open(a.out, 'wb'), protocol=4)
    n = {k: len(v) for k, v in d['data'].items()}
    T = [len(e['x']) for v in d['data'].values() for e in v]
    L = [len(e['y']) for v in d['data'].values() for e in v]
    print(f"{d['n_rows']} forms in {d['groups']} groups -> {n}; skipped {d['skipped']}")
    print(f"vocab {len(d['itos']) - 1} tokens | frames per form median {int(np.median(T))} max {max(T)} | tokens per form median {int(np.median(L))} max {max(L)}")


if __name__ == '__main__':
    main()
