import { createCanvas, Path2D, loadImage } from '@napi-rs/canvas'; import { readFileSync } from 'node:fs';
globalThis.Path2D = Path2D; await import('./engine.js'); const IF = globalThis.IF; IF.canvas = (w, h) => createCanvas(w, h); for (const f of ['poc', 'film', 'specials', 'director']) await import(`./${f}.js`);
const U = f => new URL('../' + f, import.meta.url), j = f => JSON.parse(readFileSync(U(f)));
export const A = { ...j('assets/art.json'), ...j('assets/crowd.json') }; const X = j('assets/extras.json'); X.img = await loadImage(readFileSync(U('assets/field.png'))); X.ppl = await loadImage(readFileSync(U('assets/people.png')));
IF.FILM.init(j('story/storyboard.json'), k => j(`assets/rig/${k.replaceAll(' ', '_')}.json`), X); IF.FILM.start(); export { IF, createCanvas }; export const F = IF.FILM;
