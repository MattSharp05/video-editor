// Cameras, all pure functions of t. Views: 'main' (shots a and range, full frame) and the two split panels
// 'top' (rides beside the fired bullet) and 'bot' (beside the dropped one). The panels use the same height, distance
// and lens, so a height in metres lands on the same screen row in both: the gold level line across both is honest.
import * as THREE from 'three';
import {T, ramp, tauF, xFired, DROP_X, DROP_Z, shot} from './timeline';
export type View = 'main' | 'top' | 'bot';
export const PANEL_FOV = 34, CAM_Y = 1.346, CAM_D = 6.04;
const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const aim = (pos: THREE.Vector3, target: THREE.Vector3) => target.clone().sub(pos).normalize();
// blend two (pos, dir) poses
const mix = (a: {pos: THREE.Vector3; dir: THREE.Vector3}, b: {pos: THREE.Vector3; dir: THREE.Vector3}, u: number) =>
  ({pos: a.pos.clone().lerp(b.pos, u), dir: a.dir.clone().lerp(b.dir, u).normalize()});
const pose = (pos: THREE.Vector3, target: THREE.Vector3) => ({pos, dir: aim(pos, target)});

export const camAt = (t: number, view: View): {pos: THREE.Vector3; target: THREE.Vector3; fov: number} => {
  const s = shot(t);
  if (view !== 'main') {
    const tau = tauF(t), drift = -0.03 * (t - (s === 'end' ? T.air : T.split));   // slow truck: the bullet drifts right
    const x = view === 'top' ? xFired(tau) : DROP_X, z = view === 'top' ? 0 : DROP_Z;
    const pos = v(x + 0.9 + drift, CAM_Y, z + CAM_D);   // bullet sits in the left third; labels and chips on the right
    return {pos, target: v(x + 0.9 + drift, CAM_Y, z), fov: PANEL_FOV};
  }
  if (s === 'range') {
    const u = ramp(t, T.half, T.air);
    const pos = v(-9 - 1.0 * u, 2.4 + 0.8 * u, 1.0);
    return {pos, target: v(30, -1.5 + 0.6 * u, -0.3), fov: 42};
  }
  // shot a: close on the muzzle and the hanging bullet, back to show the 1.5 m height, then orbit behind on the freeze
  const close = pose(v(0.17 - 0.03 * ramp(t, 0, T.same), 1.58, 1.38 - 0.12 * ramp(t, 0, T.same)), v(0.15, 1.46, 0.1));
  const medium = pose(v(0.7 + 0.04 * (t - T.same), 1.12, 5.0), v(0.2, 1.0, 0.1));   // 1.5 m at ~38 % of the frame, floor at ~85 %
  const behind = pose(v(1.15, 1.38, 1.55), v(0.22, 1.18, 0.2));   // freeze: a slow orbit in to the dropped bullet, mid-fall
  let p = mix(close, medium, ramp(t, T.same - 0.1, T.same + 1.1));
  p = mix(p, behind, ramp(t, T.pause - 0.1, T.split - 0.2));
  return {pos: p.pos, target: p.pos.clone().add(p.dir), fov: 36};
};
const cam = new THREE.PerspectiveCamera(36, 1, 0.01, 2000);
// screen position in px within the view's own frame (main: 1080x1920; panels: 1080x960)
export const project = (t: number, p: THREE.Vector3, view: View) => {
  const {pos, target, fov} = camAt(t, view);
  const h = view === 'main' ? 1920 : 960;
  cam.fov = fov; cam.aspect = 1080 / h; cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * h, behind: q.z > 1};
};
