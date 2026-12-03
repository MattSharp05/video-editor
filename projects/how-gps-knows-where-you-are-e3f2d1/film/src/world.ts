// The film's worlds, shots and camera, as pure functions of time (no React), so Film (overlays) and Scene (3D)
// agree on every position. Units: space world = Earth radii (1 = 6,371 km), YOU turned to the top (+y);
// city world = km on the ground, YOU at the origin.
import * as THREE from 'three';
import {T, ramp} from './timeline';

export const KM = 6371;            // km per space unit
export const C_KM = 299792.458;    // km/s
export const R_ORBIT = (KM + 20200) / KM;   // GPS orbit radius, 4.17 Earth radii
export const YOU = new THREE.Vector3(0, 1, 0);
export const YOU_LL = {lat: 40.7, lon: -74.0};   // New York (any city works; it has bright lights)

// The four satellites the phone hears (A overhead-ish, then B, C, D). World coords, YOU at the top.
const dir = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z).normalize().multiplyScalar(R_ORBIT);
export const SATS = [dir(0.1, 1, 0.04), dir(-0.62, 0.8, 0.22), dir(0.66, 0.76, -0.3), dir(0.22, 0.84, 0.62)];
export const SAT_COL = ['#FFB347', '#FFB347', '#FFB347', '#FFB347'];
export const DIST = SATS.map((s) => s.distanceTo(YOU));                  // space units
export const DIST_KM = DIST.map((d) => d * KM);
export const DELAY_S = DIST_KM.map((d) => d / C_KM);                      // real travel time, s

// Signals: emitted together, shown slowed down; the nearest arrives at T.checks, the farthest before T.later.
const dmin = Math.min(...DIST), dmax = Math.max(...DIST);
export const SIG_V = (dmax - dmin) / Math.max(0.8, T.later - 0.35 - (T.checks + 0.15));
export const SIG_T0 = T.checks + 0.15 - dmin / SIG_V;
export const arriveAt = (i: number) => SIG_T0 + DIST[i] / SIG_V;
export const SLOWMO = Math.round((DIST[0] / SIG_V) / DELAY_S[0]);

// Shots: hard cuts on line starts (motion-principles: cuts between worlds land on the words).
export type Shot = {name: string; a: number; b: number; world: 'space' | 'city'; from: [number[], number[]]; to: [number[], number[]]};
const sa = SATS[0];
const near = (dx: number, dy: number, dz: number) => [sa.x + dx, sa.y + dy, sa.z + dz];
export const SHOTS: Shot[] = [
  // hook: beside satellite A, Earth's night side below, the first pulse leaving for the city
  {name: 'hook', a: 0, b: T.cut[1], world: 'space', from: [near(-0.3, 1.5, 0.7), near(0, -0.32, 0)], to: [near(-0.2, 1.2, 0.45), near(0, -0.32, 0)]},
  // the constellation: pull back to the whole Earth inside its six orbits
  {name: 'wide', a: T.cut[1], b: T.cut[2], world: 'space', from: [[3.5, 6.5, 9.5], [0, 0.3, 0]], to: [[-2.5, 5.2, 13.5], [0, 0.2, 0]]},
  // what one satellite says: the time and where it is
  {name: 'say', a: T.cut[2], b: T.cut[3], world: 'space', from: [near(0.3, 1.5, 1.0), near(0, -0.32, 0)], to: [near(0.22, 1.25, 0.8), near(0, -0.32, 0)]},
  // four signals race down at the speed of light (slowed), arrive one after another
  {name: 'race', a: T.cut[3], b: T.cut[6], world: 'space', from: [[0.6, 3.6, 12.5], [0, 2.55, 0]], to: [[-1.6, 3.3, 12.0], [0, 2.45, 0]]},
  // the four spheres meet in one spot
  {name: 'fix', a: T.cut[6], b: T.cut[7], world: 'space', from: [[-2.6, 2.4, 6.4], [0, 1.15, 0]], to: [[0.6, 1.9, 4.6], [0, 1.0, 0]]},
  // the twist: a day passes; the clock in orbit pulls ahead of the one on the ground
  {name: 'clocks', a: T.cut[7], b: T.cut[11], world: 'space', from: [near(-0.6, 1.5, 0.4), near(0, -0.32, 0)], to: [near(-0.3, 1.4, 0.75), near(0, -0.32, 0)]},
  // uncorrected: the blue dot wanders off over the city, 11 km in a day
  {name: 'drift', a: T.cut[11], b: T.cut[12], world: 'city', from: [[-2.2, 6, 2.7], [0.3, 0, -0.4]], to: [[-9.3, 10, 11.7], [3.9, 0, -4.9]]},
  // the fix: clocks set slow before launch
  {name: 'setslow', a: T.cut[12], b: T.cut[13], world: 'space', from: [near(0.6, 1.5, 1.0), near(0, -0.32, 0)], to: [near(0.4, 1.3, 0.8), near(0, -0.32, 0)]},
  // the payoff: the dot snaps home
  {name: 'home', a: T.cut[13], b: 1e9, world: 'city', from: [[-9.3, 10, 11.7], [3.9, 0, -4.9]], to: [[-1.6, 4.8, 3.2], [0, 0, -0.3]]},
];
export const shotAt = (t: number) => SHOTS.find((s) => t >= s.a && t < s.b) ?? SHOTS[SHOTS.length - 1];
const ease = (x: number) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const V = (a: number[]) => new THREE.Vector3(a[0], a[1], a[2]);
export const FOV = 35;
export const camOf = (t: number) => {
  const s = shotAt(t);
  const end = s.b > 1e8 ? T.end : s.b;
  // slow in, no stop: a gentle ease over the shot (s-curve on the middle 80 %)
  const u = ease(0.1 + 0.8 * (t - s.a) / Math.max(0.5, end - s.a)) * 0.92 + 0.08 * ((t - s.a) / Math.max(0.5, end - s.a));
  const pos = V(s.from[0]).lerp(V(s.to[0]), u), target = V(s.from[1]).lerp(V(s.to[1]), u);
  return {pos, target, shot: s};
};

// screen position (1080x1920 px) of a world point at time t; z > 1 means behind the camera
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.005, 400);
export const project = (t: number, p: THREE.Vector3) => {
  const c = camOf(t); cam.position.copy(c.pos); cam.lookAt(c.target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const v = p.clone().project(cam);
  return {x: (v.x + 1) / 2 * 1080, y: (1 - v.y) / 2 * 1920, behind: v.z > 1};
};

// a day passing in the clocks shot: 0 -> 1 between "Up there" and the end of "a day"
export const dayOf = (t: number) => ramp(t, T.l[8] + 0.2, T.dayEnd);
// uncorrected drift on the ground, km (city world): 0 -> 11.4 over the "Left alone" line
export const DRIFT_DIR = new THREE.Vector3(0.62, 0, -0.78).normalize();
export const driftKm = (t: number) => (t < T.cut[13] ? 11.4 * ramp(t, T.l[11] + 0.25, T.cut[12] - 0.3) : 11.4 * (1 - ramp(t, T.l[13] + 0.05, T.l[13] + 0.8)));
