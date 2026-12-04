// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// Shots: A close on Everest above the sea, B the cutaway (pull back and down), C the globe, D the podium.
import * as THREE from 'three';
import {T} from './timeline';
import {G, X2, EV} from './world';
type K = [number, number, number, number, number, number, number];
const shotA = (): K[] => [
  [-0.6, EV.x - 0.05, 1.2, 3.9, EV.x - 0.12, 0.98, 0],
  [T.its, EV.x - 0.1, 1.15, 4.6, EV.x - 0.12, 1.02, 0],
  [T.sea, EV.x - 0.1, 1.2, 5.9, EV.x - 0.1, 1.15, 0],
  [T.but, EV.x - 0.05, 1.15, 6.2, EV.x - 0.05, 1.1, 0],
];
const shotB = (): K[] => [
  [T.but, EV.x - 0.05, 1.15, 6.2, EV.x - 0.05, 1.1, 0],
  [T.hawaii + 0.2, 0.1, 0.95, 9.6, 0.12, 0.8, 0],
  [T.deep, 0.15, 0.9, 9.9, 0.15, 0.77, 0],
  [T.bottom, 0.17, 0.9, 10.1, 0.17, 0.77, 0],
  [T.taller, 0.2, 0.92, 9.9, 0.2, 0.78, 0],
  [T.far, 0.22, 0.95, 9.7, 0.22, 0.8, 0],
];
const shotC = (): K[] => [
  [T.far, G.x + 0.55, G.y + 0.35, 5.6, G.x + 0.45, G.y + 0.15, 0],
  [T.notEv, G.x + 0.4, G.y + 0.25, 6.6, G.x + 0.3, G.y + 0.1, 0],
  [T.bulges, G.x, G.y + 0.15, 8.6, G.x, G.y - 0.05, 0],
  [T.chimbo + 0.3, G.x - 0.1, G.y + 0.1, 8.0, G.x - 0.1, G.y - 0.05, 0],
  [T.pokes + 0.2, G.x - 0.55, G.y + 0.05, 5.8, G.x - 0.55, G.y - 0.02, 0],
  [T.highest, G.x - 0.58, G.y + 0.05, 5.5, G.x - 0.58, G.y - 0.02, 0],
];
const shotD = (): K[] => [
  [T.highest, X2.x, 1.05, 5.1, X2.x, 0.42, 0],
  [T.voEnd + 1.5, X2.x, 0.9, 4.6, X2.x, 0.4, 0],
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
export const shotOf = (t: number) => t < T.but - 0.05 ? 'A' : t < T.far - 0.05 ? 'B' : t < T.highest - 0.05 ? 'C' : 'D';
const SHOTS: Record<string, () => K[]> = {A: shotA, B: shotB, C: shotC, D: shotD};
export const camAt = (t: number) => along(SHOTS[shotOf(t)](), t);
export const FOV = 40;
export const fovAt = (t: number) => (shotOf(t) === 'C' ? 34 : FOV);
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.02, 300);
export const rightAt = (t: number) => { const {pos, target} = camAt(t); return target.clone().sub(pos).cross(new THREE.Vector3(0, 1, 0)).normalize(); };
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.fov = fovAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
