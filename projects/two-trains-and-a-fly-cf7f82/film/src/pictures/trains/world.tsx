// Two trains and a fly: the world (realistic-3d pack, built procedurally; hero assets off).
// One straight track runs diagonally into depth across a sunlit grass plain, seen from the fixed stage camera
// (STAGE_CAM; the film only pushes 1.05 -> 1.10). The plain sits at y = G so the lens is ~2 units above the grass and
// the horizon lands at y ~714 px, under the headline (which reads on the deep-blue upper sky).
// The track is a device: u 0..1 along it is the puzzle's 0..100 km between the two start noses (1 u = L units).
// Colour meanings (all film): signal (amber) = the fly's trail, i.e. its distance; second (sky blue) = the gap between
// the trains; white glass tags = speeds, distances, times. Train liveries are quiet (no meaning): warm red left,
// steel blue right, so "left" and "right" never need saying.
// Puzzle maths (research.json): trains at 50 km/h each from 100 km apart (F01), fly 75 km/h (F02), meet after 1 h at
// 50 km (F03, F09), fly legs 60, 12, 2.4 ... km (F05, F07) summing to 75 km (F04, F08). tau is puzzle time in hours.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {random} from 'remotion';
import {color, font} from '../../brand/tokens';
import {STAGE_CAM} from '../../kit/move';

export type V3 = [number, number, number];
export const G = 0.6; // the plain's height (above the stage's own floor)
const A: V3 = [-1.3, G, 1.4]; // u = 0: the left train's start nose
const B: V3 = [1.8, G, -7.0]; // u = 1: the right train's start nose
export const L = Math.hypot(B[0] - A[0], B[2] - A[2]);
const TH = Math.atan2(-(B[2] - A[2]), B[0] - A[0]); // track heading (rotation about y)
const CT = Math.cos(TH), ST = Math.sin(TH);
/** track-local (x along the track in units from u = 0, y up from the plain, z toward the camera) -> world */
export const toWorld = (x: number, y: number, z: number): V3 => [A[0] + x * CT + z * ST, G + y, A[2] - x * ST + z * CT];
const CAM: V3 = [0, 2.6, 10.0]; // the push's middle (close enough for screen-size maths)
const TAN = Math.tan(((STAGE_CAM.fov * Math.PI) / 180) / 2);
/** world units per screen px at a world point */
export const perPx = (w: V3) => (Math.hypot(w[0] - CAM[0], w[1] - CAM[1], w[2] - CAM[2]) * 2 * TAN) / 1920;

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const k = clamp01(x); return k * k * (3 - 2 * k); };
export const after = (t0: number, d: number, t: number) => smooth((t - t0) / d);

// ───────── puzzle maths
export const NOSE_H = 0.2; // the fly turns at nose height
export const leftNose = (tau: number) => 0.5 * tau;
export const rightNose = (tau: number) => 1 - 0.5 * tau;
export type Leg = {t0: number; t1: number; u0: number; u1: number};
/** the fly's legs from tau 0 (left nose) to tau 1, each 1/5 of the one before (F07) */
export const LEGS: Leg[] = (() => {
  const legs: Leg[] = []; let t0 = 0, u0 = 0, dir = 1;
  for (let k = 0; k < 24; k++) {
    const t1 = dir > 0 ? (1 - u0 + 0.75 * t0) / 1.25 : (u0 + 0.75 * t0) / 1.25;
    const u1 = u0 + dir * 0.75 * (t1 - t0);
    legs.push({t0, t1, u0, u1}); t0 = t1; u0 = u1; dir = -dir;
  }
  return legs;
})();
const ARC = 0.16; // a leg's arc height per unit of its length (the trail's legs read as hops that shrink)
const legPoint = (lg: Leg, s: number) => {
  const len = Math.abs(lg.u1 - lg.u0) * L;
  return {x: (lg.u0 + (lg.u1 - lg.u0) * s) * L, y: NOSE_H + ARC * len * 4 * s * (1 - s)};
};
/** where the fly is at tau (track-local) and which way it faces */
export const flyAt = (tau: number) => {
  const lg = LEGS.find((l) => tau <= l.t1) ?? LEGS[LEGS.length - 1];
  const s = clamp01((tau - lg.t0) / Math.max(1e-9, lg.t1 - lg.t0));
  const q = legPoint(lg, s);
  return {x: q.x, y: q.y, dir: Math.sign(lg.u1 - lg.u0), leg: LEGS.indexOf(lg)};
};
/** the trail as track-local points up to tau; `flat` 0..1 per leg lays leg k straight along the ruler (payoff) */
export const trailPoints = (tau: number, flat: (k: number) => number = () => 0): V3[] => {
  const pts: V3[] = []; let sum = 0;
  for (let k = 0; k < LEGS.length; k++) {
    const lg = LEGS[k]; if (tau <= lg.t0) break;
    const s1 = clamp01((tau - lg.t0) / (lg.t1 - lg.t0));
    const len = Math.abs(lg.u1 - lg.u0), n = Math.max(2, Math.round(28 * Math.sqrt(len)));
    const f = flat(k);
    for (let i = 0; i <= n; i++) {
      const s = (i / n) * s1, q = legPoint(lg, s);
      const r: V3 = [(sum + len * s) * L, 0.025, RULER_Z - 0.14]; // laid flat beside the ruler, end to end
      pts.push([q.x + (r[0] - q.x) * f, q.y + (r[1] - q.y) * f, 0 + (r[2] - 0) * f]);
    }
    sum += len;
  }
  const fa = flyAt(tau);
  if (tau > 0 && !pts.length) pts.push([0, NOSE_H, 0]);
  if (flat(0) === 0) pts.push([fa.x, fa.y, 0]);
  return pts;
};
export const RULER_Z = 0.62;

// ───────── text tags (canvas sprites, constant screen size, drawn over the set)
const tagTexture = (text: string, px: number, ink: string, bold: boolean) => {
  const s = 2, pad = px * 0.42;
  const c = document.createElement('canvas'), g = c.getContext('2d')!;
  const f = `${bold ? 800 : 700} ${px * s}px ${font.headline}`;
  g.font = f; const w = Math.ceil(g.measureText(text).width + pad * 2 * s), h = Math.ceil(px * s * 1.5);
  c.width = w; c.height = h;
  g.fillStyle = 'rgba(12, 16, 22, 0.78)'; // lint-ok: the pack's dark glass under every tag
  g.beginPath(); g.roundRect(2, 2, w - 4, h - 4, h * 0.28); g.fill();
  g.strokeStyle = 'rgba(255, 255, 255, 0.22)'; g.lineWidth = 3; g.stroke(); // lint-ok: glass edge highlight
  g.font = f; g.fillStyle = ink; g.textBaseline = 'middle'; g.textAlign = 'center';
  g.fillText(text, w / 2, h / 2 + px * s * 0.04);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return {t, aspect: w / h, hpx: h / s};
};
/** A white glass tag at a track-local point; anchor: 'above' (sits on the point), 'below' (hangs under it), 'center'. */
export const Tag: React.FC<{text: string; at: V3; px?: number; role?: 'paper' | 'signal' | 'second'; o?: number;
  anchor?: 'above' | 'below' | 'center'; lift?: number; scale?: number; ax?: number}> = ({text, at, px = 44, role = 'paper', o = 1, anchor = 'above', lift = 14, scale = 1, ax = 0.5}) => {
  const tex = useMemo(() => tagTexture(text, px, color[role], px > 60), [text, px, role]);
  if (o <= 0.001) return null;
  const w = toWorld(...at), k = perPx(w);
  const h = tex.hpx * TAN * 2 / 1920 * scale; // sizeAttenuation off: scale is in view-height units
  // ax: the tag's horizontal anchor (0.5 centred; 0.85 hangs it left of the point, for the ruler's far end near x 1020)
  const center = anchor === 'above' ? new THREE.Vector2(ax, -lift / tex.hpx) : anchor === 'below' ? new THREE.Vector2(ax, 1 + lift / tex.hpx) : new THREE.Vector2(ax, 0.5);
  void k;
  return (
    <sprite position={w} scale={[h * tex.aspect, h, 1]} center={center} renderOrder={20}>
      <spriteMaterial map={tex.t} transparent opacity={o} depthTest={false} depthWrite={false} sizeAttenuation={false} toneMapped={false} fog={false} />
    </sprite>
  );
};

// ───────── the set
const SKY_V = `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const SKY_F = `varying vec3 vD; uniform vec3 top; uniform vec3 mid; uniform vec3 hor;
void main(){ float y = vD.y; vec3 c = mix(hor, mid, smoothstep(-0.004, 0.03, y)); c = mix(c, top, smoothstep(0.03, 0.45, y));
 gl_FragColor = vec4(c, 1.0);
 #include <colorspace_fragment>
}`;
const Sky: React.FC = () => {
  const m = useMemo(() => new THREE.ShaderMaterial({vertexShader: SKY_V, fragmentShader: SKY_F, side: THREE.BackSide, depthWrite: false, fog: false,
    // lint-ok: sky colours sampled for a clear late-morning sky (deep blue overhead, hazy pale band at the horizon)
    uniforms: {top: {value: new THREE.Color('#1f5596')}, mid: {value: new THREE.Color('#3a72b0')}, hor: {value: new THREE.Color('#c7dcec')}}}), []);
  return <mesh material={m} position={[0, 0, 0]} renderOrder={-10}><sphereGeometry args={[300, 32, 16]} /></mesh>;
};
const grassTexture = () => {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#5f8436'; g.fillRect(0, 0, 512, 512); // lint-ok: sunlit meadow green
  for (let i = 0; i < 9000; i++) {
    const x = random(`gx${i}`) * 512, y = random(`gy${i}`) * 512, r = random(`gr${i}`);
    g.fillStyle = r < 0.33 ? 'rgba(120,150,60,0.55)' : r < 0.66 ? 'rgba(52,88,30,0.55)' : 'rgba(150,160,80,0.35)'; // lint-ok: grass speckle
    g.fillRect(x, y, 2 + r * 3, 1 + r * 2);
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(90, 90); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
};
const Plain: React.FC = () => {
  const tex = useMemo(grassTexture, []);
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, G, -60]} receiveShadow>
      <planeGeometry args={[500, 300]} />
      <meshStandardMaterial map={tex} roughness={0.95} fog={false} />
    </mesh>
  );
};
const Hills: React.FC = () => (
  <group>
    {[[-60, -150, 70, 3.2], [10, -170, 90, 4.2], [80, -150, 60, 3], [-130, -140, 50, 2.6], [140, -160, 70, 3.8]].map(([x, z, r, h], i) => (
      <mesh key={i} position={[x, G - 1, z]} scale={[r, h, r * 0.4]}>
        <sphereGeometry args={[1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2]} />
        <meshBasicMaterial color={i % 2 ? '#6f8f6c' : '#7d9a7a'} fog={false} /> {/* lint-ok: hazy far hills (aerial perspective) */}
      </mesh>
    ))}
  </group>
);
const Trees: React.FC = () => {
  const list = useMemo(() => Array.from({length: 26}, (_, i) => {
    const side = i % 2 ? 1 : -1, z = -20 - random(`tz${i}`) * 50;
    return {x: side * (7 + random(`tx${i}`) * 22) + 2, z, s: 0.8 + random(`ts${i}`) * 0.8};
  }), []);
  return (
    <group>
      {list.map((tr, i) => (
        <group key={i} position={[tr.x, G, tr.z]} scale={tr.s}>
          <mesh position={[0, 0.5, 0]} castShadow><cylinderGeometry args={[0.08, 0.12, 1, 6]} /><meshStandardMaterial color="#4a3a2a" fog={false} /></mesh>{/* lint-ok: bark */}
          <mesh position={[0, 1.5, 0]} castShadow><sphereGeometry args={[0.8, 10, 8]} /><meshStandardMaterial color="#2f5a26" roughness={0.9} fog={false} /></mesh>{/* lint-ok: crown */}
        </group>
      ))}
    </group>
  );
};
const Track: React.FC = () => {
  const sleepers = useMemo(() => {
    const n = 220, m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.05, 0.025, 0.36), new THREE.MeshStandardMaterial({color: '#5a4a3c', roughness: 0.9, fog: false}), n); // lint-ok: wooden sleepers
    const o = new THREE.Object3D();
    for (let i = 0; i < n; i++) { o.position.set(-8 + i * 0.16, 0.045, 0); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }
    m.receiveShadow = true; return m;
  }, []);
  return (
    <group position={A} rotation={[0, TH, 0]}>
      <mesh position={[L * 0.5, 0.015, 0]} receiveShadow><boxGeometry args={[L + 40, 0.04, 0.6]} /><meshStandardMaterial color="#8a8277" roughness={1} fog={false} /></mesh>{/* lint-ok: ballast */}
      <primitive object={sleepers} />
      {[-0.1, 0.1].map((z) => (
        <mesh key={z} position={[L * 0.5, 0.075, z]} castShadow><boxGeometry args={[L + 40, 0.03, 0.025]} /><meshStandardMaterial color="#b8bcc2" metalness={0.8} roughness={0.35} fog={false} /></mesh> /* lint-ok: rail steel */
      ))}
      {Array.from({length: 9}, (_, i) => (
        <mesh key={i} position={[-4 + i * 3.4, 0.38, -0.6]} castShadow><cylinderGeometry args={[0.02, 0.025, 0.76, 6]} /><meshStandardMaterial color="#5b4636" fog={false} /></mesh> /* lint-ok: wooden poles */
      ))}
    </group>
  );
};
/** the distance ruler beside the track: 0 .. 100 km between the two start noses */
export const Ruler: React.FC<{o: number}> = ({o}) => (
  <group position={A} rotation={[0, TH, 0]}>
    <mesh position={[L * 0.5, 0.02, RULER_Z]}><boxGeometry args={[L, 0.012, 0.05]} /><meshBasicMaterial color={color.paper} transparent opacity={0.9 * o} fog={false} toneMapped={false} /></mesh>
    {Array.from({length: 11}, (_, i) => (
      <mesh key={i} position={[(i / 10) * L, 0.02, RULER_Z]}><boxGeometry args={[0.04, 0.014, i % 5 === 0 ? 0.24 : 0.14]} /><meshBasicMaterial color={color.paper} transparent opacity={0.9 * o} fog={false} toneMapped={false} /></mesh>
    ))}
  </group>
);

// ───────── trains
const noseShape = () => {
  const s = new THREE.Shape();
  s.moveTo(-0.9, 0); s.lineTo(0, 0); s.lineTo(0, 0.1); s.quadraticCurveTo(-0.02, 0.24, -0.2, 0.32); s.lineTo(-0.9, 0.32); s.lineTo(-0.9, 0);
  return new THREE.ExtrudeGeometry(s, {depth: 0.26, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 2});
};
export const Train: React.FC<{u: number; facing: 1 | -1; livery: string}> = ({u, facing, livery}) => {
  const geo = useMemo(noseShape, []);
  const body = useMemo(() => new THREE.MeshPhysicalMaterial({color: livery, roughness: 0.4, metalness: 0.15, clearcoat: 0.6, fog: false}), [livery]);
  const dark = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#141a22', roughness: 0.15, metalness: 0.3, clearcoat: 1, fog: false}), []); // lint-ok: window glass
  const white = useMemo(() => new THREE.MeshStandardMaterial({color: '#e9edf0', roughness: 0.5, fog: false}), []); // lint-ok: livery stripe
  const under = useMemo(() => new THREE.MeshStandardMaterial({color: '#2a2d31', roughness: 0.8, fog: false}), []); // lint-ok: bogies
  return (
    <group position={[u * L, 0.09, 0]} rotation={[0, facing > 0 ? 0 : Math.PI, 0]}>
      {/* lead car: shaped nose at x = 0 facing +x */}
      <mesh geometry={geo} material={body} position={[0, 0.05, -0.13]} castShadow />
      <mesh material={dark} position={[-0.5, 0.29, 0]} castShadow><boxGeometry args={[0.66, 0.07, 0.275]} /></mesh>
      <mesh material={dark} position={[-0.09, 0.27, 0]} rotation={[0, 0, 0.75]}><boxGeometry args={[0.12, 0.06, 0.27]} /></mesh>
      <mesh material={white} position={[-0.45, 0.16, 0]}><boxGeometry args={[0.9, 0.025, 0.272]} /></mesh>
      {/* second car */}
      <mesh material={body} position={[-1.38, 0.21, 0]} castShadow><boxGeometry args={[0.92, 0.32, 0.26]} /></mesh>
      <mesh material={dark} position={[-1.38, 0.29, 0]}><boxGeometry args={[0.8, 0.07, 0.275]} /></mesh>
      <mesh material={white} position={[-1.38, 0.16, 0]}><boxGeometry args={[0.92, 0.025, 0.272]} /></mesh>
      {[-0.2, -0.7, -1.1, -1.65].map((x) => <mesh key={x} material={under} position={[x, 0.03, 0]}><boxGeometry args={[0.22, 0.07, 0.2]} /></mesh>)}
      <mesh position={[0.005, 0.12, 0.07]}><sphereGeometry args={[0.022, 8, 6]} /><meshBasicMaterial color="#fff6d8" toneMapped={false} fog={false} /></mesh>{/* lint-ok: headlamp */}
      <mesh position={[0.005, 0.12, -0.07]}><sphereGeometry args={[0.022, 8, 6]} /><meshBasicMaterial color="#fff6d8" toneMapped={false} fog={false} /></mesh>{/* lint-ok: headlamp */}
    </group>
  );
};
export const LIVERY = {left: '#b8402c', right: '#2c5f8f'} as const; // lint-ok: quiet liveries (no meaning)

// ───────── the fly (a device: constant 54 px across, dark body, warm rim, flickering wings)
export const FLY_PX = 66;
export const Fly: React.FC<{at: V3; dir: number; fr: number; o?: number}> = ({at, dir, fr, o = 1}) => {
  const w = toWorld(...at), s = (FLY_PX * perPx(w)) / 1.1;
  const flap = fr % 2 === 0 ? 0.9 : -0.35; // wings alternate frame to frame: reads as a buzz at 30 fps
  return (
    <group position={at} scale={s} rotation={[0, dir > 0 ? 0 : Math.PI, 0]}>
      <mesh scale={[0.5, 0.21, 0.21]} renderOrder={12}><sphereGeometry args={[1, 16, 12]} /><meshBasicMaterial color="#fff0c8" side={THREE.BackSide} transparent opacity={0.95 * o} depthTest={false} fog={false} toneMapped={false} /></mesh>{/* lint-ok: rim light */}
      <mesh scale={[0.43, 0.17, 0.17]} renderOrder={13}><sphereGeometry args={[1, 16, 12]} /><meshBasicMaterial color="#101010" transparent opacity={o} depthTest={false} fog={false} /></mesh>{/* lint-ok: body */}
      <mesh position={[0.46, 0.02, 0]} scale={0.16} renderOrder={13}><sphereGeometry args={[1, 12, 10]} /><meshBasicMaterial color="#1c0e0a" transparent opacity={o} depthTest={false} fog={false} /></mesh>{/* lint-ok: head */}
      {[1, -1].map((side) => (
        <mesh key={side} position={[0.02, 0.12, 0.08 * side]} rotation={[side * flap, 0, -0.25]} renderOrder={14}>
          <mesh position={[0, 0, 0.3 * side]} rotation={[Math.PI / 2, 0, 0]} scale={[0.42, 0.3, 1]}>
            <circleGeometry args={[1, 18]} />
            <meshBasicMaterial color="#dfe9f2" transparent opacity={0.6 * o} side={THREE.DoubleSide} depthTest={false} fog={false} toneMapped={false} />{/* lint-ok: wing membrane */}
          </mesh>
        </mesh>
      ))}
    </group>
  );
};

// ───────── the trail: a ribbon of constant screen width, facing the camera
export const Trail: React.FC<{pts: V3[]; o?: number; px?: number}> = ({pts, o = 1, px = 9}) => {
  const core = useMemo(() => new THREE.BufferGeometry(), []);
  const glow = useMemo(() => new THREE.BufferGeometry(), []);
  const build = (g: THREE.BufferGeometry, wpx: number) => {
    const n = pts.length, pos = new Float32Array(Math.max(n, 2) * 6), idx: number[] = [];
    const W = pts.map((p) => new THREE.Vector3(...toWorld(...p)));
    for (let i = 0; i < n; i++) {
      const a = W[Math.max(0, i - 1)], b = W[Math.min(n - 1, i + 1)];
      const d = new THREE.Vector3().subVectors(b, a); if (d.lengthSq() < 1e-12) d.set(1, 0, 0);
      const v = new THREE.Vector3(CAM[0], CAM[1], CAM[2]).sub(W[i]).normalize();
      const off = new THREE.Vector3().crossVectors(d, v).normalize().multiplyScalar((wpx * perPx([W[i].x, W[i].y, W[i].z])) / 2);
      pos.set([W[i].x + off.x, W[i].y + off.y, W[i].z + off.z, W[i].x - off.x, W[i].y - off.y, W[i].z - off.z], i * 6);
      if (i < n - 1) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    }
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(idx); g.computeBoundingSphere();
  };
  if (pts.length < 2 || o <= 0.001) return null;
  build(core, px); build(glow, px * 3.2);
  return (
    <group>
      <mesh geometry={glow} renderOrder={10} frustumCulled={false}><meshBasicMaterial color={color.signal} transparent opacity={0.28 * o} depthWrite={false} side={THREE.DoubleSide} fog={false} toneMapped={false} /></mesh>
      <mesh geometry={core} renderOrder={11} frustumCulled={false}><meshBasicMaterial color={color.signal} transparent opacity={o} depthWrite={false} side={THREE.DoubleSide} fog={false} toneMapped={false} /></mesh>
    </group>
  );
};

/** the gap between the noses: a lit bar at nose height, arrows on both ends pointing in */
export const GapBar: React.FC<{tau: number; o: number; arrows?: number}> = ({tau, o, arrows = 0}) => {
  const a = leftNose(tau) * L, b = rightNose(tau) * L, len = Math.max(0.0001, b - a);
  if (o <= 0.001) return null;
  const m = <meshBasicMaterial color={color.second} transparent opacity={0.9 * o} fog={false} toneMapped={false} depthWrite={false} />;
  return (
    <group position={A} rotation={[0, TH, 0]}>
      <mesh position={[(a + b) / 2, 0.09 + NOSE_H * 0.55, 0]} renderOrder={9}><boxGeometry args={[len, 0.07, 0.07]} />{m}</mesh>
      <mesh position={[(a + b) / 2, 0.09 + NOSE_H * 0.55, 0]} renderOrder={8}><boxGeometry args={[len, 0.2, 0.2]} /><meshBasicMaterial color={color.second} transparent opacity={0.18 * o} fog={false} toneMapped={false} depthWrite={false} /></mesh>
      {arrows > 0 && len > 0.5 && [[a + 0.32, -1], [b - 0.32, 1]].map(([x, sd]) => (
        <mesh key={sd} position={[x, 0.09 + NOSE_H * 0.55 + 0.22, 0]} rotation={[0, 0, sd > 0 ? Math.PI / 2 : -Math.PI / 2]} scale={arrows} renderOrder={9}>
          <coneGeometry args={[0.09, 0.22, 12]} />{m}
        </mesh>
      ))}
    </group>
  );
};

/** the sunlit set: sky, plain, hills, trees, track, sun with shadows over the track */
export const Set: React.FC = () => {
  const sunTarget = useMemo(() => { const o = new THREE.Object3D(); o.position.set(0.5, G, -6.5); return o; }, []);
  return (
    <group>
      <Sky />
      <Plain />
      <Hills />
      <Trees />
      <Track />
      <primitive object={sunTarget} />
      <directionalLight position={[-7, 12, 6]} target={sunTarget} intensity={1.6} color="#fff1dc" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004}
        shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-12} shadow-camera-near={1} shadow-camera-far={60} />{/* lint-ok: late-morning sun */}
    </group>
  );
};
