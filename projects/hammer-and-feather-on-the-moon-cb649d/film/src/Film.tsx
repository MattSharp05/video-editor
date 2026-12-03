import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene, HX, FX} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, AIR, GREY, ramp, tauAt, moonY, GM, TAU_LAND, earthFall, world} from './timeline';
import {project} from './cam';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// Caption sense units, checked word for word against words.json at load. Gold = the race and its answer, blue = air.
const A = '#8EC9FF';
const LINES = [
  `On the [Moon,]`, `a [hammer] and a [feather] race.`, `Who [wins?]`,
  `The hammer is [thousands] of times [heavier.]`,
  `Drop them at the same time.`, `[Pause,] and make your [guess.]`,
  `On [Earth,] the feather [loses.]`, `[Air|${A}] pushes up on it`, `and slows it down.`,
  `But the Moon has almost [no] [air.|${A}]`, `Nothing holds the feather back.`,
  `And gravity speeds up everything [the] [same,]`, `heavy or light.`,
  `So they hit the ground [together.]`, `It's a [tie!]`,
  `In [1971,]`, `astronaut David Scott tried this`, `on the Moon, on camera.`,
  `He said [Galileo] was [right.]`,
];

// a label tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number; size?: number}> = ({t, p, o, text, color, dx, dy, size = 54}) => {
  if (o <= 0.01) return null;
  const a = project(t, p), bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 7, top: a.y - 7, width: 14, height: 14, borderRadius: 7, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 12px', opacity: o,
        font: `800 ${size}px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap', letterSpacing: 2}}>{text}</div>
    </>
  );
};
const Card: React.FC<{o: number; text: string; color: string; y?: number; solid?: boolean}> = ({o, text, color, y = 1480, solid}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 36px', borderRadius: 40, background: solid ? `${color}e6` : 'rgba(8,7,6,0.66)', border: `2px solid ${color}99`,
    font: `800 50px ${SANS}`, color: solid ? '#1a1206' : color, letterSpacing: 4, textShadow: solid ? 'none' : `0 0 20px ${color}66`, whiteSpace: 'nowrap'}}>{text}</div>
);
// the guess: three choices; at the tie the answer lights gold
const Choices: React.FC<{t: number}> = ({t}) => {
  const o = ramp(t, T.pause - 0.05, T.pause + 0.3) * (1 - ramp(t, T.earth - 0.15, T.earth)) + ramp(t, T.tie - 0.1, T.tie + 0.25) * (1 - ramp(t, T.y1971 - 0.3, T.y1971));
  if (o <= 0.01) return null;
  const ans = ramp(t, T.tie - 0.05, T.tie + 0.25);
  const ring = Math.max(0, Math.min(1, (t - T.pause) / (T.earth - T.pause)));
  const chip = (label: string, i: number, win: boolean) => (
    <div key={label} style={{padding: '16px 30px', borderRadius: 34, font: `800 46px ${SANS}`, letterSpacing: 2,
      transform: `translateY(${(1 - ramp(t, T.pause + i * 0.12, T.pause + 0.3 + i * 0.12)) * 30 * (t < T.earth ? 1 : 0)}px) scale(${win ? 1 + 0.12 * ans : 1})`,
      background: win && ans > 0 ? `rgba(255,200,97,${0.92 * ans})` : 'rgba(8,7,6,0.7)', color: win && ans > 0.5 ? '#1a1206' : (ans > 0 && !win ? '#77736d' : '#F2E6D8'),
      border: `2px solid ${win && ans > 0 ? GOLD : 'rgba(255,210,122,0.45)'}`, boxShadow: win && ans > 0 ? `0 0 ${40 * ans}px ${GOLD}aa` : 'none',
      textDecoration: ans > 0.5 && !win ? 'line-through' : 'none'}}>{label}</div>
  );
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1390, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26, opacity: o}}>
      {t < T.earth && (
        <div style={{display: 'flex', alignItems: 'center', gap: 20}}>
          <svg width="74" height="74" viewBox="0 0 74 74"><circle cx="37" cy="37" r="32" fill="rgba(8,7,6,0.7)" stroke="rgba(255,210,122,0.3)" strokeWidth="5" />
            <circle cx="37" cy="37" r="32" fill="none" stroke={GOLD} strokeWidth="5" strokeDasharray={`${201 * (1 - ring)} 201`} transform="rotate(-90 37 37)" />
            <rect x="26" y="24" width="8" height="26" rx="2" fill={GOLD} /><rect x="40" y="24" width="8" height="26" rx="2" fill={GOLD} /></svg>
          <div style={{font: `800 64px ${SANS}`, color: GOLD, letterSpacing: 3, textShadow: shadow}}>YOUR GUESS?</div>
        </div>)}
      <div style={{display: 'flex', gap: 18}}>{[chip('HAMMER', 0, false), chip('FEATHER', 1, false), chip('TIE', 2, true)]}</div>
    </div>
  );
};
// speed under each object: the same number for both
const Speed: React.FC<{t: number}> = ({t}) => {
  const o = ramp(t, T.gravity - 0.1, T.gravity + 0.3) * (1 - ramp(t, T.land + 0.1, T.land + 0.4));
  if (o <= 0.01) return null;
  const v = GM * tauAt(t), w = 300 * v / (GM * TAU_LAND);
  const bar = (label: string) => (
    <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
      <div style={{width: 210, font: `800 38px ${SANS}`, color: '#F2E6D8', textAlign: 'right', letterSpacing: 2}}>{label}</div>
      <div style={{width: 300, height: 30, borderRadius: 15, background: 'rgba(255,255,255,0.08)', border: '2px solid rgba(255,210,122,0.3)'}}>
        <div style={{width: w, height: '100%', borderRadius: 15, background: GOLD, boxShadow: `0 0 16px ${GOLD}`}} /></div>
      <div style={{width: 200, font: `800 40px ${SANS}`, color: GOLD}}>{v.toFixed(1)} m/s</div>
    </div>
  );
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1500, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, opacity: o}}>
      <div style={{padding: '22px 30px', borderRadius: 32, background: 'rgba(8,7,6,0.72)', border: '2px solid rgba(255,210,122,0.35)', display: 'flex', flexDirection: 'column', gap: 14}}>
        <div style={{font: `800 36px ${SANS}`, color: AMBER, letterSpacing: 4, textAlign: 'center'}}>FALLING SPEED</div>
        {bar('HAMMER')}{bar('FEATHER')}
      </div>
    </div>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const W = world(t);
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const tau = tauAt(t), my = moonY(tau), ef = earthFall(t);
  const preY = 1.6;
  const tags = ramp(t, 0.25, 0.7) * (1 - ramp(t, T.drop - 0.3, T.drop));
  const heavy = ramp(t, T.heavier - 0.15, T.heavier + 0.2);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.02, far: 300}} gl={{antialias: true}} dpr={1} shadows>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      {/* shot A: who is racing */}
      <Tag t={t} p={V(HX - 0.12, preY + 0.04, 0)} o={tags} text={heavy > 0.5 ? 'HEAVY' : 'HAMMER'} color={heavy > 0.5 ? GOLD : '#F2E6D8'} dx={20} dy={250} />
      <Tag t={t} p={V(FX + 0.06, preY + 0.02, 0)} o={tags} text={heavy > 0.5 ? 'LIGHT' : 'FEATHER'} color={heavy > 0.5 ? GOLD : '#F2E6D8'} dx={-20} dy={250} />
      <Card o={ramp(t, T.hammer + 0.2, T.hammer + 0.5) * (1 - ramp(t, T.drop - 0.3, T.drop))} text="1,000s OF TIMES HEAVIER" color={GOLD} />
      <Card o={ramp(t, T.drop - 0.1, T.drop + 0.2) * (1 - ramp(t, T.pause - 0.2, T.pause))} text="SAME HEIGHT · SAME MOMENT" color={GOLD} />
      <Choices t={t} />
      {/* shot B: Earth */}
      {W === 'earth' && <>
        <Card o={ramp(t, T.earth, T.earth + 0.25) * (1 - ramp(t, T.air - 0.3, T.air))} text="ON EARTH" color="#ffffff" y={1560} />
        <Tag t={t} p={V(FX + ef.sway, ef.fy + 0.05, 0)} o={ramp(t, T.air - 0.1, T.air + 0.3)} text="AIR PUSHES UP" color={AIR} dx={-70} dy={260} />
        <Tag t={t} p={V(HX - 0.12, 0.05, 0)} o={ef.hy === 0 ? ramp(t, T.earth + 0.95, T.earth + 1.2) * (1 - ramp(t, T.air - 0.2, T.air)) : 0} text="HAMMER WINS" color="#ffffff" dx={40} dy={-300} />
      </>}
      {/* shot C: the Moon again */}
      {W === 'moon' && t >= T.moon && <>
        <Card o={ramp(t, T.moon, T.moon + 0.25) * (1 - ramp(t, T.noAir - 0.2, T.noAir))} text="ON THE MOON" color="#ffffff" />
        <Card o={ramp(t, T.noAir - 0.05, T.noAir + 0.25) * (1 - ramp(t, T.gravity - 0.3, T.gravity - 0.05))} text="NO AIR · NO PUSH" color={AIR} />
        <Speed t={t} />
        <Tag t={t} p={V(0, 0.02, 0.03)} o={ramp(t, T.land - 0.05, T.land + 0.2) * (1 - ramp(t, T.tie - 0.2, T.tie))} text="SAME FRAME" color={GOLD} dx={30} dy={-430} />
        <Card o={ramp(t, T.y1971 + 0.1, T.y1971 + 0.4) * (1 - ramp(t, T.galileo - 0.3, T.galileo))} text="APOLLO 15 · 1971" color={GOLD} y={1330} />
        <Card o={ramp(t, T.scott - 0.05, T.scott + 0.3) * (1 - ramp(t, T.galileo - 0.3, T.galileo))} text="ASTRONAUT DAVID SCOTT" color="#ffffff" y={1440} />
        <div style={{position: 'absolute', left: 540, top: 1250, transform: `translate(-50%,-50%) scale(${0.88 + 0.12 * ramp(t, T.galileo - 0.1, T.galileo + 0.35)})`,
          opacity: ramp(t, T.galileo - 0.1, T.galileo + 0.25), textAlign: 'center', font: `800 96px ${SANS}`, color: AMBER, letterSpacing: -1,
          textShadow: `${shadow}, 0 0 40px ${AMBER}66`, lineHeight: 1.05}}>GALILEO<br />WAS RIGHT</div>
      </>}
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={GOLD} font={SANS} scrim="0,0,0" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
