/* The film: puppets cut from the original drawings, dialogue, cameras, worlds and transitions. Every frame is a pure function of its time. */
(function (G) {
const { TAU, clamp, lerp, seg, sm, smoother, eo, ei, hash, noise1, noise2, jit, pen, poly, ringPts, settle, boilOf, twos, grey, view } = G.IF, IF = G.IF;
const F = IF.FILM = {}; let D, RIG, C = {};
const rigOf = k => RIG[k] || (RIG[k] = prep(F.load(k)));
/* ---------------------------------------------------------------- geometry */
const area = r => r[2] * r[3], uni = (a, b) => { if (!a) return b; if (!b) return a; const x = Math.min(a[0], b[0]), y = Math.min(a[1], b[1]); return [x, y, Math.max(a[0] + a[2], b[0] + b[2]) - x, Math.max(a[1] + a[3], b[1] + b[3]) - y]; };
const JOIN = { '9.1': [[0, 7], [3, 4]], '8.3': [[0, 1]], '5.4': [[0, 1]], '6.3': [[0, 1], [2, 3]], '6.4': [[0, 1], [2, 3]], '40.3': [[0, 1]], '40.4': [[0, 1]], '9.2': [[0, 1]], '9.5': [[0, 1]], '12.1': [{ P: [53, 259], a0: -2.3, Q: [268, 358], a1: 3.1, sg: 1, tw: -5 }], '39.1': [{ P: [178, 7], a0: -2.75, Q: [6, 408], a1: .75, sg: -1, tw: 5 }, { P: [350, 93], a0: .72, Q: [351, 392], a1: 2.85, sg: 1, tw: -5 }, { P: [60, 433], a0: .4, Q: [197, 431], a1: -.25, sg: -1, tw: 5 }] };
/* a wall that leaves the panel at P and comes back at Q, bending evenly all the way round */
function arc(P, a0, Q, a1, sg) { const wr = x => ((x % TAU) + TAU) % TAU; let th = wr(sg * (a1 - a0)); if (th > 6) th = .3; const d = Math.hypot(Q[0] - P[0], Q[1] - P[1]), r = d / (2 * Math.max(.08, Math.sin(th / 2))), L = r * th, n = Math.max(12, Math.round(L / 8)), o = [[P[0], P[1]]]; let x = P[0], y = P[1]; for (let i = 0; i < n; i++) { const h = a0 + sg * th * (i + .5) / n; x += Math.cos(h) * L / n; y += Math.sin(h) * L / n; o.push([x, y]); } const ex = Q[0] - x, ey = Q[1] - y; o.forEach((q, i) => { const u = sm(i / n); q[0] += ex * u; q[1] += ey * u; }); return o; }
function prep(R) {
  R.blocks.forEach(b => { b.b = [b.b[0], b.b[1], b.b[2] - b.b[0], b.b[3] - b.b[1]]; b.n = b.g.length; b.box = b.t.reduce((r, t) => uni(r, t.b), b.b); });
  R.figs.forEach((f, i) => { f.i = i; f.arms = f.limbs.map((l, j) => [l, j]).filter(q => q[0].k === 'arm').sort((a, b) => b[0].l - a[0].l).map(q => q[1]); f.c = [f.b[0] + f.b[2] / 2, f.b[1] + f.b[3] / 2];
    f.home = -1; let best = 1e9; R.props.forEach((p, j) => { if (p.t === 'bubble' && p.f && f.head[0] > p.b[0] && f.head[0] < p.b[0] + p.b[2] && f.head[1] > p.b[1] && f.head[1] < p.b[1] + p.b[3] && area(p.b) < best) { best = area(p.b); f.home = j; } }); if (best > 40000) f.home = -1; });
  R.props.forEach((p, j) => { p.i = j; p.c = [p.b[0] + p.b[2] / 2, p.b[1] + p.b[3] / 2]; p.home = -1; if (p.t !== 'bubble') R.figs.concat([]).forEach(f => { if (f.home >= 0) { const q = R.props[f.home].b; if (p.c[0] > q[0] && p.c[0] < q[0] + q[2] && p.c[1] > q[1] && p.c[1] < q[1] + q[3]) p.home = f.home; } }); });
  R.props = R.props.filter(p => !(p.b[2] < 7 && p.b[3] > 60 && (p.b[0] < 26 || p.b[0] > R.w - 30)) && !(p.b[3] < 7 && p.b[2] > 60 && (p.b[1] < 14 || p.b[1] > R.h - 20)));
  if (JOIN[R.k]) R.ext = JOIN[R.k].map(e => { const hd = (p, q) => Math.atan2(q[1] - p[1], q[0] - p[0]); if (e.len) return { p: [...Array(40)].reduce(o => { const [x, y, h] = o[o.length - 1]; o.push([x + Math.cos(h) * e.len / 40, y + Math.sin(h) * e.len / 40, h + e.cv * e.len / 40]); return o; }, [[...e.P, e.a0]]), w: 4.4, tw: e.tw }; if (e.P) return { p: arc(e.P, e.a0, e.Q, e.a1, e.sg), w: 4.4, tw: e.tw }; const A = R.ext[e[0]], Z = R.ext[e[1]], a0 = hd(A.p[0], A.p[4]); return { p: arc(A.p[0], a0, Z.p[0], hd(Z.p[4], Z.p[0]), Math.sign(Math.sin(hd(A.p[20], A.p[24]) - a0)) || 1), w: A.w, tw: A.tw }; });
  if (R.k === '8.3') R.ext.push({ p: [...Array(20)].map((_, i) => { const u = i / 19, v = 1 - u; return [v * v * v * 376 + 3 * v * v * u * 438 + 3 * v * u * u * 506 + u * u * u * 537, v * v * v * 325 + 3 * v * v * u * 306 + 3 * v * u * u * 252 + u * u * u * 189]; }), w: 4.4, tw: -4.4 });
  R.anchor = R.figs.length ? [R.figs.reduce((s, f) => s + f.head[0], 0) / R.figs.length, R.figs.reduce((s, f) => s + f.head[1], 0) / R.figs.length] : [R.w / 2, R.h * .7];
  return R;
}
/* ---------------------------------------------------------------- drawing traced outlines */
function path(subs, b, amp = .42, dx = 0, dy = 0) { const p = new G.Path2D(); for (const a of subs) { let q = jit(a[0], a[1], b, amp); p.moveTo(q[0] + dx, q[1] + dy);
  for (let i = 2; i < a.length; i += 6) { const c = jit(a[i], a[i + 1], b, amp), d = jit(a[i + 2], a[i + 3], b, amp), e = jit(a[i + 4], a[i + 5], b, amp); p.bezierCurveTo(c[0] + dx, c[1] + dy, d[0] + dx, d[1] + dy, e[0] + dx, e[1] + dy); } p.closePath(); } return p; }
const PC = new Map(); function pathOf(o, key, b, amp) { let m = PC.get(o); if (!m) PC.set(o, m = {}); return m[key + b] || (m[key + b] = path(o[key], b, amp)); }
/* a puppet: every outline point knows its limb, how far along it sits, and how much of the spine carries it */
function bend(f, P) {
  const L = f.limbs, nk = f.neck || f.head, hp = f.hip || [nk[0], nk[1] + 40], ch = Math.cos(P.head), sh = Math.sin(P.head), hs = P.hs || 1;
  const hang = P.limbs;
  return (x, y, l, s, u) => {
    if (l >= 0 && hang[l]) { const q = L[l], [a, e] = hang[l], g = sm((s - q.l * .42) / (q.l * .22 + 2)) * e; if (g) { const X = x - q.m[0], Y = y - q.m[1], c = Math.cos(g), z = Math.sin(g); x = q.m[0] + X * c - Y * z; y = q.m[1] + X * z + Y * c; }
      const h = sm(s / (q.l * .24 + 2)) * a; if (h) { const X = x - q.r[0], Y = y - q.r[1], c = Math.cos(h), z = Math.sin(h); x = q.r[0] + X * c - Y * z; y = q.r[1] + X * z + Y * c; } }
    else if (l === -2) { const X = (x - nk[0]) * hs, Y = (y - nk[1]) * (2 - hs); x = nk[0] + X * ch - Y * sh + (P.hx || 0); y = nk[1] + X * sh + Y * ch + (P.hy || 0); }
    if (P.lean && u > 0) { const g = P.lean * sm(u * 1.15), X = x - hp[0], Y = y - hp[1], c = Math.cos(g), z = Math.sin(g); x = hp[0] + X * c - Y * z; y = hp[1] + X * z + Y * c; }
    return [x, y];
  };
}
function puppetPath(subs, w, B, b, amp) { const p = new G.Path2D(); for (let k = 0; k < subs.length; k++) { const a = subs[k], q = w[k], at = i => { const j = i / 2 * 3, o = B(a[i], a[i + 1], q[j], q[j + 1], q[j + 2]), r = jit(a[i], a[i + 1], b, amp); return [o[0] + r[0] - a[i], o[1] + r[1] - a[i + 1]]; }; let s = at(0); p.moveTo(s[0], s[1]);
  for (let i = 2; i < a.length; i += 6) { const c = at(i), d = at(i + 2), e = at(i + 4); p.bezierCurveTo(c[0], c[1], d[0], d[1], e[0], e[1]); } p.closePath(); } return p; }
const REST = f => ({ head: 0, lean: 0, limbs: f.limbs.map(() => [0, 0]), dx: 0, dy: 0, rot: 0, hs: 1 });
function puppet(c, f, P, b, { ink, a = 1, sc = 1, amp = .42, fill = '#fff' } = {}) {
  if (a <= 0 || sc <= 0) return; c.save(); c.translate(f.c[0] + P.dx, f.c[1] + P.dy); if (P.rot) c.rotate(P.rot); if (sc !== 1) c.scale(sc, sc); c.translate(-f.c[0], -f.c[1]); if (a < 1) c.globalAlpha *= a;
  const B = bend(f, P); if (fill && f.f.length) { c.fillStyle = fill; c.fill(puppetPath(f.f, f.fw, B, b, amp)); } c.fillStyle = grey(ink ?? f.ink); c.fill(puppetPath(f.p, f.w, B, b, amp), 'evenodd'); c.restore();
}
/* which way a limb must turn for its hand to rise, or to reach toward x */
const up = l => { const dx = l.e[0] - l.r[0]; return Math.abs(dx) < 5 ? 0 : -Math.sign(dx); }, toward = (l, x) => { const dy = l.e[1] - l.r[1]; return -Math.sign(x - l.r[0]) * Math.sign(dy || 1); };
/* ---------------------------------------------------------------- acting */
const GROUND = new Set(['16.2', '16a', '16.3', '16.4', '16.5']), DESK = new Set(['5a', '9a', '9.3', '9.4', '12a', '14.4', '14.5', '15b', '15f', '28.1', '36.4', '37.1', '45.4']);
function act(R, f, v, S, t) {                                    // v: seconds since the panel began, S: schedule
  const P = REST(f), sd = f.i * 7.3 + R.y * .013 + R.x * .007, tw = twos(t), vv = twos(v), bot = f.ink > 45, ground = GROUND.has(R.k), desk = DESK.has(R.k), n = (r, s) => noise1(tw * r, sd + s), live = bot ? .45 : 1;
  const k = clamp(f.head[2] / 17, .5, 2.2);
  if (!desk) { P.head = n(.45, 1) * .055 * live; P.lean = n(.33, 2) * .035 * live; if (!ground) { P.dy = Math.sin(tw * 1.15 + sd) * 2.6 * k * live; P.dx = n(.21, 3) * 2.6 * k * live; P.rot = n(.27, 4) * .035 * live; }
    f.limbs.forEach((l, i) => { const a = l.k === 'arm'; P.limbs[i] = ground && !a ? [0, 0] : [n(.4, 10 + i) * (a ? .1 : .085) * live, n(.55, 20 + i) * (a ? .12 : .1) * live]; });
  } else { P.head = n(.4, 1) * .035; P.lean = n(.3, 2) * .012; }
  if (S.settle && !desk) {                                      // follow-through: a new pose arrives, it does not switch on
    const e = Math.exp(-5.2 * vv) * Math.cos(10.5 * vv) * S.settle; P.head += e * .16 * (hash(sd + 1) - .5) * 2; P.lean += e * .1 * (hash(sd + 2) - .5) * 2; if (!ground) P.dy += e * 5 * k; f.limbs.forEach((l, i) => { if (ground && l.k !== 'arm') return; P.limbs[i][0] += e * .42 * (hash(sd + i + 3) - .5) * 2; P.limbs[i][1] += e * .35 * (hash(sd + i + 9) - .5) * 2; }); }
  S.b.forEach((q, i) => {                                       // speaking and listening
    const on = sm((vv - q.t) / .22) * (1 - sm((vv - q.t - q.talk) / .35)); if (on <= 0 || q.sp == null) return; const sp = R.figs[q.sp];
    if (q.sp === f.i) { const u = vv - q.t; P.head += on * (Math.sin(u * 11.5 + i) * .035 + noise1(u * 2.1, sd + i) * .075); P.hy = -on * Math.abs(Math.sin(u * 5.8)) * 1.1 * k; P.lean += on * noise1(u * .9, sd + 31 + i) * .05;
      if (!desk && f.arms.length) { const ph = clamp(q.talk / 1.5, 1, 5) | 0, w = q.talk / ph, j = Math.min(ph - 1, Math.floor(u / w)), z = Math.sin(Math.PI * clamp(u / w - j)) ** 1.5, ai = f.arms[(j + i) % Math.min(2, f.arms.length)], l = f.limbs[ai], g = (up(l) || toward(l, f.head[0] + (hash(sd) > .5 ? 60 : -60))) * z * on * (.34 + .3 * hash(sd + j * 3 + i)); P.limbs[ai][0] += g; P.limbs[ai][1] += g * .7; }
      if (desk) P.lean += on * Math.sin(u * 3) * .008;
    } else if (sp) { const s = Math.sign(sp.head[0] - f.head[0]) * (f.head[1] < (f.neck || f.head)[1] ? 1 : -1); P.head += on * s * .07 * live; const e = vv - q.t - q.talk * .8; if (e > 0 && !bot) P.head += Math.sin(clamp(e / .5) * TAU) * .06; } });
  if (bot) { const e = (tw * 1.0) % 3; P.blink = e < .13; }
  return P;
}
/* ---------------------------------------------------------------- when things are said */
const RATE = 3.4;
function schedule(R, D, settleAmt) { const B = R.blocks, w = B.map(b => b.n / 4.4 / RATE + .42), T = w.reduce((a, b) => a + b, 0) || 1, lead = Math.min(.18, D * .06), span = Math.max(.2, D - lead - .25); let c = 0;
  return { settle: settleAmt, D, b: B.map((b, i) => { const t = lead + span * .9 * c / T; c += w[i]; return { t, write: Math.min(.85, .1 + b.n * .0145), talk: Math.max(.5, (w[i] - .2) * Math.min(1, span / T)), sp: b.sp }; }) }; }
function words(c, R, S, v, b, { shake = 0, ink = 0, off = 0, sel } = {}) {
  R.blocks.forEach((B, i) => { if (sel && !sel(i)) return; const q = S.b[i], u = v - q.t; if (u <= -.06) return; 
    B.t.forEach(T => { const p = eo((u + .06) / .2); if (p <= 0) return; c.save(); if (p < 1) { const dx = T.e1[0] - T.e0[0], dy = T.e1[1] - T.e0[1], x = T.b[0] - 4, y = T.b[1] - 4, w = T.b[2] + 8, h = T.b[3] + 8; c.beginPath(); Math.abs(dy) > Math.abs(dx) ? c.rect(x, dy > 0 ? y : y + h * (1 - p), w, h * p) : c.rect(dx > 0 ? x : x + w * (1 - p), y, w * p, h); c.clip(); } c.fillStyle = grey(ink); c.fill(pathOf(T, 'p', b), 'evenodd'); c.restore(); });
    B.g.forEach((g, j) => { const z = clamp((u - q.write * j / B.n) / .085); if (z <= 0) return; c.fillStyle = grey(ink); if (z < 1) { const x = g.b[0] + g.b[2] / 2, y = g.b[1] + g.b[3] / 2, s = lerp(.55, 1, eo(z)); c.save(); c.globalAlpha *= z; c.translate(x, y); c.scale(s, s); c.translate(-x, -y); c.fill(pathOf(g, 'p', b), 'evenodd'); c.restore(); } else if (shake) { c.save(); c.translate(noise1(v * 24 + j * 3.1, 3) * shake, noise1(v * 26 + j * 5.7, 9) * shake); c.fill(pathOf(g, 'p', b), 'evenodd'); c.restore(); } else c.fill(pathOf(g, 'p', b), 'evenodd'); }); });
}
/* ---------------------------------------------------------------- props: bubbles breathe, dotted lines travel, papers drift */
const _ = 0, PROPSTILL = new Set(['5.3', '15b', '8.2', '9.3', '46.4', '16.3', '45.4', '27.1', '24b', '42.1']);
function softRing(p, t, b) { const m = p.b, cx = p.c[0], cy = p.c[1], r = (m[2] + m[3]) / 4; return (x, y) => { const a = Math.atan2(y - cy, x - cx), e = 1 + (Math.sin(3 * a + t * 1.9 + cx) * .012 + Math.sin(2 * a - t * 1.3) * .014); return [cx + (x - cx) * e, cy + (y - cy) * e]; }; }
function warped(subs, f, b) { const p = new G.Path2D(); for (const a of subs) { const at = i => { const q = f(a[i], a[i + 1]), r = jit(a[i], a[i + 1], b); return [q[0] + r[0] - a[i], q[1] + r[1] - a[i + 1]]; }; let s = at(0); p.moveTo(s[0], s[1]); for (let i = 2; i < a.length; i += 6) { const c = at(i), d = at(i + 2), e = at(i + 4); p.bezierCurveTo(c[0], c[1], d[0], d[1], e[0], e[1]); } p.closePath(); } return p; }
const homeMove = (R, h, t) => { const s = R.props[h].c[0] * .05 + R.y; return [noise1(t * .23, s) * 5, Math.sin(t * 1.25 + s) * 4]; };
/* chains of dashes flow along themselves: he is always on his way somewhere */
function chains(R) { if (R.ch) return R.ch; const L = R.props.filter(p => p.t === 'dash' && p.home < 0 && !(R.k === '10.3' && p.c[1] < 110 && p.c[0] > 100)), used = new Set(), out = []; const near = (p, S) => { let b = null, bd = 34; for (const q of S) if (!used.has(q.i)) { const d = Math.hypot(q.c[0] - p.c[0], q.c[1] - p.c[1]); if (d < bd) { bd = d; b = q; } } return b; };
  for (const p of L.slice().sort((a, b) => a.c[0] - b.c[0])) { if (used.has(p.i)) continue; const c = [p]; used.add(p.i); let q = p; while ((q = near(q, L))) { used.add(q.i); c.push(q); } if (c.length >= 5) out.push(c); }
  const inn = new Set(out.flat().map(p => p.i)); out.forEach(c => c.forEach(p => p.chain = 1)); return R.ch = out; }
function dashLine(c, pts, t, { w = 3.6, ink = 0, speed = 16, on = 12.5, off = 9.5, a = 1 } = {}) { c.save(); c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length - 1; i++) { const m = [(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2]; c.quadraticCurveTo(pts[i][0], pts[i][1], m[0], m[1]); } c.lineTo(...pts[pts.length - 1]); c.setLineDash([on, off]); c.lineDashOffset = t * speed; c.lineWidth = w; c.lineCap = 'round'; c.strokeStyle = grey(ink); c.globalAlpha *= a; c.stroke(); c.restore(); }
const FLOW = new Set(['3.4', '5.1', '5.2', '5.4', '6.1', '6.2', '6.3', '6.4', '8.1', '8.2', '8.3', '10.3', '14.2']);
function props(c, R, v, t, b, o = {}) {
  const tw = twos(t), flow = FLOW.has(R.k); if (flow) chains(R).forEach(ch => { const P = ch.map(p => p.c), A = P[0], B = P[1], Y = P[P.length - 1], Z = P[P.length - 2], n = 26, ext = (q, r) => [...Array(n)].map((_, i) => { const L = Math.hypot(q[0] - r[0], q[1] - r[1]) || 1, d = (i + 1) * 24, ux = (q[0] - r[0]) / L, uy = (q[1] - r[1]) / L * Math.exp(-i * .12); return [q[0] + ux * d, q[1] + uy * d + Math.sin(i * .55 + q[1]) * Math.min(16, i * 2.2)]; }); const pts = [...(A[0] < 30 ? ext(A, B).reverse() : []), ...P, ...(Y[0] > R.w - 34 && R.k !== '10.3' ? ext(Y, Z) : [])]; dashLine(c, pts, t); });
  (R.ext || []).forEach(e => { c.beginPath(); e.p.forEach((q, i) => { const r = jit(q[0], q[1], b, .6); c[i ? 'lineTo' : 'moveTo'](r[0], r[1]); }); c.lineWidth = e.w; c.lineCap = 'round'; c.lineJoin = 'round'; c.strokeStyle = '#000'; c.stroke(); if (e.tw != null) { c.beginPath(); e.p.forEach((q, i) => { const a = e.p[Math.max(0, i - 1)], z = e.p[Math.min(e.p.length - 1, i + 1)], L = Math.hypot(z[0] - a[0], z[1] - a[1]) || 1; c[i ? 'lineTo' : 'moveTo'](q[0] + (z[1] - a[1]) / L * e.tw * -1, q[1] + (z[0] - a[0]) / L * e.tw); }); c.setLineDash([11, 7]); c.lineWidth = 2.4; c.stroke(); c.setLineDash([]); } });
  const still = PROPSTILL.has(R.k);
  const Z = R.zs || (R.zs = R.props.slice().sort((x, y) => area(y.b) - area(x.b))); for (const p of Z) { if (p.chain && flow) continue; if (o.skip && o.skip(p)) continue; const m = o.move && o.move(p); if (m && m.a === 0) continue; let dx = 0, dy = 0, ro = 0, sc = 1, al = 1;
    if (p.home >= 0) [dx, dy] = homeMove(R, p.home, tw); else if (p.t === 'bubble' && p.f && area(p.b) < 40000) [dx, dy] = homeMove(R, p.i, tw); else if (!still && p.f && area(p.b) < 14000 && p.t === 'prop') { dx = noise1(tw * .3, p.i) * 2.5; dy = Math.sin(tw * 1.1 + p.i) * 2.5; ro = noise1(tw * .25, p.i + 5) * .04; }
    if (m) { dx += m.dx || 0; dy += m.dy || 0; ro += m.rot || 0; sc *= m.sc ?? 1; al *= m.a ?? 1; }
    c.save(); if (al < 1) c.globalAlpha *= al; if (dx || dy || ro || sc !== 1 || (m && (m.sx || m.sy))) { const q = m && m.at || p.c; c.translate(q[0] + dx, q[1] + dy); if (ro) c.rotate(ro); c.scale(sc * (m && m.sx || 1), sc * (m && m.sy || 1)); c.translate(-q[0], -q[1]); }
    if (p.t === 'bubble' && p.f && area(p.b) < 40000 && !DESK.has(R.k) && R.k !== '46.2' && R.k !== '46.3') { const g = softRing(p, tw, b); c.fillStyle = '#fff'; c.fill(warped(p.f, g, b)); c.fillStyle = grey(p.ink); c.fill(warped(p.p, g, b), 'evenodd'); }
    else { if (p.f) { c.fillStyle = o.fill || '#fff'; c.fill(pathOf(p, 'f', b)); } c.fillStyle = grey(p.ink); c.fill(pathOf(p, 'p', b), 'evenodd'); } c.restore(); }
}
/* ---------------------------------------------------------------- one panel, acted */
function panel(c, k, v, D, t, X = {}) {
  const R = rigOf(k), b = boilOf(t), S = X.S || schedule(R, D, X.settle ?? 1), sp = F.SPECIAL[k] || {}, o = { R, v, D, t, b, S, tw: twos(t) };
  if (sp.under) sp.under(c, o); if (F.CLOSE[k]) close(c, R, S, v, t, b); else props(c, R, v, t, b, { move: sp.prop && (p => sp.prop(p, o)), skip: sp.skip });
  if (!F.CLOSE[k]) R.figs.forEach(f => { const P = act(R, f, v, S, t); let q = {}; if (f.home >= 0) { const m = homeMove(R, f.home, twos(t)); P.dx = P.dx * .4 + m[0]; P.dy = P.dy * .4 + m[1]; } if (sp.fig) q = sp.fig(f, P, o) || {}; if (q.a === 0) return; puppet(c, f, P, f.ink > 45 ? 0 : b, q); });
  if (!X.mute) words(c, R, S, v, b, sp.words ? sp.words(o) : {}); if (sp.over) sp.over(c, o);
}
/* where the plainest head in the panel is at this moment: the next world opens out of it */
function headAt(R, v, D, t, S) { const L = R.figs.filter(f => f.ink < 45 && f.head[2] > 6 && f.b[3] < 220 && f.b[2] < 160); if (!L.length) return null; const cost = f => f.p.reduce((n, a) => n + a.length, 0) / 40 + (f.home >= 0 ? -99 : 0), f = L.slice().sort((a, b) => cost(a) - cost(b))[0], sp = F.SPECIAL[R.k] || {}, P = act(R, f, v, S, t), o = { R, v, D, t, b: 0, S, tw: twos(t) }; if (f.home >= 0) { const p = R.props[f.home], m = homeMove(R, f.home, twos(t)), q = sp.prop && sp.prop(p, o) || {}; return [p.c[0] + m[0] + (q.dx || 0), p.c[1] + m[1] + (q.dy || 0), (p.b[2] + p.b[3]) / 4]; } if (sp.fig) sp.fig(f, P, o); const h = bend(f, P)(f.head[0], f.head[1], -2, 0, 1), x = h[0] - f.c[0], y = h[1] - f.c[1], c = Math.cos(P.rot), s = Math.sin(P.rot); return [f.c[0] + P.dx + x * c - y * s, f.c[1] + P.dy + x * s + y * c, f.head[2] + 1]; }
/* close-ups: the whole head turns on its neck, and a carefully drawn smile blinks exactly every three seconds */
F.CLOSE = { '21.3': 1, '28.4': 1, '29.2': 1, '30.1': 1, '34.3': 1, '35.4': 1, '41.3': 1 };
function close(c, R, S, v, t, b) { const tw = twos(t), it = R.props.map(p => p).concat(R.figs), box = it.reduce((r, p) => uni(r, p.b), null), px = box[0] + box[2] / 2, py = box[1] + box[3] + 40, talk = S.b.some(q => v > q.t && v < q.t + q.talk), bot = R.k === '34.3' || R.k === '35.4'; let a = noise1(tw * .4, 3) * .012 + (bot ? 0 : .02 * Math.exp(-4 * v) * Math.cos(9 * v)), hy = talk ? Math.abs(Math.sin(tw * 6)) * 2.2 : 0; if (bot) a = Math.sin(t * 1.05) * .012;
  c.save(); c.translate(px, py - hy); c.rotate(a + (talk ? Math.sin(tw * 4.4) * .009 : 0)); c.translate(-px, -py); const bl = bot && (t % 3) < .13;
  R.props.forEach(p => { if (p.f) { c.fillStyle = '#fff'; c.fill(pathOf(p, 'f', b)); } const eye = bot && Math.max(p.b[2], p.b[3]) < 14 && p.b[1] > R.h * .5 && R.k === '34.3'; c.save(); if (eye && bl) { c.translate(0, p.c[1]); c.scale(1, .18); c.translate(0, -p.c[1]); } c.fillStyle = grey(p.ink); c.fill(pathOf(p, 'p', b), 'evenodd'); c.restore(); });
  R.figs.forEach(f => puppet(c, f, REST(f), b)); c.restore(); }
Object.assign(F, { headAt, rigOf, panel, puppet, act, REST, schedule, words, props, pathOf, path, warped, uni, area, dashLine, up, toward, noiseWarp: null, boxOf: R => { let r = null; R.blocks.forEach(b => r = uni(r, b.box)); R.figs.forEach(f => r = uni(r, f.b)); R.props.forEach(p => { if (p.t === 'bubble' && area(p.b) < 40000 || p.f && area(p.b) < 60000) r = uni(r, p.b); }); return r || [0, 0, R.w, R.h]; },
  init(story, load, extra) { D = F.D = story; RIG = {}; F.load = load; F.X = extra; } });
})(typeof globalThis !== 'undefined' ? globalThis : window);
