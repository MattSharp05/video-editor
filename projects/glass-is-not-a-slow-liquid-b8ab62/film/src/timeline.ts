// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  bottom: cue('thicker at the bottom', 0), // hook: the thick bottom edges light up
  drip: cue("Glass didn't drip"),
  myth: cue('Lots of people'),           // the myth: the bottom pane slumps, a drip forms
  sags: cue('sags over'),
  nope: cue('Nope'),                     // the drip snaps back; the myth is struck
  solid: cue('a solid'),
  room: cue('At room temperature'),      // time runs: the stars race, the years count up, the pane holds
  universe: cue('age of the universe'),
  billion: cue('fourteen billion'),
  why: cue('So why the thick'),          // back to the thick bottom edge
  spun: cue('was spun'),                 // CUT to the glassmaker's disc
  hot: cue('hot glass'),
  disc: cue('flat disc'),
  spots: cue('thicker in some'),
  cut: cue('Panes were cut'),            // the disc cools; gold scribe lines; panes lift out
  uneven: cue('uneven'),
  builders: cue('Builders often'),       // CUT back to the empty frame; panes fly in, thick edge down
  top: cue('thicker at the top'),        // the last pane lands thick edge UP
  never: cue('Glass never'),
  busted: cue('Myth busted'),
  voEnd: VO_END,
};
export const CUT1 = T.spun - 0.25;       // window -> disc
export const CUT2 = T.builders - 0.12;   // disc -> window
export const DUR_S = VO_END + 1.4;
export const AMBER = '#FFB347', GOLD = '#FFD27A', HOT = '#FF7A1A', GREY = '#9A958F', STAR = '#BFD4FF', RED = '#E3262F';
// 0..1 smooth ramp between two times
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
