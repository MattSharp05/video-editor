import * as THREE from 'three';

// A round brilliant cut (simplified, 57 facets' worth of shape): girdle radius 1, table up.
// Proportions from the Tolkowsky ideal, as fractions of the diameter (2): table 53 %, crown 16 %, pavilion 43 %.
// `scatter` tilts each facet's normal a little (radians, seeded): a real stone's light comes back through many inner
// bounces, so neighbouring facets show unrelated things; a single mirror bounce makes them too alike.
export const brilliant = (scatter = 0): THREE.BufferGeometry => {
  const ring = (n: number, r: number, y: number, rot = 0) =>
    Array.from({length: n}, (_, i) => {
      const a = rot + (i / n) * Math.PI * 2;
      return new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r);
    });
  const table = ring(8, 0.53, 0.32);
  const star = ring(8, 0.80, 0.19, Math.PI / 8);
  const gTop = ring(16, 1, 0.015, 0);
  const gBot = ring(16, 1, -0.015, 0);
  const pav = ring(8, 0.55, -0.45, 0);
  const culet = new THREE.Vector3(0, -0.86, 0);
  const tC = new THREE.Vector3(0, 0.32, 0);
  const tris: THREE.Vector3[][] = [];
  const t = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3) => tris.push([a, b, c]);
  for (let i = 0; i < 8; i++) {
    const j = (i + 1) % 8;
    t(tC, table[j], table[i]);                         // table
    t(table[i], table[j], star[i]);                     // star facets
    const g0 = gTop[2 * i], g1 = gTop[2 * i + 1], g2 = gTop[(2 * i + 2) % 16];
    t(table[i], star[i], g0); t(star[i], g1, g0);       // bezel (kite) halves
    t(star[i], g2, g1); t(star[i], table[j], g2);       // upper girdle facets
    // girdle band
  }
  for (let k = 0; k < 16; k++) {
    const m = (k + 1) % 16;
    t(gTop[k], gTop[m], gBot[k]); t(gTop[m], gBot[m], gBot[k]);
  }
  for (let i = 0; i < 8; i++) {
    const b0 = gBot[2 * i], b1 = gBot[2 * i + 1], b2 = gBot[(2 * i + 2) % 16];
    const p = pav[i], pn = pav[(i + 1) % 8];
    t(b0, p, b1); t(b1, p, pn); t(b1, pn, b2);           // lower girdle facets
    t(p, culet, pn);                                     // pavilion mains
  }
  const pos: number[] = [];
  // wind every triangle outward (normal away from the axis/centre)
  for (const [a, b, c] of tris) {
    const n = new THREE.Vector3().crossVectors(b.clone().sub(a), c.clone().sub(a));
    const mid = a.clone().add(b).add(c).divideScalar(3);
    if (n.dot(mid) < 0) pos.push(a.x, a.y, a.z, c.x, c.y, c.z, b.x, b.y, b.z);
    else pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals(); // non-indexed: one flat normal per facet
  if (scatter > 0) {
    const n = g.getAttribute('normal') as THREE.BufferAttribute;
    let seed = 12345; const r = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646 - 0.5; };
    for (let f = 0; f < n.count; f += 3) {
      const v = new THREE.Vector3(n.getX(f), n.getY(f), n.getZ(f));
      v.add(new THREE.Vector3(r(), r(), r()).multiplyScalar(scatter * 2)).normalize();
      for (let k = 0; k < 3; k++) n.setXYZ(f + k, v.x, v.y, v.z);
    }
    n.needsUpdate = true;
  }
  return g;
};
