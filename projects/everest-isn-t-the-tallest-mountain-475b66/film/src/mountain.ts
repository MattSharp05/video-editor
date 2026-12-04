// Glossy mountain figurines built from a polar grid: a profile per kind of mountain, seeded ridges and noise, a snow cap
// by height (wavy edge), dark warm rock below. Real proportions are stylised; heights come from world.ts.
import * as THREE from 'three';

const hash = (x: number, y: number, s: number) => { const v = Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
const vnoise = (x: number, y: number, s: number) => {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash(xi, yi, s), b = hash(xi + 1, yi, s), c = hash(xi, yi + 1, s), d = hash(xi + 1, yi + 1, s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
};
const fbm = (x: number, y: number, s: number) => { let f = 0, a = 0.5, k = 1; for (let i = 0; i < 4; i++) { f += a * (vnoise(x * k, y * k, s + i) - 0.5); a *= 0.5; k *= 2.1; } return f; };

export type Kind = 'peak' | 'shield' | 'cone';
export type MountainOpts = {kind: Kind; R: number; H: number; seed: number; snow: number; base?: number};

export const mountainGeo = ({kind, R, H, seed, snow}: MountainOpts) => {
  const NR = 70, NS = 160;
  const pos: number[] = [], col: number[] = [], idx: number[] = [];
  const rock = new THREE.Color('#3b2f29'), rock2 = new THREE.Color('#5a4535'), snowC = new THREE.Color('#f6eee2'), lava = new THREE.Color('#2a211d');
  for (let i = 0; i <= NR; i++) {
    const r = i / NR;
    for (let j = 0; j < NS; j++) {
      const th = (j / NS) * Math.PI * 2, cx = Math.cos(th) * r, cz = Math.sin(th) * r;
      let p: number, ridge: number;
      if (kind === 'peak') {
        // Everest: a sharp three-faced pyramid with ridges and a lower shoulder (Lhotse side)
        p = Math.pow(1 - r, 1.45) * (1 + 0.16 * Math.cos(3 * th + seed) * r);
        p += 0.22 * Math.exp(-((cx - 0.38) ** 2 + (cz - 0.1) ** 2) / 0.03) * (1 - r);
        ridge = Math.abs(Math.sin(5 * th + seed + fbm(cx * 3, cz * 3, seed) * 3));
        p *= 1 - 0.12 * ridge * r;
      } else if (kind === 'shield') {
        // Mauna Kea: a broad shield volcano, gentle slopes, a rounded top with small cinder cones
        p = Math.pow(Math.max(0, 1 - r * r), 1.25);
        p += 0.03 * Math.exp(-((cx - 0.08) ** 2 + (cz + 0.05) ** 2) / 0.004) + 0.02 * Math.exp(-((cx + 0.1) ** 2 + (cz - 0.06) ** 2) / 0.003);
        ridge = Math.abs(Math.sin(9 * th + seed));
        p *= 1 - 0.04 * ridge * r;
      } else {
        // Chimborazo: a snowy volcanic cone with a rounded summit
        p = Math.pow(1 - r, 1.15) * (1 - 0.25 * Math.exp(-r * r / 0.02)) + 0.06 * (1 - r);
        ridge = Math.abs(Math.sin(7 * th + seed));
        p *= 1 - 0.08 * ridge * r;
      }
      const n = fbm(cx * 5, cz * 5, seed) * (kind === 'shield' ? 0.05 : 0.12) * Math.sin(Math.PI * Math.min(1, r * 1.2));
      const h = Math.max(0, p + n) * H;
      pos.push(cx * R, h, cz * R);
      const k = h / H, edge = snow + fbm(cx * 9, cz * 9, seed + 7) * 0.18;
      const c = k > edge ? snowC.clone() : (kind === 'shield' ? lava.clone().lerp(rock2, 0.25 + 0.5 * (fbm(cx * 6, cz * 6, seed + 3) + 0.5)) : rock.clone().lerp(rock2, fbm(cx * 6, cz * 6, seed + 3) + 0.5));
      if (k > edge && k < edge + 0.06) c.lerp(rock2, 0.35);
      col.push(c.r, c.g, c.b);
    }
  }
  // apex
  const apex = pos.length / 3;
  for (let i = 0; i < NR; i++) for (let j = 0; j < NS; j++) {
    const a = i * NS + j, b = i * NS + ((j + 1) % NS), c = (i + 1) * NS + j, d = (i + 1) * NS + ((j + 1) % NS);
    if (i === 0) { idx.push(a, b, c, b, d, c); continue; }
    idx.push(a, b, c, b, d, c);
  }
  void apex;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  // the grid's ring 0 is NS copies of the apex: fine for normals (they average), invisible at this size
  return g;
};

export const mountainMat = (env: THREE.Texture) => new THREE.MeshPhysicalMaterial({
  vertexColors: true, roughness: 0.38, metalness: 0.05, clearcoat: 0.9, clearcoatRoughness: 0.18, envMap: env, envMapIntensity: 0.6, side: THREE.DoubleSide,
});

// a glossy plinth: dark lacquer block with a thin gold top edge
export const plinth = (env: THREE.Texture, w: number, h: number, d: number) => {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshPhysicalMaterial({color: '#17100c', roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.08, envMap: env, envMapIntensity: 0.4}));
  body.position.y = h / 2; g.add(body);
  const trim = new THREE.Mesh(new THREE.BoxGeometry(w + 0.02, 0.025, d + 0.02), new THREE.MeshPhysicalMaterial({color: '#d9a24a', metalness: 1, roughness: 0.2, envMap: env, envMapIntensity: 1.3}));
  trim.position.y = h; g.add(trim);
  return g;
};
