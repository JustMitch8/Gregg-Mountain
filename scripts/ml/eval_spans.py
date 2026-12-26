#!/usr/bin/env python3
"""How good are the model's unit boundaries? Score spans files against the words you checked by hand.

  python scripts/ml/eval_spans.py --gold data/grascii/spans.gold.jsonl --pred run1/spans_stage1.jsonl run1/spans_stage2.jsonl [--eval-only]

Error = distance between the model's boundary and yours, as a fraction of the pen path (0.02 = 2% of the word's length).
'random only' uses just the unbiased sample of words, so it is the honest number; 'all' also includes the words picked because they looked doubtful.
--eval-only scores just the 30% of checked words that retraining never sees (use this after training with --gold).
"""
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gold as G


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--gold', required=True); ap.add_argument('--pred', nargs='+', required=True); ap.add_argument('--eval-only', action='store_true')
    a = ap.parse_args()
    rows = G.load_gold(a.gold)
    if a.eval_only:
        rows = G.split(rows)[1]
    print(f'{len(rows)} checked words ({sum(1 for r in rows if r.get("kind") == "random")} random, {sum(1 for r in rows if r.get("kind") == "targeted")} targeted)')
    for p in a.pred:
        pred = [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
        for label, kind in (('random only', 'random'), ('all', None)):
            r = G.boundary_errors(pred, rows, kind)
            if not r['boundaries']:
                print(f'{os.path.basename(p):28s} {label:12s} no comparable words'); continue
            print(f"{os.path.basename(p):28s} {label:12s} {r['words']:3d} words {r['boundaries']:4d} boundaries | median {r['median']:.3f}  90th pct {r['p90']:.3f} | within 2%: {100 * r['within02']:.0f}%  within 5%: {100 * r['within05']:.0f}%")
        if r['boundaries'] and r.get('worst_pairs'):
            print('   least accurate joins (units, mean error, n):', r['worst_pairs'])


if __name__ == '__main__':
    main()
