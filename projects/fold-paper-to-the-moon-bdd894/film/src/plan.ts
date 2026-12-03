// What the film shows at time t: which world, how many folds (n, continuous), and the camera's scale.
// The world is drawn in "view units" = metres / S around a view centre O (metres up the stack's axis), so the
// camera can go from a 0.1 mm sheet to the Moon without float trouble. S = frame height in metres.
import * as THREE from 'three';
import {T, ramp} from './timeline';
export type World = 'space' | 'desk' | 'city';
export const H0 = 0.0001;                      // one sheet, metres
export const R_E = 6.371e6, MOON_D = 3.844e8, R_M = 1.737e6;
export const MOON = new THREE.Vector3(2.6e6, MOON_D, -1.0e6); // the thread passes just beside the Moon's limb
export const TOWER = 828, TOWER_X = 260;
export const MUG_X = 0.15, MUG_Z = 0.0;
export const heightOf = (n: number) => H0 * Math.pow(2, n);
const lg = (a: number, b: number, u: number) => Math.exp(Math.log(a) + (Math.log(b) - Math.log(a)) * u);
const ease = (u: number) => u * u * (3 - 2 * u);
export type Plan = {world: World; n: number; S: number; O: number; az: number; tilt: number; cutAt: number; X?: number};
export const planAt = (t: number): Plan => {
  // hook: near the Moon, the thread climbs past it (41 -> 42 folds)
  if (t < T.sheet) {
    // the camera rides up with the tip until the Moon comes into frame, then holds while the tip passes it
    const n = 41.2 + 0.8 * ramp(t, 0, T.moon1 + 0.5);
    const S = 2.3e7, O = Math.min(heightOf(n) - 0.12 * S, MOON_D + 1.5e6 + t * 1.2e5);
    return {world: 'space', n, S, O, az: 0.35 - t * 0.03, tilt: 0.12, cutAt: 0};
  }
  if (t < T.pause) {
    // desk: one sheet, three folds, then a run to 10 folds beside the mug
    const fu = (k: number) => ramp(t, T.fold + 0.1 + k * 0.42, T.fold + 0.5 + k * 0.42);
    let n = fu(0) + fu(1) + fu(2);
    n += 7 * ramp(t, T.ten - 0.15, T.ten + 0.85);
    const S = lg(0.3, 0.42, ramp(t, T.thin + 0.6, T.fold + 0.4)) * lg(1, 0.95, ramp(t, T.ten + 0.2, T.mug + 0.4));
    const O = S * 0.18;
    return {world: 'desk', n, S, O, az: -0.7 + 0.75 * (t - T.sheet) / (T.pause - T.sheet), tilt: 0.12 + 0.3 * ramp(t, T.thin + 0.6, T.fold + 0.4) - 0.12 * ramp(t, T.ten, T.mug), cutAt: T.sheet, X: 0.02 + 0.065 * ramp(t, T.ten - 0.2, T.mug)};
  }
  if (t < T.space) {
    // city at dusk: the tallest building, the stack still a dot at 10 folds; guess; then 23 folds shoots past
    const n = 10 + 13 * ease(ramp(t, T.just - 0.05, T.just + 0.9));
    const S = lg(1900, 2100, ramp(t, T.pause, T.space));
    return {world: 'city', n, S, O: S * 0.22, az: 0.55 - 0.5 * (t - T.pause) / (T.space - T.pause), tilt: 0.1, cutAt: T.pause};
  }
  if (t < T.record) {
    // one pull-back: city -> curve of the Earth -> Earth and Moon -> the tip passes the Moon
    const u1 = ramp(t, T.space, T.reaches + 0.9);
    const n1 = 23 + 7 * u1;
    const u2 = ramp(t, T.at42 - 0.1, T.past - 0.1);
    const n = n1 + 12 * ease(u2);
    const S1 = lg(2100, 3.2e5, u1);
    const S2 = lg(3.2e5, 7.5e8, u2);
    const S3 = lg(7.5e8, 2.6e7, ramp(t, T.past - 0.3, T.past + 1.1));
    const S = t < T.at42 - 0.1 ? S1 : t < T.past - 0.3 ? S2 : S3;
    let O = S * (0.22 + 0.14 * u1);
    if (t >= T.past - 0.3) O = lg(7.5e8 * 0.36, MOON_D + 1.5e6, ramp(t, T.past - 0.3, T.past + 1.1));
    return {world: S > 4e4 ? 'space' : 'city', n, S, O, az: 0.05 + 0.9 * ramp(t, T.space, T.record), tilt: 0.1 - 0.06 * u2, cutAt: T.space};
  }
  // the record: 12 folds on the desk, beside the mug; then a slow rise up the ghost line
  const S = lg(0.8, 0.9, ramp(t, T.record, T.voEnd + 1.5));
  const n = 12 * ease(ramp(t, T.record + 0.15, T.twelve + 0.1));
  return {world: 'desk', n, S, O: S * 0.3 + 0.15 * ramp(t, T.doubling, T.voEnd + 1.5), az: 0.55 - 0.7 * ramp(t, T.record, T.voEnd + 1.5), tilt: 0.3 - 0.1 * ramp(t, T.record, T.voEnd + 1.5), cutAt: T.record, X: 0.07};
};
export const FOV = 35;
export const D = 0.5 / Math.tan((FOV / 2) * Math.PI / 180);
// camera in view units: orbit at azimuth az, raised by tilt, looking at the view centre
export const camOf = (p: Plan) => ({
  pos: new THREE.Vector3(Math.sin(p.az) * D * Math.cos(p.tilt), Math.sin(p.tilt) * D, Math.cos(p.az) * D * Math.cos(p.tilt)),
  target: new THREE.Vector3(0, 0, 0),
});
export const toView = (p: Plan, x: number, y: number, z: number) => new THREE.Vector3((x - (p.X ?? 0)) / p.S, (y - p.O) / p.S, z / p.S);
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.0005, 5e4);
export const project = (p: Plan, x: number, y: number, z: number) => {
  const c = camOf(p); cam.position.copy(c.pos); cam.lookAt(c.target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = toView(p, x, y, z).project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920, behind: q.z > 1};
};
// paper stack footprint after n folds (area halves each fold)
export const footprint = (n: number) => {
  const k = Math.pow(2, -n / 2); return {w: 0.21 * k, d: 0.297 * k};
};
