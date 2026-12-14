// Shot helpers for the molasses pictures. The stage camera never changes (STAGE_CAM; the film only pushes 1.05 ->
// 1.10 or pans), so a shot is framed by moving the WORLD to the lens: `frame()` scales, yaws and pitches the set and
// places a chosen local point P at a screen spot (u, v: 0..1, v from the top) D units in front of the camera at the
// middle of its push. pitch > 0 = looking down on the set (a high wide), pitch < 0 = looking up (a low, heroic angle).
// Scale the street shots down (s ~0.3-0.45): the stage fog (14..70 units from the lens) then reads as light winter
// haze instead of grey soup, and the composition is unchanged.
//   const sh = frame({P: [0, 3, -20], D: 16, s: 0.4, pitch: -0.08});  <Shot {...sh}>...</Shot>
import React from 'react';
import * as THREE from 'three';
import {motion} from '../../brand/tokens';
import {STAGE_CAM, assertCameraClear} from '../../kit/move';
import type {V3} from './world';

const [S0, S1] = motion.push;
const MID = (S0 + S1) / 2;
const d0 = new THREE.Vector3(...STAGE_CAM.pos).sub(new THREE.Vector3(...STAGE_CAM.look));
/** the camera at the middle of its push, its view direction, right and up */
export const CAM_MID = new THREE.Vector3(...STAGE_CAM.look).add(d0.clone().divideScalar(MID));
const FWD = d0.clone().normalize().negate();
const RIGHT = new THREE.Vector3().crossVectors(FWD, new THREE.Vector3(0, 1, 0)).normalize();
const UP = new THREE.Vector3().crossVectors(RIGHT, FWD).normalize();
const TAN = Math.tan(((STAGE_CAM.fov * Math.PI) / 180) / 2);

export type ShotPose = {position: V3; rotation: V3; scale: number};
/** Place local point P at screen (u, v), D stage units from the lens; the set scaled by s, yawed, pitched. */
export const frame = ({P, D, u = 0.5, v = 0.58, s = 1, yaw = 0, pitch = 0, floor = 0.8}: {P: V3; D: number; u?: number; v?: number; s?: number; yaw?: number; pitch?: number; floor?: number}): ShotPose => {
  const target = CAM_MID.clone().addScaledVector(FWD, D)
    .addScaledVector(RIGHT, (u - 0.5) * 2 * D * TAN * (9 / 16))
    .addScaledVector(UP, (0.5 - v) * 2 * D * TAN);
  const e = new THREE.Euler(pitch, yaw, 0, 'XYZ');
  const rp = new THREE.Vector3(...P).multiplyScalar(s).applyEuler(e);
  const at = target.sub(rp);
  // never below the stage ground (the precedent's Math.max(0, ...)): a sunk set loses its floor and people's legs
  if (at.y < 0) at.y = 0;
  // the stage ground (y = 0) hides anything below it. A set pitched toward the lens has its ground cross y = 0 near
  // the camera: lift it until its ground, where the bottom edge of the frame meets it, sits `floor` above the stage
  // ground (the visible ground then only rises). Keep pitch <= ~0.2 rad: steeper sets climb out of frame when lifted.
  const n = new THREE.Vector3(0, 1, 0).applyEuler(e);
  const bottom = FWD.clone().applyAxisAngle(RIGHT, -((STAGE_CAM.fov * Math.PI) / 180) / 2);
  for (let i = 0; i < 4 && pitch > 0; i++) {
    const nb = n.dot(bottom); if (nb >= -1e-4) break;
    const lam = n.dot(at.clone().sub(CAM_MID)) / nb; if (lam < 0) break;
    const y = CAM_MID.y + lam * bottom.y; if (y >= floor) break;
    at.y += floor - y;
  }
  // pitch < 0 (looking up) sinks the far ground under the stage ground (a dark band mid-street): street-level shots
  // use pitch 0; get a heroic angle from a low P instead.
  return {position: [at.x, at.y, at.z], rotation: [pitch, yaw, 0], scale: s};
};
// A WIDE needs a tiny scale (s ~0.05): the stage camera sits 2.5 units up, so it can only look down on a set whose
// whole height is a few units; at s 0.05 a 160 m view is 8 units deep and the haze stays light.
/** Where a local point of a framed set lands in stage space (for clearance checks and guide marks). */
export const toStage = (sh: ShotPose, P: V3): V3 => {
  const v = new THREE.Vector3(...P).multiplyScalar(sh.scale).applyEuler(new THREE.Euler(...sh.rotation, 'XYZ')).add(new THREE.Vector3(...sh.position));
  return [v.x, v.y, v.z];
};
/** Blend two shot poses (a dolly or a follow inside one scene; the camera itself never moves). */
export const mixShot = (a: ShotPose, b: ShotPose, k: number): ShotPose => ({
  position: [0, 1, 2].map((i) => a.position[i] + (b.position[i] - a.position[i]) * k) as V3,
  rotation: [0, 1, 2].map((i) => a.rotation[i] + (b.rotation[i] - a.rotation[i]) * k) as V3,
  scale: a.scale + (b.scale - a.scale) * k,
});
export const Shot: React.FC<ShotPose & {children: React.ReactNode}> = ({position, rotation, scale, children}) => (
  <group position={position} rotation={rotation} scale={scale}>{children}</group>
);
/** The camera may not enter the subject (a sphere of local radius r around local P) at any point of the push. */
export const clearOf = (name: string, sh: ShotPose, P: V3, r: number) => assertCameraClear('push', STAGE_CAM, [{name, center: toStage(sh, P), radius: r * sh.scale}]);
