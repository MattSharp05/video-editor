// The camera as a pure function of time (shared by the 3D scene and the HTML overlays that project points).
// One rig per shot (kit shots()); no spline runs across a CUT.
import * as THREE from 'three';
import {shots, type CamPose} from './kit/motion/camera';
import {T, shipX} from './timeline';
import {FPS} from './lib';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const f = (s: number) => s * FPS;
export const WRECK = V(0, -66.5, 0);    // the wreck on the seabed (underwater world under the same origin)
export const FLOE = V(900, 0, 300);     // Patience Camp
export const BOATP = V(-900, 0, 700);   // the James Caird's sea
const W = WRECK;
// stern of the wreck at x = -22 (+ wreck offset); its name faces -x
const sternCam = (t: number): CamPose => {
  const k = Math.min(1, t / T.sail);
  return {pos: V(W.x - 34 + 3 * k, W.y + 3.6, W.z + 7 - 4 * k), look: V(W.x - 21, W.y - 0.6, W.z), mm: 31 + 3 * k, roll: 0};
};
const rel = (t: number, p: THREE.Vector3) => p.clone().add(V(shipX(t), 0, 0));
const sail = shots([{at: f(T.sail), keys: [
  {at: f(T.sail), pos: V(-36, 3.2, 3.5), look: V(-22, 2.0, 0), mm: 38},
  {at: f(T.antarctica), pos: V(-42, 12, 34), look: V(-2, 8, 0), mm: 30},
  {at: f(T.thick + 0.3), pos: V(-34, 30, 52), look: V(2, 3, 0), mm: 28},
  {at: f(T.trapped + 0.4), pos: V(-14, 120, 70), look: V(4, 0, 2), mm: 26},
  {at: f(T.squeezed + 0.3), pos: V(-46, 40, 42), look: V(-2, 4, 0), mm: 28},
  {at: f(T.cracked + 0.2), pos: V(-50, 22, 30), look: V(-2, 6, 0), mm: 30},
  {at: f(T.men), pos: V(-50, 14, 26), look: V(2, -4, 0), mm: 30},
]}]);
const F = FLOE, Bp = BOATP;
const later = shots([
  {at: f(T.men), keys: [
    {at: f(T.men), pos: V(F.x - 15, 4.5, F.z + 15), look: V(F.x, 1, F.z), mm: 30},
    {at: f(T.months), pos: V(F.x - 60, 60, F.z + 70), look: V(F.x, 0, F.z), mm: 28},
    {at: f(T.boat), pos: V(F.x - 160, 230, F.z + 170), look: V(F.x, 0, F.z), mm: 26},
  ]},
  {at: f(T.boat), keys: [
    {at: f(T.boat), pos: V(Bp.x + 17, 1.6, Bp.z + 13), look: V(Bp.x - 2, 5.5, Bp.z), mm: 26},
    {at: f(T.help + 0.7), pos: V(Bp.x + 14, 3.5, Bp.z + 14), look: V(Bp.x - 4, 8, Bp.z), mm: 24},
  ]},
  {at: f(T.home), keys: [
    {at: f(T.home), pos: V(F.x - 10, 8, F.z + 18), look: V(F.x + 1, 0.5, F.z), mm: 28},
    {at: f(T.lost), pos: V(F.x + 6, 9, F.z + 19), look: V(F.x + 1, 0.5, F.z), mm: 28},
  ]},
  {at: f(T.lost), keys: [
    {at: f(T.lost), pos: V(0, -6, 10), look: V(0, 2, -2), mm: 22},
    {at: f(T.robot), pos: V(0, -18, 10), look: V(0, -8, -4), mm: 24},
    {at: f(T.three), pos: V(-2, W.y + 36, 24), look: V(6, W.y + 22, 0), mm: 26},
    {at: f(T.down + 0.5), pos: V(27, W.y + 3, 13), look: V(14, W.y + 0.6, 0), mm: 28},
    {at: f(T.shape + 0.9), pos: V(1, W.y + 3, 14), look: V(-8, W.y + 0.8, 0), mm: 28},
    {at: f(T.name), pos: V(-31, W.y + 4, 8), look: V(-21, W.y + 0.4, 0), mm: 31},
    {at: f(T.voEnd + 1.3), pos: V(-32, W.y + 3.8, 5), look: V(-21, W.y + 0.3, 0), mm: 33},
  ]},
]);
export const SUB_PATH = (t: number) => {
  const W = WRECK;
  const keys: [number, THREE.Vector3][] = [
    [T.robot - 0.4, V(2, -11, 1)], [T.three, V(8, W.y + 26, 3)], [T.down + 0.5, V(18, W.y + 6, 8)],
    [T.shape + 0.9, V(-2, W.y + 3.9, 9)], [T.name, V(-25, W.y + 8.5, 9)], [T.voEnd + 1.3, V(-26, W.y + 8.3, 9.5)],
  ];
  let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
  const [ta, a] = keys[i], [tb, b] = keys[i + 1];
  const x = Math.min(1, Math.max(0, (t - ta) / (tb - ta))); const e = x * x * (3 - 2 * x);
  return a.clone().lerp(b, e);
};
const lerpV = (a: THREE.Vector3, b: THREE.Vector3, k: number) => a.clone().lerp(b, k);
const ramp = (t: number, a: number, b: number) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
export const camAt = (t: number): CamPose => {
  if (t >= T.lost && t < T.down + 0.5) {
    const p = later(f(t)), k = ramp(t, T.robot - 0.5, T.robot + 0.3) * (1 - ramp(t, T.three + 0.2, T.down + 0.5));
    if (k > 0) { const s = SUB_PATH(t); return {...p, pos: lerpV(p.pos, s.clone().add(V(-4, 3.5, 9)), k), look: lerpV(p.look, s.clone().add(V(0, -2.5, 0)), k)}; }
    return p;
  }
  if (t < T.sail) return sternCam(t);
  if (t < T.men) { const p = sail(f(t)); return {...p, pos: rel(t, p.pos), look: rel(t, p.look)}; }
  return later(f(t));
};
export const shotOf = (t: number) => t < T.sail ? 'wreck' : t < T.men ? 'sail' : t < T.boat ? 'floe' : t < T.home ? 'boat' : t < T.lost ? 'floe' : 'deep';
const cam = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 4000);
export const setCam = (c: THREE.PerspectiveCamera, p: CamPose) => {
  c.filmGauge = 36; c.setFocalLength(p.mm); c.position.copy(p.pos); c.up.set(0, 1, 0); c.lookAt(p.look); c.updateMatrixWorld(); c.updateProjectionMatrix();
};
export const project = (t: number, p: THREE.Vector3) => {
  setCam(cam, camAt(t)); const q = p.clone().project(cam);
  return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
