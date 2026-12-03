// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, cueEnd, VO_END} from './lib';
export const T = {
  hook: 0,                                // l01: head down in a sand mound, MYTH
  breathe: cue('If it did'),              // l02: the sand goes see-through: NO AIR; the head pulls out
  breatheEnd: cueEnd("couldn't breathe"),
  where: cue('So where does'),            // l03: pull back, the mound sinks flat
  nest: cue('The nest'),                  // THE NEST: a gold ring marks the spot
  dig: cue('Ostriches dig'),              // l04: the foot scrapes, sand flies, the bowl forms
  eggs: cue('lay their eggs'),            // eggs appear one by one
  few: cue('A few times'),                // l05
  dips: cue('dips its head'),             // the head goes down into the bowl
  turns: cue('turns the eggs'),           // an egg rolls over
  far: cue('From far away'),              // l06: CUT far and low: the rim hides the head
  looks: cue('it looks like'),
  but: cue('But a scared'),               // l07: a shadow sweeps over, the head snaps up
  runs: cue('It runs'),                   // CUT: tracking, it sprints
  upTo: cue('Up to'),                     // l08: counter climbs
  hour: cue('an hour'),                   // 70 KM/H reached
  headUp: cue('Head up'),                 // l09: camera stops, it runs into the dark
  gone: cue('And gone'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', GOLD = '#FFD27A', ICE = '#8CC8FF', RED = '#FF6B4A', SAND = '#E8B878';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.3) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
