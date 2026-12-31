import { IF } from './host-node.mjs'; import { writeFileSync, mkdirSync } from 'node:fs';
const { T, dist } = IF.POC, sp = []; for (let t = T.fly; t <= T.rest + .5; t += .05) sp.push([+t.toFixed(3), +((dist(t + .04) - dist(t - .04)) / .08).toFixed(1)]);
mkdirSync('timing', { recursive: true }); writeFileSync('timing/poc.json', JSON.stringify({ fps: 24, bpm: 72, T, speed: sp }, null, 1));
