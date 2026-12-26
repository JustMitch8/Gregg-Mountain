"""Numpy-only helpers: CTC forced alignment, monotone segmentation, decoding, edit distance, augmentation.

Positions are frame indices on a path resampled at equal arc length, so frame i of T is at arc fraction i/(T-1).
"""
import math
import numpy as np

NEG = -1e30


def ctc_forced_align(logp, target, blank=0):
    """Viterbi alignment of `target` (token ids) to frame log-probs (T, V). -> per-frame state index in the blank-extended
    sequence (even = blank, odd = token (state-1)//2)."""
    T, V = logp.shape
    L = len(target)
    S = 2 * L + 1
    lab = np.full(S, blank)
    lab[1::2] = target
    skip_ok = np.zeros(S, bool)                       # may jump over the blank before this state?
    skip_ok[2:] = (lab[2:] != blank) & (lab[2:] != lab[:-2])
    dp = np.full(S, NEG)
    bp = np.zeros((T, S), np.int8)
    dp[0] = logp[0, blank]
    if S > 1:
        dp[1] = logp[0, lab[1]]
    emit = logp[:, lab]                                # (T, S)
    for t in range(1, T):
        c0 = dp
        c1 = np.r_[NEG, dp[:-1]]
        c2 = np.where(skip_ok, np.r_[NEG, NEG, dp[:-2]], NEG) if S > 2 else np.full(S, NEG)
        st = np.vstack([c0, c1, c2])
        arg = st.argmax(axis=0)
        dp = st[arg, np.arange(S)] + emit[t]
        bp[t] = arg
    s = S - 1 if S == 1 or dp[S - 1] >= dp[S - 2] else S - 2
    path = np.zeros(T, int)
    for t in range(T - 1, -1, -1):
        path[t] = s
        s -= bp[t, s]
    return path


def ctc_spans(path, L, T):
    """Token boundaries from a CTC alignment. CTC is 'peaky' (a token is emitted on a few frames and the rest is blank), so the
    boundary between two tokens is put in the middle of the blank gap between their emissions. -> list of (start_frame, end_frame)
    covering 0..T-1 with no holes. Centres are reliable; edges are only as good as that midpoint."""
    first, last = [None] * L, [None] * L
    for t, s in enumerate(path):
        if s % 2 == 1:
            i = (s - 1) // 2
            if first[i] is None:
                first[i] = t
            last[i] = t
    for i in range(L):                       # a token must have at least one frame
        if first[i] is None:
            first[i] = last[i] = (first[i - 1] if i else 0)
    bounds = [0]
    for i in range(L - 1):
        bounds.append(int(round((last[i] + first[i + 1]) / 2)) + 1)
    bounds.append(T)
    out = []
    for i in range(L):
        a, b = bounds[i], bounds[i + 1]
        out.append((a, max(b, a + 1)))
    return out


def monotone_segmentation(logp, target, min_len=2):
    """Frame-level forced alignment without blanks: every frame belongs to exactly one token, in order, each token >= min_len frames.
    `logp` is (T, V) frame posteriors over tokens. -> list of (start_frame, end_frame)."""
    T = logp.shape[0]
    L = len(target)
    m = min(min_len, max(1, T // L))
    C = logp[:, target]                                          # (T, L)
    cs = np.vstack([np.zeros((1, L)), np.cumsum(C, axis=0)])     # prefix sums: cost of frames u..t-1 for token i = cs[t,i]-cs[u,i]
    dp = np.full((T + 1, L + 1), NEG)
    bk = np.zeros((T + 1, L + 1), np.int64)
    dp[0, 0] = 0.0
    ar = np.arange(T + 1)
    for i in range(1, L + 1):
        g = dp[:, i - 1] - cs[:, i - 1]
        g = np.where(ar >= (i - 1) * m, g, NEG)
        pm = np.maximum.accumulate(g)                            # best start so far
        idx = np.maximum.accumulate(np.where(g == pm, ar, 0))
        t = ar[m:]
        dp[t, i] = pm[t - m] + cs[t, i - 1]
        bk[t, i] = idx[t - m]
        dp[:i * m, i] = NEG
    bounds = [T]
    t = T
    for i in range(L, 0, -1):
        t = int(bk[t, i])
        bounds.append(t)
    bounds = bounds[::-1]
    return [(int(bounds[i]), int(bounds[i + 1])) for i in range(L)]


def spans_to_fractions(spans, T):
    d = max(T - 1, 1)
    return [(round(a / d, 4), round(min(b, T - 1) / d, 4)) for a, b in spans]


def greedy_decode(logp, blank=0):
    best = logp.argmax(axis=1)
    out, prev = [], -1
    for b in best:
        if b != prev and b != blank:
            out.append(int(b))
        prev = b
    return out


def edit_distance(a, b):
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(b) + 1):
            cur = d[j]
            d[j] = min(d[j] + 1, d[j - 1] + 1, prev + (a[i - 1] != b[j - 1]))
            prev = cur
    return d[len(b)]


def recompute_geometry(X):
    """Recompute heading / turning (cols 2,3,4) after x,y (cols 0,1) were changed. Layout: x y cos sin turn arc lift log_extent [x_abs y_abs arc_abs dot_dist n_dots]."""
    P = X[:, :2].astype(float)
    d = np.zeros_like(P)
    d[1:-1] = P[2:] - P[:-2]
    d[0] = P[1] - P[0]
    d[-1] = P[-1] - P[-2]
    n = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)
    X = X.copy()
    X[:, 2], X[:, 3] = d[:, 0] / n, d[:, 1] / n
    ang = np.unwrap(np.arctan2(X[:, 3], X[:, 2]))
    X[:, 4] = np.clip(np.r_[0, np.diff(ang)] / math.pi, -1, 1)
    if X.shape[1] >= 10:                                # real-size coordinates follow the (changed) shape
        X[:, 8:10] = X[:, 0:2] * np.exp(X[:, 7:8])
    return X


def augment(X, rng):
    """Small random rotation / stretch / shear / jitter of the path (what a different hand or a different scan would do)."""
    th = rng.normal(0, math.radians(5))
    sx, sy = 1 + rng.normal(0, 0.06), 1 + rng.normal(0, 0.06)
    sh = rng.normal(0, 0.05)
    R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    A = R @ np.array([[sx, sh], [0, sy]])
    Y = X.copy()
    Y[:, :2] = X[:, :2] @ A.T + rng.normal(0, 0.002, size=(len(X), 2))
    return recompute_geometry(Y)
