// Every time in the film comes from the voiceover: line starts (vo/line_starts.json) and word cues (words.json),
// so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
import starts from './line_starts.json';
const L = starts as number[];
export const T = {
  l01: 0, l02: L[1], l03: L[2], l04: L[3], l05: L[4], l06: L[5], l07: L[6], l08: L[7], l09: L[8], l10: L[9], l11: L[10],
  mixup: cue('units'),                 // the lb tag peels off
  months: cue('nine-month'),           // counter reaches 9
  pounds: cue('pounds of force', 0),   // the LB stamp on each card
  newtons: cue('newtons', 0),          // the cards cross over; LB drops, N slams on
  half: cue('four and a half newtons'),// the cube splits
  bigger: cue('bigger'),               // the real puff, 4.5x
  dipped: cue('It dipped'),            // the real path dives to 57
  destroyed: cue('destroyed'),
  lost: cue('lost to'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 2.0;
// Colour language: amber/gold = the real probe, its real path and pounds; cyan = what navigation thought (newtons,
// the ghost probe, the planned path); orange-red = Mars' air and heat.
export const AMBER = '#FFB347', GOLD = '#FFD27A', CYAN = '#5FD3FF', HEAT = '#FF5A2A', GREY = '#9A958F';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const SHOTS = ['probe', 'trip', 'chase', 'teams', 'cube', 'twins', 'drift', 'limb', 'burn', 'cost'] as const;
export type Shot = typeof SHOTS[number];
// a hard cut a beat before each line's first word (l05 continues the teams shot)
export const CUTS: [number, Shot][] = [
  [0, 'probe'], [T.l02 - 0.1, 'trip'], [T.l03 - 0.1, 'chase'], [T.l04 - 0.1, 'teams'], [T.l06 - 0.1, 'cube'],
  [T.l07 - 0.1, 'twins'], [T.l08 - 0.1, 'drift'], [T.l09 - 0.1, 'limb'], [T.l10 - 0.1, 'burn'], [T.l11 - 0.1, 'cost'],
];
export const shotAt = (t: number) => {
  let i = 0; while (i < CUTS.length - 1 && t >= CUTS[i + 1][0]) i++;
  const a = CUTS[i][0], b = i < CUTS.length - 1 ? CUTS[i + 1][0] : DUR_S;
  return {name: CUTS[i][1], a, b, u: Math.min(1, Math.max(0, (t - a) / (b - a))), k: t - a};
};
