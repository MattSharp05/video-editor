// World A (the mountain walk, at the origin): where the dog, George and the burrs are at any time.
import * as THREE from 'three';
import {random} from 'remotion';
import {T, ramp, CUTS} from './timeline';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

export const MICRO = V(1.15, 0, -0.35);          // the brass microscope (stage top at y 0.52)
export const MICRO_STAGE = V(1.15, 0.565, -0.35);
export const DOG_END = V(0.35, 0, 0.35), DOG_START = V(-2.6, 0, 0.35);
// the walk: both start at the left and stop by the microscope bench
export const walkU = (t: number) => { const a = CUTS().c1 - 1.2, b = T.most - 0.2, x = Math.min(1, Math.max(0, (t - a) / (b - a))); return 0.8 * x + 0.2 * ramp(t, a, b); };
export const dogAt = (t: number) => {
  const end = t >= CUTS().c4;               // final shot: he sits, turned a little to the camera
  if (end) return {pos: V(0.2, 0, 0.45), rot: Math.PI * 0.32, walk: 0, stand: 0, ph: 0, wag: t * 9};
  const u = walkU(t), pos = DOG_START.clone().lerp(DOG_END, u);
  const moving = Math.min(1, Math.max(0, 1 - Math.abs(u - 0.5) * 2) * 3);
  const sit = ramp(t, T.most + 0.3, T.most + 0.9);
  return {pos, rot: Math.PI / 2 - 0.5 * sit, walk: moving * (1 - sit), stand: 1 - sit, ph: u * 70, wag: t * 8};
};
export const georgeAt = (t: number) => {
  const u = walkU(t);
  const pos = V(-3.4, 0, -0.75).lerp(V(-0.35, 0, -1.0), u);
  const turn = ramp(t, T.most - 0.3, T.most + 0.4);
  const moving = Math.min(1, Math.max(0, 1 - Math.abs(u - 0.5) * 2) * 3);
  if (t >= CUTS().c4) return {pos: V(-0.45, 0, -0.1), rot: Math.PI * 0.18, walk: 0};
  return {pos, rot: Math.PI / 2 * (1 - turn) + turn * (Math.PI / 2 + 0.45), walk: moving};
};

// burr plants along the path (stalk + burr heads)
export const PLANTS = [-1.75, -1.05, -0.45].flatMap((x, k) => [
  {x, z: 0.85 + 0.1 * random(`pz${k}`), h: 0.55 + 0.1 * random(`ph${k}`)},
  {x: x + 0.25, z: -0.65 - 0.1 * random(`pq${k}`), h: 0.6 + 0.1 * random(`pr${k}`)}]);
// each burr: a head on a plant, a spot on the dog (local, dog faces +z), when it leaps, when it is pulled off
const DOG_SPOTS: [number, number, number][] = [
  [0.12, 0.47, -0.05], [-0.12, 0.47, -0.08], [0.1, 0.5, 0.1], [-0.11, 0.52, 0.12], [0.0, 0.56, -0.12], [0.13, 0.36, -0.18],
  [-0.13, 0.37, -0.2], [0.08, 0.3, 0.14], [-0.08, 0.28, 0.15], [0.06, 0.62, 0.22], [-0.06, 0.63, 0.22], [0.11, 0.42, 0.05],
  [-0.12, 0.42, 0.03], [0.0, 0.58, 0.05], [0.09, 0.2, -0.2], [-0.09, 0.2, -0.21], [0.0, 0.62, -0.28], [0.07, 0.15, 0.13],
];
export const N_BURR = DOG_SPOTS.length;
export const HERO = 0;                       // the one that goes under the microscope
export const BURRS = DOG_SPOTS.map((s, i) => {
  const p = PLANTS[i % PLANTS.length];
  const a = (i / N_BURR) * Math.PI * 2 * 3.1;
  const head = V(p.x + Math.cos(a) * 0.07, p.h - 0.05 * ((i / PLANTS.length) | 0), p.z + Math.sin(a) * 0.07);
  return {head, spot: V(...s), leap: random(`lp${i}`), off: random(`of${i}`), drop: V((random(`dx${i}`) - 0.5) * 0.9, 0, (random(`dz${i}`) - 0.3) * 0.7)};
});
// burr state: on its plant, flying, on the dog, falling off, on the floor, or (hero) floating to the microscope
export const dogMatrix = (t: number) => {
  const d = dogAt(t); const m = new THREE.Matrix4().makeRotationY(d.rot); m.setPosition(d.pos); return m;
};
export const burrAt = (i: number, t: number): THREE.Vector3 => {
  const b = BURRS[i];
  const leapT = T.home - 0.5 + b.leap * 1.6, FLY = 0.38;
  const onDog = (tt: number) => b.spot.clone().applyMatrix4(dogMatrix(tt));
  if (t >= CUTS().c4) return i === HERO ? V(0.2, 0, 0.45).add(V(0.0, 0.52, 0.0).applyAxisAngle(V(0, 1, 0), Math.PI * 0.32)).add(V(0.09, 0, 0.05)) : V(0, -50, 0);
  if (t < leapT) return b.head.clone();
  if (t < leapT + FLY) { const u = (t - leapT) / FLY; const a = b.head, c = onDog(t);
    return a.clone().lerp(c, u).add(V(0, Math.sin(u * Math.PI) * 0.35, 0)); }
  if (i === HERO) {
    const g = T.george - 0.1, arrive = T.george + 1.0;
    if (t < g) return onDog(t);
    const from = onDog(g), u = ramp(t, g, arrive);
    return from.clone().lerp(MICRO_STAGE, u).add(V(0, Math.sin(u * Math.PI) * 0.4, 0));
  }
  const offT = T.most + 0.2 + b.off * (T.george - T.most - 0.3);
  if (t < offT) return onDog(t);
  const from = onDog(offT), u = Math.min(1, (t - offT) / 0.55);
  const p = from.clone().lerp(from.clone().add(b.drop), u); p.y = Math.max(0.03, from.y * (1 - u * u) + Math.sin(u * Math.PI) * 0.12);
  return p;
};
