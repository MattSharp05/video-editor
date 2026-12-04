// Every time in the film comes from the voiceover's line starts (src/line_starts.json) and word cues (src/words.json),
// so a new VO re-times picture and sound together.
// World: a camera sensor lying in the XZ plane (y up). One cell = one pixel, pitch 1. Cell (i, j): x = i - NX/2 + 0.5,
// z = j - NY/2 + 0.5 (j = 0 is the far / top edge). Well floor at y = -0.32, filter tile on top (y 0..0.12), microlens above.
import * as THREE from 'three';
import {VO_END, cue} from './lib';
import starts from './line_starts.json';

export const L = starts as number[];                 // l01..l10 start times (index 0 = l01)
export const DUR_S = VO_END + 1.6;
export const AMBER = '#FFB347', GOLD = '#FFD27A', CORAL = '#FF6A4A', WHITE = '#F4F1EA';
export const RED = '#FF4A3D', GREEN = '#3EE07A', BLUE = '#4C8DFF';
export const NX = 48, NY = 80;
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const lin = (t: number, a: number, b: number) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const lerp = (a: number, b: number, x: number) => a + (b - a) * x;

export const cellX = (i: number) => i - NX / 2 + 0.5;
export const cellZ = (j: number) => j - NY / 2 + 0.5;
export const cellPos = (i: number, j: number, y = 0) => new THREE.Vector3(cellX(i), y, cellZ(j));
// Bayer RGGB: 0 = red, 1 = green, 2 = blue
export const bayer = (i: number, j: number) => ((i & 1) + (j & 1));

// ---- the photo: an apple with a leaf on a blue backdrop, in cell units ----
const AC = {x: 24, y: 45}, AR = 15.5;
export const image = (i: number, j: number): [number, number, number] => {
  const x = i + 0.5, y = j + 0.5;
  // backdrop: deep blue at the top to teal, a dark table at the bottom
  const v = y / NY;
  let c: [number, number, number] = [lerp(0.06, 0.08, v), lerp(0.16, 0.38, v), lerp(0.55, 0.62, v)];
  if (y > 66) c = [0.24, 0.13, 0.07];
  // shadow under the apple on the table
  const sh = Math.hypot((x - AC.x) / 16, (y - 66.5) / 2.2);
  if (y > 66 && sh < 1) c = c.map((q) => q * (0.35 + 0.65 * sh)) as typeof c;
  // apple: two lobes at the top, shaded toward the lower right
  const dx = x - AC.x, dy = y - AC.y;
  const lobe = dy < -AR * 0.55 ? Math.abs(dx) < 2.2 ? 0.86 : 1 : 1;
  const r = Math.hypot(dx * 1.02, dy) / (AR * lobe);
  if (r < 1) {
    const shade = 0.55 + 0.45 * Math.max(0, 1 - Math.hypot(dx + 6, dy + 6) / 26);
    c = [0.86 * shade + 0.08, 0.1 * shade + 0.03 * (1 - r), 0.07 * shade];
    // a yellow-orange blush near the top
    if (dy < -6) c[1] += 0.12 * (1 - r);
    // highlight
    const h = Math.hypot(x - 17.5, y - 37.5) / 3.2;
    if (h < 1) c = c.map((q) => lerp(q, 1, (1 - h) * 0.85)) as typeof c;
  }
  // stem
  if (Math.abs(x - 24.5 - (y - 31) * 0.25) < 0.9 && y > 25 && y < 33) c = [0.32, 0.18, 0.08];
  // leaf: an ellipse up and to the right of the stem
  const lx = x - 31, ly = y - 26.5, ca = Math.cos(-0.5), sa = Math.sin(-0.5);
  const u = (lx * ca - ly * sa) / 7.5, w = (lx * sa + ly * ca) / 3.2;
  if (u * u + w * w < 1) c = [0.16, 0.62 - 0.2 * Math.abs(w), 0.14];
  return c;
};
export const lum = (c: [number, number, number]) => 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2];

// the pixel the film follows: a red-filter cell inside the apple
export const PI_ = 22, PJ = 46;
export const P = cellPos(PI_, PJ);
// two cells for the "how much" tags (l03): the highlight and the shaded lower edge
export const HI = {i: 19, j: 38}, LO = {i: 25, j: 47};

// ---- beats from the words ----
export const T_BLIND = cue('colorblind');
export const T_GUESS1 = cue('guesses', 0);
export const T_HOWMUCH = cue('How');
export const T_FILTER = cue('filter');
export const T_HALF = cue('Half');
export const T_EYES = cue('eyes');
export const T_MISSING = cue('missing');
export const T_PEEK = cue('peeking');
export const T_THIRTY6 = L[8] + 1.2;

// ---- shots: hard cuts 0.1 s before a line's first word ----
type V3 = [number, number, number];
export type Shot = {name: string; a: number; b: number; from: [V3, V3]; to: [V3, V3]};
const SH: {name: string; first: number; from: [V3, V3]; to: [V3, V3]}[] = [
  {name: 'hook', first: 0, from: [[-3, 110, 36], [0, 0, 1]], to: [[3, 94, 28], [0, 0, 1.5]]},
  {name: 'wells', first: 1, from: [[-9, 7, 14], [-5, 0, 1]], to: [[-6, 5.5, 11], [-4, 0, 1.5]]},
  {name: 'count', first: 2, from: [[0, 21, 21], [-1.5, 0, 3]], to: [[-3, 19.5, 19.5], [-1.5, 0, 3]]},
  {name: 'filters', first: 3, from: [[4, 7, 15], [-1.5, 0, 5]], to: [[1, 6.2, 13.5], [-1.5, 0, 5.5]]},
  {name: 'pass', first: 4, from: [[-6, 6.5, 12], [-1, 0, 6]], to: [[-4, 5.5, 10.5], [-1, 0, 6.5]]},
  {name: 'green', first: 5, from: [[2, 15, 19], [-1.5, 0, 5]], to: [[-2, 17, 21], [-1.5, 0, 4]]},
  {name: 'pixel', first: 6, from: [[-1.5, 7, 12.5], [-1.5, 0, 6.5]], to: [[0.5, 6.4, 11.5], [-1.5, 0, 6.5]]},
  {name: 'peek', first: 7, from: [[-4, 8.5, 13], [-1.5, 0, 6.5]], to: [[-6, 30, 34], [-1.5, 0, 4]]},
  {name: 'photo', first: 8, from: [[-4, 74, 30], [0, 0, -0.5]], to: [[4, 108, 28], [0, 0, -1]]},
];
export const SHOTS: Shot[] = SH.map((s, i) => ({
  name: s.name, from: s.from, to: s.to,
  a: s.first === 0 ? 0 : L[s.first] - 0.1,
  b: i + 1 < SH.length ? L[SH[i + 1].first] - 0.1 : DUR_S + 1,
}));
export const shotAt = (t: number) => SHOTS.find((s) => t >= s.a && t < s.b) ?? SHOTS[SHOTS.length - 1];

const easeIO = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const easeOut = (x: number) => 1 - Math.pow(1 - x, 3);
export const FOV = 40;
export const camAt = (t: number) => {
  const s = shotAt(t);
  const raw = Math.min(1, Math.max(0, (t - s.a) / (s.b - s.a)));
  // the peek shot holds close while the beams flow in, then pulls back as the colour spreads
  const x = s.name === 'peek' ? easeIO(lin(t, T_PEEK + 0.9, s.b)) : s.name === 'photo' ? easeOut(raw) : easeIO(raw);
  const p = s.from[0].map((v, k) => lerp(v, s.to[0][k], x)) as V3;
  const l = s.from[1].map((v, k) => lerp(v, s.to[1][k], x)) as V3;
  return {pos: new THREE.Vector3(...p), look: new THREE.Vector3(...l), shot: s};
};

const PC = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.1, 2000);
export const project = (t: number, p: THREE.Vector3) => {
  const c = camAt(t);
  PC.position.copy(c.pos); PC.lookAt(c.look); PC.updateMatrixWorld(); PC.updateProjectionMatrix();
  const v = p.clone().project(PC);
  return {x: (v.x + 1) * 540, y: (1 - v.y) * 960};
};

// ---- the story's state ----
const rnd01 = (i: number, j: number, k = 0) => {
  const s = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453;
  return s - Math.floor(s);
};
// hook: full colour -> grey on "colorblind" -> colours sparkle back on "guesses"
export const hookColour = (t: number, i: number, j: number) => {
  if (t >= L[1] - 0.1) return 0;
  const drain = ramp(t, T_BLIND - 0.1 + j * 0.008, T_BLIND + 0.25 + j * 0.008);
  const back = ramp(t, T_GUESS1 + rnd01(i, j) * 0.9, T_GUESS1 + rnd01(i, j) * 0.9 + 0.15);
  return Math.max(1 - drain, back);
};
// l02-l03: the wells fill with white light (how much light), from the photons
export const fillWhite = (t: number, i: number, j: number) => {
  if (t < L[2] - 0.1) return 0;
  if (t >= L[3] - 0.1) return 0.35;     // dim while the filters land
  return ramp(t, L[2] + 0.1 + rnd01(i, j, 1) * 1.6, L[2] + 0.5 + rnd01(i, j, 1) * 1.6);
};
// l04: filter tiles drop in a wave across the grid, centred on P
export const tileDrop = (t: number, i: number, j: number) => {
  if (t < L[3] - 0.1) return 0;
  const d = Math.hypot(i - PI_, j - PJ);
  const a = L[3] + 0.3 + d * 0.035;
  return ramp(t, a, a + 0.45);
};
// l05+: each well glows in its filter's colour, by how much of that colour arrives
export const filtered = (t: number, i: number, j: number) => {
  if (t < L[4] - 0.1) return 0;
  return ramp(t, L[4] + 0.2 + rnd01(i, j, 2) * 1.8, L[4] + 0.6 + rnd01(i, j, 2) * 1.8);
};
// l06: green lifts
export const greenLift = (t: number) => (t >= L[5] - 0.1 && t < L[6] - 0.1 ? ramp(t, T_HALF, T_HALF + 0.5) : 0);
// l07-l08: focus on P (others dim)
export const focus = (t: number) => (t >= L[6] - 0.1 && t < L[8] - 0.1 ? 1 - ramp(t, T_PEEK + 1.3, T_PEEK + 2.0) : 0);
// l08: neighbour beams flow into P, then P fills, then the guess spreads outward
export const beams = (t: number) => (t >= L[7] - 0.1 ? lin(t, T_PEEK - 0.1, T_PEEK + 0.8) : 0);
export const pFull = (t: number) => (t >= L[7] - 0.1 ? ramp(t, T_PEEK + 0.6, T_PEEK + 1.0) : 0);
export const spread = (t: number, i: number, j: number) => {
  if (t < L[7] - 0.1) return 0;
  const d = Math.hypot(i - PI_, j - PJ);
  const a = T_PEEK + 1.1 + d * 0.028;
  return ramp(t, a, a + 0.35);
};
// l10: the gold guess shimmer over the photo
// l09: a bright ripple runs down the photo as 12 million becomes 36 million (three numbers per pixel)
export const ripple = (t: number, j: number) => {
  if (t < L[8] - 0.1 || t >= L[9] - 0.1) return 0;
  const x = (t - (T_THIRTY6 - 0.3)) * 70 - j;      // the band's row offset
  return Math.exp(-(x * x) / 30);
};
// l10: a gold sweep marks two of every three numbers as guessed; it leaves the photo faintly gold behind it
export const goldSweep = (t: number, i: number, j: number) => {
  if (t < L[9] - 0.1) return 0;
  const x = (t - (L[9] + 0.1)) * 60 - (j + i * 0.5);
  return Math.exp(-(x * x) / 40) + 0.35 * (x > 0 ? 1 : 0);
};
export const guessShimmer = (t: number) => (t >= L[9] - 0.1 ? ramp(t, L[9] + 0.1, L[9] + 0.6) * (1 - 0.6 * ramp(t, VO_END - 0.2, VO_END + 0.8)) : 0);

// photons: sparks falling into the wells near the camera's view (l03 and l05)
export type Photon = {i: number; j: number; col: 0 | 1 | 2; t0: number};
const mkPhotons = (a: number, b: number, ci: number, cj: number, n: number, seed: number) => {
  const out: Photon[] = [];
  for (let k = 0; k < n; k++) {
    const i = ci + Math.floor((rnd01(k, seed, 3) - 0.5) * 14), j = cj + Math.floor((rnd01(k, seed, 4) - 0.5) * 14);
    out.push({i, j, col: Math.floor(rnd01(k, seed, 5) * 3) as 0 | 1 | 2, t0: a + rnd01(k, seed, 6) * (b - a)});
  }
  return out;
};
export const PHOTONS_A = mkPhotons(L[2] - 0.3, L[3] - 0.6, 18, 42, 140, 1);
export const PHOTONS_B = mkPhotons(L[4] - 0.3, L[5] - 0.5, 21, 46, 150, 2);
export const FALL = 0.55;   // seconds from y = 9 to the surface
