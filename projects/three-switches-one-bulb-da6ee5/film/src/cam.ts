// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// Two shots with one hard cut (CUT1): no spline runs across it.
import * as THREE from 'three';
import {T, CUT1, DUR_S} from './timeline';
// Set A: a wall (front face z = WALL.z) with a brass switch plate and a door; the room behind holds the bulb.
export const WALL = {x0: -1.7, x1: 1.7, h: 2.3, z: 0.08, th: 0.16, doorX0: 0.45, doorX1: 1.25, doorH: 1.95};
export const PLATE = new THREE.Vector3(-0.72, 1.2, WALL.z);
export const SW_DX = 0.2;
export const swPos = (k: number) => PLATE.clone().add(new THREE.Vector3((k - 1) * SW_DX, 0.02, 0.03));
export const BULB_A = new THREE.Vector3(0.1, 1.72, -1.0);
// Set B: the answer house, three open-front floors stacked, far from set A.
export const HOUSE = {x: 30, w: 1.9, d: 1.5, fh: 1.58, slab: 0.08};
export const floorY = (i: number) => i * HOUSE.fh;       // 0 bottom (cold, 3), 1 middle (warm, 1), 2 top (lit, 2)
export const bulbB = (i: number) => new THREE.Vector3(HOUSE.x, floorY(i) + 1.0, -0.75);
type Key = [number, number, number, number, number, number, number];
const S0: Key[] = [
  [0, 0.7, 5.3, 4.6, 0.0, 1.15, -0.5],
  [T.solve + 0.5, 0.3, 4.7, 4.0, -0.1, 1.15, -0.4],
  [T.out + 0.4, -0.85, 1.5, 2.35, -0.66, 1.15, 0],
  [T.hangs + 0.5, 0.3, 5.4, 3.0, 0.25, 1.2, -0.9],
  [T.closed + 0.6, 0.6, 3.2, 4.4, 0.6, 1.1, -0.2],
  [T.once + 0.4, 0.75, 1.55, 3.6, 0.7, 1.1, 0],
  [T.which + 0.5, -0.35, 1.55, 3.3, -0.3, 1.15, 0],
  [T.pause + 1.4, -0.15, 1.7, 4.6, -0.12, 1.2, 0],
  [T.got + 0.3, -0.5, 1.45, 2.6, -0.6, 1.18, 0],
  [T.wait + 1.2, -0.9, 1.5, 2.5, -0.62, 1.18, 0],
  [T.two + 0.5, -0.6, 1.4, 2.4, -0.7, 1.18, 0],
  [T.open + 0.6, 0.55, 1.5, 3.2, 0.8, 1.1, 0],
  [CUT1 + 0.01, 0.82, 1.3, 1.6, 0.86, 1.05, -0.6],
];
const H = (x: number, y: number, z: number, tx: number, ty: number, tz: number) => [HOUSE.x + x, y, z, HOUSE.x + tx, ty, tz];
const mid = (i: number) => floorY(i) + 0.78;
const S1: Key[] = [
  [CUT1, ...H(0.35, mid(2) + 0.15, 2.5, 0, mid(2), -0.75)] as Key,
  [T.boff - 0.15, ...H(-0.25, mid(2) + 0.2, 2.75, 0, mid(2), -0.75)] as Key,
  [T.warm + 0.55, ...H(0.25, mid(1) + 0.15, 2.55, 0, mid(1), -0.75)] as Key,
  [T.cold - 0.1, ...H(-0.2, mid(1) + 0.0, 2.7, 0, mid(1) - 0.2, -0.75)] as Key,
  [T.cold + 0.6, ...H(0.2, mid(0) + 0.15, 2.55, 0, mid(0), -0.75)] as Key,
  [T.eyes + 0.6, ...H(0.6, 2.9, 8.6, 0, 2.85, -0.75)] as Key,
  [DUR_S + 0.5, ...H(0.3, 2.9, 9.1, 0, 2.85, -0.75)] as Key,
];
const SHOTS = [S0, S1];
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) =>
  0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
export const camAt = (t: number) => {
  const K = SHOTS[t < CUT1 ? 0 : 1];
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[Math.max(0, i - 1)], b = K[i], c = K[i + 1], d = K[Math.min(K.length - 1, i + 2)];
  const x = Math.min(1, Math.max(0, (t - b[0]) / (c[0] - b[0])));
  const u = x * x * (3 - 2 * x) * 0.5 + x * 0.5;
  const v = [1, 2, 3, 4, 5, 6].map((j) => cr(a[j], b[j], c[j], d[j], u));
  return {pos: new THREE.Vector3(v[0], v[1], v[2]), target: new THREE.Vector3(v[3], v[4], v[5])};
};
export const FOV = 40;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.01, 100);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
