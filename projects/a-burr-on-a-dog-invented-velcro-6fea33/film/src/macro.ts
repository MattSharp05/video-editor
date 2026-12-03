// World B (macro, x = 100): the giant burr, the fur loops it snags, and the two tapes he copied from it.
// World C (today, x = 200): the pen that drifts onto the astronaut's patch.
import * as THREE from 'three';
import {random} from 'remotion';
import {T, ramp, CUTS} from './timeline';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

export const XB = 100, XC = 200;
export const BIG = V(XB, 1.45, 0);               // giant burr centre
export const BURR_R = 0.3, BURR_L = 0.42, N_SPINE = 110;
export const SB = V(XB, 0.25, 0);                // the tapes (loop tape top face at SB.y)
export const GRID = {cols: 6, rows: 6, dx: 0.12, dz: 0.11};
const CLOSED = 0.17, OPEN = 0.62;

export const stripAt = (t: number) => {
  const C = CUTS();
  const loopY = SB.y;
  if (t < C.c1) {                                // the opener: the tapes rip apart, hooks spring up
    const rip = ramp(t, 0.35, 0.8);
    return {hookY: loopY + CLOSED + (OPEN - CLOSED) * rip, loopY, fly: () => 1, hookBase: 1, loopsIn: 1, cotton: 0, wear: 0,
      flash: Math.max(0, 1 - Math.abs(t - 0.6) * 4), burrOn: false};
  }
  const fly = (i: number) => ramp(t, T.copied + 0.1 + (i % 12) * 0.05 + ((i / 12) | 0) * 0.08, T.copied + 0.6 + (i % 12) * 0.05 + ((i / 12) | 0) * 0.08);
  const hookBase = ramp(t, T.copied, T.copied + 0.5);
  const loopsIn = ramp(t, T.other - 0.15, T.other + 0.35);
  const cotton = ramp(t, T.cotton - 0.1, T.cotton + 0.25) * (1 - ramp(t, T.nylon - 0.05, T.nylon + 0.25));
  // gap: open until the loops arrive, clap shut; cotton: open, (re)close, pop open limp; nylon: clap shut and hold
  const shut1 = ramp(t, T.other + 0.45, T.other + 0.65);
  const open1 = ramp(t, T.cotton + 0.35, T.cotton + 0.6);
  const shut2 = ramp(t, T.years - 0.3, T.years - 0.1);
  const open2 = ramp(t, T.years + 0.5, T.years + 0.7);
  const shut3 = ramp(t, T.nylon + 0.3, T.nylon + 0.5);
  const open4 = ramp(t, T.y1955 + 0.25, T.y1955 + 0.55);   // 1955: the nylon tape peels open ... and claps shut again: it holds
  const shut4 = ramp(t, T.named - 0.25, T.named - 0.05);
  let g = 1 - shut1; g += open1; g -= shut2; g += open2; g -= shut3; g += open4; g -= shut4;
  g = Math.min(1, Math.max(0, g));
  const wear = t < T.cotton + 0.45 ? 0 : t < T.years + 0.55 ? 1 : t < T.nylon + 0.1 ? 2 : 0;
  const flash = [T.other + 0.65, T.nylon + 0.5, T.named - 0.05].reduce((a, c) => Math.max(a, t > c ? Math.max(0, 1 - (t - c) * 3) : 0), 0);
  return {hookY: loopY + CLOSED + (OPEN - CLOSED) * g, loopY, fly, hookBase, loopsIn, cotton, wear, flash, burrOn: t < T.other - 0.1};
};

// loops of fur and thread that drift in and snag on the burr's hooks
export const N_LOOPS_FUR = 26;
export const furLoopAt = (i: number, t: number, tips: THREE.Vector3[], burrQ: THREE.Quaternion) => {
  const tipI = (i * 17 + 3) % tips.length;
  const tip = tips[tipI].clone().applyQuaternion(burrQ);
  const dir = tip.clone().normalize();
  const at = tip.clone().add(dir.clone().multiplyScalar(-0.02)).add(BIG);
  const start = BIG.clone().add(dir.clone().multiplyScalar(2.2)).add(V((random(`fl${i}`) - 0.5) * 1.5, (random(`fm${i}`) - 0.5) * 1.2, 0.5));
  const a = T.loop - 0.35 + (i / N_LOOPS_FUR) * 1.4, u = ramp(t, a, a + 0.7);
  const q = new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), V(dir.y, -dir.x, 0.3).normalize());
  const s = t < a || t >= T.other - 0.1 ? 0 : 1;
  return {pos: start.lerp(at, u), q, s};
};

// the pen that floats toward the astronaut and sticks to the patch
export const penAt = (t: number) => {
  const a = T.space + 0.05, b = T.space + 0.9;
  const from = V(XC + 2.0, 1.55, 0.7), to = V(XC + 1.07, 1.12, 0.3);
  const u = ramp(t, a, b);
  return {pos: from.clone().lerp(to, u).add(V(0, Math.sin(t * 2.2) * 0.04 * (1 - u), 0)), rot: 1.2 + t * 1.4 * (1 - u) + u * 0.3};
};
