import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, WHITE, BLUE, ramp, shot, AXY, RIM, R_TOP, CARD, LINES, FALL0} from './timeline';
import {project} from './cam';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// a label tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number; size?: number}> = ({t, p, o, text, color, dx, dy, size = 46}) => {
  if (o <= 0.01) return null;
  const a = project(t, p); if (a.behind) return null;
  const bx = a.x + dx, by = a.y + dy, len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 7, top: a.y - 7, width: 14, height: 14, borderRadius: 7, background: color, opacity: o, boxShadow: `0 0 10px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 12px', opacity: o,
        font: `800 ${size}px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap', letterSpacing: 2}}>{text}</div>
    </>
  );
};
const Card: React.FC<{o: number; text: string; color: string; y?: number; x?: number; solid?: boolean; size?: number}> = ({o, text, color, y = 1560, x = 540, solid, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 36px', borderRadius: 40, background: solid ? `${color}e6` : 'rgba(8,7,6,0.72)', border: `2px solid ${color}99`,
    font: `800 ${size}px ${SANS}`, color: solid ? '#1a1206' : color, letterSpacing: 3, textShadow: solid ? 'none' : `0 0 20px ${color}66`, whiteSpace: 'nowrap'}}>{text}</div>
);
// the guess: two choices with a pause ring; on "stays in" STAYS IN lights gold and POURS OUT is struck
const Choices: React.FC<{t: number}> = ({t}) => {
  const o = ramp(t, T.pause - 0.05, T.pause + 0.3) * (1 - ramp(t, T.why - 0.4, T.why - 0.1));
  if (o <= 0.01) return null;
  const ans = ramp(t, T.stays - 0.03, T.stays + 0.25);
  const ring = Math.max(0, Math.min(1, (t - T.pause) / (T.stays - T.pause)));
  const chip = (label: string, i: number, win: boolean) => (
    <div key={label} style={{padding: '16px 34px', borderRadius: 36, font: `800 50px ${SANS}`, letterSpacing: 2, textAlign: 'center',
      transform: `translateY(${(1 - ramp(t, T.pause + i * 0.12, T.pause + 0.3 + i * 0.12)) * 30}px) scale(${win ? 1 + 0.12 * ans : 1})`,
      background: win && ans > 0 ? `rgba(255,200,97,${0.92 * ans})` : 'rgba(8,7,6,0.72)',
      color: win && ans > 0.5 ? '#1a1206' : (ans > 0 && !win ? '#77736d' : WHITE),
      border: `2px solid ${win && ans > 0 ? GOLD : 'rgba(255,210,122,0.45)'}`, boxShadow: win && ans > 0 ? `0 0 ${40 * ans}px ${GOLD}aa` : 'none',
      textDecoration: ans > 0.5 && !win ? 'line-through' : 'none'}}>{label}</div>
  );
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1450, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22, opacity: o}}>
      {ans < 0.99 && (
        <div style={{display: 'flex', alignItems: 'center', gap: 20, opacity: 1 - ans}}>
          <svg width="74" height="74" viewBox="0 0 74 74"><circle cx="37" cy="37" r="32" fill="rgba(8,7,6,0.7)" stroke="rgba(255,210,122,0.3)" strokeWidth="5" />
            <circle cx="37" cy="37" r="32" fill="none" stroke={GOLD} strokeWidth="5" strokeDasharray={`${201 * (1 - ring)} 201`} transform="rotate(-90 37 37)" />
            <rect x="26" y="24" width="8" height="26" rx="2" fill={GOLD} /><rect x="40" y="24" width="8" height="26" rx="2" fill={GOLD} /></svg>
          <div style={{font: `800 64px ${SANS}`, color: GOLD, letterSpacing: 3, textShadow: shadow}}>YOUR GUESS?</div>
        </div>)}
      <div style={{display: 'flex', flexDirection: 'row', gap: 22}}>{[chip('POURS OUT', 0, false), chip('STAYS IN', 1, true)]}</div>
    </div>
  );
};
// a vertical arrow at a screen point
const Arrow: React.FC<{x: number; y: number; len: number; up: boolean; o: number; color: string; w: number; label: string; sub: string; side: 1 | -1}> = ({x, y, len, up, o, color, w, label, sub, side}) => {
  if (o <= 0.01) return null;
  const L = len * o, top = up ? y - L : y;
  return (
    <>
      <div style={{position: 'absolute', left: x - w / 2, top: up ? top + w * 0.9 : top, width: w, height: Math.max(0, L - w * 0.9), borderRadius: w / 3, background: color, boxShadow: `0 0 18px ${color}`, opacity: 0.95}} />
      <div style={{position: 'absolute', left: x - w * 1.3, top: up ? top : y + L - w * 1.4, width: 0, height: 0, borderLeft: `${w * 1.3}px solid transparent`, borderRight: `${w * 1.3}px solid transparent`,
        ...(up ? {borderBottom: `${w * 1.4}px solid ${color}`} : {borderTop: `${w * 1.4}px solid ${color}`}), filter: `drop-shadow(0 0 10px ${color})`}} />
      <div style={{position: 'absolute', left: side > 0 ? x + w * 1.6 + 10 : undefined, right: side < 0 ? 1080 - x + w * 1.6 + 10 : undefined, top: up ? y - L * 0.6 : y + L * 0.45, transform: 'translateY(-50%)', opacity: o, textAlign: side > 0 ? 'left' : 'right'}}>
        <div style={{font: `800 46px ${SANS}`, color, textShadow: shadow, letterSpacing: 2, whiteSpace: 'nowrap'}}>{label}</div>
        <div style={{font: `800 60px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap'}}>{sub}</div>
      </div>
    </>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const s = shot(t);
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const rimUp = V(R_TOP, AXY + RIM, 0), cardDown = V(0, AXY - RIM - 0.002, 0);
  const cardP = project(t, cardDown), waterP = project(t, V(0, AXY, 0));
  const arrO = ramp(t, T.here + 0.4, T.here + 0.9) * (1 - ramp(t, T.edge - 0.3, T.edge - 0.1));
  const air100 = ramp(t, T.hundred - 0.1, T.hundred + 0.6);
  return (
    <AbsoluteFill style={{background: '#060505'}}>
      <Finish fr={fr} bloom={0.5}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 30, near: 0.005, far: 50}} gl={{antialias: true}} dpr={1} shadows>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>

      {s === 'hook' && <>
        <Tag t={t} p={V(0, AXY, 0.03)} o={ramp(t, 0.3, 0.7)} text="FULL OF WATER" color={BLUE} dx={40} dy={-400} size={40} />
        <Card o={ramp(t, 1.4, 1.8)} text="DOES IT POUR OUT?" color={GOLD} y={1560} size={60} />
      </>}
      {s === 'set' && <>
        <Card o={ramp(t, T.fill, T.fill + 0.2) * (1 - ramp(t, T.pause - 0.3, T.pause - 0.05))} text={t < T.card ? 'HOW TO: 1. FILL IT' : t < T.flip ? 'HOW TO: 2. ADD A CARD' : 'HOW TO: 3. FLIP IT'} color={WHITE} y={1720} size={40} />
        <Tag t={t} p={rimUp} o={ramp(t, T.top, T.top + 0.3) * (1 - ramp(t, T.card - 0.2, T.card))} text="TO THE BRIM" color={BLUE} dx={-150} dy={-200} />
        <Tag t={t} p={V(-0.03, AXY + RIM + 0.002, 0.03)} o={ramp(t, T.card + 0.2, T.card + 0.4) * (1 - ramp(t, T.flip, T.flip + 0.3))} text="A CARD" color={WHITE} dx={-120} dy={-200} />
        <Card o={ramp(t, T.stays + 0.6, T.stays + 0.9) * (1 - ramp(t, T.why - 0.3, T.why - 0.1))} text="SHAKE IT: NOTHING FALLS" color={WHITE} y={1700} size={42} />
      </>}
      {s === 'air' && <>
        <Card o={ramp(t, T.why + 0.4, T.why + 0.8) * (1 - ramp(t, T.here - 0.4, T.here - 0.1))} text="AIR (DRAWN AS GOLD SPECKS)" color={GOLD} y={1560} size={42} />
        <Card o={ramp(t, T.always, T.always + 0.3) * (1 - ramp(t, T.here - 0.4, T.here - 0.1))} text="PUSHING ON EVERYTHING" color={GOLD} y={1680} size={48} />
        <Arrow x={cardP.x - 30} y={cardP.y + 25 + (160 + 300 * air100) * arrO} len={160 + 300 * air100} up={true} o={arrO} color={GOLD} w={26 + 18 * air100} label="AIR PUSH" sub={air100 > 0.5 ? '~100×' : ''} side={-1} />
        <Arrow x={waterP.x} y={waterP.y - 150} len={80} up={false} o={ramp(t, T.down - 0.2, T.down + 0.15) * arrO} color={BLUE} w={20} label="WATER'S WEIGHT" sub="1×" side={-1} />
      </>}
      {s === 'edge' && <>
        <Tag t={t} p={V(-R_TOP + 0.0005, AXY - RIM - 0.0005, 0)} o={ramp(t, T.skin - 0.1, T.skin + 0.25)} text="WATER SKIN" color={BLUE} dx={40} dy={330} size={50} />
        <Card o={ramp(t, T.edge, T.edge + 0.25) * (1 - ramp(t, T.skin + 0.2, T.skin + 0.4))} text="THE RIM, UP CLOSE" color={WHITE} y={1560} size={46} />
        <Card o={ramp(t, T.skin + 0.4, T.skin + 0.65)} text={t < T.sneak ? 'IT SEALS THE EDGE' : "AIR CAN'T GET IN"} color={t < T.sneak ? BLUE : GOLD} y={1560} size={50} />
      </>}
      {s === 'end' && <>
        <Card o={ramp(t, T.bubble + 0.7, T.bubble + 1.0) * (1 - ramp(t, FALL0() - 0.2, FALL0()))} text="EDGE LIFTED: AIR GETS IN" color={GOLD} y={1600} size={46} />
        <div style={{position: 'absolute', left: 540, top: 1560, transform: `translate(-50%,-50%) scale(${0.88 + 0.12 * ramp(t, T.sink - 0.1, T.sink + 0.35)})`,
          opacity: ramp(t, T.sink - 0.1, T.sink + 0.25), textAlign: 'center', padding: '24px 50px', borderRadius: 30, background: 'rgba(8,7,6,0.75)', border: `3px solid ${GOLD}aa`}}>
          <div style={{font: `800 88px ${SANS}`, color: AMBER, letterSpacing: -1, textShadow: `0 0 40px ${AMBER}66`, lineHeight: 1.0}}>TRY IT</div>
          <div style={{font: `800 46px ${SANS}`, color: WHITE, letterSpacing: 4, marginTop: 10}}>OVER A SINK</div>
        </div>
      </>}

      <Choices t={t} />
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={GOLD} font={SANS} scrim="0,0,0" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
void CARD;
