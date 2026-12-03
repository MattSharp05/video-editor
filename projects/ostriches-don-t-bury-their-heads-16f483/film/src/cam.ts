// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// Three shots: A at the nest (l01-l05), C far and low (l06-l07), B the run (tracking, then it stops and the bird leaves).
import * as THREE from 'three';
import {T, ramp} from './timeline';
import {distAt, speedAt, HOME} from './world';
type K = [number, number, number, number, number, number, number];
const shotA = (): K[] => [
  [-0.5, 3.0, 0.75, 3.3, 0.0, 0.75, -0.55],
  [T.breathe - 0.2, 2.6, 0.8, 3.0, 0.0, 0.5, -0.4],
  [T.breatheEnd + 0.3, 2.9, 1.25, 3.3, 0.0, 0.95, -0.45],
  [T.nest + 0.1, 3.4, 3.1, 4.1, 0.0, 0.8, -0.5],
  [T.dig + 0.6, 3.6, 2.0, 3.7, 0.0, 0.95, -0.6],
  [T.eggs + 0.6, 1.6, 2.1, 2.0, 0.0, 0.0, -0.1],
  [T.dips + 0.5, 2.1, 1.3, 2.0, 0.0, 0.35, -0.35],
  [T.turns + 0.4, 1.75, 0.8, 0.95, 0.2, 0.05, 0.0],
  [T.far, 1.65, 0.78, 0.9, 0.2, 0.05, 0.0],
];
const shotC = (): K[] => [
  [T.far, 1.6, 0.13, 10.5, 0.0, 0.45, -1.0],
  [T.runs, 0.8, 0.18, 8.2, 0.0, 0.6, -1.0],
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
// the run: beside the bird, a little ahead; from "Head up" the camera brakes to a stop and turns to watch it go
const shotB = (t: number) => {
  const z0 = HOME.z;
  const tb = Math.min(t, T.headUp), x = distAt(tb);
  const D = 0.9, tau = Math.max(0, Math.min(t - T.headUp, D)), v = speedAt(T.headUp);
  const camX = x + v * tau * (1 - tau / (2 * D));
  const k = ramp(t, T.headUp, T.headUp + 1.2);
  const lead = ramp(t, T.runs, T.runs + 0.8);
  const pos = new THREE.Vector3(camX - 0.3 - 2.4 * k, 1.3 + 0.2 * k, z0 + 6.8 - 5.6 * k);
  const target = new THREE.Vector3(camX - 0.1 + 0.3 * lead + 22 * k, 0.75 - 0.1 * k, z0 - 0.1 * k);
  return {pos, target};
};
export const camAt = (t: number) => t < T.far ? along(shotA(), t) : t < T.runs ? along(shotC(), t) : shotB(t);
export const FOV = 46;
export const fovAt = (t: number) => (t >= T.far && t < T.runs ? 30 : FOV);
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.02, 200);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.fov = fovAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
