import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, RED, ICE, ramp, win} from './timeline';
import {project} from './cam';
import * as THREE from 'three';
import {fruitAt, headPoint, EYE_L} from './world';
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

const eyeOf = (g: {pos: THREE.Vector3; pitch: number; yaw: number; roll: number}, local: THREE.Vector3) =>
  local.clone().applyEuler(new THREE.Euler(g.pitch, g.yaw, g.roll, 'YXZ')).add(g.pos);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const n = Math.round(1400 * ramp(t, T.there + 0.2, T.kinds + 0.1));
  const cnt = win(t, T.there + 0.1, T.big - 0.05, 0.25, 0.3);
  return (
    <AbsoluteFill style={{background: '#0b0705'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 46, near: 0.02, far: 300}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <Card o={win(t, 0.15, T.see - 0.05)} color={RED} dim size={56}>MYTH: BATS ARE BLIND</Card>
      <Card o={win(t, T.see + 0.1, T.there - 0.05)} color={GOLD}>EYES OPEN</Card>
      {cnt > 0.01 && <div style={{position: 'absolute', left: 540, top: 1500, transform: `translate(-50%,-50%) scale(${0.9 + 0.1 * cnt})`, opacity: cnt, textAlign: 'center',
        padding: '14px 44px 18px', borderRadius: 44, background: 'rgba(12,8,6,0.72)', border: `2px solid ${AMBER}88`}}>
        <div style={{font: `800 140px ${SANS}`, color: n >= 1400 ? GOLD : AMBER, lineHeight: 1, textShadow: `0 0 ${n >= 1400 ? 40 : 14}px ${AMBER}88`, fontVariantNumeric: 'tabular-nums'}}>{n.toLocaleString('en-US')}{n >= 1400 ? '+' : ''}</div>
        <div style={{font: `800 44px ${SANS}`, color: AMBER, letterSpacing: 6}}>KINDS OF BATS</div>
      </div>}
      <Card o={win(t, T.every + 0.1, T.big - 0.05)} color={GOLD} y={1720}>EVERY ONE CAN SEE</Card>
      <Tag t={t} p={headPoint(fruitAt(t), EYE_L)} o={t >= T.big && t < T.find ? win(t, T.huge - 0.05, T.find - 0.05) : 0} text="BIG EYES" color={GOLD} dx={-180} dy={330} />
      <Card o={win(t, T.sight, T.smell - 0.05, 0.2, 0.2)} color={AMBER}>SIGHT</Card>
      <Card o={win(t, T.smell, T.small - 0.05, 0.2, 0.2)} color="#B8F08A" dim>+ SMELL</Card>
      <Card o={win(t, T.shout - 0.05, T.echo - 0.05, 0.2, 0.2)} color={AMBER}>SOUND OUT</Card>
      <Card o={win(t, T.echo - 0.05, T.but - 0.05, 0.2, 0.2)} color={ICE} dim>ECHO BACK</Card>
      <Card o={win(t, T.but + 0.1, T.eyes - 0.1, 0.25, 0.2)} color={AMBER} dim>LONG TRIPS AT DUSK</Card>
      <Card o={win(t, T.eyes - 0.05, T.end - 0.05, 0.2, 0.3)} color={GOLD}>EYES FIND THE WAY</Card>
      <Card o={win(t, T.end + 0.1, T.not - 0.05, 0.2, 0.15)} color={RED} dim>BLIND AS A BAT?</Card>
      <Card o={win(t, T.not, DUR_S + 1)} color={GOLD} size={64}>NOT BLIND</Card>
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
