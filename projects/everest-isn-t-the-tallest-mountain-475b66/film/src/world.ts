// Where everything is. Three sets in one world:
//  CUTAWAY at the origin: sea level is y = 0; Everest stands on land at the left, Mauna Kea rises from the sea floor
//  at the right inside a glass tank of water. Vertical scale: 1 unit = 5,000 m (so the bars compare true heights).
//  GLOBE at G (squashes at the equator on "bulges"), PODIUM at X2 (three plinths).
import * as THREE from 'three';
import {T, ramp} from './timeline';

export const K = 1 / 5000;                     // units per metre (vertical)
export const EV_H = 8849 * K;                  // 1.77
export const MK_ABOVE = 4207 * K, MK_BELOW = 6000 * K, MK_H = 10200 * K;   // 0.84, 1.2, 2.04
export const FLOOR = -MK_BELOW;                // sea floor
export const EV = new THREE.Vector3(-0.95, 0, 0.0), MK = new THREE.Vector3(0.85, FLOOR, 0.0);
export const EV_R = 0.62, MK_R = 1.05;
export const TANK = {x0: -1.75, x1: 2.05, z0: -1.0, z1: 0.95};

export const G = new THREE.Vector3(30, 1.6, 0), G_R = 1;
export const X2 = new THREE.Vector3(-30, 0, 0);

// globe: Africa in front so Everest (east) sits on the right limb and Chimborazo (west) on the left limb
export const CENTER_LON = 11;   // Chimborazo exactly on the left limb at "pokes out"
export const EVEREST = {lat: 27.99, lon: 86.93}, CHIMBORAZO = {lat: -1.47, lon: -78.82};
// point on a unit sphere for three's SphereGeometry UVs (lon 0 at +x, east toward -z)
export const ll = (lat: number, lon: number, r = 1) => {
  const a = THREE.MathUtils.degToRad(lat), o = THREE.MathUtils.degToRad(lon);
  return new THREE.Vector3(Math.cos(a) * Math.cos(o) * r, Math.sin(a) * r, -Math.cos(a) * Math.sin(o) * r);
};
const frontYaw = (lon: number) => { const v = ll(0, lon); return -Math.atan2(v.x, v.z); };
export const globeYaw = (t: number) => frontYaw(CENTER_LON) + THREE.MathUtils.degToRad(0.8) * (t - T.pokes);
// the bulge, exaggerated: equator out, poles in
export const bulge = (t: number) => ramp(t, T.bulges - 0.1, T.bulges + 0.9);
export const globeScale = (t: number) => { const b = bulge(t); return new THREE.Vector3(1 + 0.25 * b, 1 - 0.25 * b, 1 + 0.25 * b); };
// mountain spikes on the globe (exaggerated): Everest taller than Chimborazo above the surface
export const SPIKE_EV = 0.03, SPIKE_CH = 0.02;
// a world-space point on the globe's surface at (lat, lon) lifted by h along the radius, given the time's yaw and scale
export const onGlobe = (t: number, lat: number, lon: number, h = 0) => {
  const p = ll(lat, lon);
  const yawQ = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), globeYaw(t));
  const s = globeScale(t);
  const surf = p.clone().applyQuaternion(yawQ).multiply(s).multiplyScalar(G_R);
  const dir = surf.clone().normalize();
  return surf.add(dir.multiplyScalar(h)).add(G);
};
