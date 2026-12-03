// Shapes in code: the burr (a ball of spines, each ending in a hook), one hook, one loop, the sneaker.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {random} from 'remotion';

// one hook: a straight shaft up +y, then a curl back down (a J), radius r, length h
export const hookCurve = (h: number, curl: number, droop = 0) => {
  const P: THREE.Vector3[] = [];
  const n = 14;
  for (let i = 0; i <= n; i++) {           // shaft (bends over when droop > 0: a worn cotton hook)
    const u = i / n, y = h * u, bend = droop * u * u;
    P.push(new THREE.Vector3(Math.sin(bend) * y * 0.8, Math.cos(bend) * y, 0));
  }
  const top = P[P.length - 1].clone(), ang0 = droop;
  const k = (1 - droop * 0.9);
  for (let i = 1; i <= 10; i++) {          // the curl: a ~200° arc over the top
    const a = (i / 10) * Math.PI * 1.15 * k;
    P.push(new THREE.Vector3(top.x + curl * (1 - Math.cos(a)) * Math.cos(ang0), top.y + curl * Math.sin(a) * Math.cos(ang0) - curl * (1 - Math.cos(a)) * Math.sin(ang0), 0));
  }
  return new THREE.CatmullRomCurve3(P);
};
export const hookGeo = (h = 0.12, r = 0.008, curl = 0.025, droop = 0, seg = 28, rad = 8) =>
  new THREE.TubeGeometry(hookCurve(h, curl, droop), seg, r, rad, false);

// a loop of fibre standing up from a base: a near-full ring
export const loopGeo = (R = 0.04, r = 0.006) => {
  const g = new THREE.TorusGeometry(R, r, 8, 32, Math.PI * 1.7);
  g.rotateZ(-Math.PI * 0.35); g.translate(0, R * 0.9, 0); return g;
};

// the burr: a core with N hooked spines pointing outwards (Fibonacci sphere), radius R, spine length L
export const burrGeo = (R: number, L: number, N: number, r: number, detail = 1) => {
  const parts: THREE.BufferGeometry[] = [];
  const core = new THREE.IcosahedronGeometry(R, 3 * detail); parts.push(core.toNonIndexed());
  const Y = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < N; i++) {
    const y = 1 - (2 * (i + 0.5)) / N, rr = Math.sqrt(1 - y * y), th = i * 2.39996;
    const d = new THREE.Vector3(Math.cos(th) * rr, y, Math.sin(th) * rr);
    const len = L * (0.85 + 0.3 * random(`bl${i}`));
    const g = new THREE.TubeGeometry(hookCurve(len, L * 0.16), detail > 0 ? 16 : 8, r, detail > 0 ? 6 : 4, false).toNonIndexed();
    const q = new THREE.Quaternion().setFromUnitVectors(Y, d);
    const spin = new THREE.Quaternion().setFromAxisAngle(d, random(`bs${i}`) * Math.PI * 2);
    g.applyQuaternion(new THREE.Quaternion().multiplyQuaternions(spin, q));
    g.translate(d.x * R * 0.92, d.y * R * 0.92, d.z * R * 0.92);
    g.deleteAttribute('uv'); core.deleteAttribute('uv');
    parts.push(g);
  }
  parts[0].deleteAttribute('uv');
  return mergeGeometries(parts.map((p) => { const q = p.index ? p.toNonIndexed() : p; if (q.attributes.uv) q.deleteAttribute('uv'); return q; }));
};

// spine directions of the giant burr (same order as burrGeo), for loops to snag on
export const burrTips = (R: number, L: number, N: number) => Array.from({length: N}, (_, i) => {
  const y = 1 - (2 * (i + 0.5)) / N, rr = Math.sqrt(1 - y * y), th = i * 2.39996;
  const d = new THREE.Vector3(Math.cos(th) * rr, y, Math.sin(th) * rr);
  return d.multiplyScalar(R * 0.92 + L * (0.85 + 0.3 * random(`bl${i}`)));
});

// a sneaker shell: rounded sole + upper, unit ~0.3 m long, toe at +z
export const soleGeo = () => {
  const s = new THREE.Shape();
  s.moveTo(-0.05, -0.15); s.quadraticCurveTo(0.06, -0.16, 0.06, -0.05); s.lineTo(0.065, 0.08);
  s.quadraticCurveTo(0.06, 0.17, 0, 0.17); s.quadraticCurveTo(-0.06, 0.17, -0.062, 0.08); s.lineTo(-0.06, -0.05); s.quadraticCurveTo(-0.06, -0.16, -0.05, -0.15);
  const g = new THREE.ExtrudeGeometry(s, {depth: 0.035, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.01, bevelSegments: 4, curveSegments: 24});
  g.rotateX(Math.PI / 2); g.translate(0, 0.045, 0); return g;
};
