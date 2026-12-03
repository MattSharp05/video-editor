// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
// Shots and their cuts (hard cuts between worlds, motion-principles "Hard cuts are allowed"):
//   stage  (l01)  tape and a puffed bag turn on the dark gold stage
//   space  (l02-l03) the docked stack between Earth and Moon; the blast; the crew moves into the lander
//   cabin  (l04)  inside the lander: 3 figures, CO2 bubbles pile up, the gauge climbs
//   socket (l05)  square canister vs round port
//   table  (l06)  Houston table: only what's on board
//   build  (l07)  radio pulses, each one a step: arch, bag, tape, hose = the mailbox
//   drain  (l08a) the cabin again: bubbles pulled into the mailbox, gauge falls
//   home   (l08b) the capsule under three chutes over the sea
import {cue, cueEnd, VO_END} from './lib';
export const T = {
  tape: cue('Duct tape'), bag: cue('plastic bag'), save: cue('helped save'), three0: cue('three astronauts'),
  space: cue('In 1970') - 0.12,                       // CUT to space
  apollo: cue('Apollo 13'), moon: cue('to the Moon'), oxygen: cue('oxygen tank'), blew: cue('blew up'),
  crew: cue('The crew moved'), lander: cue('tiny moon lander'), built: cue('It was built'), twoP: cue('two people'), twoD: cue('two days'),
  cabin: cue('Now three people') - 0.12,              // CUT inside the lander
  threeP: cue('three people'), four: cue('almost four days'), breath: cue('Their breath'), co2: cue('carbon dioxide'),
  socket: cue('There were spare') - 0.12,             // CUT to the canister over the port
  square: cue('they were square'), round: cue('holes were round'), roundW: cue('round'),
  table: cue('So engineers') - 0.12,                  // CUT to the Houston table
  board: cue('on board'), bags: cue('bags'), cardboard: cue('cardboard'), hose: cue('a hose'), tapeW: cue('and tape'),
  build: cue('They read') - 0.12,                     // CUT to the build
  step: cue('each step'), radio: cue('the radio'), crewB: cue('and the crew'), builtIt: cue('built it'),
  drain: cue('The air got') - 0.12,                   // CUT back into the cabin
  better: cue('better'),
  home: cue('All three') - 0.12,                      // CUT to the chutes
  came: cue('came home'),
  voEnd: VO_END,
  endTape: cueEnd('and tape'),
};
export const DUR_S = VO_END + 1.4;
export const shotOf = (t: number) =>
  t < T.space ? 'stage' : t < T.cabin ? 'space' : t < T.socket ? 'cabin' : t < T.table ? 'socket' : t < T.build ? 'table' : t < T.drain ? 'build' : t < T.home ? 'drain' : 'home';
export type Shot = ReturnType<typeof shotOf>;
// colour language: amber-gold = the fix and what saves them (tape, bag, hose, mailbox, "home");
// grey-green = CO2 (the danger); ice white = the oxygen leak; steel = hardware that doesn't fit.
export const AMBER = '#FFB347', GOLD = '#FFD27A', CO2 = '#A9C2AE', RED = '#FF5A3C', ICE = '#DDEBF5', STEEL = '#B9C3CB';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const lin = (t: number, a: number, b: number) => Math.min(1, Math.max(0, (t - a) / (b - a)));
// the build steps (l07): each lands on a radio pulse
export const STEPS = () => {
  const a = T.build + 0.3, b = T.builtIt - 0.1;
  return [0, 1, 2, 3].map((i) => a + ((b - a) * i) / 3);
};
// the CO2 level 0..1 (1 = the danger line): rises through l04, falls in l08
export const co2Level = (t: number) => {
  if (t < T.drain) return 0.25 + 0.55 * ramp(t, T.breath - 0.3, T.socket) ;
  return 0.8 * (1 - ramp(t, T.drain + 0.2, T.home - 0.05)) + 0.06;
};

// the square canister over the round port (l05): descend, clank on the rim, lift and turn 45 degrees, clank again
export const socketPose = (t: number) => {
  const restY = 0.5 + 0.13 + 1.0;
  const d1 = ramp(t, T.socket + 0.05, T.square - 0.05);
  const lift = ramp(t, T.square + 0.25, T.square + 0.75) * (1 - ramp(t, T.roundW - 0.45, T.roundW - 0.05));
  const turn = ramp(t, T.square + 0.4, T.roundW - 0.2);
  const bounce = (at: number) => { const a = t - at; return a > 0 && a < 0.4 ? Math.abs(Math.sin(a * 22)) * 0.18 * (1 - a / 0.4) : 0; };
  return {y: restY + 6 * (1 - d1) + 0.8 * lift + bounce(T.square - 0.05) + bounce(T.roundW - 0.05), ry: Math.PI / 4 * turn + 0.2 * (1 - d1), rx: 0.04 * (1 - d1)};
};
