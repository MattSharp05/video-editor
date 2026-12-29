// Captions, name and button over the Blender frames (scene.py). Times match the timeline at the top of scene.py: 80 BPM, on the beat.
import React from 'react';
import {AbsoluteFill, continueRender, delayRender, Easing, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Cta} from './Cta';
const LAMP = 3, DARK = 6, RISE = 7.5, FALL = 10.5, SET = 14.25, CLOSE = 18, NAME = 19.5, CTA = 24;
export const END = 27.75;
if (typeof document !== 'undefined') {
  const h = delayRender('fonts');
  Promise.all((['600', '800'] as const).map((w) => new FontFace('A', `url(${staticFile(`fonts/archivo-latin-${w}-normal.woff2`)})`, {weight: w}).load().then((x) => document.fonts.add(x)))).then(() => continueRender(h));
}
const p = (t: number, a: number, d: number) => interpolate(t, [a, a + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.16, 1, 0.3, 1)});
const Card: React.FC<{t: number; from: number; to: number; size?: number; children: React.ReactNode}> = ({t, from, to, size = 92, children}) => {
  if (t < from || t >= to) return null;
  const a = from <= 0 ? 1 : p(t, from - 0.02, 0.3), z = p(t, to - 0.15, 0.15);
  return <div style={{position: 'absolute', left: 60, right: 60, top: 240, height: 240, display: 'grid', placeContent: 'center', textAlign: 'center', font: `800 ${size}px/1.03 A`, letterSpacing: '-0.015em', color: '#fff', textShadow: '0 3px 26px #060f2ecc, 0 1px 5px #060f2e99', opacity: a * (1 - z), transform: `translateY(${26 * (1 - a)}px)`}}>{children}</div>;
};
export const Film: React.FC<{still: string; step?: number}> = ({still, step = 1}) => {
  const f = useCurrentFrame(), t = f / 30, src = staticFile(still || `f/f${String(Math.floor(f / step)).padStart(4, '0')}.png`), n = p(t, NAME, 0.5), full = {width: '100%', height: '100%'} as const;
  return <AbsoluteFill style={{background: '#10204F'}}>
    <Img src={src} style={full} />
    {/* bloom: only what is brightest spreads */}
    <AbsoluteFill style={{mixBlendMode: 'screen', opacity: 0.55}}><Img src={src} style={{...full, filter: 'brightness(0.62) contrast(3.2) blur(26px)'}} /></AbsoluteFill>
    <AbsoluteFill style={{background: 'radial-gradient(120% 90% at 50% 55%, transparent 55%, #060f2e99)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(transparent 120px, #0a173f80 260px, #0a173f80 450px, transparent 620px)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(transparent 1080px, #0a173fd0 1220px, #0a173fe6)', opacity: n}} />
    <Card t={t} from={0} to={LAMP}>YOUR BIG ROLE<br />COULD START HERE</Card>
    <Card t={t} from={LAMP} to={DARK} size={84}>ONE ROOM. ONE LAMP.<br />ONE SCENE.</Card>
    <Card t={t} from={DARK} to={RISE + 0.75} size={98}>NO AUDIENCE YET.</Card>
    <Card t={t} from={RISE + 0.75} to={FALL + 0.35} size={104}>RUN THE SCENE<br />ANYWAY.</Card>
    <Card t={t} from={SET} to={CLOSE} size={84}>SAME YOU. ONE DAY,<br />A BIGGER ROOM.</Card>
    <Card t={t} from={CLOSE + 0.75} to={CTA} size={104}>IT STARTS IN<br />THIS ROOM.</Card>
    <Card t={t} from={CTA} to={END + 1} size={112}>WANT THIS APP?</Card>
    {t >= NAME && <div style={{position: 'absolute', left: 60, right: 60, top: 1165, textAlign: 'center', color: '#fff', opacity: n, transform: `translateY(${26 * (1 - n)}px)`}}>
      <div style={{font: '800 82px/1.1 A', letterSpacing: '-0.02em'}}>Audition Practice</div>
      <div style={{font: '600 54px/1.22 A', marginTop: 16, opacity: 1 - p(t, CTA - 0.2, 0.2)}}>We're building an app<br />that reads the other part.</div></div>}
    <Cta t={t} at={CTA - 0.05} tap={CTA + 1.5} />
  </AbsoluteFill>;
};
