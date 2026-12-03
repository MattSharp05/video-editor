// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  hat: cue('Your hat') + 0.3,            // the beanie drops on; only the crown's plume stops
  most: cue('most of your heat'),
  myth: cue('An old army'),              // hat off; the head plume swells (the claim): ARMY GUIDE 40-45%
  half: cue('almost half'),
  but: cue('But your head'),             // the body bursts into 100 tiles; 7 head tiles land gold
  skin: cue('of your skin'),
  loses: cue('And it loses'),            // every tile sends up the same column of heat
  heat4: cue('of your heat', 1),
  where: cue('So where'),                // tiles fly back into the body; the claim card returns with a "?"
  fifties: cue('In the'),                // cold: frost, snow, blue light: 1950s ARMY COLD TEST
  cold: cue('freezing cold'),
  suits: cue('They wore'),               // the arctic suit inflates part by part
  nohats: cue('but no hats'),
  bare: cue('The head was'),             // thermal: suit dark, the head blazes; its plume is the only one
  mostHeat: cue('most heat'),
  shorts: cue('Go out in'),              // suit off; coat + shorts: the legs flare, the head a candle
  legs: cue('bare legs'),
  wear: cue('So wear'),                  // the hat drops on
  zip: cue('But zip'),                   // a gold zip line runs up the coat, trousers on: the plumes die down
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.6;
export const AMBER = '#FFB347', GOLD = '#FFD27A', GREY = '#9A958F', ICE = '#8CC8FF', OLIVE = '#7C8A55', HOT = '#FF7A2A';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
