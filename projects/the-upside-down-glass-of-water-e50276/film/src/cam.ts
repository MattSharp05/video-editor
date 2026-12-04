// The camera, a pure function of t, per shot. The glass's centre sits on the axle at (0, AXY, 0); the camera looks from +z.
import * as THREE from 'three';
import {T, ramp, shot, AXY, GH, R_TOP} from './timeline';
const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
type Pose = {pos: THREE.Vector3; target: THREE.Vector3; fov: number};
const mix = (a: Pose, b: Pose, u: number): Pose => ({pos: a.pos.clone().lerp(b.pos, u), target: a.target.clone().lerp(b.target, u), fov: a.fov + (b.fov - a.fov) * u});
const orbit = (r: number, ang: number, y: number, target: THREE.Vector3, fov: number): Pose => ({pos: v(target.x + r * Math.sin(ang), y, target.z + r * Math.cos(ang)), target, fov});

export const camAt = (t: number): Pose => {
  const s = shot(t), C = v(0, AXY, 0);
  if (s === 'hook') return orbit(0.78 - 0.06 * ramp(t, 0, 3), 0.45 - 0.35 * ramp(t, 0, 3.2), AXY + 0.08 - 0.03 * ramp(t, 0, 3), v(0, AXY + 0.02, 0), 30);
  if (s === 'set') {
    // fill: a little above the rim looking down into the glass; flip: back off; pause: slow orbit; stays: low, looking up at the card
    const fillP = orbit(0.68, -0.25 + 0.1 * ramp(t, T.fill, T.card), AXY + 0.13, v(0, AXY + 0.04, 0), 30);
    const flipP = orbit(0.74, -0.1, AXY + 0.06, v(0, AXY + 0.025, 0), 30);
    const pauseP = orbit(0.7, -0.1 + 0.5 * ramp(t, T.pause - 0.2, T.stays), AXY + 0.04, v(0, AXY + 0.02, 0), 30);
    const lowP = orbit(0.62, 0.4 + 0.15 * ramp(t, T.stays, T.why), AXY - 0.1, v(0, AXY + 0.0, 0), 32);
    let p = mix(fillP, flipP, ramp(t, T.flip - 0.1, T.flip + 0.9));
    p = mix(p, pauseP, ramp(t, T.pause - 0.3, T.pause + 0.4));
    return mix(p, lowP, ramp(t, T.stays - 0.2, T.stays + 0.6));
  }
  if (s === 'air') {
    // pull back so the air around everything shows, then down under the card
    const wide = orbit(0.75 + 0.3 * ramp(t, T.why, T.here), 0.55 - 0.3 * ramp(t, T.why, T.here), AXY + 0.04, v(0, AXY - 0.02, 0), 36);
    const under = orbit(0.6, 0.2 - 0.2 * ramp(t, T.here, T.edge), AXY - 0.15 + 0.02 * ramp(t, T.here, T.edge), v(0, AXY - 0.02, 0), 34);
    return mix(wide, under, ramp(t, T.here - 0.3, T.here + 0.7));
  }
  if (s === 'edge') {
    // macro on the left lip of the upside-down glass (rim at y = AXY - GH/2, x = -R_TOP), slow push in
    const lip = v(-R_TOP, AXY - GH / 2, 0);
    return orbit(0.26 - 0.06 * ramp(t, T.edge, T.bubble), -0.35 + 0.12 * ramp(t, T.edge, T.bubble), lip.y + 0.03, lip.clone().add(v(0.012, 0.004, 0)), 26);
  }
  // end: medium, the table in frame for the splash, slow push
  return orbit(0.8 - 0.06 * ramp(t, T.bubble, T.voEnd), 0.3 - 0.2 * ramp(t, T.bubble, T.voEnd), AXY + 0.04, v(0, AXY - 0.04, 0), 32);
};
const cam = new THREE.PerspectiveCamera(30, 1080 / 1920, 0.005, 50);
// screen position in px (1080x1920)
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target, fov} = camAt(t);
  cam.fov = fov; cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920, behind: q.z > 1};
};
