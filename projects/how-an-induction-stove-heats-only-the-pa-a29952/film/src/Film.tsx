import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, HEAT, FIELD, COLD, ramp} from './timeline';
import {project} from './cam';
import {CY, ICE, ironAt, aluAt, mag1At, mag2At, mag2Landed} from './geo';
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
  const by = Math.max(560, Math.min(1780, a.y + dy));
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
const Big: React.FC<{o: number; top: string; sub: string; color: string}> = ({o, top, sub, color}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 0, right: 0, top: 1330, textAlign: 'center', opacity: o, transform: `scale(${0.92 + 0.08 * o})`}}>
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
  return (
    <AbsoluteFill style={{background: '#0b0806'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.01, far: 50}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <Tag t={t} p={ironAt(t).add(V(0.06, 0.07, 0.02))} o={win(0.3, T.under)} text="BOILING" color={HEAT} dx={60} dy={-330} />
      <Tag t={t} p={V(0.1, CY, 0.0)} o={win(T.coil - 0.1, T.twenty)} text="COPPER COIL" color={AMBER} dx={60} dy={380} />
      <Big o={win(T.twenty, T.field)} top="20,000+" sub="FLIPS EVERY SECOND" color={FIELD} />
      <Tag t={t} p={V(-0.05, CY + 0.13, 0.03)} o={win(T.field + 0.3, T.put)} text="MAGNETIC FIELD" color={FIELD} dx={-40} dy={-300} />
      <Tag t={t} p={ironAt(t).add(V(-0.09, 0.07, 0.05))} o={win(T.put + 0.4, T.swirl)} text="IRON PAN" color={AMBER} dx={-30} dy={-320} />
      <Tag t={t} p={ironAt(t).add(V(0.0, 0.012, 0.06))} o={win(T.swirl + 0.1, T.heat)} text="SWIRLING CURRENTS" color={FIELD} dx={-20} dy={420} />
      <Tag t={t} p={ironAt(t).add(V(0.07, 0.03, 0.05))} o={win(T.heat + 0.1, T.ice)} text="THE PAN HEATS ITSELF" color={HEAT} dx={-60} dy={430} />
      <Tag t={t} p={ICE.clone().add(V(0, 0.02, 0))} o={win(T.ice + 0.4, T.swap)} text="BARELY MELTS" color={COLD} dx={-40} dy={380} />
      <Tag t={t} p={aluAt(t).add(V(0.06, 0.06, 0.06))} o={win(T.barely - 0.2, T.test)} text="ALUMINUM: BARELY WARMS" color={COLD} dx={-60} dy={420} />
      <Tag t={t} p={mag1At(t).add(V(0.05, 0.02, 0))} o={win(T.sticks + 0.25, DUR_S)} text="STICKS = WORKS" color={AMBER} dx={-20} dy={-200} />
      <Tag t={t} p={mag2At(t).p.add(V(0.05, 0, 0))} o={mag2Landed(t) ? win(T.works - 0.3, DUR_S) : 0} text="SLIDES OFF" color={COLD} dx={-80} dy={330} />
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="11,8,6" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
