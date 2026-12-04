// Every time in the film, from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, cueEnd, VO_END} from './lib';
export const T = {
  y1977: cue('1977.'), hear: cue('We can'),
  voyager: cue('Voyager'),
  cut1: cue('It flew') - 0.1,             // CUT: probe -> solar system
  jupiter: cue('Jupiter,'), saturn: cue('Saturn,'), never: cue('never stopped.'),
  today: cue("Today it's"), billion: cue('billion'),
  radio: cue('Its radio') - 0.1,          // CUT: system -> behind the dish
  fridge: cue('fridge'),
  cut3: cue('Its signal') - 0.1,          // CUT: dish -> wide, the signal travels home
  light: cue('speed of light,'), whole: cue('whole day'), reach: cue('reach us.'), reachEnd: cueEnd('reach us.'),
  cut4: cue('It carries') - 0.1,          // CUT: wide -> the golden record
  golden: cue('golden'), sounds: cue('sounds of'),
  rain: cue('Rain.'), heart: cue('heartbeat.'), hello: cue('Hello'), langs: cue('languages.'),
  incase: cue('In case'), finds: cue('finds'),
  voEnd: VO_END,
  total: VO_END + 1.6,
};
export const DUR_S = T.total;
export const AMBER = '#FFB347', GOLD = '#FFD27A', BLUE = '#7FA8FF', GREY = '#B9B4AC';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
