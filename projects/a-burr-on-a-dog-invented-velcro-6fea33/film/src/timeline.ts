// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  open: 0,                                 // l01: macro: a hook strip rips off a loop strip, gold hooks spring up
  walk: cue('In 1941'),                    // l02: CUT to the mountain stage: George and his dog walk the path past the burr plants
  swiss: cue('Swiss engineer'),
  dog: cue('took his dog'),
  home: cue('They came home'),             // l03: burrs leap off the stalks onto the dog's coat
  most: cue('Most people'),                // l04: the burrs pop off and drop, one by one ...
  george: cue('George put one'),           // ... except one: it floats to the brass microscope; the camera dives at the lens
  hooks: cue('It was covered'),            // l05: CUT to macro: the giant burr, every spine ends in a hook
  loop: cue('They caught on'),             // loops of fur and thread drift in and the hooks snag them
  copied: cue('So he copied'),             // l06: hooks fly off the burr into rows on a strip
  strips: cue('Hooks on one'),
  other: cue('loops on the'),              // the loop strip rises, the two clap shut
  cotton: cue('Cotton wore out'),          // l07: matte cotton: open, close, the hooks go limp and fray
  years: cue('It took him'),
  nylon: cue('in nylon'),                  // glossy gold nylon: the hooks spring back, the strips clap and hold
  y1955: cue('In 1955'),                   // l08: patent; VELOURS + CROCHET -> VELCRO
  named: cue('named it Velcro'),
  french: cue('from the French'),
  now: cue('Now'),                         // l09: CUT to today: a sneaker strap swings shut
  jackets: cue('jackets'),                 // a jacket cuff tab closes
  space: cue('even space suits'),          // an astronaut figure: a pen floats and sticks to the patch
  all: cue('all from one'),                // CUT back to the mountain: the dog sits, the one gold burr on his shoulder
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const GOLD = '#FFC24A', AMBER = '#FFB347', CREAM = '#F1E4CC', ICE = '#8CC8FF', GREY = '#A8A29A', COTTON = '#B9AE9C';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.3) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
// the four hard cuts (states switch on the cut frame; no spline runs across one)
export const CUTS = () => ({c1: T.walk - 0.1, c2: T.hooks - 0.1, c3: T.now - 0.1, c4: T.all - 0.1});
