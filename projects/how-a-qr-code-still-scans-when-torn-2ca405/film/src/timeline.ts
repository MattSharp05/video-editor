// Every time in the film, from the voice: vo/line_starts.json (exact line starts from assembly) and cue() on words.json.
import words from './words.json';
import starts from './line_starts.json';
type Wd = {w: string; s: number; e: number};
const WS = words as Wd[];
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9%']/g, '');
const hit = (w: string, nth = 0) => { const h = WS.filter((x) => norm(x.w) === norm(w)); if (!h[nth]) throw new Error('cue not found: ' + w); return h[nth]; };
const cue = (w: string, nth = 0) => hit(w, nth).s;
const L = starts as number[];
const VO_END = WS[WS.length - 1].e;
export const T = {
  L,
  tearA: cue('tear') + 0.05,          // the right edge rips away
  still: cue('still') + 0.1,          // the bracket locks: STILL SCANS
  trick: cue('trick.'),               // the piece flies back
  squares: cue('squares'),            // x-ray: the data squares lift
  message: cue('message.'),           // the 16 message bytes turn amber
  backup: cue('backup.'),             // backup chunks shimmer, 8 squares at a time
  ec: cue('error'),
  missing: cue('missing,') - 0.1,     // the same tear: dashed ghosts of the missing bytes
  rebuild: cue('rebuild'),            // amber threads from the backup refill them
  level: cue('strongest'),            // L-M-Q-H gauge climbs to H
  thirty: cue('30%'),
  torn: cue('torn,'),
  smudged: cue('smudged,'),
  logo: cue('logo.'),
  catchA: cue('catch.'),
  touch: cue("don't"),                // the corner square is torn: nothing scans
  three: cue('three'),                // it snaps back; the three corner squares rise
  where: cue('where'),                // pings, the triangle; the code spins 30°
  up: cue('up.'),                     // upside down, still locks
  keep: cue('keep'),                  // back upright, corners glow
  rest: cue('rest'),                  // a bite
  take: cue('take'),                  // a smudge
  beating: cue('beating.'),           // a sticker; final lock
  end: VO_END + 1.4,
  total: VO_END + 1.6,
  captions: [
    'Tear a big [chunk] off this QR code.',
    'It [still] [scans.]',
    "Here's the trick.",
    "Most of these squares aren't the [message.]",
    "They're [backup.|#BFCADB]",
    'Extra math, called [error|#BFCADB] [correction.|#BFCADB]',
    'When squares go [missing,]',
    'your phone uses the backup to [rebuild] them.',
    'At the strongest level, about [30%]',
    'can be [torn,] [smudged,] or hidden under a [logo.]',
    "There's one [catch.|#FF5E4A]",
    "Don't touch these [three] [big] [squares.]",
    'They tell the camera [where] the code is',
    'and which way is [up.]',
    'Keep those [corners]',
    'and the rest can take a [beating.]',
  ],
};
