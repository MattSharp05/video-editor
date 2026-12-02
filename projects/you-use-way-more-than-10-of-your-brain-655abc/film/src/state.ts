// What the brain is doing at time t: one table of shader levels, read by the scene (and by the sound script's twin).
import * as THREE from 'three';
import {T, ramp} from './timeline';
// Regions in brain space (front +x, up +y, patient's left -z). Centre, radii.
export const REG = {
  motor: {c: new THREE.Vector3(0.02, 0.5, -0.2), r: new THREE.Vector3(0.2, 0.42, 0.75)},   // motor strip, ear to ear over the top
  broca: {c: new THREE.Vector3(0.55, -0.02, -0.62), r: new THREE.Vector3(0.24, 0.22, 0.3)}, // left inferior frontal
  vision: {c: new THREE.Vector3(-0.92, 0.12, 0), r: new THREE.Vector3(0.28, 0.38, 0.75)},   // occipital pole
};
// injury spots, one per function lost
export const DMG = [
  {c: new THREE.Vector3(0.02, 0.62, -0.42), at: T.move, label: 'MOVE'},
  {c: new THREE.Vector3(-0.9, 0.2, -0.3), at: T.see, label: 'SEE'},
  {c: new THREE.Vector3(0.56, 0.0, -0.66), at: T.talk2, label: 'TALK'},
];
export const stateAt = (t: number) => {
  const on = (a: number, d = 0.35) => ramp(t, a, a + d);
  const off = (a: number, d = 0.4) => 1 - ramp(t, a, a + d);
  // hook: only the front 10% glows, then the whole brain floods on "not even close"
  const sliver = Math.max(on(0, 0.4) * off(T.scan, 0.6), on(T.ifNot + 0.3, 0.5) * off(T.lots, 0.4));
  const flood = on(T.tenEnd, 0.6) * off(T.myth - 0.15, 0.35);
  // myth: the other 90% greys out
  const grey = on(T.myth + 0.2, 0.6) * off(T.scan + 0.3, 0.8) + on(T.ifNot + 0.3, 0.5) * off(T.lots, 0.4);
  const scanY = 1.1 - 2.2 * ramp(t, T.scan + 0.1, T.walk - 0.1);
  const scanL = on(T.scan, 0.2) * off(T.walk + 0.3, 0.6);
  const ring = on(T.scan, 0.2) * off(T.walk - 0.15, 0.25);
  const reg = [on(T.walk - 0.05, 0.3), on(T.talk - 0.05, 0.3), on(T.read - 0.05, 0.3)].map((x) => x * off(T.sleep, 0.8) * 1);
  // more and more jobs: noise fill grows to almost everything
  const fill = 0.15 + 0.9 * ramp(t, T.jobs + 0.4, T.lights + 0.5);
  const fillL = on(T.jobs + 0.3, 0.4) * off(T.ifNot + 0.2, 0.5) * (1 - 0.45 * on(T.sleep, 0.8)) + on(T.lots, 0.5);
  const night = on(T.sleep - 0.1, 0.8) * off(T.ifNot, 0.8);
  const wave = (((t - T.sleep) / 1.3) % 1) * 2.6 - 1.3; // a slow wave front to back, repeating
  const waveL = night;
  const dmg = DMG.map((d) => on(d.at - 0.1, 0.25) * off(T.weight + 0.4, 0.6));
  const mythSpot = on(T.ifNot + 1.2, 0.3) * off(T.lots, 0.3); // a hit on the grey part: nothing happens
  const hunger = on(T.twenty, 1.0) * off(T.end, 0.5);
  const blaze = on(T.end, 1.2);
  const global = 1 + 0.2 * hunger + 0.35 * blaze;
  return {sliver, flood, grey, scanY, scanL, ring, reg, fill, fillL: Math.max(fillL, blaze, hunger), night, wave, waveL, dmg, mythSpot, global, hunger, blaze};
};
