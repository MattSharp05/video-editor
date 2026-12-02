// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
import * as THREE from 'three';
import {T} from './timeline';
// Arm along x (cut end at +x, facing the camera), top surface +y. Vein under the top at y=VEIN_Y, z=0.
export const ARM = {x0: -3.6, x1: 3.6, rz: 0.95, ry: 0.78};
export const VEIN = {y: 0.56, r: 0.12};
// keys: [t, pos xyz, target xyz]
const K: [number, number, number, number, number, number, number][] = [
  [0, 5.6, 5.6, 2.6, 0.5, 0.0, 0],
  [T.never - 0.1, 5.6, 4.6, 2.5, 1.1, 0.2, 0],
  [T.never + 1.0, 6.0, 1.25, 1.35, 3.4, 0.45, 0],
  [T.myth + 0.6, 5.3, 2.2, 2.3, 2.0, 0.85, 0],
  [T.air + 0.5, 4.9, 1.95, 2.0, 2.2, 0.95, 0],
  [T.nope + 0.5, 5.0, 1.0, 0.75, 3.6, 0.56, 0],
  [T.whole - 0.1, 4.0, 0.58, 0.06, 3.0, 0.56, 0],
  [T.whole + 0.6, 3.35, 0.565, 0.01, 1.0, 0.56, 0],
  [T.full + 1.0, 3.05, 0.56, -0.01, 0.8, 0.555, 0.01],
  [T.back + 1.5, 2.75, 0.565, 0.015, 0.4, 0.56, -0.01],
  [T.darker + 0.3, 2.5, 0.56, -0.005, 0.2, 0.56, 0],
  [T.why + 0.5, 2.9, 0.56, 0.0, 0.5, 0.56, 0],
  [T.light + 0.1, 4.6, 1.3, 0.9, 3.4, 0.6, 0],
  [T.red + 0.4, 5.15, 0.8, 0.3, 3.6, 0.53, 0],
  [T.blue + 0.4, 5.0, 0.85, -0.2, 3.6, 0.56, 0],
  [T.above + 0.6, 5.7, 2.1, 1.2, 3.0, 0.62, 0],
  [T.eye + 0.4, 5.8, 2.3, 0.9, 2.8, 0.6, 0],
  [T.every + 0.8, 5.0, 4.6, 2.0, 1.2, 0.2, 0],
  [T.voEnd + 1.5, 5.3, 4.9, 2.3, 1.0, 0.15, 0],
];
// monotone-ish Catmull-Rom on each channel (non-uniform keys handled per segment)
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) =>
  0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
export const camAt = (t: number) => {
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[Math.max(0, i - 1)], b = K[i], c = K[i + 1], d = K[Math.min(K.length - 1, i + 2)];
  const x = Math.min(1, Math.max(0, (t - b[0]) / (c[0] - b[0])));
  const u = x * x * (3 - 2 * x) * 0.5 + x * 0.5; // ease a little into and out of each key
  const v = [1, 2, 3, 4, 5, 6].map((j) => cr(a[j], b[j], c[j], d[j], u));
  return {pos: new THREE.Vector3(v[0], v[1], v[2]), target: new THREE.Vector3(v[3], v[4], v[5])};
};
export const FOV = 38;
export const inside = (t: number) => camAt(t).pos.x < ARM.x1 - 0.02;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.003, 100);
// screen px of a world point at time t
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
