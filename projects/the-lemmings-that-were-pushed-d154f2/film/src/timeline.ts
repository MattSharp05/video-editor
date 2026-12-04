// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, cueEnd, VO_END} from './lib';
export const T = {
  hook: 0,                                // l01: lemmings at the cliff edge, one leaps (MYTH)
  faked: cue('was faked'),                // pull back: a film camera is aimed at them (FAKED)
  movie: cue('a nature movie'),           // l02: behind the film camera, reels turn (1958)
  l02: cue('In', 0),
  leaping: cue('leaping into'),
  shipped: cue('But the crew'),           // l03: CUT: a crate drops on the cliff top, lemmings hop out (SHIPPED IN)
  shippedIn: cue('shipped in'),
  turn: cue('They put them'),             // l04: the snowy turntable spins
  few: cue('so a few'),                   // A FEW = A "CROWD"
  pushed: cue('Then they pushed'),        // l05: a board sweeps them off the ledge
  river: cue('into a river'),             // splashes
  real: cue('Real lemmings'),             // l06: CUT: the tundra, one lemming, calm
  every: cue('Every three'),              // l07: numbers climb
  boom: cue('boom'),
  crash: cue('then crash'),
  crowded: cue('When it gets'),           // l08: the crowd again
  spread: cue('they spread out'),         // they walk outward, some swim
  notJump: cue('Not to jump'),
  staged: cue('The jump was'),            // l09: CUT back to the cliff set: STAGED
  stagedW: cue('staged'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', GOLD = '#FFD27A', ICE = '#8CC8FF', RED = '#FF6B4A', SNOW = '#EAF2F7', MOSS = '#9FC27A';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.3) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
