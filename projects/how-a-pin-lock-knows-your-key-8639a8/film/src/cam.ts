// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
import * as THREE from 'three';
import {T} from './timeline';
// keys: [t, pos xyz, target xyz]
const K: [number, number, number, number, number, number, number][] = [
  [0, 2.2, 1.0, 10.0, 0.35, 0.7, 0],
  [T.inside - 0.2, 1.8, 1.05, 10.2, 0.3, 0.7, 0],
  [T.turn + 0.3, 1.6, 1.9, 9.0, 0.0, 0.8, 0],
  [T.block + 0.6, 1.2, 1.7, 8.6, 0.0, 0.85, 0],
  [T.stack + 0.7, 0.5, 1.2, 5.1, 0.0, 0.97, 0],
  [T.bottom - 0.3, 0.3, 1.15, 5.4, 0.0, 0.92, 0],
  [T.bottom + 1.0, -0.7, 1.2, 8.2, 0.0, 0.75, 0],
  [T.notch + 0.6, 1.0, 1.0, 8.4, 0.3, 0.75, 0],
  [T.shear + 0.3, 0.4, 0.95, 6.4, 0.0, 0.74, 0],
  [T.turns + 0.9, 3.0, 1.6, 7.2, 0.3, 0.7, 0],
  [T.wrong + 0.2, 1.6, 1.3, 8.4, 0.3, 0.75, 0],
  [T.nothingT + 0.4, 0.6, 1.1, 7.4, 0.1, 0.8, 0],
  [T.five + 0.5, 0.2, 2.3, 10.6, 0.0, 0.5, 0],
  [T.voEnd + 1.5, -0.3, 2.7, 12.2, 0.0, 0.4, 0],
];
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) =>
  0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
export const camAt = (t: number) => {
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[Math.max(0, i - 1)], b = K[i], c = K[i + 1], d = K[Math.min(K.length - 1, i + 2)];
  const x = Math.min(1, Math.max(0, (t - b[0]) / (c[0] - b[0])));
  const u = x * x * (3 - 2 * x) * 0.5 + x * 0.5;
  const v = [1, 2, 3, 4, 5, 6].map((j) => cr(a[j], b[j], c[j], d[j], u));
  return {pos: new THREE.Vector3(v[0], v[1], v[2]), target: new THREE.Vector3(v[3], v[4], v[5])};
};
export const FOV = 38;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.05, 100);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
