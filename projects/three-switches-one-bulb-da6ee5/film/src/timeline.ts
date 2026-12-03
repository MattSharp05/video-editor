// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  bulb: cue('one bulb'),                 // hook: the bulb behind the wall glows
  look: cue('one look'),
  solve: cue('Can you solve'),
  out: cue('out here'),                  // close on the three switches
  hangs: cue('hangs behind'),            // crane up: the bulb behind the wall
  closed: cue('closed door'),            // the door swings shut
  once: cue('only once'),                // OPEN ONCE
  which: cue('Which switch'),            // ? over each switch
  pause: cue('Pause now'),               // countdown
  got: cue('Got it'),
  one: cue('switch one on'),             // lever 1 up
  wait: cue('wait five'),                // timer runs to 5:00
  off: cue('turn it off'),               // lever 1 down
  two: cue('switch two on'),             // lever 2 up
  open: cue('Now open'),                 // the door opens
  bon: cue('Bulb on'),                   // CUT: the three-floor answer house, top floor lit
  boff: cue('Bulb off'),
  warm: cue('but warm'),
  cold: cue('Off and cold'),
  never: cue('never on'),
  eyes: cue('Your eyes'),
  hand: cue('Your hand'),
  voEnd: VO_END,
};
export const CUT1 = T.bon - 0.12;        // switches & door -> the answer house
export const DUR_S = VO_END + 1.4;
export const AMBER = '#FFB347', GOLD = '#FFD27A', HOT = '#FF6A1A', GREY = '#9A958F', COLD = '#8FC8FF';
// 0..1 smooth ramp between two times
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
