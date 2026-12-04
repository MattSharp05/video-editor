// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// Shots: A the myth and the reveal (l01-l02), B the cliff top (l03-l05, cut on "But the crew"), C the tundra
// (l06-l08, cut on "Real"), D back to the film set (l09, cut on "The jump was").
import * as THREE from 'three';
import {T} from './timeline';
type K = [number, number, number, number, number, number, number];
const shotA = (): K[] => [
  [-0.3, 1.65, 0.72, 1.05, 0.2, 0.92, -0.05],
  [T.faked - 0.1, 1.85, 0.75, 1.25, 0.3, 0.86, 0.05],
  [T.faked + 1.2, 3.1, 1.75, 3.9, 0.55, 0.72, 0.55],
  [T.movie, 2.75, 1.55, 3.2, 0.6, 0.85, 0.5],
  [T.leaping + 0.2, 2.5, 1.2, 1.15, 0.45, 0.65, 0.15],
  [T.shipped, 2.2, 1.05, 0.8, 0.4, 0.6, 0.0],
];
const shotB = (): K[] => [
  [T.shipped, 0.25, 2.05, 1.55, -0.95, 1.0, -0.25],
  [T.turn - 0.2, 0.1, 2.0, 1.35, -0.75, 0.98, -0.1],
  [T.few, -0.15, 1.9, 1.0, -0.45, 0.95, 0.0],
  [T.pushed + 0.2, 0.3, 2.35, 1.45, -0.15, 0.85, 0.0],
  [T.pushed + 1.0, 1.2, 2.0, 1.05, 0.0, 0.8, 0.0],
  [T.river, 1.95, 1.35, 0.85, 0.3, 0.5, 0.0],
  [T.real, 2.1, 1.25, 0.8, 0.35, 0.42, 0.0],
];
const shotC = (): K[] => [
  [T.real, 0.85, 0.5, 1.25, 0.0, 0.14, 0.12],
  [T.every - 0.1, 0.7, 0.55, 1.1, 0.0, 0.14, 0.12],
  [T.boom + 0.2, 0.0, 3.0, 3.3, 0.0, 0.0, 0.1],
  [T.crowded, 0.0, 3.2, 3.5, 0.0, 0.0, 0.0],
  [T.notJump + 0.3, 0.0, 4.3, 4.3, 0.0, -0.1, 0.3],
  [T.staged, 0.0, 4.5, 4.5, 0.0, -0.1, 0.3],
];
const shotD = (): K[] => [
  [T.staged, 3.6, 2.0, 4.2, 0.2, 0.75, 0.3],
  [T.voEnd + 1.4, 2.9, 1.65, 3.4, 0.35, 0.8, 0.4],
];
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) =>
  0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
const along = (K: K[], t: number) => {
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[Math.max(0, i - 1)], b = K[i], c = K[i + 1], d = K[Math.min(K.length - 1, i + 2)];
  const x = Math.min(1, Math.max(0, (t - b[0]) / (c[0] - b[0])));
  const u = x * x * (3 - 2 * x) * 0.5 + x * 0.5;
  const v = [1, 2, 3, 4, 5, 6].map((j) => cr(a[j], b[j], c[j], d[j], u));
  return {pos: new THREE.Vector3(v[0], v[1], v[2]), target: new THREE.Vector3(v[3], v[4], v[5])};
};
export const camAt = (t: number) => t < T.shipped ? along(shotA(), t) : t < T.real ? along(shotB(), t) : t < T.staged ? along(shotC(), t) : along(shotD(), t);
export const FOV = 46;
export const fovAt = (_t: number) => FOV;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.02, 200);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.fov = fovAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
