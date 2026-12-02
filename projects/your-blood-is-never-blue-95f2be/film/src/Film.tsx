import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, RED, BLUE, GREY, REDLIGHT, ramp} from './timeline';
import {stateAt} from './state';
import {project, ARM, VEIN} from './cam';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// a label tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number; strike?: number}> = ({t, p, o, text, color, dx, dy, strike = 0}) => {
  if (o <= 0.01) return null;
  const a = project(t, p), bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 8, top: a.y - 8, width: 16, height: 16, borderRadius: 8, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o,
        font: `800 58px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap'}}>
        <span style={{position: 'relative'}}>{text}
          {strike > 0 && <span style={{position: 'absolute', left: -6, top: '52%', height: 7, width: `calc((100% + 12px) * ${strike})`, background: '#fff', boxShadow: '0 0 12px #fff'}} />}
        </span>
      </div>
    </>
  );
};
const Card: React.FC<{o: number; text: string; color: string; y?: number; strike?: number}> = ({o, text, color, y = 1430, strike = 0}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 34px', borderRadius: 40, background: color === GREY ? 'rgba(12,8,6,0.62)' : `${color}dd`, border: `2px solid ${color}88`,
    font: `800 50px ${SANS}`, color: color === GREY ? color : '#fff', letterSpacing: 4, textShadow: `0 0 20px ${color}66`, whiteSpace: 'nowrap'}}>
    <span style={{position: 'relative'}}>{text}
      {strike > 0 && <span style={{position: 'absolute', left: -10, top: '50%', height: 7, width: `calc((100% + 20px) * ${strike})`, background: RED, boxShadow: `0 0 12px ${RED}`, transform: 'rotate(-4deg)'}} />}
    </span>
  </div>
);
// oxygen on each cell: four seats, filled in gold
const Oxygen: React.FC<{t: number}> = ({t}) => {
  const s = stateAt(t);
  const o = ramp(t, T.full - 0.1, T.full + 0.3) * (1 - ramp(t, T.why - 0.1, T.why + 0.3));
  if (o <= 0.01) return null;
  const pct = Math.round(100 - 25 * s.unload);
  const seat = (k: number) => k < 3 ? s.load : s.load * (1 - s.unload);
  const col = t > T.darker - 0.4 ? '#7A0E16' : RED;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1300, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o, gap: 18}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '18px 34px', borderRadius: 48, background: 'rgba(12,8,6,0.62)', border: '2px solid rgba(255,210,122,0.4)'}}>
        <div style={{font: `800 44px ${SANS}`, color: '#F2E6D8', letterSpacing: 3}}>OXYGEN</div>
        {[0, 1, 2, 3].map((k) => (
          <div key={k} style={{width: 46, height: 46, borderRadius: 23, border: '3px solid #FFD27A', background: `rgba(255,210,122,${seat(k)})`, boxShadow: `0 0 ${18 * seat(k)}px #FFD27A`}} />
        ))}
        <div style={{font: `800 62px ${SANS}`, color: '#FFD27A', width: 190, textAlign: 'right'}}>{pct < 100 ? '~' : ''}{pct}%</div>
      </div>
      <div style={{font: `800 54px ${SANS}`, color: '#fff', letterSpacing: 3, padding: '10px 30px', borderRadius: 36, background: col, boxShadow: `0 0 30px ${col}aa`, opacity: ramp(t, T.full + 0.6, T.full + 1.0)}}>
        {t > T.darker - 0.4 ? 'DARKER RED' : 'BRIGHT RED'}
      </div>
    </div>
  );
};
// light coming back out of the skin: over plain skin vs over the vein, side by side
const Meters: React.FC<{t: number}> = ({t}) => {
  const s = stateAt(t);
  if (s.scan <= 0.01) return null;
  const drop = ramp(t, T.less - 0.1, T.less + 0.5);
  const bar = (v: number, col: string) => (
    <div style={{width: 300, height: 34, borderRadius: 17, background: 'rgba(255,255,255,0.1)', border: '2px solid rgba(255,255,255,0.2)', overflow: 'hidden'}}>
      <div style={{width: `${v * 100}%`, height: '100%', background: col, borderRadius: 17, boxShadow: `0 0 16px ${col}`}} />
    </div>
  );
  const col = (title: string, red: number, blue: number, swatch: string) => (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12}}>
      <div style={{font: `800 40px ${SANS}`, color: '#F2E6D8', letterSpacing: 2}}>{title}</div>
      <div style={{display: 'flex', alignItems: 'center', gap: 12}}><div style={{width: 90, font: `800 32px ${SANS}`, color: REDLIGHT, textAlign: 'right'}}>RED</div>{bar(red, REDLIGHT)}</div>
      <div style={{display: 'flex', alignItems: 'center', gap: 12}}><div style={{width: 90, font: `800 32px ${SANS}`, color: BLUE, textAlign: 'right'}}>BLUE</div>{bar(blue, BLUE)}</div>
      <div style={{width: 150, height: 54, borderRadius: 14, background: swatch, border: '2px solid rgba(255,255,255,0.35)', marginTop: 4}} />
    </div>
  );
  const vein = `rgb(${Math.round(200 - 70 * drop)},${Math.round(150 - 20 * drop)},${Math.round(130 + 15 * drop)})`;
  return (
    <div style={{position: 'absolute', left: 40, right: 40, top: 1150, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16, opacity: s.scan,
      padding: '26px 10px', borderRadius: 36, background: 'rgba(10,6,5,0.82)', border: '2px solid rgba(255,179,71,0.35)'}}>
      <div style={{font: `800 38px ${SANS}`, color: AMBER, letterSpacing: 3}}>LIGHT COMING BACK OUT</div>
      <div style={{display: 'flex', gap: 30}}>
        {col('OVER SKIN', 0.9, 0.5, 'rgb(200,150,130)')}
        {col('OVER A VEIN', 0.9 - 0.36 * drop, 0.5 - 0.04 * drop, vein)}
      </div>
      <div style={{font: `800 46px ${SANS}`, color: '#fff', letterSpacing: 2, opacity: ramp(t, T.eye - 0.2, T.eye + 0.2)}}>LESS RED → LOOKS <span style={{color: BLUE}}>BLUE</span></div>
    </div>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const s = stateAt(t);
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const veinTop = V(0.9, ARM.ry * 0.985, 0), veinEnd = V(ARM.x1 + 0.01, VEIN.y, 0);
  return (
    <AbsoluteFill style={{background: '#0a0605'}}>
      <Finish fr={fr} bloom={0.8}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.003, far: 80}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <Tag t={t} p={veinTop} o={ramp(t, 0.1, 0.5) * (1 - ramp(t, T.never + 0.2, T.never + 0.5))} text="LOOKS BLUE" color={BLUE} dx={-120} dy={300} />
      <Tag t={t} p={veinEnd} o={ramp(t, T.never + 0.7, T.never + 1.0) * (1 - ramp(t, T.myth, T.myth + 0.3))} text="IS RED" color={RED} dx={-80} dy={330} />
      <Tag t={t} p={V(2.0, 0.74 + 0.62 * s.drop + 0.1, 0)} o={ramp(t, T.myth + 0.8, T.myth + 1.1) * (1 - ramp(t, T.air - 0.05, T.air + 0.1))} text="BLUE INSIDE?" color={BLUE} dx={-150} dy={240} />
      <Tag t={t} p={V(2.0, 0.74 + 0.62 * s.drop + 0.1, 0)} o={ramp(t, T.air + 0.1, T.air + 0.4) * (1 - ramp(t, T.nope - 0.1, T.nope + 0.2))} text="RED IN AIR?" color={RED} dx={-150} dy={240} />
      <Card o={ramp(t, T.myth, T.myth + 0.3) * (1 - ramp(t, T.nope + 0.5, T.nope + 0.8))} text="THE MYTH" color={GREY} strike={ramp(t, T.nope, T.nope + 0.3)} />
      <Card o={ramp(t, T.whole + 0.2, T.whole + 0.5) * (1 - ramp(t, T.full - 0.3, T.full))} text="INSIDE A VEIN" color={RED} />
      <Oxygen t={t} />
      <Card o={ramp(t, T.red - 0.1, T.red + 0.2) * (1 - ramp(t, T.blue - 0.3, T.blue))} text="RED LIGHT: GOES DEEP" color={REDLIGHT} y={1500} />
      <Card o={ramp(t, T.blue - 0.1, T.blue + 0.2) * (1 - ramp(t, T.above - 0.4, T.above - 0.1))} text="BLUE LIGHT: STAYS SHALLOW" color={BLUE} y={1500} />
      <Tag t={t} p={veinEnd} o={ramp(t, T.soaks, T.soaks + 0.3) * (1 - ramp(t, T.blue - 0.2, T.blue + 0.1))} text="SOAKED UP" color={RED} dx={170} dy={-250} />
      <Meters t={t} />
      <Tag t={t} p={V(1.4, VEIN.y + VEIN.r, 0)} o={ramp(t, T.every + 0.6, T.every + 0.9)} text="STILL RED" color={RED} dx={-40} dy={300} />
      <div style={{position: 'absolute', left: 540, top: 1500, transform: `translate(-50%,-50%) scale(${0.85 + 0.15 * ramp(t, T.busted - 0.1, T.busted + 0.3)})`,
        opacity: ramp(t, T.busted - 0.1, T.busted + 0.2), textAlign: 'center', font: `800 108px ${SANS}`, color: AMBER, letterSpacing: -1,
        textShadow: `${shadow}, 0 0 40px ${AMBER}66`, whiteSpace: 'nowrap', lineHeight: 1}}>
        MYTH BUSTED
      </div>
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
