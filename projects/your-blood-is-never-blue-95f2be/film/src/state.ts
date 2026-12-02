// What the world is doing at time t: one table read by the scene and the overlays.
import {T, ramp} from './timeline';
export const stateAt = (t: number) => {
  const on = (a: number, d = 0.35) => ramp(t, a, a + d);
  const off = (a: number, d = 0.4) => 1 - ramp(t, a, a + d);
  // the myth's drop: rises blue, flips red in air, sinks back on "Nope"
  const drop = on(T.myth + 0.2, 0.9) * off(T.nope + 0.1, 0.6);
  const dropRed = on(T.air + 0.05, 0.35);
  const puff = ramp(t, T.air, T.air + 0.9);
  // the cells: a mid red, bright with four O2 each, then darker with three
  const load = on(T.full + 0.1, 0.9);
  const unload = on(T.back + 0.3, 1.4);
  const dark = on(T.back + 0.6, 2.2);   // darkens as the cells head home
  const bright = load * (1 - dark);
  // light
  const beam = on(T.light - 0.05, 0.2) * off(T.above + 0.6, 0.6);
  const redL = on(T.red - 0.1, 0.4) * off(T.eye + 0.6, 0.6);
  const blueL = on(T.blue - 0.1, 0.4) * off(T.eye + 0.6, 0.6);
  const soak = on(T.soaks - 0.2, 0.3);
  // the comparison: a scan bar crosses the top of the arm (z from +0.9 to -0.9)
  const scan = on(T.above - 0.3, 0.3) * off(T.every - 0.3, 0.3);
  const scanZ = 0.9 - 0.9 * ramp(t, T.above + 0.1, T.less + 0.3);   // stops over the vein
  const tint = 1 + 0.35 * on(T.eye - 0.1, 0.5) * off(T.every + 0.3, 0.6);
  // the payoff: the skin over the vein clears to show red
  const reveal = on(T.every + 0.2, 0.9);
  return {drop, dropRed, puff, load, unload, dark, bright, beam, redL, blueL, soak, scan, scanZ, tint, reveal};
};
