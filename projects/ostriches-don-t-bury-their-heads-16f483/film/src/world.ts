// Where everything is, as pure functions of time (shared by the 3D scene, the overlays and the sound).
import * as THREE from 'three';
import {random} from 'remotion';
import {T, ramp} from './timeline';
import type {OPose} from './ostrich';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
export const NEST = V(0, 0, 0);
export const HOME = V(0, 0, -1.12);          // where the bird stands over the nest, facing +z

// ground shape around the nest: 0 mound (myth) .. 1 flat .. 2 bowl (nest)
export const groundK = (t: number) => ramp(t, T.where + 0.2, T.nest + 0.2) + ramp(t, T.dig + 0.2, T.eggs - 0.1);
export const NEST_R = 0.8, BOWL_D = 0.2, RIM_H = 0.15, MOUND_H = 0.62, MOUND_R = 1.0;
export const groundH = (r: number, k: number) => {
  const mound = MOUND_H * Math.pow(Math.max(0, 1 - (r / MOUND_R) ** 2), 1.2);
  const bowl = r < NEST_R ? -BOWL_D * (1 - (r / NEST_R) ** 2) + RIM_H * Math.pow(r / NEST_R, 6) : RIM_H * Math.exp(-(((r - NEST_R) / 0.28) ** 2));
  return k <= 1 ? mound * (1 - k) : bowl * (k - 1);
};
export const see = (t: number) => ramp(t, T.breathe + 0.1, T.breathe + 0.5) * (1 - ramp(t, T.breatheEnd + 0.3, T.where + 0.2));

// eggs in the bowl: appear one by one on "lay their eggs"
export const EGGS = Array.from({length: 7}, (_, i) => {
  const a = i === 0 ? 0 : ((i - 1) / 6) * Math.PI * 2 + 0.3, r = i === 0 ? 0 : 0.27;
  const x = Math.sin(a) * r, z = Math.cos(a) * r + 0.05;
  return {x, z, yaw: random(`ey${i}`) * Math.PI, d: i * 0.17};
});
export const eggIn = (t: number, i: number) => ramp(t, T.eggs + EGGS[i].d, T.eggs + EGGS[i].d + 0.25);
export const TURN_EGG = 2; // the egg the beak rolls
export const eggRoll = (t: number) => ramp(t, T.turns + 0.05, T.turns + 0.9) * Math.PI;
export const eggPos = (i: number) => { const e = EGGS[i]; const r = Math.hypot(e.x, e.z); return V(e.x, groundH(r, 2) + 0.085, e.z); };

// the run: speed ramps to 70 km/h (19.4 m/s) by "an hour"; distance integrated per frame
const VMAX = 70 / 3.6;
export const speedAt = (t: number) => VMAX * Math.pow(ramp(t, T.runs - 0.05, T.hour + 0.3), 0.8);
const DT = 1 / 120;
export const distAt = (t: number) => { let x = 0; for (let s = T.runs - 0.05; s < t; s += DT) x += speedAt(s) * DT; return x; };

export const birdAt = (t: number): OPose => {
  const look = 0.25 * Math.sin(t * 1.7) * (1 - ramp(t, T.but, T.but + 0.2));
  // head target: in the mound (l01-l02), in the bowl at the egg (l05-l06)
  const inMound = 1 - ramp(t, T.breatheEnd - 0.15, T.breatheEnd + 0.35);
  const inBowl = ramp(t, T.dips - 0.1, T.dips + 0.6) * (1 - ramp(t, T.but + 0.35, T.but + 0.6));
  const egg = eggPos(TURN_EGG);
  const work = ramp(t, T.dips + 0.5, T.dips + 1.0);  // the head works the eggs: nudges side to side, up and down
  const headAt = inMound > 0 ? V(0, 0.2, 0.05) : egg.clone().add(V(-0.12 * work * Math.sin((t - T.dips) * 2.6), 0.1 + 0.05 * work * Math.sin((t - T.dips) * 4.1), -0.12));
  const down = Math.max(inMound, inBowl);
  const dig = ramp(t, T.dig, T.dig + 0.3) * (1 - ramp(t, T.eggs - 0.3, T.eggs));
  // the run: turns to +x, then sprints along x
  const turn = ramp(t, T.runs - 0.35, T.runs + 0.1);
  const run = Math.min(1, speedAt(t) / 6);
  const pos = HOME.clone().add(V(distAt(t), 0, 0));
  return {pos, rot: (Math.PI / 2) * turn, down, headAt, run, ph: t < T.runs ? 0 : (distAt(t) / 2.4) * Math.PI * 2 + t * 4 * run, dig,
    look, pitch: 0.28 * down + 0.08 * dig + 0.05 * inBowl * work * Math.sin((t - T.dips) * 4.1)};
};

// the shadow of a predator sweeping over on "scared"
export const shadowAt = (t: number) => ({u: ramp(t, T.but + 0.15, T.but + 1.1), o: (t > T.but && t < T.runs + 0.3) ? 1 : 0});

// pebbles over the dark plain (they stream past during the run)
export const PEBBLES = Array.from({length: 2600}, (_, i) => ({x: -6 + 170 * random(`bx${i}`), z: -1.05 + (random(`bz${i}`) - 0.5) * 16, s: 0.02 + 0.06 * random(`bs${i}`) ** 2}))
  .filter((p) => Math.hypot(p.x, p.z) > 4.4);
