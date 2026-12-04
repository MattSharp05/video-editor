// Every time in the film comes from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  same: cue('Same height', 0),                  // gold height marker
  fire: cue('flies out') + 0.05,              // muzzle flash; both bullets start (slow motion)
  falls: cue('The other just falls'),
  pause: cue('Pause'),                        // freeze mid-fall, orbit, GUESS chips
  lots: cue('Lots of people'),
  split: cue('But they hit') - 0.1,           // CUT to split screen: top rides with the fired bullet, bottom the dropped one
  land: cue('ground together') + 0.3,         // both touch down on one frame
  gravity: cue('Gravity pulls'),              // rewind, replay with equal gravity arrows
  sideways: cue('Going sideways'),
  look: cue('Look'),                          // rewind, replay with the gold level line across both halves
  half: cue('In about half') - 0.1,           // CUT to the crane view down the whole range
  km: cue('half a kilometer'),
  still: cue('still lands'),
  air: cue('Real air') - 0.1,                 // CUT to the end split: both resting
  blink: cue('a blink later'),
  without: cue('Without air'),
  tie: cue('perfect tie'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.4;
export const AMBER = '#FFB347', GOLD = '#FFD27A', WHITE = '#F2E6D8', GREY = '#9A958F';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
const lin = (t: number, a: number, b: number) => Math.min(1, Math.max(0, (t - a) / (b - a)));
// Physics: 1.5 m, g = 9.81, ~900 m/s, no air. Fall time 0.553 s, range 498 m.
export const H = 1.5, G = 9.81, V = 900;
export const TL = Math.sqrt(2 * H / G);
export const TP = 0.2;                                // the freeze: 0.2 s after the shot (dropped one 0.2 m down, fired one 180 m out)
export const K1 = TP / (T.pause - T.fire);           // slow motion before the freeze (~1/22)
export const DROP_X = 0.3, DROP_Z = 0.35;            // the dropped bullet hangs beside the muzzle
// a rewind (0.45 s) then a replay from 0 to TL over [a, b]
const replay = (t: number, start: number, a: number, b: number) => t < start + 0.45 ? TL * (1 - ramp(t, start, start + 0.45)) : TL * lin(t, a, b);
export const tauAt = (t: number) => {
  if (t < T.fire) return 0;
  if (t < T.pause) return Math.min(TP, (t - T.fire) * K1);
  if (t < T.split + 0.15) return TP;
  if (t < T.gravity - 0.25) return TP + (TL - TP) * lin(t, T.split + 0.15, T.land);
  if (t < T.look - 0.25) return replay(t, T.gravity - 0.25, T.gravity + 0.35, T.look - 0.6);
  if (t < T.half) return replay(t, T.look - 0.25, T.look + 0.35, T.half - 0.35);
  return TL * lin(t, T.half + 0.6, T.still + 0.1);   // the whole range, ~1/5 speed (the ending uses tauD / tauF)
};
// The ending: a replay WITH air (the fired one lands a blink later: ~0.04 s, shown at the replay's slow motion),
// then a rewind and a replay WITHOUT air that lands both together on "tie".
export const AIR_A = T.air + 0.5, AIR_B = T.blink + 0.1;
export const AIR_LAG = 0.04 * (AIR_B - AIR_A) / TL;
export const NOAIR_A = T.without + 0.35, NOAIR_B = T.tie + 0.1;
const endTau = (t: number, lag: number) => {
  if (t < T.without - 0.1) return TL * lin(t, AIR_A, AIR_B + lag);
  return replay(t, T.without - 0.1, NOAIR_A, NOAIR_B);
};
export const tauD = (t: number) => (t >= T.air ? endTau(t, 0) : tauAt(t));
export const tauF = (t: number) => (t >= T.air ? endTau(t, AIR_LAG) : tauAt(t));
// when each bullet touched down (for the landing burst)
export const LANDS_D = () => [T.land, T.look - 0.6, T.half - 0.35, T.still + 0.1, AIR_B, NOAIR_B];
export const LANDS_F = () => [T.land, T.look - 0.6, T.half - 0.35, T.still + 0.1, AIR_B + AIR_LAG, NOAIR_B];
export const yAt = (tau: number) => Math.max(0, H - 0.5 * G * tau * tau);
export const xFired = (tau: number) => V * tau;
// which picture: 'a' close/medium + freeze, 'split', 'range' crane view, 'end' split resting
export const shot = (t: number) => (t < T.split ? 'a' : t < T.half ? 'split' : t < T.air ? 'range' : 'end');
