// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  under: cue('Under the glass'),        // the pot lifts away, the glass clears: the copper coil
  coil: cue('coil of copper'),
  elec: cue('Electricity flips'),       // current beads rock back and forth round the coil
  twenty: cue('over 20,000'),  // 20,000+ / SECOND
  field: cue('That makes a magnetic'),  // field loops rise through the glass
  flips: cue('flips just as fast'),
  put: cue('Put an iron pan'),          // the iron pot comes down onto the glass
  swirl: cue('swirling electric currents'), // current rings swirl in the pot's base
  heat: cue('Those currents heat'),     // base warms amber, heat rises
  boils: cue('until the water boils'),
  ice: cue('But an ice cube'),          // the ice cube nearby
  melts: cue('barely melts'),
  swap: cue('Swap in an aluminum'),     // iron pot lifts to the back, aluminium pot comes down
  barely: cue('it barely warms'),
  test: cue('Quick test'),              // magnets slide in
  sticks: cue('a magnet sticks'),
  works: cue('it works on induction'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.4;
export const AMBER = '#FFB347', HEAT = '#FF9A2E', FIELD = '#4FD8FF', COLD = '#CFE6FF';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
