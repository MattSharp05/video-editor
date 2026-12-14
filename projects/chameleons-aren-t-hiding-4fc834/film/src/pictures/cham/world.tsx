// The world of "Chameleons aren't hiding": a sunlit rainforest-edge canopy (a soft-focus leaf backdrop, leaf cards
// that sway, sun specks drifting), one mossy branch, and procedural chameleons: a lofted body (snout, casque, crest,
// laterally flattened trunk, curled tail) with eye turrets, mouth line and four gripping legs, rebuilt each frame
// from a pose. The skin colour is a shader driven by uniforms, so the flare (green -> yellow/orange, spreading from the
// head) animates. Plus the skin cutaway (a slab with a pigment layer and an iridophore cell holding the crystal grid).
// Colour meanings (one each, whole film):
//   signal (amber)     = the display: the flare on his skin, the redder reflected light (the wipe bar is the same amber)
//   leaf green         = calm / blending in
//   blue-green (cool)  = the rival
// Physical materials (bark, moss, skin, leaves) use literal colours: each line carries `lint-ok` (realistic-3d pack).
// Everything is drawn from the frame (no clocks, seeded random): textures once in useMemo, geometry per pose.
import React, {useEffect, useMemo} from 'react';
import * as THREE from 'three';
import {random} from 'remotion';
import {color} from '../../brand/tokens';

export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const k = clamp01(x); return k * k * (3 - 2 * k); };
/** 0 -> 1 over d seconds from s (seconds since a cue), eased. */
export const after = (s: number, d: number) => smooth(s / d);
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;

export const M = {
  bark: '#5a4632', barkDark: '#3a2c20', moss: '#6f8f2e', mossHi: '#9db84a', lichen: '#b9c79a', // lint-ok: physical materials
  calm: '#4f9b3a', calmBar: '#8cc860', calmStripe: '#d8efb8', belly: '#cfe3a0', // lint-ok: panther chameleon at rest
  hot: '#ffb547', hotBar: '#ff5a2a', hotStripe: '#fff0b0', hotHead: '#ffd25a', // lint-ok: flare (hot = signal token)
  rival: '#2f9a8c', rivalBar: '#7fd0c4', rivalStripe: '#d6f3ea', rivalHot: '#4fc0d8', rivalHotBar: '#2a6fd0', // lint-ok: the rival
  dwarf: '#7f9a68', dwarfBar: '#b4c79a', dwarfHot: '#ff8a5c', dwarfHotBar: '#e8407a', dwarfStripe: '#e9f2d0', // lint-ok: dwarf chameleon
  dark: '#3a3326', pale: '#a8d880', // lint-ok: warm-up dark, hiding pale
  pupil: '#0b0b0a', mouth: '#1f2a14', // lint-ok: eye and mouth
  leafA: '#3f7a2a', leafB: '#5e9a34', leafC: '#2c5a22', leafD: '#86b84a', // lint-ok: leaves
  sun: '#fff1d2', fill: '#d6f0b0', bounce: '#2f4a1c', cool: '#b8cce8', // lint-ok: light colours (warm sun, green sky fill, leaf bounce, dawn)
  pigment: '#e9c23a', cell: '#cfe3f0', tissue: '#3a1a22', // lint-ok: cutaway (yellow pigment, cell membrane, tissue)
  rayRest: '#3fd0c8', rayHot: '#ff7a2e', white: '#fffaf0', // lint-ok: reflected light at rest (blue-green) and excited (red-orange)
};
export const col = (hex: string) => new THREE.Color(hex);

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
};
const rgba = (hex: string, a: number) => { const c = col(hex); return `rgba(${Math.round(c.r * 255)},${Math.round(c.g * 255)},${Math.round(c.b * 255)},${a})`; };

// ───────── the rig: a group that sits on the stage camera at the middle of its push, so pictures are authored in
// camera space (x right, y up, -z away). The film's push or pan still moves the real camera, so depth gives parallax.
// D_SUBJ: the subject's distance; the backdrop stays nearer than where the stage's ground plane would show.
export const D_SUBJ = 4.3, D_BACK = 5.6;
export const Rig: React.FC<{cam: {pos: V3; look: V3}; children: React.ReactNode}> = ({cam, children}) => {
  const {pos, quat} = useMemo(() => {
    const d: V3 = [cam.pos[0] - cam.look[0], cam.pos[1] - cam.look[1], cam.pos[2] - cam.look[2]];
    const p = new THREE.Vector3(cam.look[0] + d[0] / 1.075, cam.look[1] + d[1] / 1.075, cam.look[2] + d[2] / 1.075);
    const m = new THREE.Matrix4().lookAt(p, new THREE.Vector3(...cam.look), new THREE.Vector3(0, 1, 0));
    return {pos: p, quat: new THREE.Quaternion().setFromRotationMatrix(m)};
  }, [cam]);
  return <group position={pos} quaternion={quat}>{children}</group>;
};
/** px on the 1080x1920 canvas -> rig-space metres at depth d (stage fov 35). */
export const pxToRig = (x: number, y: number, d: number): [number, number] => {
  const half = d * Math.tan((17.5 * Math.PI) / 180);
  return [((x - 540) / 960) * half, (-(y - 960) / 960) * half];
};

// ───────── lights: warm sun from upper left behind the camera, green sky fill, leaf bounce (the stage adds its key)
export const CanopyLight: React.FC<{k?: number; cool?: number; sun?: number}> = ({k = 1, cool = 0, sun = 1}) => {
  const sc = useMemo(() => col(M.sun), []), cc = useMemo(() => col(M.cool), []);
  const s = sc.clone().lerp(cc, cool);
  return (
    <>
      <directionalLight position={[-6, 7, 9]} intensity={1.6 * k * sun} color={s} />
      <hemisphereLight args={[M.fill, M.bounce, 0.6 * k]} />
    </>
  );
};

// ───────── the canopy backdrop: a soft-focus wall of leaves and sun dapples (no depth of field in the kit)
const useBackdrop = (seed: string, mood: 'day' | 'tissue') => useMemo(() => canvasTex(540, 960, (g) => {
  if (mood === 'tissue') {
    const gr = g.createLinearGradient(0, 0, 0, 960); gr.addColorStop(0, '#2a1218'); gr.addColorStop(1, '#120609'); // lint-ok: inside the skin
    g.fillStyle = gr; g.fillRect(0, 0, 540, 960);
    g.filter = 'blur(14px)'; // lint-ok: canvas blur (soft focus)
    for (let i = 0; i < 70; i++) {
      g.fillStyle = rgba(i % 3 ? M.tissue : '#5a2a30', 0.35 + 0.4 * random(`${seed}a${i}`)); // lint-ok: tissue blobs
      g.beginPath(); g.ellipse(random(`${seed}x${i}`) * 540, random(`${seed}y${i}`) * 960, 20 + 60 * random(`${seed}r${i}`), 14 + 40 * random(`${seed}q${i}`), random(`${seed}o${i}`) * 3, 0, Math.PI * 2); g.fill();
    }
    return;
  }
  const gr = g.createLinearGradient(0, 0, 0, 960);
  gr.addColorStop(0, '#6f9a48'); gr.addColorStop(0.35, '#3d6a2a'); gr.addColorStop(1, '#1d3a16'); // lint-ok: canopy depth
  g.fillStyle = gr; g.fillRect(0, 0, 540, 960);
  g.filter = 'blur(10px)'; // lint-ok: canvas blur (soft focus)
  const leaves = [M.leafA, M.leafB, M.leafC, M.leafD];
  for (let i = 0; i < 260; i++) {
    const x = random(`${seed}x${i}`) * 560 - 10, y = random(`${seed}y${i}`) * 980 - 10;
    g.fillStyle = rgba(leaves[i % 4], 0.35 + 0.45 * random(`${seed}a${i}`));
    g.beginPath(); g.ellipse(x, y, 14 + 34 * random(`${seed}r${i}`), 7 + 16 * random(`${seed}q${i}`), random(`${seed}o${i}`) * 3, 0, Math.PI * 2); g.fill();
  }
  g.filter = 'blur(5px)'; // lint-ok: canvas blur (soft focus)
  for (let i = 0; i < 46; i++) { // sun dapples (bokeh), more toward the top
    const x = random(`${seed}bx${i}`) * 540, y = Math.pow(random(`${seed}by${i}`), 1.6) * 900;
    g.fillStyle = rgba(i % 3 ? '#e8f5b0' : '#fff6d0', 0.25 + 0.35 * random(`${seed}ba${i}`)); // lint-ok: sun dapples
    g.beginPath(); g.arc(x, y, 5 + 14 * random(`${seed}br${i}`), 0, Math.PI * 2); g.fill();
  }
}), [seed, mood]);

/** The backdrop at D_BACK in rig space; `tint` multiplies it (dawn: cool and dim). */
export const Backdrop: React.FC<{seed?: string; mood?: 'day' | 'tissue'; tint?: string; k?: number; t: number}> = ({seed = 'bg', mood = 'day', tint = '#ffffff', k = 1, t}) => { // lint-ok: neutral tint
  const tex = useBackdrop(seed, mood);
  const c = col(tint).multiplyScalar(k);
  return (
    <mesh position={[Math.sin(t * 0.21) * 0.03, Math.cos(t * 0.17) * 0.02, -D_BACK]} renderOrder={-10}>
      <planeGeometry args={[2.9, 4.6]} />
      <meshBasicMaterial map={tex} color={c} toneMapped={false} fog={false} />
    </mesh>
  );
};

// ───────── leaf cards: a leaf texture with alpha test, instanced, swaying (the stage's fog doesn't reach them)
const useLeafTex = (blur: number) => useMemo(() => canvasTex(128, 256, (g) => {
  g.filter = blur ? `blur(${blur}px)` : 'none';
  g.fillStyle = '#ffffff'; // lint-ok: leaf mask (colour comes from the instance)
  g.beginPath(); g.moveTo(64, 6);
  g.bezierCurveTo(124, 70, 118, 190, 64, 250); g.bezierCurveTo(10, 190, 4, 70, 64, 6); g.fill();
  if (!blur) { g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 3; g.beginPath(); g.moveTo(64, 20); g.lineTo(64, 240); g.stroke(); // lint-ok: midrib
    g.lineWidth = 1.5; for (let i = 0; i < 7; i++) { const y = 50 + i * 26; g.beginPath(); g.moveTo(64, y); g.lineTo(30, y - 22); g.moveTo(64, y); g.lineTo(98, y - 22); g.stroke(); } }
}), [blur]);

type LeafSpec = {p: V3; s: number; rz: number; ry: number; c: string};
/** Leaves at the given rig-space positions; sway is frame-driven. */
export const Leaves: React.FC<{leaves: LeafSpec[]; t: number; soft?: boolean; seed: string; gust?: number}> = ({leaves, t, soft = false, seed, gust = 1}) => {
  const tex = useLeafTex(soft ? 6 : 0);
  const geo = useMemo(() => { const g = new THREE.PlaneGeometry(0.5, 1); g.translate(0, 0.5, 0); return g; }, []);
  const mat = useMemo(() => new THREE.MeshLambertMaterial({map: tex, alphaTest: soft ? 0 : 0.5, transparent: soft, side: THREE.DoubleSide, depthWrite: !soft, fog: false}), [tex, soft]);
  const mesh = useMemo(() => { const m = new THREE.InstancedMesh(geo, mat, leaves.length); m.frustumCulled = false; return m; }, [geo, mat, leaves.length]);
  const o = useMemo(() => new THREE.Object3D(), []);
  leaves.forEach((l, i) => {
    const ph = random(`${seed}${i}`) * 6.28;
    o.position.set(...l.p);
    o.rotation.set(0.25 * Math.sin(t * 0.9 + ph) * gust, l.ry + 0.2 * Math.sin(t * 0.7 + ph * 1.3) * gust, l.rz + 0.1 * Math.sin(t * 1.1 + ph) * gust);
    o.scale.setScalar(l.s); o.updateMatrix(); mesh.setMatrixAt(i, o.matrix); mesh.setColorAt(i, col(l.c));
  });
  mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  return <primitive object={mesh} />;
};
/** A seeded cloud of leaves in a rig-space box, keeping a hole free around the subject (hole: [x, y, rx, ry]). */
export const leafCloud = (seed: string, n: number, box: [number, number, number, number, number, number], size: [number, number], hole?: [number, number, number, number]): LeafSpec[] => {
  const out: LeafSpec[] = []; const cs = [M.leafA, M.leafB, M.leafC, M.leafD];
  for (let i = 0; out.length < n && i < n * 8; i++) {
    const x = mix(box[0], box[1], random(`${seed}x${i}`)), y = mix(box[2], box[3], random(`${seed}y${i}`)), z = mix(box[4], box[5], random(`${seed}z${i}`));
    if (hole && ((x - hole[0]) / hole[2]) ** 2 + ((y - hole[1]) / hole[3]) ** 2 < 1) continue;
    out.push({p: [x, y, z], s: mix(size[0], size[1], random(`${seed}s${i}`)), rz: (random(`${seed}r${i}`) - 0.5) * 3.2, ry: (random(`${seed}q${i}`) - 0.5) * 1.6, c: cs[i % 4]});
  }
  return out;
};

/** Sun specks drifting in the light (many small movers at a different scale from the animals). */
export const Specks: React.FC<{t: number; n?: number; seed?: string; d?: [number, number]}> = ({t, n = 70, seed = 'sp', d = [3.2, 5.2]}) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry(), a = new Float32Array(n * 3);
    g.setAttribute('position', new THREE.BufferAttribute(a, 3)); return g;
  }, [n]);
  const a = geo.attributes.position.array as Float32Array;
  for (let i = 0; i < n; i++) {
    const z = -mix(d[0], d[1], random(`${seed}z${i}`)), half = -z * 0.32;
    const y0 = random(`${seed}y${i}`), sp = 0.02 + 0.04 * random(`${seed}v${i}`);
    a[i * 3] = (random(`${seed}x${i}`) - 0.5) * 1.2 * half + 0.05 * Math.sin(t * 0.8 + i);
    a[i * 3 + 1] = (((y0 + t * sp) % 1) - 0.5) * 2 * half;
    a[i * 3 + 2] = z;
  }
  geo.attributes.position.needsUpdate = true;
  return <points geometry={geo} frustumCulled={false}><pointsMaterial color={M.white} size={0.012} transparent opacity={0.55} depthWrite={false} fog={false} toneMapped={false} /></points>;
};

// ───────── the mossy branch: a knobbly tube along x (top surface at y = 0 near x = 0), bark with moss on top
export const BRANCH_R = 0.016;
const branchY = (x: number) => -BRANCH_R + 0.03 * Math.sin(x * 2.1) * Math.min(1, Math.abs(x) * 1.2);
export const branchTop = (x: number) => branchY(x) + BRANCH_R;
export const Branch: React.FC<{x0?: number; x1?: number; seed?: string; r?: number}> = ({x0 = -1.2, x1 = 1.2, seed = 'br', r = BRANCH_R}) => {
  const geo = useMemo(() => {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 40; i++) { const x = mix(x0, x1, i / 40); pts.push(new THREE.Vector3(x, branchY(x) + BRANCH_R - r, 0.004 * Math.sin(x * 5))); }
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 240, r, 18, false);
    const pos = g.attributes.position, nor = g.attributes.normal, cols = new Float32Array(pos.count * 3);
    const bark = col(M.bark), dark = col(M.barkDark), moss = col(M.moss), mossHi = col(M.mossHi), lich = col(M.lichen);
    const v = new THREE.Vector3(), n = new THREE.Vector3(), c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i); n.fromBufferAttribute(nor, i);
      const h1 = Math.sin(v.x * 61 + 1.3) * Math.sin(v.x * 23 + n.z * 4) , h2 = Math.sin(v.x * 173 + n.y * 9) * 0.5;
      const knob = 0.12 * h1 + 0.06 * h2 + 0.05 * Math.sin(v.x * 400 + n.z * 20);
      v.addScaledVector(n, r * knob * 0.35); pos.setXYZ(i, v.x, v.y, v.z);
      c.copy(bark).lerp(dark, 0.5 + 0.5 * Math.sin(v.x * 300 + n.z * 30) * Math.sin(n.y * 12));
      const top = clamp01((n.y - 0.15 + 0.25 * h1) / 0.5);
      c.lerp(moss, top * 0.95); if (top > 0.6) c.lerp(mossHi, 0.4 * (0.5 + 0.5 * Math.sin(v.x * 211 + n.z * 13)));
      if (Math.sin(v.x * 37 + 2) > 0.85 && n.y < 0.3) c.lerp(lich, 0.5);
      cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b;
    }
    g.setAttribute('color', new THREE.BufferAttribute(cols, 3)); g.computeVertexNormals();
    return g;
  }, [x0, x1, r]);
  useEffect(() => () => geo.dispose(), [geo]);
  void seed;
  return <mesh geometry={geo}><meshStandardMaterial vertexColors roughness={0.92} fog={false} /></mesh>;
};
/** A side twig (dwarf scene): a thin knobbly tube between two points. */
export const Twig: React.FC<{a: V3; b: V3; r?: number}> = ({a, b, r = 0.007}) => {
  const geo = useMemo(() => {
    const mid = new THREE.Vector3((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.01, (a[2] + b[2]) / 2);
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(...a), mid, new THREE.Vector3(...b)]), 60, r, 10, false);
  }, [a, b, r]);
  useEffect(() => () => geo.dispose(), [geo]);
  return <mesh geometry={geo}><meshStandardMaterial color={M.bark} roughness={0.9} fog={false} /></mesh>;
};

// ───────── the chameleon
export type Look = {base: string; bar: string; stripe: string; hot: string; hotBar: string; hotStripe: string; belly: string};
export const LOOK: Record<'male' | 'rival' | 'dwarf', Look> = {
  male: {base: M.calm, bar: M.calmBar, stripe: M.calmStripe, hot: M.hot, hotBar: M.hotBar, hotStripe: M.hotStripe, belly: M.belly},
  rival: {base: M.rival, bar: M.rivalBar, stripe: M.rivalStripe, hot: M.rivalHot, hotBar: M.rivalHotBar, hotStripe: M.rivalStripe, belly: M.rivalStripe},
  dwarf: {base: M.dwarf, bar: M.dwarfBar, stripe: M.dwarfStripe, hot: M.dwarfHot, hotBar: M.dwarfHotBar, hotStripe: M.white, belly: M.dwarfStripe},
};
export type Pose = {
  flare: number;   // 0 calm .. 1 full display colour
  front: number;   // how far the flare has spread from the snout (0..1.2 of the body length)
  dark: number;    // warm-up darkening 0..1
  pale: number;    // hiding pale 0..1
  lift: number;    // display posture: casque up, body flattened and taller 0..1
  curl: number;    // tail curl 0 loose .. 1 tight
  walk: number;    // distance walked along the branch (m), drives the feet
  breathe: number; // t, for the breathing and the eyes
  eye: number;     // eye turn -1..1 (toward camera +)
  head: number;    // head turn toward camera 0..1 (small yaw)
};
export const POSE0: Pose = {flare: 0, front: 0, dark: 0, pale: 0, lift: 0, curl: 0.7, walk: 0, breathe: 0, eye: 0, head: 0};

// profile along the body by distance from the snout (m): half-height, half-width, crest
const PROFILE: Record<'panther' | 'dwarf', [number, number, number, number][]> = {
  panther: [[0, 0.001, 0.001, 0], [0.006, 0.008, 0.007, 0], [0.018, 0.013, 0.011, 0.002], [0.034, 0.017, 0.015, 0.006], [0.048, 0.018, 0.016, 0.013],
    [0.058, 0.016, 0.013, 0.004], [0.07, 0.022, 0.014, 0.003], [0.12, 0.033, 0.016, 0.005], [0.17, 0.03, 0.015, 0.004], [0.205, 0.021, 0.012, 0.003],
    [0.235, 0.013, 0.009, 0.002], [0.32, 0.007, 0.006, 0.001], [0.45, 0.0015, 0.0015, 0]],
  dwarf: [[0, 0.001, 0.001, 0], [0.005, 0.008, 0.007, 0], [0.016, 0.014, 0.011, 0.004], [0.03, 0.018, 0.014, 0.012], [0.042, 0.019, 0.014, 0.02],
    [0.05, 0.016, 0.012, 0.006], [0.062, 0.024, 0.014, 0.008], [0.1, 0.03, 0.015, 0.009], [0.14, 0.024, 0.013, 0.007], [0.165, 0.014, 0.009, 0.004],
    [0.22, 0.007, 0.006, 0.002], [0.3, 0.0015, 0.0015, 0]],
};
const profAt = (kind: 'panther' | 'dwarf', s: number, L: number) => {
  const P = PROFILE[kind], last = P[P.length - 1][0];
  const sn = s * (last / L) > P[P.length - 2][0] ? s * (last / L) : s; // stretch only the tail tip to the real length
  for (let i = 1; i < P.length; i++) if (sn <= P[i][0] || i === P.length - 1) {
    const a = P[i - 1], b = P[i], k = smooth((sn - a[0]) / Math.max(1e-6, b[0] - a[0]));
    return [mix(a[1], b[1], k), mix(a[2], b[2], k), mix(a[3], b[3], k)] as const;
  }
  return [0.001, 0.001, 0] as const;
};

const spinePoints = (kind: 'panther' | 'dwarf', p: Pose): THREE.Vector3[] => {
  const hl = p.lift, br = 0.0015 * Math.sin(p.breathe * 2.4);
  const k = kind === 'dwarf' ? 0.72 : 1; // the dwarf is shorter in the body
  const head: [number, number][] = [[0.128, 0.05 + 0.022 * hl], [0.104, 0.057 + 0.016 * hl], [0.08, 0.062 + 0.009 * hl], [0.058, 0.06 + br]];
  const body: [number, number][] = [[0.02, 0.066 + br], [-0.03, 0.07 + br + 0.006 * hl], [-0.075, 0.064 + br], [-0.1, 0.054], [-0.124, 0.04]];
  const pts = [...head, ...body].map(([x, y]) => new THREE.Vector3(x * k + (kind === 'dwarf' ? 0.02 : 0), y * (kind === 'dwarf' ? 0.9 : 1), 0));
  // the tail: down the near side of the branch, then a spiral (curl tightens it)
  const tx = -0.124 * k, cx = tx + 0.004, cy = -0.062, z = 0.026;
  pts.push(new THREE.Vector3(tx - 0.018, 0.018, 0.012), new THREE.Vector3(tx - 0.024, -0.012, z), new THREE.Vector3(tx - 0.018, -0.04, z));
  const turns = 1.1 + 0.6 * p.curl, r0 = 0.03 - 0.008 * p.curl;
  for (let i = 1; i <= 14; i++) {
    const f = i / 14, a = Math.PI * 1.15 + f * turns * Math.PI * 2, r = r0 * (1 - 0.82 * f);
    pts.push(new THREE.Vector3(cx + Math.cos(a) * r, cy + 0.012 + Math.sin(a) * r * 0.95, z));
  }
  return pts;
};

const RING = 30, ALONG = 170;
/** The lofted body for a pose: positions, normals, and per-vertex aS (along, 0 snout .. 1 tail tip), aC (cos: top 1,
 *  belly -1), aN (sin: side). Returns the frames needed to attach eyes, mouth and legs. */
const buildBody = (kind: 'panther' | 'dwarf', p: Pose, geo: THREE.BufferGeometry) => {
  const curve = new THREE.CatmullRomCurve3(spinePoints(kind, p), false, 'centripetal');
  const L = curve.getLength();
  const pos = geo.attributes.position.array as Float32Array, aS = geo.attributes.aS.array as Float32Array;
  const aC = geo.attributes.aC.array as Float32Array, aN = geo.attributes.aN.array as Float32Array;
  const frames: {c: THREE.Vector3; n: THREE.Vector3; b: THREE.Vector3; h: number; w: number}[] = [];
  const Z = new THREE.Vector3(0, 0, 1);
  const flat = kind === 'dwarf' ? 0.8 : 1;
  for (let i = 0; i <= ALONG; i++) {
    const u = i / ALONG, s = u * L;
    const c = curve.getPointAt(u), tng = curve.getTangentAt(u);
    const n = new THREE.Vector3().crossVectors(tng, Z).normalize(); // up along the body (the curve runs snout -> tail, -x)
    const b = new THREE.Vector3().crossVectors(n, tng).normalize(); // +z: the near (camera) side
    let [h, w, crest] = profAt(kind, s, L);
    const body = smooth((s - 0.06) / 0.03) * (1 - smooth((s - 0.22) / 0.04));
    h *= 1 + 0.16 * p.lift * body; w *= (1 - 0.3 * p.lift * body) * flat;
    frames.push({c, n, b, h, w});
    for (let j = 0; j <= RING; j++) {
      const th = (j / RING) * Math.PI * 2, ct = Math.cos(th), st = Math.sin(th);
      let vy = h * ct * (ct < 0 ? 0.86 : 1) + crest * Math.pow(Math.max(0, ct), 10) * (kind === 'dwarf' ? 0.6 + 0.4 * Math.abs(Math.sin(s * 260)) : 1);
      const vx = w * st * (1 - 0.1 * Math.pow(Math.max(0, ct), 3));
      vy += 0.0006 * Math.sin(s * 900) * Math.sin(th * 24); // fine tubercles
      const k = (i * (RING + 1) + j);
      pos[k * 3] = c.x + n.x * vy + b.x * vx; pos[k * 3 + 1] = c.y + n.y * vy + b.y * vx; pos[k * 3 + 2] = c.z + n.z * vy + b.z * vx;
      aS[k] = u; aC[k] = ct; aN[k] = st;
    }
  }
  geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
  return {frames, L};
};
const makeBodyGeo = () => {
  const g = new THREE.BufferGeometry(), n = (ALONG + 1) * (RING + 1);
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('aS', new THREE.BufferAttribute(new Float32Array(n), 1));
  g.setAttribute('aC', new THREE.BufferAttribute(new Float32Array(n), 1));
  g.setAttribute('aN', new THREE.BufferAttribute(new Float32Array(n), 1));
  const idx: number[] = [];
  for (let i = 0; i < ALONG; i++) for (let j = 0; j < RING; j++) {
    const a = i * (RING + 1) + j, b = a + RING + 1;
    idx.push(a, b, a + 1, b, b + 1, a + 1);
  }
  g.setIndex(idx); return g;
};

/** The skin: three's standard material with the colour computed per fragment from uniforms (three.md: prefixed
 *  uniforms, keep the vec4 declaration). */
const makeSkin = (look: Look) => {
  const u = {
    uFl: {value: 0}, uFr: {value: 0}, uDk: {value: 0}, uPl: {value: 0},
    uBase: {value: col(look.base)}, uBar: {value: col(look.bar)}, uStr: {value: col(look.stripe)},
    uHot: {value: col(look.hot)}, uHBar: {value: col(look.hotBar)}, uHStr: {value: col(look.hotStripe)}, uBel: {value: col(look.belly)},
    uDkC: {value: col(M.dark)}, uPlC: {value: col(M.pale)},
  };
  const m = new THREE.MeshStandardMaterial({roughness: 0.55, metalness: 0, fog: false});
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aS; attribute float aC; attribute float aN; varying float vS; varying float vC; varying float vN;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvS = aS; vC = aC; vN = aN;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
uniform float uFl; uniform float uFr; uniform float uDk; uniform float uPl;
uniform vec3 uBase; uniform vec3 uBar; uniform vec3 uStr; uniform vec3 uHot; uniform vec3 uHBar; uniform vec3 uHStr; uniform vec3 uBel; uniform vec3 uDkC; uniform vec3 uPlC;
varying float vS; varying float vC; varying float vN;
float skHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }`)
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );', `
float skHot = uFl * (1.0 - smoothstep(uFr - 0.1, uFr + 0.02, vS));
float skBody = smoothstep(0.12, 0.17, vS) * (1.0 - smoothstep(0.48, 0.58, vS));
float skBars = skBody * smoothstep(0.25, 0.75, 0.5 + 0.5 * sin(vS * 6.2831 * 11.0)) * smoothstep(0.15, 0.6, abs(vN));
float skStripe = smoothstep(0.08, 0.5, vS) * (1.0 - smoothstep(0.55, 0.7, vS)) * (1.0 - smoothstep(0.05, 0.16, abs(vC + 0.38)));
float skBelly = smoothstep(-0.6, -0.92, vC) * (1.0 - smoothstep(0.55, 0.7, vS));
float skN = skHash(floor(vec2(vS * 520.0, atan(vC, vN) * 22.0)));
vec3 skCalm = mix(mix(uBase, uBar, skBars * 0.7), uStr, skStripe * 0.85);
vec3 skHotC = mix(mix(uHot, uHBar, skBars), uHStr, skStripe * 0.7);
vec3 skCol = mix(skCalm, skHotC, skHot);
skCol = mix(skCol, uBel, skBelly * 0.55);
skCol *= 0.82 + 0.3 * skN;
skCol = mix(skCol, uDkC * (0.8 + 0.3 * skN), uDk * 0.85);
skCol = mix(skCol, uPlC, uPl * 0.45);
vec3 skGlow = skHotC * skHot * 0.22;
vec4 diffuseColor = vec4( skCol, opacity );`)
      .replace('vec3 totalEmissiveRadiance = emissive;', 'vec3 totalEmissiveRadiance = emissive + skGlow;');
  };
  return {m, u};
};
/** CPU colour of the skin at an along-body point (eyes, legs): the shader's calm/hot mix without the pattern. */
const skinAt = (look: Look, p: Pose, s: number) => {
  const hot = p.flare * (1 - smooth((s - (p.front - 0.1)) / 0.12));
  const c = col(look.base).lerp(col(s < 0.12 ? look.hot : look.hot), hot);
  c.lerp(col(M.dark), p.dark * 0.85).lerp(col(M.pale), p.pale * 0.45);
  return c;
};

const tube = (pts: THREE.Vector3[], r: number, seg = 16) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), seg, r, 8, false);

/** A chameleon standing on the branch (feet on y = branchTop(x)), facing +x (dir -1: facing -x). */
export const Chameleon: React.FC<{pose: Pose; look?: Look; kind?: 'panther' | 'dwarf'; at?: V3; dir?: 1 | -1; scale?: number; onBranch?: (x: number) => number; br?: number}> = (
  {pose, look = LOOK.male, kind = 'panther', at = [0, 0, 0], dir = 1, scale = 1, onBranch = branchTop, br = BRANCH_R}) => {
  const geo = useMemo(makeBodyGeo, []);
  const skin = useMemo(() => makeSkin(look), [look]);
  const limbMat = useMemo(() => new THREE.MeshStandardMaterial({roughness: 0.6, fog: false}), []);
  const eyeMat = useMemo(() => new THREE.MeshStandardMaterial({roughness: 0.5, fog: false}), []);
  useEffect(() => () => { geo.dispose(); skin.m.dispose(); limbMat.dispose(); eyeMat.dispose(); }, [geo, skin, limbMat, eyeMat]);
  const {frames, L} = buildBody(kind, pose, geo);
  skin.u.uFl.value = pose.flare; skin.u.uFr.value = pose.front; skin.u.uDk.value = pose.dark; skin.u.uPl.value = pose.pale;
  limbMat.color.copy(skinAt(look, pose, 0.3)).multiplyScalar(0.92);
  eyeMat.color.copy(skinAt(look, pose, 0.08));
  const fAt = (s: number) => frames[Math.round(clamp01(s / L) * ALONG)];
  // eyes: turrets on both sides of the head, pupils turning (eye roll)
  const ef = fAt(0.026 * (kind === 'dwarf' ? 0.9 : 1));
  const eyes = [1, -1].map((side) => {
    const c = ef.c.clone().addScaledVector(ef.n, ef.h * 0.28).addScaledVector(ef.b, side * ef.w * 0.86);
    const yaw = 0.6 * Math.sin(pose.breathe * 0.9 + side) + 0.5 * pose.eye, pitch = 0.3 * Math.sin(pose.breathe * 0.6 + 2 * side);
    const d = new THREE.Vector3(0.45 + 0.5 * Math.cos(yaw), 0.4 * pitch, side * (0.7 + 0.3 * Math.sin(yaw))).normalize();
    return {c, d};
  });
  // mouth line on the near side
  const mpts: THREE.Vector3[] = [];
  for (let i = 0; i <= 8; i++) { const f = fAt(0.003 + (0.03 * i) / 8); mpts.push(f.c.clone().addScaledVector(f.n, -f.h * 0.22).addScaledVector(f.b, f.w * 0.97)); }
  const mouthGeo = tube(mpts, 0.0009, 12);
  // legs: shoulder and hip under the body, elbows out to the side, feet clamped around the branch
  const legs: {g: THREE.BufferGeometry; foot: THREE.BufferGeometry}[] = [];
  const stride = 0.05;
  const legDefs = [{s: 0.075, side: 1, ph: 0, fwd: 0.018}, {s: 0.075, side: -1, ph: 0.5, fwd: 0.018}, {s: 0.205, side: 1, ph: 0.5, fwd: -0.012}, {s: 0.205, side: -1, ph: 0, fwd: -0.012}];
  const sk = kind === 'dwarf' ? 0.75 : 1;
  for (const lg of legDefs) {
    const f = fAt(lg.s * sk);
    const sh = f.c.clone().addScaledVector(f.n, -f.h * 0.45).addScaledVector(f.b, lg.side * f.w * 0.75);
    const c = pose.walk / stride + lg.ph, fr = c - Math.floor(c);
    const swing = fr > 0.7 ? smooth((fr - 0.7) / 0.3) : 0;
    const footX = sh.x + lg.fwd + stride * (Math.floor(c) + swing - c + 0.5) * (pose.walk === 0 ? 0 : 1);
    const lift = fr > 0.7 ? 0.012 * Math.sin(Math.PI * (fr - 0.7) / 0.3) : 0;
    const by = onBranch(at[0] + dir * footX * scale) - onBranch(at[0]);
    const top = by / scale - br;
    const wrist = new THREE.Vector3(footX, top + br * 0.95 + lift + 0.004, lg.side * 0.006);
    const elbow = new THREE.Vector3((sh.x + footX) / 2 + lg.fwd * 0.4, (sh.y + wrist.y) / 2 + 0.004, lg.side * (f.w + 0.016));
    const g = tube([sh, elbow, wrist], 0.0048 * (kind === 'dwarf' ? 0.85 : 1), 14);
    const arc: THREE.Vector3[] = [];
    for (let i = 0; i <= 6; i++) { const a = -0.2 + (i / 6) * 1.9; arc.push(new THREE.Vector3(footX + 0.002 * Math.sin(i), top + (br + 0.0035) * Math.cos(a) + lift, lg.side * (br + 0.0035) * Math.sin(a))); }
    legs.push({g, foot: tube(arc, 0.0034, 10)});
  }
  useEffect(() => () => { mouthGeo.dispose(); legs.forEach((l) => { l.g.dispose(); l.foot.dispose(); }); });
  const headTurn = 0.25 * pose.head;
  return (
    <group position={at} scale={[scale * dir, scale, scale * dir]}>
      <group rotation={[0, headTurn * 0.15, 0]}>
        <mesh geometry={geo} material={skin.m} />
        <mesh geometry={mouthGeo}><meshStandardMaterial color={M.mouth} roughness={0.7} fog={false} /></mesh>
        {eyes.map((e, i) => (
          <group key={i} position={e.c}>
            <mesh material={eyeMat}><sphereGeometry args={[0.0088 * (kind === 'dwarf' ? 0.9 : 1), 20, 14]} /></mesh>
            <mesh position={e.d.clone().multiplyScalar(0.0082)}><sphereGeometry args={[0.0024, 12, 8]} /><meshStandardMaterial color={M.pupil} roughness={0.15} fog={false} /></mesh>
          </group>
        ))}
        {legs.map((l, i) => <React.Fragment key={i}><mesh geometry={l.g} material={limbMat} /><mesh geometry={l.foot} material={limbMat} /></React.Fragment>)}
      </group>
    </group>
  );
};

// ───────── the skin cutaway: a slab of skin (surface, yellow pigment layer), one iridophore cell with its crystal grid,
// a white ray in and the reflected ray out (its colour from the spacing), photons travelling along both.
const NX = 7, NY = 5, NZ = 3;
export const reflectedColor = (spread: number) => col(M.rayRest).lerp(col(M.rayHot), smooth(spread));
export const Cutaway: React.FC<{t: number; spread: number; glint: number; ray: number}> = ({t, spread, glint, ray}) => {
  const cryGeo = useMemo(() => { const g = new THREE.OctahedronGeometry(0.03, 0); g.scale(1.25, 0.42, 1); return g; }, []);
  const cryMat = useMemo(() => new THREE.MeshStandardMaterial({color: M.white, metalness: 0.55, roughness: 0.18, fog: false}), []);
  const cry = useMemo(() => { const m = new THREE.InstancedMesh(cryGeo, cryMat, NX * NY * NZ); m.frustumCulled = false; return m; }, [cryGeo, cryMat]);
  const o = useMemo(() => new THREE.Object3D(), []);
  const refl = reflectedColor(spread);
  const a = 0.085 * (1 + 0.43 * smooth(spread)); // spacing grows (at rest ~30% smaller: F06)
  let k = 0;
  for (let ix = 0; ix < NX; ix++) for (let iy = 0; iy < NY; iy++) for (let iz = 0; iz < NZ; iz++) {
    const jx = 0.004 * Math.sin(t * 1.7 + k), jy = 0.003 * Math.sin(t * 2.1 + k * 1.3);
    o.position.set((ix - (NX - 1) / 2) * a + jx, (iy - (NY - 1) / 2) * a * 0.8 + jy, (iz - (NZ - 1) / 2) * a * 0.9);
    o.rotation.set(0.15 * Math.sin(t + k), 0.3 + 0.1 * Math.sin(t * 0.7 + k * 0.5), 0); o.updateMatrix(); cry.setMatrixAt(k, o.matrix);
    const tw = 0.5 + 0.5 * Math.sin(t * 3 + k * 2.3);
    cry.setColorAt(k, col(M.white).lerp(refl, 0.55 + 0.25 * tw).multiplyScalar(0.8 + 0.5 * glint * tw)); k++;
  }
  cry.instanceMatrix.needsUpdate = true; if (cry.instanceColor) cry.instanceColor.needsUpdate = true;
  cryMat.emissive.copy(refl).multiplyScalar(0.25 + 0.35 * glint);
  const surf = col(M.calm).lerp(col(M.hot), smooth(spread));
  // rays: in from the upper left, out to the upper right; photons travel along both
  const hit = new THREE.Vector3(0, 0.12, 0.2), from = new THREE.Vector3(-0.6, 0.86, 0.35), to = new THREE.Vector3(0.52, 0.88, 0.35);
  const beam = (p0: THREE.Vector3, p1: THREE.Vector3) => {
    const d = p1.clone().sub(p0), len = d.length(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
    return {mid: p0.clone().add(p1).multiplyScalar(0.5), len, q};
  };
  const bi = beam(from, hit), bo = beam(hit, to);
  const photons: {p: THREE.Vector3; c: THREE.Color}[] = [];
  for (let i = 0; i < 6; i++) {
    const f = (t * 0.55 + i / 6) % 1;
    photons.push({p: from.clone().lerp(hit, f), c: col(M.white)});
    photons.push({p: hit.clone().lerp(to, f), c: refl});
  }
  return (
    <group>
      {/* skin surface and the yellow pigment layer, cut open at the front */}
      <mesh position={[0, 0.6, 0]}><boxGeometry args={[1.5, 0.07, 0.75]} /><meshStandardMaterial color={surf} roughness={0.5} fog={false} /></mesh>
      <mesh position={[0, 0.5, 0]}><boxGeometry args={[1.48, 0.13, 0.73]} /><meshStandardMaterial color={M.pigment} roughness={0.6} transparent opacity={0.85} fog={false} /></mesh>
      {/* the iridophore cell: a translucent membrane around the grid */}
      <mesh position={[0, 0.06, 0]} renderOrder={2}><boxGeometry args={[1.42, 0.72, 0.7]} /><meshPhysicalMaterial color={M.cell} roughness={0.3} transparent opacity={0.16} depthWrite={false} fog={false} /></mesh>
      <mesh position={[0, 0.06, 0]}><boxGeometry args={[1.44, 0.74, 0.72]} /><meshBasicMaterial color={M.cell} wireframe transparent opacity={0.08} fog={false} /></mesh>
      <group position={[0, 0.06, 0]}><primitive object={cry} /></group>
      {/* light in (white) and reflected (blue-green at rest, red-orange when spread) */}
      <mesh position={bi.mid} quaternion={bi.q}><cylinderGeometry args={[0.012, 0.012, bi.len, 10]} /><meshBasicMaterial color={M.white} transparent opacity={0.75 * ray} toneMapped={false} fog={false} /></mesh>
      <mesh position={bo.mid} quaternion={bo.q}><cylinderGeometry args={[0.02, 0.02, bo.len, 10]} /><meshBasicMaterial color={refl} transparent opacity={0.95 * ray} toneMapped={false} fog={false} /></mesh>
      <mesh position={bo.mid} quaternion={bo.q}><cylinderGeometry args={[0.05, 0.05, bo.len, 12]} /><meshBasicMaterial color={refl} transparent opacity={0.22 * ray} toneMapped={false} depthWrite={false} blending={THREE.AdditiveBlending} fog={false} /></mesh>
      {photons.map((ph, i) => <mesh key={i} position={ph.p}><sphereGeometry args={[0.022, 10, 8]} /><meshBasicMaterial color={ph.c} transparent opacity={ray} toneMapped={false} fog={false} /></mesh>)}
      <pointLight position={[0, 0.4, 0.6]} intensity={1.2} distance={3} color={refl} />
    </group>
  );
};
export {color};
