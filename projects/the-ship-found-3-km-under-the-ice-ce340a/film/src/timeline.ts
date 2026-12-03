// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  sank1: cue('sank in 1915'),            // opening: the wreck's stern in a light, SANK 1915
  y2022: cue('In 2022'),                 // FOUND 2022
  sail: cue('This is Endurance') - 0.1,  // CUT: the same stern above water in 1914, pull back to the ship sailing
  antarctica: cue('Antarctica'),
  thick: cue('Then thick sea ice'),      // camera cranes up; pack ice spreads and closes in
  trapped: cue('trapped it tight'),      // the ship stops; the hole around it shrinks
  squeezed: cue('squeezed until'),       // pressure ridges pile up on both sides, the ship heels and lifts
  cracked: cue('cracked'),               // main mast snaps
  sank: cue('Then it sank'),             // bow first, stern last
  men: cue('Twenty-eight men') - 0.1,    // CUT: 28 men and tents on a floe; pull back to a sea of ice
  months: cue('for months'),
  boat: cue('Six of them') - 0.1,        // CUT: a 7 m boat climbing a wave taller than its mast
  stormy: cue('stormy seas'),
  help: cue('to get help'),
  home: cue('And every man') - 0.1,      // CUT: back to the 28; each lights gold, 28/28
  lost: cue('The ship stayed') - 0.1,    // CUT: under the ice, looking up; the years roll 1915 -> 2021
  robot: cue('Then a robot'),            // a yellow sub drops past; the depth counter rolls
  found: cue('found it'),
  three: cue('Three thousand'),
  down: cue('meters down'),
  shape: cue('In great shape'),          // the beam runs along the wreck
  name: cue('Its name'),                 // the beam lands on the stern: ENDURANCE in gold
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', GOLD = '#FFD27A', ICE = '#CFE4F2', STEEL = '#8FA3B3', SUBY = '#FFC21A';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
// the ship sailing, slowing to a stop as the ice closes (x = 0 when stopped)
const V = 3.2, DEC = 2.2;
export const shipX = (t: number) => {
  const s = (t - T.trapped) / DEC;
  return s < 0 ? V * (t - T.trapped) - (V * DEC) / 2 : s < 1 ? -(V * DEC) / 2 * (1 - s) ** 2 : 0;
};
export const shipPose = (t: number) => {
  const sq = ramp(t, T.squeezed - 0.1, T.cracked + 0.2), sink = Math.max(0, t - T.sank + 0.45);
  const free = 1 - ramp(t, T.thick, T.trapped + 1);
  return {
    x: shipX(t) + sink * sink * 1.5,
    y: 0.18 * Math.sin(t * 1.4) * free + 0.9 * sq - 16 * sink * sink,
    heel: 0.035 * Math.sin(t * 1.1) * free + 0.16 * sq,
    pitch: -0.42 * Math.min(1, sink / 0.9) ** 1.4 + 0.012 * Math.sin(t * 0.9) * free,
    mast: ramp(t, T.cracked + 0.05, T.cracked + 0.75) ** 1.6,   // main mast falls 0..1
  };
};
