// A glossy procedural toilet in real units (1 = 1 m): oval bowl and pedestal from one lathe, rim, seat ring, tank and
// raised lid as rounded boxes. Front faces +z, tank at -z. The water is a vortex disc whose spiral texture, flecks and
// arrow ring turn by `spin(t)` (radians, sign = direction seen from above: + is counterclockwise).
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {random} from 'remotion';

export const OVAL = 1.25;             // bowl length / width
export const RIM_Y = 0.4, WATER_Y = 0.285, WATER_R = 0.095;
export const N_JETS = 14;

const canvasTex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
// spiral arms on transparent: the water's turning streaks
export const spiralTex = (arms = 5, col = '255,255,255') => canvasTex(512, 512, (x) => {
  x.translate(256, 256);
  for (let a = 0; a < arms; a++) for (let i = 0; i < 260; i++) {
    const u = i / 260, r = 18 + 236 * u, th = a * (2 * Math.PI / arms) + u * 4.2;
    const o = 0.55 * Math.sin(u * Math.PI) ** 0.7;
    x.fillStyle = `rgba(${col},${o})`; x.beginPath(); x.arc(r * Math.cos(th), r * Math.sin(th), 2 + 9 * u, 0, 2 * Math.PI); x.fill();
  }
});

export type Toilet = {group: THREE.Group; water: THREE.Mesh; streak: THREE.Mesh; flecks: THREE.Points; arrow: THREE.Group; jets: THREE.Mesh[];
  update: (spin: number, t: number, opts?: {arrow?: number; arrowColor?: THREE.Color; jets?: number; arrowK?: number; arrowY?: number}) => void};

export const makeToilet = (env: THREE.Texture, seed = 'a'): Toilet => {
  const g = new THREE.Group();
  const porcelain = new THREE.MeshPhysicalMaterial({color: '#f3efe8', roughness: 0.14, clearcoat: 1, clearcoatRoughness: 0.06, envMap: env, envMapIntensity: 0.9, side: THREE.DoubleSide});
  const inner = new THREE.MeshPhysicalMaterial({color: '#e9e3da', roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.05, envMap: env, envMapIntensity: 0.8, side: THREE.DoubleSide});
  const gold = new THREE.MeshPhysicalMaterial({color: '#d9a24a', metalness: 1, roughness: 0.2, envMap: env, envMapIntensity: 1.3});

  // outer shell: foot, pedestal, flared bowl, rounded rim lip
  const outer = [[0.13, 0], [0.145, 0.006], [0.15, 0.02], [0.13, 0.05], [0.115, 0.14], [0.12, 0.22], [0.15, 0.29], [0.18, 0.345], [0.195, 0.38], [0.197, 0.395], [0.19, 0.402]]
    .map(([r, y]) => new THREE.Vector2(r, y));
  const og = new THREE.LatheGeometry(outer, 72); og.scale(1, 1, OVAL); g.add(new THREE.Mesh(og, porcelain));
  // inner bowl: from the rim lip down to the trap
  const inn = [[0.185, 0.402], [0.17, 0.398], [0.162, 0.385], [0.15, 0.36], [0.13, 0.33], [0.105, 0.3], [0.075, 0.27], [0.05, 0.235], [0.035, 0.2], [0.0, 0.19]]
    .map(([r, y]) => new THREE.Vector2(r, y)).reverse();
  const ig = new THREE.LatheGeometry(inn, 72); ig.scale(1, 1, OVAL); g.add(new THREE.Mesh(ig, inner));
  // seat ring (down) and its hinge posts
  const seat = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.022, 16, 72), porcelain); seat.rotation.x = Math.PI / 2; seat.scale.set(1, OVAL, 0.55); seat.position.y = RIM_Y + 0.016; g.add(seat);
  [-1, 1].forEach((s) => { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.03, 12), gold); h.position.set(0.08 * s, RIM_Y + 0.02, -0.235); g.add(h); });
  // tank, lid of the tank, flush button, seat lid raised against the tank
  const tank = new THREE.Mesh(new RoundedBoxGeometry(0.46, 0.38, 0.17, 5, 0.035), porcelain); tank.position.set(0, 0.6, -0.31); g.add(tank);
  const cap = new THREE.Mesh(new RoundedBoxGeometry(0.49, 0.04, 0.2, 4, 0.016), porcelain); cap.position.set(0, 0.805, -0.31); g.add(cap);
  const btn = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 0.012, 24), gold); btn.position.set(0.0, 0.831, -0.31); g.add(btn);
  const back = new THREE.Mesh(new RoundedBoxGeometry(0.3, 0.2, 0.12, 4, 0.03), porcelain); back.position.set(0, 0.38, -0.22); g.add(back);
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.175, 0.175, 0.022, 64), porcelain); lid.scale.set(1, 1, OVAL); lid.rotation.x = -Math.PI / 2 + 0.12; lid.position.set(0, 0.62, -0.205); g.add(lid);

  // water: a disc dipping into a vortex at the centre
  const wg = new THREE.CircleGeometry(1, 96, 0, Math.PI * 2);
  const P = wg.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), r = Math.hypot(x, y); P.setZ(i, -0.35 * Math.exp(-(r * r) / 0.05)); }
  wg.computeVertexNormals(); wg.rotateX(-Math.PI / 2);
  const water = new THREE.Mesh(wg, new THREE.MeshPhysicalMaterial({color: '#7fb0b8', roughness: 0.04, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.02, envMap: env, envMapIntensity: 1.4, transparent: true, opacity: 0.9}));
  water.scale.set(WATER_R * 1.45, WATER_R, WATER_R * 1.45 * OVAL); water.position.y = WATER_Y; g.add(water);
  const streak = new THREE.Mesh(new THREE.CircleGeometry(1, 64), new THREE.MeshBasicMaterial({map: spiralTex(), transparent: true, opacity: 0.55, depthWrite: false, toneMapped: false}));
  streak.rotation.x = -Math.PI / 2; streak.scale.set(WATER_R * 1.4, WATER_R * 1.4 * OVAL, 1); streak.position.y = WATER_Y + 0.004; g.add(streak);
  // flecks riding the swirl
  const NF = 70; const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(NF * 3), 3));
  const flecks = new THREE.Points(fg, new THREE.PointsMaterial({color: new THREE.Color('#ffe2a8').multiplyScalar(1.4), size: 0.007, transparent: true, opacity: 0.95, depthWrite: false, toneMapped: false}));
  g.add(flecks);
  // arrow ring: an arc with a head, lying just above the water
  const arrow = new THREE.Group();
  const arcM = new THREE.MeshBasicMaterial({color: '#ffb347', toneMapped: false, transparent: true, side: THREE.DoubleSide});
  const arc = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 10, 64, Math.PI * 1.45), arcM); arrow.add(arc);
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.36, 16), arcM); arrow.add(head);
  head.position.set(Math.cos(Math.PI * 1.45), Math.sin(Math.PI * 1.45), 0); head.rotation.z = Math.PI * 1.45;
  arrow.rotation.x = -Math.PI / 2; arrow.scale.set(0.125, 0.125 * OVAL, 0.125); arrow.position.y = WATER_Y + 0.03; g.add(arrow);
  // rim jets: thin glowing streams from holes under the rim, angled along the rim and down into the water
  const jets: THREE.Mesh[] = [];
  const jetM = new THREE.MeshBasicMaterial({color: new THREE.Color('#ffc46a').multiplyScalar(1.3), toneMapped: false, transparent: true, depthWrite: false});
  for (let j = 0; j < N_JETS; j++) {
    const a0 = (j / N_JETS) * Math.PI * 2;
    const pts: THREE.Vector3[] = [];
    for (let k = 0; k <= 16; k++) {
      const u = k / 16, a = a0 + 0.75 * u, r = 0.158 - 0.07 * u, y = 0.378 - 0.09 * u * u - 0.01 * u;
      pts.push(new THREE.Vector3(r * Math.cos(a), y, r * Math.sin(a) * OVAL));
    }
    const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 32, 0.0035, 6), jetM.clone());
    jets.push(m); g.add(m);
  }
  const holeM = new THREE.MeshBasicMaterial({color: '#2a1a10'});
  for (let j = 0; j < N_JETS; j++) { const a = (j / N_JETS) * Math.PI * 2; const h = new THREE.Mesh(new THREE.SphereGeometry(0.006, 8, 6), holeM); h.position.set(0.16 * Math.cos(a), 0.381, 0.16 * Math.sin(a) * OVAL); g.add(h); }

  const update: Toilet['update'] = (spin, t, o = {}) => {
    // three's rotation.y + is counterclockwise seen from above; texture on an -x-rotated disc: rotation.z + is also CCW from above
    streak.rotation.z = spin * 1.0;
    water.rotation.y = spin * 0.3;
    const F = fg.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < NF; i++) {
      const r0 = 0.25 + 0.75 * random(`${seed}r${i}`), ph = random(`${seed}p${i}`) * Math.PI * 2;
      const r = WATER_R * 1.35 * r0, a = ph + spin * (0.6 / r0);
      F.setXYZ(i, r * Math.cos(a), WATER_Y + 0.006 - 0.04 * Math.exp(-(r0 * r0) / 0.08), -r * Math.sin(a) * OVAL);
    }
    F.needsUpdate = true;
    const ar = o.arrow ?? 0;
    arrow.visible = ar > 0.01;
    // the ring turns with the water; mirror it for clockwise so the head leads
    const cw = Math.sign(spin) < 0 && spin !== 0 ? -1 : 1;
    const k = 0.125 * (o.arrowK ?? 1);
    arrow.scale.set(k * cw, k * OVAL, k); arrow.position.y = o.arrowY ?? WATER_Y + 0.03;   // mirrored in its plane: the head leads clockwise
    arrow.rotation.set(-Math.PI / 2, 0, 0);
    arrow.rotateZ(spin * 0.8);
    arcM.opacity = ar; arcM.color.copy(o.arrowColor ?? new THREE.Color('#ffb347'));
    const jk = o.jets ?? 0;
    jets.forEach((m, j) => {
      const flick = 0.75 + 0.25 * Math.sin(t * 23 + j * 1.7);
      (m.material as THREE.MeshBasicMaterial).opacity = jk * flick; m.visible = jk > 0.01;
    });
  };
  return {group: g, water, streak, flecks, arrow, jets, update};
};
