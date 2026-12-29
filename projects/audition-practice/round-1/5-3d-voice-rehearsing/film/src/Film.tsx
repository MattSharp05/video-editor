// Captions, name and button over the Blender frames (scene.py). Every time comes from timeline.json (../vo/assemble.py), which scene.py reads too.
import React from 'react';
import {AbsoluteFill, continueRender, delayRender, Easing, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Cta} from './Cta';
import T from './timeline.json';
if (typeof document !== 'undefined') {
  const h = delayRender('fonts');
  Promise.all((['600', '800'] as const).map((w) => new FontFace('A', `url(${staticFile(`fonts/archivo-latin-${w}-normal.woff2`)})`, {weight: w}).load().then((x) => document.fonts.add(x)))).then(() => continueRender(h));
}
export const END = T.total;
const p = (t: number, a: number, d: number) => interpolate(t, [a, a + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.16, 1, 0.3, 1)});
type Said = {at: number; end: number; text: string; words: number[]};
/** A big card with the spoken words under it, or the spoken words alone, lit as they are said. */
const Caption: React.FC<{t: number; from: number; to: number; said: Said; card?: string; size?: number; skip?: number}> = ({t, from, to, said, card, size = 84, skip = 0}) => {
  if (t < from || t >= to) return null;
  const a = from <= 0 ? 1 : p(t, from, 0.25), z = p(t, to - 0.12, 0.12);
  return <div style={{position: 'absolute', left: 60, right: 60, top: 236, height: 250, display: 'grid', placeContent: 'center', textAlign: 'center', letterSpacing: '-0.015em', color: '#fff', textShadow: '0 3px 26px #060f2ecc, 0 1px 5px #060f2e99', opacity: a * (1 - z), transform: `translateY(${26 * (1 - a)}px)`}}>
    {card && <div style={{font: `800 ${size}px/1.02 A`, whiteSpace: 'nowrap'}}>{card}</div>}
    <div style={{font: card ? '600 50px/1.15 A' : '800 76px/1.05 A', marginTop: card ? 16 : 0, textWrap: 'balance'}}>
      {said.text.split(' ').map((w, i) => i < skip ? null : <span key={i} style={{opacity: t >= said.words[i] - 0.05 ? 1 : 0.55}}>{w} </span>)}</div></div>;
};
const CARDS: [keyof typeof T, string?, number?][] = [['role', 'SOMEONE WANTS YOUR ROLE', 64], ['nocall'], ['running', 'NO CALL. STILL WORKING.', 66], ['sides', 'SAME SIDES', 104], ['deadline', "THEY'RE WARMED UP", 84], ['that', 'THAT CAN BE YOU', 98], ['building', 'REHEARSE ANY DAY', 88], ['ready', 'AUDITION PRACTICE', 88], ['cta', 'WANT THIS APP?', 104]];
export const Film: React.FC<{still: string; step?: number}> = ({still, step = 1}) => {
  const f = useCurrentFrame(), t = f / 30, src = staticFile(still || `${step > 1 ? 'd' : 'f'}/f${String(Math.floor(f / step)).padStart(4, '0')}.png`), full = {width: '100%', height: '100%'} as const, c = p(t, T.cta.at - 0.3, 0.5);
  return <AbsoluteFill style={{background: '#10204F'}}>
    <Img src={src} style={full} />
    {/* bloom: only what is brightest spreads */}
    <AbsoluteFill style={{mixBlendMode: 'screen', opacity: 0.45}}><Img src={src} style={{...full, filter: 'brightness(0.6) contrast(3.2) blur(24px)'}} /></AbsoluteFill>
    <AbsoluteFill style={{background: 'radial-gradient(120% 90% at 50% 55%, transparent 55%, #060f2e80)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(#0a173f40, #0a173fc8 230px, #0a173fc8 460px, transparent 610px)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(transparent 1120px, #0a173fc0 1260px, #0a173fe0)', opacity: c}} />
    {CARDS.map(([k, card, size], i) => <Caption key={k} t={t} from={i ? (T[k] as Said).at - 0.12 : 0} to={i < CARDS.length - 1 ? (T[CARDS[i + 1][0]] as Said).at - 0.12 : END + 1} said={T[k] as Said} card={card} size={size} skip={k === 'cta' ? 3 : 0} />)}
    <Cta t={t} at={T.cta.at - 0.1} tap={T.cta.words[3]} />
  </AbsoluteFill>;
};
