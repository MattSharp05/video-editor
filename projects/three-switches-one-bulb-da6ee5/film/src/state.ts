// What the world is doing at time t: one table read by the scene and the overlays.
import {T, CUT1, ramp} from './timeline';
export const shotOf = (t: number) => (t < CUT1 ? 0 : 1);
export const stateAt = (t: number) => {
  const shot = shotOf(t);
  // the hook bulb glows behind the wall, then goes dark before the door closes
  const hookLit = ramp(t, 0.1, 0.6) * (1 - ramp(t, T.hangs - 0.6, T.hangs - 0.1));
  // the door: ajar at the start, swings shut on "closed door", opens on "Now open"
  const door = 0.75 * (1 - ramp(t, T.closed - 0.1, T.closed + 0.5)) + 1.05 * ramp(t, T.open + 0.1, T.open + 0.9);
  // levers (1 = on/up). Switch 1 on then off; switch 2 on; switch 3 never touched
  const sw = [
    ramp(t, T.one + 0.25, T.one + 0.45) * (1 - ramp(t, T.off + 0.2, T.off + 0.4)),
    ramp(t, T.two + 0.25, T.two + 0.45),
    0,
  ];
  const timer = ramp(t, T.wait + 0.1, T.off - 0.25);
  // answer house: top lit (2), middle warm (1), bottom cold (3)
  const lit = shot === 1 ? 1 : 0;
  const warm = shot === 1 ? 1 : 0;
  const cold = shot === 1 ? 1 : 0;
  return {shot, hookLit, door, sw, timer, lit, warm, cold};
};
