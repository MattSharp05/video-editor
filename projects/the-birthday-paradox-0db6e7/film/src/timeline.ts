// Every time in the film, from the voice: vo/line_starts.json (exact line starts from assembly) and cue() on words.json.
import words from './words.json';
import starts from './line_starts.json';
type Wd = {w: string; s: number; e: number};
const WS = words as Wd[];
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9'%.-]/g, '').replace(/[.]$/, '');
const cue = (w: string, nth = 0) => { const h = WS.filter((x) => norm(x.w) === norm(w)); if (!h[nth]) throw new Error('cue not found: ' + w); return h[nth].s; };
const L = starts as number[];
const VO_END = WS[WS.length - 1].e;
export const T = {
  L,
  pauseA: WS.find((x) => x.w === 'Guess.')!.e,   // the pause-and-guess beat runs from here to L[1]
  wallFull: cue('days,') + 0.4,
  feels: cue('feels') - 0.25,
  crush: cue('23.'),                               // "~180?" crushes into 23
  ring: L[3] - 0.45,                               // beads leave their days for the ring
  notAbout: cue('not'),
  youOff: WS.find((x) => x.w === 'birthday.')!.e - 0.1, // spotlight on YOU snaps off as "your birthday" ends
  buildA: L[4],                                    // "It's about every pair": the pairs build
  buildB: cue('253') + 0.3,                        // all 253 drawn
  sweepA: L[6],                                    // "Every pair is one more chance": each line checked
  flare: cue('match.'),                            // one pair flares: a match
  seventy: cue('70') - 0.2,
  nn: cue('99.9%.') + 0.2,
  coin: cue('coin'),
  ask: cue('Ask'),
  total: VO_END + 1.3,
  captions: [
    'How many people until two share a birthday?',
    '[Guess.]',
    'A year has [365] [days,]',
    "so it feels like you'd need a lot.",
    'But for a [50-50] chance,',
    'you need just [23.]',
    "Here's the trick.",
    "It's not about [your] birthday.",
    "It's about [every] [pair] of people in the room.",
    '23 people make [253] [pairs.]',
    'Every pair is one more chance to [match.]',
    "With [70] people, it's [99.9%.]",
    "So in a room of 23, it's a [coin] [flip.]",
    '[Ask] [around.]',
  ],
};
