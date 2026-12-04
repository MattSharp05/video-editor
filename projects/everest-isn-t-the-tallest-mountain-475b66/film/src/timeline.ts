// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  hook: 0,                                  // l01: Everest figurine above a glossy sea; HIGHEST
  notT: cue('Not the', 0),                  // TALLEST? (red)
  its: cue('Its peak'),                     // l02: the bar draws up from the waterline
  nine: cue('9,000'),
  sea: cue('above the sea'),                // 8,849 m ABOVE SEA LEVEL
  but: cue('But Mauna'),                    // l03: pull back and down: the cutaway tank, Mauna Kea under the water
  hawaii: cue('in Hawaii'),
  deep: cue('deep under'),
  bottom: cue('From bottom'),               // l04: the Mauna Kea bar draws from the sea floor up
  ten: cue('10,000'),
  taller: cue('Taller than'),               // the two bars side by side, bottoms aligned: 10,200 > 8,849
  far: cue('And the peak'),                 // l05: CUT to the globe; a gold pin from the centre to Everest
  notEv: cue('Not Everest'),
  bulges: cue('Earth bulges'),              // l06: the globe squashes (exaggerated); a reach ring at Everest's summit
  chimbo: cue('so', 0),                     // the Chimborazo pin, longer, pokes past the ring
  pokes: cue('pokes out'),
  highest: cue('Highest', 1),                // l07: CUT to the podium: HIGHEST / TALLEST / FARTHEST light in turn
  tallest2: cue('tallest', 1),
  farthest2: cue('farthest', 1),
  three: cue('Three different'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', GOLD = '#FFD27A', ICE = '#7CC6F0', RED = '#FF6B4A', SNOW = '#F6EEE2';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.3) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
