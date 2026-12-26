"""python scripts/ml/test_align.py   (numpy only)"""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import align as A

def peaky(T, V, marks):
    """marks: {frame: token}; everything else blank, softly"""
    lp = np.full((T, V), np.log(0.02)); lp[:, 0] = np.log(0.9)
    for f, k in marks.items():
        lp[f, :] = np.log(0.02); lp[f, k] = np.log(0.9)
    return lp - np.log(np.exp(lp).sum(1, keepdims=True))

# 1. CTC forced alignment finds the emission frames and the spans tile 0..T
lp = peaky(40, 6, {5: 2, 18: 4, 33: 3})
path = A.ctc_forced_align(lp, [2, 4, 3])
em = [int(np.where(path == 2 * i + 1)[0][0]) for i in range(3)]
assert em == [5, 18, 33], em
sp = A.ctc_spans(path, 3, 40)
assert sp[0][0] == 0 and sp[-1][1] == 40 and all(sp[i][1] == sp[i + 1][0] for i in range(2)), sp
assert sp[0][0] <= 5 < sp[0][1] and sp[1][0] <= 18 < sp[1][1] and sp[2][0] <= 33 < sp[2][1], sp
print('ctc spans', sp)

# 2. repeated token (needs a blank between): a a b
lp = peaky(30, 5, {4: 1, 14: 1, 24: 2})
path = A.ctc_forced_align(lp, [1, 1, 2])
assert [int(np.where(path == s)[0][0]) for s in (1, 3, 5)] == [4, 14, 24]

# 3. monotone segmentation recovers sharp frame labels
T = 60; true = [(0, 20), (20, 35), (35, 60)]
lp = np.full((T, 5), np.log(0.01))
for (a, b), k in zip(true, [3, 1, 4]): lp[a:b, k] = np.log(0.96)
seg = A.monotone_segmentation(lp, [3, 1, 4])
assert seg == true, seg
# ...even when a few frames are wrong
lp[19, 3] = np.log(0.01); lp[19, 1] = np.log(0.9); lp[40, 4] = np.log(0.01); lp[40, 1] = np.log(0.9)
seg = A.monotone_segmentation(lp, [3, 1, 4]); assert abs(seg[0][1] - 20) <= 1 and abs(seg[1][1] - 35) <= 1, seg
print('monotone', seg)

# 4. fractions, decode, edit distance
assert A.spans_to_fractions([(0, 20), (20, 60)], 60)[1][1] == 1.0
lp = peaky(20, 5, {3: 1, 9: 2, 15: 2}); assert A.greedy_decode(lp) == [1, 2, 2]
assert A.edit_distance([1, 2, 3], [1, 3]) == 1 and A.edit_distance([], [1, 2]) == 2 and A.edit_distance([1, 2], [1, 2]) == 0

# 5. augmentation keeps the shape of the features and the untouched columns
rng = np.random.default_rng(0)
X = np.zeros((50, 8), np.float32); t = np.linspace(0, 1, 50); X[:, 0], X[:, 1] = t, np.sin(3 * t); X[:, 5] = t; X[:, 7] = 0.1
Y = A.augment(X, rng); assert Y.shape == X.shape and np.allclose(Y[:, 5], X[:, 5]) and np.isfinite(Y).all()
assert np.allclose(np.hypot(Y[:, 2], Y[:, 3]), 1, atol=1e-5)
# 6. the 13-feature layout: real-size coordinates follow the augmented shape, dot features are left alone
X = np.zeros((50, 13), np.float32); X[:, 0], X[:, 1] = t, np.sin(3 * t); X[:, 5] = t; X[:, 7] = np.log(1.5); X[:, 8:10] = X[:, 0:2] * 1.5; X[:, 11] = 0.3; X[:, 12] = 1
Y = A.augment(X, rng); assert Y.shape == X.shape and np.allclose(Y[:, 8:10], Y[:, 0:2] * 1.5, atol=1e-5) and np.allclose(Y[:, 11], 0.3) and np.allclose(Y[:, 12], 1)
print('all alignment tests passed')
