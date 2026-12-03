// Every time in the film comes from the voiceover's line starts (vo/line_starts.json, copied to src/), so a new VO
// re-times picture and sound together. World units: centimetres. The card hovers over the reader's tap point P0.
import * as THREE from 'three';
import {VO_END} from './lib';
import starts from './line_starts.json';

export const L = starts as number[];                 // l01..l11 start times (index 0 = l01)
export const DUR_S = VO_END + 1.6;
export const lineEnd = (i: number) => (i + 1 < L.length ? L[i + 1] : VO_END);
export const AMBER = '#FFB347', GOLD = '#FFD27A', CORAL = '#FF6A4A', ICE = '#9FD4FF';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
const lerp = (a: number, b: number, x: number) => a + (b - a) * x;

// Shots: hard cuts land 0.1 s before a line's first word. `lines` = which lines the shot covers.
export type Shot = {name: string; a: number; b: number; from: [number[], number[]]; to: [number[], number[]]};
const SH: {name: string; first: number; from: [number[], number[]]; to: [number[], number[]]}[] = [
  {name: 'hook', first: 0, from: [[-6, 15, 31], [0, 9.6, -1.5]], to: [[5, 14, 29], [0, 9.4, -1.5]]},
  {name: 'reader', first: 1, from: [[10, 34, 36], [0, 4.5, 0]], to: [[5, 28, 31], [0, 4, -0.5]]},
  {name: 'field', first: 2, from: [[-19, 5.5, 13], [0, 4.8, -1.5]], to: [[-14, 6.5, 18], [0, 5.0, -1.5]]},
  {name: 'coil', first: 3, from: [[3, 26, 13], [0, 3.6, -1.2]], to: [[-6, 19, 12], [0, 3.6, -1.5]]},
  {name: 'chip', first: 5, from: [[-6.5, 14.5, 12], [-1.6, 3.6, -1.3]], to: [[-4.5, 14, 12.5], [-1.6, 3.6, -1.3]]},
  {name: 'range', first: 6, from: [[-28, 9, 16], [0, 6.2, -1.5]], to: [[-26, 9, 20], [0, 6.0, -1.5]]},
  {name: 'code', first: 8, from: [[13, 9, 16], [-0.8, 3.4, -1.5]], to: [[7, 10, 19], [-0.6, 3.4, -1.5]]},
  {name: 'end', first: 10, from: [[9, 17, 22], [0, 3.5, -1.5]], to: [[15, 24, 34], [0, 4.5, -1.5]]},
];
export const SHOTS: Shot[] = SH.map((s, i) => ({
  name: s.name, from: s.from, to: s.to,
  a: s.first === 0 ? 0 : L[s.first] - 0.1,
  b: i + 1 < SH.length ? L[SH[i + 1].first] - 0.1 : DUR_S + 1,
}));
export const shotAt = (t: number) => SHOTS.find((s) => t >= s.a && t < s.b) ?? SHOTS[SHOTS.length - 1];

const easeIO = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
export const FOV = 32;
export const camAt = (t: number) => {
  const s = shotAt(t);
  const x = easeIO(Math.min(1, Math.max(0, (t - s.a) / (s.b - s.a))));
  const p = s.from[0].map((v, k) => lerp(v, s.to[0][k], x));
  const l = s.from[1].map((v, k) => lerp(v, s.to[1][k], x));
  return {pos: new THREE.Vector3(...p), look: new THREE.Vector3(...l), shot: s};
};

// project a world point to 1080x1920 screen pixels with the film camera at time t
const PC = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.1, 2000);
export const project = (t: number, p: THREE.Vector3) => {
  const c = camAt(t);
  PC.position.copy(c.pos); PC.lookAt(c.look); PC.updateMatrixWorld(); PC.updateProjectionMatrix();
  const v = p.clone().project(PC);
  return {x: (v.x + 1) * 540, y: (1 - v.y) * 960};
};

// ---- the world ----
export const P0 = new THREE.Vector3(0, 2.25, -1.5);  // tap point on the reader's glass
export const RANGE = 4;                                // cm: the chip works below this height
export const CHIP_LOCAL = new THREE.Vector3(-2.45, 0, 0.35); // chip on the card (card frame: x long side, z short side)

// card height above the glass (cm) and its tilt (0 = flat over the reader, 1 = facing the camera)
export const cardH = (t: number) => {
  if (t < L[1] - 0.1) return 10.3;
  if (t < L[2] - 0.1) return lerp(7.5, 1.6, ramp(t, L[1] - 0.1, L[2] - 0.3));
  if (t < L[6]) return 1.6;
  if (t < L[7] - 0.1) return lerp(1.6, 7.2, ramp(t, L[6] + 0.2, L[6] + (L[7] - L[6]) * 0.75));
  if (t < L[8]) return lerp(7.2, 1.3, ramp(t, L[7] - 0.1, L[7] + 0.9));
  return 1.3;
};
export const cardTilt = (t: number) => (t < L[1] - 0.1 ? 1 : 0);   // switches on the cut: a tilt mid-shot caught the key light as a blank white slab
export const cardSpin = (t: number) => (t < L[1] - 0.1 ? -0.45 + t * 0.22 : 0);
export const cardPos = (t: number) => P0.clone().add(new THREE.Vector3(0, cardH(t), 0));
export const chipPos = (t: number) => cardPos(t).add(CHIP_LOCAL.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), cardSpin(t)));

export const gate = (t: number) => 1 - ramp(cardH(t), RANGE - 0.35, RANGE);   // in range?
export const fieldOn = (t: number) => ramp(t, L[2] - 0.1, L[2] + 0.5);
export const readerGlow = (t: number) => ramp(t, L[1] + 0.2, L[1] + 0.9);
export const xray = (t: number) => ramp(t, L[3] + 0.1, L[3] + 0.8) * (t >= L[8] - 0.1 ? 0.6 : 1);   // the code shot: card half solid again
export const current = (t: number) => ramp(t, L[4] + 0.35, L[4] + 1.1) * gate(t);
export const chipOn = (t: number) => ramp(t, L[5] + 0.15, L[5] + 0.5) * gate(t);
export const rangeShow = (t: number) => ramp(t, L[6] + 0.1, L[6] + 0.5) * (1 - ramp(t, L[8] - 0.4, L[8] - 0.1));

// the code: streams from chip to glass during l09, the copy is rejected and a new code streams during l10
export const CODE1 = '7F3A 92C1', CODE2 = 'B04E 61D8';
export const codeGo = (t: number) => ramp(t, L[8] + 1.4, L[8] + 2.6);
export const copyGo = (t: number) => ramp(t, L[9] + 0.9, L[9] + 1.7);
export const rejectAt = () => L[9] + 1.7;
export const code2Go = (t: number) => ramp(t, L[9] + 2.6, L[9] + 3.6);
export const screenState = (t: number): 'idle' | 'ok' | 'no' | 'ok2' =>
  t < L[8] + 2.6 ? 'idle' : t < rejectAt() ? 'ok' : t < L[9] + 3.6 ? 'no' : 'ok2';
