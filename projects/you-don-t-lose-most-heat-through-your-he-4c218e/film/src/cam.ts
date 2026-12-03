// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
import * as THREE from 'three';
import {T} from './timeline';
// keys: [t, pos xyz, target xyz]
const K: [number, number, number, number, number, number, number][] = [
  [0, -0.35, 1.05, 3.75, 0, 1.25, 0],
  [T.myth - 0.2, 0.15, 1.05, 3.55, 0, 1.25, 0],
  [T.myth + 1.0, 0.45, 1.75, 2.35, 0, 1.62, 0],
  [T.but - 0.1, 0.6, 1.8, 2.25, 0, 1.66, 0],
  [T.but + 1.1, 0.55, 1.15, 3.65, 0, 1.2, 0.1],
  [T.where - 0.2, -0.6, 1.1, 3.6, 0, 1.2, 0.1],
  [T.fifties + 0.6, -0.9, 0.95, 3.6, 0, 1.22, 0],
  [T.suits + 1.4, -0.4, 0.95, 3.55, 0, 1.22, 0],
  [T.bare + 0.8, 0.35, 1.72, 2.75, 0, 1.6, 0],
  [T.shorts - 0.3, 0.5, 1.65, 2.9, 0, 1.55, 0],
  [T.shorts + 0.8, 0.75, 0.9, 3.5, 0, 1.18, 0],
  [T.wear + 0.2, -0.45, 1.0, 3.6, 0, 1.22, 0],
  [T.voEnd + 1.6, -0.35, 1.1, 3.9, 0, 1.25, 0],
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
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.01, 100);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
