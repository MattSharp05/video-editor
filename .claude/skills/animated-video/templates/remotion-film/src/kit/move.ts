// The only camera (Matthew, 2026-12-13, Explainer Playbook ch 4): a slow push from 1.05 to 1.10 over the scene, or a
// pan at the middle scale, or still. No orbits, cranes, fly-throughs, whips or shake. Same rule in 2D and 3D.
//   2D: const m = move2d(scene.camera, p)  ->  transform: `translate(${m.x}px, ${m.y}px) scale(${m.scale})`
//   3D: const c = move3d(scene.camera, p, {pos, look, fov})  ->  camera.position / lookAt
// p is the scene's progress 0..1 (eased inside). Pure: imported by the film and by node.
import {motion} from '../brand/tokens.ts';

export type Move = 'push' | 'pan-left' | 'pan-right' | 'pan-up' | 'pan-down' | 'still';
type V3 = [number, number, number];
const easeInOut = (t: number) => { const x = Math.min(1, Math.max(0, t)); return x * x * (3 - 2 * x); };
const [S0, S1] = motion.push;
const MID = (S0 + S1) / 2;

/** Scale and screen offset (px on the 1080x1920 canvas) of a scene's picture layer. */
export const move2d = (move: Move, p: number, w = 1080, h = 1920) => {
  const k = easeInOut(p);
  if (move === 'push') return {scale: S0 + (S1 - S0) * k, x: 0, y: 0};
  if (move === 'still') return {scale: 1, x: 0, y: 0};
  const ax = ((MID - 1) / 2) * w * 0.9, ay = ((MID - 1) / 2) * h * 0.9; // stay inside the scaled margin
  const d = 1 - 2 * k; // +1 -> -1
  if (move === 'pan-left') return {scale: MID, x: -ax * d, y: 0};
  if (move === 'pan-right') return {scale: MID, x: ax * d, y: 0};
  if (move === 'pan-up') return {scale: MID, x: 0, y: -ay * d};
  return {scale: MID, x: 0, y: ay * d};
};

/** A 3D camera that does the same: push = dolly so the subject grows 1.05 -> 1.10; pan = a small truck. */
export const move3d = (move: Move, p: number, base: {pos: V3; look: V3; fov: number}) => {
  const k = easeInOut(p);
  const d: V3 = [base.pos[0] - base.look[0], base.pos[1] - base.look[1], base.pos[2] - base.look[2]];
  const dist = Math.hypot(...d);
  const along = (s: number): V3 => [base.look[0] + d[0] / s, base.look[1] + d[1] / s, base.look[2] + d[2] / s];
  if (move === 'push') return {pos: along(S0 + (S1 - S0) * k), look: base.look, fov: base.fov};
  if (move === 'still') return {pos: along(MID), look: base.look, fov: base.fov};
  const half = (dist / MID) * Math.tan(((base.fov * Math.PI) / 180) / 2) * 0.06; // ~6% of the half-frame
  const dd = (1 - 2 * k) * half;
  // a right vector from the view direction and world up
  const f: V3 = [-d[0] / dist, -d[1] / dist, -d[2] / dist];
  const r: V3 = [-f[2], 0, f[0]]; const rl = Math.hypot(...r) || 1;
  const off: V3 = move === 'pan-left' ? [(-r[0] / rl) * -dd, 0, (-r[2] / rl) * -dd] : move === 'pan-right' ? [(r[0] / rl) * -dd, 0, (r[2] / rl) * -dd]
    : move === 'pan-up' ? [0, -dd, 0] : [0, dd, 0];
  const pos = along(MID);
  return {pos: [pos[0] + off[0], pos[1] + off[1], pos[2] + off[2]] as V3, look: [base.look[0] + off[0], base.look[1] + off[1], base.look[2] + off[2]] as V3, fov: base.fov};
};
