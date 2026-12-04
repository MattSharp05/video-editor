// The world as pure functions of time, shared by the 3D scene and the HTML overlays that pin labels to it.
import * as THREE from 'three';
import {T, ramp, shotAt} from './timeline';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const lerpV = (a: THREE.Vector3, b: THREE.Vector3, u: number) => a.clone().lerp(b, u);
const ease = (u: number) => u * u * (3 - 2 * u);
const eio = (u: number) => 0.5 * u + 0.5 * ease(u); // keeps moving through the ends of a shot

// --- trip (l02): Earth to Mars on a gold arc, tilted to climb the frame
export const EARTH = V(-1.2, -3.1, 0), MARS_TRIP = V(1.3, 2.3, 0), TRIP_CTRL = V(2.7, -1.5, 0);
export const tripAt = (u: number) => {
  const a = EARTH.clone().lerp(TRIP_CTRL, u), b = TRIP_CTRL.clone().lerp(MARS_TRIP, u); return a.lerp(b, u);
};
export const tripU = (t: number) => 0.04 + 0.92 * ramp(t, T.l02 + 0.2, T.months + 0.6);

// --- chase (l03-l05): the probe flies along -z; each puff steps its path sideways a little
export const SPEED = 1.1;
export const PUFFS = [T.l03 + 0.9, T.l03 + 1.9, T.l03 + 2.9, T.pounds - 0.2, T.pounds + 0.7];
const STEP = [0.07, -0.05, 0.08, 0.06, -0.06];
export const chaseX = (t: number) => PUFFS.reduce((s, p, i) => s + STEP[i] * ramp(t, p, p + 0.5), 0);
export const chasePos = (t: number) => V(chaseX(t), 0, -SPEED * (t - T.l03));

// --- twins (l07): a ghost (what navigation thought) and the real probe fire the same puff
export const TWIN_PUFF = T.bigger - 0.35;
export const twinRise = (t: number) => ({ghost: 0.13 * ramp(t, TWIN_PUFF, TWIN_PUFF + 1.2), real: 0.13 * 4.45 * ramp(t, TWIN_PUFF, TWIN_PUFF + 1.6)});
export const GHOST_X = -0.9, REAL_X = 0.85;

// --- drift (l08): planned (cyan) vs real (gold) paths toward Mars; each puff adds a sideways step
export const MARS_DRIFT = V(0, 3.0, 0), MARS_DRIFT_R = 1.1;
const DS = [0.18, 0.34, 0.5, 0.66, 0.82];
export const planX = (s: number) => 1.75 * s * s * s;
export const realX = (s: number) => planX(s) - DS.reduce((a, d) => a + 0.13 * Math.min(1, Math.max(0, (s - d) / 0.05)), 0);
export const driftY = (s: number) => -4.8 + 7.8 * s;
export const driftS = (t: number) => 0.02 + 0.98 * ramp(t, T.l08 + 0.05, T.l09 - 0.3);

// --- limb (l09): Mars' edge; 1 unit = 100 km of altitude
export const LIMB_R = 34;
export const planAlt = (x: number) => 2.26 + 0.075 * x * x;
export const realAlt = (x: number) => planAlt(x) - 1.69 * ease(Math.min(1, Math.max(0, (x + 3.6) / 3.6)));
export const limbY = (x: number, alt: number) => Math.sqrt(Math.max(0, (LIMB_R + alt) ** 2 - x * x)) - LIMB_R;
export const planFront = (t: number) => -3.8 + 7.6 * ramp(t, T.l09 + 0.1, T.dipped - 0.2);
export const realFront = (t: number) => -3.8 + 3.8 * ramp(t, T.dipped - 0.1, T.l10 - 0.4);

// --- the camera, per shot
export type Cam = {pos: THREE.Vector3; target: THREE.Vector3; fov: number};
export const camAt = (t: number): Cam => {
  const s = shotAt(t), u = eio(s.u);
  switch (s.name) {
    case 'probe': return {pos: lerpV(V(3.5, 1.2, 5.6), V(1.6, 1.4, 5.2), u), target: V(0.45, -0.15, 0), fov: 38};
    case 'trip': return {pos: lerpV(V(-0.6, 0.2, 14.5), V(0.5, 1.4, 13.2), u), target: V(0.05, 1.0, 0), fov: 38};
    case 'chase': case 'teams': {
      const p = chasePos(t), back = s.name === 'teams' ? 1 + 0.25 * u : 1;
      return {pos: p.clone().add(V(2.3 * back, 1.3 * back, 4.8 * back)), target: p.clone().add(V(0, -0.1, -1.6)), fov: 40};
    }
    case 'cube': return {pos: lerpV(V(-1.2, 0.8, 9.4), V(1.0, 0.4, 8.9), u), target: V(0, 0, 0), fov: 38};
    case 'twins': return {pos: lerpV(V(-0.1, -0.2, 7.4), V(0.35, 0.3, 7.7), u), target: V(0, 0.35, 0), fov: 38};
    case 'drift': {
      const s0 = driftS(t), f = V(realX(s0), driftY(s0), 0);
      const far = ease(Math.min(1, s.u * 1.15));
      return {pos: lerpV(f.clone().add(V(0.8, -1.8, 6.5)), V(0.4, 0.6, 18), far), target: lerpV(f, V(0.4, 1.5, 0), far), fov: 38};
    }
    case 'limb': return {pos: lerpV(V(-1.4, 1.9, 15.5), V(0.8, 1.4, 12.5), u), target: V(-0.2, 1.25, 0), fov: 38};
    case 'burn': return {pos: lerpV(V(3.3, 0.9, 5.4), V(2.7, 0.8, 4.8), u), target: V(-0.15, 0, 0), fov: 40};
    case 'cost': return {pos: lerpV(V(0, 2.2, 15), V(0, 1.9, 13.5), u), target: V(0, 1.0, 0), fov: 38};
  }
};
const cam = new THREE.PerspectiveCamera(38, 1080 / 1920, 0.01, 2000);
export const project = (t: number, p: THREE.Vector3) => {
  const c = camAt(t); cam.fov = c.fov; cam.position.copy(c.pos); cam.lookAt(c.target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
