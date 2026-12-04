// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
import * as THREE from 'three';
import {T} from './timeline';
import {CUT1, CUT2, SEE} from './geo';
type K7 = [number, number, number, number, number, number, number];
// keys: [t, pos xyz, target xyz]
const keys = (): K7[][] => {
  const A: K7[] = [
    [0, 4.4, 15.3, 4.4, 0.1, 13.8, -0.45],
    [T.trick + 0.3, 5.0, 13.6, 8.4, 0.0, 12.4, -0.3],
    [T.car + 0.3, 3.4, 4.8, 9.5, -0.4, 3.6, 0],
    [T.cables + 0.5, 3.0, 9.0, 8.0, -0.3, 8.6, 0],
    [T.wheel + 0.5, 2.6, 15.0, 6.8, 0.0, 13.8, -0.2],
    [T.other + 0.5, 3.2, 13.6, 6.8, 0.6, 12.0, 0],
    [T.cw + 0.5, 3.6, 10.0, 7.6, 0.6, 8.8, 0],
    [T.weighs + 0.6, 4.2, 7.4, 11.8, 0.2, 6.4, 0],
    [T.half + 0.8, 3.2, 7.8, 10.6, 0.3, 6.9, 0],
    [CUT1() + 0.3, 2.8, 8.0, 10.2, 0.35, 7.1, 0],
  ];
  const s = (x: number, y: number, z: number, tx: number, ty: number, tz: number) => [SEE.x + x, SEE.y + y, SEE.z + z, SEE.x + tx, SEE.y + ty, SEE.z + tz];
  const B: K7[] = [
    [CUT1(), ...s(1.4, 2.4, 13.2, 0, 1.1, 0)] as K7,
    [T.friend, ...s(0.4, 2.2, 12.6, 0, 1.1, 0)] as K7,
    [CUT2() + 0.3, ...s(-0.6, 2.1, 12.2, 0, 1.1, 0)] as K7,
  ];
  const C: K7[] = [
    [CUT2(), 3.8, 4.0, 7.0, -0.4, 1.1, 0],
    [T.now - 0.1, 3.2, 3.8, 6.6, -0.4, 1.1, 0],
    [T.now + 0.9, 7.0, 8.6, 21, 0.2, 7.0, 0],
    [T.motor - 0.2, 6.6, 8.6, 20, 0.2, 7.0, 0],
    [T.diff, 4.2, 15.4, 4.8, 0.1, 13.9, -0.4],
    [T.without - 0.1, 3.6, 15.2, 4.6, 0.1, 13.8, -0.4],
    [T.without + 0.9, 7.2, 9.0, 21.5, 0.2, 7.2, 0],
    [T.voEnd + 1.6, 6.4, 9.0, 20, 0.2, 7.2, 0],
  ];
  return [A, B, C];
};
let KS: K7[][] | null = null;
const cr = (p0: number, p1: number, p2: number, p3: number, u: number) =>
  0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
export const camAt = (t: number) => {
  KS = KS ?? keys();
  const K = t < CUT1() ? KS[0] : t < CUT2() ? KS[1] : KS[2];
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[Math.max(0, i - 1)], b = K[i], c = K[i + 1], d = K[Math.min(K.length - 1, i + 2)];
  const x = Math.min(1, Math.max(0, (t - b[0]) / (c[0] - b[0])));
  const u = x * x * (3 - 2 * x) * 0.5 + x * 0.5;
  const v = [1, 2, 3, 4, 5, 6].map((j) => cr(a[j], b[j], c[j], d[j], u));
  return {pos: new THREE.Vector3(v[0], v[1], v[2]), target: new THREE.Vector3(v[3], v[4], v[5])};
};
export const FOV = 38;
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.05, 200);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
