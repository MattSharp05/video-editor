// Where everything is, as pure functions of time. Three sets in one world:
//  CAVE at the origin (gold bars, the hero fruit bat, the colony, the fig),
//  VOID at MX (the small bat hunting a moth by echo), DUSK at DX (hills, sunset, the long trip).
import * as THREE from 'three';
import {random} from 'remotion';
import {T, ramp} from './timeline';
import {pose, BatPose} from './bat';

export const BAR_Y = 2.2;
export const HANG = new THREE.Vector3(0, BAR_Y - 0.47, 0);
export const FIG = new THREE.Vector3(0.75, 1.15, 0.45);
export const MX = new THREE.Vector3(40, 2.5, 0);
export const DX = new THREE.Vector3(-80, 0, 0);

// the colony: rows of bars receding into the dark, bats hanging under them (hero bar included, hero spot left empty)
export type Roost = {p: THREE.Vector3; d: number; s: number; yaw: number};
export const ROWS = Array.from({length: 11}, (_, r) => ({z: -r * 1.6, y: BAR_Y + r * 0.32, half: 1.6 + r * 0.9}));
export const COLONY: Roost[] = [];
ROWS.forEach((row, r) => {
  const n = Math.floor((2 * row.half) / 0.42);
  for (let i = 0; i <= n; i++) {
    const x = -row.half + i * (2 * row.half / n) + (random(`cx${r}-${i}`) - 0.5) * 0.12;
    if (r === 0 && Math.abs(x) < 0.4) continue;
    const s = 0.55 + 0.35 * random(`cs${r}-${i}`);
    COLONY.push({p: new THREE.Vector3(x, row.y - 0.47 * s, row.z + (random(`cz${r}-${i}`) - 0.5) * 0.1), d: Math.hypot(x, row.z), s, yaw: Math.PI + (random(`cy${r}-${i}`) - 0.5) * 0.6});
  }
});
// colony eyes light in a ripple outward from the hero
export const colonyEye = (t: number, d: number) => ramp(t, T.canSee - 0.25 + d * 0.035, T.canSee + 0.05 + d * 0.035);

const bez = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, u: number) =>
  a.clone().multiplyScalar((1 - u) ** 2).add(b.clone().multiplyScalar(2 * u * (1 - u))).add(c.clone().multiplyScalar(u * u));

// the hero fruit bat: hangs (l01-l05), lets go and flies to the fig, hangs again at the end (l08)
export const fruitAt = (t: number): BatPose => {
  const open = ramp(t, T.see - 0.05, T.see + 0.15);
  const look = ramp(t, T.find + 0.2, T.find + 0.9);
  const hang = pose({pos: HANG.clone(), pitch: Math.PI / 2, yaw: Math.PI, fold: 1, eyes: open, glow: 0.35 * open + 0.4 * ramp(t, T.canSee - 0.2, T.canSee + 0.3),
    headPitch: -1.4, headYaw: -0.55 * look});
  // a slow sway while hanging
  hang.roll = 0.04 * Math.sin(t * 1.3);
  hang.pos.x += 0.015 * Math.sin(t * 1.3);
  if (t >= T.end) {
    const e = pose({pos: HANG.clone(), pitch: Math.PI / 2, yaw: Math.PI, fold: 1, eyes: 1, glow: 0.6 + 0.3 * ramp(t, T.not, T.not + 0.4), headPitch: -1.4,
      headYaw: 0.12 * Math.sin((t - T.end) * 1.4) * (1 - ramp(t, T.not, T.not + 0.3)), roll: 0.03 * Math.sin(t * 1.3)});
    // a blink just before "Not even close"
    const bl = Math.max(0, 1 - Math.abs(t - (T.not - 0.25)) / 0.08);
    e.eyes = 1 - bl;
    return e;
  }
  const go = T.smell + 0.15;
  if (t < go) return hang;
  const u = Math.min(1, (t - go) / 1.4), k = ramp(t, go, go + 0.5);
  const p = bez(HANG, new THREE.Vector3(0.1, 1.0, 0.35), FIG.clone().add(new THREE.Vector3(-0.32, 0.03, -0.05)), u * (2 - u) * 0.95);
  return pose({pos: p, pitch: Math.PI / 2 * (1 - k) - 0.15 * k, yaw: Math.PI + (1.2 - Math.PI) * k, fold: 1 - k,
    ph: (t - go) * 2 * Math.PI * 3.2, amp: k, eyes: 1, glow: 0.6, headPitch: -1.4 * (1 - k), headYaw: -0.55 * (1 - k), roll: -0.25 * k});
};

// the small bat in the void: flies with the camera; the moth flutters ahead; rings go out and come back
export const MOTH0 = new THREE.Vector3(1.35, 0.25, -0.1);
export const lunge = (t: number) => ramp(t, T.echo + 0.75, T.echo + 1.25);
export const mothAt = (t: number) => MX.clone().add(MOTH0).add(new THREE.Vector3(0.12 * Math.sin(t * 5.1), 0.1 * Math.sin(t * 3.7 + 1), 0.08 * Math.sin(t * 4.3)));
export const microAt = (t: number): BatPose => {
  const L = lunge(t), m = mothAt(t);
  const base = MX.clone().add(new THREE.Vector3(0.1 * Math.sin(t * 1.7), 0.06 * Math.sin(t * 2.3), 0));
  const p = base.lerp(m.clone().add(new THREE.Vector3(-0.32, 0, 0)), L);
  return pose({pos: p, yaw: Math.PI / 2 - 0.1, pitch: -0.05 + 0.08 * Math.sin(t * 2.3), fold: 0, ph: t * 2 * Math.PI * 4.2, amp: 1, eyes: 1, glow: 0.15,
    ears: ramp(t, T.echo - 0.1, T.echo + 0.3) * (1 - ramp(t, T.but - 0.3, T.but)), headPitch: 0.1});
};
export const PULSES = (() => { const out: number[] = []; for (let i = 0; i < 3; i++) out.push(T.shout + 0.05 + i * 0.32); return out; })();
export const MOUTH = new THREE.Vector3(0.42, 0.0, 0); // relative to the bat, facing +x

// dusk: the bat flies away from the camera over the hills
export const DUSK_V = 2.6;
export const duskAt = (t: number): BatPose => {
  const u = t - T.but, away = ramp(t, T.way - 0.6, T.way + 0.9);
  const p = DX.clone().add(new THREE.Vector3(0.1 * Math.sin(u * 1.3), 2.6 + 0.05 * Math.sin(u * 2.1) + 1.2 * away * away, 6 - DUSK_V * u - 3.0 * away));
  return pose({pos: p, yaw: Math.PI, pitch: -0.08, roll: 0.08 * Math.sin(u * 1.3), fold: 0, ph: u * 2 * Math.PI * 3.4, amp: 0.9, eyes: 1,
    glow: 0.3 + 0.7 * ramp(t, T.eyes - 0.2, T.eyes + 0.3), headYaw: 0.5 * ramp(t, T.eyes - 0.3, T.eyes + 0.2) * (1 - ramp(t, T.way - 0.4, T.way + 0.2))});
};

// a point given in the bat's head frame, in world space (matches makeBat: head at (0,0.03,0.3), rotation (-headPitch, headYaw, 0))
export const headPoint = (p: BatPose, local: THREE.Vector3) =>
  local.clone().applyEuler(new THREE.Euler(-p.headPitch, p.headYaw, 0)).add(new THREE.Vector3(0, 0.03, 0.3))
    .applyEuler(new THREE.Euler(p.pitch, p.yaw, p.roll, 'YXZ')).add(p.pos);
export const EYE_L = new THREE.Vector3(-0.062, 0.04, 0.2), NOSE_L = new THREE.Vector3(0, -0.01, 0.31);
