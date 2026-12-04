import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, WHITE, H, TL, ramp, tauF, tauD, yAt, xFired, AIR_B, AIR_LAG, DROP_X, DROP_Z, shot} from './timeline';
import {project, View} from './cam';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// Caption sense units, checked word for word against words.json at load. Gold = the race and its answer.
import {LINES} from './lines';

// a label tied to a world point by a short leader; oy = the view's top on screen
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number; view?: View; size?: number}> = ({t, p, o, text, color, dx, dy, view = 'main', size = 50}) => {
  if (o <= 0.01) return null;
  const q = project(t, p, view); if (q.behind) return null;
  const oy = view === 'bot' ? 960 : 0, a = {x: q.x, y: q.y + oy}, bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 12px', opacity: o,
        font: `800 ${size}px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap', letterSpacing: 2}}>{text}</div>
    </>
  );
};
const Card: React.FC<{o: number; text: string; color: string; y?: number; x?: number; solid?: boolean; size?: number}> = ({o, text, color, y = 1480, x = 540, solid, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 36px', borderRadius: 40, background: solid ? `${color}e6` : 'rgba(8,7,6,0.7)', border: `2px solid ${color}99`,
    font: `800 ${size}px ${SANS}`, color: solid ? '#1a1206' : color, letterSpacing: 3, textShadow: solid ? 'none' : `0 0 20px ${color}66`, whiteSpace: 'nowrap'}}>{text}</div>
);
// the guess: three choices; "lots of people" lift DROPPED; at the touchdown TIE lights gold
const Choices: React.FC<{t: number}> = ({t}) => {
  const o = ramp(t, T.pause - 0.05, T.pause + 0.3) * (1 - ramp(t, T.gravity - 0.4, T.gravity - 0.1));
  if (o <= 0.01) return null;
  const ans = ramp(t, T.land - 0.03, T.land + 0.25), lots = ramp(t, T.lots, T.lots + 0.3) * (1 - ans);
  const ring = Math.max(0, Math.min(1, (t - T.pause) / (T.lots - T.pause)));
  const split = t >= T.split;
  const chip = (label: string, i: number, win: boolean, crowd: boolean) => (
    <div key={label} style={{padding: '14px 28px', borderRadius: 34, font: `800 44px ${SANS}`, letterSpacing: 2, textAlign: 'center',
      transform: `translateY(${(1 - ramp(t, T.pause + i * 0.12, T.pause + 0.3 + i * 0.12)) * 30}px) scale(${win ? 1 + 0.12 * ans : 1 + (crowd ? 0.08 * lots : 0)})`,
      background: win && ans > 0 ? `rgba(255,200,97,${0.92 * ans})` : crowd && lots > 0 ? `rgba(242,230,216,${0.2 * lots})` : 'rgba(8,7,6,0.72)',
      color: win && ans > 0.5 ? '#1a1206' : (ans > 0 && !win ? '#77736d' : WHITE),
      border: `2px solid ${win && ans > 0 ? GOLD : crowd && lots > 0.5 ? WHITE : 'rgba(255,210,122,0.45)'}`, boxShadow: win && ans > 0 ? `0 0 ${40 * ans}px ${GOLD}aa` : 'none',
      textDecoration: ans > 0.5 && !win ? 'line-through' : 'none'}}>{label}{crowd && lots > 0.01 && <div style={{font: `700 24px ${SANS}`, letterSpacing: 2, opacity: lots, color: WHITE}}>MOST COMMON PICK</div>}</div>
  );
  return (
    <div style={{position: 'absolute', ...(split ? {right: 50, top: 960, transform: 'translateY(-50%)'} : {left: 0, right: 0, top: 1380}),
      display: 'flex', flexDirection: 'column', alignItems: split ? 'stretch' : 'center', gap: 20, opacity: o}}>
      {!split && (
        <div style={{display: 'flex', alignItems: 'center', gap: 20}}>
          <svg width="74" height="74" viewBox="0 0 74 74"><circle cx="37" cy="37" r="32" fill="rgba(8,7,6,0.7)" stroke="rgba(255,210,122,0.3)" strokeWidth="5" />
            <circle cx="37" cy="37" r="32" fill="none" stroke={GOLD} strokeWidth="5" strokeDasharray={`${201 * (1 - ring)} 201`} transform="rotate(-90 37 37)" />
            <rect x="26" y="24" width="8" height="26" rx="2" fill={GOLD} /><rect x="40" y="24" width="8" height="26" rx="2" fill={GOLD} /></svg>
          <div style={{font: `800 64px ${SANS}`, color: GOLD, letterSpacing: 3, textShadow: shadow}}>YOUR GUESS?</div>
        </div>)}
      <div style={{display: 'flex', flexDirection: split ? 'column' : 'row', gap: 16}}>{[chip('FIRED', 0, false, false), chip('DROPPED', 1, false, true), chip('TIE', 2, true, false)]}</div>
    </div>
  );
};
// an arrow from a bullet (screen px), for gravity (down) and the sideways speed (right)
const Arrow: React.FC<{x: number; y: number; dx: number; dy: number; o: number; color: string; label: string; lx: number; ly: number}> = ({x, y, dx, dy, o, color, label, lx, ly}) => {
  if (o <= 0.01) return null;
  const len = Math.hypot(dx, dy) * o, ang = Math.atan2(dy, dx) * 180 / Math.PI;
  return (
    <>
      <div style={{position: 'absolute', left: x, top: y - 5, width: len, height: 10, borderRadius: 5, background: color, transformOrigin: '0 50%', transform: `rotate(${ang}deg)`, boxShadow: `0 0 14px ${color}`}}>
        <div style={{position: 'absolute', right: -16, top: -12, width: 0, height: 0, borderLeft: `30px solid ${color}`, borderTop: '17px solid transparent', borderBottom: '17px solid transparent'}} />
      </div>
      <div style={{position: 'absolute', left: x + lx, top: y + ly, transform: 'translate(0,-50%)', font: `800 40px ${SANS}`, color, textShadow: shadow, letterSpacing: 2, opacity: o, whiteSpace: 'nowrap'}}>{label}</div>
    </>
  );
};

const Panels: React.FC<{t: number}> = ({t}) => (
  <>
    {(['top', 'bot'] as View[]).map((v) => (
      <div key={v} style={{position: 'absolute', left: 0, top: v === 'top' ? 0 : 960, width: 1080, height: 960, overflow: 'hidden'}}>
        <ThreeCanvas width={1080} height={960} camera={{fov: 34, near: 0.02, far: 2500}} gl={{antialias: true}} dpr={1} shadows>
          <Scene t={t} view={v} />
        </ThreeCanvas>
      </div>))}
    <div style={{position: 'absolute', left: 0, right: 0, top: 957, height: 6, background: '#0b0907', boxShadow: `0 0 0 1px ${AMBER}55`}} />
  </>
);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const s = shot(t), splitLike = s === 'split' || s === 'end';
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const tau = tauF(t), y = yAt(tau), yd = yAt(tauD(t)), xf = xFired(tau);
  const fired = t >= T.fire;
  // shot a overlays
  const tagsA = ramp(t, 0.2, 0.6) * (1 - ramp(t, T.fire + 0.6, T.fire + 1.0));
  const heightO = ramp(t, T.same, T.same + 0.4) * (1 - ramp(t, T.falls, T.falls + 0.4));
  const mz = project(t, V(0.0, H, 0), 'main'), db = project(t, V(DROP_X, H, DROP_Z), 'main');
  const floorD = project(t, V(DROP_X + 0.07, 0, DROP_Z), 'main'), topD = project(t, V(DROP_X + 0.07, H, DROP_Z), 'main');
  // split overlays: the bullets' screen rows (identical in both panels by construction)
  const pt = project(t, V(xf, y, 0), 'top'), pb = project(t, V(DROP_X, yd, DROP_Z), 'bot');
  const gravO = ramp(t, T.gravity + 0.3, T.gravity + 0.6) * (1 - ramp(t, T.look - 0.4, T.look - 0.2));
  const levelO = ramp(t, T.look + 0.2, T.look + 0.5) * (1 - ramp(t, T.half - 0.2, T.half));
  const sameO = ramp(t, T.land - 0.03, T.land + 0.2) * (1 - ramp(t, T.gravity - 0.4, T.gravity - 0.1));
  return (
    <AbsoluteFill style={{background: '#05070c'}}>
      <Finish fr={fr} bloom={0.5}>
        <AbsoluteFill>
          {splitLike ? <Panels t={t} /> : (
            <ThreeCanvas width={1080} height={1920} camera={{fov: 36, near: 0.02, far: 2500}} gl={{antialias: true}} dpr={1} shadows>
              <Scene t={t} view="main" />
            </ThreeCanvas>)}
        </AbsoluteFill>
      </Finish>

      {s === 'a' && <>
        <Tag t={t} p={V(0.0, H, 0)} o={tagsA} text="BULLET 1: FIRED" color={WHITE} dx={40} dy={170} />
        <Tag t={t} p={V(DROP_X, H - 0.01, DROP_Z)} o={tagsA * (fired ? 1 - ramp(t, T.fire, T.fire + 0.3) : 1)} text="BULLET 2: DROPPED" color={WHITE} dx={-40} dy={300} />
        {heightO > 0.01 && <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: heightO}}>
          <line x1={mz.x} y1={mz.y} x2={db.x} y2={db.y} stroke={GOLD} strokeWidth={5} strokeDasharray="14 10" style={{filter: `drop-shadow(0 0 6px ${GOLD})`}} />
          <line x1={floorD.x + 40} y1={floorD.y} x2={topD.x + 40} y2={topD.y} stroke={GOLD} strokeWidth={6} />
          <line x1={floorD.x + 20} y1={floorD.y} x2={floorD.x + 60} y2={floorD.y} stroke={GOLD} strokeWidth={6} />
          <line x1={topD.x + 20} y1={topD.y} x2={topD.x + 60} y2={topD.y} stroke={GOLD} strokeWidth={6} />
          <text x={topD.x + 70} y={(topD.y + floorD.y) / 2} fill={GOLD} style={{font: `800 64px ${SANS}`}}>1.5 m</text>
        </svg>}
        <Card o={heightO * (1 - ramp(t, T.fire - 0.25, T.fire))} text="SAME HEIGHT · SAME MOMENT" color={GOLD} y={1560} />
        <Card o={ramp(t, T.fire, T.fire + 0.2) * (1 - ramp(t, T.pause - 0.3, T.pause))} text="FIRED: ~900 m/s →" color={GOLD} y={1560} />
        <Card o={ramp(t, T.falls, T.falls + 0.25) * (1 - ramp(t, T.pause - 0.3, T.pause))} text="DROPPED: JUST FALLS ↓" color={WHITE} y={1680} />
        <Tag t={t} p={V(DROP_X, yd - 0.01, DROP_Z)} o={ramp(t, T.pause + 0.4, T.pause + 0.8) * (1 - ramp(t, T.split - 0.3, T.split))} text="FROZEN MID-FALL" color={WHITE} dx={-40} dy={200} size={42} />
        <Card o={ramp(t, T.pause, T.pause + 0.2) * (1 - ramp(t, T.split - 0.2, T.split))} text={`MEANWHILE THE FIRED ONE IS ${Math.round(xFired(tau))} m AWAY`} color={WHITE} y={1700} size={38} />
      </>}

      {splitLike && <>
        <Tag t={t} p={V(xf, y, 0)} view="top" o={(1 - ramp(t, T.tie - 0.2, T.tie)) * (1 - gravO)} text="FIRED" color={WHITE} dx={110} dy={-30} size={44} />
        <Tag t={t} p={V(DROP_X, yd, DROP_Z)} view="bot" o={1} text="DROPPED" color={WHITE} dx={110} dy={-30} size={44} />
        <Card o={sameO} text="SAME FRAME" color={GOLD} y={1180} x={420} />
        <Card o={ramp(t, T.gravity - 0.2, T.gravity + 0.1) * (1 - ramp(t, T.half - 0.2, T.half))} text="REPLAY · SLOW MOTION" color={WHITE} y={1880} x={770} size={32} />
        {/* gravity: the same gold arrow on both; the fired one also has its sideways speed */}
        <Arrow x={pt.x} y={pt.y} dx={0} dy={Math.max(20, Math.min(150, 880 - pt.y))} o={gravO} color={GOLD} label="GRAVITY" lx={30} ly={40} />
        <Arrow x={pb.x} y={pb.y + 960} dx={0} dy={Math.max(20, Math.min(150, 880 - pb.y))} o={gravO} color={GOLD} label="GRAVITY" lx={30} ly={40} />
        <Arrow x={pt.x + 40} y={pt.y} dx={260} dy={0} o={ramp(t, T.sideways, T.sideways + 0.3) * gravO} color={WHITE} label="SIDEWAYS: ~900 m/s" lx={40} ly={-50} />
        {/* the level line: same row in both panels, with the same height readout */}
        {levelO > 0.01 && [pt.y, pb.y + 960].map((yy, i) => (
          <React.Fragment key={i}>
            <div style={{position: 'absolute', left: 0, right: 0, top: yy - 2, height: 4, background: GOLD, opacity: levelO, boxShadow: `0 0 16px ${GOLD}`}} />
            <div style={{position: 'absolute', right: 50, top: yy - 70, font: `800 52px ${SANS}`, color: GOLD, textShadow: shadow, opacity: levelO}}>{y.toFixed(2)} m</div>
          </React.Fragment>))}
        <Card o={levelO * ramp(t, T.look + 0.8, T.look + 1.1)} text="SAME HEIGHT, EVERY MOMENT" color={GOLD} y={960} />
        {s === 'end' && <>
          <Card o={ramp(t, T.air + 0.2, T.air + 0.5) * (1 - ramp(t, T.without - 0.3, T.without - 0.1))} text={t < AIR_B + AIR_LAG ? 'REPLAY WITH AIR' : 'WITH AIR: FIRED ONE ~0.04 s LATER'} color={WHITE} y={1250} size={38} />
          <Card o={ramp(t, T.without - 0.1, T.without + 0.2) * (1 - ramp(t, T.tie - 0.3, T.tie - 0.1))} text="REPLAY WITHOUT AIR" color={GOLD} y={1250} size={38} />
          <div style={{position: 'absolute', left: 540, top: 1250, transform: `translate(-50%,-50%) scale(${0.88 + 0.12 * ramp(t, T.tie - 0.1, T.tie + 0.35)})`,
            opacity: ramp(t, T.tie - 0.1, T.tie + 0.25), textAlign: 'center', padding: '24px 50px', borderRadius: 30, background: 'rgba(8,7,6,0.75)', border: `3px solid ${GOLD}aa`}}>
            <div style={{font: `800 104px ${SANS}`, color: AMBER, letterSpacing: -1, textShadow: `0 0 40px ${AMBER}66`, lineHeight: 1.0}}>PERFECT TIE</div>
            <div style={{font: `800 40px ${SANS}`, color: WHITE, letterSpacing: 4, marginTop: 10}}>WITHOUT AIR</div>
          </div>
        </>}
      </>}

      {s === 'range' && <>
        <Tag t={t} p={V(500, 2.0, -2.3)} o={ramp(t, T.km - 0.1, T.km + 0.25)} text="~500 m (NO AIR)" color={GOLD} dx={-40} dy={-200} />
        <Tag t={t} p={V(DROP_X, y, DROP_Z)} o={ramp(t, T.half + 0.2, T.half + 0.5)} text="DROPPED" color={WHITE} dx={60} dy={-160} />
        <Tag t={t} p={V(xf, y, 0)} o={ramp(t, T.half + 0.7, T.half + 0.9) * (1 - ramp(t, T.km - 0.3, T.km))} text="FIRED" color={GOLD} dx={60} dy={-120} />
        <Card o={ramp(t, T.half + 0.2, T.half + 0.5)} text={`${tau.toFixed(2)} s AFTER THE SHOT`} color={GOLD} y={1650} size={64} />
        <Card o={ramp(t, T.still + 0.1, T.still + 0.3)} text="BOTH LAND AT 0.55 s" color={GOLD} y={1780} size={44} />
      </>}

      <Choices t={t} />
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={GOLD} font={SANS} scrim="0,0,0" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
