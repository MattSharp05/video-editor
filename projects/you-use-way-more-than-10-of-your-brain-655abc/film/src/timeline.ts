// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, cueEnd, VO_END} from './lib';
export const T = {
  tenEnd: cue('not even close'),          // the 10% claim is struck
  myth: cue('The myth'),                  // back to the myth: 90% grey
  ninety: cue('90%', 0),
  scan: cue('But brain scans'),           // scanner ring sweeps
  walk: cue('Walk'), talk: cue('talk', 0), read: cue('read'),
  jobs: cue('Scan enough jobs'), lights: cue('lights up'),
  sleep: cue('Even when you sleep'), busy: cue('stays busy'),
  ifNot: cue('And if'), wouldnt: cue("wouldn't matter"),
  lots: cue('But in lots'), injury2: cue('small injury', 1),
  move: cue('move'), see: cue('see'), talk2: cue('talk', 1),
  weight: cue('Your brain is'), two: cue('2%'), twenty: cue('20%'), rest: cueEnd('even at rest'),
  end: cue('Nothing that hungry'), idle: cue('idle'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', CORAL = '#FF5A3C', GREY = '#8E8A86', NIGHT = '#6F8DFF';
// 0..1 smooth ramp between two times
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
