// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
import * as THREE from 'three';
import {T} from './timeline';
// keys: [t, pos xyz, target xyz]
const K: [number, number, number, number, number, number, number][] = [
  [0, -2.2, 1.5, 4.2, 0.05, 1.15, -0.1],
  [T.loop - 0.3, -2.7, 1.6, 3.8, 0.05, 1.12, -0.15],
  [T.loop + 1.6, -3.6, 1.55, 0.6, 0.0, 0.92, -0.25],
  [T.coils - 0.2, -3.5, 1.5, -0.4, 0.0, 0.9, -0.25],
  [T.coils + 1.4, -1.25, 1.45, 2.3, 0.0, 1.2, -0.2],
  [T.soaks + 0.6, -0.8, 1.35, 2.05, 0.0, 1.18, -0.2],
  [T.pump - 0.05, -2.0, 0.85, -1.2, 0.08, 0.42, -0.5],
  [T.squeezes + 0.5, -1.1, 0.5, -1.65, 0.12, 0.25, -0.55],
  [T.hot + 0.6, -0.85, 0.45, -1.75, 0.08, 0.3, -0.55],
  [T.back + 0.4, -1.0, 0.95, -2.6, 0.0, 0.85, -0.45],
  [T.spills + 0.8, -0.6, 1.55, -2.9, 0.0, 1.15, -0.45],
  [T.cools + 0.2, -0.9, 0.9, -2.2, -0.15, 0.6, -0.45],
  [T.tiny + 0.3, -1.4, 0.95, -1.7, -0.25, 0.75, -0.4],
  [T.cold + 0.3, -1.5, 1.6, -1.2, -0.25, 1.45, -0.35],
  [T.why + 0.4, -3.4, 1.5, -1.9, 0.0, 0.9, -0.2],
  [T.four + 0.2, -3.2, 1.5, 0.9, 0.0, 0.9, -0.05],
  [T.door + 0.3, -1.7, 1.5, 3.6, 0.05, 1.0, 0.0],
  [T.voEnd + 1.5, -2.3, 1.7, 4.5, 0.05, 1.0, -0.1],
];
export const CUT = T.pump - 0.05;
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
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.05, 100);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
