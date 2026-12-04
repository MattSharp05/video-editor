// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// Shots: A the stage (hook, l02), R the rulers (l03), A2 the stage again (l04-l05, pulling wide for the lineup),
// K the cartoon card (l06), E the stage for the close (l07).
import * as THREE from 'three';
import {T} from './timeline';
import {R, C} from './world';
import {RULER_0} from './props';
type K = [number, number, number, number, number, number, number];
const shotA = (): K[] => [
  [-0.5, 0.12, 1.6, 2.8, 0.12, 1.55, 0],
  [T.made, 0.15, 1.35, 3.0, 0.12, 1.25, 0],
  [T.after + 0.3, 0.3, 1.25, 3.3, 0.18, 1.2, 0],
  [T.measured + 0.6, 0.42, 1.65, 2.4, 0.22, 1.6, 0],
  [T.but + 0.5, 0.5, 1.7, 2.2, 0.22, 1.65, 0],
];
const rx = R.x;
const shotR = (): K[] => [
  [T.but - 0.5, rx - 0.25, RULER_0 + 0.9, 2.9, rx, RULER_0 + 0.85, 0],
  [T.inch, rx - 0.15, RULER_0 + 1.5, 2.8, rx, RULER_0 + 1.5, 0],
  [T.longer + 0.3, rx + 0.05, RULER_0 + 2.85, 2.7, rx, RULER_0 + 3.1, 0],
  [T.inEng + 0.5, rx + 0.12, RULER_0 + 2.95, 2.6, rx, RULER_0 + 3.2, 0],
];
const shotA2 = (): K[] => [
  [T.inEng - 0.3, 0.55, 1.68, 2.5, 0.25, 1.62, 0],
  [T.metre, 0.45, 1.65, 2.4, 0.22, 1.62, 0],
  [T.tall, 0.35, 1.5, 3.1, 0.2, 1.42, 0],
  [T.most + 0.4, 0.2, 1.55, 6.0, 0.17, 1.05, 0],
  [T.so + 0.5, 0.2, 1.6, 5.6, 0.17, 1.15, 0],
];
const shotK = (): K[] => [
  [T.so - 0.5, C.x - 0.1, 1.05, 4.4, C.x, 1.0, 0],
  [T.british, C.x + 0.05, 1.05, 3.9, C.x + 0.02, 1.0, 0],
  [T.myth + 0.5, C.x + 0.25, 1.1, 2.6, C.x + 0.22, 1.08, 0],
];
const shotE = (): K[] => [
  [T.myth - 0.5, 0.3, 1.4, 3.6, 0.18, 1.36, 0],
  [T.voEnd + 1.5, 0.22, 1.45, 3.1, 0.18, 1.42, 0],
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
export const shotOf = (t: number) => t < T.but - 0.05 ? 'A' : t < T.inEng - 0.05 ? 'R' : t < T.so - 0.05 ? 'A2' : t < T.myth - 0.05 ? 'K' : 'E';
const SHOTS: Record<string, () => K[]> = {A: shotA, R: shotR, A2: shotA2, K: shotK, E: shotE};
export const camAt = (t: number) => along(SHOTS[shotOf(t)](), t);
export const FOV = 40;
export const fovAt = (_t: number) => FOV;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.02, 300);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.fov = fovAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
