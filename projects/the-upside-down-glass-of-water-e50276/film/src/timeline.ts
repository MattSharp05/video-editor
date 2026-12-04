// Every time in the film comes from the voiceover's words (cue), so a new VO re-times picture and sound together.
import {cue, VO_END} from './lib';
export const T = {
  fill: cue('Fill it'),                 // CUT: upright empty glass, water pours in to the brim
  top: cue('right to the top'),
  card: cue('lay a card'),              // the card slides on and lands on the rim
  flip: cue('flip it over'),            // the rig turns the glass over
  pause: cue('Pause'),                  // hold: guess chips, pause ring
  stays: cue('It stays in'),            // STAYS IN lights gold
  drop: cue('just hangs'),            // the rig shakes: nothing falls
  why: cue('Why'),                      // pull back: gold air specks everywhere
  always: cue('always pushing'),
  here: cue('Here'),                    // low under the card: specks drum on it; arrows
  hundred: cue('a hundred'),
  down: cue('water weighs'),
  edge: cue('And at the edge'),         // CUT: macro on the rim, the water skin
  skin: cue('thin skin'),
  sneak: cue('sneak in'),
  bubble: cue('Lift the edge'),        // CUT: medium; the card's edge dips, a bubble glugs in
  splash: cue('splash'),                // the card falls, the water pours out
  sink: cue('try it over'),
  voEnd: VO_END,
};
export const DUR_S = VO_END + 1.3;
export const AMBER = '#FFB347', GOLD = '#FFD27A', WHITE = '#F2E6D8', BLUE = '#6EC3FF';
export const ramp = (t: number, a: number, b: number) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
export const lin = (t: number, a: number, b: number) => Math.min(1, Math.max(0, (t - a) / (b - a)));
// Glass (metres): 10 cm tall, 7 cm mouth. Its centre sits on the rig's axle at AXY.
export const GH = 0.1, R_TOP = 0.035, R_BOT = 0.029, WALL = 0.0025, BASE = 0.009, AXY = 0.2;
export const RIM = GH / 2;                          // local y of the rim (base at -GH/2)
export const CARD = 0.092, CARD_T = 0.0009;           // square card side and thickness
// which picture
export const shot = (t: number) => (t < T.fill - 0.08 ? 'hook' : t < T.why - 0.08 ? 'set' : t < T.edge - 0.08 ? 'air' : t < T.bubble - 0.08 ? 'edge' : 'end');
// the glass's turn about the axle (0 = upright, PI = upside down)
export const theta = (t: number) => {
  const s = shot(t);
  if (s === 'hook') return Math.PI * ramp(t, 0.25, 1.9) + 0.03 * Math.sin((t - 1.9) * 9) * (ramp(t, 1.85, 2.0) - ramp(t, 2.3, 2.7));
  if (s === 'set') {
    const jig = 0.13 * Math.sin((t - T.drop) * 11) * (ramp(t, T.drop, T.drop + 0.1) - ramp(t, T.drop + 0.7, T.drop + 1.1));
    return Math.PI * ramp(t, T.flip + 0.15, T.flip + 1.05) + jig;
  }
  return Math.PI;
};
// water fill fraction (1 = to the brim, slight dome over the rim)
export const fillAt = (t: number) => {
  const s = shot(t);
  if (s === 'set') return 0.08 + 0.92 * ramp(t, T.fill + 0.1, T.card - 0.25);
  if (s === 'end') return 1 - 0.04 * ramp(t, T.bubble + 0.7, T.splash - 0.1) - 0.96 * lin(t, T.splash, T.splash + 0.8);
  return 1;
};
// the card: slides in on "lay a card" (set shot), dips at one edge on "bubble", falls on "splash"
export const cardSlide = (t: number) => (shot(t) === 'set' ? 1 - ramp(t, T.card - 0.05, T.card + 0.45) : 0);
export const cardDip = (t: number) => (shot(t) === 'end' ? 0.16 * ramp(t, T.bubble + 0.25, T.bubble + 0.6) : 0);
export const FALL0 = () => T.splash - 0.05;
// Caption sense units, checked word for word against words.json at load. Gold = air and its push; blue = water.
export const LINES = [
  `Flip a full glass`, `upside [down.]`, `Does the water [fall?]`,
  `Fill it right to the [top,]`, `and lay a [card] on it.`,
  `Now [flip] it over.`, `[Pause,] and make your [guess.]`,
  `It [stays] [in!]`, `The water just [hangs] there.`,
  `Why?`, `The [air] around us`, `is always [pushing]`, `on everything.`,
  `Here, air pushes [up] on the card`, `about a [hundred] [times] harder`, `than the water [weighs.|#6EC3FF]`,
  `And at the edge,`, `the water acts like`, `a thin [skin,|#6EC3FF]`, `so no air can sneak in.`,
  `Lift the edge,`, `[air] [rushes] in,`, `and [splash!|#6EC3FF]`, `So try it over a [sink.]`,
];
