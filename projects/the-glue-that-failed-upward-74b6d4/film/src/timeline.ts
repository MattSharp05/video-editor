// Every time in the film, from the voice: vo/line_starts.json (exact line starts from assembly) and cue() on words.json.
import words from './words.json';
import starts from './line_starts.json';
type Wd = {w: string; s: number; e: number};
const WS = words as Wd[];
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, '');
const hit = (w: string, nth = 0) => { const h = WS.filter((x) => norm(x.w) === norm(w)); if (!h[nth]) throw new Error('cue not found: ' + w + ' #' + nth); return h[nth]; };
const cue = (w: string, nth = 0) => hit(w, nth).s;
const L = starts as number[];
const VO_END = WS[WS.length - 1].e;
export const T = {
  L,
  glue: cue('glue', 0),              // the note peels away: the glue bottle
  failed: cue('failed', 0),          // FAILED stamp slams
  silver: cue('spencer'),
  strong: cue('strong'),             // the weight is lifted onto the glue
  weak: cue('weak', 0),              // the glue stretches, the weight drops
  stuck: cue('stuck', 0),            // the strip lands on the pane
  peeled: cue('peeled'),             // and peels right off
  mess: hit('off', 0).e,             // sparkle on the clean pane
  nobody: cue('nobody'),
  art: cue('art'),
  problem: cue('problem'),
  book: cue('hymn'),
  falling: cue('falling'),
  little: cue('little'),             // the gold dab
  stuck2: cue('stuck', 1),
  peeled2: cue('came'),
  clean: hit('off', 1).e,
  weak2: cue('weak', 1),
  point: cue('point'),
  sale: cue('sale'),
  america: cue('america'),
  postit: cue('postit', 1),
  twelve: cue('12'),
  failed2: cue('failed', 1),
  total: VO_END + 1.6,
  captions: [
   "The [Post-it] note started as a glue that [failed.|#FF6B4A]",
   "In [1968,] Spencer Silver, a chemist at 3M,",
   "was trying to make a [super] [strong] glue.",
   "Instead, he made a [weak] one.",
   "It [stuck,] then [peeled] right off.",
   "For years, [nobody] at 3M could find a use for it.",
   "Then, in [1974,] his co-worker, Art Fry,",
   "had a [problem.]",
   "His paper bookmarks kept [falling] [out]",
   "of his choir hymn book,",
   "so he put a [little] of Silver's glue on them.",
   "They [stuck] to the page and came right [off.]",
   "The [weak] glue was the whole [point.]",
   "In [1980,] it went on sale across America",
   "as the [Post-it] [note,]",
   "[12] [years] after the glue that [failed.|#FF6B4A]"
  ],
};
