import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, LOAD, CWC, GREEN, RED, ramp} from './timeline';
import {project} from './cam';
import {CAR, CW, SH, SEE, CUT1, CUT2, carY, cwY, carTop, seeAngle} from './geo';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// a label tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number}> = ({t, p, o, text, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const left = dx < 0, a = project(t, p), wl = text.length * 33 + 40;
  // keep the whole label inside the frame (40 px margins)
  const bx = left ? Math.max(40 + wl, Math.min(1040, a.x + dx)) : Math.min(1040 - wl, Math.max(40, a.x + dx));
  const by = Math.max(600, Math.min(1780, a.y + dy));
  dx = bx - a.x; dy = by - a.y;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 8, top: a.y - 8, width: 16, height: 16, borderRadius: 8, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${left ? '-100%' : '0'},-50%)`, padding: '6px 18px', borderRadius: 14, background: 'rgba(10,7,5,0.62)', opacity: o,
        font: `800 56px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap'}}>{text}</div>
    </>
  );
};

// a big centred number card
const Big: React.FC<{o: number; top: string; sub: string; color: string; y?: number}> = ({o, top, sub, color, y = 1330}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 0, right: 0, top: y, textAlign: 'center', opacity: o, transform: `scale(${0.92 + 0.08 * o})`}}>
    <div style={{display: 'inline-block', padding: '14px 40px 18px', borderRadius: 26, background: 'rgba(10,7,5,0.62)'}}>
      <div style={{font: `800 120px ${SANS}`, color, textShadow: `0 0 30px ${color}88, ${shadow}`, letterSpacing: -2}}>{top}</div>
      <div style={{font: `800 48px ${SANS}`, color: '#F2E6D8', textShadow: shadow, letterSpacing: 4}}>{sub}</div>
    </div>
  </div>
);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const win = (a: number, b: number) => ramp(t, a, a + 0.3) * (1 - ramp(t, b - 0.3, b));
  const shaft = t < CUT1() || t >= CUT2();
  const car = V(CAR.x + 0.3, carY(t) + CAR.h * 0.55, CAR.d / 2), cw = V(CW.x + 0.2, cwY(t) + CW.h * 0.5, 0.2);
  const motor = V(SH.x + 0.25, SH.y + 0.25, -0.78);
  const a = seeAngle(t), see = (x: number, y: number) => V(SEE.x + x * Math.cos(a) - y * Math.sin(a), 0.85 + x * Math.sin(a) + y * Math.cos(a), 0.3);
  return (
    <AbsoluteFill style={{background: '#0b0806'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.05, far: 200}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      {shaft && <>
        <Tag t={t} p={motor} o={win(T.motor0, T.car)} text="MOTOR" color={GREEN} dx={60} dy={-120} />
        <Tag t={t} p={car} o={win(T.car, T.wheel)} text="CAR" color={AMBER} dx={-80} dy={260} />
        <Tag t={t} p={V(SH.x - SH.r, carTop(t) + 2.2, 0.1)} o={win(T.cables + 0.1, T.wheel)} text="STEEL CABLES" color={AMBER} dx={-60} dy={200} />
        <Tag t={t} p={V(SH.x - 0.3, SH.y + 0.4, 0.2)} o={win(T.wheel + 0.2, T.other + 0.2)} text="WHEEL" color={AMBER} dx={-60} dy={-180} />
        <Tag t={t} p={cw} o={win(T.cw + 0.1, T.weighs)} text="COUNTERWEIGHT" color={CWC} dx={-40} dy={320} />
        <Tag t={t} p={car} o={win(T.weighs + 0.2, CUT1())} text="CAR 1,000 kg" color={AMBER} dx={-40} dy={260} />
        <Tag t={t} p={V(CW.x + 0.25, cwY(t) + 1.0, 0.2)} o={win(T.weighs + 0.6, CUT1())} text="= CAR" color={AMBER} dx={70} dy={140} />
        <Tag t={t} p={V(CW.x + 0.25, cwY(t) + 1.85, 0.2)} o={win(T.half + 0.3, CUT1())} text="+ HALF A LOAD" color={LOAD} dx={60} dy={-150} />
        <Tag t={t} p={car} o={win(T.now + 0.3, T.diff + 0.6)} text="1,450 kg" color={LOAD} dx={60} dy={-120} />
        <Tag t={t} p={cw} o={win(T.against - 0.3, T.diff + 0.15)} text="1,500 kg" color={CWC} dx={-60} dy={220} />
        <Big o={win(T.diff, T.without)} top="~50 kg" sub="THE MOTOR HANDLES" color={GREEN} y={900} />
        <Tag t={t} p={motor} o={win(T.motor, T.without + 0.5)} text="MOTOR" color={GREEN} dx={90} dy={60} />
        <Big o={win(T.all - 0.2, DUR_S)} top="1,450 kg" sub="WITHOUT A COUNTERWEIGHT" color={RED} y={900} />
        <Tag t={t} p={motor} o={win(T.without + 0.5, DUR_S)} text="MOTOR" color={RED} dx={90} dy={60} />
      </>}
      {!shaft && <>
        <Tag t={t} p={see(-1.6, 0.6)} o={win(CUT1() + 0.3, CUT2())} text="CAR" color={AMBER} dx={-40} dy={-330} />
        <Tag t={t} p={see(1.65, 0.6)} o={win(T.friend + 0.4, CUT2())} text="COUNTERWEIGHT" color={CWC} dx={-40} dy={-420} />
      </>}
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="11,8,6" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
