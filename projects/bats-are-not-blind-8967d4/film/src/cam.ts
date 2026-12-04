// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// Shots: A cave (hook, colony pull-back), B close on the fruit bat (eyes, fig, flight), C void (echo), D dusk, E cave end.
import * as THREE from 'three';
import {T, ramp} from './timeline';
import {MX, DX, duskAt, DUSK_V, fruitAt, headPoint, EYE_L} from './world';
// close on the fruit bat's eye: from in front, a little below and to its side; k pushes in
const closeK = (k: number): [number, number, number, number, number, number] => {
  const e = headPoint(fruitAt(T.big), EYE_L), c = e.clone().add(new THREE.Vector3(-0.2 + 0.05 * k, -0.08, 0.5 - k));
  return [c.x, c.y, c.z, e.x + 0.05, e.y - 0.02, e.z];
};
type K = [number, number, number, number, number, number, number];
const shotA = (): K[] => [
  [-0.5, 0.45, 1.25, 2.1, 0.0, 1.5, 0.0],
  [T.see + 0.2, 0.32, 1.25, 1.6, 0.0, 1.48, 0.0],
  [T.there + 0.15, 0.3, 1.3, 1.75, 0.0, 1.5, 0.0],
  [T.every - 0.1, 0.4, 2.3, 7.8, 0.0, 2.05, -4.0],
  [T.big, -1.1, 2.45, 7.0, 0.0, 2.15, -4.5],
];
const shotB = (): K[] => [
  [T.big, ...closeK(0.0)],
  [T.find, ...closeK(0.06)],
  [T.find + 0.8, 0.0, 1.42, 3.0, 0.38, 1.3, 0.3],
  [T.smell + 0.2, -0.05, 1.45, 3.2, 0.38, 1.28, 0.3],
  [T.small, 0.0, 1.4, 3.3, 0.45, 1.2, 0.3],
];
const shotC = (): K[] => [
  [T.small, MX.x + 0.25, MX.y + 2.6, MX.z + 5.6, MX.x + 0.55, MX.y, MX.z],
  [T.echo, MX.x + 0.35, MX.y + 2.5, MX.z + 5.3, MX.x + 0.6, MX.y + 0.05, MX.z],
  [T.echo + 0.7, MX.x + 0.45, MX.y + 2.4, MX.z + 5.0, MX.x + 0.65, MX.y + 0.05, MX.z],
  [T.but, MX.x + 0.85, MX.y + 2.0, MX.z + 4.4, MX.x + 1.0, MX.y + 0.1, MX.z],
];
const shotE = (): K[] => [
  [T.end, 0.4, 1.25, 1.9, 0.0, 1.48, 0.0],
  [T.voEnd + 1.5, 0.22, 1.28, 1.25, 0.0, 1.42, 0.0],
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
// dusk: beside the bat, a little behind; from "the way" the camera brakes and the bat flies on into the glow
const shotD = (t: number) => {
  const tb = Math.min(t, T.way - 0.3), b = duskAt(tb).pos;
  const D = 1.0, tau = Math.max(0, Math.min(t - (T.way - 0.3), D));
  const z = b.z - DUSK_V * tau * (1 - tau / (2 * D));
  const swing = ramp(t, T.but, T.eyes + 0.2);
  const pos = new THREE.Vector3(DX.x + 3.6 - 0.8 * swing, 3.4 - 0.25 * swing, z + 3.6 - 0.5 * swing);
  const target = new THREE.Vector3(DX.x + 0.05, 2.75, z - 0.6 * (1 - swing) - 0.2 * swing);
  const late = ramp(t, T.way - 0.3, T.way + 1.0);
  target.lerp(duskAt(t).pos, late * 0.8);
  return {pos, target};
};
export const camAt = (t: number) => t < T.big ? along(shotA(), t) : t < T.small ? along(shotB(), t) : t < T.but ? along(shotC(), t) : t < T.end ? shotD(t) : along(shotE(), t);
export const FOV = 46;
export const fovAt = (t: number) => (t >= T.but && t < T.end ? 40 : FOV);
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.02, 300);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.fov = fovAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
