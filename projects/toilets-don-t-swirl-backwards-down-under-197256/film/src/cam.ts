// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// Shots: A hero toilet (hook), B globe (myth, storms, the day ring), C close on the rim (jets), D the pair, E hero again.
import * as THREE from 'three';
import {T} from './timeline';
import {G, X2} from './world';
type K = [number, number, number, number, number, number, number];
const shotA = (): K[] => [
  [-0.5, 0.0, 1.55, 1.75, 0.0, 0.36, -0.05],
  [T.people, 0.0, 1.25, 1.2, 0.0, 0.32, -0.04],
];
const shotB = (): K[] => [
  [T.people, G.x + 0.35, G.y + 0.25, 7.6, G.x, G.y, 0],
  [T.real, G.x + 0.05, G.y + 0.1, 7.2, G.x, G.y - 0.05, 0],
  [T.but, G.x - 0.05, G.y + 0.05, 7.4, G.x, G.y - 0.1, 0],
  [T.slow, G.x, G.y + 0.05, 7.8, G.x, G.y - 0.15, 0],
  [T.so, G.x, G.y + 0.05, 7.9, G.x, G.y - 0.15, 0],
];
const shotC = (): K[] => [
  [T.so, 0.0, 1.15, 0.85, 0.0, 0.3, -0.04],
  [T.shoot, 0.0, 1.0, 0.66, 0.0, 0.3, -0.04],
  [T.same, 0.02, 0.96, 0.6, 0.0, 0.3, -0.04],
];
const shotD = (): K[] => [
  [T.same, X2.x, 1.95, 2.45, X2.x, 0.33, -0.05],
  [T.end, X2.x, 1.85, 2.25, X2.x, 0.33, -0.05],
];
const shotE = (): K[] => [
  [T.end, 0.0, 1.45, 1.5, 0.0, 0.34, -0.05],
  [T.voEnd + 1.5, 0.0, 1.2, 1.12, 0.0, 0.32, -0.04],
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
export const shotOf = (t: number) => t < T.people ? 'A' : t < T.so ? 'B' : t < T.same ? 'C' : t < T.end ? 'D' : 'E';
const SHOTS: Record<string, () => K[]> = {A: shotA, B: shotB, C: shotC, D: shotD, E: shotE};
export const camAt = (t: number) => along(SHOTS[shotOf(t)](), t);
export const FOV = 40;
export const fovAt = (t: number) => (shotOf(t) === 'B' ? 34 : FOV);
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.02, 300);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.fov = fovAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
