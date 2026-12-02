// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, cueEnd, VO_END} from './lib';
export const T = {
  never: cue('Your blood never'),        // swing to the cut end: the vein is red inside
  myth: cue('Lots of people'),           // a drop rises out of the skin, blue (the myth)
  air: cue('hits air'),                  // ...and flips red in air
  nope: cue('Nope'),                     // the myth is struck; dive into the vein
  whole: cue('the whole time'),
  full: cue('Blood full of oxygen'),     // cells load four O2 each: bright red
  back: cue('heading back'),       // one O2 leaves each cell: 3 of 4 stay
  quarters: cue('three quarters'),
  darker: cue('darker red'),
  why: cue('So why do veins'),           // pull back out to the arm
  light: cue('Light', 0),                   // the white beam snaps on
  red: cue('Red light'),                 // red photons dive deep; the vein soaks them up
  soaks: cue('soaks it up'),
  blue: cue('Blue light', 1),               // blue photons bounce back near the top
  bounces: cue('Some bounces back'),
  above: cue('So above a vein'),         // the scan bar compares light coming back
  less: cue('less red comes back'),
  eye: cue('next to your skin'),
  every: cue('Every drop'),              // back to the opening: the vein shows red through the skin
  busted: cue('Myth busted'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', RED = '#E3262F', DARK = '#7A0E16', BLUE = '#5AA8FF', GREY = '#9A958F', REDLIGHT = '#FF4632';
// 0..1 smooth ramp between two times
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
