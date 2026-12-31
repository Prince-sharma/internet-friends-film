// node src/film-render.mjs [out.mp4] [height] [from] [to] [audio.wav] [crf]   The whole film.   Deterministic: frame n is always draw(n / 24).
// N workers each render an interleaved-free slice to raw gray, encoded per slice, then joined and muxed with the mix.
import { spawn, execFileSync } from 'node:child_process'; import { mkdirSync, writeFileSync, rmSync, existsSync } from 'node:fs'; import { cpus } from 'node:os'; import { fileURLToPath } from 'node:url';
const FPS = 24, a = process.argv.slice(2);
if (a[0] === '--slice') {
  const [, out, h, f0, f1, crf] = a, H = +h, W = H * 16 / 9, { A, F, createCanvas } = await import('./film-host.mjs');
  const c = createCanvas(W, H), x = c.getContext('2d'), ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', `${W}x${H}`, '-r', FPS, '-i', '-', '-c:v', 'libx264', '-preset', H > 1200 ? 'fast' : 'medium', '-threads', '2', '-crf', crf, '-tune', 'animation', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=in_range=pc:out_range=tv,format=yuv420p,lutyuv=u=128:v=128', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const g = Buffer.alloc(W * H);
  for (let f = +f0; f < +f1; f++) { x.setTransform(1, 0, 0, 1, 0, 0); F.draw(x, W, H, f / FPS, A); const d = c.data(); for (let i = 0, j = 0; i < g.length; i++, j += 4) g[i] = d[j]; if (!ff.stdin.write(Buffer.from(g))) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); process.exit(0);
}
const [out = 'renders/internet_friends_1080p.mp4', h = '1080', t0 = '0', t1 = '920', wav = 'audio/film_mix.wav', crf = '17'] = a, dir = `renders/.tmp_film_${h}`; mkdirSync(dir, { recursive: true });
const n0 = Math.round(t0 * FPS), n1 = Math.round(t1 * FPS), K = +h > 1200 ? 4 : 7, P = K * 8, jobs = [...Array(P)].map((_, i) => [n0 + Math.round((n1 - n0) * i / P), n0 + Math.round((n1 - n0) * (i + 1) / P), `${dir}/s${String(i).padStart(2, '0')}.mp4`]);
const q = jobs.slice(), me = fileURLToPath(import.meta.url); let bad = 0;
await Promise.all([...Array(K)].map(async () => { for (let j; (j = q.shift());) await new Promise(r => spawn(process.execPath, [me, '--slice', j[2], h, j[0], j[1], crf], { stdio: 'inherit' }).on('close', c => { bad ||= c; r(); })); }));
if (bad) throw Error('slice failed');
writeFileSync(dir + '/list.txt', jobs.map(j => `file '${j[2].split('/').pop()}'`).join('\n'));
execFileSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', dir + '/list.txt', ...(existsSync(wav) ? ['-ss', t0, '-t', String(t1 - t0)] : []), ...(existsSync(wav) ? ['-i', wav, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k'] : ['-map', '0:v']), '-c:v', 'copy', '-movflags', '+faststart', '-metadata', 'title=Internet Friends', '-metadata', 'artist=Adapted from the comic by Randall Munroe', '-metadata', 'comment=Adapted from xkcd 3338 by Randall Munroe, https://xkcd.com/3338/, CC BY-NC 2.5', out], { stdio: 'inherit' });
rmSync(dir, { recursive: true }); console.log(out);
