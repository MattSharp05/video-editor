// Where everything is, as pure functions of time. Three sets in one world:
//  STAGE at the origin (the hero toilet), GLOBE at G (Earth, mini toilets at Seattle and Sydney, storms, the day ring),
//  PAIR at X2 (two identical toilets, SEATTLE and SYDNEY).
import * as THREE from 'three';
import {T, ramp} from './timeline';

export const G = new THREE.Vector3(30, 1.6, 0), G_R = 1;
export const X2 = new THREE.Vector3(-30, 0, 0), PAIR_DX = 0.36;
export const TILT = -0.18;                                 // a little lean for a less flat globe
// Pacific in front: Seattle (47.6N, 122.3W) right of centre, Sydney (33.9S, 151.2E) left of it
export const CENTER_LON = -168;
export const SEATTLE = {lat: 47.6, lon: -122.3}, SYDNEY = {lat: -33.9, lon: 151.2};
// where the two mini toilets stand on the globe (north Pacific, near Australia): kept toward the front so they read
export const MINI_N = {lat: 38, lon: -148}, MINI_S = {lat: -32, lon: 172};
// point on a unit sphere for three's SphereGeometry UVs (lon 0 at +x, east toward -z)
export const ll = (lat: number, lon: number, r = 1) => {
  const a = THREE.MathUtils.degToRad(lat), o = THREE.MathUtils.degToRad(lon);
  return new THREE.Vector3(Math.cos(a) * Math.cos(o) * r, Math.sin(a) * r, -Math.cos(a) * Math.sin(o) * r);
};
const frontYaw = (lon: number) => { const v = ll(0, lon); return -Math.atan2(v.x, v.z); };
// Earth turns west to east (CCW seen from the north): 4 deg/s (visibly turning), the Pacific in front on "other way"
export const globeYaw = (t: number) => frontYaw(CENTER_LON) + THREE.MathUtils.degToRad(4) * (t - T.other);
// the hero's water: counterclockwise from above, quickening a little when the jets fire
export const heroSpin = (t: number) => 2.4 * t + 1.6 * ramp(t, T.shoot, T.angle + 0.6) * (t - T.shoot);
// the pair: both counterclockwise, same speed
export const pairSpin = (t: number) => 2.4 * t;
// mini toilets on the globe: the myth says north one way, south the other
export const miniSpin = (t: number, south: boolean) => (south ? -1 : 1) * 2.6 * t;
