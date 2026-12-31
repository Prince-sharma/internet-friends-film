/* Proof of concept: "Mom, can I go online?" -> WHEEE! -> "I miss my friends."  60 s, one continuous journey. */
(function (G) {
const { TAU, clamp, lerp, seg, sm, smoother, eo, ei, sineIO, crit, settle, hash, noise1, noise2, kf, twos, boilOf, sprite, lettering, mark, pen, poly, ringPts, ringMix, ik, mixPose, mapPose, figure, view, grey, tracePath, cached } = G.IF;

/* every cue in seconds; audio reads the same table (72 bpm, a bar = 3.3333 s) */
const T = {
  dur: 60, mom: 1.0, momEnd: 1.9, okay: 3.1, okayEnd: 4.25, need: 4.75, needEnd: 5.5, clearA: 7.05,
  walk: 7.2, chair: 8.25, hop: 8.95, sit: 9.5, keys: 9.65, modem: [10.15, 10.7, 11.3], modemEnd: 12.0, welcome: 12.35,
  ink: 13.35, inkEnd: 15.0, dolly: 14.7, white: 18.33,
  dot: 18.33, fly: 19.0, whee: 21.7, blob: 24.6, rest: 28.33, fade: 29.0, face: 31.1, faceEnd: 32.4, blink: 33.4,
  pull1: 34.3, notf: 37.2, notfEnd: 38.5, pull2: 41.0, silence: 50.0, miss: 50.9, missEnd: 51.9, hush: 55.6, credit: 56.9 };

const TAIL = { mom_t: [180, 126, 30, 80], okay_l: [384, 264, 14, 18], okay_t: [408, 111, 48, 45], okay_b: [442, 92, 22, 40], modem_l: [73, 104, 14, 22], bolt: [79, 158, 20, 44], spark: [79, 188, 26, 32], whee_t: [610, 928, 16, 18], notf_t: [206, 143, 18, 38] };

/* ---------- A. the room ---------- */
const STAND = { hd: [206, 236], nk: [205, 259], bd: [204, 278], hp: [204.5, 297], e1: [195.5, 278], h1: [188, 299], e2: [213, 278], h2: [221, 296], k1: [197.5, 319], f1: [188, 341], k2: [212, 320], f2: [217, 344], hr: 1, tilt: 0 };
const SIT = { hd: [49, 217], nk: [35, 238], bd: [26, 251], hp: [25, 268], e1: [53, 251], h1: [83, 247], e2: [49, 263], h2: [78, 252], k1: [57, 279], f1: [27, 286], k2: [33, 295], f2: [29, 322], hr: 1, tilt: 0 };
const LEAN = { ...SIT, hd: [38, 214], nk: [30, 237], bd: [24, 252], hp: [26, 270], e1: [40, 256], h1: [56, 276], e2: [36, 258], h2: [52, 277] };

function kidA(t) { // returns {P, behind}
  const q = twos(t), br = Math.sin(q * 1.9) * .55; let P;
  if (t < T.walk) {
    P = mapPose(STAND, p => [...p]);
    const ask = sm(seg(q, .75, 1.05)) * (1 - sm(seg(q, 2.1, 2.6))), wait = sm(seg(q, 2.7, 3.1)) * (1 - sm(seg(q, 6.0, 6.3)));
    const yes = seg(q, 6.15, 6.6), hopY = Math.sin(Math.PI * yes) * 7, crouch = Math.sin(Math.PI * seg(q, 5.95, 6.17)) * 4;
    const look = ask * -3.2 + wait * 4.2;                           // head goes up to ask, then turns to where the answer comes from
    P.hd = [206 + look, 236 + br - ask * 2.2]; P.tilt = look * .02; P.nk = [205 + look * .25, 259 + br * .6 - ask * .6];
    P.h1 = [188 - ask * 5 + wait * 3, 299 - ask * 19]; P.e1 = [195 - ask * 5, 278 - ask * 2];
    P.h2 = [221 + ask * 6, 296 - ask * 15]; P.e2 = [213 + ask * 5, 278 - ask * 1];
    const sway = noise1(q * .9, 4) * 1.1; P.hp = [204.5 + sway, 297]; P.bd = [204 + sway * .7, 278];
    for (const k of ['hd', 'nk', 'bd', 'hp', 'e1', 'h1', 'e2', 'h2']) P[k][1] += crouch - hopY;
    for (const k of ['k1', 'f1', 'k2', 'f2']) P[k][1] -= hopY; P.k1[0] -= crouch * .8; P.k2[0] += crouch * .8;
    P.h1[1] -= hopY * 2.2; P.h2[1] -= hopY * 2.2; P.h1[0] -= hopY * .8; P.h2[0] += hopY * .8;
    return { P, behind: false };
  }
  if (t < T.hop) {                                                    // round the back of the desk
    const u = seg(q, T.walk, T.hop), x = lerp(204.5, 42, sineIO(u * .96 + .02)), ph = u * TAU * 3.1, bob = Math.abs(Math.sin(ph)) * 2.6, amp = Math.sin(Math.PI * clamp(u * 1.05)) * 1;
    const hp = [x, 298 - bob], nk = [x - 3.5 * amp, 260 - bob], leg = o => { const s = Math.sin(ph + o), l = Math.max(0, Math.cos(ph + o)); return [x - s * 17 * amp + (o ? 3 : -3) * (1 - amp) * 3, 343 - l * 9 * amp]; };
    const f1 = leg(0), f2 = leg(Math.PI), arm = o => { const s = Math.sin(ph + o); return [nk[0] + s * 13 * amp + (o ? 7 : -7) * (1 - amp) - 2, nk[1] + 34 - Math.abs(s) * 5 * amp]; }, h1 = arm(Math.PI), h2 = arm(0);
    P = { hd: [x - 5 * amp, 236 - bob], nk, bd: [x - 1.5, 279 - bob], hp, k1: ik(hp, f1, 25, 25, 1), f1, k2: ik(hp, f2, 25, 25, 1), f2, e1: ik(nk, h1, 20, 20, -1), h1, e2: ik(nk, h2, 20, 20, -1), h2, hr: 1, tilt: 0 };
    return { P, behind: x > 66, front: true };
  }
  const land = mapPose(STAND, p => [p[0] - 162.5, p[1]]);
  if (t < T.sit) { const u = seg(q, T.hop, T.sit), a = Math.sin(Math.PI * Math.min(1, u * 2.6)) * (u < .39 ? 1 : 0), v = sm(seg(u, .3, 1)); P = mixPose(land, SIT, v); const up = Math.sin(Math.PI * v) * 17; for (const k in P) if (P[k].length) P[k][1] += (k[0] === 'f' ? 0 : a * 7) - up; return { P, behind: false }; }
  const sq = 1 - settle(t - T.sit, 1.6, 7); P = mapPose(SIT, p => [...p]);
  for (const k of ['hd', 'nk', 'bd', 'e1', 'e2']) P[k][1] += sq * 5 + br * .7;
  const typing = (t > T.keys && t < T.modem[0]) ? 1 : 0; if (typing) { P.h1[1] -= Math.max(0, Math.sin(q * 41)) * 4; P.h2[1] -= Math.max(0, Math.cos(q * 37)) * 4; P.h1[0] += noise1(q * 9, 1) * 3; P.h2[0] += noise1(q * 9, 5) * 3; }
  const lean = sm(seg(q, T.modem[0] + .1, T.modem[0] + .7)); if (lean > 0) { const L = mapPose(LEAN, p => [...p]); for (const k of ['hd', 'nk', 'bd']) L[k][1] += br * .8;
    L.f2 = [29 + Math.sin(q * 5.2) * 6, 322 - Math.abs(Math.cos(q * 5.2)) * 1.5]; P = mixPose(P, L, lean); }     // the free leg swings while the modem sings
  const hey = sm(seg(q, T.welcome, T.welcome + .25)); if (hey > 0) { P.hd[0] += hey * 9; P.hd[1] += hey * 1; P.nk[0] += hey * 5; P.bd[0] += hey * 2; P.h1 = [lerp(P.h1[0], 80, hey), lerp(P.h1[1], 248, hey)]; P.e1 = [lerp(P.e1[0], 54, hey), lerp(P.e1[1], 254, hey)]; }
  return { P, behind: false };
}
function chair(c, x, w, b) { // from the second panel
  const o = { b, fill: '#fff', close: true }, m = a => a.map(p => [p[0] - 544 + x, p[1]]);
  poly(c, m([[555, 298], [547, 343], [555, 343.5], [561, 298]]), w, o); poly(c, m([[589, 298], [596, 342], [604, 341.5], [595, 298]]), w, o);
  poly(c, m([[530.5, 220], [537, 218.5], [541, 240], [547, 268], [553, 288], [545.5, 288], [539, 258], [533, 237]]), w, o);
  poly(c, m([[544, 288.5], [572, 287.5], [599, 285.5], [603, 289], [602.5, 296.5], [575, 297], [546, 298.5], [543, 293]]), w, o);
}
function sceneA(c, W, H, t, A) {
  const S = A.sprites, b = boilOf(t), cam = { x: kf(t, [[0, 236], [3.2, 238], [7.0, 236], [9.3, 80], [10.4, 86], [13.3, 87], [15.1, 100, ei]]), y: kf(t, [[0, 186], [3.2, 190], [7, 200], [9.3, 262], [10.4, 181], [13.3, 180], [15.1, 214, ei]]), s: kf(t, [[0, 2.52], [6.6, 2.86], [9.3, 3.9], [10.4, 2.98], [13.3, 3.05], [15.1, 4.9, ei]]) };
  view(c, W, H, cam);
  // the panel border opens outward and lets us in
  const g = eo(seg(t, .5, 3.4)); if (g < 1) { const e = g * 190; c.globalAlpha = 1 - sm(seg(g, .55, 1)); poly(c, [[1 - e, 1 - e * .6], [471 + e, 1 - e * .6], [471 + e, 371 + e * .6], [1 - e, 371 + e * .6]], 3.6, { b, close: true }); c.globalAlpha = 1; }
  const { P, behind, front } = kidA(t), cx = lerp(43, 9, smoother(seg(t, T.chair, T.chair + .55))), kid = () => figure(c, P, t < T.walk ? A.rings.kid : A.rings.kidSit, { w: 4.1, b });
  if (!behind && front) { chair(c, cx, 4.1, b); sprite(c, S.desk, { b }); kid(); }
  else if (behind) { chair(c, cx, 4.1, b); kid(); sprite(c, S.desk, { b }); }
  else { chair(c, cx, 4.1, b); sprite(c, S.desk, { b }); kid(); }
  // lettering
  const off = seg(t, T.clearA, T.clearA + .45);
  lettering(c, S.mom, seg(t, T.mom, T.momEnd), { b, q: off }); mark(c, S.mom_t, eo(seg(t, T.mom + .1, T.mom + .45)), { b, up: true, q: off, box: TAIL.mom_t });
  lettering(c, S.okay, seg(t, T.okay, T.okayEnd), { b, q: off }); mark(c, S.okay_t, eo(seg(t, T.okay - .15, T.okay + .15)), { b, q: off, box: TAIL.okay_t });
  if (t > T.okay - .25 && off < 1) { c.save(); c.globalAlpha = 1 - off; const pu = 1 + .1 * Math.sin(twos(t) * 9) * (t < T.needEnd ? 1 : 0); c.translate(452, 112); c.scale(pu, pu); c.translate(-452, -112); sprite(c, S.okay_b, { b, fill: null }); c.restore(); }
  mark(c, S.okay_l, seg(t, T.need - .15, T.need), { b, q: off, box: TAIL.okay_l }); lettering(c, S.need, seg(t, T.need, T.needEnd), { b, q: off });
  // the modem
  if (t > 9.9) { const mo = S.modem, sh = t < T.modemEnd ? 1.5 : 0, ln = [0, 1, 2].map(i => ({ glyphs: mo.glyphs.filter(g => g.l === i) })), en = [10.65, 11.25, T.modemEnd];
    ln.forEach((l, i) => lettering(c, cached(mo, 'l' + i, () => l), seg(t, T.modem[i], en[i]), { b, shake: t < en[i] + .1 ? sh * (i === 2 ? 1.6 : 1) : 0, seed: i, t: twos(t) }));
    mark(c, S.modem_l, seg(t, T.welcome - .15, T.welcome), { b, box: TAIL.modem_l }); lettering(c, S.welcome, seg(t, T.welcome, T.welcome + .3), { b });
    if (t > T.modem[0]) { mark(c, S.bolt, eo(seg(t, T.modem[0], T.modem[0] + .15)), { b: Math.floor(t * 12) % 4, up: true, box: TAIL.bolt }); if (Math.floor(t * 6) % 3 || t > T.modemEnd) sprite(c, S.spark, { b, fill: null }); } }
  return cam;
}

/* ---------- B. night falls; the screen stays ---------- */
const SCREEN = [[442, 496], [500, 495], [560, 494.5], [610, 494], [664.5, 493], [664, 530], [663, 570], [664, 610], [666, 640], [610, 640.5], [555, 639.5], [500, 639], [444, 640], [443, 600], [443, 560], [441.5, 525]];
function inkFlood(c, W, H, p, t) { // a closed, breathing edge of ink that contracts to the shape of the screen
  const K = H / 1080, n = 420, pts = [], s = 1.72, e = smoother(p), hw = 111 * s * K, hh = 72.7 * s * K, env = Math.sin(Math.PI * Math.min(1, e * .96 + .04));
  for (let i = 0; i < n; i++) { const a = i / n * TAU, ca = Math.cos(a), sa = Math.sin(a), rr = Math.min(hw / Math.max(1e-6, Math.abs(ca)), hh / Math.max(1e-6, Math.abs(sa)));
    const f = noise2(ca * 9 + 3, sa * 9 + t * .25, 5), run = Math.pow(Math.max(0, f), 1.6) * 330, nz = (noise2(ca * 2.1 + 5, sa * 2.1 + t * .5, 2) * 210 - run + noise2(ca * 30, sa * 30, 8) * 13) * K * env, r = Math.max(rr * (e > .9 ? 1 : .6), lerp(1240 * K + nz, rr + nz * .35, e)); pts.push([W / 2 + ca * r, H / 2 + sa * r]); }
  c.setTransform(1, 0, 0, 1, 0, 0); c.beginPath(); c.rect(0, 0, W, H); pts.forEach((q, i) => c[i ? 'lineTo' : 'moveTo'](q[0], q[1])); c.closePath(); c.fillStyle = '#000'; c.fill('evenodd');
}
function sceneB(c, W, H, t) {
  const up = sm(seg(t, T.inkEnd - .25, T.inkEnd + .75)), b = boilOf(t), K = H / 1080;
  const z = Math.exp(kf(t, [[T.inkEnd - .1, Math.log(1.72)], [16.2, Math.log(2.15), x => x * x], [T.white, Math.log(16), x => .28 * x + .72 * x * x]]));
  c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#000'; c.fillRect(0, 0, W, H); view(c, W, H, { x: 555, y: 568, s: z });
  const flick = 1 + noise1(t * 11, 3) * .035, g1 = c.createRadialGradient(555, 568, 90, 555, 568, 285); g1.addColorStop(0, `rgba(175,175,175,${.95 * up * flick})`); g1.addColorStop(.45, `rgba(110,110,110,${.55 * up * flick})`); g1.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g1; c.fillRect(100, 200, 910, 760);
  const lv = v => `rgb(${Math.round(v * up)},${Math.round(v * up)},${Math.round(v * up)})`, P = (a, col, w = 0, ink = '#000') => poly(c, a, w, { b, close: true, fill: col, ink, amp: .7 });
  P([[304, 726], [430, 723], [555, 722.5], [700, 726], [782, 725], [781, 768], [304, 757]], lv(104)); P([[327, 765], [430, 762], [555, 764], [770, 768], [768, 1200], [330, 1200]], lv(104));                                         // desk
  P([[494, 674], [609, 674], [611, 690], [621, 705], [486, 705], [492, 692]], lv(112));                                                                        // stand
  P([[366, 710], [480, 707], [560, 709], [669, 709], [669, 721], [540, 722], [368, 721]], lv(104)); for (const [x, w, y = 702.5, h = 4] of [[376, 14], [399, 11], [420, 12], [446, 72, 699, 7], [526, 13, 698, 7], [545, 11, 699, 6], [559, 14, 698, 7], [577, 18, 699, 6], [624, 12], [645, 10], [662, 4]]) P([[x, y], [x + w, y - .6], [x + w, y + h], [x, y + h]], lv(104)); // keyboard
  P([[705, 718], [707, 709], [716, 705.5], [727, 706], [733, 713], [734, 718]], lv(104));                                                                     // mouse
  const g = c.createRadialGradient(555, 568, 60, 555, 568, 205); g.addColorStop(0, lv(205 * flick)); g.addColorStop(.62, lv(176 * flick)); g.addColorStop(1, lv(116));
  P([[411, 468], [470, 465.5], [540, 463], [600, 465], [690, 462.5], [697, 463], [697, 520], [695.5, 570], [697.5, 610], [695.5, 674], [600, 671.5], [520, 670.5], [413, 669.5], [411, 600], [412, 540]], g);
  const dk = lv(62); for (const [x, y, w] of [[448, 656, 25], [590, 657, 12.5], [609, 656, 13], [627, 655.5, 12], [643, 655, 22]]) poly(c, [[x, y], [x + w, y - 1.5], [x + w, y + 4.5], [x + .5, y + 5.5]], 2.4, { b, close: true, ink: dk, amp: .4 });
  poly(c, SCREEN, 5 * up, { b, close: true, fill: '#fff', ink: lv(128), amp: .5 });
}

/* ---------- C. WHEEE! ---------- */
const X2 = 2, PATH = [[176, 956], [235, 975], [300, 988], [378, 967], [410, 945], [445, 932], [490, 922], [509, 940], [508, 960], [492, 976], [475, 995], [462, 1015], [448, 1029], [430, 1033], [418, 1021], [424, 1007], [439, 1006], [455, 1018], [470, 1033], [488, 1048], [513, 1058], [545, 1076], [572, 1081], [586, 1070], [591, 1050], [597, 1030], [612, 1005], [637, 980], [668, 952], [706, 925], [750, 895], [795, 868], [838, 852], [890, 846], [945, 850], [1010, 852], [1070, 866], [1120, 905], [1160, 960], [1200, 1000]].map(p => [p[0] * X2, p[1] * X2]);
const TR = (() => { const q = []; for (let i = 0; i < PATH.length - 1; i++) { const g = k => PATH[clamp(k, 0, PATH.length - 1)], [a, b, d, e] = [g(i - 1), g(i), g(i + 1), g(i + 2)]; for (let k = 0; k < 24; k++) { const u = k / 24, f = j => .5 * (2 * b[j] + (d[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * u * u + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * u * u * u); q.push([f(0), f(1)]); } } q.push(PATH[PATH.length - 1]); let L = 0; const s = [0]; for (let i = 1; i < q.length; i++) s.push(L += Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1])); return { q, s, L }; })();
const at = d => { d = clamp(d, 0, TR.L); let lo = 0, hi = TR.s.length - 1; while (hi - lo > 1) { const m = lo + hi >> 1; TR.s[m] <= d ? lo = m : hi = m; } const f = (d - TR.s[lo]) / (TR.s[hi] - TR.s[lo] || 1), a = TR.q[lo], b = TR.q[hi]; return [lerp(a[0], b[0], f), lerp(a[1], b[1], f), Math.atan2(b[1] - a[1], b[0] - a[0])]; };
const near = (x, y) => { let k = 0, m = 1e9; TR.q.forEach((p, i) => { const d = Math.hypot(p[0] - x * X2, p[1] - y * X2); if (d < m) m = d, k = i; }); return TR.s[k]; };
const DW = near(637, 980), DB = near(890, 846), D1 = near(509, 940), DL = near(430, 1033);
const dist = t => kf(t, [[T.fly, 0], [20.3, D1 * .9, x => x * x * (1.6 - .6 * x)], [21.0, DL, x => x], [T.whee + .15, DW - 60, x => x], [22.7, DW + 40, x => 1.35 * x - .35 * x * x], [25.4, DB, x => sineIO(x)], [T.rest, TR.L, x => 1 - Math.pow(1 - x, 2.2)]]);
const B0 = { hd: [12, -19], nk: [4, -11], bd: [1, -6], hp: [-1, 1], e1: [-6, -14], h1: [-15, -16], e2: [10, -5], h2: [17, 4], k1: [2, 13], f1: [-16, 16], k2: [-6, 13], f2: [-18, 25], hr: 1, tilt: 0 };
function bubbleKid(c, x, y, k, t, A, { sp = 0, dir = 0, rot = 0, b = 0, w = 4.1, limbs = 1, ring, rk = 1, outline = 1, head = 1 } = {}) {
  const q = twos(t), st = clamp(sp / 900, 0, .16); if (outline) pen(c, ringPts(ring, x, y, k * rk, 0, 1 + st, 1 - st * .8, dir), w, { b, close: true, fill: '#fff', seed: 3, amp: .5 });
  if (limbs <= 0) return; const cs = Math.cos(rot), sn = Math.sin(rot), fl = .5 + clamp(sp / 500), P = mapPose(B0, (p, j) => { let [u, v] = p; const a = { h1: 5, h2: 5, f1: 5, f2: 5, e1: 2, e2: 2, k1: 2, k2: 2, hd: 1.2 }[j] || 0, n = j.charCodeAt(0) * 3 + j.charCodeAt(1); u += noise1(q * 3.1, n) * a * fl; v += noise1(q * 3.4, n + 40) * a * fl; return [x + (u * cs - v * sn) * k, y + (u * sn + v * cs) * k]; });
  figure(c, P, A.rings.bubKid, { w: w * .97, b, k, limbs, head });
  if (outline && limbs < 1) pen(c, ringPts(ring, x, y, k * rk, 0, 1 + st, 1 - st * .8, dir), w, { b, close: true, seed: 3, amp: .5 });   // his head must not erase the bubble as he fades
}
const bubRing = (A, t) => { const R = A.rings, L = [R.bub0, R.bub1, R.bub2, R.bub3, R.bub4], u = clamp((t - T.fly) / 1.5, 0, 3.999), i = Math.floor(u); return ringMix(L[i], L[i + 1], sm(u - i)); };
const FAR = [[-190, 1640, .55], [420, 2330, .7], [760, 1560, .5], [1210, 2360, .62], [1520, 1480, .5], [2560, 1500, .55], [2680, 2230, .66], [2250, 2380, .5], [1700, 2440, .45], [130, 1330, .5]];
function sceneC(c, W, H, t, A) {
  const S = A.sprites, b = boilOf(t), d = dist(t), [px, py, dir] = at(d), sp = (dist(t + .04) - dist(t - .04)) / .08, lag = at(dist(t - .16)), ahead = at(d + clamp(sp * .22, 0, 150));
  const cl = sm(seg(t, 27.6, 30.6)), cam = { x: lerp(lerp(lag[0], ahead[0], .62), px, cl), y: lerp(lerp(lag[1], ahead[1], .62), py, cl), s: 1 };
  cam.s = Math.exp(kf(t, [[T.dot, Math.log(3.5)], [T.fly + .2, Math.log(4.2)], [20.6, Math.log(2.55)], [22.6, Math.log(2.9)], [24.6, Math.log(2.02)], [26.9, Math.log(2.1)], [30.8, Math.log(290 / 35)]]));
  cam.x = lerp(cam.x, lerp(cam.x, 1890, .45), sm(seg(t, 23.3, 24.8)) * (1 - sm(seg(t, 26.2, 27.8)))); cam.y = lerp(cam.y, lerp(cam.y, 1872, .95), sm(seg(t, 23.3, 24.8)) * (1 - sm(seg(t, 26.2, 27.8))));
  cam.y += lerp(0, 40 / cam.s, cl); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#fff'; c.fillRect(0, 0, W, H);
  const lone = seg(t, T.fade, T.fade + 1.8);
  // others, far off (they move slower than we do)
  FAR.forEach(([x, y, z], i) => { const go = seg(t, T.fade - .3 + i * .16, T.fade - .1 + i * .16); if (go >= 1) return; const par = .55 + z * .3; view(c, W, H, { x: cam.x * par + x * (1 - par) + 0, y: cam.y * par + y * (1 - par), s: cam.s * (.55 + z * .5) }); const X = x + noise1(t * .25, i) * 26, Y = y + noise1(t * .22, i + 30) * 26, on = sm(seg(t, 19.6 + i * .28, 20.1 + i * .28)); if (!on) return;
    c.save(); c.translate(X, Y); c.scale(on * (1 + go * .35), on * (1 + go * .35)); c.globalAlpha = 1 - go; pen(c, ringPts(A.rings.bub2, 0, 0, .92, i), 3, { b, close: true, fill: '#fff', ink: 120, seed: i }); const f = S['f' + (1 + i % 5)]; c.rotate(noise1(t * .3, i + 9) * .8 + i); c.scale(.8, .8); c.translate(-f.w / 2, -f.h / 2); sprite(c, f, { b, ink: 120, fill: null }); c.restore(); });
  view(c, W, H, cam); const er = 1 - lone;
  // dashed wake
  if (er > 0) { const w = 3.7 * er; for (let s = 6; s < d - 48; s += 22) { const a = at(s), e = at(s + 11), age = seg(d - s, 0, 40); if (Math.abs(a[0] - cam.x) * cam.s > 1100 || Math.abs(a[1] - cam.y) * cam.s > 700) continue; pen(c, [[a[0], a[1]], [lerp(a[0], e[0], age), lerp(a[1], e[1], age)]], w, { b: b + (s % 3), amp: .5 }); } }
  // WHEEE!
  const wx = 637 * X2 - 637, wy = 980 * X2 - 980, wo = seg(t, 24.4, 24.9); c.save(); c.translate(wx, wy); const wp = seg(t, T.whee, T.whee + .32); lettering(c, S.whee, wp, { b, q: wo, shake: t < T.whee + .9 ? 1.2 : 0, t: twos(t) }); mark(c, S.whee_t, seg(t, T.whee + .1, T.whee + .25), { b, up: true, q: wo, box: TAIL.whee_t }); c.restore();
  // a room full of strangers
  if (t > 22.4 && lone < 1) { c.save(); c.globalAlpha = 1 - lone; const bx = 1950, by = 1965, K = 1.62, gx = noise1(t * .35, 2) * 9, gy = noise1(t * .3, 8) * 9, see = sm(seg(t, 24.3, 24.9)) * (1 - sm(seg(t, 26.7, 27.6))); c.translate(bx + gx, by + gy); c.scale(K, K); const wob = 1 + Math.sin(t * 2.1) * .012 + see * .03 * Math.sin(t * 9); c.save(); c.scale(wob, 2 - wob); c.translate(-995, -962); sprite(c, S.blob, { b, fill: '#fff' }); c.restore();
    [['f1', 977, 912], ['f2', 1027, 934], ['f3', 962, 995], ['f4', 991, 1006], ['f5', 1038, 985]].forEach(([n, x, y], i) => { const f = S[n], q = twos(t), hop = see * Math.abs(Math.sin(q * 7.4 + i * 1.3)) * 6; c.save(); c.translate(x - 995 + noise1(q * .6, i) * 3, y - 962 + noise1(q * .5, i + 7) * 3 - hop); c.rotate(noise1(q * .45, i + 20) * .22 + see * Math.sin(q * 6 + i) * .09); c.translate(-f.w / 2, -f.h / 2); sprite(c, f, { b, fill: null }); c.restore(); }); c.restore(); }
  // the other traveller
  if (t > 23 && lone < 1) { const x = 2180 - (t - 23) * 34, y = 2235 - Math.sin((t - 23) * .8) * 16; for (let s = 0; s < 14; s++) { const X = x + 62 + s * 21, Y = 2235 - Math.sin((t - 23) * .8 - s * .5) * 16 * Math.exp(-s * .05); pen(c, [[X, Y], [X + 11, Y - 1]], 3.4 * er, { b, amp: .5 }); } c.save(); c.globalAlpha = 1 - lone; c.translate(x, y); c.scale(1.35, 1.35); pen(c, ringPts(A.rings.bub2, 0, 0, 1.05), 3.2, { b, close: true, fill: '#fff' }); c.rotate(noise1(t * .5, 3) * .3); c.translate(-25, -14); sprite(c, S.other, { b, fill: null }); c.restore(); }
  // him
  const born = settle(t - T.dot - .05, 1.5, 7), spin = kf(t, [[T.fly, 0], [20.5, .5], [21.2, -TAU * .92 + .4, sineIO], [21.9, -TAU + .1], [T.rest, -TAU + .25], [T.fade + 1, -TAU]]), nod = noise1(t * .6, 2) * .12, still = 1 - sm(seg(t, T.fade, T.fade + 1.4));
  bubbleKid(c, px, py, Math.max(.001, born), t * lerp(.3, 1, still), A, { sp: sp * still, dir, rot: spin + nod, b, w: lerp(4.1, 12 / cam.s, cl), ring: bubRing(A, t), limbs: 1 - sm(seg(t, 29.9, 30.9)), head: 1 - sm(seg(t, 29.9, 30.9)) || .001 });
  return cam;
}

/* ---------- E. the pull-back ---------- */
const MAN = { hd: [225, 197], nk: [227, 211], bd: [225, 221], hp: [220.5, 230], e1: [220, 221], h1: [210, 229], e2: [233.5, 222], h2: [235, 233], k1: [206.5, 237], f1: [226, 246.5], k2: [212.5, 240], f2: [221, 256], hr: 1, tilt: 0 };
const FACE = { ...MAN, nk: [228.6, 209.6], bd: [228.9, 221], hp: [229.2, 232], e1: [225, 221], h1: [221.6, 231], e2: [232, 220], h2: [235, 231] };
const SHE = { hd: [160, 199], nk: [154, 212], bd: [153.5, 221], hp: [152, 229], e1: [146, 220], h1: [137, 232], e2: [164, 219.5], h2: [177, 219.5], k1: [155, 247], f1: [137, 239.5], k2: [148, 243], f2: [133, 249] };
const EYE = [193.5, 212];                                       // the point the whole world recedes from
const POCK = [[-120, -168, 10, 9, 0], [58, -161, 13, 12, 1], [128, -159, 14, 7, .7], [-158, 135, 7.5, 9, 0], [-29, 147, 6, 11, .3], [125, 130, 11, 7, -.3], [-262, -60, 11, 8, .5], [246, 22, 9, 12, .2], [-236, 172, 12, 7, -.4], [282, -128, 7, 9, 0], [-318, -170, 8, 8, 0], [300, 158, 10, 7, .8]].map(p => [EYE[0] + p[0] * 8.8, EYE[1] + p[1] * 8.8, p[2] * 8.8, p[3] * 8.8, p[4]]);
const FIRST = [[29, 47, 0], [115, 22, 1], [320, 38, 2], [35, 118, 3], [334, 246, 4], [50, 288, 5], [92, 330, 6], [-60, 205, 7], [330, 350, 8], [215, 340, 9], [-95, 70, 10], [420, 150, 11], [440, 300, 12], [-70, 330, 13], [215, 20, 14], [-150, 190, 15], [505, 60, 16], [500, 215, 17], [150, 385, 18], [-140, 330, 19], [60, -60, 20], [260, -70, 21], [400, -40, 22], [-60, -40, 23]];
let SWARM = null;
function swarm() { if (SWARM) return SWARM; const L = FIRST.map(([x, y, i], k) => ({ x, y, i: k, u: 0, r: Math.hypot(x - EYE[0], y - EYE[1]), a: noise1(k * 3.3) * .3, s: k })), g = 60, taken = L.map(q => [q.x, q.y]);
  for (let j = -34; j <= 34; j++) for (let i = -60; i <= 60; i++) { const s = i * 1000 + j, x = EYE[0] + (i + (hash(s * 1.3) - .5) * .9) * g, y = EYE[1] + (j + (hash(s * 2.1 + 5) - .5) * .9) * g, r = Math.hypot(x - EYE[0], (y - EYE[1]) * 1.12); if (r < 330 && taken.some(q => Math.hypot(q[0] - x, q[1] - y) < 92)) continue; if (r < 172) continue;
    if (POCK.some(p => Math.hypot((x - p[0]) / (p[2] + 26), (y - p[1]) / (p[3] + 26)) < 1)) continue;
    if (r < 330) taken.push([x, y]); L.push({ x, y, i: Math.floor(hash(s * 3.7) * 997), u: hash(s * 4.1 + 2), r, a: (hash(s * 5.9) - .5) * 2 * Math.PI * (hash(s) < .55 ? .35 : 1), s: Math.floor(hash(s * 7.7) * 9999) }); }
  return SWARM = L; }
const mk = (w, h) => G.IF.canvas(Math.ceil(w), Math.ceil(h));
const chip = (o, px, b, ink, K) => cached(o, `m${px}|${b}|${K}`, () => { const R = Math.hypot(o.w, o.h) / 2 + 5, k = px / 65 * K, cv = mk(R * 2 * k, R * 2 * k), x = cv.getContext('2d'); x.setTransform(k, 0, 0, k, R * k, R * k); sprite(x, o, { b, ink, fill: '#fff', bold: px < 90 ? .9 : 0 }); return { cv, R }; });
const TIERS = [230, 150, 95, 60, 38];
function sceneE(c, W, H, t, A) {
  const S = A.sprites, b = boilOf(t), K = H / 1080, q = twos(t), s0 = 290 / 12.5;
  const ls = kf(t, [[T.pull1, Math.log(s0)], [T.notf + .2, Math.log(3.75), x => { const v = smoother(x); return v; }], [T.pull2, Math.log(3.45), x => x], [T.silence, Math.log(.305), x => { const a = .16; return x < a ? x * x / (2 * a) / (1 - a / 2 - .11) : x > .78 ? 1 - Math.pow(1 - x, 2) / (2 * .22) / (1 - a / 2 - .11) : (x - a / 2) / (1 - a / 2 - .11); }], [T.hush + 1, Math.log(.262), x => 1 - Math.pow(1 - x, 1.5)], [60, Math.log(.255)]]);
  const s = Math.exp(ls), w1 = sm(seg(Math.log(s0) - ls, .2, Math.log(s0 / 3.75))), w2 = sm(seg(ls, Math.log(1.5), Math.log(3.2)));
  // framing: his face -> the two of them under the words -> the centre of everything
  const cam = { s, x: lerp(225, lerp(EYE[0], 195, w2), w1), y: lerp(197 + 40 / s0, lerp(EYE[1] - 6 / s, 176, w2), w1) }; c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = '#fff'; c.fillRect(0, 0, W, H);
  const P2 = (x, y) => [W / 2 + (x - cam.x) * s * K, H / 2 + (y - cam.y) * s * K];
  /* the crowd */
  const gone = seg(t, T.hush, T.hush + 1.5), px = 65 * s;
  if (t > T.pull1 && gone < 1) { const hx = 1010 / s + 40, hy = 600 / s + 40, ramp = sm(seg(t, T.pull2 - 1.5, T.silence - 1.2)), dashA = '#666';
    for (const a of swarm()) { if (Math.abs(a.x - cam.x) > hx || Math.abs(a.y - cam.y) > hy) continue; const den = Math.max(lerp(.42, .62, ramp), clamp(lerp(.15, .5, ramp) + ramp * a.r / 1900)); if (a.u > den && a.u > 0) continue;
      const near = 1 - sm(seg(t, T.pull1 + 1.0, T.notf + .3)); if (near > 0 && a.r > 60) { if (near >= 1) continue; }
      const out = clamp(gone * 2.2 - a.u * 1.2); if (out >= 1) continue; const dx = noise1(q * .5, a.s) * 7, dy = noise1(q * .45, a.s + 77) * 7, pull = 1 - .06 * seg(t, T.notf, T.silence) * (a.r < 700 ? 1 : 0), jx = EYE[0] + (a.x - EYE[0]) * pull + dx, jy = EYE[1] + (a.y - EYE[1]) * pull + dy, p = P2(jx, jy);
      const size = px * (.86 + .28 * hash(a.s)), tj = size * (.8 + .4 * hash(a.s + 3)), sh = (1 - out) * (1 - near * .999);
      if (tj > 40) { const ti = TIERS.find((v, i) => i === TIERS.length - 1 || size > TIERS[i + 1] * 1.05) , m = chip(A.agents[a.i % A.agents.length], ti, (b + a.s) % 2, 82, K), R = m.R * size / 65 * K * sh; if (R < .3) continue; const r = (a.a * (a.i < 24 && a.u === 0 ? 1 : .5)) + noise1(q * .33, a.s + 9) * .22; c.setTransform(Math.cos(r), Math.sin(r), -Math.sin(r), Math.cos(r), p[0], p[1]); c.drawImage(m.cv, -R, -R, R * 2, R * 2); }
      else if (tj > 21) { const g = A.glyphs[a.i % A.glyphs.length], r = a.a * .25 + noise1(q * .4, a.s) * .3, k = size / 17.5 * K * sh; c.setTransform(Math.cos(r) * k, Math.sin(r) * k, -Math.sin(r) * k, Math.cos(r) * k, p[0], p[1]); c.fillStyle = dashA; c.fill(cached(g, 'p', () => tracePath(g.p, 0, .2)), 'evenodd'); }
      else { const r = Math.PI / 2 + a.a + noise1(Math.floor(t * 8) * .9, a.s) * .22, l = Math.max(9, size * .74) * .5 * K * sh; c.setTransform(1, 0, 0, 1, p[0], p[1]); c.beginPath(); c.moveTo(-Math.cos(r) * l, -Math.sin(r) * l); c.lineTo(Math.cos(r) * l, Math.sin(r) * l); c.strokeStyle = dashA; c.lineCap = 'butt'; c.lineWidth = (4.4 + 2.2 * clamp(a.r / 3300)) * K * Math.min(1, sh * 1.6); c.stroke(); } }
    // other clearings, other people, too far to reach
    const pk = sm(seg(ls, Math.log(1.1), Math.log(.5))) * (1 - gone); if (pk > 0) { c.save(); c.globalAlpha = pk; view(c, W, H, cam); POCK.forEach((p, i) => pen(c, Array.from({ length: 11 }, (_, j) => { const a = j / 11 * TAU + p[4], r = 1 + (hash(i * 31 + j) - .5) * .42; return [p[0] + Math.cos(a) * p[2] * r, p[1] + Math.sin(a) * p[3] * r]; }), 6 / s, { b, ink: 102, close: true, fill: '#fff', amp: 1.2, seed: i })); c.restore(); } }
  view(c, W, H, cam); const lw = Math.min(12.5, Math.max(3.1, 4.75 * Math.pow(s, .82))) / s, br = Math.sin(q * 1.5) * .35;
  /* her */
  const sheOut = seg(t, T.hush + .2, T.hush + 1.2);
  if (t > T.pull1 && sheOut < 1) { const still = mapPose(SHE, p => [...p]), hand = sm(seg(q, T.pull1 + 1.6, T.pull1 + 2.5)), dr = seg(t, T.notfEnd + .6, T.notfEnd + 1.3) * 0; c.save(); c.globalAlpha = 1 - sheOut; const bob = noise1(q * .5, 12) * .8; c.translate(0, bob);
    still.h2 = [lerp(166, 177, hand), lerp(228, 219.5, hand) + dr]; still.e2 = [lerp(160, 164, hand), lerp(222, 219.5, hand)]; figure(c, still, A.rings.man, { w: lw, b, head: false, amp: .2 });
    const far = sm(seg(ls, Math.log(6.2), Math.log(4.6)));
    if (far < 1) { c.save(); c.translate(154, 212); c.scale(.179, .179); sprite(c, S.sheHead, { b, bold: Math.max(0, lw / .179 - 5) * .35, amp: 1 }); c.restore(); }
    if (far > 0) { c.save(); c.globalAlpha *= far; c.translate(154, 212); sprite(c, S.sheHeadS, { b, bold: Math.max(0, lw - 4.2), amp: .2 }); c.restore(); }
    if (s > .8) { c.save(); c.translate(still.h2[0], still.h2[1]); c.rotate(.28 + (1 - hand) * .5); c.scale(.2, .2); c.translate(2, 0); sprite(c, S.recipe, { b, bold: Math.max(0, Math.min(2.2, lw / .2 - 5)), amp: .8 }); c.restore(); } else poly(c, [[180, 210], [192, 215], [185, 230], [174, 224]], lw, { close: true, fill: '#fff', amp: 0 }); c.restore(); }
  /* him */
  const m = sm(seg(t, T.face, T.faceEnd)), toMan = sm(seg(t, T.pull1 + .5, T.pull1 + 2.3)), P = mixPose(FACE, MAN, toMan), sad = sm(seg(q, T.blink, T.blink + .7)), no = sm(seg(q, T.notf - .35, T.notf + .1)) * (1 - sm(seg(q, T.pull2 - .5, T.pull2 + .8)));
  P.hd = [P.hd[0] + sad * -.35 * (1 - toMan) + no * 1.0, P.hd[1] + br * .5 * (s > 2 ? 1 : 0) + sad * .55 * (1 - toMan) - no * .4]; P.tilt = no * .06 - sad * .05 * (1 - toMan); P.nk[1] += br * .35 * (s > 2 ? 1 : 0); P.h1 = [P.h1[0] - no * 2, P.h1[1] - no * 3];
  const bubR = bubRing(A, 31.1).map(r => r / 35 * 12.5), ring = m < 1 ? ringMix(bubR, A.rings.face, m, 1, 12.5 / 76) : ringMix(A.rings.face, A.rings.man, toMan, 12.5 / 76, 12.5 / 12);
  if (t < T.faceEnd + 1.2) { const g = seg(t, T.face + .5, T.faceEnd + .5), cut = (a, z, d) => [lerp(a[0], z[0], d), lerp(a[1], z[1], d)]; if (g > 0) { pen(c, [P.nk, cut(P.nk, P.hp, g)], lw, { b, amp: .08 }); pen(c, [P.nk, cut(P.nk, P.h1, g * .5), cut(P.nk, P.h1, g)], lw, { b, amp: .08, seed: 2 }); pen(c, [P.nk, cut(P.nk, P.h2, g * .5), cut(P.nk, P.h2, g)], lw, { b, amp: .08, seed: 3 }); } pen(c, ringPts(ring, P.hd[0], P.hd[1], 1, P.tilt), lw, { b, close: true, fill: '#fff', amp: .05 }); }
  else figure(c, P, ring, { w: lw, b, amp: s > 6 ? .07 : .2 });
  /* words */
  const nq = seg(t, T.pull2 + .5, T.pull2 + 1.5); lettering(c, S.notf, seg(t, T.notf, T.notfEnd), { b, q: nq }); mark(c, S.notf_t, eo(seg(t, T.notf - .1, T.notf + .2)), { b, up: true, q: nq, box: TAIL.notf_t });
  if (t > T.miss - .35 && gone < 1) { const o = eo(seg(t, T.miss - .35, T.miss)), mo = P2(EYE[0], 205), k = 2.95 * K; c.save(); c.globalAlpha = 1 - sm(seg(t, T.hush - .3, T.hush + .5)); c.setTransform(k * lerp(.9, 1, o), 0, 0, k * lerp(.9, 1, o), mo[0], mo[1]); c.globalAlpha *= o; sprite(c, S.missB, { b }); lettering(c, S.miss, seg(t, T.miss, T.missEnd), { b }); c.restore(); }
  return cam;
}

/* ---------- credits, set in letters harvested from the comic ---------- */
function setLine(c, A, str, x, y, h, p, b, ink = 0) { const k = h / 24, adv = ch => ch === ' ' ? 13 : ch === '-' ? 15 : (A.abc[ch] ? A.abc[ch].w + 3.4 : 10); let w = 0; for (const ch of str) w += adv(ch); let X = x - w * k / 2; [...str].forEach((ch, i) => { const on = sm(clamp(p * (str.length + 4) - i, 0, 4) / 4); if (on > 0 && ch !== ' ') { c.save(); c.globalAlpha *= on; c.translate(X, y); c.scale(k, k); if (ch === '-') pen(c, [[2, -11], [11, -12]], 3.8, { ink, b }); else { const g = A.abc[ch]; if (g) { c.fillStyle = grey(ink); c.fill(cached(g, 'p' + b, () => tracePath(g.p, b)), 'evenodd'); } } c.restore(); } X += adv(ch) * k; }); }
function credits(c, W, H, t, A) { const K = H / 1080, b = boilOf(t); c.setTransform(K, 0, 0, K, W / 2, H / 2); const out = 1 - sm(seg(t, 59.55, 59.95)); c.save(); c.globalAlpha = out;
  setLine(c, A, 'INTERNET FRIENDS', 0, 190, 58, seg(t, T.credit, T.credit + .8), b); setLine(c, A, 'ADAPTED FROM THE COMIC BY RANDALL MUNROE', 0, 262, 34, seg(t, T.credit + .35, T.credit + 1.2), b, 40); setLine(c, A, 'XKCD.COM/3338     CC BY-NC 2.5     PROOF OF CONCEPT', 0, 322, 27, seg(t, T.credit + .7, T.credit + 1.5), b, 90); c.restore(); }

function draw(c, W, H, t, A) {
  t = clamp(t, 0, T.dur - 1e-4); c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = '#fff'; c.fillRect(0, 0, W, H);
  if (t < T.inkEnd) { sceneA(c, W, H, t, A); const wh = sm(seg(t, 14.45, 14.85)); if (wh > 0) { c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = `rgba(255,255,255,${wh})`; c.fillRect(0, 0, W, H); } if (t > T.ink) inkFlood(c, W, H, seg(t, T.ink, T.inkEnd), t); }
  if (t >= T.inkEnd - .001 && t < T.white) sceneB(c, W, H, t);
  if (t >= T.white && t < T.face) sceneC(c, W, H, t, A);
  if (t >= T.face) { sceneE(c, W, H, t, A); if (t > T.credit) credits(c, W, H, t, A); }
  c.restore();
}
G.IF.POC = { draw, setLine, T, dist, at, kidA, dur: T.dur };
})(typeof globalThis !== 'undefined' ? globalThis : window);
