// The camera as a pure function of time, one key list per shot (no spline runs across a hard cut).
// Shots: B opener (tapes rip) | A mountain walk -> microscope | B macro burr -> tapes | C today | A the dog again.
import * as THREE from 'three';
import {T, CUTS} from './timeline';
import {XB, XC} from './macro';
type K = [number, number, number, number, number, number, number];
export const worldAt = (t: number): 'A' | 'B' | 'C' => { const C = CUTS(); return t < C.c1 ? 'B' : t < C.c2 ? 'A' : t < C.c3 ? 'B' : t < C.c4 ? 'C' : 'A'; };
const shots = (): {from: number; K: K[]}[] => { const C = CUTS(); return [
  {from: -1, K: [
    [-0.2, XB + 0.4, 0.95, 2.3, XB, 0.45, 0],
    [C.c1, XB - 0.15, 1.0, 1.95, XB, 0.5, 0]]},
  {from: C.c1, K: [
    [C.c1, -2.0, 1.45, 4.9, -2.4, 0.95, 0.1],
    [T.swiss + 0.6, -1.3, 1.4, 4.7, -1.8, 0.95, 0.1],
    [T.home + 0.3, -0.1, 0.95, 2.9, -0.3, 0.5, 0.3],
    [T.most + 0.3, 0.75, 1.0, 2.9, 0.5, 0.45, 0.2],
    [T.george + 0.5, 1.15, 0.95, 2.1, 0.95, 0.55, -0.15],
    [C.c2, 1.3, 0.85, 0.5, 1.15, 0.56, -0.35]]},
  {from: C.c2, K: [
    [C.c2, XB + 0.6, 1.7, 2.7, XB, 1.45, 0],
    [T.loop + 0.6, XB - 0.7, 1.6, 2.5, XB, 1.4, 0],
    [T.copied + 0.4, XB + 0.4, 1.4, 3.5, XB, 0.95, 0],
    [T.strips + 0.5, XB + 0.3, 1.05, 2.6, XB, 0.62, 0],
    [T.cotton + 0.3, XB - 0.45, 0.85, 2.3, XB, 0.45, 0],
    [T.nylon + 0.3, XB + 0.35, 0.8, 2.2, XB, 0.42, 0],
    [T.y1955 + 0.6, XB - 0.75, 0.75, 2.2, XB, 0.5, 0],
    [T.named + 0.3, XB + 0.9, 1.15, 2.6, XB, 0.45, 0],
    [C.c3, XB - 0.5, 1.15, 3.0, XB, 0.45, 0]]},
  {from: C.c3, K: [
    [C.c3, XC - 1.1, 0.95, 2.9, XC - 0.85, 0.3, 0.1],
    [T.now + 1.0, XC - 1.0, 0.95, 2.75, XC - 0.8, 0.3, 0.1],
    [T.jackets + 0.2, XC + 0.3, 1.25, 2.8, XC + 0.35, 1.05, -0.5],
    [T.space + 0.4, XC + 0.95, 1.45, 4.1, XC + 1.15, 1.2, 0.1],
    [C.c4, XC + 1.1, 1.4, 3.7, XC + 1.15, 1.2, 0.15]]},
  {from: C.c4, K: [
    [C.c4, 0.55, 0.75, 1.6, 0.25, 0.5, 0.45],
    [T.voEnd + 1.4, 0.5, 1.5, 4.6, 0.0, 0.9, 0.0]]},
]; };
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
export const camAt = (t: number) => { const S = shots(); let s = S[0]; for (const x of S) if (t >= x.from) s = x; return along(s.K, t); };
export const FOV = 38;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.02, 100);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
