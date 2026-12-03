// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  loop: cue('A special liquid'),        // the loop lights up: refrigerant beads trace the pipes
  coils: cue('In the coils inside'),    // push in through the glass door on the food and the inside coils
  boils: cue('it boils'),               // beads in the inside coils fizz into gas bubbles
  soaks: cue('soaks up heat'),          // amber heat leaves the food and sinks into the coils
  pump: cue('Then a pump'),             // round the back to the compressor
  squeezes: cue('squeezes that gas'),   // the compressor squeezes: beads bunch and go orange
  hot: cue('makes it hot'),
  back: cue('The hot gas'),             // crane up the outside coils: they glow
  spills: cue('the heat spills'),       // amber heat pours out of the outside coils into the room
  cools: cue('It cools back'),          // beads cool to white at the bottom of the coils
  tiny: cue('a tiny tube'),             // follow the thin tube
  cold: cue('gets cold again'),         // beads flash blue at the inlet
  why: cue("That's why"),               // wide: warm outside, cold milk
  milk: cue('your milk'),
  four: cue('about four'),
  door: cue('So leaving'),              // the door swings open
  warmer: cue('makes it warmer'),       // the kitchen thermometer climbs a little
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.4;
export const AMBER = '#FFB347', HEAT = '#FF9A2E', COLDC = '#5BB8FF', RED = '#FF4A3D';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
