// Every time in the film comes from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  hammer: cue('The hammer'),                // HEAVY / LIGHT
  heavier: cue('heavier'),
  drop: cue('Drop them'),
  rel: cue('same time') + 0.1,              // release: both start falling
  pause: cue('Pause'),                      // freeze mid-fall, bullet-time orbit, GUESS chips
  earth: cue('On Earth') - 0.12,            // CUT to Earth
  loses: cue('feather loses'),
  air: cue('Air pushes'),
  moon: cue('But the Moon') - 0.12,         // CUT back to the Moon (still frozen)
  noAir: cue('almost no air'),
  nothing: cue('almost no air') + 0.2,      // resume in slow motion, gold ghosts every 0.16 s of fall
  gravity: cue('gravity speeds'),
  land: cue('ground together') + 0.25,      // both touch down on the same frame
  tie: cue("It's a tie"),
  y1971: cue('In 1971') - 0.12,             // crane back: the lunar module
  scott: cue('David Scott'),
  galileo: cue('He said Galileo'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.4;
export const AMBER = '#FFB347', GOLD = '#FFD27A', AIR = '#8EC9FF', GREY = '#9A958F';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
// The fall. Moon: g = 1.62 m/s^2 from 1.6 m (Apollo 15: ~1.6 m, ~1.4 s). Real time from release to the pause,
// frozen through the Earth cut, then slow motion so the touchdown lands on "together".
export const Y0 = 1.6, GM = 1.62, GE = 9.81;
export const TAU_LAND = Math.sqrt(2 * Y0 / GM);
export const TAU_P = Math.min(0.4, Math.max(0.15, T.pause - T.rel));
export const tauAt = (t: number) => {
  if (t < T.rel) return 0;
  if (t < T.nothing) return Math.min(t - T.rel, TAU_P);
  return Math.min(TAU_LAND, TAU_P + (TAU_LAND - TAU_P) * (t - T.nothing) / (T.land - T.nothing));
};
export const moonY = (tau: number) => Math.max(0, Y0 - 0.5 * GM * tau * tau);
export const GHOSTS = Array.from({length: 12}, (_, k) => TAU_P + 0.12 + k * 0.17).filter((x) => x < TAU_LAND - 0.05);
export const world = (t: number) => (t >= T.earth && t < T.moon ? 'earth' : 'moon');
// Earth: the hammer lands in ~0.57 s; the feather sinks at ~0.35 m/s, swaying.
export const earthFall = (t: number) => {
  const s = Math.max(0, t - T.earth - 0.35);
  const hy = Math.max(0, Y0 - 0.5 * GE * s * s);
  const fs = Math.max(0, s - 0.25);
  const fy = Math.max(0.01, Y0 - 0.5 * GE * Math.min(s, 0.06) ** 2 - 0.34 * fs);
  return {s, hy, fy, sway: 0.09 * Math.sin(2.4 * fs) * Math.min(1, fs * 2), tilt: 0.45 * Math.cos(2.4 * fs) * Math.min(1, fs * 2)};
};
