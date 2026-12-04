// The set in metres, and where the moving parts are at time t (shared by the 3D scene and the HTML labels).
import * as THREE from 'three';
import {T, ramp} from './timeline';
export const CAR = {w: 1.4, h: 2.3, d: 1.4, x: -0.4};
export const SH = {x: 0.2, y: 14.0, r: 0.6};            // drive wheel (sheave); cables leave it at x = SH.x -/+ r
export const CW = {x: 0.8, w: 0.56, d: 0.36, h: 2.2};   // counterweight frame
export const FLOORS = [0, 3.5, 7, 10.5];
export const TOPY = 13.35;                               // machine bed
export const HITCH = 0.35;                               // cable hitch above the car roof
export const LEN = 15.1;                                 // car top + counterweight top (the cables' length)
export const NPL = 15, PLH = 0.12, PLG = 0.012;          // plates: 10 = the car, 5 = half a full load
export const SEE = new THREE.Vector3(40, 0, 0);          // the seesaw's world (far off, behind the fog)
export const CUT1 = () => T.balance - 0.1, CUT2 = () => T.six - 0.1;
// bottom of the car: rises from the ground floor in the first act; back at the ground floor for the six people,
// rises when the motor works, slower once the counterweight is gone
export const carY = (t: number) => {
  if (t < CUT2()) { const s = t - 0.3; return s <= 0 ? 0 : s < 1 ? 0.21 * s * s : 0.42 * (s - 0.5); }
  const a = T.motor - 0.1, s = Math.max(0, t - a);
  const up = s < 1 ? 0.2 * s * s : 0.2 + 0.4 * (s - 1);
  const slow = Math.max(0, t - T.without - 0.4);
  return up - 0.25 * Math.min(slow, 1.6) * ramp(t, T.without + 0.4, T.without + 1.4);
};
export const cwY = (t: number) => LEN - (carY(t) + CAR.h + HITCH) - CW.h + HITCH;
export const carTop = (t: number) => carY(t) + CAR.h + HITCH;
// people: six, 75 kg each, step in one by one from the front
export const PEOPLE = [[-0.4, -0.35], [0.05, -0.4], [0.42, -0.3], [-0.3, 0.22], [0.15, 0.25], [0.45, 0.3]];
export const personIn = (t: number, i: number) => t < CUT2() ? 0 : ramp(t, T.six + 0.35 + i * 0.22, T.six + 0.75 + i * 0.22);
// seesaw: tilted down on the car's end until the counterweight lands, then rocks to nearly level
export const DROP = () => T.friend + 0.15;
export const seeAngle = (t: number) => {
  const A = 0.35;
  if (t < DROP() + 0.25) return A;
  const s = t - DROP() - 0.25;
  return -0.07 + (A + 0.07) * Math.exp(-1.6 * s) * Math.cos(4.2 * s);
};
export const cwDrop = (t: number) => { const s = t - DROP(); return s < 0 ? 4 : Math.max(0, 4 - 30 * s * s); };
export const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
