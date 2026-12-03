// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, cueEnd, VO_END} from './lib';
export const T = {
  moon1: cue('Moon', 0),                  // hook: the thread reaches the Moon
  sheet: cue('A sheet') - 0.1,            // CUT: space -> desk
  thin: cue('tenth'),
  fold: cue('But every'), doubles: cue('doubles'),
  ten: cue('Ten folds'), mug: cue('mug'),
  pause: cue('Now pause') - 0.1,          // CUT: desk -> city
  how: cue('How many'), tallest: cue('tallest'), guessEnd: cueEnd('tallest building?'),
  just: cue('Just 23'),
  space: cue('At 30'), reaches: cue('reaches space'),
  at42: cue('At 42'), past: cue('Past the Moon'),
  record: cue('In real life') - 0.1,      // CUT: space -> desk
  twelve: cue('12'),
  doubling: cue("That's how"),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.6;
export const AMBER = '#FFB347', GOLD = '#FFD27A', GREY = '#9A948C', CORAL = '#FF6A4A';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
