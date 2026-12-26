"""Hand-checked boundaries (data/grascii/spans.gold.jsonl): load, split, turn into per-frame labels, and score a spans file against them.
Numpy only."""
import json, hashlib
import numpy as np


def load_gold(path):
    return [json.loads(l) for l in open(path, encoding='utf-8') if l.strip()]


def split(rows, eval_share=0.3):
    """Deterministic: ~30% of the checked words are held back to score the model (never trained on); the rest teach it."""
    tr, ev = [], []
    for r in rows:
        h = int(hashlib.md5(r['id'].encode()).hexdigest(), 16) % 100
        (ev if h < eval_share * 100 else tr).append(r)
    return tr, ev


def tok(s):
    return s.get('unit') if 'unit' in s else s.get('token')


def frames_from_spans(spans, T, tok2id):
    """one unit id per path point: boundary k sits at point round(from_k*(T-1))"""
    cuts = [0] + [int(round(s['from'] * (T - 1))) for s in spans[1:]] + [T]
    for k in range(1, len(cuts)):                       # every unit keeps at least one point
        cuts[k] = max(cuts[k], cuts[k - 1] + 1)
    cuts[-1] = T
    fr = np.zeros(T, np.int64)
    for k, s in enumerate(spans):
        fr[cuts[k]:cuts[k + 1]] = tok2id[tok(s)]
    return fr


def boundary_errors(pred_rows, gold_rows, only_kind=None):
    """error of every inner boundary, as a fraction of the pen path. pred_rows / gold_rows: dicts with 'id' and 'spans'."""
    P = {r['id']: r for r in pred_rows}
    errs, words, wrong_seq = [], 0, 0
    per_tok = {}
    for g in gold_rows:
        if only_kind and g.get('kind') != only_kind:
            continue
        p = P.get(g['id'])
        if p is None:
            continue
        if [tok(s) for s in p['spans']] != [tok(s) for s in g['spans']]:
            wrong_seq += 1
            continue
        words += 1
        for k in range(1, len(g['spans'])):
            e = abs(p['spans'][k]['from'] - g['spans'][k]['from'])
            errs.append(e)
            per_tok.setdefault((tok(g['spans'][k - 1]), tok(g['spans'][k])), []).append(e)
    e = np.array(errs) if errs else np.zeros(0)
    out = dict(words=words, boundaries=len(e), skipped_unit_mismatch=wrong_seq)
    if len(e):
        out.update(median=float(np.median(e)), p90=float(np.percentile(e, 90)), within02=float((e <= 0.02).mean()), within05=float((e <= 0.05).mean()), mean=float(e.mean()))
        out['worst_pairs'] = sorted(((k, round(float(np.mean(v)), 3), len(v)) for k, v in per_tok.items() if len(v) >= 3), key=lambda t: -t[1])[:6]
    return out
