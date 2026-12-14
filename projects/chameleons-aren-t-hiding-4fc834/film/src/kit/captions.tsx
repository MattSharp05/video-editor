// Voiceover captions from the spec's hand-written sense units, checked against words.json (the build refuses a
// mismatch). Top band (layout.captionTop), over a dark scrim in the background colour (0.86 -> 0.8 over the band: the
// 0.72 -> 0.45 scrim let red brick through and failed contrast, the-horse-that-did-math 2026-12-14); the line is readable muted, each
// word brightens as it is spoken; [bracketed] key words take the signal colour (at most one per line), or another
// role with [word|second]. Text carries qa-text so the visual check can measure it.
import React, {useMemo} from 'react';
import {interpolate} from 'remotion';
import {alpha, color, font, layout, space, style, type, weight, type ColorRole} from '../brand/tokens';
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
  // The band's scrim is on from frame 0, not popped on with the first caption (two-trains render 2026-12-14: qa
  // render.flicker measured a -9.0 luma step at frame 5 when it appeared with line 1; ported here 2026-12-14).
  const scrim = (
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: layout.captionTop + layout.captionHeight + space(10),
        background: `linear-gradient(${alpha(color.ink, 0.86)}, ${alpha(color.ink, 0.8)} 72%, ${alpha(color.ink, 0)})`}} />
  );
  if (idx < 0) return scrim;
  // glass (3D) packs: a dark plate behind the line too; the scrim alone let a lit set read through (2026-12-14)
  const glass = style.surface === 'glass';
  const c = chunks[idx], next = chunks[idx + 1];
  const outAt = next ? next.ws[0].s - 0.12 : c.ws[c.ws.length - 1].e + 0.9;
  // lines swap hard (no fade): a fading line is a ghost on a busy set for ~4 frames (the-horse-that-did-math, 2026-12-14)
  const o = t < outAt ? 1 : 0;
  return (
    <>
      {scrim}
      <div style={{position: 'absolute', top: layout.captionTop, left: space(9), right: space(9), height: layout.captionHeight, display: 'flex',
        alignItems: 'center', justifyContent: 'center', textAlign: 'center', fontFamily: font.headline, fontSize: type.h2, fontWeight: weight.strong,
        lineHeight: 1.12, opacity: o}}>
        <span style={glass ? {background: alpha(color.ink, 0.78), borderRadius: space(2), padding: `${space(0.5)}px ${space(1.5)}px`,
          boxDecorationBreak: 'clone', WebkitBoxDecorationBreak: 'clone'} : undefined}><span className="qa-text">{c.toks.map((tok, j) => {
          const w = c.ws[j];
          const lit = interpolate(t, [w.s - 0.04, w.s + 0.08], [0.86, 1], clamp);
          const k = c.key[j] ? interpolate(t, [w.s, w.s + 0.2], [0, 1], clamp) : 0;
          const col = k > 0 ? color[c.role[j]] : color.paper;
          return <span key={j} style={{display: 'inline-block', margin: `0 ${space(1)}px`, opacity: lit, color: col,
            transform: c.key[j] ? `translateY(${-space(1) * k}px)` : undefined}}>{tok}</span>;
        })}</span></span>
      </div>
    </>
  );
};
