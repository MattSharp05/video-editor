// What the world is doing at time t: one table read by the scene and the overlays.
import {T, ramp} from './timeline';
import {Part} from './body';
const on = (t: number, a: number, d = 0.4) => ramp(t, a, a + d);
const off = (t: number, a: number, d = 0.4) => 1 - ramp(t, a, a + d);
export const SUIT_ORDER = ['hips', 'chest', 'thigh-1', 'thigh1', 'uarm-1', 'uarm1', 'shin-1', 'shin1', 'farm-1', 'farm1', 'foot-1', 'foot1', 'hand-1', 'hand1'];
// garments, each 0 (off) .. 1 (on)
export const hatAt = (t: number) => on(t, T.hat - 0.35, 0.45) * off(t, T.myth - 0.1, 0.4) + on(t, T.wear + 0.1, 0.45);
export const hatLift = (t: number) => 1 - on(t, T.hat - 0.35, 0.45) + (t > T.myth - 0.1 && t < T.wear ? ramp(t, T.myth - 0.1, T.myth + 0.4) : 0) * (1 - on(t, T.wear + 0.1, 0.45));
export const suitAt = (t: number, id: string) => {
  const k = SUIT_ORDER.indexOf(id); if (k < 0) return 0;
  return on(t, T.suits + 0.05 + k * 0.09, 0.35) * off(t, T.shorts - 0.25, 0.35);
};
const COAT = ['chest', 'hips', 'uarm-1', 'uarm1', 'farm-1', 'farm1'];
const SHORTS = ['hips', 'thigh-1', 'thigh1'];
export const coatAt = (t: number, id: string) => COAT.includes(id) ? on(t, T.shorts - 0.1, 0.4) : 0;
export const shortsAt = (t: number, id: string) => SHORTS.includes(id) ? on(t, T.shorts - 0.1, 0.4) : 0;
export const trousersAt = (t: number, id: string) => /thigh|shin|foot/.test(id) ? on(t, T.zip + 0.15 + (/shin/.test(id) ? 0.12 : /foot/.test(id) ? 0.24 : 0), 0.35) : 0;
export const mittsAt = (t: number, id: string) => /hand/.test(id) ? on(t, T.zip + 0.3, 0.35) : 0;
// how bare a part is, 0..1 (what the heat particles read at their birth time)
export const bareAt = (t: number, p: Part) => {
  let c = Math.max(suitAt(t, p.id), p.id === 'head' ? hatAt(t) * 0.75 : 0);
  if (p.id === 'thigh-1' || p.id === 'thigh1') c = Math.max(c, shortsAt(t, p.id) * 0.4);
  else c = Math.max(c, shortsAt(t, p.id), coatAt(t, p.id));
  c = Math.max(c, trousersAt(t, p.id) * 0.95, mittsAt(t, p.id) * 0.9);
  return 1 - c;
};
export const stateAt = (t: number) => {
  // the claim: the head's plume swells to almost half of everything
  const myth = on(t, T.myth + 0.2, 0.8) * off(t, T.but - 0.1, 0.5);
  // the tiles: burst out of the body into a 10x10 grid, then back
  const tiles = on(t, T.but + 0.05, 1.1) * off(t, T.where + 0.1, 1.0);
  const tileHeat = on(t, T.loses, 0.5) * off(t, T.where, 0.4);
  const cold = on(t, T.where + 0.5, 1.4);
  const snow = on(t, T.fifties - 0.2, 0.8) * off(t, T.wear + 0.6, 1.0);
  const thermal = on(t, T.bare - 0.1, 0.5) * off(t, T.zip + 1.2, 0.8);
  const zipLine = on(t, T.zip + 0.05, 0.6);
  const busted = on(t, T.zip + 1.1, 0.4);
  return {myth, tiles, tileHeat, cold, snow, thermal, zipLine, busted};
};
