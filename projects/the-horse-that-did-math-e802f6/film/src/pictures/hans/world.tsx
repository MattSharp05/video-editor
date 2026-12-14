// The world of "The horse that did math": a 1904 Berlin courtyard (cobbles, brick tenement walls, warm daylight),
// Clever Hans (a dark trotter built from parts, right foreleg hinged so the hoof can tap), people built from parts
// (lean at the hip, lift at the neck), a chalkboard on an easel, blinders, and a modern lab for the payoff.
// Colour meanings (one each, whole film):
//   signal (amber)  = the thing to follow: the tapping hoof's strike glow, then the questioner's cue (lean / lift line)
//   problem (red)   = failure: taps that run past the answer
//   second (blue)   = a hidden answer nobody in the frame can see (the turned card, the sealed envelope)
// Physical materials (brick, skin, coat) use literal colours: each line carries `lint-ok` (realistic-3d pack).
// Every floor sits 2 cm above the stage's ground plane with a polygon offset, never coplanar (the precedent film's
// flicker came from a coplanar slab), and every texture is drawn once, deterministically, in useMemo.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {random} from 'remotion';
import {color} from '../../brand/tokens';

export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const k = clamp01(x); return k * k * (3 - 2 * k); };
/** 0 -> 1 over d seconds starting at t0 (seconds since a cue), eased. */
export const after = (s: number, d: number) => smooth(s / d);

const M = {
  brick: '#7e4632', mortar: '#9c8c74', plaster: '#d8c3a0', stone: '#8d8577', cobble: '#7d746a', gap: '#3b332c', // lint-ok: physical materials
  glass: '#2a3138', frame: '#b9ae9c', wood: '#6b4a2e', darkwood: '#3b2a1c', board: '#1f2a24', chalk: '#f1efe6', // lint-ok: physical materials
  coat: '#2b211b', coatHi: '#4a372a', mane: '#14100d', hoof: '#1b1714', skin: '#d9a88a', beard: '#eeeae2', // lint-ok: physical materials
  suit: '#23262c', suit2: '#3a3430', suit3: '#4a4038', uniform: '#4a5560', hat: '#1c1a18', shirt: '#ece6da', // lint-ok: physical materials
  leather: '#2a1d14', labWall: '#e9edf0', labDesk: '#c9cfd4', labcoat: '#f4f6f7', envelope: '#efe6d2', dress: '#5a3a4a', // lint-ok: physical materials
  sun: '#ffd7a3', sky: '#cfe0f2', bounce: '#b48a63', // lint-ok: light colours (warm afternoon sun, blue sky fill, brick bounce)
};

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat?: [number, number]) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
};
const shade = (hex: string, k: number) => { const c = new THREE.Color(hex); c.multiplyScalar(k); return `#${c.getHexString()}`; };

// ───────── materials and textures (built once)
const useBrick = () => useMemo(() => canvasTex(1024, 1024, (g) => {
  g.fillStyle = M.mortar; g.fillRect(0, 0, 1024, 1024);
  const bh = 32, bw = 96;
  for (let r = 0; r < 1024 / bh; r++) for (let c = -1; c < 1024 / bw + 1; c++) {
    const x = c * bw + (r % 2 ? bw / 2 : 0), k = 0.78 + 0.38 * random(`b${r}-${c}`);
    g.fillStyle = shade(M.brick, k); g.fillRect(x + 3, r * bh + 3, bw - 6, bh - 6);
    g.fillStyle = `rgba(0,0,0,${0.08 * random(`bs${r}-${c}`)})`; g.fillRect(x + 3, r * bh + bh * 0.6, bw - 6, bh * 0.4 - 3);
  }
  // soot and rain streaks, darker toward the ground
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(40,30,25,${0.05 + 0.06 * random(`st${i}`)})`; g.fillRect(random(`sx${i}`) * 1024, random(`sy${i}`) * 400, 6 + 20 * random(`sw${i}`), 300 + 500 * random(`sl${i}`)); }
}, [3, 3]), []);
const useCobble = () => useMemo(() => {
  const draw = (bump: boolean) => (g: CanvasRenderingContext2D) => {
    g.fillStyle = bump ? '#000' : M.gap; g.fillRect(0, 0, 1024, 1024); // lint-ok: bump map black
    const n = 16, s = 1024 / n;
    for (let r = 0; r < n; r++) for (let c = 0; c < n + 1; c++) {
      const x = c * s + (r % 2 ? s / 2 : 0) - s / 2 + (random(`cx${r}-${c}`) - 0.5) * 8, y = r * s + (random(`cy${r}-${c}`) - 0.5) * 8;
      const k = 0.7 + 0.5 * random(`ck${r}-${c}`);
      const gr = g.createRadialGradient(x + s / 2, y + s / 2, 2, x + s / 2, y + s / 2, s * 0.55);
      if (bump) { gr.addColorStop(0, '#fff'); gr.addColorStop(1, '#222'); } // lint-ok: bump map greys
      else { gr.addColorStop(0, shade(M.cobble, k * 1.15)); gr.addColorStop(1, shade(M.cobble, k * 0.7)); }
      g.fillStyle = gr; g.beginPath(); g.ellipse(x + s / 2, y + s / 2, s * 0.44, s * 0.4, random(`cr${r}-${c}`), 0, Math.PI * 2); g.fill();
    }
  };
  return {map: canvasTex(1024, 1024, draw(false), [6, 6]), bump: canvasTex(1024, 1024, draw(true), [6, 6])};
}, []);

// ───────── lights: warm low sun and sky fill (the stage adds its white key with shadows)
export const DayLight: React.FC<{k?: number}> = ({k = 1}) => (
  <>
    <directionalLight position={[-7, 8, 6]} intensity={2.2 * k} color={M.sun} />
    <hemisphereLight args={[M.sky, M.bounce, 0.55 * k]} />
  </>
);

// ───────── the courtyard: cobbles, three brick walls with windows, a gate arch on the left wall
const Window: React.FC<{p: V3; ry?: number}> = ({p, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>
    <mesh position={[0, 0, 0.02]}><boxGeometry args={[1.0, 1.6, 0.06]} /><meshStandardMaterial color={M.frame} roughness={0.7} /></mesh>
    <mesh position={[0, 0, 0.06]}><boxGeometry args={[0.84, 1.44, 0.02]} /><meshStandardMaterial color={M.glass} roughness={0.15} metalness={0.3} /></mesh>
    <mesh position={[0, 0, 0.08]}><boxGeometry args={[0.05, 1.44, 0.03]} /><meshStandardMaterial color={M.frame} roughness={0.7} /></mesh>
    <mesh position={[0, 0.25, 0.08]}><boxGeometry args={[0.84, 0.05, 0.03]} /><meshStandardMaterial color={M.frame} roughness={0.7} /></mesh>
    <mesh position={[0, -0.86, 0.12]}><boxGeometry args={[1.15, 0.08, 0.2]} /><meshStandardMaterial color={M.stone} roughness={0.8} /></mesh>
  </group>
);

export const Courtyard: React.FC<{depth?: number}> = ({depth = -7}) => {
  const brick = useBrick(); const cob = useCobble();
  const wins = useMemo(() => {
    const out: {p: V3; ry: number}[] = [];
    for (let f = 0; f < 4; f++) for (let i = -3; i <= 3; i++) out.push({p: [i * 2.2, 2.6 + f * 3, depth + 0.01], ry: 0});
    for (let f = 0; f < 4; f++) for (let j = 0; j < 4; j++) { out.push({p: [-6.99, 2.6 + f * 3, depth + 2 + j * 2.6], ry: Math.PI / 2}); out.push({p: [6.99, 2.6 + f * 3, depth + 2 + j * 2.6], ry: -Math.PI / 2}); }
    return out;
  }, [depth]);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, depth + 9]} receiveShadow>
        <planeGeometry args={[14, 22]} />
        <meshStandardMaterial map={cob.map} bumpMap={cob.bump} bumpScale={2.5} roughness={0.86} polygonOffset polygonOffsetFactor={-2} polygonOffsetUnits={-2} />
      </mesh>
      {/* back wall + plinth */}
      <mesh position={[0, 7, depth - 0.15]} receiveShadow><boxGeometry args={[14.6, 14, 0.3]} /><meshStandardMaterial map={brick} roughness={0.92} /></mesh>
      <mesh position={[0, 0.5, depth + 0.06]}><boxGeometry args={[14, 1.0, 0.12]} /><meshStandardMaterial color={M.plaster} roughness={0.9} /></mesh>
      {/* side walls */}
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh position={[s * 7.15, 7, depth + 9]} receiveShadow><boxGeometry args={[0.3, 14, 18]} /><meshStandardMaterial map={brick} roughness={0.92} /></mesh>
          <mesh position={[s * 6.94, 0.5, depth + 9]}><boxGeometry args={[0.12, 1.0, 18]} /><meshStandardMaterial color={M.plaster} roughness={0.9} /></mesh>
        </group>
      ))}
      {wins.map((w, i) => <Window key={i} p={w.p} ry={w.ry} />)}
      {/* a cart wheel and barrels against the back wall: the place is lived in */}
      <mesh position={[4.6, 0.62, depth + 0.45]} castShadow><torusGeometry args={[0.6, 0.05, 8, 32]} /><meshStandardMaterial color={M.darkwood} roughness={0.8} /></mesh>
      {[[-4.8, depth + 0.7], [-4.1, depth + 0.9]].map(([x, z], i) => (
        <mesh key={i} position={[x, 0.45, z]} castShadow><cylinderGeometry args={[0.33, 0.33, 0.9, 20]} /><meshStandardMaterial color={M.wood} roughness={0.8} /></mesh>
      ))}
    </group>
  );
};

// ───────── the chalkboard on an easel: the sum in chalk, drawn once per text
export const Chalkboard: React.FC<{p: V3; text: string; ry?: number; s?: number}> = ({p, text, ry = 0, s = 1}) => {
  const tex = useMemo(() => canvasTex(512, 384, (g) => {
    g.fillStyle = M.board; g.fillRect(0, 0, 512, 384);
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,255,${0.03 * random(`sm${i}`)})`; g.fillRect(random(`smx${i}`) * 512, random(`smy${i}`) * 384, 80, 14); }
    g.fillStyle = M.chalk; g.font = `bold ${text.length > 6 ? 104 : 150}px Georgia, serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(text, 256, 200);
  }), [text]);
  return (
    <group position={p} rotation={[0, ry, 0]} scale={s}>
      {[-0.42, 0.42].map((x) => <mesh key={x} position={[x, 0.75, 0.08]} rotation={[0.12, 0, 0]} castShadow><boxGeometry args={[0.06, 1.6, 0.06]} /><meshStandardMaterial color={M.wood} /></mesh>)}
      <mesh position={[0, 0.7, -0.22]} rotation={[-0.25, 0, 0]}><boxGeometry args={[0.05, 1.5, 0.05]} /><meshStandardMaterial color={M.wood} /></mesh>
      <mesh position={[0, 1.18, 0.12]} rotation={[0.12, 0, 0]} castShadow><boxGeometry args={[1.08, 0.82, 0.05]} /><meshStandardMaterial color={M.wood} /></mesh>
      <mesh position={[0, 1.18, 0.148]} rotation={[0.12, 0, 0]}><planeGeometry args={[0.98, 0.72]} /><meshStandardMaterial map={tex} roughness={0.95} /></mesh>
    </group>
  );
};

// ───────── Hans: a dark trotter facing +x, origin on the ground under the middle of the body.
// tap: 0 = foot planted, 1 = right forefoot raised (knee bent, pawing); head: head nod / turn; blinders.
const Seg: React.FC<{a: V3; b: V3; r0: number; r1: number; mat: THREE.Material}> = ({a, b, r0, r1, mat}) => {
  const {pos, quat, len} = useMemo(() => {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A);
    return {pos: A.clone().add(B).multiplyScalar(0.5), quat: new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()), len: d.length()};
  }, [a[0], a[1], a[2], b[0], b[1], b[2]]);
  return <mesh position={pos} quaternion={quat} material={mat} castShadow><cylinderGeometry args={[r1, r0, len, 14]} /></mesh>;
};
const Leg: React.FC<{p: V3; front: boolean; up: number; knee: number; coat: THREE.Material; hoof: THREE.Material}> = ({p, front, up, knee, coat, hoof}) => {
  const l1 = front ? 0.52 : 0.55, l2 = front ? 0.6 : 0.6;
  return (
    <group position={p} rotation={[0, 0, up]}>
      <mesh position={[0, -l1 / 2 + 0.05, 0]} material={coat} castShadow scale={[1, 1, 0.8]}><capsuleGeometry args={[front ? 0.1 : 0.12, l1, 6, 12]} /></mesh>
      <group position={[0, -l1, 0]} rotation={[0, 0, knee]}>
        <mesh position={[0, -l2 / 2 + 0.06, 0]} material={coat} castShadow><cylinderGeometry args={[0.055, 0.045, l2, 10]} /></mesh>
        <mesh position={[0, -l2 + 0.05, 0]} material={coat} castShadow><sphereGeometry args={[0.07, 12, 10]} /></mesh>
        <mesh position={[0.02, -l2 - 0.02, 0]} material={hoof} castShadow><cylinderGeometry args={[0.065, 0.085, 0.1, 14]} /></mesh>
      </group>
    </group>
  );
};
export const Horse: React.FC<{p: V3; ry?: number; tap: number; nod?: number; turn?: number; blinders?: boolean; t: number; glow?: number; glowColor?: string; eyeGlow?: number}> =
  ({p, ry = 0, tap, nod = 0, turn = 0, blinders = false, t, glow = 0, glowColor, eyeGlow = 0}) => {
  const coatMap = useMemo(() => canvasTex(256, 256, (g) => {
    g.fillStyle = '#ffffff'; g.fillRect(0, 0, 256, 256); // lint-ok: neutral base (the colour comes from the material)
    for (let i = 0; i < 260; i++) { const v = 200 + Math.round(55 * random(`hc${i}`)); g.fillStyle = `rgba(${v},${v - 8},${v - 16},0.35)`;
      g.beginPath(); g.ellipse(random(`hx${i}`) * 256, random(`hy${i}`) * 256, 6 + 14 * random(`hr${i}`), 3 + 6 * random(`hq${i}`), random(`ha${i}`) * 3, 0, Math.PI * 2); g.fill(); }
  }, [2, 2]), []);
  const coat = useMemo(() => new THREE.MeshPhysicalMaterial({map: coatMap, color: M.coat, roughness: 0.66, sheen: 0.8, sheenRoughness: 0.5, sheenColor: new THREE.Color(M.coatHi), clearcoat: 0.04}), [coatMap]);
  const mane = useMemo(() => new THREE.MeshStandardMaterial({color: M.mane, roughness: 0.85}), []);
  const hoof = useMemo(() => new THREE.MeshStandardMaterial({color: M.hoof, roughness: 0.6}), []);
  const leather = useMemo(() => new THREE.MeshStandardMaterial({color: M.leather, roughness: 0.55}), []);
  const breathe = 1 + 0.012 * Math.sin(t * 2.1);
  // render redo 2026-12-14 (motion readout median 3 movers/s): the horse is never still: tail swish, ear flicks, a neck bob
  const tail = 0.28 * Math.sin(t * 1.3), tailY = 0.22 * Math.sin(t * 0.83 + 1);
  const ear = (s: number) => 0.35 * Math.max(0, Math.sin(t * 1.9 + s * 1.3)) ** 3;
  const bob = 0.05 * Math.sin(t * 1.6);
  // the tap: the upper leg swings forward, the knee folds back; a planted foot stays planted (up = 0, knee = 0)
  const up = 0.55 * tap, knee = -1.25 * tap;
  return (
    <group position={p} rotation={[0, ry, 0]}>
      {/* body */}
      <mesh position={[0, 1.24, 0]} rotation={[0, 0, Math.PI / 2]} scale={[0.86 * breathe, 1, 0.74 * breathe]} material={coat} castShadow><capsuleGeometry args={[0.36, 1.05, 10, 20]} /></mesh>
      <mesh position={[-0.55, 1.28, 0]} scale={[1, 0.82, 0.8]} material={coat} castShadow><sphereGeometry args={[0.42, 18, 14]} /></mesh>
      <mesh position={[0.55, 1.3, 0]} scale={[1, 0.88, 0.76]} material={coat} castShadow><sphereGeometry args={[0.4, 18, 14]} /></mesh>
      {/* neck and head */}
      <group position={[0.78, 1.45, 0]} rotation={[turn, 0, -0.75 + 0.12 * nod + bob]}>
        <mesh position={[0, 0.42, 0]} scale={[1, 1, 0.72]} material={coat} castShadow><cylinderGeometry args={[0.17, 0.36, 0.95, 16]} /></mesh>
        {Array.from({length: 12}, (_, i) => <mesh key={`m${i}`} position={[-0.2 - 0.02 * Math.sin(i), 0.05 + i * 0.075, (i % 2 ? 0.05 : -0.03)]} rotation={[0, 0, 0.9 + 0.25 * random(`mr${i}`) + 0.05 * Math.sin(t * 1.7 + i)]} material={mane} castShadow><boxGeometry args={[0.025, 0.16 + 0.08 * random(`ml${i}`), 0.05]} /></mesh>)}
        <mesh position={[-0.17, 0.47, 0]} scale={[0.7, 1.05, 0.32]} material={mane} castShadow><cylinderGeometry args={[0.15, 0.24, 1.0, 10]} /></mesh>
        <group position={[0, 0.9, 0]} rotation={[0, 0, -1.6]} scale={1.15}>
          <mesh position={[0, 0.25, 0]} scale={[1, 1, 0.78]} material={coat} castShadow><cylinderGeometry args={[0.09, 0.15, 0.6, 14]} /></mesh>
          <mesh position={[0, 0.02, 0]} scale={[1.1, 1, 0.85]} material={coat} castShadow><sphereGeometry args={[0.16, 14, 12]} /></mesh>
          <mesh position={[0, 0.56, 0]} scale={[1.05, 0.7, 0.85]} material={coat} castShadow><sphereGeometry args={[0.1, 12, 10]} /></mesh>
          <mesh position={[0.09, 0.1, 0]} scale={[0.9, 1.2, 0.95]} material={coat} castShadow><sphereGeometry args={[0.13, 14, 10]} /></mesh>
          {[-1, 1].map((s) => <mesh key={`n${s}`} position={[-0.03, 0.62, s * 0.045]}><sphereGeometry args={[0.018, 8, 6]} /><meshStandardMaterial color={M.mane} roughness={0.9} /></mesh>)}
          {/* ears, eyes, forelock */}
          {[-1, 1].map((s) => <mesh key={`e${s}`} position={[-0.12, -0.06, s * 0.06]} rotation={[s * 0.3 + s * ear(s), 0, 2.3 - ear(s)]} material={coat} castShadow><coneGeometry args={[0.035, 0.16, 8]} /></mesh>)}
          {[-1, 1].map((s) => <mesh key={`y${s}`} position={[-0.07, 0.12, s * 0.115]}><sphereGeometry args={[0.025, 14, 10]} /><meshStandardMaterial color={M.hoof} roughness={0.08} /></mesh>)}
          {/* catch-light, and on "reading" the questioner's amber cue reflected in the near eye */}
          <mesh position={[-0.078, 0.128, 0.137]}><sphereGeometry args={[0.006, 8, 6]} /><meshBasicMaterial color={M.chalk} toneMapped={false} /></mesh>
          {eyeGlow > 0.01 && <mesh position={[-0.064, 0.118, 0.139]}><sphereGeometry args={[0.009, 10, 8]} /><meshBasicMaterial color={color.signal} transparent opacity={eyeGlow} toneMapped={false} /></mesh>}
          {/* bridle */}
          <mesh position={[0, 0.3, 0]} rotation={[0, 0, 0]} scale={[1, 1, 0.85]} material={leather}><torusGeometry args={[0.135, 0.014, 6, 20]} /></mesh>
          {blinders && [-1, 1].map((s) => (
            <mesh key={`b${s}`} position={[-0.05, 0.12, s * 0.17]} rotation={[s * 0.18, 0, 0]} material={leather} castShadow><boxGeometry args={[0.3, 0.2, 0.03]} /></mesh>
          ))}
        </group>
      </group>
      {/* legs: front at +x, the right fore (near the camera, +z) taps */}
      <Leg p={[0.68, 1.05, 0.2]} front up={up} knee={knee} coat={coat} hoof={hoof} />
      <Leg p={[0.68, 1.05, -0.2]} front up={0} knee={0} coat={coat} hoof={hoof} />
      <Leg p={[-0.66, 1.08, 0.2]} front={false} up={-0.05} knee={0.08} coat={coat} hoof={hoof} />
      <Leg p={[-0.66, 1.08, -0.2]} front={false} up={-0.05} knee={0.08} coat={coat} hoof={hoof} />
      {/* tail */}
      <group position={[-0.95, 1.4, 0]} rotation={[tail, tailY, -0.35]}>
        <mesh position={[0, -0.4, 0]} material={mane} castShadow><coneGeometry args={[0.12, 0.9, 10]} /></mesh>
      </group>
      {/* the strike glow under the tapping hoof */}
      {glow > 0.01 && (
        <mesh position={[0.95, 0.04, 0.2]} rotation={[-Math.PI / 2, 0, 0]}>
          <ringGeometry args={[0.08, 0.08 + 0.3 * glow, 32]} />
          <meshBasicMaterial color={glowColor ?? color.signal} transparent opacity={0.9 * Math.min(1, glow * 5) * (1 - glow * 0.7)} toneMapped={false} depthWrite={false} />
        </mesh>
      )}
    </group>
  );
};
/** Tap state at time t for a tapping run: lift 0..1 and the strike glow (0..1 just after each strike). */
export const tapping = (t: number, period = 0.62, phase = 0) => {
  const u = (((t + phase) / period) % 1 + 1) % 1;
  // up over the first 55 %, a quick strike down by 75 %, planted till the end
  const lift = u < 0.55 ? Math.sin((u / 0.55) * Math.PI / 2) : u < 0.75 ? Math.cos(((u - 0.55) / 0.2) * Math.PI / 2) : 0;
  const glow = u >= 0.75 ? (u - 0.75) / 0.25 : 0;
  return {lift, glow, n: Math.floor((t + phase) / period)};
};

/** A dust puff at the hoof on each strike (a few seeded motes rising and fading). */
export const Dust: React.FC<{p: V3; g: number; seed: string}> = ({p, g, seed}) => g <= 0 ? null : (
  <group position={p}>
    {Array.from({length: 9}, (_, i) => {
      const a = random(`${seed}${i}`) * Math.PI * 2, r = 0.08 + 0.3 * g * random(`${seed}r${i}`);
      return <mesh key={i} position={[Math.cos(a) * r, 0.03 + 0.18 * g * random(`${seed}h${i}`), Math.sin(a) * r]}>
        <sphereGeometry args={[0.03 + 0.04 * g, 6, 5]} /><meshStandardMaterial color={M.plaster} transparent opacity={0.55 * (1 - g)} depthWrite={false} />
      </mesh>;
    })}
  </group>
);

// ───────── people: facing +x, origin at the feet. lean (rad, forward at the hip), lift (rad, head up at the neck).
export type Look = {coat: string; hat?: 'bowler' | 'homburg' | 'cap' | 'none' | 'bonnet'; beard?: boolean; glasses?: boolean; skirt?: boolean; notebook?: boolean; h?: number; card?: boolean; cardColor?: string};
export const Person: React.FC<{p: V3; ry?: number; look: Look; lean?: number; lift?: number; arm?: number; t: number; seed?: number; trace?: number; idle?: number}> =
  ({p, ry = 0, look, lean = 0, lift = 0, arm = 0, t, seed = 0, trace = 0, idle = 0.15}) => {
  const coat = useMemo(() => new THREE.MeshStandardMaterial({color: look.coat, roughness: 0.85}), [look.coat]);
  const skin = useMemo(() => new THREE.MeshStandardMaterial({color: M.skin, roughness: 0.6}), []);
  const dark = useMemo(() => new THREE.MeshStandardMaterial({color: M.hat, roughness: 0.7}), []);
  const h = look.h ?? 1;
  // idle (0..1): weight shifts, head turns and, in the crowd, every third person gestures (render redo: a frozen crowd read as a still)
  const sway = (0.012 + 0.05 * idle) * Math.sin(t * 1.1 + seed * 2.3);
  const yaw = 0.45 * idle * Math.sin(t * 0.9 + seed * 1.7);
  const gest = idle >= 0.8 && seed % 3 === 0 ? 0.55 * Math.max(0, Math.sin(t * 1.2 + seed)) : 0;
  arm = Math.max(arm, gest);
  return (
    <group position={p} rotation={[0, ry, 0]} scale={h}>
      {look.skirt
        ? <mesh position={[0, 0.48, 0]} material={coat} castShadow><cylinderGeometry args={[0.17, 0.3, 0.96, 16]} /></mesh>
        : [-0.09, 0.09].map((z) => <mesh key={z} position={[0, 0.45, z]} material={dark} castShadow><cylinderGeometry args={[0.07, 0.06, 0.9, 10]} /></mesh>)}
      {!look.skirt && <mesh position={[0, 0.68, 0]} material={coat} castShadow scale={[0.85, 1, 1]}><cylinderGeometry args={[0.22, 0.27, 0.5, 16, 1, true]} /></mesh>}
      {[-0.09, 0.09].map((z) => <mesh key={`s${z}`} position={[0.05, 0.04, z]} material={dark} castShadow><boxGeometry args={[0.24, 0.08, 0.1]} /></mesh>)}
      {/* upper body pivots at the hip */}
      <group position={[0, 0.92, 0]} rotation={[0, 0, -lean - sway]}>
        <mesh position={[0, 0.2, 0]} material={coat} castShadow scale={[0.8, 1, 1]}><cylinderGeometry args={[0.2, 0.23, 0.5, 16]} /></mesh>
        <mesh position={[0, 0.5, 0]} material={coat} castShadow scale={[0.75, 0.6, 1]}><sphereGeometry args={[0.24, 16, 12]} /></mesh>
        {/* arms: the near one can raise (holding a card or pointing) */}
        <group position={[0, 0.55, 0.25]} rotation={[0, 0, -arm * 1.3]}>
          <mesh position={[0.02, -0.25, 0]} material={coat} castShadow><capsuleGeometry args={[0.055, 0.42, 4, 10]} /></mesh>
          <mesh position={[0.05, -0.54, 0]} material={skin}><sphereGeometry args={[0.05, 10, 8]} /></mesh>
          {look.card && <mesh position={[0.08, -0.62, 0]} rotation={[0, Math.PI / 2, 0]}><boxGeometry args={[0.3, 0.22, 0.01]} /><meshStandardMaterial color={look.cardColor ?? M.envelope} roughness={0.8} /></mesh>}
        </group>
        <group position={[0, 0.55, -0.25]}>
          <mesh position={[0.06, -0.24, 0]} rotation={[0, 0, 0.25]} material={coat} castShadow><capsuleGeometry args={[0.055, 0.42, 4, 10]} /></mesh>
          {look.notebook && <mesh position={[0.2, -0.43, 0.02]} rotation={[0, 0, 0.3]}><boxGeometry args={[0.16, 0.22, 0.03]} /><meshStandardMaterial color={M.shirt} roughness={0.9} /></mesh>}
        </group>
        {/* head pivots at the neck */}
        <group position={[0, 0.66, 0]} rotation={[0, yaw, lift]}>
          <mesh position={[0, 0.05, 0]} material={skin}><cylinderGeometry args={[0.05, 0.06, 0.1, 10]} /></mesh>
          <mesh position={[0.01, 0.2, 0]} material={skin} castShadow scale={[1, 1.15, 0.92]}><sphereGeometry args={[0.11, 18, 14]} /></mesh>
          <mesh position={[0.11, 0.18, 0]} material={skin}><coneGeometry args={[0.022, 0.06, 8]} /></mesh>
          <mesh position={[0.095, 0.24, 0.045]}><sphereGeometry args={[0.012, 8, 6]} /><meshStandardMaterial color={M.hoof} /></mesh>
          <mesh position={[-0.02, 0.24, 0]} scale={[1.02, 1.0, 0.96]}><sphereGeometry args={[0.115, 16, 10, Math.PI * 0.55, Math.PI * 1.25, 0, Math.PI * 0.62]} /><meshStandardMaterial color={look.beard ? M.beard : M.wood} roughness={0.9} side={THREE.DoubleSide} /></mesh>
          {look.beard && <mesh position={[0.05, 0.09, 0]} scale={[0.9, 1.2, 1]}><sphereGeometry args={[0.1, 14, 10]} /><meshStandardMaterial color={M.beard} roughness={0.95} /></mesh>}
          {look.glasses && [-1, 1].map((s) => <mesh key={s} position={[0.105, 0.235, s * 0.04]} rotation={[0, Math.PI / 2, 0]}><torusGeometry args={[0.026, 0.005, 6, 16]} /><meshStandardMaterial color={M.hat} metalness={0.6} roughness={0.3} /></mesh>)}
          {look.hat === 'bowler' && <><mesh position={[0, 0.33, 0]} material={dark} castShadow><sphereGeometry args={[0.12, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh><mesh position={[0, 0.32, 0]} material={dark}><cylinderGeometry args={[0.18, 0.18, 0.015, 20]} /></mesh></>}
          {look.hat === 'homburg' && <><mesh position={[0, 0.38, 0]} material={dark} castShadow><cylinderGeometry args={[0.11, 0.125, 0.14, 16]} /></mesh><mesh position={[0, 0.31, 0]} material={dark}><cylinderGeometry args={[0.2, 0.2, 0.015, 20]} /></mesh></>}
          {look.hat === 'cap' && <mesh position={[0, 0.33, 0]} material={dark} castShadow><cylinderGeometry args={[0.125, 0.125, 0.08, 16]} /></mesh>}
          {look.hat === 'bonnet' && <mesh position={[-0.02, 0.3, 0]} castShadow><sphereGeometry args={[0.15, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshStandardMaterial color={look.coat} roughness={0.8} /></mesh>}
          {/* the cue made visible: a short amber trail above the head while it moves */}
          {trace > 0.01 && <mesh position={[0.02, 0.5, 0]} rotation={[0, Math.PI / 2, 0]}>
            <torusGeometry args={[0.2, 0.02, 6, 32, Math.PI]} />
            <meshBasicMaterial color={color.signal} transparent opacity={trace} toneMapped={false} depthWrite={false} />
          </mesh>}
        </group>
      </group>
    </group>
  );
};

/** Where a person's eye is (world), for guide lines: the same chain of transforms as Person. */
export const eyeOf = (p: V3, ry: number, lean: number, lift: number, h = 1): V3 => {
  const v = new THREE.Vector3(0.095, 0.24, 0);
  v.applyAxisAngle(new THREE.Vector3(0, 0, 1), lift).add(new THREE.Vector3(0, 0.66, 0));
  v.applyAxisAngle(new THREE.Vector3(0, 0, 1), -lean).add(new THREE.Vector3(0, 0.92, 0));
  v.multiplyScalar(h).applyAxisAngle(new THREE.Vector3(0, 1, 0), ry).add(new THREE.Vector3(...p));
  return [v.x, v.y, v.z];
};

/** A dotted guide line between two points (the questioner's gaze), drawn on with k 0..1. */
export const Dots: React.FC<{a: V3; b: V3; k: number; c?: string; n?: number; r?: number}> = ({a, b, k, c, n = 16, r = 0.018}) => (
  <group>
    {Array.from({length: n}, (_, i) => {
      const u = i / (n - 1); if (u > k) return null;
      return <mesh key={i} position={[a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]}>
        <sphereGeometry args={[r, 8, 6]} /><meshBasicMaterial color={c ?? color.signal} toneMapped={false} />
      </mesh>;
    })}
  </group>
);

/** The 1904 crowd: people in coats and hats standing in an arc behind, each with a seeded look and idle sway. */
const CROWD_COATS = [M.suit, M.suit2, M.suit3, M.uniform, M.dress, M.coat];
const HATS: Look['hat'][] = ['bowler', 'homburg', 'cap', 'homburg', 'bonnet', 'bowler'];
export const Crowd: React.FC<{t: number; n?: number; z?: number; spread?: number; shift?: number; seed?: string}> = ({t, n = 9, z = -3.2, spread = 5.5, shift = 2, seed = 'cr'}) => (
  <group>
    {Array.from({length: n}, (_, i) => {
      const k = Math.floor(random(`${seed}k${i}`) * 6), x = -spread / 2 + (spread * (i + 0.5)) / n + (random(`${seed}x${i}`) - 0.5) * 0.4;
      const look: Look = {coat: CROWD_COATS[k], hat: HATS[k], skirt: k === 4, beard: random(`${seed}b${i}`) > 0.75, h: 0.93 + 0.12 * random(`${seed}h${i}`)};
      return <Person key={i} p={[x, 0, z + (random(`${seed}z${i}`) - 0.5) * 1.0 + Math.abs(x) * 0.15]} ry={Math.PI / 2 + (x > 0 ? 0.35 : -0.35) - 0.2 * Math.sign(x)}
        look={look} lean={0.03 * Math.sin(t * 1.3 + i * 1.9) * shift} t={t} seed={i} idle={1} />;
    })}
  </group>
);

// ───────── the modern lab: pale walls, a desk, a sealed envelope (the hidden answer), a lamp
export const Lab: React.FC<{t: number}> = () => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]} receiveShadow><planeGeometry args={[16, 16]} /><meshStandardMaterial color={M.labDesk} roughness={0.6} polygonOffset polygonOffsetFactor={-2} polygonOffsetUnits={-2} /></mesh>
    <mesh position={[0, 5, -4]} receiveShadow><boxGeometry args={[16, 10, 0.2]} /><meshStandardMaterial color={M.labWall} roughness={0.9} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 6, 5, 2]} receiveShadow><boxGeometry args={[0.2, 10, 12]} /><meshStandardMaterial color={M.labWall} roughness={0.9} /></mesh>)}
    {/* window light panel on the back wall */}
    <mesh position={[2.4, 2.4, -3.88]}><planeGeometry args={[2.4, 1.8]} /><meshBasicMaterial color={M.sky} toneMapped={false} /></mesh>
    <mesh position={[-2.6, 2.0, -3.75]} castShadow><boxGeometry args={[2.4, 0.05, 0.4]} /><meshStandardMaterial color={M.labDesk} /></mesh>
    {Array.from({length: 14}, (_, i) => <mesh key={`bn${i}`} position={[-3.6 + i * 0.15, 2.2, -3.7]}><boxGeometry args={[0.1, 0.34, 0.3]} /><meshStandardMaterial color={[M.uniform, M.dress, M.labDesk, M.suit][i % 4]} roughness={0.7} /></mesh>)}
    <mesh position={[0.6, 1.02, -0.3]} castShadow><boxGeometry args={[0.6, 0.38, 0.03]} /><meshStandardMaterial color={M.hat} roughness={0.3} /></mesh>
    <mesh position={[0.6, 0.8, -0.3]}><boxGeometry args={[0.06, 0.12, 0.06]} /><meshStandardMaterial color={M.hat} /></mesh>
    {/* desk */}
    <mesh position={[0, 0.74, 0]} castShadow receiveShadow><boxGeometry args={[2.2, 0.05, 1.0]} /><meshStandardMaterial color={M.frame} roughness={0.4} /></mesh>
    {[[-1, -0.42], [1, -0.42], [-1, 0.42], [1, 0.42]].map(([x, z], i) => <mesh key={i} position={[x, 0.37, z]} castShadow><boxGeometry args={[0.05, 0.74, 0.05]} /><meshStandardMaterial color={M.hat} metalness={0.5} /></mesh>)}
    {/* lamp */}
    <mesh position={[-0.85, 0.95, -0.3]} castShadow><cylinderGeometry args={[0.02, 0.02, 0.4, 8]} /><meshStandardMaterial color={M.hat} /></mesh>
    <mesh position={[-0.78, 1.15, -0.3]} rotation={[0, 0, -0.6]}><coneGeometry args={[0.12, 0.16, 16, 1, true]} /><meshStandardMaterial color={M.hat} side={THREE.DoubleSide} /></mesh>
  </group>
);
/** The sealed envelope on the desk: the answer nobody at the table can see. */
export const Envelope: React.FC<{p: V3; glow: number}> = ({p, glow}) => (
  <group position={p}>
    <mesh castShadow><boxGeometry args={[0.52, 0.014, 0.34]} /><meshStandardMaterial color={M.envelope} roughness={0.8} emissive={color.second} emissiveIntensity={0.8 * glow} /></mesh>
    <mesh position={[0, 0.008, 0]} rotation={[-Math.PI / 2, 0, Math.PI / 4]}><planeGeometry args={[0.24, 0.24]} /><meshStandardMaterial color={shade(M.envelope, 0.9)} roughness={0.8} /></mesh>
    <mesh position={[0, 0.012, 0.02]}><cylinderGeometry args={[0.05, 0.05, 0.012, 18]} /><meshStandardMaterial color={color.problem} roughness={0.4} /></mesh>
  </group>
);
export const LAB_LOOKS = {researcher: {coat: M.labcoat, hat: 'none', glasses: true} as Look, subject: {coat: M.uniform, hat: 'none'} as Look};
export const LOOKS = {
  owner: {coat: M.suit2, hat: 'homburg', beard: true} as Look,
  pfungst: {coat: M.suit, hat: 'bowler', glasses: true, notebook: true} as Look,
  officer: {coat: M.uniform, hat: 'cap', notebook: true} as Look,
  prof: {coat: M.suit3, hat: 'homburg', notebook: true, beard: true} as Look,
  circus: {coat: M.coat, hat: 'bowler', notebook: true} as Look,
  woman: {coat: M.dress, hat: 'bonnet', skirt: true} as Look,
};
export const MAT = M;

/** Pigeons on the cobbles: they peck and hop; from `fly` (seconds) they take off and flap up and away to the right. */
export const Birds: React.FC<{t: number; n?: number; x?: number; z?: number; spread?: number; fly?: number; seed?: string}> = ({t, n = 5, x = 0, z = 0.8, spread = 2.4, fly = Infinity, seed = 'pg'}) => {
  const body = useMemo(() => new THREE.MeshStandardMaterial({color: M.stone, roughness: 0.7}), []);
  const dark = useMemo(() => new THREE.MeshStandardMaterial({color: M.gap, roughness: 0.7}), []);
  return (
    <group position={[x, 0, z]}>
      {Array.from({length: n}, (_, i) => {
        const r = (k: string) => random(`${seed}${k}${i}`);
        const f = t - fly - 0.12 * i, up = f > 0 ? f : 0;
        const hop = up > 0 ? 0 : Math.max(0, Math.sin(t * 3.1 + r('h') * 9)) ** 6 * 0.06;
        const walk = up > 0 ? 0 : 0.12 * Math.sin(t * 0.7 + r('w') * 6);
        const peck = up > 0 ? 0 : 0.7 * Math.max(0, Math.sin(t * 4.2 + r('p') * 7)) ** 4;
        const flap = up > 0 ? 0.9 * Math.sin(t * 38 + i) : 0;
        const bx = (r('x') - 0.5) * spread + walk + 2.2 * up * up + 1.2 * up, by = 0.03 + hop + 1.6 * up + 0.5 * up * up, bz = (r('z') - 0.5) * 0.8;
        return (
          <group key={i} position={[bx, by, bz]} rotation={[0, (r('a') - 0.5) * 2.4 * (up > 0 ? 0 : 1), up > 0 ? 0.35 : 0]} scale={0.9 + 0.3 * r('s')}>
            <mesh position={[0, 0.08, 0]} scale={[1.4, 0.9, 0.85]} material={body} castShadow><sphereGeometry args={[0.06, 10, 8]} /></mesh>
            <group position={[0.07, 0.11, 0]} rotation={[0, 0, -peck]}>
              <mesh position={[0.03, 0.03, 0]} material={dark}><sphereGeometry args={[0.032, 8, 6]} /></mesh>
              <mesh position={[0.065, 0.025, 0]} rotation={[0, 0, -Math.PI / 2]} material={dark}><coneGeometry args={[0.008, 0.03, 6]} /></mesh>
            </group>
            <mesh position={[-0.09, 0.09, 0]} rotation={[0, 0, 0.3]} material={dark}><boxGeometry args={[0.07, 0.01, 0.05]} /></mesh>
            {[-1, 1].map((sd) => <mesh key={sd} position={[0, 0.1, sd * 0.05]} rotation={[sd * (0.2 + flap), 0, 0]} material={dark}><boxGeometry args={[0.09, 0.008, 0.12]} /></mesh>)}
          </group>
        );
      })}
    </group>
  );
};
