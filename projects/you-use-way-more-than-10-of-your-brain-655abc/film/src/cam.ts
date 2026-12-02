// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
import * as THREE from 'three';
import {T} from './timeline';
// keys: [t, azimuth (0 = left side view, + toward the face), distance, height, target y]
const K: [number, number, number, number, number][] = [
  [0, 0.5, 7.4, 0.7, -0.15], [T.myth, 0.35, 7.6, 0.9, -0.15], [T.scan, 0.1, 7.2, 1.8, -0.2], [T.walk - 0.2, -0.05, 6.4, 0.9, -0.1],
  [T.read + 1.5, -0.3, 6.5, 0.8, -0.1], [T.jobs + 1, -0.6, 7.0, 1.2, -0.15], [T.sleep + 0.5, -0.95, 7.4, 1.4, -0.15],
  [T.ifNot + 0.6, -0.35, 6.2, 0.8, -0.05], [T.lots + 1, -0.05, 6.2, 0.7, -0.05], [T.talk2 + 0.5, 0.05, 6.8, 0.6, -0.1],
  [T.weight + 1, 0.45, 7.8, 0.6, -0.55], [T.end + 0.5, 0.8, 7.3, 0.7, -0.35], [T.voEnd + 1.5, 1.0, 7.0, 0.7, -0.3],
];
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) =>
  0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
export const camAt = (t: number) => {
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[Math.max(0, i - 1)], b = K[i], c = K[i + 1], d = K[Math.min(K.length - 1, i + 2)];
  const u = Math.min(1, Math.max(0, (t - b[0]) / (c[0] - b[0])));
  const v = [1, 2, 3, 4].map((j) => cr(a[j], b[j], c[j], d[j], u));
  const [az, r, h, ty] = v;
  return {pos: new THREE.Vector3(r * Math.sin(az), h, -r * Math.cos(az)), target: new THREE.Vector3(0, ty, 0)};
};
export const FOV = 35;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.1, 100);
// screen px of a world point at time t
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
// the brain turns gently on its own; overlays rotate their anchor points by the same angle
export const spinAt = (t: number) => 0.18 * Math.sin(t * 0.25);
export const brainPoint = (t: number, p: THREE.Vector3) => project(t, p.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), spinAt(t)));
