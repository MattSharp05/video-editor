import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, HEAT, COLDC, ramp} from './timeline';
import {project} from './cam';
import {EZ, CZ, COMP, MILK, SHELF} from './loop';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// a label tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number}> = ({t, p, o, text, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const a = project(t, p), bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 8, top: a.y - 8, width: 16, height: 16, borderRadius: 8, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '6px 18px', borderRadius: 14, background: 'rgba(10,7,5,0.62)', opacity: o,
        font: `800 56px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap'}}>{text}</div>
    </>
  );
};

// the kitchen thermometer: climbs a little when the door is left open
const Thermo: React.FC<{t: number}> = ({t}) => {
  const o = ramp(t, T.door + 0.4, T.door + 0.8);
  if (o <= 0.01) return null;
  const k = ramp(t, T.warmer - 0.8, T.warmer + 0.8);
  const H = 420, fill = 0.42 + 0.16 * k;
  return (
    <div style={{position: 'absolute', left: 760, top: 1230, width: 160, height: H + 120, opacity: o}}>
      <div style={{position: 'absolute', left: 50, top: 0, width: 44, height: H, borderRadius: 22, background: 'rgba(20,14,10,0.7)', border: '3px solid #F2E6D8aa'}} />
      <div style={{position: 'absolute', left: 62, top: 12 + (H - 24) * (1 - fill), width: 20, height: (H - 24) * fill + 20, borderRadius: 10, background: HEAT, boxShadow: `0 0 18px ${HEAT}`}} />
      <div style={{position: 'absolute', left: 34, top: H - 20, width: 76, height: 76, borderRadius: 38, background: HEAT, border: '3px solid #F2E6D8aa', boxShadow: `0 0 24px ${HEAT}`}} />
      {[0.2, 0.4, 0.6, 0.8].map((y) => <div key={y} style={{position: 'absolute', left: 100, top: 12 + (H - 24) * (1 - y), width: 22, height: 3, background: '#F2E6D8aa'}} />)}
      <div style={{position: 'absolute', left: 80, top: H + 70, transform: 'translateX(-50%)', font: `800 34px ${SANS}`, letterSpacing: 3, color: '#F2E6D8', textShadow: shadow}}>KITCHEN</div>
      <div style={{position: 'absolute', left: -150, top: 12 + (H - 24) * (1 - fill) - 30, font: `800 54px ${SANS}`, color: HEAT, textShadow: shadow, opacity: k, whiteSpace: 'nowrap'}}>▲ WARMER</div>
    </div>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const win = (a: number, b: number) => ramp(t, a, a + 0.3) * (1 - ramp(t, b - 0.3, b));
  return (
    <AbsoluteFill style={{background: '#0b0806'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.05, far: 100}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <Tag t={t} p={V(0.3, 1.38, EZ + 0.02)} o={win(T.coils + 0.3, T.pump)} text="COILS INSIDE" color={COLDC} dx={-40} dy={420} />
      <Tag t={t} p={V(COMP.x, COMP.y + 0.18, COMP.z)} o={win(T.pump + 0.5, T.back)} text="COMPRESSOR" color={HEAT} dx={40} dy={330} />
      <Tag t={t} p={V(0.2, 1.3, CZ - 0.02)} o={win(T.back + 0.3, T.cools)} text="OUTSIDE COILS" color={HEAT} dx={40} dy={640} />
      <Tag t={t} p={V(-0.25, 0.8, -0.39)} o={win(T.tiny, T.why)} text="TINY TUBE" color={COLDC} dx={-60} dy={240} />
      <Tag t={t} p={V(MILK.x, SHELF + 0.2, MILK.z)} o={win(T.four - 0.1, T.door)} text="ABOUT 4 °C" color={COLDC} dx={90} dy={330} />
      <Tag t={t} p={V(-0.1, 1.2, CZ - 0.02)} o={win(T.why + 0.4, T.milk + 0.3)} text="WARM" color={HEAT} dx={60} dy={520} />
      <Tag t={t} p={V(0.05, 1.3, -0.12)} o={win(0.3, T.loop - 0.1)} text="HEAT" color={HEAT} dx={200} dy={260} />
      <Thermo t={t} />
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="11,8,6" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
