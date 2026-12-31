/* The making-of page: the shot browser, the live puppet and the mixer. */
(() => {
const $ = s => document.querySelector(s), el = (t, o = {}, ...k) => { const e = Object.assign(document.createElement(t), o); e.append(...k); return e; }, clock = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const press = (list, on) => list.forEach(b => b.setAttribute('aria-pressed', b === on));

/* ---- all 122 shots ---- */
fetch('files/film.json').then(r => r.json()).then(D => {
  const wv = $('#wave'), S = D.shots, C = D.chapters; let i = 0, ch = '';
  const top = [], bot = []; for (let k = 0; k < 920; k += 4) { const v = Math.max(...D.wave.slice(k, k + 4)) ** .8 * 52 + 1.2; top.push(`${k + 2},${(60 - v).toFixed(1)}`); bot.unshift(`${k + 2},${(60 + v).toFixed(1)}`); }
  wv.innerHTML = `<rect id="wc" y="2" height="116" fill="#e4e4e4"/><polygon points="${top.join(' ')} ${bot.join(' ')}" fill="#000"/>${C.slice(1).map(c => `<path d="M${c.a} 0V120" stroke="#fff" stroke-width="2.4"/>`).join('')}<rect id="wh" y="0" width="3.4" height="120" fill="#000" stroke="#fff" stroke-width="1.4"/>`;
  const cb = C.map(c => { const b = el('button', { type: 'button', textContent: c.title, onclick: () => pick(S.findIndex(s => s.c === c.id)) }); $('#chs').append(el('li', {}, b)); return b; });
  let cells = [];
  function pick(n, scroll = true) { i = Math.max(0, Math.min(S.length - 1, n)); const s = S[i], c = C.find(c => c.id === s.c);
    if (ch !== s.c) { ch = s.c; press(cb, cb[C.indexOf(c)]); $('#chn').textContent = `${c.idea} ${c.turn[0].toUpperCase() + c.turn.slice(1)}, from ${clock(c.a)} to ${clock(c.b)}.`; $('#wc').setAttribute('x', c.a); $('#wc').setAttribute('width', c.b - c.a); const own = S.filter(q => q.c === ch); cells = own.map(q => el('button', { type: 'button', onclick: () => pick(S.indexOf(q)) }, el('img', { src: `frames/${q.id}.webp`, loading: 'lazy', width: 148, height: 83, alt: `Shot ${q.id}` }))); $('#cells').replaceChildren(...cells); $('#cells').scrollLeft = 0; }
    const k = cells[i - S.findIndex(q => q.c === ch)]; press(cells, k); if (scroll) $('#cells').scrollTo({ left: k.offsetLeft - $('#cells').offsetLeft - 60, behavior: still ? 'auto' : 'smooth' });
    $('#s-img').src = `frames/${s.id}.webp`; $('#s-img').alt = s.d; $('#s-h').textContent = s.d; $('#wh').setAttribute('x', s.a); wv.setAttribute('aria-valuenow', Math.round(s.a)); wv.setAttribute('aria-valuetext', `Shot ${s.id}, ${clock(s.a)}`);
    $('#s-d').replaceChildren(...[['Shot', `${s.id}, at ${clock(s.a)}, for ${(s.b - s.a).toFixed(1)} seconds`], ['Camera', [s.cam + '.', s.note].filter(Boolean).join(' ')], ['Acting', s.act], ['Sound', s.snd], ['Leaves by', s.out]].filter(q => q[1]).map(q => el('div', {}, el('dt', { textContent: q[0] }), el('dd', { textContent: q[1] }))));
    $('#s-w').href = `./#t=${Math.floor(s.a)}`; $('#s-p').disabled = !i; $('#s-n').disabled = i === S.length - 1; }
  $('#s-p').onclick = () => pick(i - 1); $('#s-n').onclick = () => pick(i + 1);
  const at = e => { const r = wv.getBoundingClientRect(), t = (e.clientX - r.left) / r.width * 920; pick(S.findIndex(s => t < s.b)); }; wv.onpointerdown = e => { wv.setPointerCapture(e.pointerId); at(e); }; wv.onpointermove = e => e.buttons && at(e);
  wv.onkeydown = e => { const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); pick(i + d); } };
  pick(S.findIndex(s => s.id === '4.10'), false);
});

/* ---- the puppet: shot 4.10, drawn here by the film's own engine ---- */
(async () => {
  const cv = $('#pup'), c = cv.getContext('2d'), F = IF.FILM, j = f => fetch(f).then(r => r.json()); IF.canvas = (w, h) => el('canvas', { width: w, height: h });
  const [A, D, R0] = await Promise.all([j('engine/art.json'), j('engine/shot.json'), j('engine/rig/13.2.json')]), im = el('img', { src: 'panels/13.2.webp' }); await im.decode();
  F.init(D, () => R0, {}); F.start(); const s = F.D.shots[0], q = s.sl[0], R = q.R, L = s.t1 - s.t0 - .06; let mode = 2, u = 0, run = !still, seen = false, last = 0;
  const w = Math.min(1920, Math.round(cv.clientWidth * Math.min(2, devicePixelRatio || 1) / 16) * 16) || 1280; cv.width = w; cv.height = w * 9 / 16; const W = cv.width, H = cv.height;
  function draw() { const t = s.t0 + .02 + u * L; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; if (mode === 2) return F.draw(c, W, H, t, A);
    const m = F.cam(q, t), k = H / m.h; c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.setTransform(k, 0, 0, k, W / 2 - m.cx * k, H / 2 - m.cy * k); c.imageSmoothingQuality = 'high'; c.globalAlpha = mode ? .2 : 1; c.drawImage(im, 0, 0, R.w, R.h); c.globalAlpha = 1; if (!mode) return;
    c.lineCap = c.lineJoin = 'round'; const dot = (p, r, f) => { c.beginPath(); c.arc(p[0], p[1], r, 0, 7); c.fillStyle = f ? '#000' : '#fff'; c.fill(); c.lineWidth = 1.3; c.strokeStyle = '#000'; c.stroke(); }, line = (...p) => { c.beginPath(); p.forEach((a, i) => i ? c.lineTo(a[0], a[1]) : c.moveTo(a[0], a[1])); c.lineWidth = 2; c.strokeStyle = '#000'; c.stroke(); };
    R.figs.forEach(f => { line(f.head, f.neck, f.hip); f.limbs.forEach(l => { line(l.r, l.m, l.e); dot(l.m, 2.4); dot(l.e, 1.7, 1); }); c.beginPath(); c.arc(f.head[0], f.head[1], f.head[2], 0, 7); c.lineWidth = 1.4; c.stroke(); dot(f.neck, 2.6); dot(f.hip, 2.6); });
    c.lineWidth = .9; c.strokeStyle = '#000'; R.blocks.forEach((B, n) => { const z = Math.max(0, Math.min(1, (t - q.t0 - q.S.b[n].t) / q.S.b[n].write)), N = Math.floor(B.g.length * z); B.g.forEach((g, i) => { c.globalAlpha = i < N ? 1 : .25; c.strokeRect(g.b[0] - .8, g.b[1] - .8, g.b[2] + 1.6, g.b[3] + 1.6); }); }); c.globalAlpha = 1; }
  const pt = $('#pt'), pp = $('#pp'), set = v => { run = v; pp.textContent = v ? 'Pause' : 'Play'; }; set(run);
  pp.onclick = () => set(!run); pt.oninput = () => { set(false); u = +pt.value; draw(); };
  document.querySelectorAll('#seg button').forEach(b => b.onclick = () => { mode = +b.dataset.v; press([...document.querySelectorAll('#seg button')], b); draw(); });
  const drag = e => { const r = cv.getBoundingClientRect(); u = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); pt.value = u; draw(); }; cv.onpointerdown = e => { cv.setPointerCapture(e.pointerId); set(false); drag(e); }; cv.onpointermove = e => e.buttons && drag(e);
  new IntersectionObserver(e => seen = e[0].isIntersecting).observe(cv); draw();
  requestAnimationFrame(function f(n) { requestAnimationFrame(f); if (n - last < 40) return; const d = Math.min(.1, (n - last) / 1000); last = n; if (!seen || !run) return; u += d / (L + 1); if (u >= 1) u = 0; pt.value = u; draw(); });
})().catch(() => $('#puppets figure').remove());

/* ---- nine tracks ---- */
const TR = [['music_piano', 'Piano'], ['music_playful', 'Celesta'], ['music_organ', 'Organ'], ['music_strings', 'Strings'], ['music_synth_bass', 'Bass'], ['dialogue_pencil', 'Pencil'], ['dialogue_voices', 'Murmurs'], ['sfx_foley', 'Effects'], ['ambience', 'Air']];
let ac, bufs, src = [], from = 0, only = null; const mute = new Set(), mp = $('#mp'), ms = $('#ms'), rows = TR.map(([k, n]) => { const cv = el('canvas', { width: 600, height: 38 }), so = el('button', { type: 'button', textContent: 'Solo' }), mu = el('button', { type: 'button', textContent: 'Mute' }), r = el('div', { className: 'tr' }, el('b', { textContent: n }), cv, el('span', { style: 'display:flex;gap:7px' }, so, mu)); so.setAttribute('aria-label', `Solo ${n}`); mu.setAttribute('aria-label', `Mute ${n}`); so.setAttribute('aria-pressed', 'false'); mu.setAttribute('aria-pressed', 'false');
  so.onclick = () => { only = only === k ? null : k; level(); if (!src.length) play(); }; mu.onclick = () => { mute.has(k) ? mute.delete(k) : mute.add(k); level(); }; $('#mix').append(r); return { k, cv, so, mu, r, g: null }; });
setTimeout(() => fetch('stems/peaks.json').then(r => r.json()).then(P => rows.forEach(r => { r.pk = P[r.k]; wave(r, null, 0); })).catch(() => {}));
const on = k => only ? only === k : !mute.has(k), level = () => rows.forEach(r => { r.so.setAttribute('aria-pressed', only === r.k); r.mu.setAttribute('aria-pressed', mute.has(r.k)); r.r.classList.toggle('off', !on(r.k)); if (r.g) r.g.gain.setTargetAtTime(on(r.k) ? 1 : 0, ac.currentTime, .03); });
const wave = (r, b, p) => { const c = r.cv.getContext('2d'), W = 600, d = r.pk ??= (() => { const x = b.getChannelData(0), n = 150, s = Math.floor(x.length / n); return [...Array(n)].map((_, i) => { let m = 0; for (let j = 0; j < s; j += 6) m = Math.max(m, Math.abs(x[i * s + j])); return m; }); })(), top = Math.max(.02, ...d); c.clearRect(0, 0, W, 38); d.forEach((v, i) => { const h = Math.max(1.5, v / top * 34); c.fillStyle = i / 150 <= p ? '#000' : '#a8a8a8'; c.fillRect(i * 4, 19 - h / 2, 2.6, h); }); };
async function load() { if (bufs) return; ms.textContent = 'Loading 2 MB of sound…'; ac = new (window.AudioContext || webkitAudioContext)(); const b = await Promise.all(TR.map(([k]) => fetch(`stems/${k}.m4a`).then(r => r.arrayBuffer()).then(x => ac.decodeAudioData(x)))); bufs = b; ms.textContent = ''; rows.forEach((r, i) => { r.g = ac.createGain(); r.g.connect(ac.destination); wave(r, bufs[i], 0); }); level(); }
async function play() { try { await load(); } catch { ms.textContent = "The sound didn't load. Check your connection and press play again."; ac = null; return; } await ac.resume(); if (src.length) return; const t = ac.currentTime + .06; from = t; src = rows.map((r, i) => { const s = ac.createBufferSource(); s.buffer = bufs[i]; s.loop = true; s.connect(r.g); s.start(t); return s; }); mp.textContent = 'Stop'; tick(); }
const stop = () => { src.forEach(s => s.stop()); src = []; mp.textContent = 'Play all nine'; }, tick = () => { if (!src.length) return; const p = ((ac.currentTime - from) / bufs[0].duration) % 1; rows.forEach((r, i) => wave(r, bufs[i], p)); setTimeout(tick, 80); };
mp.onclick = () => src.length ? stop() : play();
})();
