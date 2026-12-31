// node src/stills.mjs out.png cols width t1 t2 ...   -> contact sheet
import { A, IF, createCanvas } from './host-node.mjs'; import { writeFileSync } from 'node:fs';
const [out, cols, w, ...ts] = process.argv.slice(2), n = +cols, W = +w, H = Math.round(W * 9 / 16), T = ts.map(Number), S = createCanvas(n * W + (n - 1) * 6, Math.ceil(T.length / n) * (H + 6)), s = S.getContext('2d'); s.fillStyle = '#c33'; s.fillRect(0, 0, S.width, S.height);
const c = createCanvas(W, H), x = c.getContext('2d'); T.forEach((t, i) => { const a = performance.now(); IF.POC.draw(x, W, H, t, A); s.drawImage(c, i % n * (W + 6), Math.floor(i / n) * (H + 6)); s.fillStyle = '#d00'; s.font = '16px sans-serif'; s.fillText(t.toFixed(2) + '  ' + Math.round(performance.now() - a) + 'ms', i % n * (W + 6) + 8, Math.floor(i / n) * (H + 6) + H - 8); });
writeFileSync(out, S.toBuffer('image/png'));
