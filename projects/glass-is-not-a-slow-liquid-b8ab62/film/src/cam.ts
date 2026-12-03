// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// Three shots with hard cuts (CUT1, CUT2): no spline runs across a cut.
import * as THREE from 'three';
import {T, CUT1, CUT2, DUR_S} from './timeline';
// The window: 2 columns x 3 rows of panes in lead came, standing on a stone sill, glass plane z = 0.
export const WIN = {cols: 2, rows: 3, pw: 0.62, ph: 0.78, lead: 0.05, y0: 0.6, thin: 0.016, thick: 0.11};
export const paneCenter = (c: number, r: number) => new THREE.Vector3((c - 0.5) * (WIN.pw + WIN.lead), WIN.y0 + WIN.ph / 2 + r * (WIN.ph + WIN.lead), 0);
export const DISC = new THREE.Vector3(20, 1.6, 0);   // the glassmaker's disc, its own corner of the stage
type Key = [number, number, number, number, number, number, number];
const S0: Key[] = [
  [0, 0.5, 1.45, 3.3, -0.1, 1.2, 0.3],
  [T.bottom + 0.3, -1.2, 1.0, 2.9, -0.22, 0.95, 0.5],
  [T.drip + 0.3, -1.1, 0.95, 2.8, -0.22, 0.93, 0.5],
  [T.myth + 0.4, 0.55, 0.95, 2.3, -0.3, 0.6, 0.2],
  [T.nope + 0.6, 0.45, 1.25, 2.6, -0.25, 1.0, 0],
  [T.room + 0.4, 1.3, 1.95, 5.3, 0, 1.85, 0],
  [T.billion + 0.6, -1.5, 1.95, 5.0, 0, 1.85, 0],
  [T.why + 0.6, -1.05, 0.8, 1.3, 0.05, 0.63, 0],
  [CUT1 + 0.01, -0.95, 0.76, 1.18, 0.08, 0.62, 0],
];
const D = (x: number, y: number, z: number) => [DISC.x + x, DISC.y + y, DISC.z + z];
const S1: Key[] = [
  [CUT1, ...D(1.2, 0.35, 3.6), ...D(0, 0, 0)] as Key,
  [T.disc + 0.5, ...D(3.2, 0.8, 7.6), ...D(0, -0.05, 0)] as Key,
  [T.spots + 0.7, ...D(6.6, 0.6, 4.4), ...D(0, -0.05, 0)] as Key,
  [T.cut + 0.6, ...D(0.9, 0.6, 7.4), ...D(0, 0, 0)] as Key,
  [T.uneven + 0.9, ...D(2.2, 0.8, 6.6), ...D(0, 0, 0.6)] as Key,
  [CUT2 + 0.01, ...D(2.4, 0.85, 6.4), ...D(0, 0, 0.6)] as Key,
];
const S2: Key[] = [
  [CUT2, 1.7, 1.9, 4.9, 0.1, 1.85, 0],
  [T.top - 0.6, 1.2, 2.3, 4.2, 0.15, 2.2, 0],
  [T.top + 0.7, 0.9, 2.5, 3.7, 0.3, 2.35, 0],
  [T.never + 0.4, 0.45, 1.95, 5.4, 0, 1.85, 0],
  [DUR_S + 0.5, 0.2, 1.9, 6.1, 0, 1.85, 0],
];
const SHOTS = [S0, S1, S2];
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) =>
  0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
export const camAt = (t: number) => {
  const K = SHOTS[t < CUT1 ? 0 : t < CUT2 ? 1 : 2];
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
