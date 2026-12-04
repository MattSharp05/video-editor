// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  motor0: cue("motor lifts far"),          // hook: the small motor at the top
  trick: cue("Here's the trick"),
  car: cue('The car hangs'),              // crane up the cables from the car
  cables: cue('steel cables'),
  wheel: cue('over a wheel'),
  other: cue('On the other end', 0),         // over the wheel and down to the counterweight
  cw: cue('heavy counterweight'),
  weighs: cue('It weighs as'),            // the lower plates light amber: "as much as the car"
  half: cue('plus about half'),           // the top plates light coral: half a full load
  balance: cue('So the two sides'),       // hard cut to the seesaw
  seesaw: cue('like a seesaw'),
  friend: cue('a friend on'),             // the counterweight drops onto the other end
  six: cue('Say six people'),             // hard cut back: six people step into the car
  now: cue("Now it's"),
  against: cue('against'),
  motor: cue('So the motor mostly'),      // the motor works: green, the car rises
  diff: cue('the difference'),
  without: cue('Without the counterweight'), // the counterweight fades, the motor strains red
  all: cue('lift all'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.4;
export const AMBER = '#FFB347', LOAD = '#FF7A5C', CWC = '#8CC4FF', GREEN = '#6CFFA8', RED = '#FF4A3A';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
