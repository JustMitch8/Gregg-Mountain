#!/usr/bin/env python3
"""Trace -> units model: reads a pen path, writes the Grascii unit sequence, and finds where each unit starts and ends.

Three steps (run in this order; on a free Colab GPU the whole thing takes well under an hour):

  python scripts/ml/train_path_ctc.py train  --traces grascii-traces.jsonl.gz --out run1 [--smoke]
      CTC training: unit sequence from the path, no boundaries needed. Prints token error rate (TER) and exact-match on val/test.
  python scripts/ml/train_path_ctc.py align  --traces grascii-traces.jsonl.gz --out run1
      Forced alignment of every form with the trained model -> run1/spans_stage1.jsonl (centres reliable, edges approximate)
      and run1/frames_stage1.pkl (one unit label per path point).
  python scripts/ml/train_path_ctc.py stage2 --traces grascii-traces.jsonl.gz --out run1 [--rounds 3]
      Retrains as a frame classifier on those labels, re-segments, repeats -> run1/spans_stage2.jsonl (sharp boundaries).

Boundary quality cannot be measured from the labels (the dataset has no boundaries). Score spans files against the words you checked by hand
with scripts/ml/eval_spans.py, and teach stage 2 with them: stage2 --gold data/grascii/spans.gold.jsonl (about 70% of the checked words teach
the model, the other 30% are held back and scored after every round).
Look at a few words: python scripts/ml/train_path_ctc.py show --out run1 --words hurry,tree
Needs PyTorch (GPU optional), numpy.
"""
import os, sys, json, time, pickle, argparse, math, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import align as A  # noqa: E402
import prepare_dataset as P  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence  # noqa: E402

DEV = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
NF = len(P.FEATURES)


class PathNet(nn.Module):
    def __init__(self, n_out, hidden=128, layers=3, drop=0.2):
        super().__init__()
        self.conv = nn.Sequential(nn.Conv1d(NF, 64, 5, padding=2), nn.GELU(), nn.Conv1d(64, hidden, 5, padding=2), nn.GELU())
        self.rnn = nn.GRU(hidden, hidden, layers, batch_first=True, bidirectional=True, dropout=drop if layers > 1 else 0)
        self.drop = nn.Dropout(drop)
        self.out = nn.Linear(2 * hidden, n_out)

    def forward(self, x, lens):
        h = self.conv(x.transpose(1, 2)).transpose(1, 2)
        packed = pack_padded_sequence(h, lens.cpu(), batch_first=True, enforce_sorted=False)
        o, _ = self.rnn(packed)
        o, _ = pad_packed_sequence(o, batch_first=True, total_length=x.size(1))
        return self.out(self.drop(o))                      # (B, T, n_out) logits


# ------------------------------------------------------------------ data
def load(args):
    if args.data and os.path.exists(args.data):
        d = pickle.load(open(args.data, 'rb'))
    else:
        d = P.build(args.traces, getattr(args, 'min_score', 0.6))
    if args.smoke:
        for k in d['data']:
            d['data'][k] = d['data'][k][:200 if k == 'train' else 50]
    return d


def pad_batch(examples, augment, rng):
    xs = [A.augment(e['x'], rng) if augment else e['x'] for e in examples]
    lens = [len(x) for x in xs]
    X = np.zeros((len(xs), max(lens), NF), np.float32)
    for i, x in enumerate(xs):
        X[i, :len(x)] = x
    return torch.from_numpy(X).to(DEV), torch.tensor(lens)


def batches(data, bs, shuffle, rng):
    idx = list(range(len(data)))
    if shuffle:
        rng.shuffle(idx)
        chunks = [sorted(idx[i:i + bs * 40], key=lambda j: len(data[j]['x'])) for i in range(0, len(idx), bs * 40)]
        idx = [j for c in chunks for j in c]
        bl = [idx[i:i + bs] for i in range(0, len(idx), bs)]
        rng.shuffle(bl)
    else:
        idx = sorted(idx, key=lambda j: len(data[j]['x']))
        bl = [idx[i:i + bs] for i in range(0, len(idx), bs)]
    for b in bl:
        yield [data[j] for j in b]


# ------------------------------------------------------------------ evaluation
@torch.no_grad()
def logprobs(model, examples, bs=128):
    """-> {id: (T, V) numpy log-probs}"""
    model.eval()
    out = {}
    for i in range(0, len(examples), bs):
        ex = examples[i:i + bs]
        X, lens = pad_batch(ex, False, None)
        lp = F.log_softmax(model(X, lens), -1).cpu().numpy()
        for e, l in zip(ex, lp):
            out[e['id']] = l[:len(e['x'])]
    return out


def ctc_metrics(model, data):
    lp = logprobs(model, data)
    err = tot = exact = 0
    for e in data:
        hyp = A.greedy_decode(lp[e['id']])
        err += A.edit_distance(hyp, e['y'])
        tot += len(e['y'])
        exact += hyp == e['y']
    return dict(ter=round(err / max(tot, 1), 4), exact=round(exact / max(len(data), 1), 4))


# ------------------------------------------------------------------ step 1: CTC
def cmd_train(a):
    d = load(a)
    os.makedirs(a.out, exist_ok=True)
    itos = d['itos']
    rng = random.Random(a.seed)
    nrng = np.random.default_rng(a.seed)
    torch.manual_seed(a.seed)
    model = PathNet(len(itos), a.hidden, a.layers).to(DEV)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-2)
    train = d['data']['train']
    epochs = 2 if a.smoke else a.epochs
    steps = epochs * math.ceil(len(train) / a.bs)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=steps)
    print(f'{len(train)} train / {len(d["data"]["val"])} val / {len(d["data"]["test"])} test forms, {len(itos) - 1} tokens, '
          f'{sum(p.numel() for p in model.parameters()) / 1e6:.2f}M parameters, device {DEV}', flush=True)
    best = 9.0
    for ep in range(1, epochs + 1):
        model.train()
        t0, tot, n = time.time(), 0.0, 0
        for ex in batches(train, a.bs, True, rng):
            X, lens = pad_batch(ex, True, nrng)
            y = torch.tensor([t for e in ex for t in e['y']], dtype=torch.long)
            ylen = torch.tensor([len(e['y']) for e in ex])
            lp = F.log_softmax(model(X, lens), -1).transpose(0, 1)
            loss = F.ctc_loss(lp, y, lens, ylen, blank=0, zero_infinity=True)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            sched.step()
            tot += loss.item() * len(ex)
            n += len(ex)
        m = ctc_metrics(model, d['data']['val'])
        print(f'epoch {ep:3d}  loss {tot / n:.3f}  val TER {m["ter"]:.4f}  exact {m["exact"]:.3f}  {time.time() - t0:.0f}s', flush=True)
        if m['ter'] < best:
            best = m['ter']
            torch.save(dict(model=model.state_dict(), itos=itos, hidden=a.hidden, layers=a.layers, n_out=len(itos)), os.path.join(a.out, 'best_ctc.pt'))
    ck = torch.load(os.path.join(a.out, 'best_ctc.pt'), map_location=DEV)
    model.load_state_dict(ck['model'])
    for k in ('val', 'test'):
        print(k, ctc_metrics(model, d['data'][k]))
    pickle.dump(d, open(os.path.join(a.out, 'data.pkl'), 'wb'), protocol=4)


def load_model(a, stage):
    ck = torch.load(os.path.join(a.out, f'best_{stage}.pt'), map_location=DEV)
    m = PathNet(ck['n_out'], ck['hidden'], ck['layers']).to(DEV)
    m.load_state_dict(ck['model'])
    return m, ck['itos']


def write_spans(path, rows):
    with open(path, 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')


# ------------------------------------------------------------------ step 2: CTC forced alignment
def cmd_align(a):
    d = pickle.load(open(os.path.join(a.out, 'data.pkl'), 'rb')) if os.path.exists(os.path.join(a.out, 'data.pkl')) else load(a)
    model, itos = load_model(a, 'ctc')
    allx = [e for k in ('train', 'val', 'test') for e in d['data'][k]]
    lp = logprobs(model, allx)
    rows, frames, bad = [], {}, 0
    for e in allx:
        L = lp[e['id']]
        path = A.ctc_forced_align(L, e['y'])
        sp = A.ctc_spans(path, len(e['y']), len(L))
        fr = np.zeros(len(L), np.int64)
        for (s, t), tok in zip(sp, e['y']):
            fr[s:t] = tok
        frames[e['id']] = fr
        rows.append(dict(id=e['id'], word=e['word'], grascii=e['grascii'], frames=len(L),
                         spans=[dict(token=itos[tok], frames=[int(s), int(t)], **dict(zip(('from', 'to'), A.spans_to_fractions([(s, t)], len(L))[0])))
                                for (s, t), tok in zip(sp, e['y'])]))
    write_spans(os.path.join(a.out, 'spans_stage1.jsonl'), rows)
    pickle.dump(frames, open(os.path.join(a.out, 'frames_stage1.pkl'), 'wb'))
    print(f'wrote {len(rows)} aligned forms to {a.out}/spans_stage1.jsonl')


# ------------------------------------------------------------------ step 3: frame classifier + re-segmentation
def frame_batch(ex, frames, augment, rng):
    X, lens = pad_batch(ex, augment, rng)
    Y = torch.full((len(ex), X.size(1)), -100, dtype=torch.long)
    for i, e in enumerate(ex):
        Y[i, :len(e['x'])] = torch.from_numpy(frames[e['id']])
    return X, lens, Y.to(DEV)


def cmd_stage2(a):
    d = pickle.load(open(os.path.join(a.out, 'data.pkl'), 'rb'))
    itos = d['itos']
    frames = pickle.load(open(os.path.join(a.out, 'frames_stage1.pkl'), 'rb'))
    rng = random.Random(a.seed)
    nrng = np.random.default_rng(a.seed)
    train, val = d['data']['train'], d['data']['val']
    allx = [e for k in ('train', 'val', 'test') for e in d['data'][k]]
    gold_fr, gold_eval, G = {}, [], None
    if a.gold and os.path.exists(a.gold):
        import gold as G
        tok2id = {t: k for k, t in enumerate(itos)}
        byid = {e['id']: e for e in allx}
        g_train, g_eval = G.split(G.load_gold(a.gold))
        for r in g_train:
            if r['id'] in byid:
                gold_fr[r['id']] = G.frames_from_spans(r['spans'], len(byid[r['id']]['x']), tok2id)
        gold_eval = [r for r in g_eval if r['id'] in byid]
        frames.update(gold_fr)                                         # the checked boundaries replace the machine-made ones
        train = train + [byid[i] for i in gold_fr] * max(a.gold_weight - 1, 0)
        print(f'hand-checked words: {len(gold_fr)} teach the model (x{a.gold_weight}), {len(gold_eval)} held back to score it', flush=True)
    model = PathNet(len(itos), a.hidden, a.layers).to(DEV)
    n_ep = 1 if a.smoke else a.epochs
    avg_lp = None                                          # running mean of the posteriors of all rounds so far (steadies the boundaries)
    for rnd in range(1, a.rounds + 1):
        opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-2)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=n_ep)   # decay to ~0 so the last epoch is not a noisy one
        for ep in range(1, n_ep + 1):
            model.train()
            t0, tot, n = time.time(), 0.0, 0
            for ex in batches(train, a.bs, True, rng):
                X, lens, Y = frame_batch(ex, frames, True, nrng)
                logits = model(X, lens)
                loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)), Y.reshape(-1), ignore_index=-100)
                opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(model.parameters(), 5.0)
                opt.step()
                tot += loss.item() * len(ex)
                n += len(ex)
            model.eval()
            with torch.no_grad():
                ok = cnt = 0
                for ex in batches(val, 128, False, rng):
                    X, lens, Y = frame_batch(ex, frames, False, None)
                    pr = model(X, lens).argmax(-1)
                    m = Y != -100
                    ok += int(((pr == Y) & m).sum())
                    cnt += int(m.sum())
            sched.step()
            print(f'round {rnd} epoch {ep}  loss {tot / n:.3f}  val frame acc vs previous labels {ok / max(cnt, 1):.4f}  {time.time() - t0:.0f}s', flush=True)
        lp = logprobs(model, allx)
        if avg_lp is None:
            avg_lp = lp
        else:
            avg_lp = {k: (avg_lp[k] * (rnd - 1) + lp[k]) / rnd for k in lp}
        lp = avg_lp
        moved = tot_b = 0
        rows = []
        for e in allx:
            sp = A.monotone_segmentation(lp[e['id']], e['y'])
            fr = np.zeros(len(e['x']), np.int64)
            for (s, t), tok in zip(sp, e['y']):
                fr[int(s):int(t)] = tok
            old = frames[e['id']]
            ch = np.flatnonzero(np.diff(old) != 0)
            nw = np.flatnonzero(np.diff(fr) != 0)
            if len(ch) == len(nw):
                moved += int((np.abs(ch - nw) > 2).sum())
            tot_b += len(nw)
            frames[e['id']] = gold_fr.get(e['id'], fr)
            rows.append(dict(id=e['id'], word=e['word'], grascii=e['grascii'], frames=len(fr),
                             spans=[dict(token=itos[tok], frames=[int(s), int(t)], **dict(zip(('from', 'to'), A.spans_to_fractions([(int(s), int(t))], len(fr))[0])))
                                    for (s, t), tok in zip(sp, e['y'])]))
        print(f'round {rnd}: {moved}/{tot_b} boundaries moved by more than 2 frames (falls towards 0 as it settles)', flush=True)
        if gold_eval:
            g = G.boundary_errors(rows, gold_eval)
            if g['boundaries']:
                print(f"round {rnd}: on {g['words']} held-back checked words the boundaries are a median {g['median']:.3f} of the path from yours; within 2%: {100 * g['within02']:.0f}%, within 5%: {100 * g['within05']:.0f}%", flush=True)
        write_spans(os.path.join(a.out, f'spans_{a.tag}.jsonl'), rows)
        torch.save(dict(model=model.state_dict(), itos=itos, hidden=a.hidden, layers=a.layers, n_out=len(itos)), os.path.join(a.out, f'best_{a.tag}.pt'))
    pickle.dump(frames, open(os.path.join(a.out, f'frames_{a.tag}.pkl'), 'wb'))
    print(f'wrote {a.out}/spans_{a.tag}.jsonl')


# ------------------------------------------------------------------ eyeball
def cmd_show(a):
    want = set(a.words.split(','))
    for fn in ('spans_stage1.jsonl', f'spans_{a.tag}.jsonl'):
        p = os.path.join(a.out, fn)
        if not os.path.exists(p):
            continue
        print('==', fn)
        for l in open(p, encoding='utf-8'):
            r = json.loads(l)
            if r['word'].lower() in want:
                print(f"{r['word']} {r['grascii']}  frames {r['frames']}")
                for s in r['spans']:
                    print(f"   {s['token']:4s} {s['from']:.2f}-{s['to']:.2f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['train', 'align', 'stage2', 'show'])
    ap.add_argument('--traces', default='grascii-traces.jsonl.gz')
    ap.add_argument('--data', default='')
    ap.add_argument('--out', default='run1')
    ap.add_argument('--epochs', type=int, default=60)
    ap.add_argument('--rounds', type=int, default=3)
    ap.add_argument('--bs', type=int, default=64)
    ap.add_argument('--lr', type=float, default=2e-3)
    ap.add_argument('--hidden', type=int, default=128)
    ap.add_argument('--layers', type=int, default=3)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--smoke', action='store_true', help='tiny run to check everything works')
    ap.add_argument('--words', default='hurry,tree')
    ap.add_argument('--gold', default='', help='hand-checked boundaries (data/grascii/spans.gold.jsonl): stage 2 learns from them and is scored on a held-back part')
    ap.add_argument('--gold-weight', type=int, default=8, help='how many times more the checked words count than the machine-made labels')
    ap.add_argument('--tag', default='stage2', help='name for the stage 2 outputs (spans_<tag>.jsonl ...)')
    a = ap.parse_args()
    {'train': cmd_train, 'align': cmd_align, 'stage2': cmd_stage2, 'show': cmd_show}[a.cmd](a)


if __name__ == '__main__':
    main()
