// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
import * as THREE from 'three';
import {T} from './timeline';
// keys: [t, pos xyz, target xyz]
const K: [number, number, number, number, number, number, number][] = [
  [0, 0.34, 0.4, 0.72, 0.02, 0.1, 0.02],
  [T.under - 0.2, 0.22, 0.37, 0.68, 0.02, 0.09, 0.02],
  [T.coil + 0.4, 0.06, 0.32, 0.4, 0, 0.04, 0],
  [T.twenty + 0.3, -0.07, 0.24, 0.32, 0, 0.045, 0],
  [T.field + 0.3, 0.0, 0.26, 0.62, 0, 0.1, 0],
  [T.flips + 0.9, 0.24, 0.27, 0.6, 0, 0.1, 0],
  [T.put + 0.9, 0.18, 0.33, 0.56, 0, 0.1, 0],
  [T.swirl + 0.5, 0.05, 0.38, 0.33, 0, 0.07, 0],
  [T.heat + 1.0, -0.06, 0.37, 0.34, 0, 0.08, 0],
  [T.boils + 0.4, -0.1, 0.4, 0.46, 0, 0.11, 0],
  [T.ice + 0.2, 0.3, 0.18, 0.44, 0.1, 0.07, 0.1],
  [T.melts + 0.8, 0.33, 0.17, 0.38, 0.12, 0.07, 0.12],
  [T.swap + 0.3, 0.12, 0.55, 0.85, 0, 0.07, -0.2],
  [T.barely + 0.6, 0.0, 0.55, 0.78, 0, 0.07, -0.2],
  [T.sticks + 0.3, 0.24, 0.52, 0.78, 0.06, 0.06, -0.22],
  [T.voEnd + 1.5, 0.3, 0.52, 0.82, 0.06, 0.06, -0.22],
];
// a hard cut from the ice close-up to the wide swap shot
export const CUT = T.swap - 0.05;
const KA = K.filter((k) => k[0] < CUT), KB = K.filter((k) => k[0] >= CUT);
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) =>
  0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
export const camAt = (t: number) => {
  const K = t < CUT ? KA : KB;
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[Math.max(0, i - 1)], b = K[i], c = K[i + 1], d = K[Math.min(K.length - 1, i + 2)];
  const x = Math.min(1, Math.max(0, (t - b[0]) / (c[0] - b[0])));
  const u = x * x * (3 - 2 * x) * 0.5 + x * 0.5;
  const v = [1, 2, 3, 4, 5, 6].map((j) => cr(a[j], b[j], c[j], d[j], u));
  return {pos: new THREE.Vector3(v[0], v[1], v[2]), target: new THREE.Vector3(v[3], v[4], v[5])};
};
export const FOV = 38;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.01, 100);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
