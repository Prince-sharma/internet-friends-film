// node src/cues.mjs -> timing/film_cues.json : every line, transition and event with its exact time and stage position, for the sound edit
import { F } from './film-host.mjs'; import { writeFileSync } from 'node:fs';
const lines = [], panels = [], AR = 16 / 9, W = 1920, H = 1080;
for (const s of F.D.shots) { for (const q of s.sl || []) { panels.push({ shot: s.id, k: q.k, t: q.t0, d: q.D });
  q.S.b.forEach((b, i) => { const t = q.t0 + b.t, m = F.cam(q, Math.min(q.t1, t + .5)), B = q.R.blocks[i], sp = q.R.figs[b.sp], x = sp ? sp.head[0] : B.b[0] + B.b[2] / 2; lines.push({ shot: s.id, k: q.k, t: +t.toFixed(3), write: +b.write.toFixed(3), talk: +b.talk.toFixed(3), n: B.n, sp: b.sp ?? -1, bot: !!(sp && sp.ink > 45), pan: +(.5 + .8 * (x - m.cx) / (m.h * AR)).toFixed(3) }); }); } }
// maps: draw one frame of each so that the first sighting of every remark is known
const { createCanvas, A } = await import('./film-host.mjs'), c = createCanvas(320, 180), x = c.getContext('2d'); for (const s of F.D.shots) if (s.path && !s.poc) { F.draw(x, 320, 180, (s.t0 + s.t1) / 2, A); if (s.seen) { const k = s.k[0], R = F.rigOf(k.startsWith('15 net') ? '15 net (upper)' : k); s.seen.forEach((t, i) => { if (t >= s.t0) lines.push({ shot: s.id, k, t: +t.toFixed(3), write: Math.min(.6, .1 + R.blocks[i].n * .014), talk: .5, n: R.blocks[i].n, sp: -1, bot: false, map: true, pan: .5 }); }); } }
lines.sort((a, b) => a.t - b.t); writeFileSync(new URL('../timing/film_cues.json', import.meta.url), JSON.stringify({ lines, panels }, null, 0)); console.log(lines.length, 'lines', panels.length, 'panels');
