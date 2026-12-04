// You have way more than five senses. One dark stage, one ring of 24 sockets around a pedestal (the "sense
// ring"): each sense the film names is a glossy amber gem that flies out of the thing that senses it and lands
// lit in its socket. The counter at the top counts lit gems. Subjects on the pedestal change per line: the
// figure (l1, l2, l4), the inner-ear ring (l5), a skin slab (l6), a belly gauge and a glass (l7); l8 fills the
// ring. Colour roles: amber = a sense, found / lit (the only hot colour); red = "myth"; blue = cold only (l6).
// Times: src/beats.json (from the VO words). Units: metres-ish; the ring sits on the floor (y = 0).
import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {SANS} from './kit/fonts';
import {Captions} from './kit/captions';
import beats from './beats.json';
import words from './words.json';

export const FPS = 30;
const B = beats as Record<string, number>;
export const TOTAL = Math.round(B.total * FPS);
const W = 1080, HGT = 1920;
export const ACCENT = '#FFB23E';
const AMBER = new THREE.Color('#FFA82E');
const RED = '#FF4A3D';
const COLD = new THREE.Color('#5EC8FF');
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const sm = (x: number) => { const c = Math.min(1, Math.max(0, x)); return c * c * (3 - 2 * c); };
const ramp = (t: number, a: number, d: number) => sm((t - a) / d);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const springy = (t: number, a: number) => { // 0 → 1 with a small overshoot, 0.45 s
  if (t <= a) return 0; const x = (t - a) / 0.45; if (x >= 1) return 1;
  return 1 - Math.exp(-6 * x) * Math.cos(9 * x);
};

// ---------- the ring ----------
export const N = 24, RR = 2.05;
const sockPos = (i: number) => { const p = (i - 2.5) * (2 * Math.PI / N); return V(RR * Math.sin(p), 0.08, RR * Math.cos(p)); };
// When each socket appears and when its gem lands lit (seconds).
const SOCK_IN = (i: number) => (i < 6 ? -1 : i < 9 ? B.nine + 0.12 * (i - 6) : B.twenty + 0.05 * (i - 9));
const WAVE = [B.sight, B.hearing, B.smell, B.taste, B.touch2];
type Gem = {at: number; from: THREE.Vector3; out?: number; back?: number};
const HEAD = 1.2;                         // figure's head centre height
const GEMS: Gem[] = [];
for (let i = 0; i < 5; i++) GEMS[i] = {at: WAVE[i] + 0.35, from: [V(0.09, HEAD + 0.05, 0.2), V(-0.08, HEAD + 0.05, 0.2), V(-0.25, HEAD, 0), V(0, HEAD - 0.12, 0.2), V(-0.08, HEAD - 0.01, 0.3)][i]};
GEMS[5] = {at: B.six + 0.2, from: V(0, HEAD - 0.02, 0.32), out: B.five + 0.1, back: B.arm + 0.35};
GEMS[6] = {at: B.balance + 0.35, from: V(0, 1.0, 0)};
GEMS[7] = {at: B.heat + 0.55, from: V(-0.45, 0.85, 0.3)};
GEMS[8] = {at: B.cold + 0.55, from: V(0, 0.85, 0.3)};
GEMS[9] = {at: B.pain + 0.45, from: V(0.45, 0.85, 0.3)};
GEMS[10] = {at: B.hunger + 0.6, from: V(-0.25, 0.95, 0.35)};
GEMS[11] = {at: B.thirst + 0.6, from: V(0.55, 0.9, 0.2)};
for (let i = 12; i < N; i++) GEMS[i] = {at: B.twenty8 + 0.25 + 0.07 * (i - 12), from: V(0, 6, 0)};
const FLY = 0.5;
const gemLit = (i: number, t: number) => {
  const g = GEMS[i]; let k = ramp(t, g.at - 0.05, 0.15);
  if (g.out !== undefined) k *= 1 - ramp(t, g.out, 0.3);
  if (g.back !== undefined) k = Math.max(k, ramp(t, g.back - 0.05, 0.15));
  return k;
};
// Position of gem i at time t (in flight, in its socket, or hidden) and its flight progress.
const gemState = (i: number, t: number) => {
  const g = GEMS[i], s = sockPos(i).clone().setY(0.2);
  const legs: [number, number][] = [[g.at - FLY, g.at]];
  if (g.back !== undefined) legs.push([g.back - FLY, g.back]);
  for (const [a, b] of legs) {
    if (t >= a && t < b) {
      const k = sm((t - a) / FLY), p = g.from.clone().lerp(s, k);
      if (i < 12) p.y += Math.sin(Math.PI * k) * 0.7;
      return {p, vis: Math.min(1, (t - a) / 0.08), fly: true};
    }
  }
  const inSock = gemLit(i, t) > 0.01 || (g.out !== undefined && t >= g.at && t < g.out + 0.6);
  const sink = g.out !== undefined && t > g.out && t < (g.back ?? 1e9) - FLY ? 1 - ramp(t, g.out, 0.6) : 1;
  return {p: s.clone().setY(0.2 - (1 - sink) * 0.3), vis: inSock ? sink : 0, fly: false};
};
export const litCount = (t: number) => Array.from({length: N}, (_, i) => gemLit(i, t)).filter((k) => k > 0.5).length;

// ---------- the beats each subject owns ----------
const SUBJ = {
  fig: [-1, B.L5 - 0.1], ear: [B.L5 - 0.35, B.L6 - 0.1],
  skin: [B.L6 - 0.35, B.L7 - 0.1], belly: [B.L7 - 0.35, B.L8 + 0.4],
} as const;
const presence = (t: number, [a, b]: readonly [number, number]) => ramp(t, a, 0.45) * (1 - ramp(t, b - 0.2, 0.45));

// ---------- camera ----------
type Key = [number, number[], number[], number?];
const CAM: Key[] = [
  [0, [0.25, 2.2, 5.4], [0, 1.12, 0], 28],
  [B.six + 0.3, [0.1, 2.3, 5.7], [0, 1.08, 0], 28],
  [B.L2 + 0.4, [-0.3, 3.6, 8.6], [0, 0.55, 0], 30],
  [B.L3, [0.25, 3.8, 8.8], [0, 0.45, 0], 30],
  [B.nine, [0.6, 5.6, 8.4], [0, 0.2, 0], 32],
  [B.twenty + 0.4, [0.2, 9.0, 6.6], [0, 0.0, 0], 40],
  [B.L4 - 0.15, [0.1, 9.1, 6.4], [0, 0.0, 0], 40],
  [B.L4 + 0.9, [0.5, 3.0, 7.3], [0, 0.72, 0], 28],
  [B.arm, [-0.4, 3.0, 7.4], [0, 0.72, 0], 28],
  [B.L5, [0.3, 2.9, 7.4], [0, 0.72, 0], 28],
  [B.balance, [-0.3, 3.0, 7.6], [0, 0.7, 0], 28],
  [B.L6, [0.4, 3.3, 7.4], [0, 0.5, 0], 28],
  [B.pain + 0.4, [-0.2, 3.4, 7.7], [0, 0.5, 0], 28],
  [B.L7, [0.3, 3.2, 7.6], [0, 0.6, 0], 28],
  [B.thirst + 0.6, [-0.1, 3.4, 8.0], [0, 0.55, 0], 28],
  [B.L8 + 0.3, [0.1, 5.0, 8.4], [0, 0.25, 0], 32],
  [B.twenty8 + 0.6, [0.4, 9.0, 6.4], [0, 0.0, 0], 41],
  [B.total, [-0.6, 8.6, 7.0], [0, 0.0, 0], 41],
];
const camAt = (t: number) => {
  let i = 0; while (i < CAM.length - 2 && t >= CAM[i + 1][0]) i++;
  const [a, pa, ta, fa = 34] = CAM[i], [b, pb, tb, fb = 34] = CAM[i + 1];
  const k = sm((t - a) / Math.max(0.01, b - a));
  const p = V(lerp(pa[0], pb[0], k), lerp(pa[1], pb[1], k), lerp(pa[2], pb[2], k));
  // a slow orbit on top, so there is always parallax
  const orbit = Math.sin(t * 0.21) * 0.16;
  p.applyAxisAngle(V(0, 1, 0), orbit);
  return {p, look: V(lerp(ta[0], tb[0], k), lerp(ta[1], tb[1], k), lerp(ta[2], tb[2], k)), fov: lerp(fa, fb, k)};
};
const Cam: React.FC<{t: number}> = ({t}) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const c = camAt(t);
  cam.position.copy(c.p); cam.fov = c.fov; cam.near = 0.05; cam.far = 80; cam.updateProjectionMatrix(); cam.lookAt(c.look);
  return null;
};

// ---------- materials ----------
const useMats = () => useMemo(() => {
  const body = new THREE.MeshPhysicalMaterial({color: '#3b332c', roughness: 0.32, metalness: 0.15, clearcoat: 0.8, clearcoatRoughness: 0.2});
  const ghost = new THREE.MeshPhysicalMaterial({color: '#3a3029', roughness: 0.25, metalness: 0, clearcoat: 1, transparent: true, opacity: 0.3, depthWrite: false});
  const sock = new THREE.MeshStandardMaterial({color: '#1d1a18', roughness: 0.28, metalness: 0.85});
  const sockIn = new THREE.MeshStandardMaterial({color: '#0a0908', roughness: 0.6, metalness: 0.2, emissive: AMBER, emissiveIntensity: 0.05});
  const floor = new THREE.MeshStandardMaterial({color: '#0f0d0c', roughness: 0.42, metalness: 0.55});
  const ped = new THREE.MeshStandardMaterial({color: '#191614', roughness: 0.3, metalness: 0.8});
  const glass = new THREE.MeshPhysicalMaterial({color: '#cfe4ff', roughness: 0.05, metalness: 0, clearcoat: 1, transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide});
  const skin = new THREE.MeshPhysicalMaterial({color: '#7a4a3a', roughness: 0.55, metalness: 0, clearcoat: 0.4, sheen: 0.6, sheenColor: new THREE.Color('#ffb08a')});
  const steel = new THREE.MeshStandardMaterial({color: '#d9dde2', roughness: 0.2, metalness: 1});
  return {body, ghost, sock, sockIn, floor, ped, glass, skin, steel};
}, []);
const gemMat = (lit: number, extra = 0) => new THREE.MeshPhysicalMaterial({
  color: new THREE.Color('#E59A2E'), roughness: 0.12, metalness: 0.3, clearcoat: 1, clearcoatRoughness: 0.05,
  emissive: AMBER, emissiveIntensity: 0.15 + 1.9 * lit + extra, flatShading: true,
});

// A cylinder (or capsule) from a to b.
const Limb: React.FC<{a: THREE.Vector3; b: THREE.Vector3; r: number; mat: THREE.Material}> = ({a, b, r, mat}) => {
  const d = b.clone().sub(a), len = d.length();
  const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.clone().normalize());
  return (
    <mesh position={a.clone().add(b).multiplyScalar(0.5)} quaternion={q} material={mat}>
      <capsuleGeometry args={[r, Math.max(0.001, len), 6, 16]} />
    </mesh>
  );
};

// Two-bone IK: elbow for a shoulder S reaching target T, bending toward `pole`.
const ik = (S: THREE.Vector3, T: THREE.Vector3, a: number, b: number, pole: THREE.Vector3) => {
  const d0 = T.clone().sub(S); const d = Math.min(a + b - 1e-3, Math.max(Math.abs(a - b) + 1e-3, d0.length()));
  const dir = d0.normalize();
  const cosA = (a * a + d * d - b * b) / (2 * a * d), sinA = Math.sqrt(Math.max(0, 1 - cosA * cosA));
  const perp = pole.clone().sub(dir.clone().multiplyScalar(pole.dot(dir))).normalize();
  const E = S.clone().add(dir.clone().multiplyScalar(a * cosA)).add(perp.multiplyScalar(a * sinA));
  const H = S.clone().add(dir.clone().multiplyScalar(d));
  return {E, H};
};

// ---------- the figure (a glossy mannequin bust) ----------
const SH = V(-0.27, 0.86, 0), SH2 = V(0.27, 0.86, 0), UA = 0.36, FA = 0.36;
const NOSE = V(0, HEAD - 0.02, 0.27);
const handTarget = (t: number, which: 1 | 2) => {
  const rest = V(-0.36, 0.2, 0.12);
  const [a, b] = which === 1 ? [B.touch - 0.35, B.six - 0.15] : [B.L4 + 0.5, B.arm - 0.1];
  const go = ramp(t, a, 0.75), back = ramp(t, b + 0.5, 0.8);
  const k = go * (1 - back);
  const p = rest.clone().lerp(NOSE.clone().add(V(-0.02, -0.02, 0.06)), k);
  p.x -= Math.sin(Math.PI * k) * 0.22; p.z += Math.sin(Math.PI * k) * 0.25;   // swing out and forward, then in
  return {p, touch: go > 0.98 && back < 0.02 ? 1 : 0, k};
};
const Figure: React.FC<{t: number; which: 1 | 2; m: ReturnType<typeof useMats>; on: number}> = ({t, which, m, on}) => {
  const xray = which === 2 ? ramp(t, B.L4 + 0.1, 0.4) : 0;
  const eyesShut = which === 2 ? 1 : ramp(t, B.eyes - 0.05, 0.18);
  const {p: hand, k: reach} = handTarget(t, which);
  const {E, H} = ik(SH, hand, UA, FA, V(-1, -0.3, -0.6));
  const armMat = xray > 0.5 ? m.ghost : m.body;
  // l2: each sense organ lights on its word
  const organ = (i: number) => (which === 1 ? ramp(t, WAVE[i] - 0.05, 0.12) * (1 - ramp(t, WAVE[i] + 0.45, 0.3)) : 0);
  const touchGlow = which === 1 ? ramp(t, B.six - 0.25, 0.1) * (1 - ramp(t, B.six + 0.4, 0.4)) : 0;
  // l4: sensors along the arm brighten while it moves; pulses run elbow → shoulder → head
  const sens = which === 2 ? xray * (0.25 + 0.75 * Math.min(1, ramp(t, B.muscles - 0.1, 0.2) + Math.abs(Math.sin(Math.PI * reach)))) : 0;
  const brain = which === 2 ? ramp(t, B.brain - 0.1, 0.25) : 0;
  const path = [E, SH, V(-0.08, 0.95, 0), V(0, HEAD, 0)];
  const pulses = which === 2 && t > B.muscles ? [0, 0.33, 0.66].map((o) => {
    const u = ((t - B.muscles) * 0.9 + o) % 1, seg = Math.min(2, Math.floor(u * 3)), f = u * 3 - seg;
    return path[seg].clone().lerp(path[seg + 1], f);
  }) : [];
  const head = which === 2 && xray > 0.5 ? m.ghost : m.body;
  const tilt = 0;
  return (
    <group scale={on} position={[0, (on - 1) * 0.6, 0]}>
      {/* torso and shoulders */}
      <Limb a={V(0, 0.12, 0)} b={V(0, 0.72, 0)} r={0.24} mat={m.body} />
      <Limb a={SH} b={SH2} r={0.1} mat={m.body} />
      <Limb a={V(0, 0.86, 0)} b={V(0, 0.98, 0)} r={0.07} mat={m.body} />
      <group rotation={[0, 0, tilt]} position={[0, 0, 0]}>
        <mesh position={[0, HEAD, 0]} material={head}><sphereGeometry args={[0.24, 48, 32]} /></mesh>
        {/* nose */}
        <mesh position={[0, HEAD - 0.02, 0.235]} material={m.body} rotation={[0.3, 0, 0]}><coneGeometry args={[0.035, 0.08, 12]} /></mesh>
        {/* eyes: discs with lids */}
        {[-1, 1].map((s) => (
          <mesh key={s} position={[s * 0.085, HEAD + 0.05, 0.215]} rotation={[0, s * 0.35, 0]} scale={[1, Math.max(0.08, 1 - eyesShut), 1]}>
            <circleGeometry args={[0.035, 24]} />
            <meshBasicMaterial color={new THREE.Color('#fff4e0').multiplyScalar(0.9 + 1.6 * organ(0))} />
          </mesh>
        ))}
        {/* ears */}
        {[-1, 1].map((s) => (
          <mesh key={s} position={[s * 0.235, HEAD, 0]} scale={[0.5, 1, 0.8]} material={organ(1) > 0.01 ? gemMat(0, 0) : m.body}>
            <sphereGeometry args={[0.06, 16, 12]} />
          </mesh>
        ))}
        {/* sense glows on the organs (l2) */}
        {[V(0.09, HEAD + 0.05, 0.24), V(-0.26, HEAD, 0.02), V(0, HEAD - 0.02, 0.29), V(0, HEAD - 0.12, 0.23)].map((p, i) => (
          <Glow key={i} p={p} s={0.45 * organ(i)} o={organ(i)} />
        ))}
        {brain > 0 && <mesh position={[0, HEAD + 0.04, 0]} material={gemMat(brain * 0.8)}><icosahedronGeometry args={[0.13, 2]} /></mesh>}
        <Glow p={V(0, HEAD + 0.04, 0)} s={0.6 * brain} o={0.7 * brain} />
      </group>
      {/* the left arm rests; the right arm reaches */}
      <Limb a={SH2} b={V(0.33, 0.52, 0.03)} r={0.065} mat={m.body} />
      <Limb a={V(0.33, 0.52, 0.03)} b={V(0.34, 0.2, 0.1)} r={0.055} mat={m.body} />
      <mesh position={[0.34, 0.16, 0.11]} material={m.body}><sphereGeometry args={[0.07, 20, 16]} /></mesh>
      <Limb a={SH} b={E} r={0.065} mat={armMat} />
      <Limb a={E} b={H} r={0.055} mat={armMat} />
      <mesh position={H} material={armMat}><sphereGeometry args={[0.07, 20, 16]} /></mesh>
      <Glow p={H.clone().add(V(0, 0.03, 0.04))} s={0.35 * Math.max(touchGlow, organ(4), which === 1 ? 0.6 * reach : 0)} o={Math.max(touchGlow, organ(4), which === 1 ? 0.7 * reach : 0)} />
      {/* l4: sensors inside the arm, and the signal to the brain */}
      {sens > 0 && [0.25, 0.5, 0.75].flatMap((f) => [SH.clone().lerp(E, f), E.clone().lerp(H, f)]).map((p, i) => (
        <group key={i}>
          <mesh position={p} material={gemMat(sens)}><sphereGeometry args={[0.028, 12, 10]} /></mesh>
          <Glow p={p} s={0.12 * sens} o={0.8 * sens} />
        </group>
      ))}
      {sens > 0 && <Wire pts={[E, SH, V(-0.08, 0.95, 0), V(0, HEAD, 0)]} o={0.55 * sens} />}
      {pulses.map((p, i) => <Glow key={i} p={p} s={0.16} o={0.95} />)}
    </group>
  );
};

// A soft additive glow sprite (the bright core only; the real light comes from point lights).
let glowTex: THREE.Texture | null = null;
const getGlow = () => {
  if (glowTex) return glowTex;
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,236,200,1)'); gr.addColorStop(0.18, 'rgba(255,180,70,0.75)'); gr.addColorStop(0.5, 'rgba(255,140,30,0.18)'); gr.addColorStop(1, 'rgba(255,120,20,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); glowTex = new THREE.CanvasTexture(c); glowTex.colorSpace = THREE.SRGBColorSpace; return glowTex;
};
const Glow: React.FC<{p: THREE.Vector3; s: number; o: number; color?: THREE.Color}> = ({p, s, o, color}) =>
  o > 0.003 && s > 0.001 ? (
    <sprite position={p} scale={[s, s, s]}>
      <spriteMaterial map={getGlow()} color={color ?? new THREE.Color('#ffffff')} transparent opacity={Math.min(1, o)} depthWrite={false} blending={THREE.AdditiveBlending} />
    </sprite>
  ) : null;
const Wire: React.FC<{pts: THREE.Vector3[]; o: number}> = ({pts, o}) => {
  const geo = useMemo(() => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.008, 6, false), [pts.map((p) => p.toArray().join()).join()]);
  return <mesh geometry={geo}><meshBasicMaterial color={AMBER} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>;
};

// ---------- l5: the inner-ear ring with its fluid ----------
const Ear: React.FC<{t: number; on: number; m: ReturnType<typeof useMats>}> = ({t, on, m}) => {
  const a0 = B.sloshes - 0.4;
  const tilt = interpolate(t, [a0, a0 + 0.7, a0 + 1.6, a0 + 2.4, a0 + 3.2], [0, 0.55, -0.35, 0.18, 0], {...cl, easing: (x) => sm(x)});
  // the fluid lags the ring: its surface swings back toward level with a damped wobble
  const lagT = t - 0.18;
  const lagTilt = interpolate(lagT, [a0, a0 + 0.7, a0 + 1.6, a0 + 2.4, a0 + 3.2], [0, 0.55, -0.35, 0.18, 0], {...cl, easing: (x) => sm(x)});
  const slosh = (tilt - lagTilt) * 2.2;                     // surface angle relative to the world level
  const plane = useMemo(() => new THREE.Plane(V(0, -1, 0), 0), []);
  const n = V(Math.sin(slosh), -Math.cos(slosh), 0); const level = 0.9 + (on - 1) * 0.6;
  plane.normal.copy(n); plane.constant = -n.dot(V(0, level - 0.02, 0));
  const fluid = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#E39A33', roughness: 0.1, clearcoat: 1, emissive: AMBER, emissiveIntensity: 0.55, clippingPlanes: [plane], transparent: true, opacity: 0.92}), [plane]);
  const bend = Math.max(-1, Math.min(1, slosh * 3));
  const hairs = ramp(t, B.sloshes, 0.2) * (0.3 + 0.7 * Math.abs(bend));
  return (
    <group position={[0, 0.9 + (on - 1) * 0.6, 0]} scale={on * 0.85} rotation={[0, 0, tilt]}>
      <mesh material={m.glass}><torusGeometry args={[0.5, 0.13, 32, 96]} /></mesh>
      <mesh material={fluid}><torusGeometry args={[0.5, 0.112, 32, 96]} /></mesh>
      {/* hair cells at the bottom, bending with the flow */}
      {[-0.5, -0.25, 0, 0.25, 0.5].map((x, i) => {
        const ang = -Math.PI / 2 + x * 0.5;
        return (
          <group key={i} position={[0.5 * Math.cos(ang), 0.5 * Math.sin(ang), 0]} rotation={[0, 0, ang + Math.PI / 2 + bend * 0.6]}>
            <mesh position={[0, 0.04, 0]} material={gemMat(hairs)}><coneGeometry args={[0.012, 0.09, 8]} /></mesh>
          </group>
        );
      })}
      <Glow p={V(0, -0.5, 0.05)} s={0.45 * hairs} o={0.6 * hairs} />
      {/* the stand */}
      <Limb a={V(0, -0.63, 0)} b={V(0, -0.95, 0)} r={0.03} mat={m.ped} />
    </group>
  );
};

// ---------- l6: a slab of skin with three sensors ----------
const Skin: React.FC<{t: number; on: number; m: ReturnType<typeof useMats>}> = ({t, on, m}) => {
  const xs = [-0.45, 0, 0.45];
  const ats = [B.heat, B.cold, B.pain];
  // "separate sensors": each one pings in turn before anything touches it (so the slab is never idle)
  const ping = (i: number) => { const a = B.L6 + 0.5 + 0.35 * i; return 0.45 * ramp(t, a, 0.12) * (1 - ramp(t, a + 0.3, 0.3)); };
  const hit = (i: number) => Math.max(ping(i), ramp(t, ats[i] - 0.05, 0.18) * (1 - 0.6 * ramp(t, ats[i] + 0.6, 0.5)));
  const near = (i: number) => ramp(t, ats[i] - 0.55, 0.5) * (1 - ramp(t, ats[i] + 0.5, 0.4));
  const cols = [new THREE.Color('#FF6A2A'), COLD, new THREE.Color('#FFFFFF')];
  const flick = 1 + 0.15 * Math.sin(t * 37) + 0.1 * Math.sin(t * 23);
  return (
    <group position={[0, 0.55 + (on - 1) * 0.6, 0]} scale={on}>
      <mesh material={m.skin} position={[0, 0, 0]}><boxGeometry args={[1.5, 0.22, 0.75, 1, 1, 1]} /></mesh>
      {xs.map((x, i) => (
        <group key={i} position={[x, 0.12, 0.08]}>
          <mesh scale={[1, 0.55, 1]}><sphereGeometry args={[0.085, 24, 16]} />
            <meshPhysicalMaterial color={'#c98a74'} roughness={0.25} clearcoat={1} emissive={t < ats[i] - 0.1 ? AMBER : cols[i]} emissiveIntensity={2.2 * hit(i)} />
          </mesh>
          <Glow p={V(0, 0.05, 0)} s={0.5 * hit(i)} o={0.8 * hit(i)} color={cols[i]} />
        </group>
      ))}
      {/* heat: a flame comes down to the first sensor */}
      <group position={[xs[0], 0.33 + 0.3 * (1 - near(0)), 0.08]} scale={near(0) * flick}>
        <mesh><coneGeometry args={[0.07, 0.26, 18]} /><meshBasicMaterial color={'#FF7A22'} transparent opacity={0.9} /></mesh>
        <mesh position={[0, -0.04, 0]}><coneGeometry args={[0.04, 0.15, 14]} /><meshBasicMaterial color={'#FFE3A0'} /></mesh>
      </group>
      <Glow p={V(xs[0], 0.38, 0.08)} s={0.7 * near(0)} o={0.85 * near(0)} color={new THREE.Color('#FF8030')} />
      {/* cold: an ice crystal */}
      <group position={[xs[1], 0.3 + 0.35 * (1 - near(1)), 0.08]} scale={near(1)} rotation={[0.3, t * 1.2, 0.2]}>
        <mesh><octahedronGeometry args={[0.1, 0]} /><meshPhysicalMaterial color={'#bfe8ff'} roughness={0.05} clearcoat={1} emissive={COLD} emissiveIntensity={0.5} flatShading /></mesh>
      </group>
      {/* pain: a needle pokes the third */}
      <group position={[xs[2], 0.2 + 0.5 * (1 - near(2)) - 0.04 * hit(2), 0.08]} scale={near(2)} rotation={[0, 0, 0]}>
        <mesh position={[0, 0.13, 0]} rotation={[Math.PI, 0, 0]} material={m.steel}><coneGeometry args={[0.018, 0.26, 12]} /></mesh>
        <mesh position={[0, 0.3, 0]} material={m.steel}><cylinderGeometry args={[0.03, 0.03, 0.1, 12]} /></mesh>
      </group>
    </group>
  );
};

// ---------- l7: hunger and thirst ----------
const dialTex = () => {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!;
  g.fillStyle = '#16120f'; g.beginPath(); g.arc(128, 128, 126, 0, Math.PI * 2); g.fill();
  g.strokeStyle = '#6a5a48'; g.lineWidth = 6;
  for (let i = 0; i <= 8; i++) { const a = Math.PI * (1.15 + 0.7 * i / 8); g.beginPath(); g.moveTo(128 + 92 * Math.cos(a), 128 + 92 * Math.sin(a)); g.lineTo(128 + 108 * Math.cos(a), 128 + 108 * Math.sin(a)); g.stroke(); }
  g.fillStyle = '#e8dccb'; g.font = 'bold 44px sans-serif'; g.textAlign = 'center'; g.fillText('E', 52, 150); g.fillText('F', 204, 150);
  g.fillStyle = '#FF4A3D'; g.beginPath(); g.arc(128 + 100 * Math.cos(Math.PI * 1.17), 128 + 100 * Math.sin(Math.PI * 1.17), 7, 0, 7); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const Belly: React.FC<{t: number; on: number; m: ReturnType<typeof useMats>}> = ({t, on, m}) => {
  const tex = useMemo(dialTex, []);
  const fuel = 1 - ramp(t, B.hunger - 0.2, 0.7);               // needle F → E
  const ang = Math.PI * (0.85 - 0.7 * fuel);                    // full points right (F), empty left (E)
  const hungry = ramp(t, B.hunger + 0.3, 0.2);
  const water = 1 - ramp(t, B.thirst - 0.25, 0.8) * 0.9;
  const thirsty = ramp(t, B.thirst + 0.3, 0.2);
  const rumble = hungry * (1 - ramp(t, B.hunger + 1.2, 0.3)) * Math.sin(t * 60) * 0.012;
  return (
    <group position={[0, (on - 1) * 0.6, 0]} scale={on}>
      {/* the belly: a rounded body with a gauge on it */}
      <group position={[-0.25 + rumble, 0.62, 0]}>
        <mesh material={m.body} scale={[1, 1.15, 0.85]}><sphereGeometry args={[0.45, 48, 32]} /></mesh>
        <mesh position={[0, 0.05, 0.375]} rotation={[-0.05, 0, 0]}><circleGeometry args={[0.24, 48]} /><meshStandardMaterial map={tex} roughness={0.4} emissive={AMBER} emissiveIntensity={0.25 * hungry} emissiveMap={tex} /></mesh>
        <mesh position={[0, 0.05, 0.385]} rotation={[0, 0, ang - Math.PI / 2]}>
          <planeGeometry args={[0.02, 0.36]} /><meshBasicMaterial color={'#FFB23E'} transparent opacity={0} />
        </mesh>
        <group position={[0, 0.05, 0.39]} rotation={[0, 0, ang]}>
          <mesh position={[0.09, 0, 0]} material={gemMat(0.4 + 0.8 * hungry)}><boxGeometry args={[0.18, 0.018, 0.01]} /></mesh>
        </group>
        <mesh position={[0, 0.05, 0.395]} material={m.steel}><circleGeometry args={[0.02, 16]} /></mesh>
        <Glow p={V(0, 0.05, 0.42)} s={0.7 * hungry} o={0.55 * hungry} />
      </group>
      {/* the glass of water, draining */}
      <group position={[0.55, 0.38, 0.1]}>
        <mesh material={m.glass}><cylinderGeometry args={[0.14, 0.12, 0.5, 32, 1, true]} /></mesh>
        <mesh position={[0, -0.24 + 0.22 * water, 0]} scale={[1, water, 1]}>
          <cylinderGeometry args={[0.125, 0.115, 0.44, 32]} />
          <meshPhysicalMaterial color={'#8fc9e6'} roughness={0.05} clearcoat={1} transparent opacity={0.55} />
        </mesh>
        <mesh position={[0, 0.25, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.14, 0.006, 8, 48]} /><meshBasicMaterial color={AMBER} transparent opacity={thirsty} /></mesh>
        <Glow p={V(0, 0.25, 0)} s={0.6 * thirsty} o={0.5 * thirsty} />
      </group>
    </group>
  );
};

// ---------- the world behind: a dim nerve web with signals travelling through it ----------
const useWeb = () => useMemo(() => {
  const curves: THREE.CatmullRomCurve3[] = [];
  for (let i = 0; i < 48; i++) {
    const r = (k: number) => random(`web${i}-${k}`);
    const a = r(0) * Math.PI * 2, d = 6 + r(1) * 8, y0 = -0.5 + r(2) * 5.5;
    const pts = Array.from({length: 5}, (_, k) => V(
      Math.sin(a + (k - 2) * (0.25 + r(3) * 0.2)) * (d + (r(4 + k) - 0.5) * 2),
      y0 + (k - 2) * (r(10) - 0.5) * 1.6 + Math.sin(k + i) * 0.4,
      Math.cos(a + (k - 2) * (0.25 + r(3) * 0.2)) * (d + (r(9 + k) - 0.5) * 2) - 2));
    const c = new THREE.CatmullRomCurve3(pts);
    // keep strands well clear of the camera path (v1: the camera rose through one at 29.3 s)
    let near = 1e9;
    for (let k = 0; k <= 60; k++) { const cp = camAt((k / 60) * B.total).p; for (let u = 0; u <= 1; u += 0.05) near = Math.min(near, c.getPoint(u).distanceTo(cp)); }
    if (near > 3.0) curves.push(c);
  }
  const geos = curves.map((c) => new THREE.TubeGeometry(c, 48, 0.018, 5, false));
  return {curves, geos};
}, []);
const Web: React.FC<{t: number; lit: number}> = ({t, lit}) => {
  const {curves, geos} = useWeb();
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color: '#7a4e24', transparent: true, opacity: 0.6, fog: true}), []);
  return (
    <group>
      {geos.map((g, i) => <mesh key={i} geometry={g} material={mat} />)}
      {curves.map((c, i) => {
        const sp = 0.05 + random(`sp${i}`) * 0.06, u = (random(`ph${i}`) + t * sp) % 1;
        return <Glow key={i} p={c.getPoint(u)} s={0.35 + 0.25 * lit} o={0.25 + 0.35 * lit} />;
      })}
    </group>
  );
};

// Dust near the lens and in the air (depth).
const Dust: React.FC<{t: number}> = ({t}) => {
  const geo = useMemo(() => {
    const n = 260, p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { p[i * 3] = (random(`dx${i}`) - 0.5) * 9; p[i * 3 + 1] = random(`dy${i}`) * 5; p[i * 3 + 2] = (random(`dz${i}`) - 0.5) * 9; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); return g;
  }, []);
  return (
    <points geometry={geo} position={[0, Math.sin(t * 0.2) * 0.1, 0]} rotation={[0, t * 0.02, 0]}>
      <pointsMaterial map={getGlow()} size={0.06} color={'#c88a48'} transparent opacity={0.5} depthWrite={false} blending={THREE.AdditiveBlending} sizeAttenuation />
    </points>
  );
};

// ---------- stage ----------
const Stage: React.FC<{t: number; m: ReturnType<typeof useMats>}> = ({t, m}) => {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene);
  gl.localClippingEnabled = true;
  scene.background = new THREE.Color('#090706');
  scene.fog = new THREE.Fog('#090706', 10, 28);
  const lit = Array.from({length: N}, (_, i) => gemLit(i, t));
  const nLit = lit.reduce((a, b) => a + b, 0);
  const s = (k: keyof typeof SUBJ) => presence(t, SUBJ[k]);
  const fig = s('fig'), ear = s('ear'), skin = s('skin'), belly = s('belly');
  const ped = Math.max(fig, ear, skin, belly);
  return (
    <>
      <hemisphereLight args={['#5a4634', '#050403', 1.0]} />
      <spotLight position={[2.5, 5, 4]} angle={0.42} penumbra={0.8} intensity={70} color={'#fff1dc'} target-position={[0, 0.8, 0]} />
      <spotLight position={[-2.2, 2.6, -3.2]} angle={0.5} penumbra={0.9} intensity={60} color={'#FFA040'} target-position={[0, 1, 0]} />
      <pointLight position={[0, 0.45, 0]} intensity={0.5 + 0.12 * nLit} distance={3.5} decay={2} color={'#FFA436'} />
      {/* floor and pedestal */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} material={m.floor}><circleGeometry args={[30, 64]} /></mesh>
      <mesh position={[0, 0.03, 0]} material={m.ped}><cylinderGeometry args={[0.78, 0.84, 0.06, 64]} /></mesh>
      <mesh position={[0, 0.062, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.7, 0.74, 64]} /><meshBasicMaterial color={AMBER} transparent opacity={0.25 + 0.4 * ped} /></mesh>
      {/* the ring of sockets */}
      <mesh position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[RR - 0.2, RR + 0.2, 128]} /><meshStandardMaterial color={'#14110f'} roughness={0.35} metalness={0.7} /></mesh>
      {Array.from({length: N}, (_, i) => {
        const p = sockPos(i), sc = i < 6 ? 1 : springy(t, SOCK_IN(i));
        if (sc <= 0.001) return null;
        return (
          <group key={i} position={p} scale={sc}>
            <mesh rotation={[-Math.PI / 2, 0, 0]} material={m.sock}><torusGeometry args={[0.15, 0.03, 12, 40]} /></mesh>
            <mesh position={[0, -0.02, 0]} material={m.sockIn}><cylinderGeometry args={[0.13, 0.13, 0.04, 32]} /></mesh>
            <Glow p={V(0, 0.15, 0)} s={0.9 * lit[i]} o={0.55 * lit[i]} />
          </group>
        );
      })}
      {Array.from({length: N}, (_, i) => {
        const g = gemState(i, t); if (g.vis <= 0.001) return null;
        const spin = t * 0.8 + i;
        return (
          <group key={i} position={g.p} rotation={[0.3, spin, 0.2]} scale={g.vis}>
            <mesh material={gemMat(g.fly ? 0.9 : lit[i])}><octahedronGeometry args={[0.11, 0]} /></mesh>
            {g.fly && <Glow p={V(0, 0, 0)} s={0.5} o={0.8} />}
          </group>
        );
      })}
      {fig > 0.001 && <Figure t={t} which={t < B.L4 ? 1 : 2} m={m} on={fig} />}
      {ear > 0.001 && <Ear t={t} on={ear} m={m} />}
      {skin > 0.001 && <Skin t={t} on={skin} m={m} />}
      {belly > 0.001 && <Belly t={t} on={belly} m={m} />}
      <Web t={t} lit={Math.min(1, nLit / 20)} />
      <Dust t={t} />
    </>
  );
};

const Scene: React.FC<{t: number}> = ({t}) => {
  const m = useMats();
  return (<><Cam t={t} /><Stage t={t} m={m} /></>);
};

// ---------- overlays: the counter and the stamps ----------
const Counter: React.FC<{t: number}> = ({t}) => {
  const lc = litCount(t);
  // the hook counts the five everyone knows plus sense six; l2 holds 5 while the five gems land
  const n = t < B.L2 ? lc + 5 : t < WAVE[4] + 0.4 ? 5 : lc;
  const show = ramp(t, B.six - 0.3, 0.3);
  const of = t >= B.twenty8 + 1.0 ? 'SENSES' : t >= B.twenty ? 'OF 20+' : t >= B.nine ? 'OF AT LEAST 9' : 'SENSES';
  const big = t >= B.five8 - 0.1 && t < B.twenty8 + 0.25 ? '5' : n > 20 ? '20+' : String(n);
  // a little pop each time the number changes
  let last = -1; for (let i = 0; i < N; i++) { const g = GEMS[i]; for (const a of [g.at, g.out, g.back]) if (a !== undefined && a <= t + 0.02 && a > last) last = a; }
  const pp = 1 + 0.12 * Math.exp(-(t - last) * 9);
  const corner = ramp(t, B.L4 - 0.3, 0.45) * (1 - ramp(t, B.L8 - 0.1, 0.45));   // out of the subject's way in l4-l7
  const myth = ramp(t, B.myth - 0.05, 0.12), mythOut = ramp(t, B.nine - 0.2, 0.3);
  const strike = ramp(t, B.five8, 0.25) * (1 - ramp(t, B.twenty8 + 0.2, 0.3));
  const busted = springy(t, B.busted - 0.05);
  return (
    <>
      <div style={{position: 'absolute', top: 480, left: 0, right: 0, textAlign: 'center', fontFamily: SANS, opacity: show, color: '#fff',
        transform: `translate(${310 * corner}px, ${-10 * corner}px) scale(${1 - 0.3 * corner})`}}>
        <div style={{display: 'inline-block', position: 'relative', fontSize: 130, fontWeight: 800, lineHeight: 1, letterSpacing: -4,
          color: ACCENT, transform: `scale(${pp})`, textShadow: '0 0 40px rgba(255,170,60,0.55), 0 4px 24px rgba(0,0,0,0.6)'}}>
          {big}
          {strike > 0 && <div style={{position: 'absolute', left: '-35%', top: '46%', height: 14, width: `${170 * strike}%`, background: RED, borderRadius: 6, transform: 'rotate(-12deg)', boxShadow: '0 0 20px rgba(255,74,61,0.6)'}} />}
        </div>
        <div style={{fontSize: 34, fontWeight: 700, letterSpacing: 6, color: '#e9dccb', marginTop: 4, textShadow: '0 2px 12px rgba(0,0,0,0.8)'}}>{of}</div>
      </div>
      {myth * (1 - mythOut) > 0.01 && (
        <div style={{position: 'absolute', top: 520, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: myth * (1 - mythOut)}}>
          <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 120, color: RED, border: `10px solid ${RED}`, borderRadius: 18, padding: '0 34px',
            transform: `rotate(-10deg) scale(${lerp(1.9, 1, myth)})`, letterSpacing: 6, background: 'rgba(20,6,4,0.35)'}}>MYTH</div>
        </div>
      )}
      {busted > 0.01 && (
        <div style={{position: 'absolute', top: 760, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
          <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 92, color: RED, border: `9px solid ${RED}`, borderRadius: 16, padding: '0 28px',
            transform: `rotate(-8deg) scale(${lerp(1.8, 1, busted)})`, opacity: Math.min(1, busted * 1.5), letterSpacing: 4, background: 'rgba(20,6,4,0.35)'}}>MYTH BUSTED</div>
        </div>
      )}
    </>
  );
};

const NAMES: [number, string][] = [
  [B.six + 0.2, 'SENSE 6: BODY POSITION'], ...WAVE.map((w, i): [number, string] => [w + 0.35, ['SIGHT', 'HEARING', 'SMELL', 'TASTE', 'TOUCH'][i]]),
  [B.muscles, 'POSITION SENSE'], [B.balance - 0.6, 'BALANCE'], [B.heat + 0.1, 'HEAT'], [B.cold + 0.1, 'COLD'], [B.pain + 0.1, 'PAIN'],
  [B.hunger + 0.3, 'HUNGER'], [B.thirst + 0.3, 'THIRST'],
];
const NameTag: React.FC<{t: number}> = ({t}) => {
  let k = -1; NAMES.forEach(([a], i) => { if (t >= a) k = i; });
  if (k < 0) return null;
  const [a, name] = NAMES[k], next = NAMES[k + 1]?.[0] ?? 1e9;
  const hold = k === 6 ? 2.6 : k === 7 ? 1.3 : 1.8;            // position sense and balance explain longer
  const lineEnd = k === 0 ? 1e9 : [B.L2, B.L3, B.L4, B.L5, B.L6, B.L7, B.L8].find((x) => x > a + 0.05) ?? 1e9;   // a tag never outlives its line
  const o = ramp(t, a, 0.12) * (1 - ramp(t, Math.min(a + hold, next, lineEnd - 0.1) - 0.12, 0.12));
  if (o < 0.01 || t > B.L8) return null;
  return (
    <div style={{position: 'absolute', top: 1300, left: 0, right: 0, textAlign: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 54,
      letterSpacing: 5, color: ACCENT, opacity: o, transform: `translateY(${(1 - o) * 14}px)`,
      textShadow: '0 0 26px rgba(255,170,60,0.55), 0 3px 16px rgba(0,0,0,0.9)'}}>{name}</div>
  );
};

const LINES = [
  'Close your [eyes] and [touch] your [nose.]',
  "That's [sense] [six.]",
  'You were told you have [five] [senses.]',
  'Sight, hearing, smell, taste and touch.',
  "That's a [myth.]",
  'Scientists count at least [nine.]',
  'Some count more than [twenty.]',
  'The nose trick works because sensors in your [muscles]',
  'tell your [brain] where your [arm] is.',
  'Deep in your ear, fluid [sloshes] when you tilt.',
  "That's [balance.]",
  'Your skin has separate sensors',
  'for [heat,] [cold] and [pain.]',
  'And sensors inside you feel [hunger] and [thirst.]',
  'So, five senses?',
  'Try more than [twenty.]',
  'Follow for more myths, busted.',
];

export const Film: React.FC<{captions?: boolean; audio?: boolean}> = ({captions = true, audio = false}) => {
  const fr = useCurrentFrame();
  const t = fr / FPS;
  return (
    <AbsoluteFill style={{background: '#090706'}}>
      <Finish fr={fr} bloom={0.8}>
        <ThreeCanvas width={W} height={HGT} dpr={1}
          onCreated={({gl}) => { gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.25; gl.localClippingEnabled = true; }}>
          <Scene t={t} />
        </ThreeCanvas>
      </Finish>
      <Counter t={t} />
      <NameTag t={t} />
      {captions && <Captions t={t} words={words} lines={LINES} accent={ACCENT} font={SANS} top={250} size={64} scrim="10,7,5" />}
      {audio && <Audio src={staticFile('mix.wav')} />}
    </AbsoluteFill>
  );
};
