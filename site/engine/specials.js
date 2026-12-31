/* Business: the moments that belong to one panel only. fig / prop return offsets; under / over draw. */
(function (G) {
const { TAU, clamp, lerp, sm, smoother, eo, noise1, hash, jit, twos, grey, boilOf } = G.IF, F = G.IF.FILM, S = F.SPECIAL = {};
const who = (R, i) => i === 'kid' ? (R.kid ?? (R.kid = R.figs.findIndex(f => f.home >= 0))) : i, home = (R, i) => R.figs[who(R, i)] ? R.figs[who(R, i)].home : -9;
const carry = (i, f) => ({ fig: (q, P, o) => { if (q.i === who(o.R, i)) { const m = f(o); P.dx += m.dx || 0; P.dy += m.dy || 0; P.rot += m.rot || 0; if (m.rot && q.home >= 0) { const c = o.R.props[q.home].c, x = q.c[0] - c[0], y = q.c[1] - c[1], C = Math.cos(m.rot), S = Math.sin(m.rot); P.dx += x * C - y * S - x; P.dy += x * S + y * C - y; } return {}; } }, prop: (p, o) => p.i === home(o.R, i) || p.home >= 0 && p.home === home(o.R, i) ? f(o) : null });
const say = (o, i) => o.v - (o.S.b[i] ? o.S.b[i].t : 1e9);
const inn = (p, x0, y0, x1, y1) => p.c[0] > x0 && p.c[0] < x1 && p.c[1] > y0 && p.c[1] < y1;
/* chapter 2 */
const flick = o => { const u = o.v - 1.0; return u < 0 ? { dx: -13 - 5 * sm(o.v) } : { dx: -18 + 330 * u + 210 * u * u, dy: -Math.sin(Math.min(u, 1) * 2) * 26, rot: u * 3 }; };
S['4.4'] = { fig: (q, P, o) => { if (inn(q, 226, 190, 340, 295)) { const m = flick(o); P.dx = m.dx; P.dy = m.dy || 0; P.rot = m.rot || 0; } }, prop: (p, o) => { if (inn(p, 226, 190, 340, 295)) { const line = !p.f && p.b[2] < 30; if (o.v < 1 && line) return { a: 0 }; const m = flick(o); return line ? { dx: m.dx * .35, dy: 0, a: clamp(1 - (o.v - 1) * 2.2) } : { ...m, rot: 0 }; } if (area(p) > 9000) { const u = o.v - .7, k = u < .3 ? sm(u / .3) * .035 : .035 * Math.exp(-6 * (u - .3)) * Math.cos(20 * (u - .3)); return { sx: 1 - k, sy: 1 + k * .6 }; } } };
const area = p => p.b[2] * p.b[3];
S['5.1'] = (() => { const h = carry(1, o => { const u = Math.max(0, say(o, 2) - .9); return { dx: 38 * u * u, dy: 5 * u * u }; }); return h; })();
S['5.3'] = { prop: (p, o) => { const hi = inn(p, 185, 132, 330, 178); const t0 = hi ? o.D * .52 : p.c[1] / o.R.h * o.D * .36; return o.v < t0 ? { a: 0 } : null; } };
S['6.4'] = carry(0, o => { const u = say(o, 1); return u < 0 ? { dx: -16 * sm(o.v / 1.2), dy: -5 * sm(o.v / 1.2) } : { dx: -16 + 62 * (1 - Math.exp(-7 * u)) + Math.exp(-3 * u) * Math.sin(38 * u) * 5, dy: -5 + 22 * (1 - Math.exp(-6 * u)), rot: .12 * Math.exp(-3 * u) * Math.sin(22 * u) }; });
S['5.4'] = carry(3, o => { const u = say(o, 1); return { dx: -10 * sm(u / .8), dy: -9 * sm(u / .8) }; });
S['6.2'] = carry(1, o => { const u = say(o, 1); return { dx: 26 * sm(u / 1.1), dy: 4 * sm(u) }; });
S['6.1'] = { fig: (q, P, o) => { if (q.i === 0 && say(o, 3) > 0) { P.dx += Math.sin(o.tw * 34) * 1.6; P.head += Math.sin(o.tw * 21) * .07; } } };
/* chapter 3 */
S['8.1'] = { prop: (p, o) => inn(p, 200, 225, 345, 365) || p.b[0] > 200 && p.b[1] > 220 && p.b[1] < 330 ? { dx: 330 * (1 - eo(o.v / .55)) } : null };
S['9.2'] = carry('kid', o => { const u = clamp((o.v - .25) / 1.1), e = 1 - (1 - u) ** 2.4; return { dx: -88 * (1 - e), dy: -52 * (1 - e) - Math.sin(u * Math.PI) * 14, rot: -5.2 * (1 - e) }; });
S['9.5'] = carry('kid', o => { const e = smoother((o.v - o.D * .5) / (o.D * .55)); return { dx: 58 * e, dy: 34 * e }; });
/* chapter 4 */
S['14.2'] = { fig: (q, P, o) => { if (q.head[1] < 110 && q.head[0] < 90) { const u = Math.max(0, say(o, 1) + .5); P.dx -= 16 * u * u; P.dy -= 9 * u * u; return { sc: Math.max(.2, 1 - .11 * u) }; } if (q.head[1] > 250 && say(o, 1) > .3) { const l = q.arms[0]; if (l != null) { const w = sm((say(o, 1) - .3) / .3) * (1 - sm((say(o, 1) - 2.6) / .4)); P.limbs[l][0] += (F.up(q.limbs[l]) || 1) * w * (1.2 + .3 * Math.sin(o.tw * 11)); } } } };
S['13.2'] = { fig: (q, P, o) => { if (q.i === 0) { const e = 1 - eo(o.v / .9); P.dx -= 90 * e; P.dy -= 110 * e; P.rot -= .5 * e; } } };
S['13.3'] = { prop: (p, o) => p.b[1] > 150 ? { dx: Math.cos(o.tw * .8 + p.c[0]) * 4, dy: Math.sin(o.tw * .9 + p.c[0] * .1) * 5 } : null };
S['12.1'] = { skip: p => p.b[0] < 9 && p.b[1] < 9 && p.b[2] < 24 };
/* chapter 5 */
S['15.1'] = { fig: (q, P, o) => { if (q.i === 3) { P.dx += -26 + o.v * 6; P.dy += 8 - o.v * 2; P.rot += Math.sin(o.tw * .9) * .12; } if (q.i === 2 && say(o, 2) > 0) { P.lean += .1 * sm(say(o, 2) / .3); P.head += .16 * sm(say(o, 2) / .25); } } };
S['15e'] = { fig: (q, P, o) => { P.rot += (q.i ? -1 : 1) * o.v * .022; P.dx += (q.i ? -1 : 1) * Math.min(o.v, 9) * .9; } };
S['15c'] = { fig: (q, P, o) => { if (q.i === 1) { const l = q.arms[0], e = sm(say(o, 3) / 1.6); if (l != null) P.limbs[l][0] -= (F.up(q.limbs[l]) || 1) * .35 * e; P.head += .16 * e; } } };
/* chapter 6 */
S['16.2'] = { fig: (q, P, o) => { const L = Math.min(...o.R.figs.map(f => f.head[0])); if (q.head[0] === L) { const e = 1 - clamp(o.v / 1.7), w = e > 0 ? 1 : 0; P.dx -= 78 * e; P.dy = -Math.abs(Math.sin(o.tw * 8)) * 2.2 * w; q.limbs.forEach((l, i) => { if (l.k === 'leg') P.limbs[i] = [Math.sin(o.tw * 8 + i * Math.PI) * .32 * w, Math.max(0, Math.cos(o.tw * 8 + i * Math.PI)) * .3 * w]; }); } } };
/* chapter 7 */
S['19a'] = { fig: (q, P, o) => { P.dy += o.v * 5; P.rot += o.v * .03; } };
S['19.2'] = { fig: (q, P, o) => { if (q.i === 1) P.dx -= Math.min(10, o.v * 1.6); } };
S['21.1'] = { fig: (q, P, o) => { if (q.i === 0) { P.dx -= o.v * 9; P.dy -= o.v * 2.4; } } };
S['27.1'] = { fig: (q, P, o) => { P.dx += -34 + o.v * 26; P.dy += Math.sin(o.v * 1.3) * 5; }, cam: (m, v) => { m.cx += -16 + v * 12; m.h *= .94; } };
/* chapter 8 */
S['27.2'] = { fig: (q, P, o) => { if (q.head[0] > o.R.anchor[0]) { const e = 1 - eo((o.v - .25) / 1); P.dx += 210 * e; } } };
const born = (x, y, D) => .1 + D * .8 * clamp((Math.hypot(x - 106, y - 235) - 34) / 620) ** .62;
S['27.5'] = { skip: p => p.ink > 45, fig: (q, P, o) => { if (q.ink < 45) return; P.head = Math.sin(o.tw * 1.6) * .05; P.lean = 0; P.dx = 0; P.dy = Math.sin(o.tw * 1.6) * 2; P.rot = 0; q.limbs.forEach((_, i) => P.limbs[i] = [0, 0]); if (q.b[0] < 14 || q.b[1] < 14 || q.b[0] + q.b[2] > o.R.w - 12 || q.b[1] + q.b[3] > o.R.h - 12) return { a: 0 }; const u = o.v - born(q.head[0], q.head[1], o.D); return u < 0 ? { a: 0 } : { sc: lerp(.6, 1, eo(u / .14)) }; },
  under: (c, o) => { const R = o.R, B = R.figs.filter(f => f.ink > 45 && f.b[0] > 14 && f.b[1] > 14 && f.b[0] + f.b[2] < R.w - 12 && f.b[1] + f.b[3] < R.h - 12); if (!R.more) { R.more = []; for (let i = -14; i < 22; i++) for (let j = -14; j < 22; j++) { const s = i * 41 + j, x = 106 + i * 38 + j * 29 + noise1(s, 3) * 8, y = 235 + i * 41 - j * 35 + noise1(s, 8) * 8; if (x > 760 || y < -170 || y > 540 || x < 112 + Math.abs(y - 235) * .5) continue; if (B.some(f => Math.hypot(f.head[0] - x, f.head[1] - y) < 34) || R.more.some(q => Math.hypot(q[0] - x, q[1] - y) < 34)) continue; R.more.push([x, y, s]); } } R.more.forEach(([x, y, s]) => { const u = o.v - born(x, y, o.D); if (u < 0) return; const f = B[Math.floor(hash(s) * B.length)], P = F.REST(f); P.head = Math.sin(o.tw * 1.6) * .05; P.dy = Math.sin(o.tw * 1.6) * 2; c.save(); c.translate(x - f.head[0], y - f.head[1]); F.puppet(c, f, P, 0, { sc: lerp(.6, 1, eo(u / .14)), amp: 0 }); c.restore(); }); } };
S['28.1'] = { fig: (q, P, o) => { P.lean += -.05 * smoother((o.v - .5) / 1); P.head += -.1 * smoother((o.v - .5) / 1); } };
const swarmIn = (x, y, o) => { const C = [o.R.w * .3, o.R.h * .56], a = Math.atan2(y - C[1], x - C[0]), d = Math.hypot(x - C[0], y - C[1]), e = 1 - eo((o.v - .15 - .25 * hash(Math.round(a * 3))) / .9); return { dx: Math.cos(a) * 330 * e, dy: Math.sin(a) * 260 * e }; };
S['32.4'] = { fig: (q, P, o) => { if (q.ink > 45) { const m = swarmIn(q.c[0], q.c[1], o); P.dx += m.dx; P.dy += m.dy; } }, prop: (p, o) => p.ink > 45 ? swarmIn(p.c[0], p.c[1], o) : null };
S['31.2'] = { fig: (q, P, o) => { if (q.i === 2 && say(o, 2) > 0) P.lean += .04; } };
/* chapter 9: she keeps offering, he keeps leaning away */
const away = { fig: (q, P, o) => { if (q.head[0] > o.R.anchor[0] && q.ink < 45) { P.lean += .05 * sm(o.v / 2); P.dx += Math.min(7, o.v * 1.4); } else P.dx += Math.min(8, o.v * 1.4); } }; S['35.1'] = S['35.2'] = S['35.3'] = away;
S['34.1'] = { fig: (q, P, o) => { if (q.head[0] > o.R.anchor[0]) P.head += .1 * sm(say(o, 2) / .8); } };
S['36.4'] = { fig: (q, P, o) => { P.head += .13 * smoother((o.v - 1.4) / 1.6); P.lean += .02 * smoother((o.v - 1.4) / 2); } };
/* chapter 10 */
function crowdBeyond(c, o, minX = -430, maxX = 860) { const { R, t } = o, E = (R.ext || []).filter(e => e.p.length > 5); if (!E.length) return; if (!R.beyond) { const P = [], cx = R.w * .42, cy = R.h * .56; for (let i = 0; i * 41 < maxX - minX; i++) for (let j = 0; j < 22; j++) { const x = minX + i * 41 + (j % 2) * 20 + noise1(i * 3.1 + j, 5) * 14, y = -330 + j * 39 + noise1(i * 2.3 + j, 9) * 13; if (x > -6 && x < R.w + 6 && y > -14 && y < R.h + 14) continue; let b = null; E.forEach(e => { for (let k = 0; k < e.p.length - 1; k++) { const d = Math.hypot(e.p[k][0] - x, e.p[k][1] - y); if (!b || d < b.d) b = { d, e, k }; } }); const a = b.e.p[b.k], z = b.e.p[b.k + 1], s = (qx, qy) => Math.sign((z[0] - a[0]) * (qy - a[1]) - (z[1] - a[1]) * (qx - a[0])); if (b.d > 34 && s(x, y) !== s(cx, cy) && b.d < 420) P.push([x, y, i * 23 + j]); } R.beyond = P; }
  const B = F.rigOf('44.2').figs.filter(f => f.ink > 45 && f.b[0] > 14 && f.b[1] > 14 && f.b[1] + f.b[3] < 540 && f.head[2] > 10 && f.head[2] < 18); R.beyond.forEach(([x, y, s]) => { const f = B[Math.floor(hash(s) * B.length)], P = F.REST(f); P.rot = (hash(s + 1) - .5) * 5 + noise1(t * .2, s) * .1; c.save(); c.translate(x, y); c.scale(.62, .62); c.translate(-f.c[0], -f.c[1]); F.puppet(c, f, P, 0, { amp: 0 }); c.restore(); }); }
S['39.1'] = { under: crowdBeyond }; S['40.3'] = { under: crowdBeyond, fig: (q, P, o) => { if (q.ink < 45 && o.v > o.D - .75) P.lean -= .16 * sm((o.v - o.D + .75) / .3); } };
S['40.4'] = { under: crowdBeyond, cam: (m, v) => { m.sh = v + .01; m.sa = 9 * Math.exp(-4.5 * v); }, fig: (q, P, o) => { if (q.head[0] > 160 && q.head[1] > 230 && q.head[1] < 340 && q.head[0] < 230) { const e = 1 - eo((o.v - .1) / .4); P.dx += 74 * e; P.dy -= 92 * e; P.rot += e * 1.4; return { sc: lerp(1, .5, e) }; } if (q.ink < 45) { P.lean -= .2 * Math.exp(-2.4 * o.v); P.head -= .15 * Math.exp(-2 * o.v); } }, prop: (p, o) => { if (inn(p, 60, 95, 250, 278) && p.ink < 45) { const u = o.v - .04 - (p.c[0] - 90) / 150 * .2; return u < 0 ? { a: 0 } : { sc: lerp(1.7, 1, eo(u / .16)), rot: Math.exp(-6 * u) * Math.sin(30 * u) * .12 }; } if (inn(p, 215, 120, 322, 300) && p.ink < 45) { const u = clamp(o.v / .25); return { sc: .3 + .7 * eo(u), rot: (1 - eo(u)) * .5 }; } } };
S['41.1'] = { fig: (q, P, o) => { const u = o.v; P.dy = -26 * Math.exp(-7 * u) * Math.abs(Math.cos(9 * u)); P.head += .12 * Math.exp(-3 * u) * Math.sin(12 * u); } };
S['40.2'] = { fig: (q, P, o) => { if (q.i === 1) P.dy -= 3 * Math.abs(Math.sin(o.tw * 2)); } };
/* chapter 11 */
const chair = side => ({ prop: (p, o) => { const L = o.R.props.slice().sort((a, b) => a.c[0] - b.c[0]), q = side < 0 ? L[0] : L[L.length - 1]; if (p === q) { const a = Math.exp(-.55 * o.v); return { sx: 1 - .16 * a * (.5 + .5 * Math.cos(o.v * 1.5)), at: [p.c[0], p.b[1] + p.b[3]] }; } } }); S['46.2'] = chair(-1); S['46.3'] = chair(1);
S['46.4'] = { cam: (m, v, q) => { const e = smoother((v - .3) / 3.4); m.cy = lerp(108, 262, e); m.cx = q.R.w / 2; }, prop: (p, o) => { const car = inn(p, 158, 215, 264, 292), dust = inn(p, 108, 262, 166, 322); if (!car && !dust) return; const d = -128 + 44 * o.v, m = { dx: d, dy: -.44 * d + (car ? noise1(o.tw * 9, 2) * .8 : 0) }; if (dust) { const u = (o.tw * 2.2 + p.i * .37) % 1; m.dx -= u * 16; m.dy -= u * 5; m.sc = .7 + .6 * u; m.a = 1 - u * .8; } return m; } };
})(typeof globalThis !== 'undefined' ? globalThis : window);
