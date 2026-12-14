// The world of "Boston's wave of molasses": Commercial Street, North End, 15 January 1919, about 12:30 pm, a mild
// grey winter noon (~40 °F) with old snow along the kerbs. 1 unit = 1 m. Layout (world-local, before a shot moves it):
//   the street runs along z (toward the camera = +z), x in [-7, 7], cobbles; sidewalks + snow banks at |x| 7..9;
//   right side (x > 9): a brick row; left side (x < -9): wooden buildings and the firehouse, then the wharf;
//   the elevated railway runs over the street on steel trestle bents (columns at x = 1.2 and 6.2, deck y ~5.6);
//   the tank stands on the wharf at TANK (left, up the street), 15.2 m tall, 27.4 m across; the harbour beyond it.
// The molasses wave comes out of the tank and runs DOWN the street toward +z (the camera), so one mesh, oriented
// along +z, serves the hook, the el hit, the buildings and the wide shot.
// Colour meanings (one each, whole film):
//   molasses (dark glossy brown, amber where thin) = the thing to follow: it carries the film's lead
//   signal (amber token) = an accent only on the thing a line names (rivet heads as they pop, the thermometer column)
//   problem (red) = reserved for the toll (not used in the world)
// Physical materials use literal colours: each line carries `lint-ok` (realistic-3d pack).
// Every floor sits 2 cm above the stage ground with a polygon offset (never coplanar); every texture is drawn once,
// deterministically, in useMemo; every random value comes from remotion's seeded random(); time only from props.
import React, {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {random} from 'remotion';
import {color} from '../../brand/tokens';

export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const k = clamp01(x); return k * k * (3 - 2 * k); };
/** 0 -> 1 over d seconds from s (seconds since a cue), eased. */
export const after = (s: number, d: number) => smooth(s / d);
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

export const M = {
  cobble: '#948d84', gap: '#4d4740', snow: '#e8ecef', slush: '#9a9890', walk: '#8b857c', // lint-ok: physical materials
  brick: '#7a4330', brick2: '#8a5a44', mortar: '#a09584', trim: '#cfc6b4', glass: '#2b333b', // lint-ok: physical materials
  clap: '#8d8a7e', clap2: '#6e6152', clapRed: '#7c3b2c', roof: '#3a3633', door: '#2a211b', // lint-ok: physical materials
  tank: '#4a3426', tankHi: '#5c4030', rivet: '#3c2a1f', steel: '#3a3f44', steelHi: '#5a6066', rail: '#6b6f73', // lint-ok: physical materials
  mol: '#241005', molThin: '#5e2a09', molDeep: '#160904', // lint-ok: molasses: near-black brown, amber where light passes the thin lip
  wood: '#6b4a2e', darkwood: '#3b2a1c', horse: '#4a3324', mane: '#1a120c', hoof: '#1b1714', // lint-ok: physical materials
  skin: '#d6a689', coat1: '#2b2a2c', coat2: '#3d342c', coat3: '#4b4337', coat4: '#2f3640', shawl: '#5a3a3a', // lint-ok: period clothes
  navy: '#1c2433', white: '#eef0f0', hat: '#1c1a18', boot: '#17130f', // lint-ok: sailors' blues and whites
  water: '#3e4b52', hull: '#2a2b2d', sky0: '#c9d1d6', sky1: '#9fadb8', skyLow: '#d8d8d2', // lint-ok: winter harbour and sky
  sun: '#fff1dc', hemiSky: '#c8d4de', hemiGround: '#8a7f72', breath: '#f2f4f5', glassT: '#dfe8ec', mercury: '#c0281e', lamp: '#ffc77a', // lint-ok: light and props
};

// ───────── small helpers
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat?: [number, number]) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
};
const shade = (hex: string, k: number) => { const c = new THREE.Color(hex); c.multiplyScalar(k); return `#${c.getHexString()}`; };
/** Deterministic value noise in 2D (-1..1), smooth. */
const hash = (x: number, y: number) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; };
export const vnoise = (x: number, y: number) => {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
};
const fbm = (x: number, y: number) => vnoise(x, y) * 0.6 + vnoise(x * 2.1 + 5, y * 2.1 + 3) * 0.3 + vnoise(x * 4.3 + 9, y * 4.3 + 1) * 0.1;

/** A box between two points (beams, girders, braces). */
export const Beam: React.FC<{a: V3; b: V3; w: number; h?: number; mat: THREE.Material; cast?: boolean}> = ({a, b, w, h, mat, cast = true}) => {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), len = d.length();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return <mesh position={A.add(B).multiplyScalar(0.5)} quaternion={q} material={mat} castShadow={cast}><boxGeometry args={[w, len, h ?? w]} /></mesh>;
};
/** A capsule limb between two points. */
const Limb: React.FC<{a: V3; b: V3; r: number; mat: THREE.Material}> = ({a, b, r, mat}) => {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), len = Math.max(0.01, d.length());
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return <mesh position={A.add(B).multiplyScalar(0.5)} quaternion={q} material={mat} castShadow><capsuleGeometry args={[r, len, 4, 8]} /></mesh>;
};

// ───────── light, sky, environment
/** Noon in January: a low, slightly warm sun from the south-west through thin cloud, cool sky fill, warm ground bounce. */
const NIGHT_KEY = '#9fb4e0', NIGHT_SKY = '#4a5f92', NIGHT_GROUND = '#1a1f2c'; // lint-ok: moonlight tints for the night scenes
export const DayLight: React.FC<{k?: number; cold?: number}> = ({k = 1, cold = 0}) => (
  <>
    {/* colours blend with `cold` (a switch at 0.5 stepped the luma one frame: qa render.flicker 24.4 s, render v1) */}
    <directionalLight position={[-9, 9, 7]} intensity={2.0 * k * (1 - 0.62 * cold)} color={new THREE.Color(M.sun).lerp(new THREE.Color(NIGHT_KEY), cold)} />
    {/* night: the fill drops and turns blue (render v1, 2026-12-14: the white key read as a dull dusk) */}
    <hemisphereLight args={[new THREE.Color(M.hemiSky).lerp(new THREE.Color(NIGHT_SKY), cold), new THREE.Color(M.hemiGround).lerp(new THREE.Color(NIGHT_GROUND), cold), 1.35 * k * (1 - 0.55 * cold)]} />
  </>
);
const skyCanvas = (g: CanvasRenderingContext2D, w: number, h: number, cold: number) => {
  const gr = g.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, shade(M.sky1, 1 - 0.35 * cold)); gr.addColorStop(0.45, shade(M.sky0, 1 - 0.35 * cold));
  gr.addColorStop(0.5, shade(M.skyLow, 1 - 0.35 * cold)); gr.addColorStop(0.53, shade(M.hemiGround, 0.8)); gr.addColorStop(1, shade(M.gap, 0.8));
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  // soft cloud bands
  for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,255,${0.05 + 0.07 * random(`cl${i}`)})`; g.beginPath();
    g.ellipse(random(`cx${i}`) * w, h * (0.12 + 0.3 * random(`cy${i}`)), 60 + 160 * random(`cw${i}`), 8 + 18 * random(`ch${i}`), 0, 0, Math.PI * 2); g.fill(); }
};
/** A sky dome that covers the stage's dark backdrop (fog off, drawn first). cold 0..1 dims it toward late afternoon. */
export const Sky: React.FC<{cold?: number}> = ({cold = 0}) => {
  const tex = useMemo(() => canvasTex(1024, 512, (g) => skyCanvas(g, 1024, 512, 0)), []);
  return (
    <mesh renderOrder={-10}>
      <sphereGeometry args={[300, 32, 16]} />
      <meshBasicMaterial map={tex} side={THREE.BackSide} fog={false} depthWrite={false} color={cold > 0 ? new THREE.Color('#ffffff').lerp(new THREE.Color('#0f1830'), 0.93 * cold) : '#ffffff'} /* lint-ok: neutral tint to night blue */ />
    </mesh>
  );
};
/** The sky as an environment map for glossy things only (molasses, water, glass): look-pass rule, env on hero only. */
const ENV = new WeakMap<THREE.WebGLRenderer, THREE.Texture>();
export const useSkyEnv = () => {
  const gl = useThree((s) => s.gl);
  return useMemo(() => {
    const hit = ENV.get(gl); if (hit) return hit;
    const tex = canvasTex(512, 256, (g) => skyCanvas(g, 512, 256, 0));
    tex.mapping = THREE.EquirectangularReflectionMapping;
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromEquirectangular(tex).texture; pm.dispose();
    ENV.set(gl, env); return env;
  }, [gl]);
};

// ───────── textures (built once)
const useCobble = () => useMemo(() => {
  const draw = (bump: boolean) => (g: CanvasRenderingContext2D) => {
    g.fillStyle = bump ? '#000' : M.gap; g.fillRect(0, 0, 1024, 1024); // lint-ok: bump black
    const n = 20, s = 1024 / n;
    for (let r = 0; r < n; r++) for (let c = -1; c < n + 1; c++) {
      const x = c * s + (r % 2 ? s / 2 : 0) + (random(`cx${r}-${c}`) - 0.5) * 6, y = r * s + (random(`cy${r}-${c}`) - 0.5) * 5;
      const k = 0.7 + 0.5 * random(`ck${r}-${c}`);
      const gr = g.createRadialGradient(x + s / 2, y + s / 2, 2, x + s / 2, y + s / 2, s * 0.55);
      if (bump) { gr.addColorStop(0, '#fff'); gr.addColorStop(1, '#222'); } // lint-ok: bump greys
      else { gr.addColorStop(0, shade(M.cobble, k * 1.12)); gr.addColorStop(1, shade(M.cobble, k * 0.72)); }
      g.fillStyle = gr; g.beginPath(); g.roundRect(x + 3, y + 3, s - 6, s * 0.8 - 4, 8); g.fill();
    }
    if (!bump) for (let i = 0; i < 70; i++) { g.fillStyle = `rgba(230,235,238,${0.25 * random(`sn${i}`)})`; g.beginPath(); g.ellipse(random(`snx${i}`) * 1024, random(`sny${i}`) * 1024, 6 + 30 * random(`snw${i}`), 3 + 10 * random(`snh${i}`), random(`sna${i}`) * 3, 0, Math.PI * 2); g.fill(); }
  };
  return {map: canvasTex(1024, 1024, draw(false), [8, 30]), bump: canvasTex(1024, 1024, draw(true), [8, 30])};
}, []);
/** A brick facade: 4 floors x 2 windows per 8 x 14 m bay, soot streaks; shop front on the ground floor. */
const useBrickFacade = (tone: string, seed: string) => useMemo(() => canvasTex(512, 896, (g) => {
  g.fillStyle = M.mortar; g.fillRect(0, 0, 512, 896);
  const bh = 9, bw = 26;
  for (let r = 0; r < 896 / bh; r++) for (let c = -1; c < 512 / bw + 1; c++) {
    const x = c * bw + (r % 2 ? bw / 2 : 0), k = 0.8 + 0.35 * random(`${seed}b${r}-${c}`);
    g.fillStyle = shade(tone, k); g.fillRect(x + 1, r * bh + 1, bw - 2, bh - 2);
  }
  for (let f = 0; f < 3; f++) for (let w = 0; w < 2; w++) {
    const x = 90 + w * 220, y = 60 + f * 200;
    g.fillStyle = M.trim; g.fillRect(x - 10, y - 14, 132, 14); g.fillRect(x - 6, y + 150, 124, 10);
    g.fillStyle = M.glass; g.fillRect(x, y, 112, 150);
    g.fillStyle = `rgba(220,230,235,${0.15 + 0.15 * random(`${seed}wg${f}${w}`)})`; g.fillRect(x + 6, y + 6, 46, 60);
    g.fillStyle = M.trim; g.fillRect(x + 53, y, 6, 150); g.fillRect(x, y + 70, 112, 6);
  }
  g.fillStyle = M.darkwood; g.fillRect(20, 690, 472, 206); g.fillStyle = M.glass; g.fillRect(40, 710, 190, 140); g.fillRect(290, 710, 70, 186);
  g.fillStyle = M.trim; g.fillRect(10, 660, 492, 30);
  for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(30,22,18,${0.05 + 0.08 * random(`${seed}st${i}`)})`; g.fillRect(random(`${seed}sx${i}`) * 512, 0, 4 + 14 * random(`${seed}sw${i}`), 300 + 400 * random(`${seed}sl${i}`)); }
}), [tone, seed]);
const useClapboard = (tone: string, seed: string, sign?: string) => useMemo(() => canvasTex(512, 512, (g) => {
  g.fillStyle = tone; g.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 512; y += 14) { g.fillStyle = 'rgba(0,0,0,0.22)'; g.fillRect(0, y + 11, 512, 3); g.fillStyle = `rgba(255,255,255,${0.04 * random(`${seed}cl${y}`)})`; g.fillRect(0, y, 512, 4); }
  for (let i = 0; i < 30; i++) { g.fillStyle = `rgba(20,15,10,${0.04 + 0.06 * random(`${seed}d${i}`)})`; g.fillRect(random(`${seed}dx${i}`) * 512, 300 + random(`${seed}dy${i}`) * 212, 10 + 40 * random(`${seed}dw${i}`), 212); }
  // windows (2 up), a door or the firehouse's two bay doors
  if (sign) {
    for (const x of [40, 280]) { g.fillStyle = M.door; g.fillRect(x, 300, 190, 212); g.beginPath(); g.ellipse(x + 95, 300, 95, 40, 0, Math.PI, 0); g.fill();
      g.strokeStyle = M.trim; g.lineWidth = 6; for (let k = 1; k < 4; k++) { g.beginPath(); g.moveTo(x + k * 47, 290); g.lineTo(x + k * 47, 512); g.stroke(); } }
    g.fillStyle = M.trim; g.fillRect(70, 200, 372, 54); g.fillStyle = M.door; g.font = 'bold 40px Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(sign, 256, 229);
    for (const x of [90, 360]) { g.fillStyle = M.glass; g.fillRect(x, 50, 70, 110); g.fillStyle = M.trim; g.fillRect(x + 32, 50, 6, 110); }
  } else {
    for (const x of [70, 330]) { g.fillStyle = M.trim; g.fillRect(x - 8, 70, 126, 150); g.fillStyle = M.glass; g.fillRect(x, 78, 110, 134); g.fillStyle = M.trim; g.fillRect(x + 52, 78, 6, 134); g.fillRect(x, 140, 110, 6); }
    g.fillStyle = M.door; g.fillRect(210, 330, 92, 182); g.fillStyle = M.glass; g.fillRect(40, 320, 130, 120); g.fillRect(340, 320, 130, 120);
  }
}), [tone, seed, sign]);
/** Tank plates: brown paint (to hide the leaks), rivet rows on every seam, dark drip streaks running down from them. */
const useTankPaint = () => useMemo(() => canvasTex(512, 512, (g) => {
  g.fillStyle = M.tank; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 80; i++) { g.fillStyle = `rgba(${random(`tp${i}`) > 0.5 ? '90,64,46' : '50,34,24'},${0.15 * random(`ta${i}`)})`; g.fillRect(random(`tx${i}`) * 512, random(`ty${i}`) * 512, 30 + 90 * random(`tw${i}`), 10 + 40 * random(`th${i}`)); }
  // leak streaks: glossy near-black runs below the horizontal seam and down the vertical seam
  for (let i = 0; i < 26; i++) {
    const x = random(`lx${i}`) < 0.4 ? 496 + (random(`lv${i}`) - 0.5) * 20 : random(`lx2${i}`) * 512, y0 = random(`ly${i}`) < 0.6 ? 16 : random(`ly2${i}`) * 400;
    const gr = g.createLinearGradient(0, y0, 0, y0 + 120 + 300 * random(`ll${i}`)); gr.addColorStop(0, 'rgba(22,10,4,0.75)'); gr.addColorStop(1, 'rgba(22,10,4,0)');
    g.fillStyle = gr; g.fillRect(x, y0, 3 + 6 * random(`lw${i}`), 420);
  }
  g.fillStyle = M.rivet;
  for (let k = 0; k < 512; k += 16) { g.beginPath(); g.arc(k + 8, 8, 3.5, 0, Math.PI * 2); g.fill(); g.beginPath(); g.arc(k + 8, 504, 3.5, 0, Math.PI * 2); g.fill(); g.beginPath(); g.arc(k + 8, 24, 3.5, 0, Math.PI * 2); g.fill(); g.beginPath(); g.arc(k + 16, 488, 3.5, 0, Math.PI * 2); g.fill(); }
  // vertical seams: one faint rivet line only (v1's dark edge lines every plate read as wooden staves)
  g.globalAlpha = 0.5; for (let k = 0; k < 512; k += 24) { g.beginPath(); g.arc(506, k + 12, 2.5, 0, Math.PI * 2); g.fill(); } g.globalAlpha = 1;
  g.fillStyle = 'rgba(0,0,0,0.55)'; g.fillRect(0, 0, 512, 5); g.fillStyle = 'rgba(255,235,210,0.18)'; g.fillRect(0, 5, 512, 3); // lap seam: shadow + lit lip
}), []);

// ───────── the street
export const STREET = {halfW: 7, walk: 2, z0: -90, z1: 40};
const floorMat = (o: Record<string, unknown>) => ({...o, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
/** Cobbled street, raised sidewalks with kerbs, old snow banks along the kerbs, gutters with slush. */
export const Street: React.FC<{len?: [number, number]; snow?: boolean}> = ({len = [STREET.z0, STREET.z1], snow = false}) => {
  const cob = useCobble();
  const L = len[1] - len[0], zc = (len[0] + len[1]) / 2;
  const snowBanks = useMemo(() => {
    const out: {p: V3; s: V3; r: number}[] = [];
    for (const side of [-1, 1]) for (let i = 0; i < Math.floor(L / 1.6); i++) {
      const z = len[0] + i * 1.6 + random(`sbz${side}${i}`) * 0.8;
      if (random(`sbk${side}${i}`) < 0.25) continue;
      out.push({p: [side * (STREET.halfW - 0.15 - 0.2 * random(`sbx${side}${i}`)), 0.05, z], s: [0.5 + 0.5 * random(`sbw${side}${i}`), 0.18 + 0.22 * random(`sbh${side}${i}`), 0.9 + 0.9 * random(`sbl${side}${i}`)], r: random(`sbr${side}${i}`) * 3});
    }
    return out;
  }, [L, len[0]]);
  const snowMat = useMemo(() => new THREE.MeshStandardMaterial({color: M.snow, roughness: 0.75}), []);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, zc]} receiveShadow>
        <planeGeometry args={[STREET.halfW * 2, L]} />
        <meshStandardMaterial map={cob.map} bumpMap={cob.bump} bumpScale={2} roughness={0.82} {...floorMat({})} />
      </mesh>
      {[-1, 1].map((s) => (
        <group key={s}>
          <mesh position={[s * (STREET.halfW + STREET.walk / 2), 0.09, zc]} receiveShadow><boxGeometry args={[STREET.walk, 0.14, L]} /><meshStandardMaterial color={M.walk} roughness={0.9} /></mesh>
          <mesh position={[s * (STREET.halfW + 0.08), 0.1, zc]} receiveShadow><boxGeometry args={[0.16, 0.16, L]} /><meshStandardMaterial color={M.trim} roughness={0.85} /></mesh>
          <mesh position={[s * (STREET.halfW + STREET.walk + 4), 0.03, zc]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[8, L]} /><meshStandardMaterial color={M.walk} roughness={0.95} {...floorMat({})} /></mesh>
        </group>
      ))}
      {snow && snowBanks.map((b, i) => <mesh key={i} position={b.p} rotation={[0, b.r, 0]} scale={b.s} material={snowMat} receiveShadow castShadow><sphereGeometry args={[1, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh>)}
    </group>
  );
};

// ───────── buildings
/** The brick row on the right side (x > 9): bays of 8 m with varied heights and tones. */
export const BrickRow: React.FC<{z0?: number; n?: number; x?: number}> = ({z0 = -60, n = 10, x = STREET.halfW + STREET.walk}) => {
  const a = useBrickFacade(M.brick, 'ba'), b = useBrickFacade(M.brick2, 'bb');
  return (
    <group>
      {Array.from({length: n}, (_, i) => {
        const h = 12 + 4 * random(`bh${i}`), z = z0 + i * 8 + 4;
        return (
          <group key={i} position={[x + 5, 0, z]}>
            <mesh position={[0, h / 2, 0]} castShadow receiveShadow><boxGeometry args={[10, h, 7.98]} /><meshStandardMaterial map={i % 2 ? a : b} roughness={0.9} /></mesh>
            <mesh position={[-5.1, h + 0.25, 0]}><boxGeometry args={[0.5, 0.5, 8]} /><meshStandardMaterial color={M.trim} roughness={0.8} /></mesh>
            <mesh position={[-1, h + 1, 2.5]} castShadow><boxGeometry args={[0.8, 2, 0.8]} /><meshStandardMaterial color={M.brick} roughness={0.9} /></mesh>
          </group>
        );
      })}
    </group>
  );
};
/** A wooden house facing +x (toward the street), origin at its street-front bottom centre. flatten 0..1: shoved off
 *  its base along +z and folded down; the planks lift and scatter. */
export const WoodHouse: React.FC<{p: V3; w?: number; h?: number; d?: number; tone?: string; seed?: string; sign?: string; flatten?: number; shove?: number}> =
  ({p, w = 8, h = 7, d = 8, tone = M.clap, seed = 'wh', sign, flatten = 0, shove = 0}) => {
  const tex = useClapboard(tone, seed, sign);
  const f = smooth(flatten);
  const roofMat = useMemo(() => new THREE.MeshStandardMaterial({color: M.roof, roughness: 0.85}), []);
  const plankMat = useMemo(() => new THREE.MeshStandardMaterial({color: tone, roughness: 0.85}), [tone]);
  return (
    <group position={[p[0], p[1], p[2] + 2.2 * smooth(shove)]} rotation={[0.08 * smooth(shove), 0, 0.04 * smooth(shove)]}>
      {/* fold toward +z about the far bottom edge */}
      <group position={[0, 0, -w / 2]} rotation={[1.35 * f, 0, 0]}>
        <group position={[0, 0, w / 2]} scale={[1, 1 - 0.55 * f, 1]}>
          <mesh position={[-d / 2, h / 2, 0]} rotation={[0, Math.PI / 2, 0]} castShadow receiveShadow>
            <boxGeometry args={[w, h, d]} /><meshStandardMaterial map={tex} roughness={0.88} />
          </mesh>
          {[-1, 1].map((s) => <mesh key={s} position={[-d / 2 + s * d * 0.25, h + d * 0.18, 0]} rotation={[0, 0, -s * 0.62]} material={roofMat} castShadow><boxGeometry args={[d * 0.6, 0.15, w + 0.4]} /></mesh>)}
        </group>
      </group>
      {/* planks thrown up as it goes over */}
      {flatten > 0.05 && Array.from({length: 14}, (_, i) => {
        const r = (k: string) => random(`${seed}pl${k}${i}`), k = clamp01(flatten * 1.4 - r('d') * 0.4);
        return <mesh key={i} position={[-r('x') * d, 0.3 + 5 * k * (1 - k) * r('y') + 0.2, -w / 2 + r('z') * w + 4 * k]} rotation={[r('a') * 6 * k, r('b') * 6 * k, r('c') * 3]} material={plankMat} castShadow>
          <boxGeometry args={[0.15, 0.04, 1.5 + r('l')]} /></mesh>;
      })}
    </group>
  );
};

// ───────── the tank
export const TANK = {p: [-30, 0, -50] as V3, r: 13.7, h: 15.2, rings: 7, plates: 20, burstA: Math.PI / 4};
/** The storage tank: 7 courses of curved riveted plates, painted brown, leak streaks, a shallow roof cone.
 *  burst 0..1: plates in the sector facing the street (+x, toward the street) peel out and fly, the roof drops and
 *  tilts, rivets shoot out ballistically; ooze 0..1 (before the burst): drips running down the seams. */
export const Tank: React.FC<{p?: V3; burst?: number; t: number; ooze?: number}> = ({p = TANK.p, burst = 0, t, ooze = 0}) => {
  const paint = useTankPaint();
  const plateMat = useMemo(() => new THREE.MeshStandardMaterial({map: paint, roughness: 0.42, metalness: 0.55, envMapIntensity: 0.6, side: THREE.DoubleSide}), [paint]);
  const roofMat = useMemo(() => new THREE.MeshStandardMaterial({color: M.tank, roughness: 0.7, metalness: 0.2, side: THREE.DoubleSide}), []);
  const rh = TANK.h / TANK.rings, th = (Math.PI * 2) / TANK.plates;
  const plateGeo = useMemo(() => new THREE.CylinderGeometry(TANK.r, TANK.r, rh, 12, 1, true, 0, th), [rh, th]);
  const b = clamp01(burst);
  const plates = [];
  for (let ring = 0; ring < TANK.rings; ring++) for (let i = 0; i < TANK.plates; i++) {
    const a0 = i * th, mid = a0 + th / 2;
    // three.js cylinder theta 0 is +z, increasing toward +x: the street side (+x) is theta ~ pi/2
    const facing = Math.cos(mid - TANK.burstA);
    const inBurst = facing > 0.55 && b > 0;
    const r = (k: string) => random(`tk${k}${ring}-${i}`);
    let pos: V3 = [0, ring * rh + rh / 2, 0], rot: V3 = [0, a0, 0];
    if (inBurst) {
      const k = clamp01(b * 1.25 - r('d') * 0.25 - (1 - facing) * 0.4);
      const out = (6 + 22 * r('o')) * k * (0.6 + ring / TANK.rings), up = (5 * r('u') - 2) * k + -9 * k * k * (ring / TANK.rings);
      pos = [Math.sin(mid) * out, Math.max(rh / 2, pos[1] + up), Math.cos(mid) * out];
      rot = [(r('a') - 0.5) * 2.2 * k, a0 + (r('b') - 0.5) * 1.2 * k, (r('c') - 0.5) * 1.6 * k];
      // burst 1..2: the wreck settles: every thrown plate comes to rest flat in the molasses
      if (burst > 1) {
        const q = smooth(burst - 1), out = (6 + 22 * r('o')) * (0.6 + ring / TANK.rings);
        pos = [lerp(pos[0], Math.sin(mid) * out, q), lerp(pos[1], 0.6 + 0.4 * r('u'), q), lerp(pos[2], Math.cos(mid) * out, q)];
        rot = [lerp(rot[0], (r('a') > 0.5 ? 1 : -1) * 1.45, q), rot[1], lerp(rot[2], (r('c') - 0.5) * 0.4, q)];
      }
    }
    plates.push(<mesh key={`${ring}-${i}`} geometry={plateGeo} material={plateMat} position={pos} rotation={rot} castShadow receiveShadow />);
  }
  const roofDrop = smooth(b * 1.3) * (TANK.h - 3);
  return (
    <group position={p}>
      {plates}
      <mesh position={[2.5 * smooth(b), TANK.h + 1.4 - roofDrop, 0]} rotation={[0, 0, -0.35 * smooth(b)]} material={roofMat} castShadow>
        <coneGeometry args={[TANK.r + 0.2, 2.8, 40, 1, true]} />
      </mesh>
      {/* foundation ring, a ladder and a catwalk rail */}
      <mesh position={[0, 0.2, 0]}><cylinderGeometry args={[TANK.r + 0.6, TANK.r + 0.8, 0.4, 48]} /><meshStandardMaterial color={M.walk} roughness={0.9} /></mesh>
      {b < 0.5 && <group position={[TANK.r + 0.25, 0, -3]} rotation={[0, 0, 0]}>
        {[-0.25, 0.25].map((z) => <mesh key={z} position={[0, TANK.h / 2, z]}><boxGeometry args={[0.06, TANK.h, 0.06]} /><meshStandardMaterial color={M.steel} /></mesh>)}
      </group>}
      {ooze > 0 && <Drips t={t} n={18} r={TANK.r + 0.05} h={TANK.h} k={ooze} />}
      {b > 0 && burst <= 1 && <FlyingRivets t={t} b={b} />}
    </group>
  );
};
/** Molasses drips crawling down the tank's street side and dropping (the leaks neighbours collected). */
const Drips: React.FC<{t: number; n: number; r: number; h: number; k: number}> = ({t, n, r, h, k}) => {
  const mat = useMolMat(0.1);
  return (
    <group>
      {Array.from({length: n}, (_, i) => {
        const a = TANK.burstA + (random(`dr${i}`) - 0.5) * 1.1, y0 = (1 + Math.floor(random(`dy${i}`) * 4)) * (h / 7);
        const cyc = ((t * (0.15 + 0.1 * random(`ds${i}`)) + random(`dp${i}`)) % 1);
        const len = 0.4 + 2.2 * cyc;
        return <group key={i} rotation={[0, a, 0]}>
          <mesh position={[0, y0 - len / 2, r]} material={mat} scale={[1, 1, 0.5]}><capsuleGeometry args={[0.05 * k, len, 3, 6]} /></mesh>
        </group>;
      })}
    </group>
  );
};
/** Rivets shot out of the street-side seams: small dark heads on ballistic arcs, amber-hot for an instant. */
const FlyingRivets: React.FC<{t: number; b: number}> = ({b}) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const N = 160;
  useLayoutEffect(() => {
    const m = ref.current; if (!m) return;
    const o = new THREE.Object3D();
    for (let i = 0; i < N; i++) {
      const r = (k: string) => random(`fr${k}${i}`);
      const a = TANK.burstA + (r('a') - 0.5) * 1.6, y = r('y') * TANK.h, k = clamp01(b * 3 - r('d'));
      const v = 14 + 18 * r('v'), tt = k * 1.4;
      const out = TANK.r + v * tt, yy = y + (3 + 6 * r('u')) * tt - 4.9 * tt * tt;
      o.position.set(Math.sin(a) * out + (r('s') - 0.5) * 2 * tt, Math.max(0.05, yy), Math.cos(a) * out);
      o.rotation.set(tt * 20 * r('x'), tt * 15, 0); o.scale.setScalar(k > 0 ? 1 : 0.0001); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
    }
    m.instanceMatrix.needsUpdate = true;
  });
  return <instancedMesh ref={ref} args={[undefined, undefined, N]} castShadow>
    <sphereGeometry args={[0.07, 6, 4]} /><meshStandardMaterial color={M.rivet} metalness={0.6} roughness={0.4} emissive={color.signal} emissiveIntensity={0.25} />
  </instancedMesh>;
};

/** The close-up seam: two plate edges overlapping on a vertical row of rivets. pop 0..1 shoots them out bottom to top
 *  (each with an amber flash as it shears), the plates part, molasses forces through the gap and runs down.
 *  Origin at the seam's middle, plates in the xy plane facing +z. Height ~2.4 m. drip 0..1: slow leaks before. */
export const Seam: React.FC<{t: number; pop: number; drip?: number; n?: number}> = ({t, pop, drip = 0, n = 14}) => {
  const paint = useTankPaint();
  const plate = useMemo(() => new THREE.MeshStandardMaterial({map: paint, roughness: 0.55, metalness: 0.3}), [paint]);
  const rivet = useMemo(() => new THREE.MeshStandardMaterial({color: M.rivet, roughness: 0.35, metalness: 0.6}), []);
  const mol = useMolMat(0.05);
  const gap = 0.35 * smooth(pop * 1.6 - 0.3);
  const H = 2.4;
  return (
    <group>
      <mesh position={[-0.75 - gap / 2, 0, 0]} rotation={[0, 0.06 * gap, 0]} material={plate} castShadow receiveShadow><boxGeometry args={[1.5, H + 0.6, 0.03]} /></mesh>
      <mesh position={[0.62 + gap / 2, 0, 0.032]} rotation={[0, -0.12 * gap, 0]} material={plate} castShadow receiveShadow><boxGeometry args={[1.3, H + 0.6, 0.03]} /></mesh>
      {Array.from({length: n}, (_, i) => {
        const y = -H / 2 + (i + 0.5) * (H / n);
        const when = i / n * 0.7, k = pop - when; // seconds-free: pop units
        const fly = k > 0 ? k * 4 : 0;
        const flash = k > 0 && k < 0.08 ? 1 - k / 0.08 : 0;
        const r = (s: string) => random(`sr${s}${i}`);
        return <group key={i}>
          <mesh position={[0.06 + gap / 2 + fly * (0.6 + r('x')), y + fly * (0.5 + r('y')) - 2.5 * fly * fly * 0.3, 0.06 + fly * (2.2 + 1.5 * r('z'))]} rotation={[fly * 9, fly * 7, 0]} material={rivet} castShadow>
            <sphereGeometry args={[0.035, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2]} />
          </mesh>
          {flash > 0 && <mesh position={[0.06 + gap / 2, y, 0.07]}><sphereGeometry args={[0.03 + 0.05 * (1 - flash), 10, 8]} /><meshBasicMaterial color={color.signal} transparent opacity={flash} toneMapped={false} depthWrite={false} /></mesh>}
          {/* the slow leak: a bead below each rivet */}
          {drip > 0 && k <= 0 && <mesh position={[0.06, y - 0.05 - 0.12 * ((t * 0.3 + r('p')) % 1), 0.05]} material={mol} scale={[1, 1.6 + 2 * ((t * 0.3 + r('p')) % 1), 0.7]}><sphereGeometry args={[0.022 * drip, 8, 6]} /></mesh>}
        </group>;
      })}
      {/* molasses forcing through the opened seam: a glossy tongue that bulges out and sheets downward, streaming */}
      {gap > 0.01 && <MolassesJet t={t} k={clamp01(pop * 1.6 - 0.35)} h={H} x={gap / 2 * 0.2} />}
    </group>
  );
};
const MolassesJet: React.FC<{t: number; k: number; h: number; x: number}> = ({t, k, h, x}) => {
  const mat = useMolMat(0.04);
  const geo = useMemo(() => new THREE.PlaneGeometry(1, 1, 10, 40), []);
  const ref = useRef<THREE.Mesh>(null);
  useLayoutEffect(() => {
    const pos = geo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) {
      const u = (i % 11) / 10, v = Math.floor(i / 11) / 40; // u across, v down (0 = top)
      const y = h / 2 - v * (h + 1.5 * k), out = 0.15 + 1.2 * k * Math.sin(v * Math.PI * 0.9) + 0.4 * k * v * v;
      const wob = 0.06 * vnoise(u * 3, v * 8 - t * 3);
      pos.setXYZ(i, x + (u - 0.5) * (0.12 + 0.5 * k * v) + wob, y, out * (0.9 + 0.2 * Math.sin(u * Math.PI)) + wob);
    }
    pos.needsUpdate = true; geo.computeVertexNormals();
  });
  return <mesh ref={ref} geometry={geo} material={mat} castShadow />;
};

// ───────── molasses
/** Glossy molasses: near-black brown, amber where thin (vertex colours), clear-coat with the sky as its only
 *  environment. thick 0..1 (the cold): duller, rougher. */
export const useMolMat = (thick = 0, vc = false) => {
  const env = useSkyEnv();
  const m = useMemo(() => new THREE.MeshPhysicalMaterial({
    color: vc ? '#ffffff' : M.mol, vertexColors: vc, side: vc ? THREE.DoubleSide : THREE.FrontSide, // lint-ok: vertex colours carry the colour
    metalness: 0, clearcoat: 1, envMap: env, specularIntensity: 1, sheen: 0.12, sheenColor: new THREE.Color(M.molThin), sheenRoughness: 0.5,
  }), [env, vc]);
  // clear-coat Fresnel mirrors the grey sky at grazing angles (flat sheets read as grey water): keep both low
  m.roughness = 0.2 + 0.16 * thick; m.clearcoat = 0.55 - 0.3 * thick; m.clearcoatRoughness = 0.05 + 0.15 * thick; m.envMapIntensity = 0.32 - 0.17 * thick;
  return m;
};
// The crest profile in units (dz / Wc, y / H): back slope up, a lip curling forward over a hollow, then the face to
// the toe on the ground. Sampled once from a spline; `slump` blends to a rounded bulge with no overhang (cold, thick).
const CURL: [number, number][] = [[-1, 0], [-0.62, 0.42], [-0.3, 0.82], [0, 1], [0.24, 0.93], [0.36, 0.74], [0.32, 0.56], [0.2, 0.5], [0.16, 0.36], [0.24, 0.15], [0.42, 0]];
const BULGE: [number, number][] = [[-1, 0], [-0.62, 0.34], [-0.3, 0.6], [0, 0.68], [0.2, 0.62], [0.3, 0.5], [0.34, 0.4], [0.36, 0.3], [0.38, 0.2], [0.4, 0.09], [0.42, 0]];
const sampleProfile = (pts: [number, number][], n: number) => {
  const c = new THREE.CatmullRomCurve3(pts.map(([z, y]) => new THREE.Vector3(0, y, z)), false, 'centripetal');
  return c.getSpacedPoints(n - 1).map((v) => [v.z, v.y] as [number, number]);
};
const NU_SHEET = 26, NU_CREST = 40, NX = 56;
const P_CURL = sampleProfile(CURL, NU_CREST), P_BULGE = sampleProfile(BULGE, NU_CREST);

export type WaveProps = {
  t: number;
  /** where the front's toe is (m, along +z from the wave's origin) */
  front: number;
  /** crest height (m) and the sheet depth behind it (m) */
  height: number; depth?: number;
  /** width across x (m) and the crest's own length along z (m) */
  width?: number; crest?: number;
  /** 0 = a curling breaking wave, 1 = a slumped rounded bulge */
  slump?: number;
  /** 0 = flowing (ripples travel, glossy), 1 = cold and thick (ripples freeze into wrinkles, matte) */
  thick?: number;
  /** the front bows forward in the middle by this much (m), and the sides ride up walls */
  bow?: number;
  /** flow speed for the ripples (m/s) */
  speed?: number;
  seed?: number;
  p?: V3; ry?: number;
};
/** The molasses wave: one parametric surface (sheet + crest + curling lip) deformed on the CPU every frame. Rows
 *  run from the origin (the tank side, z = 0) to the toe at `front`; columns across `width`. Ripples travel with the
 *  flow; the thin lip turns amber. Spray and debris are separate (WaveSpray, WaveDebris) so a shot picks its density. */
export const MolassesWave: React.FC<WaveProps> = ({t, front, height, depth = 1.2, width = 16, crest, slump = 0, thick = 0, bow = 2, speed = 6, seed = 0, p = [0, 0, 0], ry = 0}) => {
  const matV = useMolMat(thick, true);
  const NU = NU_SHEET + NU_CREST;
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NU * NX * 3), 3));
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(NU * NX * 3), 3));
    const idx: number[] = [];
    for (let j = 0; j < NU - 1; j++) for (let i = 0; i < NX - 1; i++) { const a = j * NX + i, b = a + 1, c = a + NX, d = c + 1; idx.push(a, c, b, b, c, d); }
    g.setIndex(idx); return g;
  }, [NU]);
  useLayoutEffect(() => {
    const pos = geo.attributes.position as THREE.BufferAttribute, col = geo.attributes.color as THREE.BufferAttribute;
    const deep = new THREE.Color(M.mol), thin = new THREE.Color(M.molThin), c = new THREE.Color();
    const Wc = crest ?? Math.max(2, height * 1.1);
    const tf = t * (1 - 0.92 * thick); // ripples slow to a stop as it thickens
    const H = Math.max(depth + 0.05, height);
    for (let i = 0; i < NX; i++) {
      const u = i / (NX - 1), x = (u - 0.5) * width, ax = Math.abs(u - 0.5) * 2;
      // lobes: the front leads and lags across the street (surges), and the crest rises where it leads
      const lobe = fbm(x * 0.16 + seed * 1.7, t * 0.45) + 0.5 * Math.sin(x * 0.55 + seed + t * 0.8);
      const fr = front + bow * (1 - ax * ax) + 2.6 * lobe * (1 - 0.92 * thick);
      const hh = H * (0.78 + 0.32 * lobe * (1 - thick) + 0.18 * fbm(x * 0.4 + seed, t * 0.6)) * (1 + 0.25 * ax * ax);
      const z0 = Math.min(0, fr - Wc - 1);
      for (let j = 0; j < NU; j++) {
        let y: number, z: number, thinK = 0;
        if (j < NU_SHEET) {
          const k = j / (NU_SHEET - 1);
          z = z0 + (fr - Wc - z0) * k;
          const rip = (0.14 + 0.3 * thick) * fbm(x * 0.35 + seed, z * 0.3 - tf * speed * 0.3) + 0.05 * vnoise(x * 1.3, z * 1.1 - tf * speed);
          y = depth * (0.85 + 0.15 * k) + rip;
        } else {
          const k = j - NU_SHEET, a = P_CURL[k], b = P_BULGE[k], s = smooth(slump);
          const dz = a[0] + (b[0] - a[0]) * s, dy = a[1] + (b[1] - a[1]) * s;
          z = fr - Wc * 0.42 + dz * Wc; // the toe (dz = 0.42) lands on fr
          y = depth + (hh - depth) * dy;
          if (k === NU_CREST - 1) y = 0.06;
          if (dy < 0.05 && dz > 0.3) y = Math.max(0.06, y);
          const surf = 0.08 * fbm(x * 0.8 + seed, y * 0.6 - tf * 2.5);
          y += surf; z += surf * 0.6;
          thinK = dz > 0.2 && dy > 0.45 ? smooth((dz - 0.2) / 0.15) * (1 - s) : 0;
        }
        const n = j * NX + i;
        pos.setXYZ(n, x, Math.max(0.05, y), z);
        c.copy(deep).lerp(thin, thinK * 0.6); if (thick > 0) c.multiplyScalar(1 - 0.15 * thick);
        col.setXYZ(n, c.r, c.g, c.b);
      }
    }
    pos.needsUpdate = true; col.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere();
  });
  return <group position={p} rotation={[0, ry, 0]}><mesh geometry={geo} material={matV} castShadow receiveShadow /></group>;
};
/** Spray and gobs flung off the crest: n glossy blobs, each on a short ballistic arc ahead of the front, cycling. */
export const WaveSpray: React.FC<{t: number; front: number; height: number; width?: number; n?: number; p?: V3; ry?: number; seed?: string}> =
  ({t, front, height, width = 16, n = 180, p = [0, 0, 0], ry = 0, seed = 'ws'}) => {
  const mat = useMolMat(0);
  const ref = useRef<THREE.InstancedMesh>(null);
  useLayoutEffect(() => {
    const m = ref.current; if (!m) return; const o = new THREE.Object3D();
    for (let i = 0; i < n; i++) {
      const r = (k: string) => random(`${seed}${k}${i}`);
      const life = 0.7 + 0.6 * r('l'), tau = ((t + r('p') * 3) % life);
      const x = (r('x') - 0.5) * width * 0.9, lobe = vnoise(x * 0.16, t * 0.45) + 0.5 * Math.sin(x * 0.55 + t * 0.8);
      const y0 = height * (0.75 + 0.35 * r('y') + 0.25 * lobe), z0 = front + 2.2 * lobe - 0.3 * height + 0.25 * height * r('z');
      const vz = 3 + 6 * r('v'), vy = 2 + 4 * r('u');
      o.position.set(x + (r('s') - 0.5) * tau * 2, Math.max(0.1, y0 + vy * tau - 4.9 * tau * tau), z0 + vz * tau);
      const s = (0.05 + 0.16 * r('r')) * (1 - 0.5 * tau / life) * Math.max(0.3, height / 6);
      o.scale.set(s, s * (1 + 1.2 * r('e')), s); o.rotation.set(r('a') * 3, r('b') * 3, tau * 3); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
    }
    m.instanceMatrix.needsUpdate = true;
  });
  return <group position={p} rotation={[0, ry, 0]}><instancedMesh ref={ref} args={[undefined, undefined, n]} material={mat} castShadow><icosahedronGeometry args={[1, 1]} /></instancedMesh></group>;
};
/** Debris carried tumbling in the crest: planks, barrels, a cart wheel, paving. Rides at the front, rolling. */
export const WaveDebris: React.FC<{t: number; front: number; height: number; width?: number; n?: number; p?: V3; ry?: number; seed?: string}> =
  ({t, front, height, width = 16, n = 28, p = [0, 0, 0], ry = 0, seed = 'wd'}) => {
  const wood = useMemo(() => new THREE.MeshStandardMaterial({color: M.wood, roughness: 0.8}), []);
  const dark = useMemo(() => new THREE.MeshStandardMaterial({color: M.darkwood, roughness: 0.8}), []);
  return (
    <group position={p} rotation={[0, ry, 0]}>
      {Array.from({length: n}, (_, i) => {
        const r = (k: string) => random(`${seed}${k}${i}`);
        const kind = Math.floor(r('k') * 3), x = (r('x') - 0.5) * width * 0.85;
        const ph = t * (1.4 + r('w')) + r('p') * 6;
        const y = height * (0.35 + 0.5 * r('y')) + 0.4 * height * Math.sin(ph) * 0.3, z = front - height * (0.25 + 0.5 * r('z'));
        const rot: V3 = [ph * 1.3, r('b') * 3 + ph * 0.4, ph * 0.7];
        return <group key={i} position={[x, y, z]} rotation={rot}>
          {kind === 0 && <mesh material={wood} castShadow><boxGeometry args={[0.25, 0.06, 2.2 + r('l')]} /></mesh>}
          {kind === 1 && <mesh material={dark} castShadow><cylinderGeometry args={[0.35, 0.3, 0.9, 12]} /></mesh>}
          {kind === 2 && <mesh material={dark} castShadow><torusGeometry args={[0.55, 0.05, 6, 20]} /></mesh>}
        </group>;
      })}
    </group>
  );
};
/** A flat pool of molasses with raised collars where things stand in it (legs, wheels) and strings stretched up to
 *  anything being pulled out. For the cold and rescue close-ups. Origin at the centre, size w x d. */
export const SyrupPool: React.FC<{t: number; w?: number; d?: number; level?: number; thick?: number; holes?: {x: number; z: number; r?: number; pull?: number; top?: number}[]; p?: V3}> =
  ({t, w = 6, d = 6, level = 0.35, thick = 1, holes = [], p = [0, 0, 0]}) => {
  const mat = useMolMat(thick);
  const geo = useMemo(() => new THREE.PlaneGeometry(w, d, 90, 90).rotateX(-Math.PI / 2), [w, d]);
  useLayoutEffect(() => {
    const pos = geo.attributes.position as THREE.BufferAttribute;
    const tf = t * (1 - 0.95 * thick);
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i);
      let y = level + (0.03 + 0.035 * thick) * fbm(x * 1.6, z * 1.6 - tf * 0.8) + 0.02 * thick * vnoise(x * 6, z * 6);
      for (const h of holes) { const r = h.r ?? 0.12, dd = Math.hypot(x - h.x, z - h.z); y += (0.06 + 0.1 * thick + 0.12 * (h.pull ?? 0)) * Math.exp(-((dd - r) * (dd - r)) / (0.02 + 0.03 * thick)) * (dd > r * 0.6 ? 1 : 0.6); }
      const edge = Math.min(w / 2 - Math.abs(x), d / 2 - Math.abs(z)); if (edge < 0.4) y *= smooth(edge / 0.4) * 0.8 + 0.2;
      pos.setY(i, Math.max(0.04, y));
    }
    pos.needsUpdate = true; geo.computeVertexNormals();
  });
  return (
    <group position={p}>
      <mesh geometry={geo} material={mat} receiveShadow castShadow />
      {/* strings stretched to whatever is being pulled up */}
      {holes.filter((h) => (h.pull ?? 0) > 0.02).map((h, i) => Array.from({length: 3}, (_, s) => {
        const top = h.top ?? 0.8, k = h.pull ?? 0, a = s * 2.1 + i;
        return <Limb key={`${i}-${s}`} a={[h.x + 0.08 * Math.cos(a), level + 0.05, h.z + 0.08 * Math.sin(a)]} b={[h.x + 0.04 * Math.cos(a), level + 0.05 + (top - level) * k, h.z + 0.04 * Math.sin(a)]} r={0.012 * (1.2 - k)} mat={mat} />;
      }))}
    </group>
  );
};

// ───────── the elevated railway
/** The Atlantic Avenue el over the street: two plate-girder spans on steel trestle bents (two columns, a cap beam, X
 *  bracing) every `bay` m from z0 to z1, rails and ties on top. buckle {z, k}: the bent nearest z and its neighbours
 *  bend toward +z (the wave's push), the deck sags and twists between them. */
export const EL = {x: [1.2, 6.2] as [number, number], y: 5.6, bay: 9};
export const Elevated: React.FC<{z0?: number; z1?: number; buckle?: {z: number; k: number}}> = ({z0 = -70, z1 = 30, buckle}) => {
  const steel = useMemo(() => new THREE.MeshStandardMaterial({color: M.steel, roughness: 0.55, metalness: 0.45}), []);
  const steelHi = useMemo(() => new THREE.MeshStandardMaterial({color: M.steelHi, roughness: 0.5, metalness: 0.5}), []);
  const rail = useMemo(() => new THREE.MeshStandardMaterial({color: M.rail, roughness: 0.3, metalness: 0.8}), []);
  const ties = useMemo(() => new THREE.MeshStandardMaterial({color: M.darkwood, roughness: 0.9}), []);
  const zs: number[] = []; for (let z = z0; z <= z1 + 0.01; z += EL.bay) zs.push(z);
  const B = (z: number) => !buckle ? 0 : buckle.k * Math.exp(-((z - buckle.z) ** 2) / (2 * 8 * 8));
  const sag = (z: number) => 2.4 * B(z), push = (z: number) => 2.0 * B(z), twist = (z: number) => 0.25 * B(z);
  const [xa, xb] = EL.x, xm = (xa + xb) / 2;
  return (
    <group>
      {zs.map((z, i) => {
        const pz = push(z), sg = sag(z);
        const knee = EL.y * 0.45;
        return <group key={i}>
          {[xa, xb].map((x) => <group key={x}>
            <Beam a={[x, 0.05, z]} b={[x, knee, z + pz * 0.25]} w={0.42} h={0.32} mat={steel} />
            <Beam a={[x, knee, z + pz * 0.25]} b={[x + (x - xm) * twist(z), EL.y - 0.6 - sg, z + pz]} w={0.42} h={0.32} mat={steel} />
            <mesh position={[x, 0.15, z]}><boxGeometry args={[0.8, 0.3, 0.8]} /><meshStandardMaterial color={M.walk} roughness={0.9} /></mesh>
          </group>)}
          <Beam a={[xa - 0.4, EL.y - 0.5 - sg, z + pz]} b={[xb + 0.4, EL.y - 0.5 - sg - 0.4 * twist(z), z + pz]} w={0.5} h={0.35} mat={steelHi} />
          <Beam a={[xa, 0.9, z]} b={[xb, EL.y - 1.2 - sg, z + pz]} w={0.1} mat={steel} />
          <Beam a={[xb, 0.9, z]} b={[xa, EL.y - 1.2 - sg, z + pz]} w={0.1} mat={steel} />
          {i < zs.length - 1 && (() => {
            const z2 = zs[i + 1], pz2 = push(z2), sg2 = sag(z2);
            return <group>
              {[xa + 0.5, xb - 0.5].map((x) => <group key={x}>
                <Beam a={[x, EL.y - sg, z + pz]} b={[x, EL.y - sg2, z2 + pz2]} w={0.35} h={1.1} mat={steelHi} />
                <Beam a={[x, EL.y + 0.62 - sg, z + pz]} b={[x, EL.y + 0.62 - sg2, z2 + pz2]} w={0.55} h={0.08} mat={steel} />
              </group>)}
              {Array.from({length: 12}, (_, k) => {
                const u = (k + 0.5) / 12, zz = lerp(z + pz, z2 + pz2, u), yy = EL.y + 0.7 - lerp(sg, sg2, u);
                return <mesh key={k} position={[xm, yy, zz]} material={ties}><boxGeometry args={[4.6, 0.14, 0.22]} /></mesh>;
              })}
              {[xm - 0.72, xm + 0.72].map((x) => <Beam key={x} a={[x, EL.y + 0.83 - sg, z + pz]} b={[x, EL.y + 0.83 - sg2, z2 + pz2]} w={0.08} h={0.12} mat={rail} />)}
            </group>;
          })()}
        </group>;
      })}
    </group>
  );
};

// ───────── the harbour
/** Harbour water (gently moving, the sky reflected) beyond the wharf edge, and the training ship moored there. */
export const Harbour: React.FC<{t: number; p?: V3; w?: number; d?: number; ship?: boolean}> = ({t, p = [-75, 0, -40], w = 60, d = 140, ship = true}) => {
  const env = useSkyEnv();
  const geo = useMemo(() => new THREE.PlaneGeometry(w, d, 40, 60).rotateX(-Math.PI / 2), [w, d]);
  const mat = useMemo(() => new THREE.MeshPhysicalMaterial({color: M.water, roughness: 0.18, envMap: env, envMapIntensity: 0.9, ...floorMat({})}), [env]);
  useLayoutEffect(() => {
    const pos = geo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i); pos.setY(i, -0.6 + 0.12 * vnoise(x * 0.25 + t * 0.5, z * 0.25 - t * 0.3) + 0.05 * vnoise(x * 0.9 - t, z * 0.9)); }
    pos.needsUpdate = true; geo.computeVertexNormals();
  });
  const hull = useMemo(() => new THREE.MeshStandardMaterial({color: M.hull, roughness: 0.7}), []);
  const roll = 0.02 * Math.sin(t * 0.6);
  return (
    <group position={p}>
      <mesh geometry={geo} material={mat} receiveShadow />
      <mesh position={[w / 2, -0.1, 0]}><boxGeometry args={[0.6, 1.4, d]} /><meshStandardMaterial color={M.darkwood} roughness={0.9} /></mesh>
      {ship && <group position={[-4, -0.3, 10]} rotation={[0, 0, roll]}>
        <mesh material={hull} position={[0, 1.4, 0]} castShadow><boxGeometry args={[7, 3.2, 46]} /></mesh>
        <mesh material={hull} position={[0, 1.4, 23]} rotation={[0, Math.PI / 4, 0]}><boxGeometry args={[4.9, 3.2, 4.9]} /></mesh>
        <mesh position={[0, 3.2, 0]}><boxGeometry args={[6.6, 0.3, 44]} /><meshStandardMaterial color={M.wood} roughness={0.8} /></mesh>
        {[-12, 2, 14].map((z) => <group key={z}>
          <mesh position={[0, 13, z]} castShadow><cylinderGeometry args={[0.18, 0.28, 20, 8]} /><meshStandardMaterial color={M.darkwood} /></mesh>
          {[9, 14, 19].map((y) => <mesh key={y} position={[0, y, z]}><boxGeometry args={[0.15, 0.15, 7 - (y - 9) * 0.3]} /><meshStandardMaterial color={M.darkwood} /></mesh>)}
        </group>)}
        <mesh position={[0, 6, -4]}><cylinderGeometry args={[0.8, 0.9, 5, 12]} /><meshStandardMaterial color={M.hull} /></mesh>
      </group>}
      {ship && <Smoke t={t} p={[-4, 8.7, 6]} n={10} s={1.6} />}
    </group>
  );
};

// ───────── air: smoke, breath, gulls
/** Chimney / funnel smoke: seeded puffs rising, growing, drifting with the wind (+z), fading. */
export const Smoke: React.FC<{t: number; p: V3; n?: number; s?: number; seed?: string}> = ({t, p, n = 8, s = 1, seed = 'sm'}) => {
  const mat = useMemo(() => new THREE.MeshStandardMaterial({color: M.slush, roughness: 1, transparent: true, opacity: 0.35, depthWrite: false}), []);
  return <group position={p}>{Array.from({length: n}, (_, i) => {
    const k = ((t * 0.18 + i / n + random(`${seed}${i}`) * 0.05) % 1);
    return <mesh key={i} position={[0.4 * s * Math.sin(i), k * 7 * s, k * 6 * s]} scale={s * (0.4 + 1.6 * k)} material={mat}><icosahedronGeometry args={[1, 1]} /></mesh>;
  })}</group>;
};
/** Breath on the cold air: a puff out of the mouth every ~2.4 s (seeded phase), growing and fading. p = mouth, dir along +x. */
export const Breath: React.FC<{t: number; p: V3; ry?: number; k?: number; seed?: number; rate?: number}> = ({t, p, ry = 0, k = 1, seed = 0, rate = 2.4}) => {
  const mats = useMemo(() => Array.from({length: 4}, () => new THREE.MeshBasicMaterial({color: M.breath, transparent: true, opacity: 0.3, depthWrite: false})), []);
  const c = ((t + random(`br${seed}`) * rate) % rate) / rate;
  if (c > 0.6 || k <= 0) return null;
  const q = c / 0.6;
  return <group position={p} rotation={[0, ry, 0]}>{mats.map((m, i) => {
    m.opacity = 0.34 * k * (1 - q) * (1 - i * 0.15);
    return <mesh key={i} position={[0.05 + 0.35 * q * (1 + i * 0.3), 0.04 * i + 0.12 * q, 0.03 * (i - 1.5)]} scale={0.04 + 0.12 * q * (1 + 0.2 * i)} material={m}><sphereGeometry args={[1, 8, 6]} /></mesh>;
  })}</group>;
};
/** Gulls wheeling over the harbour: flapping, circling (seeded radii and phases). */
export const Gulls: React.FC<{t: number; n?: number; p?: V3; r?: number; seed?: string}> = ({t, n = 6, p = [0, 14, -20], r = 10, seed = 'gl'}) => {
  const mat = useMemo(() => new THREE.MeshStandardMaterial({color: M.white, roughness: 0.8, side: THREE.DoubleSide}), []);
  return <group position={p}>{Array.from({length: n}, (_, i) => {
    const q = (k: string) => random(`${seed}${k}${i}`);
    const a = t * (0.25 + 0.2 * q('s')) * (q('d') > 0.5 ? 1 : -1) + q('a') * 6, rr = r * (0.5 + 0.6 * q('r'));
    const flap = 0.7 * Math.sin(t * (7 + 3 * q('f')) + i);
    return <group key={i} position={[Math.cos(a) * rr, 2 * Math.sin(t * 0.5 + i), Math.sin(a) * rr]} rotation={[0, -a + (q('d') > 0.5 ? 0 : Math.PI), 0]} scale={1.2}>
      <mesh material={mat} scale={[0.1, 0.1, 0.38]}><sphereGeometry args={[1, 8, 6]} /></mesh>
      {[-1, 1].map((s) => <mesh key={s} material={mat} position={[s * 0.35, 0.06 * Math.sin(flap) , 0]} rotation={[0, 0, s * flap]}><boxGeometry args={[0.7, 0.01, 0.16]} /></mesh>)}
    </group>;
  })}</group>;
};

// ───────── people
export type Look = {coat: string; hat?: 'cap' | 'bowler' | 'none' | 'shawl' | 'sailor' | 'helmet'; skirt?: boolean; h?: number; scarf?: string; trousers?: string};
export const LOOKS: Record<string, Look> = {
  worker: {coat: M.coat2, hat: 'cap', scarf: M.shawl}, clerk: {coat: M.coat1, hat: 'bowler'}, teamster: {coat: M.coat3, hat: 'cap'},
  woman: {coat: M.shawl, hat: 'shawl', skirt: true}, boy: {coat: M.coat4, hat: 'cap', h: 0.78}, sailor: {coat: M.navy, hat: 'sailor', trousers: M.navy},
  fireman: {coat: M.navy, hat: 'helmet', trousers: M.coat1},
};
export type Pose = {
  /** running: phase (radians, grows with distance) and amount 0..1 (0 = standing) */
  run?: number; runK?: number;
  /** falling forward 0..1 (pivot at the feet) */
  fall?: number;
  /** sunk into the syrup by this many metres; struggle 0..1 makes the arms and torso fight it */
  sink?: number; struggle?: number;
  /** reaching forward with both arms 0..1 (rescuers), head tilt, lean forward (rad) */
  reach?: number; lean?: number; look?: number;
  /** wading: a slow high-stepping gait in thick syrup, phase in radians */
  wade?: number;
};
/** A period person facing +x, origin at the feet. Hips, knees, shoulders and elbows hinge; poses mix freely. */
export const Person: React.FC<{p: V3; ry?: number; look: Look; pose?: Pose; t: number; seed?: number; breath?: number}> = ({p, ry = 0, look, pose = {}, t, seed = 0, breath = 0}) => {
  const coat = useMemo(() => new THREE.MeshStandardMaterial({color: look.coat, roughness: 0.88}), [look.coat]);
  const trou = useMemo(() => new THREE.MeshStandardMaterial({color: look.trousers ?? M.coat1, roughness: 0.9}), [look.trousers]);
  const skin = useMemo(() => new THREE.MeshStandardMaterial({color: M.skin, roughness: 0.6}), []);
  const dark = useMemo(() => new THREE.MeshStandardMaterial({color: M.hat, roughness: 0.7}), []);
  const boot = useMemo(() => new THREE.MeshStandardMaterial({color: M.boot, roughness: 0.5}), []);
  const white = useMemo(() => new THREE.MeshStandardMaterial({color: M.white, roughness: 0.7}), []);
  const scarf = useMemo(() => new THREE.MeshStandardMaterial({color: look.scarf ?? M.shawl, roughness: 0.95}), [look.scarf]);
  const h = look.h ?? 1;
  const runK = pose.runK ?? 0, ph = pose.run ?? 0, wd = pose.wade, st = pose.struggle ?? 0;
  const idle = 0.02 * Math.sin(t * 1.3 + seed * 2.1);
  // legs: hip swing and knee bend per side (0 = left/near +z, 1 = right)
  const leg = (s: number) => {
    if (wd !== undefined) { const q = Math.sin(wd + s * Math.PI); return {hip: -0.55 * Math.max(0, q) + 0.1, knee: 1.1 * Math.max(0, q)}; }
    const q = Math.sin(ph + s * Math.PI);
    return {hip: runK * 0.75 * q, knee: runK * (0.25 + 0.9 * Math.max(0, -Math.cos(ph + s * Math.PI)))};
  };
  const arm = (s: number) => {
    const q = Math.sin(ph + s * Math.PI + Math.PI);
    const flail = st * (0.9 + 0.7 * Math.sin(t * (4.2 + s) + seed + s * 2));
    return {sh: runK * 0.8 * q - (pose.reach ?? 0) * 1.35 - flail, el: runK * 0.9 + 0.2 + (pose.reach ?? 0) * 0.2 + st * 0.5 * Math.sin(t * 3 + s)};
  };
  const bob = runK * 0.06 * Math.abs(Math.sin(ph));
  const lean = (pose.lean ?? 0) + runK * 0.22 + st * 0.15 * Math.sin(t * 2.3 + seed);
  const twist = st * 0.35 * Math.sin(t * 1.9 + seed);
  const fall = smooth(pose.fall ?? 0) * 1.45;
  const sink = pose.sink ?? 0;
  const LEG = 0.46;
  return (
    <group position={p} rotation={[0, ry, 0]} scale={h}>
      <group rotation={[0, 0, -fall]} position={[0, -sink + bob, 0]}>
        {[0, 1].map((s) => { const L = leg(s), z = s ? -0.1 : 0.1; return (
          <group key={s} position={[0, 0.92, z]} rotation={[0, 0, L.hip]}>
            <mesh position={[0, -LEG / 2, 0]} material={trou} castShadow><capsuleGeometry args={[0.075, LEG - 0.1, 4, 8]} /></mesh>
            <group position={[0, -LEG, 0]} rotation={[0, 0, -L.knee]}>
              <mesh position={[0, -LEG / 2, 0]} material={trou} castShadow><capsuleGeometry args={[0.065, LEG - 0.1, 4, 8]} /></mesh>
              <mesh position={[0.06, -LEG + 0.01, 0]} material={boot} castShadow><boxGeometry args={[0.26, 0.1, 0.11]} /></mesh>
            </group>
          </group>); })}
        {look.skirt && <mesh position={[0, 0.55, 0]} material={coat} castShadow><cylinderGeometry args={[0.2, 0.34 + 0.08 * runK, 0.8, 14]} /></mesh>}
        {/* coat skirt below the waist */}
        {!look.skirt && <mesh position={[0, 0.78, 0]} material={coat} castShadow scale={[0.9, 1, 1]}><cylinderGeometry args={[0.22, 0.26, 0.34, 14, 1, true]} /></mesh>}
        <group position={[0, 0.92, 0]} rotation={[0, twist, -lean]}>
          <mesh position={[0, 0.25, 0]} material={coat} castShadow scale={[0.78, 1, 1]}><cylinderGeometry args={[0.21, 0.23, 0.56, 14]} /></mesh>
          <mesh position={[0, 0.54, 0]} material={coat} castShadow scale={[0.75, 0.55, 1]}><sphereGeometry args={[0.25, 14, 10]} /></mesh>
          {look.scarf && <mesh position={[0, 0.6, 0]} material={scarf}><torusGeometry args={[0.1, 0.045, 6, 14]} /></mesh>}
          {look.hat === 'sailor' && <mesh position={[-0.12, 0.52, 0]} rotation={[0, 0, 0.3]} material={white}><boxGeometry args={[0.04, 0.2, 0.36]} /></mesh>}
          {[0, 1].map((s) => { const A = arm(s), z = s ? -0.27 : 0.27; return (
            <group key={s} position={[0, 0.56, z]} rotation={[s ? 0.1 : -0.1, 0, A.sh]}>
              <mesh position={[0, -0.16, 0]} material={coat} castShadow><capsuleGeometry args={[0.06, 0.24, 4, 8]} /></mesh>
              <group position={[0, -0.32, 0]} rotation={[0, 0, A.el]}>
                <mesh position={[0, -0.14, 0]} material={coat} castShadow><capsuleGeometry args={[0.052, 0.22, 4, 8]} /></mesh>
                <mesh position={[0, -0.3, 0]} material={skin}><sphereGeometry args={[0.05, 8, 6]} /></mesh>
              </group>
            </group>); })}
          <group position={[0, 0.66, 0]} rotation={[0, 0.3 * (pose.look ?? 0) + 0.15 * Math.sin(t * 0.7 + seed), idle + (pose.look ?? 0) * 0.2]}>
            <mesh position={[0, 0.05, 0]} material={skin}><cylinderGeometry args={[0.05, 0.06, 0.1, 8]} /></mesh>
            <mesh position={[0.01, 0.2, 0]} material={skin} castShadow scale={[1, 1.15, 0.92]}><sphereGeometry args={[0.11, 16, 12]} /></mesh>
            <mesh position={[0.115, 0.18, 0]} material={skin}><coneGeometry args={[0.02, 0.05, 6]} /></mesh>
            <mesh position={[-0.02, 0.23, 0]} scale={[1.02, 1, 0.96]}><sphereGeometry args={[0.116, 14, 8, Math.PI * 0.55, Math.PI * 1.25, 0, Math.PI * 0.6]} /><meshStandardMaterial color={M.darkwood} roughness={0.9} side={THREE.DoubleSide} /></mesh>
            {look.hat === 'cap' && <><mesh position={[0, 0.31, 0]} material={dark} castShadow scale={[1.1, 0.5, 1]}><sphereGeometry args={[0.13, 12, 8]} /></mesh><mesh position={[0.11, 0.29, 0]} material={dark}><boxGeometry args={[0.1, 0.015, 0.18]} /></mesh></>}
            {look.hat === 'bowler' && <><mesh position={[0, 0.32, 0]} material={dark} castShadow><sphereGeometry args={[0.12, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh><mesh position={[0, 0.31, 0]} material={dark}><cylinderGeometry args={[0.18, 0.18, 0.015, 18]} /></mesh></>}
            {look.hat === 'shawl' && <mesh position={[-0.02, 0.2, 0]} material={coat} scale={[1.05, 1.2, 1.1]}><sphereGeometry args={[0.13, 14, 10, Math.PI * 0.5, Math.PI * 1.3, 0, Math.PI * 0.75]} /></mesh>}
            {look.hat === 'sailor' && <mesh position={[0, 0.31, 0]} material={white} castShadow><cylinderGeometry args={[0.12, 0.1, 0.08, 16]} /></mesh>}
            {look.hat === 'helmet' && <><mesh position={[0, 0.31, 0]} material={dark} castShadow><sphereGeometry args={[0.13, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh><mesh position={[-0.06, 0.3, 0]} material={dark} scale={[1.6, 0.1, 1.1]}><sphereGeometry args={[0.14, 14, 6]} /></mesh></>}
            {breath > 0 && <Breath t={t} p={[0.12, 0.16, 0]} k={breath} seed={seed} />}
          </group>
        </group>
      </group>
    </group>
  );
};
/** Run phase for a person running at v m/s: phase grows with distance (stride ~1.6 m). */
export const runPhase = (dist: number) => (dist / 1.6) * Math.PI * 2;

// ───────── the horse and wagon
/** A delivery wagon with a horse, facing +x, origin at the wagon's middle on the ground. dist (m) turns the wheels
 *  and drives the trot; caught 0..1 tips the wagon and rears the horse (the wave takes them). */
export const Wagon: React.FC<{p: V3; ry?: number; t: number; dist?: number; trot?: number; caught?: number; load?: boolean}> = ({p, ry = 0, t, dist = 0, trot = 0, caught = 0, load = true}) => {
  const wood = useMemo(() => new THREE.MeshStandardMaterial({color: M.wood, roughness: 0.8}), []);
  const dark = useMemo(() => new THREE.MeshStandardMaterial({color: M.darkwood, roughness: 0.8}), []);
  const horse = useMemo(() => new THREE.MeshStandardMaterial({color: M.horse, roughness: 0.6}), []);
  const mane = useMemo(() => new THREE.MeshStandardMaterial({color: M.mane, roughness: 0.85}), []);
  const R = 0.55, wheelA = -dist / R;
  const ph = dist * 2.2 + t * 0.2;
  const c = smooth(caught);
  const legs: [number, number, number][] = [[0.62, 0.22, 0], [0.62, -0.22, Math.PI], [-0.62, 0.22, Math.PI * 0.5], [-0.62, -0.22, Math.PI * 1.5]];
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <group rotation={[0.5 * c, 0, 0.15 * c]} position={[0, 0.4 * c, 0]}>
        <mesh position={[0, 1.05, 0]} material={wood} castShadow><boxGeometry args={[3.2, 0.1, 1.6]} /></mesh>
        {[-0.8, 0.8].map((z) => <mesh key={z} position={[0, 1.35, z]} material={wood} castShadow><boxGeometry args={[3.2, 0.5, 0.06]} /></mesh>)}
        <mesh position={[-1.6, 1.35, 0]} material={wood}><boxGeometry args={[0.06, 0.5, 1.6]} /></mesh>
        <mesh position={[1.4, 1.7, 0]} material={dark} castShadow><boxGeometry args={[0.5, 0.12, 1.4]} /></mesh>
        {load && [[-0.9, 0.35], [-0.9, -0.35], [-0.2, 0.35], [-0.2, -0.35], [-0.55, 0]].map(([x, z], i) => <mesh key={i} position={[x, 1.48 + (i === 4 ? 0.62 : 0), z]} material={dark} castShadow><cylinderGeometry args={[0.3, 0.27, 0.75, 12]} /></mesh>)}
        {[[-1.0, 0.85], [-1.0, -0.85], [1.0, 0.85], [1.0, -0.85]].map(([x, z], i) => (
          <group key={i} position={[x, R, z]} rotation={[0, 0, wheelA]}>
            <mesh material={dark} rotation={[Math.PI / 2, 0, 0]} castShadow><torusGeometry args={[R, 0.04, 6, 24]} /></mesh>
            {Array.from({length: 6}, (_, k) => <mesh key={k} material={dark} rotation={[0, 0, (k * Math.PI) / 6]}><boxGeometry args={[0.04, R * 2, 0.03]} /></mesh>)}
          </group>
        ))}
        {[-0.35, 0.35].map((z) => <Beam key={z} a={[1.5, 1.0, z]} b={[3.6, 1.15, z * 0.9]} w={0.06} mat={dark} />)}
      </group>
      {/* the horse between the shafts: body, neck, head, four trotting legs, tail */}
      <group position={[3.6, 0, 0]} rotation={[0, 0, 0.5 * c]}>
        <mesh position={[0, 1.3 + 0.03 * Math.sin(ph * 2) * trot, 0]} rotation={[0, 0, Math.PI / 2]} scale={[0.85, 1, 0.7]} material={horse} castShadow><capsuleGeometry args={[0.36, 1.0, 8, 14]} /></mesh>
        <group position={[0.75, 1.5, 0]} rotation={[0, 0, -0.7 + 0.08 * Math.sin(ph * 2) * trot + 0.6 * c]}>
          <mesh position={[0, 0.42, 0]} scale={[1, 1, 0.7]} material={horse} castShadow><cylinderGeometry args={[0.16, 0.32, 0.95, 12]} /></mesh>
          <mesh position={[-0.15, 0.45, 0]} scale={[0.6, 1, 0.3]} material={mane}><cylinderGeometry args={[0.14, 0.22, 0.95, 8]} /></mesh>
          <group position={[0, 0.9, 0]} rotation={[0, 0, -1.5]}>
            <mesh position={[0, 0.25, 0]} scale={[1, 1, 0.78]} material={horse} castShadow><cylinderGeometry args={[0.09, 0.15, 0.6, 12]} /></mesh>
            {[-1, 1].map((s) => <mesh key={s} position={[-0.1, -0.06, s * 0.06]} rotation={[0, 0, 2.3]} material={horse}><coneGeometry args={[0.035, 0.15, 6]} /></mesh>)}
          </group>
        </group>
        {legs.map(([x, z, o], i) => {
          const q = Math.sin(ph * 2 + o) * trot, rear = i < 2 ? -0.9 * c : 0;
          return <group key={i} position={[x, 1.05, z]} rotation={[0, 0, 0.45 * q + rear]}>
            <mesh position={[0, -0.25, 0]} material={horse} castShadow><capsuleGeometry args={[0.09, 0.4, 4, 8]} /></mesh>
            <group position={[0, -0.5, 0]} rotation={[0, 0, -0.9 * Math.max(0, -q) - 0.6 * c * (i < 2 ? 1 : 0)]}>
              <mesh position={[0, -0.25, 0]} material={horse} castShadow><cylinderGeometry args={[0.045, 0.04, 0.5, 8]} /></mesh>
              <mesh position={[0, -0.52, 0]} material={mane}><cylinderGeometry args={[0.06, 0.075, 0.08, 10]} /></mesh>
            </group>
          </group>;
        })}
        <group position={[-0.9, 1.4, 0]} rotation={[0.3 * Math.sin(t * 1.5), 0, -0.4 - 0.3 * trot]}><mesh position={[0, -0.4, 0]} material={mane}><coneGeometry args={[0.1, 0.85, 8]} /></mesh></group>
      </group>
    </group>
  );
};

// ───────── cold
/** A wall thermometer on a wooden board: a glass tube with a red column at `temp` (°F, scale 0..60). Ticks only, no
 *  numerals (numbers on screen come from the spec). Origin at the board's centre, facing +z, 0.6 m tall. frost 0..1. */
export const Thermometer: React.FC<{p?: V3; ry?: number; temp: number; frost?: number; mark?: number}> = ({p = [0, 0, 0], ry = 0, temp, frost = 0, mark}) => {
  const board = useMemo(() => canvasTex(128, 512, (g) => {
    g.fillStyle = shade(M.wood, 1.25); g.fillRect(0, 0, 128, 512);
    for (let i = 0; i < 30; i++) { g.fillStyle = `rgba(40,25,15,${0.1 * random(`tg${i}`)})`; g.fillRect(0, random(`tgy${i}`) * 512, 128, 2 + 4 * random(`tgh${i}`)); }
    g.fillStyle = '#f0e8d6'; g.fillRect(24, 30, 80, 452); // lint-ok: enamel scale plate
    g.fillStyle = M.door;
    for (let k = 0; k <= 60; k += 2) { const y = 440 - (k / 60) * 380, long = k % 10 === 0; g.fillRect(long ? 30 : 44, y - (long ? 2 : 1), long ? 26 : 12, long ? 4 : 2); g.fillRect(long ? 72 : 72, y - (long ? 2 : 1), long ? 26 : 12, long ? 4 : 2); }
  }), []);
  const k = clamp01(temp / 60);
  const H = 0.6, tubeB = -0.22, tubeT = 0.24;
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <mesh castShadow><boxGeometry args={[0.15, H, 0.02]} /><meshStandardMaterial map={board} roughness={0.7} /></mesh>
      <mesh position={[0, (tubeB + tubeT) / 2, 0.025]}><cylinderGeometry args={[0.009, 0.009, tubeT - tubeB, 10]} /><meshPhysicalMaterial color={M.glassT} roughness={0.05} transparent opacity={0.35} /></mesh>
      <mesh position={[0, tubeB + (tubeT - tubeB) * k / 2, 0.025]}><cylinderGeometry args={[0.005, 0.005, (tubeT - tubeB) * k, 8]} /><meshStandardMaterial color={M.mercury} emissive={M.mercury} emissiveIntensity={0.3} /></mesh>
      <mesh position={[0, tubeB - 0.02, 0.025]}><sphereGeometry args={[0.018, 12, 10]} /><meshStandardMaterial color={M.mercury} emissive={M.mercury} emissiveIntensity={0.3} /></mesh>
      {mark !== undefined && <mesh position={[0.05, tubeB + (tubeT - tubeB) * clamp01(mark / 60), 0.02]}><boxGeometry args={[0.03, 0.006, 0.004]} /><meshBasicMaterial color={color.signal} toneMapped={false} /></mesh>}
      {frost > 0 && <mesh position={[0, 0, 0.012]}><planeGeometry args={[0.16, H]} /><meshStandardMaterial color={M.snow} transparent opacity={0.25 * frost} roughness={1} depthWrite={false} /></mesh>}
    </group>
  );
};

// ───────── the whole set
/** Commercial Street as one set: street, brick row (right), wooden houses + the firehouse (left), the el, the tank,
 *  the harbour, gulls and chimney smoke. Each moving part takes its own state, so a scene sets only what it changes. */
export const Set: React.FC<{t: number; burst?: number; ooze?: number; buckle?: {z: number; k: number}; flatten?: number; shove?: number; cold?: number; lite?: boolean; sky?: boolean; rowN?: number}> =
  ({t, burst = 0, ooze = 0, buckle, flatten = 0, shove = 0, cold = 0, lite = false, sky = true, rowN = 10}) => (
  <group>
    {sky && <Sky cold={cold} />}
    {/* an apron of wharf and yards around everything, so a high or far shot never sees the set's edge */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[56, 0.01, 0]} receiveShadow><planeGeometry args={[200, 400]} /><meshStandardMaterial color={new THREE.Color(M.walk).lerp(new THREE.Color(M.gap), 0.7 * cold)} roughness={0.95} polygonOffset polygonOffsetFactor={-1} polygonOffsetUnits={-1} /></mesh>
    <Street snow={cold > 0} />
    <BrickRow n={rowN} />
    <Elevated buckle={buckle} />
    {/* left side, from the tank down the street: two wooden houses, the firehouse, then more houses */}
    <WoodHouse p={[-STREET.halfW - STREET.walk, 0, -30]} w={8} h={7} tone={M.clap} seed="w1" flatten={flatten} />
    <WoodHouse p={[-STREET.halfW - STREET.walk, 0, -21]} w={8} h={8} tone={M.clapRed} seed="w2" flatten={flatten * 0.8} />
    <WoodHouse p={[-STREET.halfW - STREET.walk, 0, -11]} w={10} h={9} tone={M.clap2} seed="fh" sign="ENGINE 31" shove={shove} />
    {!lite && <WoodHouse p={[-STREET.halfW - STREET.walk, 0, 0]} w={9} h={8} tone={M.clap} seed="w3" />}
    {!lite && <WoodHouse p={[-STREET.halfW - STREET.walk, 0, 10]} w={9} h={10} tone={M.clapRed} seed="w4" />}
    <Tank t={t} burst={burst} ooze={ooze} />
    <Harbour t={t} />
    <Gulls t={t} p={[-30, 22, -40]} r={14} />
    <Smoke t={t} p={[16, 15, -20]} s={0.7} seed="c1" />
    <Smoke t={t} p={[15, 16, 4]} s={0.6} seed="c2" />
  </group>
);

// ───────── night and the lab (phase 2)
/** A hand lantern: a warm glass box and a short-range light (a physical light colour, not the accent). flicker by t. */
export const Lantern: React.FC<{p: V3; t: number; k?: number; seed?: number}> = ({p, t, k = 1, seed = 0}) => {
  const f = k * (0.85 + 0.15 * Math.sin(t * 11 + seed * 3) * Math.sin(t * 7.3 + seed));
  return (
    <group position={p}>
      <mesh><boxGeometry args={[0.16, 0.24, 0.16]} /><meshStandardMaterial color={M.lamp} emissive={M.lamp} emissiveIntensity={2.2 * f} transparent opacity={0.9} /></mesh>
      <mesh position={[0, 0.16, 0]}><coneGeometry args={[0.12, 0.08, 4]} /><meshStandardMaterial color={M.hat} /></mesh>
      <pointLight color={M.lamp} intensity={6 * f} distance={7} decay={1.6} />
    </group>
  );
};
/** A lab beaker of molasses with a spoon lifting out of it. warm: it runs off the spoon in a thin quick stream and
 *  drops; chilled (cold 1): frost on the glass and the molasses hangs from the spoon in a thick rope. lift 0..1. */
export const Beaker: React.FC<{p: V3; t: number; cold: number; lift: number}> = ({p, t, cold, lift}) => {
  const mol = useMolMat(cold);
  const glass = useMemo(() => new THREE.MeshPhysicalMaterial({color: M.glassT, roughness: 0.05, transparent: true, opacity: 0.12, side: THREE.DoubleSide, depthWrite: false}), []);
  const frost = useMemo(() => new THREE.MeshStandardMaterial({color: M.snow, roughness: 1, transparent: true, opacity: 0.1, depthWrite: false}), []); // 0.45, then 0.2 hid the fill (render v1)
  const steel = useMemo(() => new THREE.MeshStandardMaterial({color: M.rail, roughness: 0.25, metalness: 0.9}), []);
  const R = 0.11, H = 0.26, level = 0.17;
  const sy = level + 0.02 + 0.22 * lift, sx = 0.02;
  // the strand: warm thins to a thread that breaks into drops; chilled stays a thick rope sagging to the surface
  const strandR = cold > 0.5 ? 0.022 : 0.004, n = 5;
  return (
    <group position={p}>
      <mesh material={glass} position={[0, H / 2, 0]}><cylinderGeometry args={[R, R, H, 32, 1, true]} /></mesh>
      <mesh position={[0, level / 2, 0]}><cylinderGeometry args={[R - 0.004, R - 0.004, level, 32]} /><meshStandardMaterial color={M.molThin} emissive={M.molThin} emissiveIntensity={0.35} roughness={0.15} /></mesh>
      <mesh position={[0, level + 0.001, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[R - 0.004, 32]} /><meshStandardMaterial color={M.mol} roughness={cold > 0.5 ? 0.7 : 0.1} /></mesh>
      <mesh material={glass} position={[0, H, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[R, 0.004, 6, 40]} /></mesh>
      <mesh material={glass} position={[0, 0.002, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[R + 0.006, 32]} /></mesh>
      {cold > 0.5 && <mesh material={frost} position={[0, H / 2, 0]} scale={1.01}><cylinderGeometry args={[R, R, H, 32, 1, true]} /></mesh>}
      {/* spoon: bowl and handle */}
      <group position={[sx, sy, 0]} rotation={[0, 0, 0.25]}>
        <mesh material={steel} scale={[1, 0.4, 0.7]}><sphereGeometry args={[0.035, 14, 8]} /></mesh>
        <Beam a={[0.02, 0.01, 0]} b={[0.06, 0.24, 0]} w={0.01} h={0.004} mat={steel} />
        {cold > 0.5 && <mesh material={mol} position={[0, -0.02, 0]} scale={[1.1, 0.6, 0.8]}><sphereGeometry args={[0.04, 12, 8]} /></mesh>}
      </group>
      {lift > 0.05 && <Limb a={[sx, sy - 0.02, 0]} b={[sx - 0.005, level + 0.005, 0]} r={strandR * (cold > 0.5 ? 1 + 0.2 * Math.sin(t * 1.5) : 1)} mat={mol} />}
      {lift > 0.05 && cold <= 0.5 && Array.from({length: n}, (_, i) => {
        const k = ((t * 1.6 + i / n) % 1);
        return <mesh key={i} material={mol} position={[sx, sy - 0.03 - k * (sy - level - 0.03), 0]} scale={[1, 1.4, 1]}><sphereGeometry args={[0.009, 8, 6]} /></mesh>;
      })}
      {cold > 0.5 && lift > 0.05 && <mesh material={mol} position={[sx, level + 0.012, 0]} scale={[1.6, 0.5, 1.6]}><sphereGeometry args={[0.03, 12, 8]} /></mesh>}
    </group>
  );
};
/** The lab bench and wall behind the beakers: plain, pale, out of the way. */
export const Bench: React.FC = () => (
  <group>
    <mesh position={[0, 0.45, 0]} receiveShadow castShadow><boxGeometry args={[2.4, 0.06, 1.0]} /><meshStandardMaterial color={M.darkwood} roughness={0.5} /></mesh>
    <mesh position={[0, 0.2, 0]}><boxGeometry args={[2.3, 0.4, 0.9]} /><meshStandardMaterial color={M.door} roughness={0.8} /></mesh>
    <mesh position={[0, 1.5, -0.6]} receiveShadow><boxGeometry args={[4, 3, 0.05]} /><meshStandardMaterial color={M.trim} roughness={0.9} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]} receiveShadow><planeGeometry args={[6, 6]} /><meshStandardMaterial color={M.walk} roughness={0.9} polygonOffset polygonOffsetFactor={-2} polygonOffsetUnits={-2} /></mesh>
  </group>
);
