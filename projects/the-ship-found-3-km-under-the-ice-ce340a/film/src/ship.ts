// Endurance, procedural, in metres (1 unit = 1 m). Bow toward +x, deck up +y, waterline at y = 0.
// Real ship: barquentine, 44 m long, 7.6 m beam, black hull, ENDURANCE arched across the stern above a star.
import * as THREE from 'three';
import {rng} from './kit/realism/noise';

export const SHIP = {L: 44, B: 7.6, D: 3.8, FB: 2.6};

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
};

// planks running along the hull (u along x), with grain and wear
const plankTex = (base: [number, number, number], seed: number) => canvasTex(1024, 256, (g) => {
  const r = rng(seed);
  g.fillStyle = `rgb(${base.join(',')})`; g.fillRect(0, 0, 1024, 256);
  for (let y = 0; y < 256; y += 16) {
    for (let x = -50; x < 1024; x += 120 + r() * 160) {
      const k = 0.8 + r() * 0.4;
      g.fillStyle = `rgb(${base.map((v) => Math.min(255, Math.round(v * k))).join(',')})`; g.fillRect(x, y, 300, 15);
    }
    g.fillStyle = 'rgba(0,0,0,0.55)'; g.fillRect(0, y + 15, 1024, 1.5);
  }
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(255,255,255,${r() * 0.05})`; g.fillRect(r() * 1024, r() * 256, 20 + r() * 80, 1); }
});

// the stern: dark planks, ENDURANCE arched in gold, a five-pointed star under it
export const sternTex = (glowOnly: boolean) => canvasTex(1024, 640, (g) => {
  if (!glowOnly) {
    const r = rng(9); g.fillStyle = '#17120e'; g.fillRect(0, 0, 1024, 640);
    for (let y = 0; y < 640; y += 26) { const k = 30 + r() * 8; g.fillStyle = `rgb(${k},${k * 0.82},${k * 0.66})`; g.fillRect(0, y, 1024, 25); }
  } else { g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 640); }
  const word = 'ENDURANCE', cx = 512, cy = 900, R = 700, span = 0.78;
  g.font = 'bold 96px Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  [...word].forEach((ch, i) => {
    const a = -span / 2 + (span * i) / (word.length - 1);
    g.save(); g.translate(cx + R * Math.sin(a), cy - R * Math.cos(a)); g.rotate(a);
    g.fillStyle = glowOnly ? '#ffd27a' : '#e0a84a'; g.fillText(ch, 0, 0);
    if (!glowOnly) { g.strokeStyle = '#5a3a10'; g.lineWidth = 2; g.strokeText(ch, 0, 0); }
    g.restore();
  });
  // star
  g.save(); g.translate(512, 420); g.beginPath();
  for (let i = 0; i < 10; i++) { const rr = i % 2 ? 30 : 74, a = (i * Math.PI) / 5; g.lineTo(rr * Math.sin(a), -rr * Math.cos(a)); }
  g.closePath(); g.fillStyle = glowOnly ? '#ffd27a' : '#e0a84a'; g.fill(); g.restore();
});

// hull from a subdivided box: x stern(-1)..bow(+1), y keel(-1)..deck(+1), z port/starboard
const hullGeo = (L: number, B: number, D: number, FB: number) => {
  const g = new THREE.BoxGeometry(2, 2, 2, 40, 8, 10);
  const p = g.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i), v = (p.getY(i) + 1) / 2, w = p.getZ(i);
    const plan = u > 0 ? Math.sqrt(Math.max(0, 1 - u ** 2.4)) : 0.72 + 0.28 * Math.sqrt(1 - u * u);
    const keelUp = u > 0.55 ? ((u - 0.55) / 0.45) ** 1.6 * D * 0.85 : u < -0.85 ? ((-u - 0.85) / 0.15) * D * 0.3 : 0;
    const sect = 0.22 + 0.78 * Math.sqrt(v);
    const y0 = -D + keelUp, y1 = FB + 0.7 * u * u;
    p.setXYZ(i, (u * L) / 2, y0 + (y1 - y0) * v, (w * B) / 2 * Math.max(plan * sect, u > 0.98 ? 0 : 0.02));
  }
  g.computeVertexNormals();
  return g;
};

const mat = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial(o);
export type ShipParts = {
  group: THREE.Group; masts: THREE.Group[]; sails: THREE.Object3D[]; sternMat: THREE.MeshStandardMaterial;
};

// wreck: masts broken and fallen, no sails, darker and dulled, the name still gold
export const buildShip = (o: {wreck?: boolean; scale?: number; seed?: number} = {}): ShipParts => {
  const {L, B, D, FB} = SHIP, wreck = !!o.wreck;
  const group = new THREE.Group();
  const dull = wreck ? 0.55 : 1;
  const hullMat = mat({map: plankTex(wreck ? [78, 70, 58] : [20, 18, 16], 3), roughness: wreck ? 0.9 : 0.45, metalness: 0});
  const deckMat = mat({map: plankTex([Math.round(120 * dull), Math.round(96 * dull), Math.round(66 * dull)], 5), roughness: 0.8});
  const sternMat = mat({map: sternTex(false), emissiveMap: sternTex(true), emissive: new THREE.Color('#ffb347'), emissiveIntensity: 0, roughness: 0.55, metalness: 0.1});
  const hull = new THREE.Mesh(hullGeo(L, B, D, FB), [hullMat, sternMat, deckMat, hullMat, hullMat, hullMat]);
  hull.castShadow = true; hull.receiveShadow = true; group.add(hull);
  // gold trim line along the sheer
  const trim = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 4, 64), mat({color: '#c89040', roughness: 0.35, metalness: 0.6}));
  trim.scale.set(L / 2 * 0.98, 1, B / 2 * 0.98); trim.rotation.x = Math.PI / 2; trim.position.y = FB - 0.25; 
  // deckhouse
  const house = new THREE.Mesh(new THREE.BoxGeometry(6, 1.6, 4), mat({color: wreck ? '#3a332a' : '#4a3a2a', roughness: 0.7}));
  house.position.set(-6, FB + 0.8, 0); house.castShadow = true; group.add(house);
  // masts: fore (square sails), main (square), mizzen (gaff)
  const woodM = mat({color: wreck ? '#4a4034' : '#6b4e30', roughness: 0.6});
  const sailM = new THREE.MeshStandardMaterial({color: '#e8dcc4', roughness: 0.9, side: THREE.DoubleSide, emissive: new THREE.Color('#3a2612'), emissiveIntensity: 0.6});
  const masts: THREE.Group[] = [], sails: THREE.Object3D[] = [];
  const MASTS = [{x: 12, h: 30, yards: [10, 16, 21, 25.5]}, {x: 1, h: 32, yards: [11, 17, 22.5]}, {x: -11, h: 23, yards: []}];
  MASTS.forEach((m, mi) => {
    const mg = new THREE.Group(); mg.position.set(m.x, FB, 0);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.34, m.h, 10), woodM); pole.position.y = m.h / 2; pole.castShadow = true; mg.add(pole);
    m.yards.forEach((y, k) => {
      const w = 13 - k * 2.2;
      const yard = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, w, 6), woodM); yard.rotation.x = Math.PI / 2; yard.position.y = y; mg.add(yard);
      if (!wreck && k < m.yards.length - 0) {
        const h = k === 0 ? 7 : (m.yards[k] - m.yards[k - 1]) - 0.6;
        const sg = new THREE.PlaneGeometry(w * 0.92, h, 8, 6); const sp = sg.attributes.position as THREE.BufferAttribute;
        for (let i = 0; i < sp.count; i++) { const sx = sp.getX(i) / (w * 0.46), sy = sp.getY(i) / (h / 2); sp.setZ(i, 0.9 * (1 - sx * sx) * (1 - 0.5 * sy * sy)); }
        sg.computeVertexNormals();
        const s = new THREE.Mesh(sg, sailM); s.rotation.y = Math.PI / 2; s.position.set(0.5, y - h / 2 - 0.2, 0); s.castShadow = true; mg.add(s); sails.push(s);
      }
    });
    if (mi === 2 && !wreck) {
      const tri = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 3, 0), new THREE.Vector3(0, 20, 0), new THREE.Vector3(-9, 3, 0.4), new THREE.Vector3(0, 20, 0), new THREE.Vector3(-7, 15, 0.6), new THREE.Vector3(-9, 3, 0.4)]);
      tri.computeVertexNormals(); const s = new THREE.Mesh(tri, sailM); mg.add(s); sails.push(s);
    }
    group.add(mg); masts.push(mg);
  });
  // rigging: stays from mastheads to bow, stern and the sides
  const pts: THREE.Vector3[] = [];
  const top = (i: number) => new THREE.Vector3(MASTS[i].x, FB + MASTS[i].h - 0.5, 0);
  pts.push(top(0), new THREE.Vector3(L / 2 + 4, FB + 1.5, 0), top(0), top(1), top(1), top(2), top(2), new THREE.Vector3(-L / 2 + 1, FB + 0.8, 0));
  for (const i of [0, 1, 2]) for (const s of [-1, 1]) pts.push(top(i).clone().setY(FB + MASTS[i].h * 0.7), new THREE.Vector3(MASTS[i].x - 2, FB, s * B / 2 * 0.95));
  const rig = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({color: '#1a140e'}));
  // bowsprit
  const sprit = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.2, 9, 6), woodM); sprit.rotation.z = Math.PI / 2 - 0.25; sprit.position.set(L / 2 + 2.5, FB + 1.3, 0); group.add(sprit);
  if (!wreck) group.add(rig);
  if (wreck) {
    // fore mast snapped short, main fallen across the deck, mizzen gone at the stump
    masts[0].scale.y = 0.35; masts[0].rotation.z = 0.12;
    masts[1].rotation.set(0.15, 0, -1.42); masts[1].position.y = FB + 0.4;
    masts[2].scale.y = 0.12;
    // tangled rope and debris on deck
    const r = rng(o.seed ?? 4); const deb = new THREE.Group();
    for (let i = 0; i < 26; i++) {
      const b = new THREE.Mesh(new THREE.BoxGeometry(0.2 + r() * 2.4, 0.15 + r() * 0.3, 0.2 + r() * 0.4), woodM);
      b.position.set(-18 + r() * 34, FB + 0.15, (r() - 0.5) * B * 0.7); b.rotation.set(r() * 0.3, r() * 3, r() * 0.3); deb.add(b);
    }
    group.add(deb);
  }
  if (o.scale) group.scale.setScalar(o.scale);
  return {group, masts, sails, sternMat};
};

// small open boat (James Caird, ~7 m) with a short mast and six crouched figures
export const buildBoat = () => {
  const g = new THREE.Group();
  const hull = new THREE.Mesh(hullGeo(6.9, 1.9, 0.9, 0.5), mat({color: '#3a2c1e', roughness: 0.6})); g.add(hull);
  const m = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.09, 4.6, 6), mat({color: '#5a4028'})); m.position.set(0.8, 2.6, 0); g.add(m);
  const sg = new THREE.PlaneGeometry(2.4, 3.2, 4, 4); const sp = sg.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < sp.count; i++) { const sx = sp.getX(i) / 1.2; sp.setZ(i, 0.35 * (1 - sx * sx)); } sg.computeVertexNormals();
  const s = new THREE.Mesh(sg, new THREE.MeshStandardMaterial({color: '#cfc2a6', roughness: 0.9, side: THREE.DoubleSide})); s.rotation.y = Math.PI / 2; s.position.set(0.2, 2.6, 0.1); g.add(s);
  const fm = mat({color: '#1c1a18', roughness: 0.9});
  for (let i = 0; i < 6; i++) {
    const f = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.45, 3, 8), fm); f.position.set(-2.3 + i * 0.75, 0.75, (i % 2 ? 0.35 : -0.35)); g.add(f);
    const h = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), fm); h.position.set(f.position.x, 1.25, f.position.z); g.add(h);
  }
  return g;
};
