// The mannequin as capsules (metres, feet at y=0). w = share of the body's skin in % (adult: head ~7, Pretorius 2008;
// legs ~36, rule of nines), used for heat particles and the 100 tiles, so the picture's shares are the real ones.
import * as THREE from 'three';
export type Part = {id: string; a: [number, number, number]; b: [number, number, number]; r: number; w: number; kind: 'head' | 'trunk' | 'arm' | 'leg'};
const P = (id: string, a: [number, number, number], b: [number, number, number], r: number, w: number, kind: Part['kind']): Part => ({id, a, b, r, w, kind});
export const PARTS: Part[] = [
  P('head', [0, 1.6, 0], [0, 1.69, 0], 0.105, 7, 'head'),
  P('chest', [0, 1.16, 0], [0, 1.36, 0], 0.17, 18, 'trunk'),
  P('hips', [0, 0.94, 0], [0, 1.08, 0], 0.15, 14, 'trunk'),
  ...([-1, 1] as const).flatMap((s) => [
    P(`uarm${s}`, [0.25 * s, 1.38, 0], [0.29 * s, 1.1, 0.01], 0.052, 4.5, 'arm'),
    P(`farm${s}`, [0.29 * s, 1.1, 0.01], [0.31 * s, 0.86, 0.05], 0.044, 3.5, 'arm'),
    P(`hand${s}`, [0.31 * s, 0.84, 0.05], [0.315 * s, 0.76, 0.055], 0.04, 2.5, 'arm'),
    P(`thigh${s}`, [0.1 * s, 0.9, 0], [0.105 * s, 0.5, 0.01], 0.078, 10, 'leg'),
    P(`shin${s}`, [0.105 * s, 0.5, 0.01], [0.105 * s, 0.1, -0.01], 0.056, 7, 'leg'),
    P(`foot${s}`, [0.105 * s, 0.045, 0.0], [0.11 * s, 0.045, 0.14], 0.045, 3.5, 'leg'),
  ]),
];
export const NECK: Part = P('neck', [0, 1.4, 0], [0, 1.55, 0], 0.05, 0, 'head');
export const v3 = (p: [number, number, number]) => new THREE.Vector3(...p);
// a capsule mesh transform from a to b
export const capsule = (p: Part, grow = 0) => {
  const a = v3(p.a), b = v3(p.b), len = a.distanceTo(b);
  const g = new THREE.CapsuleGeometry(p.r + grow, len, 12, 32);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
  return {g, pos: a.clone().add(b).multiplyScalar(0.5), q};
};
// a seeded point on the part's surface and its outward normal
export const surface = (p: Part, u: number, ang: number) => {
  const a = v3(p.a), b = v3(p.b), ax = b.clone().sub(a).normalize();
  const ref = Math.abs(ax.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0);
  const e1 = new THREE.Vector3().crossVectors(ax, ref).normalize(), e2 = new THREE.Vector3().crossVectors(ax, e1);
  const n = e1.multiplyScalar(Math.cos(ang)).add(e2.multiplyScalar(Math.sin(ang)));
  const c = a.lerp(b, u);
  if (p.kind === 'head') { n.y += (u - 0.4) * 1.2; n.normalize(); }
  return {p: c.add(n.clone().multiplyScalar(p.r)), n};
};
