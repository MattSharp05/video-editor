import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, CUT1, DUR_S, AMBER, GOLD, HOT, GREY, COLD, ramp} from './timeline';
import {stateAt} from './state';
import {project, swPos, BULB_A, WALL, bulbB} from './cam';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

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
        font: `800 ${size}px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap'}}>{text}</div>
    </>
  );
};
// a floating mark right above a world point (no leader)
const Mark: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; size?: number; dy?: number}> = ({t, p, o, text, color, size = 72, dy = -70}) => {
  if (o <= 0.01) return null;
  const a = project(t, p);
  return <div style={{position: 'absolute', left: a.x, top: a.y + dy, transform: `translate(-50%,-50%) scale(${0.7 + 0.3 * o})`, opacity: o,
    font: `800 ${size}px ${SANS}`, color, textShadow: `${shadow}, 0 0 20px ${color}88`}}>{text}</div>;
};
const Card: React.FC<{o: number; text: React.ReactNode; color: string; y?: number; size?: number}> = ({o, text, color, y = 1500, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 34px', borderRadius: 40, background: color === GREY ? 'rgba(12,8,6,0.7)' : `${color}e6`, border: `2px solid ${color}88`,
    font: `800 ${size}px ${SANS}`, color: color === GREY ? '#E8E0D6' : '#1a0e05', letterSpacing: 3, whiteSpace: 'nowrap', boxShadow: `0 0 30px ${color}44`}}>
    {text}
  </div>
);
// the pause beat: a ring that empties over the pause, with the countdown inside
const Pause: React.FC<{t: number}> = ({t}) => {
  const a = T.pause, b = T.got - 0.15;
  const o = ramp(t, a - 0.1, a + 0.2) * (1 - ramp(t, b, b + 0.25));
  if (o <= 0.01) return null;
  const p = Math.min(1, Math.max(0, (t - a) / (b - a))), n = Math.max(1, 3 - Math.floor(p * 3));
  const R = 120, C = 2 * Math.PI * R;
  return (
    <div style={{position: 'absolute', left: 540, top: 1380, transform: 'translate(-50%,-50%)', opacity: o, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18}}>
      <svg width={300} height={300} viewBox="0 0 300 300">
        <circle cx={150} cy={150} r={R + 18} fill="rgba(10,6,5,0.75)" />
        <circle cx={150} cy={150} r={R} fill="none" stroke="rgba(255,179,71,0.2)" strokeWidth={14} />
        <circle cx={150} cy={150} r={R} fill="none" stroke={AMBER} strokeWidth={14} strokeLinecap="round" strokeDasharray={C} strokeDashoffset={C * p} transform="rotate(-90 150 150)" style={{filter: `drop-shadow(0 0 10px ${AMBER})`}} />
        <text x={150} y={150} textAnchor="middle" dominantBaseline="central" style={{font: `800 140px ${SANS}`, fill: '#fff'}}>{n}</text>
      </svg>
      <div style={{font: `800 60px ${SANS}`, color: AMBER, letterSpacing: 4, textShadow: shadow}}>PAUSE &amp; GUESS</div>
    </div>
  );
};
// five minutes on a clock face: a sweep runs 0:00 -> 5:00 while switch 1 is on
const Timer: React.FC<{t: number}> = ({t}) => {
  const s = stateAt(t);
  const o = ramp(t, T.wait - 0.1, T.wait + 0.2) * (1 - ramp(t, T.open - 0.3, T.open));
  if (o <= 0.01) return null;
  const sec = Math.round(s.timer * 300), mm = Math.floor(sec / 60), ss = sec % 60;
  const ang = s.timer * 360;
  return (
    <div style={{position: 'absolute', left: 540, top: 1480, transform: 'translate(-50%,-50%)', opacity: o, display: 'flex', alignItems: 'center', gap: 30,
      padding: '22px 40px', borderRadius: 40, background: 'rgba(10,6,5,0.8)', border: `2px solid ${HOT}66`}}>
      <svg width={130} height={130} viewBox="0 0 130 130">
        <circle cx={65} cy={65} r={56} fill="none" stroke="rgba(255,255,255,0.25)" strokeWidth={6} />
        <path d={`M65 65 L65 9 A56 56 0 ${ang > 180 ? 1 : 0} 1 ${65 + 56 * Math.sin(ang * Math.PI / 180)} ${65 - 56 * Math.cos(ang * Math.PI / 180)} Z`} fill={`${HOT}cc`} />
        <line x1={65} y1={65} x2={65 + 50 * Math.sin(ang * Math.PI / 180)} y2={65 - 50 * Math.cos(ang * Math.PI / 180)} stroke="#fff" strokeWidth={6} strokeLinecap="round" />
      </svg>
      <div style={{display: 'flex', flexDirection: 'column'}}>
        <div style={{font: `800 96px ${SANS}`, color: '#fff', fontVariantNumeric: 'tabular-nums', lineHeight: 1}}>{mm}:{String(ss).padStart(2, '0')}</div>
        <div style={{font: `800 36px ${SANS}`, color: HOT, letterSpacing: 3}}>{s.timer > 0.98 ? 'BULB GETS HOT' : 'WAITING 5 MIN'}</div>
      </div>
    </div>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const s = stateAt(t);
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const sh0 = t < CUT1, sh1 = t >= CUT1;
  const door = V((WALL.doorX0 + WALL.doorX1) / 2, 1.5, WALL.z + 0.05);
  const qO = ramp(t, T.which, T.which + 0.3) * (1 - ramp(t, T.pause + 0.2, T.pause + 0.5));
  return (
    <AbsoluteFill style={{background: '#0a0605'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 40, near: 0.02, far: 80}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      {sh0 && <>
        <Tag t={t} p={BULB_A.clone().add(V(0, 0.05, 0))} o={ramp(t, T.bulb, T.bulb + 0.3) * (1 - ramp(t, T.out - 0.3, T.out))} text="1 BULB" color={AMBER} dx={170} dy={60} />
        <Tag t={t} p={swPos(0).add(V(0, 0.08, 0))} o={ramp(t, 0.2, 0.5) * (1 - ramp(t, T.out - 0.3, T.out))} text="3 SWITCHES" color={GOLD} dx={60} dy={240} size={50} />
        <Tag t={t} p={BULB_A.clone().add(V(0, 0.0, 0))} o={ramp(t, T.hangs + 0.3, T.hangs + 0.6) * (1 - ramp(t, T.closed + 0.2, T.closed + 0.5))} text="BULB INSIDE" color={AMBER} dx={150} dy={220} size={48} />
        <Card o={ramp(t, T.once, T.once + 0.3) * (1 - ramp(t, T.which - 0.2, T.which + 0.1))} text="OPEN THE DOOR ONCE" color={AMBER} y={1560} />
        <Mark t={t} p={door} o={ramp(t, T.once + 0.1, T.once + 0.4) * (1 - ramp(t, T.which - 0.2, T.which + 0.1))} text="1×" color={AMBER} size={110} dy={-40} />
        {[0, 1, 2].map((k) => <Mark key={k} t={t} p={swPos(k)} o={ramp(t, T.which + k * 0.12, T.which + 0.3 + k * 0.12) * (1 - ramp(t, T.pause + 0.2, T.pause + 0.5))} text="?" color={AMBER} size={qO > 0 ? 96 : 96} dy={-150} />)}
        <Pause t={t} />
        <Mark t={t} p={swPos(0)} o={ramp(t, T.one + 0.25, T.one + 0.5) * (1 - ramp(t, T.off + 0.2, T.off + 0.4))} text="ON" color={AMBER} size={64} dy={-150} />
        <Mark t={t} p={swPos(0)} o={ramp(t, T.off + 0.25, T.off + 0.5) * (1 - ramp(t, T.open - 0.2, T.open + 0.1))} text="OFF" color="#F2E9DC" size={56} dy={-150} />
        <Mark t={t} p={swPos(1)} o={ramp(t, T.two + 0.05, T.two + 0.3) * (1 - ramp(t, T.open - 0.2, T.open + 0.1))} text="ON" color={AMBER} size={64} dy={-150} />
        <Timer t={t} />
      </>}
      {sh1 && <>
        <Tag t={t} p={bulbB(2).add(V(0.05, 0.05, 0))} o={Math.max(ramp(t, T.bon + 0.3, T.bon + 0.6) * (1 - ramp(t, T.boff - 0.5, T.boff - 0.2)), ramp(t, T.eyes + 0.4, T.eyes + 0.7))} text="ON = SWITCH 2" color={AMBER} dx={-90} dy={150} size={48} />
        <Tag t={t} p={bulbB(1).add(V(0.05, 0.05, 0))} o={Math.max(ramp(t, T.warm + 0.1, T.warm + 0.4) * (1 - ramp(t, T.cold - 0.5, T.cold - 0.2)), ramp(t, T.eyes + 0.4, T.eyes + 0.7))} text="WARM = SWITCH 1" color={HOT} dx={-90} dy={150} size={48} />
        <Tag t={t} p={bulbB(0).add(V(0.05, 0.05, 0))} o={ramp(t, T.cold + 0.3, T.cold + 0.6)} text="COLD = SWITCH 3" color={COLD} dx={-90} dy={150} size={48} />
        <Card o={ramp(t, CUT1 + 0.15, CUT1 + 0.4) * (1 - ramp(t, T.warm + 0.4, T.warm + 0.7))} text="3 ROOMS YOU MIGHT FIND" color={GREY} y={1790} size={44} />
        <Card o={ramp(t, T.eyes, T.eyes + 0.3) * (1 - ramp(t, T.hand - 0.2, T.hand + 0.1))} text="EYES: LIGHT" color={AMBER} y={1790} />
        <Card o={ramp(t, T.hand, T.hand + 0.3)} text="HAND: HEAT" color={HOT} y={1790} />
      </>}
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
