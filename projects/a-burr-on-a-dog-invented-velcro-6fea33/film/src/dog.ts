// The dog figurine (an Akita, cream, curled tail): capsules between two endpoints, one set per pose (sit, stand),
// blended by `k` (0 sit .. 1 stand). Units: metres, dog faces +z, origin on the floor under the chest.
import * as THREE from 'three';
type V3 = [number, number, number];
export type Seg = {id: string; a: V3; b: V3; r: number; kind?: 'sphere' | 'dark'};
const mirror = (s: Seg[]) => s.flatMap((p) => p.id.endsWith('_') ? [
  {...p, id: p.id + 'L', a: [p.a[0], p.a[1], p.a[2]] as V3, b: [p.b[0], p.b[1], p.b[2]] as V3},
  {...p, id: p.id + 'R', a: [-p.a[0], p.a[1], p.a[2]] as V3, b: [-p.b[0], p.b[1], p.b[2]] as V3}] : [p]);
export const SIT: Seg[] = mirror([
  {id: 'body', a: [0, 0.2, -0.1], b: [0, 0.4, 0.1], r: 0.13},
  {id: 'chest', a: [0, 0.36, 0.1], b: [0, 0.44, 0.15], r: 0.115},
  {id: 'neck', a: [0, 0.46, 0.14], b: [0, 0.6, 0.19], r: 0.085},
  {id: 'head', a: [-0.02, 0.665, 0.205], b: [0.02, 0.665, 0.205], r: 0.092},
  {id: 'muzzle', a: [0, 0.64, 0.25], b: [0, 0.625, 0.33], r: 0.048},
  {id: 'nose', a: [0, 0.634, 0.372], b: [0, 0.634, 0.373], r: 0.02, kind: 'dark'},
  {id: 'eye_', a: [0.042, 0.69, 0.285], b: [0.042, 0.69, 0.286], r: 0.013, kind: 'dark'},
  {id: 'ear_', a: [0.05, 0.735, 0.19], b: [0.066, 0.775, 0.2], r: 0.028},
  {id: 'fleg_', a: [0.065, 0.36, 0.14], b: [0.065, 0.035, 0.18], r: 0.036},
  {id: 'fpaw_', a: [0.065, 0.025, 0.18], b: [0.065, 0.025, 0.23], r: 0.03},
  {id: 'thigh_', a: [0.095, 0.2, -0.07], b: [0.1, 0.11, 0.06], r: 0.07},
  {id: 'shin_', a: [0.095, 0.06, -0.06], b: [0.095, 0.03, 0.04], r: 0.035},
  {id: 'hpaw_', a: [0.09, 0.025, 0.05], b: [0.09, 0.025, 0.11], r: 0.03},
  {id: 'tail', a: [0, 0.2, -0.22], b: [0, 0.3, -0.2], r: 0.04},
  {id: 'tailtip', a: [0, 0.3, -0.2], b: [0.04, 0.3, -0.12], r: 0.035},
]);
export const STAND: Seg[] = mirror([
  {id: 'body', a: [0, 0.4, -0.22], b: [0, 0.43, 0.08], r: 0.13},
  {id: 'chest', a: [0, 0.42, 0.08], b: [0, 0.46, 0.15], r: 0.115},
  {id: 'neck', a: [0, 0.48, 0.16], b: [0, 0.6, 0.24], r: 0.085},
  {id: 'head', a: [-0.02, 0.655, 0.265], b: [0.02, 0.655, 0.265], r: 0.092},
  {id: 'muzzle', a: [0, 0.63, 0.31], b: [0, 0.615, 0.39], r: 0.048},
  {id: 'nose', a: [0, 0.624, 0.432], b: [0, 0.624, 0.433], r: 0.02, kind: 'dark'},
  {id: 'eye_', a: [0.042, 0.68, 0.345], b: [0.042, 0.68, 0.346], r: 0.013, kind: 'dark'},
  {id: 'ear_', a: [0.05, 0.725, 0.25], b: [0.066, 0.765, 0.26], r: 0.028},
  {id: 'fleg_', a: [0.065, 0.38, 0.12], b: [0.065, 0.035, 0.14], r: 0.036},
  {id: 'fpaw_', a: [0.065, 0.025, 0.14], b: [0.065, 0.025, 0.19], r: 0.03},
  {id: 'thigh_', a: [0.085, 0.42, -0.2], b: [0.085, 0.22, -0.2], r: 0.06},
  {id: 'shin_', a: [0.08, 0.22, -0.2], b: [0.08, 0.035, -0.24], r: 0.035},
  {id: 'hpaw_', a: [0.08, 0.025, -0.24], b: [0.08, 0.025, -0.19], r: 0.03},
  {id: 'tail', a: [0, 0.48, -0.3], b: [0, 0.6, -0.27], r: 0.04},
  {id: 'tailtip', a: [0, 0.6, -0.27], b: [0.04, 0.59, -0.19], r: 0.035},
]);
const unitCaps = new Map<number, THREE.CapsuleGeometry>();
export const capGeo = (r: number) => { const k = Math.round(r * 1000); if (!unitCaps.has(k)) unitCaps.set(k, new THREE.CapsuleGeometry(r, 1, 10, 24)); return unitCaps.get(k)!; };
// pose a capsule mesh between a and b: a capsule of the true length (cached per 5 mm), so the round caps never squash
const Y = new THREE.Vector3(0, 1, 0);
const caps = new Map<string, THREE.CapsuleGeometry>();
export const poseSeg = (m: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3, r: number) => {
  const d = b.clone().sub(a), len = Math.round(d.length() * 200) / 200;
  const k = `${Math.round(r * 1000)}_${len}`;
  if (!caps.has(k)) caps.set(k, new THREE.CapsuleGeometry(r, Math.max(len, 0.001), 8, 20));
  m.geometry = caps.get(k)!;
  m.position.copy(a).add(b).multiplyScalar(0.5);
  if (d.lengthSq() > 1e-8) m.quaternion.setFromUnitVectors(Y, d.normalize());
};
// blended pose: leg swing for a walk (phase in radians, amp 0..1)
export const poseAt = (k: number, walk = 0, ph = 0, wag = 0) => SIT.map((s, i) => {
  const t = STAND[i];
  const a = new THREE.Vector3(...s.a).lerp(new THREE.Vector3(...t.a), k);
  const b = new THREE.Vector3(...s.b).lerp(new THREE.Vector3(...t.b), k);
  if (walk > 0 && /leg|paw|shin|thigh/.test(s.id)) {
    const side = s.id.endsWith('L') ? 1 : -1, front = /^f/.test(s.id) ? 1 : -1;
    const sw = Math.sin(ph + (side * front > 0 ? 0 : Math.PI)) * 0.07 * walk;
    const lift = Math.max(0, Math.cos(ph + (side * front > 0 ? 0 : Math.PI))) * 0.035 * walk;
    if (/paw/.test(s.id) || /leg|shin/.test(s.id)) { b.z += sw; b.y += lift; if (/paw/.test(s.id)) { a.z += sw; a.y += lift; } }
  }
  if (/tail/.test(s.id) && wag) { const w = Math.sin(wag) * 0.05; b.x += w; if (s.id === 'tailtip') a.x += w * 0.7; }
  return {id: s.id, a, b, r: s.r, kind: s.kind};
});
