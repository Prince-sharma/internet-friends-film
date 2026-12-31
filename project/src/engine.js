/* Ink engine: pure functions of time. Works in Node (@napi-rs/canvas) and in a browser canvas. */
(function (G) {
const IF = G.IF = G.IF || {};
const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, p) => a + (b - a) * p;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const smoother = x => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const eo = x => 1 - Math.pow(1 - clamp(x), 3);
const ei = x => Math.pow(clamp(x), 3);
const sineIO = x => .5 - .5 * Math.cos(Math.PI * clamp(x));
/* critically damped arrival: 0 -> 1, no overshoot */
const crit = x => x <= 0 ? 0 : 1 - (1 + 6.2 * x) * Math.exp(-6.2 * x);
/* a soft overshoot for small secondary motion only */
const settle = (x, f = 2.2, d = 5) => x <= 0 ? 0 : 1 - Math.exp(-d * x) * Math.cos(f * TAU * x);
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const h2 = (x, y, s) => { const v = Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
const noise1 = (x, s = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i + s * 57.3), hash(i + 1 + s * 57.3), u) * 2 - 1; };
const noise2 = (x, y, s = 0) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g);
  return lerp(lerp(h2(i, j, s), h2(i + 1, j, s), u), lerp(h2(i, j + 1, s), h2(i + 1, j + 1, s), u), v) * 2 - 1; };
/* keyframes: [[t, v, ease?], ...] ; ease applies to the span that ARRIVES at that key */
const kf = (t, K) => { if (t <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (t < K[i][0]) return lerp(K[i - 1][1], K[i][1], (K[i][2] || smoother)((t - K[i - 1][0]) / (K[i][0] - K[i - 1][0]))); return K[K.length - 1][1]; };
const twos = t => Math.floor(t * 12 + 1e-6) / 12;         // drawings hold for two frames
const boilOf = t => Math.floor(t * 8 + 1e-6) % 4;          // line boil: 4 drawings, on threes

const BOIL = .42, WAVE = 17;
const jit = (x, y, b, a = BOIL) => [x + noise2(x / WAVE, y / WAVE, b * 13 + 1) * a, y + noise2(x / WAVE, y / WAVE, b * 13 + 7) * a];

/* traced outline -> Path2D, displaced by boil */
function tracePath(subs, b, amp = BOIL) {
  const p = new G.Path2D();
  for (const a of subs) { let q = jit(a[0], a[1], b, amp); p.moveTo(q[0], q[1]);
    for (let i = 2; i < a.length; i += 6) { const c = jit(a[i], a[i + 1], b, amp), d = jit(a[i + 2], a[i + 3], b, amp), e = jit(a[i + 4], a[i + 5], b, amp); p.bezierCurveTo(c[0], c[1], d[0], d[1], e[0], e[1]); }
    p.closePath(); }
  return p;
}
const cache = new Map();
const cached = (o, key, make) => { let m = cache.get(o); if (!m) cache.set(o, m = new Map()); let v = m.get(key); if (!v) m.set(key, v = make()); return v; };
const grey = v => typeof v === 'string' ? v : `rgb(${v},${v},${v})`;

/* draw a traced sprite at the current origin */
function sprite(c, s, { b = 0, ink = 0, bold = 0, fill = '#fff', amp } = {}) {
  if (s.s && fill) { c.fillStyle = fill; c.fill(cached(s, 's' + b, () => tracePath(s.s, b, amp)), 'nonzero'); }
  const p = cached(s, 'p' + b, () => tracePath(s.p, b, amp));
  c.fillStyle = grey(ink); c.fill(p, 'evenodd');
  if (bold > 0) { c.strokeStyle = grey(ink); c.lineWidth = bold; c.lineJoin = 'round'; c.stroke(p); }
}
/* handwritten lettering: glyphs appear in order, each wiped on left to right. p: 0..1 on, q: 0..1 off */
function lettering(c, s, p, { b = 0, ink = 0, q = 0, shake = 0, seed = 0, t = 0 } = {}) {
  if (p <= 0 || q >= 1) return; const g = s.glyphs, W = g.map(k => Math.max(6, k.b[2])), T = W.reduce((x, y) => x + y, 0); let acc = 0;
  g.forEach((k, i) => { const a = acc / T, z = (acc + W[i]) / T; acc += W[i]; const on = clamp((p - a) / (z - a)); if (on <= 0) return;
    const off = clamp(q * 1.6 - .6 * i / g.length); if (off >= 1) return;
    c.save(); if (shake) c.translate(noise1(t * 22 + i * 3.1, 3 + seed) * shake, noise1(t * 25 + i * 5.7, 9 + seed) * shake);
    if (on < 1) { c.beginPath(); c.rect(k.b[0] - 3, k.b[1] - 6, (k.b[2] + 6) * on, k.b[3] + 12); c.clip(); }
    if (off > 0) c.globalAlpha *= 1 - off;
    c.fillStyle = grey(ink); c.fill(cached(k, 'p' + b, () => tracePath(k.p, b)), 'evenodd'); c.restore(); });
}
/* reveal a traced mark (tail, link) from top to bottom or bottom to top */
function mark(c, s, p, { b = 0, ink = 0, up = false, q = 0, box } = {}) {
  if (p <= 0 || q >= 1) return; c.save(); c.globalAlpha *= 1 - q; if (p < 1) { const h = box[3] * p; c.beginPath(); c.rect(box[0], up ? box[1] + box[3] - h : box[1], box[2], h); c.clip(); }
  sprite(c, s, { b, ink, fill: null }); c.restore();
}

/* smooth pen line through points */
function pen(c, pts, w, { b = 0, ink = 0, amp = BOIL * 1.15, close = false, seed = 0, fill = null, bend = 1 / 6 } = {}) {
  const fq = close ? .4 : 1.7, P = pts.map((q, i) => { const n = i; return [q[0] + noise1(n * fq + seed * 9.1, b * 13 + 1) * amp, q[1] + noise1(n * fq + seed * 9.1, b * 13 + 7) * amp]; });
  c.beginPath(); const n = P.length, at = i => close ? P[(i + n) % n] : P[clamp(i, 0, n - 1)];
  c.moveTo(P[0][0], P[0][1]);
  for (let i = 0; i < (close ? n : n - 1); i++) { const p0 = at(i - 1), p1 = at(i), p2 = at(i + 1), p3 = at(i + 2), k = bend;
    c.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k, p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k, p2[0], p2[1]); }
  if (close) c.closePath(); if (fill) { c.fillStyle = fill; c.fill(); }
  if (w > 0) { c.strokeStyle = grey(ink); c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.stroke(); }
}
const poly = (c, pts, w, o = {}) => { c.beginPath(); pts.forEach((q, i) => { const j = o.amp === 0 ? q : jit(q[0], q[1], o.b || 0, o.amp); c[i ? 'lineTo' : 'moveTo'](j[0], j[1]); }); if (o.close) c.closePath(); if (o.fill) { c.fillStyle = o.fill; c.fill(); } if (w > 0) { c.strokeStyle = grey(o.ink || 0); c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.stroke(); } };
/* radial outline sampled from an original head / bubble */
const ringPts = (R, x, y, k, rot = 0, sx = 1, sy = 1, dir = 0) => R.map((r, i) => { const a = i / R.length * TAU + rot, u = Math.cos(a) * r * k, v = Math.sin(a) * r * k, cd = Math.cos(dir), sd = Math.sin(dir), l = (u * cd + v * sd) * sx, m = (-u * sd + v * cd) * sy; return [x + l * cd - m * sd, y + l * sd + m * cd]; });
const ringMix = (A, B, p, ka = 1, kb = 1) => A.map((r, i) => lerp(r * ka, B[i] * kb, p));

/* two-bone IK: returns the middle joint; side = +1 / -1 */
function ik(a, d, l1, l2, side) { const dx = d[0] - a[0], dy = d[1] - a[1], D = Math.min(Math.hypot(dx, dy), l1 + l2 - .01) || .01, x = (l1 * l1 - l2 * l2 + D * D) / (2 * D), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), ux = dx / D, uy = dy / D; return [a[0] + ux * x - uy * h * side, a[1] + uy * x + ux * h * side]; }
/* pose = named joints */
const mixPose = (A, B, p) => { const o = {}; for (const k in A) o[k] = typeof A[k] === 'number' ? lerp(A[k], B[k], p) : [lerp(A[k][0], B[k][0], p), lerp(A[k][1], B[k][1], p)]; return o; };
const mapPose = (A, f) => { const o = {}; for (const k in A) o[k] = typeof A[k] === 'number' ? A[k] : f(A[k], k); return o; };
function figure(c, P, ring, { w = 4.1, b = 0, ink = 0, k = 1, head = true, limbs = 1, amp } = {}) {
  const o = { b, ink, amp, bend: .055 };
  if (limbs > 0) { const L = w * limbs;
    pen(c, [P.nk, P.bd || [(P.nk[0] + P.hp[0]) / 2, (P.nk[1] + P.hp[1]) / 2], P.hp], L, { ...o, bend: 1 / 6, seed: 1 });
    pen(c, [P.hp, P.k1, P.f1], L, { ...o, seed: 2, }); pen(c, [P.hp, P.k2, P.f2], L, { ...o, seed: 3 });
    pen(c, [P.nk, P.e1, P.h1], L, { ...o, seed: 4 }); pen(c, [P.nk, P.e2, P.h2], L, { ...o, seed: 5 }); }
  if (head) pen(c, ringPts(ring, P.hd[0], P.hd[1], k * (P.hr || 1), P.tilt || 0), w * (typeof head === 'number' ? head : 1), { ...o, close: true, bend: 1 / 6, fill: '#fff', seed: 6, amp: (amp ?? BOIL) * .6 });
}
/* spring-arm limbs kept slightly angular, as in the comic */
const view = (c, W, H, cam) => { const K = H / 1080; c.setTransform(cam.s * K, 0, 0, cam.s * K, W / 2 - cam.x * cam.s * K, H / 2 - cam.y * cam.s * K); };
Object.assign(IF, { TAU, clamp, lerp, seg, sm, smoother, eo, ei, sineIO, crit, settle, hash, h2, noise1, noise2, kf, twos, boilOf, jit, tracePath, cached, sprite, lettering, mark, pen, poly, ringPts, ringMix, ik, mixPose, mapPose, figure, view, grey });
})(typeof globalThis !== 'undefined' ? globalThis : window);
