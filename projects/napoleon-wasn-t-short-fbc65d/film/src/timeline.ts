// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, cueNext, VO_END} from './lib';
export const T = {
  hook: 0,                                  // l01: the figurine in its bicorne beside the stick; SHORT? (red)
  ruler1: cue('A ruler'),
  made: cue('made him'),                    // the figurine squashes down: the myth
  after: cue('After he'),                   // l02: pops back to true height
  measured: cue('measured him'),            // the gold slider drops down the stick onto the head
  fiveTwo: cueNext('measured him'),         // 5 FT 2 IN (French scale)
  but: cue('But those'),                    // l03: CUT to the two upright rulers, 0 marks level
  inch: cue('French inch'),
  longer: cue('longer'),                    // crane up: the French marks pull ahead
  inEng: cue('In English'),                 // l04: CUT back to the stick; it turns to its English face
  seven: cueNext('about'),                  // 5 FT 7 IN
  metre: cue("That's", 0),                  // = 1.69 m
  tall: cue("That's", 1),                   // l05: the grey men slide in
  most: cue('most French'),
  bit: cue('a bit'),                        // his gold line just above their dashed one
  so: cue('So why'),                        // l06: CUT to the cartoon card
  tiny: cue('tiny'),
  british: cue('British'),
  small: cue('small'),
  myth: cue('Myth'),                        // l07: CUT back to the figurine; MYTH BUSTED
  ruler2: cue('The ruler'),                 // the stick flips French -> English; the figurine doesn't move
  notMan: cue('not the man'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', GOLD = '#FFD27A', ICE = '#DCEBF5', RED = '#FF6B4A', GREY = '#B9B2AA';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.3) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
// the stick's turn: 0 = French face, 1 = English face
export const flip = (t: number) => {
  const a = ramp(t, T.inEng - 0.05, T.inEng + 0.55);
  const back = ramp(t, T.ruler2 - 0.05, T.ruler2 + 0.35), again = ramp(t, T.ruler2 + 0.4, T.ruler2 + 0.8);
  return a - back + again;
};
