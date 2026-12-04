// The set in metres, and where the moving props are at time t (shared by the 3D scene and the HTML labels).
import * as THREE from 'three';
import {T, ramp} from './timeline';
export const HW = 0.18, HD = 0.2, HH = 0.055;   // portable hob half width, half depth, housing height
export const GT = HH + 0.006;                    // top of the glass
export const CY = HH - 0.012;                    // coil plane
export const R0 = 0.022, R1 = 0.1, TURNS = 13;   // coil spiral
export const PR = 0.105, PH = 0.085;             // pot radius, height
export const ICE = new THREE.Vector3(0.13, GT + 0.0175, 0.15);
export const BACK = new THREE.Vector3(0, 0, -0.45);
const lerpV = (a: THREE.Vector3, b: THREE.Vector3, k: number) => a.clone().lerp(b, k);
const ON = new THREE.Vector3(0, GT, 0);
// iron pot: on the hob in the hook, lifted away for the coil, set down on "Put", moved to the back on "Swap"
export const ironAt = (t: number) => {
  if (t < T.put) { const k = ramp(t, T.under - 0.1, T.under + 0.7); return ON.clone().add(new THREE.Vector3(0, 0.55 * k, -0.1 * k)); }
  if (t < T.swap) { const k = ramp(t, T.put - 0.1, T.put + 0.7); return ON.clone().add(new THREE.Vector3(0, 0.4 * (1 - k), 0)); }
  const k = ramp(t, T.swap - 0.1, T.swap + 1.1), p = lerpV(ON, BACK, k); p.y += Math.sin(Math.PI * k) * 0.14; return p;
};
export const aluAt = (t: number) => { const k = ramp(t, T.swap + 0.3, T.swap + 1.3); return ON.clone().add(new THREE.Vector3(0, 0.45 * (1 - k), 0)); };
// magnets: tips touch the point returned; m1 sticks to the iron pot, m2 slides off the aluminium one and falls
export const mag1At = (t: number) => { const k = ramp(t, T.test + 0.2, T.sticks + 0.15); const k2 = Math.pow(Math.min(1, Math.max(0, (t - T.test - 0.2) / (T.sticks + 0.15 - T.test - 0.2))), 2.2);
  void k; return new THREE.Vector3(BACK.x + PR + 0.002 + 0.35 * (1 - k2), BACK.y + 0.05, BACK.z); };
export const mag2At = (t: number) => {
  const k = Math.pow(Math.min(1, Math.max(0, (t - T.test - 0.2) / (T.sticks + 0.15 - T.test - 0.2))), 2.2);
  const p = new THREE.Vector3(PR + 0.002 + 0.35 * (1 - k), GT + 0.05, 0);
  const f = Math.max(0, t - (T.sticks + 0.35));   // falls once it touches
  p.y = Math.max(GT + 0.012, p.y - 4.9 * f * f); p.x += 0.012 * Math.min(1, f * 3);
  return {p, rot: -Math.min(1, f * 3) * Math.PI / 3};
};
export const mag2Landed = (t: number) => t > T.sticks + 0.35 + Math.sqrt(0.038 / 4.9);
