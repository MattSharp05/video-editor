// The camera as a pure function of time, in three shots split by named cuts (no spline runs across a cut).
import * as THREE from 'three';
import {T, ramp, moonY, tauAt} from './timeline';
export const FOV = 38;
const sm = (a: number, b: number, x: number) => a + (b - a) * x;
const orbit = (th: number, r: number, h: number, tg: [number, number, number]) => ({
  pos: new THREE.Vector3(tg[0] + r * Math.sin(th), h, tg[2] + r * Math.cos(th)), target: new THREE.Vector3(...tg)});
export const camAt = (t: number) => {
  if (t < T.earth) {                      // shot A: the start line, bullet-time orbit in the freeze
    const push = ramp(t, T.hammer - 0.3, T.heavier + 0.4), back = ramp(t, T.drop - 0.4, T.rel);
    const r = sm(sm(2.7, 2.15, push), 2.5, back);
    const th = -0.1 + 0.025 * t + 0.65 * ramp(t, T.pause, T.earth + 0.8);
    return orbit(th, r, 1.42, [0, 1.47, 0]);
  }
  if (t < T.moon) {                       // shot B: Earth
    const u = (t - T.earth) / (T.moon - T.earth);
    return orbit(0.3 - 0.22 * u, 2.25, 0.95, [0, 0.78, 0]);
  }
  // shot C: the Moon again; slow drift through the fall, crane back to the lunar module from "In 1971"
  const c = ramp(t, T.y1971 - 0.2, T.y1971 + 3.4);
  const ty = 0.3 + 0.95 * (moonY(tauAt(t)) / 1.6) ** 0.8;   // tilt down with the fall
  const a = orbit(-0.015 * (t - T.moon), 2.9, ty + 0.12, [0, ty, 0]);  // lander stays out of frame (23 deg left) until the crane
  // crane back: the two objects at the bottom of frame, the lunar module behind them, Earth above
  const P = new THREE.Vector3(1.0 + 0.08 * (t - T.y1971), 0.9, 3.3 + 0.05 * (t - T.y1971)), G = new THREE.Vector3(-3.2, 0.75, -8);
  const k = Math.max(0, t - (T.y1971 + 3.4)); // after the crane: a slow truck right so the ending keeps its parallax
  P.x += 0.12 * k; G.x += 0.05 * k;
  return {pos: a.pos.lerp(P, c), target: a.target.lerp(G, c)};
};
const cam = new THREE.PerspectiveCamera(FOV, 1080 / 1920, 0.01, 200);
export const project = (t: number, p: THREE.Vector3) => {
  const {pos, target} = camAt(t); cam.position.copy(pos); cam.lookAt(target); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const q = p.clone().project(cam); return {x: (q.x * 0.5 + 0.5) * 1080, y: (-q.y * 0.5 + 0.5) * 1920};
};
