import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile, random} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, CYAN, HEAT, ramp, shotAt} from './timeline';
import * as W from './world';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// a label tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: React.ReactNode; color: string; dx: number; dy: number; size?: number}> = ({t, p, o, text, color, dx, dy, size = 52}) => {
  if (o <= 0.01) return null;
  const a = W.project(t, p), bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 7, top: a.y - 7, width: 14, height: 14, borderRadius: 7, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o,
        font: `800 ${size}px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap', letterSpacing: 1}}>{text}</div>
    </>
  );
};
const Chip: React.FC<{o: number; children: React.ReactNode; color: string; x?: number; y: number; size?: number}> = ({o, children, color, x = 540, y, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 34px', borderRadius: 40, background: 'rgba(10,7,6,0.7)', border: `2px solid ${color}99`, boxShadow: `0 0 26px ${color}33`,
    font: `800 ${size}px ${SANS}`, color, letterSpacing: 3, whiteSpace: 'nowrap', textShadow: `0 0 18px ${color}55`}}>{children}</div>
);

// l01: a small "lb" unit tag on the probe's side peels off and drifts away
const PeelTag: React.FC<{t: number}> = ({t}) => {
  if (shotAt(t).name !== 'probe') return null;
  const a = W.project(t, V(-0.2, 0.05, 0.36)), k = ramp(t, T.mixup - 0.05, T.l02 - 0.2);
  const o = ramp(t, 0.3, 0.7) * (1 - ramp(t, T.l02 - 0.6, T.l02 - 0.15));
  return <div style={{position: 'absolute', left: a.x - 130 * k, top: a.y + 420 * k * k - 40 * k, transform: `translate(-50%,-50%) rotate(${-8 - 75 * k}deg) scale(${1 - 0.25 * k})`, opacity: o,
    padding: '8px 22px', borderRadius: 10, background: `${AMBER}ee`, font: `800 64px ${SANS}`, color: '#1a0e04', boxShadow: `0 0 30px ${AMBER}aa`}}>lb</div>;
};

// l04-l05: two teams' screens; each puff becomes a card "1 lb"; the cards cross over and become "1 N"
const Teams: React.FC<{t: number}> = ({t}) => {
  const sh = shotAt(t); if (sh.name !== 'teams') return null;
  const o = ramp(t, T.l04 - 0.1, T.l04 + 0.3);
  const cross = (i: number) => ramp(t, T.newtons - 0.5 + i * 0.18, T.newtons + 0.3 + i * 0.18);
  const born = [T.l04 + 0.5, T.pounds - 0.2, T.pounds + 0.7];
  const panel = (x: number, color: string, title: string, sub: string, lit: number) => (
    <div style={{position: 'absolute', left: x, top: 1190, width: 430, height: 540, borderRadius: 34, background: 'rgba(8,10,16,0.72)', border: `3px solid ${color}${lit > 0.5 ? 'ee' : '66'}`,
      boxShadow: `0 0 ${10 + 30 * lit}px ${color}55, inset 0 2px 0 rgba(255,255,255,0.12)`, backdropFilter: 'blur(6px)', opacity: o}}>
      <div style={{padding: '26px 30px 0', font: `800 36px ${SANS}`, color, letterSpacing: 3}}>{title}</div>
      <div style={{padding: '4px 30px', font: `700 34px ${SANS}`, color: '#e4ddd4'}}>{sub}</div>
    </div>
  );
  return (
    <>
      {panel(50, AMBER, 'TEAM 1', 'spacecraft software', 1 - cross(2))}
      {panel(600, CYAN, 'TEAM 2', 'navigation software', cross(0))}
      {born.map((b, i) => {
        const k = ramp(t, b, b + 0.45); if (k <= 0) return null;
        const src = W.project(t, W.chasePos(t)), c = cross(i);
        const x0 = 265, y0 = 1380 + i * 110, x1 = 815;
        const x = (1 - k) * src.x + k * (x0 + (x1 - x0) * c), y = (1 - k) * src.y + k * (y0 - 60 * Math.sin(Math.PI * c));
        const fall = ramp(c, 0.25, 0.9), stamp = ramp(c, 0.7, 1);
        const col = c > 0.6 ? CYAN : AMBER;
        return (
          <div key={i} style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${0.4 + 0.6 * k})`, display: 'flex', alignItems: 'center', gap: 14,
            padding: '12px 26px', borderRadius: 22, background: 'rgba(14,12,10,0.88)', border: `2px solid ${col}`, boxShadow: `0 0 22px ${col}66`}}>
            <div style={{font: `800 58px ${SANS}`, color: '#fff', width: 40, textAlign: 'center'}}>1</div>
            <div style={{position: 'relative', width: 72, height: 60}}>
              <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', borderRadius: 10, background: AMBER, font: `800 44px ${SANS}`, color: '#1a0e04',
                transform: `translate(${30 * fall}px, ${260 * fall * fall}px) rotate(${80 * fall}deg)`, opacity: 1 - ramp(fall, 0.5, 1)}}>lb</div>
              <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', borderRadius: 10, background: CYAN, font: `800 44px ${SANS}`, color: '#03121a',
                transform: `scale(${stamp > 0 ? 1.6 - 0.6 * stamp : 0})`, opacity: stamp}}>N</div>
            </div>
          </div>
        );
      })}
    </>
  );
};

// l11: the price shatters; the one missing step stays
const Cost: React.FC<{t: number}> = ({t}) => {
  if (shotAt(t).name !== 'cost') return null;
  const o = ramp(t, T.l11 - 0.05, T.l11 + 0.3), br = ramp(t, T.lost - 0.05, T.lost + 1.1);
  const s = '$125,000,000';
  return (
    <>
      <div style={{position: 'absolute', left: 0, right: 0, top: 820, display: 'flex', justifyContent: 'center', opacity: o}}>
        {s.split('').map((ch, i) => {
          const dx = (random(`bx${i}`) - 0.5) * 900 * br, dy = (random(`by${i}`) * 700 + 200) * br * br, rot = (random(`br${i}`) - 0.5) * 220 * br;
          return <span key={i} style={{display: 'inline-block', font: `800 124px ${SANS}`, color: GOLD, letterSpacing: -2, transform: `translate(${dx}px,${dy}px) rotate(${rot}deg)`,
            opacity: 1 - ramp(br, 0.5, 1), textShadow: `0 0 40px ${AMBER}88, ${shadow}`}}>{ch}</span>;
        })}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 980, textAlign: 'center', font: `700 40px ${SANS}`, color: '#e8dccb', letterSpacing: 6, opacity: o * (1 - br)}}>THE ORBITER</div>
      <Chip o={ramp(t, T.lost + 0.35, T.lost + 0.65)} color={AMBER} y={1000} size={64}>
        <span style={{color: AMBER}}>lb</span> <span style={{color: '#fff'}}>× 4.45 →</span> <span style={{color: CYAN}}>N</span>
      </Chip>
      <Chip o={ramp(t, T.lost + 0.6, T.lost + 0.9)} color="#e8dccb" y={1130} size={38}>THE STEP NOBODY DID</Chip>
    </>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const sh = shotAt(t);
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const tw = W.twinRise(t);
  const ds = W.driftS(t), rf = W.realFront(t);
  return (
    <AbsoluteFill style={{background: '#050307'}}>
      <Finish fr={fr} bloom={0.8}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.02, far: 3000}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <PeelTag t={t} />
      {sh.name === 'trip' && <>
        <Chip o={ramp(t, T.l02, T.l02 + 0.3)} color={AMBER} y={1560} size={56}>
          <span style={{color: '#e8dccb'}}>1999 · </span>MONTH {Math.max(1, Math.min(9, Math.ceil(9 * ramp(t, T.l02 + 0.2, T.months + 0.6) + 0.001)))}
        </Chip>
        <Tag t={t} p={W.EARTH} o={ramp(t, T.l02 + 0.2, T.l02 + 0.5)} text="EARTH" color="#8fc4ff" dx={70} dy={-110} size={40} />
        <Tag t={t} p={W.MARS_TRIP} o={ramp(t, T.l02 + 0.6, T.l02 + 0.9)} text="MARS" color="#ff9a6a" dx={-60} dy={170} size={40} />
      </>}
      {sh.name === 'chase' && <Tag t={t} p={V(0, -0.02, W.chasePos(t).z - 2.2)} o={ramp(t, T.l03 + 0.2, T.l03 + 0.5)} text="PLANNED COURSE" color={CYAN} dx={-60} dy={-330} size={44} />}
      {sh.name === 'chase' && <Tag t={t} p={W.chasePos(W.PUFFS[0]).add(V(-0.45, -0.25, 0.1))} o={ramp(t, W.PUFFS[0], W.PUFFS[0] + 0.3) * (1 - ramp(t, W.PUFFS[2], W.PUFFS[2] + 0.3))} text="THRUSTER PUFF" color={AMBER} dx={-40} dy={240} size={46} />}
      <Teams t={t} />
      {sh.name === 'cube' && <>
        <Chip o={ramp(t, T.l06 + 0.1, T.l06 + 0.4)} color={AMBER} y={1010} size={48}>1 POUND OF FORCE</Chip>
        <Chip o={ramp(t, T.half + 0.6, T.half + 1.0)} color={CYAN} y={1480} size={52}>= ABOUT 4.5 NEWTONS</Chip>
      </>}
      {sh.name === 'twins' && <>
        <Tag t={t} p={V(W.GHOST_X, tw.ghost + 0.5, 0)} o={ramp(t, T.l07 + 0.2, T.l07 + 0.5)} text="WHAT NAVIGATION THOUGHT" color={CYAN} dx={30} dy={-300} size={38} />
        <Tag t={t} p={V(W.REAL_X, tw.real + 0.5, 0)} o={ramp(t, T.l07 + 0.4, T.l07 + 0.7)} text="REAL" color={AMBER} dx={-150} dy={60} size={44} />
        <Tag t={t} p={V(W.REAL_X, -1.3, 0.1)} o={ramp(t, W.TWIN_PUFF + 0.3, W.TWIN_PUFF + 0.6)} text="REAL PUFF: ×4.5" color={AMBER} dx={-30} dy={170} size={48} />
      </>}
      {sh.name === 'drift' && <>
        <Tag t={t} p={V(W.planX(ds), W.driftY(ds), 0)} o={ramp(t, T.l08 + 0.3, T.l08 + 0.6)} text="PLANNED" color={CYAN} dx={60} dy={140} size={44} />
        <Tag t={t} p={V(W.realX(ds), W.driftY(ds), 0)} o={ramp(t, T.l08 + 0.5, T.l08 + 0.8)} text="REAL" color={AMBER} dx={-70} dy={190} size={44} />
      </>}
      {sh.name === 'limb' && <>
        <Tag t={t} p={V(0, W.limbY(0, W.planAlt(0)), 0)} o={ramp(t, T.l09 + 1.0, T.l09 + 1.4)} text="PLANNED: 226 km" color={CYAN} dx={40} dy={-170} size={48} />
        <Tag t={t} p={V(rf, W.limbY(rf, W.realAlt(rf)), 0)} o={ramp(t, T.dipped, T.dipped + 0.3)} color={AMBER} dx={40} dy={330} size={56}
          text={<>REAL: <span style={{color: rf > -0.6 ? HEAT : AMBER}}>{Math.round(226 - 169 * ramp(t, T.dipped - 0.1, T.l10 - 0.4))} km</span></>} />
      </>}
      {sh.name === 'burn' && <Chip o={ramp(t, T.l10 + 0.1, T.l10 + 0.4)} color={HEAT} y={1520} size={60}>TOO LOW</Chip>}
      <Cost t={t} />
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="5,3,7" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('vo.mp3')} />
    </AbsoluteFill>
  );
};
