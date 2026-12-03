import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, GREY, ICE, OLIVE, HOT, ramp} from './timeline';
import {stateAt} from './state';
import {project} from './cam';
import {GRID} from './tiles';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const win = (t: number, a: number, b: number, fi = 0.3, fo = 0.3) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));

// a label tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number}> = ({t, p, o, text, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const a = project(t, p), bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 8, top: a.y - 8, width: 16, height: 16, borderRadius: 8, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o,
        font: `800 54px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap'}}>{text}</div>
    </>
  );
};
const Card: React.FC<{o: number; children: React.ReactNode; color: string; y?: number; strike?: number; dim?: boolean}> = ({o, children, color, y = 1560, strike = 0, dim}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '16px 36px', borderRadius: 40, background: dim ? 'rgba(12,8,6,0.72)' : `${color}e0`, border: `2px solid ${color}88`,
    font: `800 50px ${SANS}`, color: dim ? color : '#160c06', letterSpacing: 2, textShadow: dim ? `0 0 20px ${color}44` : 'none', whiteSpace: 'nowrap'}}>
    <span style={{position: 'relative'}}>{children}
      {strike > 0 && <span style={{position: 'absolute', left: -12, top: '50%', height: 8, width: `calc((100% + 24px) * ${strike})`, background: HOT, boxShadow: `0 0 12px ${HOT}`, transform: 'rotate(-4deg)'}} />}
    </span>
  </div>
);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const s = stateAt(t);
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const head = V(0.1, 1.68, 0.05);
  const headTiles = V(GRID.cx - 0.25, GRID.cy + 0.48, GRID.z);
  return (
    <AbsoluteFill style={{background: '#0b0705'}}>
      <Finish fr={fr} bloom={0.7}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.01, far: 60}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      {/* l01: the hat is on, the heat keeps pouring from everywhere else */}
      <Card o={win(t, T.most - 0.1, T.myth + 0.05)} color={AMBER}>HAT ON · STILL LEAKING</Card>
      {/* l02: the claim */}
      <Card o={win(t, T.myth + 0.1, T.but + 0.7)} color={GREY} dim strike={ramp(t, T.but, T.but + 0.35)}>ARMY GUIDE: <span style={{color: '#fff'}}>40–45%</span> FROM THE HEAD</Card>
      {/* l03-l04: the tiles */}
      <Tag t={t} p={headTiles} o={win(t, T.skin - 0.3, T.where + 0.2)} text="HEAD" color={GOLD} dx={-60} dy={-120} />
      <Card o={win(t, T.but + 0.7, T.skin - 0.1)} color={GREY} dim>100 TILES = ALL YOUR SKIN</Card>
      <Card o={win(t, T.skin - 0.1, T.heat4 - 0.25)} color={GOLD}>HEAD: UNDER 10% OF YOUR SKIN</Card>
      <Card o={win(t, T.heat4 - 0.3, T.where + 0.1)} color={AMBER}>HEAD: UNDER 10% OF YOUR HEAT</Card>
      {/* l05: so where did 40-45% come from? */}
      <Card o={win(t, T.where + 0.1, T.fifties + 0.1)} color={GREY} dim>40–45%<span style={{color: GOLD}}> ?</span></Card>
      {/* l06-l07: the test */}
      <Card o={win(t, T.fifties + 0.1, T.nohats - 0.1)} color={ICE} dim>1950s ARMY COLD TEST</Card>
      <Card o={win(t, T.nohats - 0.05, T.bare + 0.1)} color={HOT}>THICK SUIT · NO HAT</Card>
      {/* l08: the only way out */}
      <Card o={win(t, T.bare - 0.1, T.mostHeat - 0.3)} color={HOT} y={1700}>HEAT CAMERA VIEW</Card>
      <Tag t={t} p={head} o={win(t, T.bare + 0.3, T.shorts - 0.3)} text="ONLY BARE SKIN" color={AMBER} dx={-90} dy={-200} />
      <Card o={win(t, T.mostHeat - 0.3, T.shorts - 0.2)} color={AMBER}>SO MOST HEAT LEFT HERE</Card>
      {/* l09: shorts */}
      <Card o={win(t, T.shorts + 0.1, T.legs - 0.1)} color={GREY} dim y={1700}>NOW: COAT, NO HAT, SHORTS</Card>
      <Card o={win(t, T.legs - 0.1, T.wear + 0.1)} color={AMBER} y={1700}>BARE LEGS: ~1/3 OF YOUR SKIN</Card>
      <Card o={win(t, T.wear + 0.1, T.zip + 1.0)} color={AMBER} y={1700}>{t < T.zip ? 'HAT ON' : 'HAT ON + COVER UP'}</Card>
      <Tag t={t} p={head} o={win(t, T.legs + 0.6, T.wear + 0.2)} text="HEAD" color={GREY} dx={170} dy={90} />
      {/* payoff */}
      <div style={{position: 'absolute', left: 540, top: 1580, transform: `translate(-50%,-50%) scale(${0.85 + 0.15 * s.busted})`,
        opacity: s.busted, textAlign: 'center', font: `800 108px ${SANS}`, color: AMBER, letterSpacing: -1,
        textShadow: `${shadow}, 0 0 40px ${AMBER}66`, whiteSpace: 'nowrap', lineHeight: 1}}>MYTH BUSTED</div>
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
