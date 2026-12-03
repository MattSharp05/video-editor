// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  inside: cue('Inside'),               // key slides out, camera pulls back: the bare lock
  turn: cue('has to turn'),            // the plug jolts and jams
  block: cue('block it'),
  stack: cue('Each stack'),            // push in on the middle stack
  spring: cue('a spring pushes'),
  bottom: cue('The bottom pins'),      // the five bottom pins glow one by one
  slide: cue('Slide in'),              // the key slides in; the pins ride its notches
  notch: cue('each notch'),
  gap: cue('Now the gap'),             // every gap glows on one line
  shear: cue('the shear line'),
  nothing: cue('Nothing blocks'),
  turns: cue('so the cylinder turns'), // the plug and key turn
  wrong: cue('A wrong key'),           // wrong key: one pin too high, one too low
  high: cue('too high'),
  low: cue('too low'),
  nothingT: cue('and nothing turns'),
  five: cue('Five pins'),              // number payoff
  ten: cue('up to ten'),
  hundred: cue('a hundred thousand'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.4;
export const AMBER = '#FFB347', GOLD = '#FFC86B', RED = '#FF4A3D', STEEL = '#C9D2DC';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
