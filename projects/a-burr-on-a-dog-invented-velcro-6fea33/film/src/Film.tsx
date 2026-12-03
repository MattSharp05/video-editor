import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, CREAM, GREY, COTTON, ramp, win} from './timeline';
import {project} from './cam';
import {georgeAt, MICRO} from './world';
import {stripAt, XB, XC} from './macro';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// a name tag tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number}> = ({t, p, o, text, color, dx, dy}) => {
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
  const g = georgeAt(t), st = stripAt(t);
  const year = Math.min(1951, 1941 + Math.floor(10 * ramp(t, T.years + 0.2, T.nylon - 0.1)));
  // VELours + CROchet -> VELCRO: the extra letters shrink away and the halves close up
  const wb = ramp(t, T.french + 0.9, T.french + 1.5);
  const part = (s: string, keep: number, c: string) => <span style={{display: 'inline-flex'}}>
    <span style={{color: c}}>{s.slice(0, keep)}</span>
    <span style={{color: 'rgba(241,228,204,0.55)', display: 'inline-block', overflow: 'hidden', maxWidth: `${(1 - wb) * 5}em`, opacity: 1 - wb}}>{s.slice(keep).toLowerCase()}</span></span>;
  const wbIn = win(t, T.french - 0.05, T.now - 0.1, 0.35, 0.2);
  return (
    <AbsoluteFill style={{background: '#0b0705'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.02, far: 80}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <Card o={win(t, 0.75, T.walk - 0.1, 0.25, 0.01)} color={GOLD} size={64}>VELCRO</Card>
      <Card o={win(t, T.walk - 0.05, T.home - 0.1, 0.01, 0.3)} color={AMBER} dim size={64}>1941</Card>
      <Card o={win(t, T.home + 0.2, T.most - 0.05)} color={GOLD}>BURRS</Card>
      <Tag t={t} p={MICRO.clone().add(V(0, 0.95, -0.15))} o={win(t, T.george + 0.1, T.hooks - 0.15, 0.3, 0.15)} text="MICROSCOPE" color={GOLD} dx={-120} dy={260} />
      <Card o={win(t, T.hooks + 0.25, T.copied - 0.1)} color={GOLD}>TINY HOOKS</Card>
      <Tag t={t} p={V(XB + 0.36, st.hookY + 0.04, 0.3)} o={win(t, T.strips + 0.05, T.cotton - 0.1)} text="HOOKS" color={GOLD} dx={-40} dy={-170} />
      <Tag t={t} p={V(XB - 0.36, st.loopY - 0.02, 0.3)} o={win(t, T.other + 0.05, T.cotton - 0.1)} text="LOOPS" color={CREAM} dx={40} dy={190} />
      <Card o={win(t, T.cotton, T.nylon - 0.05, 0.3, 0.15)} color={COTTON} dim>{t > T.years + 0.6 ? 'COTTON · WORN OUT' : 'COTTON'}</Card>
      <Card o={win(t, T.years + 0.15, T.nylon + 0.2, 0.2, 0.2)} color={GOLD} dim size={64} y={1700}>{year}</Card>
      <Card o={win(t, T.nylon + 0.05, T.y1955 - 0.1)} color={GOLD}>NYLON</Card>
      <Card o={win(t, T.y1955, T.french - 0.1, 0.2, 0.2)} color={GOLD} dim>U.S. PATENT · 1955</Card>
      {wbIn > 0.01 && <div style={{position: 'absolute', left: 0, right: 0, top: 1440, margin: '0 auto', width: 820, padding: '24px 0 18px', borderRadius: 40, background: 'rgba(12,8,6,0.78)', border: '2px solid #FFC24A66', textAlign: 'center', opacity: wbIn, font: `900 96px ${SANS}`, letterSpacing: 4, textShadow: shadow, whiteSpace: 'nowrap'}}>
        {part('VELOURS', 3, CREAM)}<span style={{display: 'inline-block', color: GREY, maxWidth: `${(1 - wb) * 2}em`, overflow: 'hidden', opacity: 1 - wb, margin: `0 ${(1 - wb) * 0.3}em`}}>+</span>{part('CROCHET', 3, GOLD)}
        <div style={{font: `700 40px ${SANS}`, color: GREY, letterSpacing: 3, marginTop: 10, opacity: 1 - wb}}>VELVET · HOOK</div>
      </div>}
      <Card o={win(t, T.now + 0.1, T.jackets - 0.05, 0.2, 0.15)} color={GOLD}>SHOES</Card>
      <Card o={win(t, T.jackets, T.space - 0.05, 0.2, 0.15)} color={GOLD}>JACKETS</Card>
      <Card o={win(t, T.space, T.all - 0.12, 0.2, 0.15)} color={GOLD}>SPACE SUITS</Card>
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={GOLD} font={SANS} scrim="10,6,5" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
