// node tests/spans_core.test.js
const C = require('../spans-core.js'); const assert = require('assert');
// an L-shaped path: 10 right, then 10 down; total 20
const pts = []; for (let i = 0; i <= 10; i++) pts.push([i, 0]); for (let i = 1; i <= 10; i++) pts.push([10, i]);
const P = C.buildPath(pts);
assert(Math.abs(P.total - 20) < 1e-9);
assert.deepStrictEqual(C.pointAt(P, 0.25).map(v => +v.toFixed(6)), [5, 0]);
assert.deepStrictEqual(C.pointAt(P, 0.75).map(v => +v.toFixed(6)), [10, 5]);
// nearest point projection: a pointer near the corner, restricted windows
assert(Math.abs(C.nearestFrac(P, 10.2, -0.3) - 0.5) < 0.02);
assert(Math.abs(C.nearestFrac(P, 12, 5) - 0.75) < 0.01);
// retraced path: out and back along the same line; the window picks the right pass
const out = []; for (let i = 0; i <= 10; i++) out.push([i, 0]); for (let i = 9; i >= 0; i--) out.push([i, 0.2]);
const R = C.buildPath(out);
assert(C.nearestFrac(R, 5, 0.1, 0, 0.5) < 0.5 && C.nearestFrac(R, 5, 0.1, 0.5, 1) > 0.5);
// boundary moves keep order and a minimum gap
let B = [0.3, 0.6];
assert.deepStrictEqual(C.moveBoundary(B, 0, 0.9, 0.01), [0.59, 0.6]);
assert.deepStrictEqual(C.moveBoundary(B, 1, 0.1, 0.01), [0.3, 0.31]);
assert.deepStrictEqual(C.moveBoundary(B, 1, 5, 0.01), [0.3, 0.99]);
assert.deepStrictEqual(C.window(B, 1, 0.01), [0.31, 0.99]);
// spans <-> boundaries
const sp = C.spansFromBoundaries(['A', 'B', 'K'], [0.3, 0.6]);
assert.deepStrictEqual(sp, [{ unit: 'A', from: 0, to: 0.3 }, { unit: 'B', from: 0.3, to: 0.6 }, { unit: 'K', from: 0.6, to: 1 }]);
assert.deepStrictEqual(C.boundariesFromSpans(sp), [0.3, 0.6]);
assert.strictEqual(C.validateSpans(['A', 'B', 'K'], sp), null);
assert(C.validateSpans(['A', 'B'], sp));
assert(C.validateSpans(['A', 'K', 'B'], sp));
assert(C.validateSpans(['A', 'B', 'K'], [{ unit: 'A', from: 0, to: 0.3 }, { unit: 'B', from: 0.4, to: 0.6 }, { unit: 'K', from: 0.6, to: 1 }]));
assert(C.isDirty([0.3, 0.6], [0.3, 0.6]) === false && C.isDirty([0.31, 0.6], [0.3, 0.6]) === true);
// events
const ev = C.makeSpanEvent({ id: 'aback' }, sp, 'jm', 'adjusted', '2026-12-24T00:00:00Z');
assert.strictEqual(ev.entity, 'form'); assert.strictEqual(ev.by, 'human:jm'); assert.strictEqual(ev.spans.length, 3);
// subpath covers the requested stretch
const s = C.subpath(P, 0.4, 0.6); assert.deepStrictEqual(s[0].map(v => +v.toFixed(6)), [8, 0]); assert.deepStrictEqual(s[s.length - 1].map(v => +v.toFixed(6)), [10, 2]);
console.log('spans-core: all tests passed');
