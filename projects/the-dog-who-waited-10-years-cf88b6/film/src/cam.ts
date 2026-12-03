// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// Two shots: before and after the hard cut at "Then, in 1925" (no spline runs across the cut).
import * as THREE from 'three';
import {T} from './timeline';
type K = [number, number, number, number, number, number, number];
export const CUT = () => T.then - 0.08;
const shotA = (): K[] => [
  [-0.5, 2.9, 1.3, 3.3, 1.5, 0.5, 0.6],
  [T.ten + 0.3, 2.25, 1.2, 2.3, 0.45, 0.55, -0.5],
  [T.name + 0.4, 2.05, 1.1, 3.0, 0.15, 0.95, -0.7],
  [T.morning + 0.2, 1.4, 1.25, 3.4, -0.1, 1.25, -1.0],
  [T.train + 0.8, 0.9, 1.3, 3.5, -0.2, 1.35, -1.1],
  [T.evening + 0.4, 2.1, 1.05, 3.1, 0.25, 0.85, -0.7],
  [T.walkHome, 2.3, 1.0, 3.2, 0.8, 0.75, -0.3],
  [CUT(), 2.6, 1.0, 3.4, 1.4, 0.7, 0.0],
];
const shotB = (): K[] => [
  [CUT(), 1.75, 0.7, 1.95, 0.35, 0.62, -0.6],
  [T.never + 0.8, 1.3, 0.62, 1.4, 0.45, 0.55, -0.5],
  [T.but + 0.7, 2.1, 1.5, 2.6, 0.45, 0.6, -0.55],
  [T.rain + 0.2, 2.6, 1.7, 1.6, 0.5, 0.55, -0.5],
  [T.snow + 0.2, 2.5, 1.9, 0.1, 0.5, 0.5, -0.5],
  [T.summer + 0.3, 1.4, 1.8, 2.6, 0.5, 0.5, -0.5],
  [T.people + 0.2, 3.0, 1.9, 3.4, 0.2, 0.9, -0.8],
  [T.where + 0.4, 1.45, 1.05, 1.25, 0.55, 0.75, -0.45],
  [T.today + 1.0, 2.0, 5.2, 3.0, 0.5, 0.2, -0.45],
  [T.famous + 1.2, 0.8, 5.6, 3.2, 0.55, 0.1, -0.45],
  [T.still + 0.6, 1.55, 1.45, 1.45, 0.5, 0.6, -0.5],
  [T.voEnd + 1.7, 2.3, 1.95, 3.0, 0.4, 0.75, -0.6],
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
export const camAt = (t: number) => along(t < CUT() ? shotA() : shotB(), t);
export const FOV = 38;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.02, 100);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
