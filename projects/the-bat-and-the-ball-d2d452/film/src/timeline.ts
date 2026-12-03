// Every time in the film, from the voice: vo/line_starts.json (exact line starts from assembly) and cue() on words.json.
import words from './words.json';
import starts from './line_starts.json';
type Wd = {w: string; s: number; e: number};
const WS = words as Wd[];
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9$.¢]/g, '').replace(/[.]$/, '');
const hit = (w: string, nth = 0) => { const h = WS.filter((x) => norm(x.w) === norm(w)); if (!h[nth]) throw new Error('cue not found: ' + w); return h[nth]; };
const cue = (w: string, nth = 0) => hit(w, nth).s;
const L = starts as number[];
const VO_END = WS[WS.length - 1].e;
export const T = {
  L,
  wrong: cue('wrong.'),                 // hook: the stopwatch hand slams
  pourA: L[1] + 0.1,                    // coins pour into one stack: the $1.10 total
  together: cue('together.'),           // the total line lights
  split: cue('$1') - 0.15,              // 20 coins slide to the bat and fuse into the $1 slab
  more: cue('more'),                    // "$1 MORE" lights; the equal line across both columns
  ask: cue('ball?', 2),                    // ball's ? pulses
  pauseA: hit('guess.').e,              // pause-and-guess ring runs from here to L[4]
  ten: cue('10¢?') - 0.1,               // two coral coins drop on the ball: the fast guess
  most: cue('most', 1),                 // coral "10¢" tags rain: most people say it
  bat110: cue('$1.10', 1) - 0.1,        // bat gets the same two coral coins: $1.10, already touching the line
  add: cue('add'),                      // the ball's coins fly on top of the bat's stack
  over: cue('$1.20'),                   // overflow: $1.20, past the line
  reset: L[7] - 0.35,                   // the wrong coins leave
  five: cue('5¢.') - 0.1,               // ball: one gold coin
  oneFive: cue('$1.05.') - 0.1,         // bat: slab + one gold coin
  tog: cue('together,', 1),                // ball's coin flies on top: exactly the line
  fit: cue('$1.10', 2),
  still: cue('still'),                  // back side by side: the $1 slab is the difference
  fast: cue('fast'),                    // stopwatch returns
  check: cue('check'),                  // the hand keeps going; gold check draws
  total: VO_END + 1.45,
  captions: [
    'Most people get this [wrong.]',
    'Try it.',
    'A bat and a ball cost [$1.10] [together.]',
    'The bat costs [$1] [more] than the ball.',
    'So how much is the [ball?]',
    '[Pause] and [guess.]',
    'Did you say [10¢?|#FF6B4A]',
    'Most people do.',
    'But then the bat costs [$1.10.|#FF6B4A]',
    "Add them up and that's [$1.20|#FF6B4A]",
    '[too|#FF6B4A] [much.|#FF6B4A]',
    'The ball is [5¢.]',
    'The bat is [$1.05.]',
    'Together, [$1.10.]',
    'And the bat is still [$1] [more.]',
    'Your [fast] brain answers first.',
    '[Check] it before you trust it.',
  ],
};
