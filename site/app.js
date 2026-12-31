/* The landing page: the film's first scene drawn live, the trip through the monitor, and the dashed line. */
(() => {
const $ = s => document.querySelector(s), still = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

/* ---- the first scene ---- */
const cv = $('#live'), stage = cv.parentNode, cx = cv.getContext('2d'); let A = null, t0 = performance.now(), trip = null, seen = true;
IF.canvas = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const size = () => { const w = Math.round(Math.min(1920, cv.clientWidth * Math.min(2, devicePixelRatio || 1)) / 16) * 16 || 1280; if (cv.width !== w) { cv.width = w; cv.height = w * 9 / 16; } };
const show = t => { cx.setTransform(1, 0, 0, 1, 0, 0); cx.globalAlpha = 1; IF.POC.draw(cx, cv.width, cv.height, t, A); };
const IDLE = [5.62, 6.22], idle = s => s < IDLE[1] ? s : IDLE[0] + Math.abs(((s - IDLE[1]) / (IDLE[1] - IDLE[0]) + 1) % 2 - 1) * (IDLE[1] - IDLE[0]);
let last = 0; function frame(now) { requestAnimationFrame(frame); if (!A || now - last < 40 && !trip) return; last = now;
  if (trip) return ride(now); if (!seen) return; show(still ? 5.9 : idle((now - t0) / 1000)); }
new IntersectionObserver(e => seen = e[0].isIntersecting).observe(stage);
fetch('engine/art.json').then(r => r.json()).then(a => { A = a; size(); t0 = performance.now(); requestAnimationFrame(frame); }).catch(() => { stage.innerHTML = '<img src="panels/1.1.webp" alt="A child asks: Mom, can I go online?">'; });

/* ---- "Go online": he walks to the desk, the modem sings, and you go in with him ---- */
const ON = 6.22, OFF = 18.33;
function go() {
  if (!A || trip) return; if (still) { $('#comic').scrollIntoView(); return; }
  const r = cv.getBoundingClientRect(), box = document.createElement('div'), sk = Object.assign(document.createElement('button'), { className: 'btn', textContent: 'Skip', type: 'button' }), snd = new Audio('media/go-online.m4a');
  stage.style.height = r.height + 'px'; box.className = 'trip'; box.append(cv, sk); document.body.append(box); document.documentElement.classList.add('going'); cv.style.width = r.width + 'px'; cv.style.minWidth = 0;
  const vw = innerWidth, vh = innerHeight, cover = Math.max(vw / r.width, vh / r.height) * 1.002, fit = Math.min(vw / r.width, vh / r.height), wide = vw / vh > 1.25;
  cv.style.transition = 'none'; cv.style.transform = `translate(${r.left + r.width / 2 - vw / 2}px,${r.top + r.height / 2 - vh / 2}px)`; cv.offsetWidth; cv.style.transition = ''; cv.style.transform = `scale(${wide ? cover : fit})`;
  const q = Math.min(1920, Math.ceil(r.width * cover * Math.min(2, devicePixelRatio) / 16) * 16); cv.width = q; cv.height = q * 9 / 16;
  snd.play().catch(() => {}); trip = { box, snd, s: performance.now(), cover, wide }; sk.onclick = () => land(true); addEventListener('keydown', esc);
}
const esc = e => e.key === 'Escape' && land(true);
function ride(now) {
  const t = ON + (now - trip.s) / 1000; if (t >= OFF) return land(); show(t);
  if (!trip.wide && t > 13.2 && !trip.in) { trip.in = 1; cv.style.transform = `scale(${trip.cover})`; }
  if (t > 13.4) { const p = cx.getImageData(2, cv.height - 3, 1, 1).data[0]; trip.box.style.background = `rgb(${p},${p},${p})`; }
}
function land(quick) {
  const T = trip; trip = null; removeEventListener('keydown', esc); T.box.style.background = '#fff'; cv.style.cssText = ''; stage.append(cv); stage.style.height = ''; size(); t0 = performance.now() - 6300; document.documentElement.classList.remove('going');
  if (quick) T.snd.pause(); document.documentElement.style.scrollBehavior = 'auto'; $('#comic').scrollIntoView(); document.documentElement.style.scrollBehavior = ''; T.box.animate([{ opacity: 1 }, { opacity: 0 }], 500).onfinish = () => T.box.remove(); if (!quick) whee();
}
$('#go').onclick = go;

/* ---- the film ---- */
const mv = $('#movie'), pl = $('#play'); pl.onclick = () => mv.play(); mv.controls = false; mv.onplay = () => { pl.hidden = true; mv.controls = true; };
const at = () => { const m = /[#&]t=(\d+(\.\d+)?)/.exec(location.hash); if (!m) return; $('#film').scrollIntoView(); mv.preload = 'metadata'; mv.addEventListener('loadedmetadata', () => { mv.currentTime = +m[1]; pl.textContent = 'Play from here'; }, { once: true }); mv.load(); }; at(); addEventListener('hashchange', at);

/* ---- the dashed line ---- */
const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'), me = Object.assign(document.createElement('button'), { id: 'me', type: 'button', innerHTML: '<span>Wheee!</span><img src="art/bubble-fly.svg" alt="">' }); me.setAttribute('aria-label', 'Wheee!'); svg.id = 'way'; svg.setAttribute('aria-hidden', 'true'); document.body.append(svg, me);
let D = [], P = [], cur = 0, spin = 0, H = 0; const whee = () => { me.classList.add('whee'); spin += 360; setTimeout(() => me.classList.remove('whee'), 1300); }; me.onclick = whee;
function lay() {
  const W = document.documentElement.clientWidth, sy = scrollY, pts = [], m = W < 760 ? 34 : 70; H = Math.round($('#night').getBoundingClientRect().bottom + sy); pts.push([W * .5, $('.hero').offsetHeight - 30]);
  document.querySelectorAll('[data-way]').forEach((e, i) => { const r = e.getBoundingClientRect(), y0 = r.top + sy, k = e.dataset.way, X = { l: r.left - m, r: r.right + m, tr: r.right + m, br: r.right + m * .8, bl: r.left - m * .6, c: (r.left + r.right) / 2, t: (r.left + r.right) / 2, b: (r.left + r.right) / 2 }[k], Y = { l: y0 + r.height * .5, r: y0 + r.height * (W < 821 && e.classList.contains('in') ? 1 : .4), tr: y0 + r.height * .15, br: y0 + r.height * .9, bl: y0 + r.height * .92, c: y0 + r.height / 2, t: y0 - m * .9, b: y0 + r.height + m * 1.1 }[k]; pts.push([clamp(X, 26, W - 26), Y]); });
  const n = pts.length; let d = `M${pts[0]}`; for (let i = 0; i < n - 1; i++) { const a = pts[Math.max(0, i - 1)], b = pts[i], c = pts[i + 1], e = pts[Math.min(n - 1, i + 2)], l = Math.hypot(c[0] - b[0], c[1] - b[1]) * .38, u = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, v = Math.hypot(e[0] - b[0], e[1] - b[1]) || 1; const lim = x => clamp(x, 14, W - 14); d += `C${lim(b[0] + (c[0] - a[0]) / u * l)},${b[1] + (c[1] - a[1]) / u * l} ${lim(c[0] - (e[0] - b[0]) / v * l)},${c[1] - (e[1] - b[1]) / v * l} ${c}`; }
  const g = document.createElementNS(NS, 'path'); g.setAttribute('d', d); const L = g.getTotalLength(), step = 21, N = Math.floor(L / step); P = []; for (let i = 0; i <= N * 2; i++) { const q = g.getPointAtLength(i * step / 2); P.push([q.x, q.y]); }
  svg.setAttribute('width', W); svg.setAttribute('height', H); svg.replaceChildren(); D = []; for (let i = 0; i < N; i++) { const p = document.createElementNS(NS, 'path'), a = P[i * 2], b = P[i * 2 + 1]; p.setAttribute('d', `M${a}L${b}`); p.style.visibility = 'hidden'; svg.append(p); D.push(p); }
  let mx = 0; Y = P.map(p => mx = Math.max(mx, p[1])); shown = 0; if (still) { D.forEach(p => p.style.visibility = ''); me.style.display = 'none'; } move(true);
}
let Y = [], shown = 0, dirty = 0;
const goal = () => { const y = scrollY + innerHeight * (.62 + .3 * clamp((scrollY + innerHeight - H + 500) / 500)); let a = 0, b = Y.length - 1; while (a < b) { const m = a + b >> 1; Y[m] < y ? a = m + 1 : b = m; } return a; };
function move(jump) {
  if (!P.length) return; const g = goal(); cur = jump ? g : cur + (g - cur) * .085; const i = clamp(Math.round(cur), 0, P.length - 1), p = P[i], q = P[Math.min(P.length - 1, i + 6)], o = P[Math.max(0, i - 6)], n = Math.min(D.length, Math.max(0, Math.floor((i - 5) / 2)));
  while (shown < n) D[shown++].style.visibility = ''; while (shown > n) D[--shown].style.visibility = 'hidden';
  const an = clamp(Math.atan2(q[1] - o[1], q[0] - o[0]) * 57.3 - 40, -70, 70); move.r = (move.r ?? an) + (an + spin - (move.r ?? an)) * .07; me.style.transform = `translate(${p[0]}px,${p[1]}px) rotate(${move.r}deg)`; me.style.visibility = scrollY + innerHeight < $('.hero').offsetHeight + 60 ? 'hidden' : '';
}
if (!still) (function loop() { move(); requestAnimationFrame(loop); })();
let rz; new ResizeObserver(() => { clearTimeout(rz); rz = setTimeout(() => { if (!trip) size(); lay(); }, 120); }).observe($('main')); document.fonts.ready.then(lay);
document.querySelectorAll('details').forEach(d => d.addEventListener('toggle', () => { clearTimeout(rz); rz = setTimeout(lay, 60); }));
})();
