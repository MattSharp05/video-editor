import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, RED, SAND, ramp, win} from './timeline';
import {project} from './cam';
import {speedAt} from './world';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';

// a name tag tied to a world point by a short leader
const Tag: React.FC<{t: number; p: import('three').Vector3; o: number; text: string; color: string; dx: number; dy: number}> = ({t, p, o, text, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const a = project(t, p), bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 7, top: a.y - 7, width: 14, height: 14, borderRadius: 7, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '6px 22px', borderRadius: 30, background: 'rgba(12,8,6,0.78)', border: `2px solid ${color}88`, opacity: o,
        font: `800 50px ${SANS}`, color, whiteSpace: 'nowrap'}}>{text}</div>
    </>
  );
};
const Card: React.FC<{o: number; children: React.ReactNode; color: string; y?: number; dim?: boolean; size?: number}> = ({o, children, color, y = 1560, dim, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '16px 36px', borderRadius: 40, background: dim ? 'rgba(12,8,6,0.72)' : `${color}e0`, border: `2px solid ${color}88`,
    font: `800 ${size}px ${SANS}`, color: dim ? color : '#160c06', letterSpacing: 2, textShadow: dim ? `0 0 20px ${color}44` : 'none', whiteSpace: 'nowrap'}}>{children}</div>
);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const kmh = Math.round(speedAt(t) * 3.6);
  const sp = win(t, T.upTo - 0.15, DUR_S + 1, 0.25, 0.3);
  return (
    <AbsoluteFill style={{background: '#0b0705'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 46, near: 0.02, far: 200}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <Card o={win(t, 0.2, T.breathe - 0.05)} color={RED} dim size={64}>MYTH</Card>
      <Card o={win(t, T.breathe + 0.15, T.where - 0.1)} color={RED} dim>NO AIR DOWN THERE</Card>
      <Card o={win(t, T.nest - 0.05, T.dig + 0.2)} color={AMBER}>THE NEST</Card>
      <Card o={win(t, T.dig + 0.4, T.few - 0.1)} color={SAND} dim>A SHALLOW HOLE</Card>
      <Card o={win(t, T.turns + 0.1, T.far - 0.05)} color={GOLD}>TURNING THE EGGS</Card>
      <Card o={win(t, T.far + 0.1, T.but - 0.1)} color={SAND} dim>FROM FAR AWAY…</Card>
      <Card o={win(t, T.looks + 0.4, T.but - 0.1)} color={RED} dim y={1680} size={44}>…LOOKS BURIED</Card>
      {sp > 0.01 && <div style={{position: 'absolute', left: 540, top: 1480, transform: `translate(-50%,-50%) scale(${0.9 + 0.1 * sp})`, opacity: sp, textAlign: 'center',
        padding: '14px 44px 18px', borderRadius: 44, background: 'rgba(12,8,6,0.72)', border: `2px solid ${AMBER}88`}}>
        <div style={{font: `800 150px ${SANS}`, color: kmh >= 70 ? GOLD : AMBER, lineHeight: 1, textShadow: `0 0 ${kmh >= 70 ? 40 : 14}px ${AMBER}88`, fontVariantNumeric: 'tabular-nums'}}>{kmh}</div>
        <div style={{font: `800 46px ${SANS}`, color: AMBER, letterSpacing: 6}}>KM/H</div>
      </div>}
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
