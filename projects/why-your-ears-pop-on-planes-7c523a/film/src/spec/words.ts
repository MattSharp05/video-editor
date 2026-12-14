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

/** Caption lines (sense units, [bracketed] key words, [word|role] colours) against the transcript, in order.
 *  Returns each line's word span, or an error naming the first mismatch. */
export const captionSpans = (words: Word[], lines: string[]): {spans: [number, number][]; error?: string} => {
  let i = 0;
  const spans: [number, number][] = [];
  for (const line of lines) {
    const t = line.split(/\s+/).filter(Boolean).map((x) => norm(x.replace(/\|[a-z]+\]$/, ']').replace(/[[\]]/g, '')));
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
