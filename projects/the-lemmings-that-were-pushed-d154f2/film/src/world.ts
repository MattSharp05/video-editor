// Where everything is, as pure functions of time (shared by the 3D scene, the overlays and the sound).
// Set A: the film set (a rock cliff standing in dark water, a snowy turntable on top, a crate, a film camera on a
// tripod). Set B: the tundra (a snowy island in the same water), l06-l08.
import * as THREE from 'three';
import {random} from 'remotion';
import {T, ramp} from './timeline';
import type {LPose} from './lemming';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
export const CH = 0.9, EDGE = 0.35, CLIFF_X0 = -2.0, CLIFF_Z = 1.15;  // cliff top height, ledge x, back x, half depth
export const TT = V(-0.45, CH, 0), TT_R = 0.42, TT_H = 0.05;          // turntable
export const CRATE = V(-1.35, CH, -0.4), CRATE_S = 0.42;
export const CAMERA_AT = V(1.55, 0, 1.75);                             // the film camera's tripod foot
export const ISLE_R = 2.0;                                             // tundra island radius
export const setA = (t: number) => t < T.real || t >= T.staged;
const SA = 0.6; // figurine scale on the film set
const G = 6.0; // figurine-scale gravity

// the turntable's angle (spins up on "They put them", stops as the board comes)
export const ttAngle = (t: number) => { let a = 0; const s = 1 / 60; for (let u = T.turn; u < Math.min(t, T.pushed + 0.6); u += s) a += 4.2 * ramp(u, T.turn, T.turn + 0.6) * (1 - ramp(u, T.pushed, T.pushed + 0.5)) * s; return a; };
// the push board's x (its front face); sweeps across the turntable to the ledge
export const boardX = (t: number) => TT.x - TT_R - 0.15 + (EDGE + 0.12 - (TT.x - TT_R - 0.15)) * ramp(t, T.pushed + 0.35, T.river + 0.3);
export const boardO = (t: number) => ramp(t, T.pushed, T.pushed + 0.3) * (1 - ramp(t, T.real - 0.01, T.real));
// crate drop
export const crateY = (t: number) => { const d = t - (T.shipped + 0.05); if (d < 0) return 6; const y = CH + 1.6 - 0.5 * 9 * d * d; return Math.max(CH, y); };
export const crateLand = T.shipped + 0.05 + Math.sqrt(1.6 * 2 / 9);
export const lidOpen = (t: number) => ramp(t, crateLand + 0.25, crateLand + 0.6);

type Splash = {t: number; x: number; z: number};
export const SPLASHES: Splash[] = [];
const fall = (x0: number, y0: number, z: number, t0: number, vx: number, vy: number, t: number) => {
  const d = t - t0, y = y0 + vy * d - 0.5 * G * d * d; return {x: x0 + vx * d, y, z, d};
};
const landT = (y0: number, vy: number) => (vy + Math.sqrt(vy * vy + 2 * G * y0)) / G;
const hidden = (): LPose => ({pos: V(0, -5, 0), yaw: 0, hop: 0, move: 0, tilt: 0, roll: 0, sc: 0, sink: 0});
// a figurine falling into the water: tumbles, splashes, sinks
const faller = (x0: number, y0: number, z: number, t0: number, vx: number, vy: number, yaw: number, t: number, k: number): LPose => {
  const tl = landT(y0, vy), d = t - t0;
  if (d < tl) { const p = fall(x0, y0, z, t0, vx, vy, t); return {pos: V(p.x, p.y, p.z), yaw, hop: 0, move: 0, tilt: -1.6 * d / tl * (0.8 + 0.4 * k), roll: 0.6 * d * (k - 0.5), sc: 1, sink: 0}; }
  const s = ramp(d, tl, tl + 0.5); if (s >= 1) return hidden();
  return {pos: V(x0 + vx * tl, -0.12 * s, z), yaw, hop: 0, move: 0, tilt: -1.3, roll: 0.3, sc: 1 - 0.3 * s, sink: s};
};

// G1: lemmings at the cliff edge (the myth picture); one leaps
const G1 = [-0.55, -0.3, -0.06, 0.18, 0.44].map((z, i) => ({x: EDGE - 0.12 - 0.07 * random(`g1x${i}`), z, yaw: Math.PI / 2 + (random(`g1y${i}`) - 0.5) * 0.7}));
// two leap (the myth picture at the hook, and again as the 1958 film "showed lemmings leaping")
export const LEAPS: Record<number, number> = {2: 0.55, 4: T.leaping - 0.1};
Object.entries(LEAPS).forEach(([i, lt]) => SPLASHES.push({t: lt + landT(CH, 0.9), x: G1[+i].x + 0.1 + 0.55 * landT(CH, 0.9), z: G1[+i].z}));
const g1At = (i: number, t: number): LPose => { const p = g1Raw(i, t); return {...p, sc: p.sc * SA}; };
const g1Raw = (i: number, t: number): LPose => {
  if (t >= T.shipped) return hidden();
  const g = G1[i];
  const LT = LEAPS[i];
  if (LT !== undefined && t >= LT - 0.2) {
    if (t < LT) return {pos: V(g.x + 0.1 * ramp(t, LT - 0.2, LT), CH, g.z), yaw: Math.PI / 2, hop: t * 30, move: 1, tilt: 0.1, roll: 0, sc: 1, sink: 0};
    return faller(g.x + 0.1, CH, g.z, LT, 0.55, 0.9, Math.PI / 2, t, 0.3);
  }
  return {pos: V(g.x, CH, g.z), yaw: g.yaw + 0.25 * Math.sin(t * 1.3 + i), hop: t * 2 + i, move: 0, tilt: -0.25 - 0.1 * Math.sin(t * 2 + i * 1.7), roll: 0, sc: 1, sink: 0};
};

// G2: the shipped-in lemmings: out of the crate, onto the turntable, spun, pushed off
const N2 = 6;
const G2 = Array.from({length: N2}, (_, i) => ({a: (i / N2) * Math.PI * 2 + 0.3, r: i % 2 ? 0.26 : 0.3, out: crateLand + 0.65 + i * 0.13, k: random(`g2k${i}`)}));
const g2Spot = (i: number, t: number) => { const g = G2[i], a = g.a + ttAngle(t); return V(TT.x + Math.cos(a) * g.r, CH + TT_H, TT.z - Math.sin(a) * g.r); };
// where the board puts each lemming (pushed ahead of it, staggered), and when it goes over the edge
const pushX = (i: number, t: number) => Math.max(g2Spot(i, T.pushed + 0.6).x, boardX(t) + 0.09 + 0.16 * G2[i].k);
const OVER = G2.map((_, i) => { for (let u = T.pushed; u < T.real; u += 1 / 120) if (pushX(i, u) > EDGE) return u; return T.real + 9; });
const VX = 0.7;
G2.forEach((g, i) => { if (OVER[i] < T.real) SPLASHES.push({t: OVER[i] + landT(CH, 0.3), x: EDGE + VX * landT(CH, 0.3), z: g2Spot(i, T.pushed + 0.6).z}); });
const g2At = (i: number, t: number): LPose => { const p = g2Raw(i, t); return {...p, sc: p.sc * SA}; };
const g2Raw = (i: number, t: number): LPose => {
  const g = G2[i];
  if (t < g.out || t >= T.real) return hidden();
  const spot = g2Spot(i, t);
  const top = V(CRATE.x, CH + CRATE_S + 0.02, CRATE.z);
  if (t < g.out + 0.25) { const u = ramp(t, g.out, g.out + 0.25); return {pos: V(top.x, CH + 0.1 + (CRATE_S - 0.08) * u, top.z), yaw: 1.2, hop: 0, move: 0, tilt: 0.5, roll: 0, sc: 1, sink: 0}; }
  const hopEnd = g.out + 0.85;
  if (t < hopEnd) { const u = (t - g.out - 0.25) / 0.6, to = g2Spot(i, hopEnd);
    const p = top.clone().lerp(to, u); p.y += 0.35 * Math.sin(Math.PI * u); return {pos: p, yaw: Math.atan2(to.x - top.x, to.z - top.z), hop: 0, move: 0.3, tilt: 0.3 - 0.6 * u, roll: 0, sc: 1, sink: 0}; }
  if (t < T.pushed + 0.35) { // on the turntable: running against the spin (a treadmill: a few look like a stream)
    const spin = ramp(t, T.turn, T.turn + 0.6) * (1 - ramp(t, T.pushed, T.pushed + 0.5));
    const a = g.a + ttAngle(t), tang = Math.atan2(-Math.sin(a), -Math.cos(a));
    return {pos: spot, yaw: tang * spin + Math.PI / 2 * (1 - spin) + (1 - spin) * (g.k - 0.5), hop: t * 26 + i, move: Math.max(spin, 0.15), tilt: 0, roll: 0, sc: 1, sink: 0}; }
  if (t < OVER[i]) { const x = pushX(i, t), sp = g2Spot(i, T.pushed + 0.6); return {pos: V(x, CH + (x > TT.x + TT_R ? 0 : TT_H), sp.z), yaw: Math.PI / 2 + 0.4 * (g.k - 0.5), hop: t * 24 + i, move: 1, tilt: 0, roll: 0, sc: 1, sink: 0}; }
  return faller(EDGE, CH, g2Spot(i, T.pushed + 0.6).z, OVER[i], VX, 0.3, Math.PI / 2, t, g.k);
};

// G3: the tundra: one, then a boom, a crash, crowded again, then they spread out (some swim)
const N3 = 44;
const G3: {x: number; z: number; yaw: number; k: number}[] = [{x: 0, z: 0.15, yaw: 0.5, k: 0.5}];
for (let s = 0; G3.length < N3 && s < 4000; s++) {
  const r = 1.55 * Math.sqrt(random(`g3r${s}`)), a = random(`g3a${s}`) * Math.PI * 2, x = Math.cos(a) * r, z = Math.sin(a) * r;
  if (G3.every((p) => Math.hypot(p.x - x, p.z - z) > 0.27)) G3.push({x, z, yaw: random(`g3y${s}`) * Math.PI * 2, k: random(`g3k${s}`)});
}
export const KEEP = 6; // survivors of the crash
export const g3Count = (t: number) => {
  if (t < T.every) return 1;
  const up = ramp(t, T.every + 0.2, T.boom + 0.3), down = ramp(t, T.crash + 0.1, T.crash + 0.9), again = ramp(t, T.crowded, T.crowded + 1.0);
  return 1 + (N3 - 1) * up - (N3 - KEEP) * down + (N3 - KEEP) * again;
};
const g3At = (i: number, t: number): LPose => {
  if (setA(t)) return hidden();
  const g = G3[i], n = g3Count(t);
  const sc = Math.min(1, Math.max(0, n - i));   // each one in its turn: pops in (boom), shrinks away (crash)
  const vis = i < KEEP ? 1 : sc;
  if (vis <= 0.001) return hidden();
  const out = ramp(t, T.spread, T.spread + 0.6), d0 = Math.max(0, t - T.spread) * (0.42 + 0.25 * g.k) * out;
  const r0 = Math.hypot(g.x, g.z) || 0.01, ux = g.x / r0 || 1, uz = g.z / r0;
  const r = r0 + d0, x = ux * r, z = uz * r, swim = ramp(r, ISLE_R - 0.05, ISLE_R + 0.15);
  const moving = out > 0.01 ? 1 : 0.25 * (i ? 1 : 0);
  return {pos: V(x, 0.06 * (1 - swim) - 0.07 * swim, z), yaw: out > 0.01 ? Math.atan2(ux, uz) : g.yaw + 0.3 * Math.sin(t * 0.9 + i),
    hop: t * (out > 0.01 ? 22 * (1 - 0.6 * swim) : 4) + i * 1.3, move: moving * (1 - 0.5 * swim), tilt: i === 0 && t < T.every ? -0.3 + 0.2 * Math.sin(t * 3) : 0.2 * swim, roll: 0, sc: Math.sqrt(vis), sink: 0};
};
export const LEMMINGS = N3 + G1.length + N2;
export const lemmingsAt = (t: number): LPose[] => [
  ...G1.map((_, i) => g1At(i, t)), ...G2.map((_, i) => g2At(i, t)), ...G3.map((_, i) => g3At(i, t)),
];
