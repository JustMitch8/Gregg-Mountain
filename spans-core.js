/* Pure logic for spans.html (no DOM): path geometry, boundary editing, event building. Tested with: node tests/spans_core.test.js */
(function (root) {
  const H = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  /* A path is the pen path of one word; positions along it are fractions 0..1 of its length (the same scale as the model's spans). */
  function buildPath(pts) {
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + H(pts[i], pts[i - 1]));
    const total = cum[cum.length - 1] || 1;
    return { P: pts, cum: cum.map(c => c / total), total };
  }
  function pointAt(path, f) {
    const { P, cum } = path;
    if (f <= 0) return P[0].slice();
    if (f >= 1) return P[P.length - 1].slice();
    let lo = 0, hi = cum.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= f) lo = m; else hi = m; }
    const u = (f - cum[lo]) / ((cum[hi] - cum[lo]) || 1);
    return [P[lo][0] + (P[hi][0] - P[lo][0]) * u, P[lo][1] + (P[hi][1] - P[lo][1]) * u];
  }
  function subpath(path, fa, fb) {
    const out = [pointAt(path, fa)];
    for (let i = 0; i < path.P.length; i++) if (path.cum[i] > fa && path.cum[i] < fb) out.push(path.P[i]);
    out.push(pointAt(path, fb));
    return out;
  }
  /* The fraction of the point on the path nearest to (x,y), looking only between lo and hi (so a drag cannot jump to another pass of a retraced stroke). */
  function nearestFrac(path, x, y, lo, hi) {
    lo = lo == null ? 0 : lo; hi = hi == null ? 1 : hi;
    const { P, cum } = path; let best = Infinity, bf = lo;
    for (let i = 0; i < P.length - 1; i++) {
      if (cum[i + 1] < lo || cum[i] > hi) continue;
      const ax = P[i][0], ay = P[i][1], bx = P[i + 1][0], by = P[i + 1][1], dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy;
      let u = L2 ? ((x - ax) * dx + (y - ay) * dy) / L2 : 0; u = Math.max(0, Math.min(1, u));
      let f = cum[i] + (cum[i + 1] - cum[i]) * u; f = Math.max(lo, Math.min(hi, f));
      const q = pointAt(path, f), d = Math.hypot(x - q[0], y - q[1]);
      if (d < best) { best = d; bf = f; }
    }
    return bf;
  }
  /* Boundaries B (length tokens-1, increasing). Move boundary i to f, keeping order and a minimum gap. */
  function moveBoundary(B, i, f, minGap) {
    minGap = minGap == null ? 0.01 : minGap;
    const lo = (i > 0 ? B[i - 1] : 0) + minGap, hi = (i < B.length - 1 ? B[i + 1] : 1) - minGap;
    const out = B.slice(); out[i] = Math.max(lo, Math.min(hi, f)); return out;
  }
  const bounds = i => i; // placeholder to keep API explicit
  function window_(B, i, minGap) {
    minGap = minGap == null ? 0.01 : minGap;
    return [(i > 0 ? B[i - 1] : 0) + minGap, (i < B.length - 1 ? B[i + 1] : 1) - minGap];
  }
  const r4 = v => Math.round(v * 10000) / 10000;
  function spansFromBoundaries(tokens, B) {
    const e = [0, ...B, 1];
    return tokens.map((t, k) => ({ unit: t, from: r4(e[k]), to: r4(e[k + 1]) }));
  }
  function boundariesFromSpans(spans) { return spans.slice(1).map(s => s.from); }
  function isDirty(B, B0, tol) { tol = tol == null ? 0.002 : tol; return B.some((b, i) => Math.abs(b - B0[i]) > tol); }
  function validateSpans(tokens, spans) {
    if (spans.length !== tokens.length) return 'wrong number of units';
    for (let k = 0; k < spans.length; k++) {
      if (spans[k].unit !== tokens[k]) return 'unit order differs from the label';
      if (!(spans[k].to > spans[k].from)) return 'empty unit';
      if (k && Math.abs(spans[k].from - spans[k - 1].to) > 1e-6) return 'gap between units';
    }
    if (Math.abs(spans[0].from) > 1e-6 || Math.abs(spans[spans.length - 1].to - 1) > 1e-6) return 'does not cover the whole path';
    return null;
  }
  function makeSpanEvent(item, spans, by, via, at) {
    return { ev: 'span', schema: 1, entity: 'form', id: item.id, vid: item.id, by: 'human:' + by, at: at || new Date().toISOString(), via, proposal: 'stage2', spans };
  }
  function makeFlagEvent(item, note, by, at) {
    return { ev: 'flag', schema: 1, entity: 'form', id: item.id, vid: item.id, by: 'human:' + by, at: at || new Date().toISOString(), note };
  }
  const api = { buildPath, pointAt, subpath, nearestFrac, moveBoundary, window: window_, spansFromBoundaries, boundariesFromSpans, isDirty, validateSpans, makeSpanEvent, makeFlagEvent };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.SpansCore = api;
})(typeof window !== 'undefined' ? window : globalThis);
