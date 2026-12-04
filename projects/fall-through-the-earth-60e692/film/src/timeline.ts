// Every time in the film comes from the voiceover's line starts (vo/line_starts.json, copied to src/), so a new VO
// re-times picture and sound together. World units: Earth radius R = 10, centre at the origin, the cut face is the
// plane z = 0 facing +z (the back half of the planet is the solid hemisphere z < 0).
import * as THREE from 'three';
import {VO_END, cue} from './lib';
import starts from './line_starts.json';

export const L = starts as number[];                 // l01..l11 start times (index 0 = l01)
export const DUR_S = VO_END + 1.6;
export const lineEnd = (i: number) => (i + 1 < L.length ? L[i + 1] - 0.3 : VO_END);
export const AMBER = '#FFB347', GOLD = '#FFD27A', ICE = '#9FD4FF', CORAL = '#FF6A4A';
export const R = 10;
export const TRIP_MIN = 42.2;                        // one way, uniform Earth: pi * sqrt(R/g) = 42.2 min
export const VMAX = 7.9;                             // km/s at the centre: sqrt(g R)
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
const lin = (t: number, a: number, b: number) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const lerp = (a: number, b: number, x: number) => a + (b - a) * x;

// beats from the words
export const T_PAUSE = cue('Pause');
export const T_JUMP = cue('jump', 1);

// Shots: hard cuts 0.1 s before a line's first word.
type V3 = [number, number, number];
export type Shot = {name: string; a: number; b: number; from: [V3, V3]; to: [V3, V3]};
const SH: {name: string; first: number; from: [V3, V3]; to: [V3, V3]}[] = [
  {name: 'hook', first: 0, from: [[30, 10, 42], [0, 1.2, 0]], to: [[22, 8, 40], [0, 1.2, 0]]},
  {name: 'noair', first: 1, from: [[6, 9.5, 17], [0, 6.2, 0]], to: [[3.5, 8, 15], [0, 5.2, 0]]},
  {name: 'jump', first: 2, from: [[4.2, 12.6, 10], [0, 9.4, 0]], to: [[3.2, 12.2, 9], [0, 9.4, 0]]},
  {name: 'fall', first: 3, from: [[9, 5, 46], [0, 2.5, 0]], to: [[7, -1, 41], [0, 0.5, 0]]},
  {name: 'centre', first: 4, from: [[5.5, 1.2, 15], [0, -0.4, 0]], to: [[4, 0.2, 13], [0, -0.6, 0]]},
  {name: 'slow', first: 5, from: [[-9, -2, 45], [0, -1.5, 0]], to: [[-7, -5, 41], [0, -2.5, 0]]},
  {name: 'answer', first: 6, from: [[-3, 1, 52], [0, 0.5, 0]], to: [[-1, 0.5, 49], [0, 0.5, 0]]},
  {name: 'chord', first: 7, from: [[-12, 9, 44], [0, 3.5, 0]], to: [[-8, 8, 40], [0, 3.5, 0]]},
  {name: 'race', first: 8, from: [[9, 3, 50], [0, 1.5, 0]], to: [[7, 2, 47], [0, 1.5, 0]]},
  {name: 'steep', first: 9, from: [[2, 8, 28], [0, 4.8, 0]], to: [[0, 7.5, 26], [0, 4.6, 0]]},
  {name: 'end', first: 10, from: [[8, 3, 50], [0, 0.5, 0]], to: [[22, 2, 54], [0, 0.2, 0]]},
];
export const SHOTS: Shot[] = SH.map((s, i) => ({
  name: s.name, from: s.from, to: s.to,
  a: s.first === 0 ? 0 : L[s.first] - 0.1,
  b: i + 1 < SH.length ? L[SH[i + 1].first] - 0.1 : DUR_S + 1,
}));
export const shotAt = (t: number) => SHOTS.find((s) => t >= s.a && t < s.b) ?? SHOTS[SHOTS.length - 1];

const easeIO = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
export const FOV = 40;
export const camAt = (t: number) => {
  const s = shotAt(t);
  const x = easeIO(Math.min(1, Math.max(0, (t - s.a) / (s.b - s.a))));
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

// ---- tunnels: chords of the cut face, given by the angles of their two ends (radians from +y, clockwise) ----
export type Tunnel = {a: THREE.Vector3; b: THREE.Vector3};
const onRim = (ang: number) => new THREE.Vector3(R * Math.sin(ang), R * Math.cos(ang), 0);
const deg = Math.PI / 180;
export const tunnel = (angA: number, angB: number): Tunnel => ({a: onRim(angA * deg), b: onRim(angB * deg)});
export const DEEP = tunnel(0, 180);                  // pole to pole through the centre
export const CHORD = tunnel(-38, 52);                // city to city: 90 degrees apart, a shallow tunnel
export const FAN = [tunnel(-70, 20), tunnel(25, 105), tunnel(130, 230), tunnel(200, 280), tunnel(150, 175 + 60), tunnel(-110, -10)];
// position along a tunnel at trip fraction tau (0 = start a, 1 = end b): simple harmonic motion about the midpoint
export const along = (tn: Tunnel, tau: number) => {
  const m = tn.a.clone().add(tn.b).multiplyScalar(0.5), h = tn.a.clone().sub(m);
  return m.add(h.multiplyScalar(Math.cos(Math.PI * tau)));
};
export const speedFrac = (tau: number) => Math.sin(Math.PI * Math.min(1, Math.max(0, tau)));   // of that tunnel's top speed

// ---- the story's clock ----
// drill: the deep tunnel bores down during the hook
export const drill = (t: number) => ramp(t, 0.35, L[1] - 0.4);
// air in the tube fades during l02
export const air = (t: number) => (t < L[1] ? 1 : 1 - ramp(t, L[1] + 1.4, L[1] + 2.6));
// the main trip fraction through the deep tunnel
export const tau = (t: number) => {
  if (t < L[3]) return 0;
  if (t < L[4]) return lerp(0, 0.46, lin(t, L[3], L[4]));          // falls, faster and faster (SHM is linear in tau)
  if (t < L[5]) return lerp(0.46, 0.54, lin(t, L[4], L[5]));       // slow-motion through the centre
  if (t < L[6] - 0.4) return lerp(0.54, 1, lin(t, L[5], L[6] - 0.4));
  if (t < L[8]) return 1;
  if (t < L[9] - 0.2) return lin(t, L[8] + 0.35, lineEnd(8) + 0.1);   // the race: both tunnels, same clock
  if (t < L[10] - 0.1) return 0.27;                                    // frozen for the comparison
  return 1;
};
// capsule before the jump: standing on the lip, tips in on "jump", hangs frozen during the pause
export const capsuleStart = (t: number) => {
  const tip = ramp(t, T_JUMP - 0.05, T_JUMP + 0.45);
  return {y: R + 0.75 - tip * 1.25, tilt: 0};
};
export const deepPos = (t: number) => {
  if (t < L[3]) return new THREE.Vector3(0, capsuleStart(t).y, 0.35);
  return along(DEEP, tau(t)).setZ(0.35);
};
// the guess: from "Pause" until l04
export const guess = (t: number) => ramp(t, T_PAUSE - 0.05, T_PAUSE + 0.3) * (1 - ramp(t, L[3] - 0.25, L[3] - 0.05));
// the chord appears during l08
export const chordDraw = (t: number) => ramp(t, L[7] + 1.0, L[7] + 2.4);
export const chordShow = (t: number) => (t < L[7] ? 0 : t < L[10] - 0.1 ? 1 : 0);
export const fanTau = (t: number) => lin(t, L[10] + 0.6, VO_END + 0.2);
export const fanDraw = (t: number) => ramp(t, L[10] - 0.1, L[10] + 0.6);
// the main capsule is hidden while the fan runs (one of the fan tunnels is not the deep one; it gets its own)
export const deepShow = (t: number) => (t < L[10] - 0.1 ? 1 : 1);
export const tripClock = (tt: number) => {
  const m = Math.min(TRIP_MIN, tt * TRIP_MIN); const mm = Math.floor(m), ss = Math.floor((m - mm) * 60);
  return `${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`;
};
