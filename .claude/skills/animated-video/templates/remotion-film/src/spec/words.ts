// Word matching shared by the film (webpack) and the node scripts (type stripping): no imports, no JSX.
export type Word = {w: string; s: number; e: number};

export const norm = (s: string) => s.toLowerCase().replace(/’/g, "'").replace(/[^a-z0-9']/g, '');
export const toks = (phrase: string) => phrase.split(/\s+/).map(norm).filter(Boolean);

/** Indexes of every place `phrase` starts in words[lo, hi). */
export const findPhrase = (words: Word[], phrase: string, lo = 0, hi = words.length): number[] => {
  const p = toks(phrase), hits: number[] = [];
  if (!p.length) return hits;
  for (let i = lo; i + p.length <= hi; i++) if (p.every((x, j) => norm(words[i + j].w) === x)) hits.push(i);
  return hits;
};

/** One caption token: a word as written, or `{shown=spoken_words}` where the caption shows `shown` (digits: "1919", "21")
 *  for words the voice said in their spoken form ("nineteen nineteen"; `_` joins several words). Keeps the
 *  ear rules (the voice reads words) and the caption form (digits) apart (boston-s-wave-of-molasses, 2026-12-14). */
export type CapTok = {show: string; spoken: string[]; key: boolean; role: string};
export const capTokens = (line: string): CapTok[] => line.split(/\s+/).filter(Boolean).map((x) => {
  const role = /\|([a-z]+)\]$/.exec(x)?.[1] ?? 'signal';
  const key = /^\[.*\]$/.test(x);
  const bare = x.replace(/\|[a-z]+\]$/, ']').replace(/[[\]]/g, '');
  const m = /^\{(.+)=(.+)\}([^}]*)$/.exec(bare);
  return m ? {show: m[1] + m[3], spoken: m[2].split('_').map((w, j, a) => (j === a.length - 1 ? w + m[3] : w)), key, role}
    : {show: bare, spoken: [bare], key, role};
});
/** A caption line as the voice said it (spoken forms), for the qa facts. */
export const spokenLine = (line: string) => capTokens(line).flatMap((c) => c.spoken).join(' ');
/** A caption line as shown on screen. */
export const shownLine = (line: string) => capTokens(line).map((c) => c.show).join(' ');

/** Caption lines (sense units, [bracketed] key words, [word|role] colours, {shown=spoken}) against the transcript,
 *  in order. Returns each line's word span, or an error naming the first mismatch. */
export const captionSpans = (words: Word[], lines: string[]): {spans: [number, number][]; error?: string} => {
  let i = 0;
  const spans: [number, number][] = [];
  for (const line of lines) {
    const t = capTokens(line).flatMap((c) => c.spoken).map(norm);
    for (let j = 0; j < t.length; j++) {
      const w = words[i + j];
      if (!w || norm(w.w) !== t[j]) return {spans, error: `caption "${line}": "${t[j]}" does not match the voice ("${w?.w ?? 'end of words'}")`};
    }
    spans.push([i, i + t.length - 1]);
    i += t.length;
  }
  if (i !== words.length) return {spans, error: `captions cover ${i} of ${words.length} words (next unspoken in captions: "${words[i]?.w}")`};
  return {spans};
};
