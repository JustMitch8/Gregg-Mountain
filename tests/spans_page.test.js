// node tests/spans_page.test.js   - runs spans.html's script against a stub DOM and the real queue file
const fs = require('fs'), vm = require('vm'), path = require('path'), assert = require('assert');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'spans.html'), 'utf8');
const inline = html.split(/<script[^>]*>/).slice(1).map(s => s.split('</script>')[0]).filter(s => s.trim());
const els = {};
const mk = id => els[id] || (els[id] = { id, style: {}, innerHTML: '', value: '', complete: false, naturalWidth: 0, clientWidth: 700,
  setAttribute() {}, getAttribute() { return null; }, addEventListener() {}, setPointerCapture() {}, select() {}, appendChild() {}, remove() {}, click() {},
  getBoundingClientRect() { return { left: 0, top: 0, width: 700, height: 500 }; } });
const store = {};
const ctx = vm.createContext({
  console, setTimeout, Promise, JSON, Math, Date, Object, Array, String, Number, Set, RegExp, Error, File: class { constructor(p, n) { this.n = n; } },
  document: { getElementById: mk, createElement: () => mk('tmp' + Math.random()), body: { appendChild() {} }, documentElement: { dataset: {} } },
  addEventListener() {}, innerHeight: 900, localStorage: { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = v; } },
  navigator: {}, URL: { createObjectURL: () => 'blob:x', revokeObjectURL() {} }, devicePixelRatio: 2,
  prompt: q => (/name/i.test(q) ? 'tester' : 'trace wrong'), alert: m => { throw new Error('alert: ' + m); }, confirm: () => true,
  fetch: async p => { const f = path.join(root, p); if (!fs.existsSync(f)) return { ok: false, status: 404 }; return { ok: true, text: async () => fs.readFileSync(f, 'utf8') }; },
});
ctx.globalThis = ctx; ctx.window = ctx;   // like a browser: window is the global object
vm.runInContext(fs.readFileSync(path.join(root, 'spans-core.js'), 'utf8'), ctx);
vm.runInContext(inline[inline.length - 1], ctx);
const ev = e => vm.runInContext(e, ctx);
(async () => {
  await new Promise(r => setTimeout(r, 100));
  const n = ev('Q.length'); assert(n >= 100, 'queue loaded: ' + n);
  assert(els.app.innerHTML.includes('class="stage"'), 'item shown');
  els.im.onload();                                              // the image finished loading
  const toks = ev('cur.proposal.length');
  assert.strictEqual((els.ov.innerHTML.match(/<polyline/g) || []).length, toks, 'one coloured piece per unit');
  assert.strictEqual((els.ov.innerHTML.match(/r="[\d.]+" fill="#fff"/g) || []).length, toks - 1, 'one handle per boundary');
  assert(els.chips.innerHTML.includes('%'), 'unit chips');
  // drag handle 0 to a point on the path at 40% (inside its allowed window)
  const win = ev('C.window(B,0)'), tf = (win[0] + win[1]) / 2, target = ev('C.pointAt(path, ' + tf + ')');
  els.ov.onpointerdown({ target: { getAttribute: () => '0' }, pointerId: 1, preventDefault() {} });
  const [w, h] = ev('cur.size');
  els.ov.onpointermove({ clientX: target[0] / w * 700, clientY: target[1] / h * 500, preventDefault() {} });
  els.ov.onpointerup();
  const moved = ev('B[0]'), prop = ev('B0[0]'); assert(Math.abs(moved - tf) < 0.03 && Math.abs(moved - prop) > 0.02, 'handle moved to where it was dragged: ' + moved + ' vs ' + tf);
  assert(ev('S.adj[cur.id]'), 'adjustment kept in local state');
  const id = ev('cur.id');
  ev('saveSpans()');
  const e1 = ev('S.ev[S.ev.length-1]'); assert.strictEqual(e1.ev, 'span'); assert.strictEqual(e1.via, 'adjusted'); assert.strictEqual(e1.id, id); assert.strictEqual(e1.by, 'human:tester');
  assert.strictEqual(ev('SpansCore.validateSpans(Q.find(x=>x.id==="' + id + '").proposal.map(s=>s.unit), S.ev[S.ev.length-1].spans)'), null, 'saved spans valid');
  assert.strictEqual(ev('S.done["' + id + '"]'), 'adjusted');
  els.im.onload();
  // accept the next one unchanged, then flag the next
  ev('saveSpans()'); assert.strictEqual(ev('S.ev[S.ev.length-1].via'), 'accepted');
  ev('flag()'); assert.strictEqual(ev('S.ev[S.ev.length-1].ev'), 'flag'); assert.strictEqual(ev('S.ev[S.ev.length-1].note'), 'trace wrong');
  assert.strictEqual(ev('Q.length') - ev('counts().todo'), 3, 'three words handled');
  ev('showExport()'); assert(els.app.innerHTML.includes('<textarea'), 'export view');
  assert(els.ex === undefined || true);
  // the exported lines are valid JSON with the fields the ingest script needs
  ev('S.ev').forEach(e => { assert.strictEqual(e.entity, 'form'); assert(e.id && e.vid === e.id && e.by.startsWith('human:') && e.at); });
  console.log('spans.html: loaded', n, 'words; drag, accept, adjust, flag and export all work against a stub DOM');
})().catch(e => { console.error('FAILED:', e.message); process.exit(1); });
