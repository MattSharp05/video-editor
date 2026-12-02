// Light paths in the cut face's plane (z, y), seeded random walks: red goes deep and the vein swallows what reaches it;
// blue turns back before the vein. Computed once; the scene moves a bright head with a short tail along each.
import {random} from 'remotion';
import {ARM, VEIN} from './cam';
export type Path = {pts: [number, number][]; absorbed: boolean; kind: 'red' | 'blue'; t0: number};
const top = (z: number) => ARM.ry * Math.sqrt(Math.max(0, 1 - (z / ARM.rz) ** 2));
const walk = (kind: 'red' | 'blue', i: number): Path => {
  const r = (k: string) => random(`${kind}${i}${k}`);
  let z = (r('z') - 0.5) * 1.1, y = top(z) + 0.9; // starts above, in the beam
  const pts: [number, number][] = [];
  for (let k = 0; k < 18; k++) { pts.push([z, y]); y -= 0.05; } // falls in from above
  y = top(z); pts.push([z, y]);
  let ang = -Math.PI / 2 + (r('a') - 0.5) * 0.6, absorbed = false;
  const step = 0.022, maxD = kind === 'red' ? 0.42 : 0.075;
  for (let k = 0; k < 160; k++) {
    // red keeps heading down for a while; blue turns back early
    const turn = kind === 'red' ? 0.55 : 1.1;
    ang += (random(`${kind}${i}s${k}`) - 0.5) * turn * 2;
    const depth = top(z) - y;
    if (depth > maxD) ang = ang * 0.7 + (Math.PI / 2) * 0.3; // past its reach: drift back up
    z += Math.cos(ang) * step; y += Math.sin(ang) * step;
    z = Math.max(-0.85, Math.min(0.85, z));
    pts.push([z, y]);
    if (Math.hypot(z, y - VEIN.y) < VEIN.r) { absorbed = true; break; }
    if (y > top(z) + 0.001 && k > 3) break;
  }
  if (!absorbed) { const [lz, ly] = pts[pts.length - 1]; for (let k = 1; k < 16; k++) pts.push([lz + k * 0.012 * Math.sign(lz || 1), ly + k * 0.05]); }
  return {pts, absorbed, kind, t0: random(`${kind}${i}t`)};
};
export const RED_PATHS = Array.from({length: 70}, (_, i) => walk('red', i));
export const BLUE_PATHS = Array.from({length: 70}, (_, i) => walk('blue', i));
