import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile, delayRender} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas, settle} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, RED, ramp, win} from './timeline';
import {project, shotOf} from './cam';
import {G, G_R, X2, PAIR_DX} from './world';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const useEarth = () => {
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  const [handle] = useState(() => delayRender('earth texture'));
  useEffect(() => {
    new THREE.TextureLoader().loadAsync(staticFile('earth_day.jpg')).then((d) => {
      d.colorSpace = THREE.SRGBColorSpace; d.anisotropy = 8; setTex(d); settle(handle);
    });
  }, [handle]);
  return tex;
};

// a name tag tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; sub?: string; color: string; dx: number; dy: number}> = ({t, p, o, text, sub, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const a = project(t, p), bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 7, top: a.y - 7, width: 14, height: 14, borderRadius: 7, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: 'translate(-50%,-50%)', padding: '8px 26px', borderRadius: 30, background: 'rgba(12,8,6,0.8)', border: `2px solid ${color}88`, opacity: o, textAlign: 'center'}}>
        <div style={{font: `800 50px ${SANS}`, color, whiteSpace: 'nowrap', lineHeight: 1.1}}>{text}</div>
        {sub && <div style={{font: `700 30px ${SANS}`, color: '#f3e6d2', letterSpacing: 3, whiteSpace: 'nowrap'}}>{sub}</div>}
      </div>
    </>
  );
};
const Card: React.FC<{o: number; children: React.ReactNode; color: string; y?: number; dim?: boolean; size?: number}> = ({o, children, color, y = 1560, dim, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '16px 36px', borderRadius: 40, background: dim ? 'rgba(12,8,6,0.75)' : `${color}e0`, border: `2px solid ${color}88`,
    font: `800 ${size}px ${SANS}`, color: dim ? color : '#160c06', letterSpacing: 2, textShadow: dim ? `0 0 20px ${color}44` : 'none', whiteSpace: 'nowrap', textAlign: 'center'}}>{children}</div>
);

// the day ring round the globe: one full turn = 24 hours; one flush = a hairline at the top, shown in a magnifier
const DayRing: React.FC<{t: number}> = ({t}) => {
  const o = win(t, T.day - 0.1, T.so - 0.05, 0.25, 0.3);
  if (o <= 0.01) return null;
  const c = project(t, G), e = project(t, G.clone().add(new THREE.Vector3(G_R, 0, 0)));
  const R = Math.abs(e.x - c.x) * 1.16, draw = ramp(t, T.day, T.day + 1.1);
  const L = 2 * Math.PI * R;
  const mag = ramp(t, T.slow - 0.1, T.slow + 0.4);
  const top = {x: c.x, y: c.y - R};
  const M = {x: c.x, y: c.y + 40}, MR = 130;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: o}}>
      <defs><filter id="gl"><feGaussianBlur stdDeviation="5" /></filter></defs>
      <circle cx={c.x} cy={c.y} r={R} fill="none" stroke={AMBER} strokeOpacity={0.22} strokeWidth={14} />
      <circle cx={c.x} cy={c.y} r={R} fill="none" stroke={AMBER} strokeWidth={10} strokeDasharray={`${L * draw} ${L}`} transform={`rotate(-90 ${c.x} ${c.y})`} strokeLinecap="round" />
      <circle cx={c.x} cy={c.y} r={R} fill="none" stroke={AMBER} strokeWidth={10} filter="url(#gl)" strokeDasharray={`${L * draw} ${L}`} transform={`rotate(-90 ${c.x} ${c.y})`} opacity={0.7} />
      {/* the flush: a gold hairline at 12 o'clock */}
      <line x1={top.x} y1={top.y - 16} x2={top.x} y2={top.y + 16} stroke={GOLD} strokeWidth={2} opacity={mag} />
      {mag > 0.01 && <g opacity={mag}>
        <line x1={top.x} y1={top.y - 18} x2={M.x} y2={M.y + MR} stroke={GOLD} strokeWidth={3} strokeDasharray="8 8" />
        <circle cx={M.x} cy={M.y} r={MR} fill="rgba(12,8,6,0.88)" stroke={GOLD} strokeWidth={5} />
        {/* inside the magnifier: the ring 200x bigger, still only a hair of gold */}
        <path d={`M ${M.x - MR} ${M.y + 30} Q ${M.x} ${M.y + 10} ${M.x + MR} ${M.y + 30}`} stroke={AMBER} strokeOpacity={0.35} strokeWidth={26} fill="none" />
        <line x1={M.x} y1={M.y - 8} x2={M.x} y2={M.y + 52} stroke={GOLD} strokeWidth={3} />
        <circle cx={M.x} cy={M.y - 14} r={5} fill={GOLD} />
      </g>}
    </svg>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const earth = useEarth();
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const shot = shotOf(t);
  const ringC = project(t, G), ringE = project(t, G.clone().add(new THREE.Vector3(G_R, 0, 0)));
  return (
    <AbsoluteFill style={{background: '#0b0705'}}>
      <Finish fr={fr} bloom={0.55}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 40, near: 0.02, far: 300}} gl={{antialias: true}} dpr={1}>
            {earth && <Scene t={t} earth={earth} />}
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      {/* l01 hook */}
      <Card o={win(t, 0.6, T.people - 0.05)} color={AMBER} dim size={52}>NORTH OR SOUTH?</Card>
      {/* l02 the myth */}
      <Card o={win(t, T.people + 0.15, T.real - 0.05, 0.25, 0.2)} color={RED} dim size={46}>MYTH: SOUTH SWIRLS BACKWARDS</Card>
      <Card o={win(t, T.spins - 0.05, T.real + 0.4, 0.2, 0.2)} color={AMBER} dim y={1700}>EARTH SPINS</Card>
      {/* l03 storms */}
      <Card o={win(t, T.real, T.but - 0.05, 0.2, 0.2)} color={GOLD} y={1560}>REAL FOR STORMS</Card>
      <Card o={win(t, T.hundreds - 0.05, T.but - 0.05, 0.2, 0.2)} color={AMBER} dim y={1690} size={44}>HUNDREDS OF MILES WIDE</Card>
      {/* l04 the number */}
      <Card o={win(t, T.but + 0.1, T.slow - 0.05, 0.2, 0.2)} color={GOLD} y={1560} size={46}>1 FLUSH ≈ 4 SECONDS</Card>
      <Card o={win(t, T.day, T.slow - 0.05, 0.2, 0.2)} color={AMBER} dim y={1690} size={46}>1 TURN = 24 HOURS</Card>
      <DayRing t={t} />
      {/* l05 */}
      {(() => { const o = win(t, T.slow + 0.2, T.so - 0.05, 0.25, 0.2); return o > 0.01 && <div style={{position: 'absolute', left: 540, top: ringC.y + 40 + 190, transform: 'translate(-50%,-50%)', opacity: o,
        font: `800 40px ${SANS}`, color: GOLD, whiteSpace: 'nowrap', padding: '10px 26px', borderRadius: 30, background: 'rgba(12,8,6,0.85)'}}>ONE FLUSH ≈ 1/20,000 OF A TURN</div>; })()}
      <Card o={win(t, T.steer - 0.1, T.so - 0.05, 0.2, 0.2)} color={RED} dim y={1600} size={50}>TOO SLOW TO STEER</Card>
      {/* l06 the rim */}
      <Tag t={t} p={new THREE.Vector3(-0.113, 0.381, 0.141)} o={shot === 'C' ? win(t, T.holes, T.same - 0.05, 0.2, 0.2) : 0} text="RIM HOLES" color={GOLD} dx={170} dy={-250} />
      <Card o={win(t, T.shoot + 0.1, T.same - 0.05, 0.2, 0.2)} color={GOLD} y={1600}>ANGLED JETS = SPIN</Card>
      {/* l07 the pair */}
      <Tag t={t} p={new THREE.Vector3(X2.x - PAIR_DX, 0.7, -0.25)} o={shot === 'D' ? ramp(t, T.sydney - 0.1, T.sydney + 0.25) : 0} text="SYDNEY" sub="SOUTH" color={AMBER} dx={-10} dy={-120} />
      <Tag t={t} p={new THREE.Vector3(X2.x + PAIR_DX, 0.7, -0.25)} o={shot === 'D' ? ramp(t, T.seattle - 0.1, T.seattle + 0.25) : 0} text="SEATTLE" sub="NORTH" color={AMBER} dx={10} dy={-120} />
      <Card o={win(t, T.sameSwirl - 0.05, T.end - 0.05, 0.2, 0.2)} color={GOLD} size={60}>SAME SWIRL</Card>
      {/* l08 */}
      <Card o={win(t, T.end + 0.05, T.care2 - 0.05, 0.2, 0.15)} color={RED} dim>DOWN UNDER?</Card>
      <Card o={win(t, T.care2, DUR_S + 1)} color={GOLD} size={64}>MYTH BUSTED</Card>
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
