// What the film shows at time t: which shot, and where the camera is. Film.tsx (labels) and Scene.tsx (3D) both read it,
// so an overlay tag always sits on the thing it names.
// Two worlds, cut between on line starts (motion-principles "Hard cuts are allowed"):
//   probe  : Voyager 1 in metres at the origin, its dish facing +Z (toward Earth, far away)
//   system : the solar system in AU, Sun at the origin, ecliptic = XZ plane
import * as THREE from 'three';
import {T, ramp} from './timeline';

export type Shot = 'probe' | 'system';
export type Rig = {shot: Shot; pos: THREE.Vector3; target: THREE.Vector3; fov: number; near: number; far: number; cutAt: number};

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const lg = (a: number, b: number, u: number) => Math.exp(Math.log(a) + (Math.log(b) - Math.log(a)) * u);
const ang = (r: number, deg: number, y = 0) => V(r * Math.cos((deg * Math.PI) / 180), y, -r * Math.sin((deg * Math.PI) / 180));

// Voyager 1's path, AU: Earth -> Jupiter (1979) -> Saturn (1980) -> up out of the planets' plane at ~35 degrees.
export const EARTH0 = ang(1, 0), JUP = ang(5.2, 62), SAT = ang(9.5, 98);
const OUT = (s: number) => ang(9.5 + s * Math.cos(0.61), 104, s * Math.sin(0.61)).add(V(0, 0, 0));
export const FAR_AU = 173;   // ~25.9 billion km (Dec 2026); one light-day = 173.1 AU
const pts = [EARTH0, ang(2.4, 28, 0), ang(3.9, 48), JUP, ang(7.2, 80), SAT, OUT(5), OUT(15), OUT(40), OUT(90), OUT(140), OUT(FAR_AU - 9.5)];
export const PATH = new THREE.CatmullRomCurve3(pts, false, 'centripetal');
// arc-length table so "distance from the Sun" can drive the head
const N = 2000;
const R: number[] = Array.from({length: N + 1}, (_, i) => PATH.getPointAt(i / N).length());
export const uAtDist = (d: number) => { for (let i = 0; i <= N; i++) if (R[i] >= d) return i / N; return 1; };
export const headAt = (u: number) => PATH.getPointAt(Math.min(1, Math.max(0, u)));
export const U_JUP = uAtDist(5.2), U_SAT = uAtDist(9.5) + 0.001;
export const HELIOPAUSE = 121.6;   // AU, crossed Aug 2012

// how far along the path the head is at time t (system shots only)
export const headU = (t: number) => {
  if (t < T.radio) {
    const a = ramp(t, T.cut1, T.jupiter + 0.15) * U_JUP;
    const b = ramp(t, T.jupiter + 0.15, T.saturn + 0.15) * (U_SAT - U_JUP);
    const c = (1 - U_SAT) * Math.pow(ramp(t, T.never - 0.2, T.billion + 0.25), 1.6);
    return a + b + c;
  }
  return 1;
};
export const sunDist = (t: number) => headAt(headU(t)).length();

export const rigAt = (t: number): Rig => {
  // ---- hook: Voyager close, the dish turned toward us (and Earth behind the camera) ----
  if (t < T.cut1) {
    const u = t / T.cut1;
    const a = 0.7 + 0.4 * u, r = lg(10.0, 12.0, u);
    const pos = V(Math.sin(a) * r, 2.2 - 1.2 * u, Math.cos(a) * r);
    return {shot: 'probe', pos, target: V(-0.2, 0.0, 0.4), fov: 38, near: 0.05, far: 4000, cutAt: 0};
  }
  // ---- the journey: follow the head past Jupiter and Saturn, then pull back as it climbs away ----
  if (t < T.radio) {
    const u = headU(t), h = headAt(u);
    const k = ramp(t, T.never - 0.3, T.billion + 0.6);
    const d = lg(5.5, 330, Math.pow(k, 0.9));
    const look = h.clone().lerp(h.clone().multiplyScalar(0.45), 0.6 * k);
    const az = 1.25 + 0.7 * ramp(t, T.cut1, T.radio);
    const el = 0.62 + 0.25 * k;
    const pos = look.clone().add(V(Math.cos(az) * Math.cos(el), Math.sin(el), -Math.sin(az) * Math.cos(el)).multiplyScalar(d));
    return {shot: 'system', pos, target: look, fov: 40, near: d * 0.01, far: d * 60, cutAt: T.cut1};
  }
  // ---- radio: behind the dish, looking toward Earth; the faint feed glows ----
  if (t < T.cut3) {
    const u = ramp(t, T.radio, T.cut3);
    const a = 2.55 - 0.3 * u, r = lg(8.5, 7.0, u);
    const pos = V(Math.sin(a) * r, 2.4 - 0.6 * u, Math.cos(a) * r);
    return {shot: 'probe', pos, target: V(0, 0.2, 1.2), fov: 38, near: 0.05, far: 4000, cutAt: T.radio};
  }
  // ---- the signal: wide, Voyager at one end, the Sun and Earth at the other ----
  if (t < T.cut4) {
    const u = ramp(t, T.cut3, T.cut4);
    const far = headAt(1);
    const mid = far.clone().multiplyScalar(0.5);
    const side = new THREE.Vector3().crossVectors(far.clone().normalize(), V(0, 1, 0)).normalize();
    side.applyAxisAngle(V(0, 1, 0), -0.18 + 0.4 * u);
    const pos = mid.clone().add(side.multiplyScalar(-540 + 50 * u)).add(V(0, 70 - 20 * u, 0)).add(far.clone().normalize().multiplyScalar(-30 * u));
    return {shot: 'system', pos, target: mid.clone().add(V(0, -4, 0)), fov: 42, near: 1, far: 5000, cutAt: T.cut3};
  }
  // ---- the golden record, then the whole probe drifting away into the stars ----
  const u = ramp(t, T.cut4, T.incase);
  const w = ramp(t, T.incase - 0.2, T.total);
  const a = 1.95 - 0.35 * u + 0.9 * w;
  const r = lg(3.0, 2.3, u) * lg(1, 9, w);
  const tgt = V(1.05, 0.0, 0).lerp(V(0, 0.3, 0), w);
  const pos = tgt.clone().add(V(Math.sin(a) * r, 0.25 + 0.15 * u + 1.2 * w, Math.cos(a) * r));
  return {shot: 'probe', pos, target: tgt, fov: 36, near: 0.02, far: 4000, cutAt: T.cut4};
};

const cam = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 1000);
export const camFor = (r: Rig) => {
  cam.fov = r.fov; cam.near = r.near; cam.far = r.far; cam.position.copy(r.pos); cam.lookAt(r.target);
  cam.updateProjectionMatrix(); cam.updateMatrixWorld(); return cam;
};
// world point -> frame pixels (and whether it's in front of the camera)
export const project = (r: Rig, p: THREE.Vector3) => {
  const c = camFor(r); const v = p.clone().project(c);
  return {x: (v.x * 0.5 + 0.5) * 1080, y: (-v.y * 0.5 + 0.5) * 1920, front: v.z < 1};
};
