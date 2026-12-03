// A procedural glossy bat figurine. Built once; update() poses it per frame.
// Local frame: body along +z (head at +z), back up (+y), wings along +-x. 1 unit ~ a fruit bat's head-to-tail.
// kind 'fruit': fox face, big eyes, small round ears, golden mantle. kind 'micro': pug nose, small eyes, tall ears.
import * as THREE from 'three';

export type BatPose = {
  pos: THREE.Vector3; yaw: number; pitch: number; roll: number;
  ph: number;          // flap phase (radians)
  amp: number;         // flap amplitude 0..1
  fold: number;        // 0 wings open .. 1 wrapped around the body (hanging)
  eyes: number;        // 0 shut .. 1 open
  glow: number;        // eye catchlight / shine 0..1
  headPitch: number;   // head tilt (radians, + lifts the face)
  headYaw: number;
  ears: number;        // ear glow 0..1 (listening)
};
export const pose = (p: Partial<BatPose> = {}): BatPose => ({pos: new THREE.Vector3(), yaw: 0, pitch: 0, roll: 0, ph: 0, amp: 0, fold: 1, eyes: 1, glow: 0,
  headPitch: 0, headYaw: 0, ears: 0, ...p});

const phys = (env: THREE.Texture, c: string, r: number, extra: Partial<THREE.MeshPhysicalMaterialParameters> = {}) =>
  new THREE.MeshPhysicalMaterial({color: c, roughness: r, clearcoat: 1, clearcoatRoughness: 0.14, envMap: env, envMapIntensity: 1.1, ...extra});
const Y = new THREE.Vector3(0, 1, 0);
const seg = (m: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3, r: number) => {
  const d = b.clone().sub(a), L = d.length();
  m.position.copy(a).add(b).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(Y, d.normalize());
  m.scale.set(r, L, r);
};
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

export const makeBat = (env: THREE.Texture, kind: 'fruit' | 'micro') => {
  const fruit = kind === 'fruit';
  const S = fruit ? 1.0 : 0.85;                      // wing span factor
  const fur = phys(env, fruit ? '#2b1c13' : '#2a201b', 0.38, {sheen: 1, sheenColor: new THREE.Color(fruit ? '#b07a3c' : '#8a6a4a'), sheenRoughness: 0.35});
  const mantle = phys(env, fruit ? '#5e3a18' : '#4a3426', 0.4, {sheen: 0.5, sheenColor: new THREE.Color('#d09050'), sheenRoughness: 0.4});
  const skin = phys(env, '#3a2418', 0.3);
  const headFur = phys(env, '#5a3a20', 0.36, {sheen: 1, sheenColor: new THREE.Color('#c08040'), sheenRoughness: 0.4});
  const memb = new THREE.MeshPhysicalMaterial({color: fruit ? '#3a2416' : '#33241b', roughness: 0.42, clearcoat: 0.8, clearcoatRoughness: 0.2, envMap: env, envMapIntensity: 0.9,
    side: THREE.DoubleSide, sheen: 0.5, sheenColor: new THREE.Color('#a0602a'), sheenRoughness: 0.6, emissive: new THREE.Color('#5a2a0c'), emissiveIntensity: 0.1});
  const eyeM = phys(env, '#020101', 0.02, {envMapIntensity: 0.5, clearcoatRoughness: 0.02, emissive: new THREE.Color('#ff9a2e'), emissiveIntensity: 0});
  const earGlow = new THREE.Color('#ffc070');
  const earM = phys(env, fruit ? '#3a2418' : '#4a2c1c', 0.32, {emissive: earGlow, emissiveIntensity: 0, side: THREE.DoubleSide});
  const shineM = new THREE.MeshBasicMaterial({color: '#fff2d8', toneMapped: false, transparent: true});

  const g = new THREE.Group();
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, parent: THREE.Object3D = g) => { const x = new THREE.Mesh(geo, m); parent.add(x); return x; };
  const sph = new THREE.SphereGeometry(1, 40, 28);

  // body
  const body = add(sph, fur); body.scale.set(0.15, 0.14, 0.3); body.position.set(0, 0, 0);
  const chest = add(sph, mantle); chest.scale.set(0.15, 0.13, 0.14); chest.position.set(0, 0.01, 0.2);
  // head group at the neck
  const head = new THREE.Group(); head.position.set(0, 0.03, 0.3); g.add(head);
  const skull = add(sph, fur, head); skull.scale.set(0.12, 0.11, 0.12); skull.position.set(0, 0, 0.08);
  const snout = add(sph, fruit ? headFur : skin, head);
  if (fruit) { snout.scale.set(0.06, 0.055, 0.11); snout.position.set(0, -0.025, 0.2); }
  else { snout.scale.set(0.06, 0.05, 0.05); snout.position.set(0, -0.02, 0.18); }
  const nose = add(sph, skin, head); nose.scale.set(0.028, 0.02, 0.018); nose.position.set(0, -0.012, fruit ? 0.305 : 0.225);
  // eyes: dark glossy balls; lids squash them shut; a white catchlight disc in front
  const eyeR = fruit ? 0.05 : 0.024;
  const eyes = [-1, 1].map((s) => {
    const pivot = new THREE.Group(); pivot.position.set((fruit ? 0.062 : 0.06) * s, 0.04, fruit ? 0.175 : 0.165); pivot.rotation.set(0, 0.3 * s, 0); head.add(pivot);
    const ball = add(sph, eyeM, pivot); ball.scale.setScalar(eyeR);
    const lid = add(sph, fur, pivot); lid.scale.set(eyeR * 1.12, eyeR * 1.12, eyeR * 0.6); lid.position.set(0, 0, -eyeR * 0.15);
    const shine = add(new THREE.CircleGeometry(1, 20), shineM, pivot); shine.scale.setScalar(eyeR * 0.22); shine.position.set(eyeR * 0.3, eyeR * 0.35, eyeR * 0.97);
    return {pivot, ball, lid, shine};
  });
  // ears: thin cones, tall for the micro bat
  const earGeo = new THREE.ConeGeometry(1, 1, 24, 1, true); earGeo.translate(0, 0.5, 0);
  const ears = [-1, 1].map((s) => {
    const e = add(earGeo, earM, head);
    if (fruit) { e.scale.set(0.035, 0.1, 0.02); e.position.set(0.07 * s, 0.07, 0.05); e.rotation.set(-0.3, 0, -0.45 * s); }
    else { e.scale.set(0.06, 0.22, 0.03); e.position.set(0.06 * s, 0.07, 0.06); e.rotation.set(-0.25, 0, -0.38 * s); }
    return e;
  });
  // legs / feet (point back along -z; hooked claws)
  const cap = new THREE.CylinderGeometry(1, 0.8, 1, 10);
  const boneGeo = new THREE.CylinderGeometry(1, 0.7, 1, 8);
  const legs = [-1, 1].map((s) => { const l = add(cap, skin); seg(l, V(0.07 * s, -0.02, -0.22), V(0.09 * s, -0.01, -0.4), 0.018);
    const foot = add(sph, skin); foot.scale.set(0.025, 0.018, 0.035); foot.position.set(0.09 * s, 0.01, -0.43); return l; });

  // wings: membrane rebuilt per frame; bones as thin capsules
  type W = {mesh: THREE.Mesh; bones: THREE.Mesh[]};
  const wings: W[] = [-1, 1].map(() => {
    const mesh = new THREE.Mesh(new THREE.BufferGeometry(), memb); g.add(mesh);
    const bones = Array.from({length: 7}, () => add(boneGeo, skin));
    return {mesh, bones};
  });
  // open-wing skeleton in wing space (x outward from the shoulder, z forward), and the folded one (tucked along the body)
  const OPEN = {sh: V(0, 0, 0), el: V(0.34, 0.02, -0.06), wr: V(0.62, 0.03, 0.12), th: V(0.67, 0.04, 0.17),
    f2: V(1.12, 0, 0.12), f3: V(1.26, -0.01, -0.14), f4: V(1.0, -0.02, -0.46), f5: V(0.62, -0.02, -0.52), hip: V(0.0, -0.01, -0.42)};
  // folded: the wings wrap round the belly like a cloak, tips meeting in front
  const FOLD = {sh: V(0, 0, 0), el: V(0.07, -0.09, -0.14), wr: V(0.03, -0.2, 0.1), th: V(0.0, -0.21, 0.15),
    f2: V(-0.07, -0.21, -0.02), f3: V(-0.1, -0.2, -0.18), f4: V(-0.08, -0.17, -0.32), f5: V(-0.03, -0.12, -0.4), hip: V(0.0, -0.05, -0.42)};
  const KEYS = ['sh', 'el', 'wr', 'th', 'f2', 'f3', 'f4', 'f5', 'hip'] as const;
  const SH = V(0.11, 0.04, 0.12);

  const wingPts = (s: number, p: BatPose) => {
    const pts: Record<string, THREE.Vector3> = {};
    const a = p.amp * (0.75 * Math.sin(p.ph)) + 0.08 * (1 - p.fold), b = p.amp * 0.45 * Math.sin(p.ph - 0.7);
    for (const k of KEYS) {
      const o = OPEN[k].clone(); o.x *= S; o.z *= S;
      const q = o.lerp(FOLD[k], p.fold);
      const th = a + b * Math.min(1, Math.max(0, (q.x - 0.5 * S) / (0.6 * S)));
      const x = q.x * Math.cos(th) - q.y * Math.sin(th), y = q.x * Math.sin(th) + q.y * Math.cos(th);
      pts[k] = V(SH.x * s + x * s, SH.y + y, SH.z + q.z);
    }
    return pts;
  };
  // membrane: fan around a centre point, scalloped trailing edges (midpoints sag toward the centre)
  const ORDER = ['el', 'wr', 'f2', 'f3', 'f4', 'f5', 'hip', 'sh'] as const;
  const buildWing = (w: W, s: number, p: BatPose) => {
    const P = wingPts(s, p);
    const c = P.el.clone().lerp(P.wr, 0.5).lerp(P.f4, 0.25);
    const ring: THREE.Vector3[] = [];
    for (let i = 0; i < ORDER.length; i++) {
      const a = P[ORDER[i]], b = P[ORDER[(i + 1) % ORDER.length]];
      const scal = ['f2', 'f3', 'f4', 'f5'].includes(ORDER[i]) || ORDER[i] === 'hip' ? 0.22 : 0;
      for (let j = 0; j < 6; j++) { const u = j / 6; const q = a.clone().lerp(b, u); const sag = scal * Math.sin(u * Math.PI); ring.push(q.lerp(c, sag)); }
    }
    const pos: number[] = [];
    for (let i = 0; i < ring.length; i++) { const a = ring[i], b = ring[(i + 1) % ring.length]; pos.push(c.x, c.y, c.z, a.x, a.y, a.z, b.x, b.y, b.z); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.computeVertexNormals();
    w.mesh.geometry.dispose(); w.mesh.geometry = geo;
    const bones: [string, string, number][] = [['sh', 'el', 0.02], ['el', 'wr', 0.017], ['wr', 'th', 0.012], ['wr', 'f2', 0.009], ['wr', 'f3', 0.009], ['wr', 'f4', 0.008], ['wr', 'f5', 0.008]];
    bones.forEach(([a, b, r], i) => seg(w.bones[i], P[a], P[b], r * (1 - 0.55 * p.fold)));
  };

  const update = (p: BatPose) => {
    g.position.copy(p.pos); g.rotation.set(p.pitch, p.yaw, p.roll, 'YXZ');
    head.rotation.set(-p.headPitch, p.headYaw, 0);
    buildWing(wings[0], -1, p); buildWing(wings[1], 1, p);
    eyes.forEach((e) => { e.lid.visible = p.eyes < 0.98; e.lid.scale.set(eyeR * 1.12, eyeR * 1.12 * (1 - 0.6 * p.eyes) , eyeR * (0.6 + 0.5 * (1 - p.eyes)));
      e.lid.position.set(0, eyeR * 0.9 * p.eyes, eyeR * 0.2 * (1 - p.eyes)); e.ball.scale.set(eyeR, eyeR * Math.max(0.15, p.eyes), eyeR);
      e.shine.visible = p.eyes > 0.5; shineM.opacity = Math.min(1, (p.eyes - 0.5) * 3); });
    eyeM.emissiveIntensity = 0.3 * p.glow;
    earM.emissiveIntensity = 0.8 * p.ears;
    // body breathes slightly; hanging bats hold still
    body.scale.set(0.15, 0.14, 0.3);
    legs.forEach(() => 0);
  };
  return {group: g, update, eyeR};
};
