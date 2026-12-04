// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, cueEnd, VO_END} from './lib';
export const T = {
  hook: 0,                                 // l01: the hero toilet, water swirling (CCW from above)
  care: cue('care', 0),
  people: cue('People say'),               // l02: CUT to the globe; mini toilets at Seattle and Sydney
  other: cue('other way'),                 // myth arrows: north one way, south the other (red)
  spins: cue('Earth spins'),               // spin arrow round the globe
  real: cue('That spin'),                  // l03: storms bloom: north CCW, south CW
  storms: cue('giant storms'),
  hundreds: cue('hundreds'),
  but: cue('But a'),                       // l04: 1 FLUSH = 4 SECONDS
  day: cue('whole day'),                   // the day ring draws round the globe: 1 TURN = 24 HOURS
  slow: cue("That's way"),                 // l05: the flush sliver in a magnifier: ~1/20,000 OF A TURN
  steer: cue('to steer'),
  so: cue('So what'),                      // l06: CUT close on the bowl
  holes: cue('Little holes'),              // rim holes light
  shoot: cue('shoot water'),               // jets squirt at an angle; the water turns
  angle: cue('an angle'),
  same: cue('Same toilet'),                // l07: CUT: two identical toilets, SEATTLE and SYDNEY
  sydney: cue('Sydney'),
  seattle: cue('Seattle'),
  sameSwirl: cue('Same swirl'),
  end: cue('Down under', 1),               // l08: CUT back to the hero toilet: MYTH BUSTED
  care2: cue('care', 1),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', GOLD = '#FFD27A', ICE = '#8CC8FF', RED = '#FF6B4A', SAND = '#E8B878';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.3) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
