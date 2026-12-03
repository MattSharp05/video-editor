// 100 tiles of skin: each part gives as many tiles as its share (head 7), laid out 10x10 with the head's tiles first.
import {random} from 'remotion';
import * as THREE from 'three';
import {PARTS, surface} from './body';
export const GRID = {cx: 0, cy: 0.93, z: 0.3, step: 0.088};
export const TILES = PARTS.flatMap((p) => Array.from({length: Math.round(p.w)}, (_, k) => ({part: p, k}))).slice(0, 100).map((x, i) => {
  const s = surface(x.part, 0.1 + 0.8 * random(`tu${i}`), random(`ta${i}`) * Math.PI * 2);
  const row = Math.floor(i / 10), col = i % 10;
  return {head: x.part.id === 'head', from: s.p, n: s.n,
    to: new THREE.Vector3(GRID.cx + (col - 4.5) * GRID.step, GRID.cy + (4.5 - row) * GRID.step, GRID.z), delay: random(`td${i}`) * 0.35};
});
