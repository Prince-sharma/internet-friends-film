import { createCanvas, Path2D } from '@napi-rs/canvas';
import { readFileSync } from 'node:fs';
globalThis.Path2D = Path2D;
await import('./engine.js'); globalThis.IF.canvas = (w, h) => createCanvas(w, h); await import('./poc.js');
const j = f => JSON.parse(readFileSync(new URL('../assets/' + f, import.meta.url)));
export const A = { ...j('art.json'), ...j('crowd.json') }; export { createCanvas };
export const IF = globalThis.IF;
