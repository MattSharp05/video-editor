// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, cueEnd, VO_END} from './lib';
export const T = {
  hook: 0,                                 // l01: fruit bat hangs from a gold bar, eyes shut, MYTH
  see: cue('see you'),                     // its eyes snap open
  there: cue('There are'),                 // l02: pull back: rows of bats in the dark; counter
  kinds: cue('kinds'),
  every: cue('And every'),                 // l03: every bat's eyes light up, a ripple
  canSee: cue('can see', 1),
  big: cue('Big fruit'),                   // l04: CUT close on the face: big eyes
  huge: cue('huge eyes'),
  find: cue('They find'),                  // l05: a fig glows in the dark; the head turns
  sight: cue('by sight'),                  // a sight line from the eye
  smell: cue('smell'),                     // scent wisps to the nose; the bat lets go and flies
  small: cue('Small bats'),                // l06: CUT: a small big-eared bat flies, a moth ahead
  shout: cue('They shout'),                // sound rings go out
  echo: cue('the echo'),                   // rings come back from the moth, ears glow
  but: cue('But on'),                      // l07: CUT: dusk, hills, the bat flies far
  dusk: cue('at dusk'),
  eyes: cue('their eyes'),
  way: cueEnd('the way'),
  end: cue('Blind as', 1),                 // l08: CUT back to the hanging fruit bat, eyes open
  not: cue('Not even'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', GOLD = '#FFD27A', ICE = '#8CC8FF', RED = '#FF6B4A', SAND = '#E8B878';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.3) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
