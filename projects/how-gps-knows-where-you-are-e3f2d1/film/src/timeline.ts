// Every time in the film, from the voiceover (line starts + word cues), so a new VO re-times picture and sound together.
import {cue, cueEnd, VO_END} from './lib';
import starts from './line_starts.json';

const L = starts as number[];                       // l01..l14 start times (index 0 = l01)
export const T = {
  l: L,
  cut: L.map((s, i) => (i === 0 ? 0 : s - 0.1)),    // hard cuts land just before a line's first word
  checks: cue('how late'),                          // first signal arrives
  later: L[5],                                      // "Later means farther away."
  four: cue('four satellites'), spot: cue('one spot'),
  weird: cue('weird'),
  faster: cue('faster'),
  dayEnd: cueEnd('a day', 0),
  relativity: cue('relativity'),
  eleven: cue('11'),
  slow: cue('a little slow'),
  launch: cue('launch'),
  finds: cue('finds you', 1),
  end: VO_END,
};
export const DUR_S = VO_END + 1.6;
export const AMBER = '#FFB347', GOLD = '#FFD27A', CORAL = '#FF6A4A', ICE = '#9FC2FF';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
