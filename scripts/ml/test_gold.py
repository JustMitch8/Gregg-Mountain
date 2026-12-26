"""python scripts/ml/test_gold.py   (numpy only)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gold as G
tok2id = {'A': 1, 'B': 2, 'K': 3}
gs = [dict(unit='A', **{'from': 0.0, 'to': 0.3}), dict(unit='B', **{'from': 0.3, 'to': 0.7}), dict(unit='K', **{'from': 0.7, 'to': 1.0})]
fr = G.frames_from_spans(gs, 101, tok2id)
assert len(fr) == 101 and fr[0] == 1 and fr[29] == 1 and fr[30] == 2 and fr[69] == 2 and fr[70] == 3 and fr[100] == 3, fr
assert set(fr) == {1, 2, 3}
# a boundary squeezed against its neighbour still leaves every unit a frame
tiny = [dict(unit='A', **{'from': 0.0, 'to': 0.001}), dict(unit='B', **{'from': 0.001, 'to': 0.002}), dict(unit='K', **{'from': 0.002, 'to': 1.0})]
assert set(G.frames_from_spans(tiny, 50, tok2id)) == {1, 2, 3}
# scoring: a prediction that is 0.01 and 0.06 off
gold = [dict(id='w', kind='random', spans=gs)]
pr = [dict(id='w', spans=[dict(token='A', **{'from': 0.0, 'to': 0.31}), dict(token='B', **{'from': 0.31, 'to': 0.76}), dict(token='K', **{'from': 0.76, 'to': 1.0})])]
r = G.boundary_errors(pr, gold)
assert r['words'] == 1 and r['boundaries'] == 2 and abs(r['median'] - 0.035) < 1e-9 and r['within02'] == 0.5 and r['within05'] == 0.5, r
assert G.boundary_errors(pr, gold, 'targeted')['boundaries'] == 0
# different units in the prediction: skipped and counted, not scored
bad = [dict(id='w', spans=pr[0]['spans'][:2])]
assert G.boundary_errors(bad, gold)['skipped_unit_mismatch'] == 1
# the split is stable and roughly 30/70
rows = [dict(id=f'w{i}') for i in range(1000)]
a, b = G.split(rows); a2, b2 = G.split(rows); assert [x['id'] for x in b] == [x['id'] for x in b2] and 250 < len(b) < 350, len(b)
print('all gold tests passed')
