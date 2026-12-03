// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  walk: 0,                                 // l01: the dog trots to his spot, gold paw prints behind him
  ten: cue('almost 10 years'),            // ALMOST 10 YEARS; he sits, the amber pool lights
  name: cue('His name was'),               // l02: Ueno stands beside him: HACHIKO / PROF. UENO
  tokyo: cue('He lived in'),
  morning: cue('Every morning'),           // l03: morning light; Ueno walks into the gate, the train slides in and streaks off
  train: cue('took the train'),
  evening: cue('And at the end'),       // l04: evening; commuters flow out around the waiting dog
  walkHome: cue('to walk him home'),       // Ueno comes out, the dog stands, wags, they walk off together
  then: cue('Then, in'),                   // l05: 1925; the crowd pours out, no Ueno, the tail slows, the pool dims
  died: cue('died at work'),
  never: cue('He never came back'),
  but: cue('But Hachiko kept'),            // l06: cold blue; the pool shrinks to just around him; clock spins
  single: cue('day after day'),
  rain: cue('Rain,'),                      // l07: rain, snow, summer heat; 3,000 prints pile up around his spot
  snow: cue('snow,'),
  summer: cue('summer heat'),
  more: cue('Year after year'),
  people: cue('People noticed'),           // l08: commuters stop and turn; bronze rises from the pool up the dog, a plinth lifts
  built: cue('they built him'),
  where: cue('at the station'),
  today: cue('Today,'),                    // l09: crane up: gold trails converge on the statue, people meet there
  famous: cue('most famous meeting'),
  still: cue('His statue is still'),          // l10: push in; a train's light washes over him; the pool is the last light
  waiting: cue('Still waiting'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.6;
export const AMBER = '#FFB347', GOLD = '#FFD27A', ICE = '#8CC8FF', BRONZE = '#C98A4B', GREY = '#A8A29A';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.3) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
