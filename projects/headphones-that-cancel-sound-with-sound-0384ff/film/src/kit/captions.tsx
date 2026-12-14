// Voiceover captions from the spec's hand-written sense units, checked against words.json (the build refuses a
// mismatch). Top band (layout.captionTop), over a scrim in the background colour; the line is readable muted, each
// word brightens as it is spoken; [bracketed] key words take the signal colour (at most one per line), or another
// role with [word|second]. Text carries qa-text so the visual check can measure it.
import React, {useMemo} from 'react';
import {interpolate} from 'remotion';
import {alpha, color, font, layout, space, type, weight, type ColorRole} from '../brand/tokens';
import {captionSpans, type Word} from '../spec/words';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const Captions: React.FC<{t: number; words: Word[]; lines: string[]}> = ({t, words, lines}) => {
  const chunks = useMemo(() => {
    const {spans} = captionSpans(words, lines);
    return spans.map(([a, b], j) => {
      const raw = lines[j].split(/\s+/).filter(Boolean);
      return {ws: words.slice(a, b + 1), toks: raw.map((x) => x.replace(/\|[a-z]+\]$/, ']').replace(/[[\]]/g, '')),
        key: raw.map((x) => /^\[.*\]$/.test(x)), role: raw.map((x) => (/\|([a-z]+)\]$/.exec(x)?.[1] ?? 'signal') as ColorRole)};
    });
  }, [words, lines]);
  const idx = chunks.findIndex((c, n) => t >= c.ws[0].s - 0.12 && (n === chunks.length - 1 || t < chunks[n + 1].ws[0].s - 0.12));
  if (idx < 0) return null;
  const c = chunks[idx], next = chunks[idx + 1];
  // No opacity fades: a half-faded line fails the 4.5:1 text contrast on any still that lands in it (headphones
  // 2026-12-14: 3.5:1 at a line change). A line enters 0.12 s before its first word with a short lift at full
  // opacity and is swapped out hard (by the next line, or 0.9 s after its last word).
  const lift = interpolate(t, [c.ws[0].s - 0.12, c.ws[0].s], [space(2), 0], clamp);
  if (!next && t >= c.ws[c.ws.length - 1].e + 0.9) return null;
  return (
    <>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: layout.captionTop + layout.captionHeight + space(10),
        background: `linear-gradient(${alpha(color.ink, 0.72)}, ${alpha(color.ink, 0.45)} 70%, ${alpha(color.ink, 0)})`}} />
      <div style={{position: 'absolute', top: layout.captionTop, left: space(9), right: space(9), height: layout.captionHeight, display: 'flex',
        alignItems: 'center', justifyContent: 'center', textAlign: 'center', fontFamily: font.headline, fontSize: type.h2, fontWeight: weight.strong,
        lineHeight: 1.12, transform: `translateY(${lift}px)`}}>
        <span className="qa-text">{c.toks.map((tok, j) => {
          const w = c.ws[j];
          const lit = interpolate(t, [w.s - 0.04, w.s + 0.08], [0.62, 1], clamp);
          const k = c.key[j] ? interpolate(t, [w.s, w.s + 0.2], [0, 1], clamp) : 0;
          const col = k > 0 ? color[c.role[j]] : color.paper;
          return <span key={j} style={{display: 'inline-block', margin: `0 ${space(1)}px`, opacity: lit, color: col,
            transform: c.key[j] ? `translateY(${-space(1) * k}px)` : undefined}}>{tok}</span>;
        })}</span>
      </div>
    </>
  );
};
