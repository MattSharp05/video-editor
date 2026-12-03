import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene, DISC_PANES, R_DISC} from './Scene';
import {WORDS, FPS} from './lib';
import {T, CUT1, CUT2, DUR_S, AMBER, GOLD, HOT, GREY, STAR, ramp} from './timeline';
import {stateAt} from './state';
import {project, WIN, paneCenter, DISC} from './cam';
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
const Card: React.FC<{o: number; text: string; color: string; y?: number; strike?: number}> = ({o, text, color, y = 1480, strike = 0}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 34px', borderRadius: 40, background: color === GREY ? 'rgba(12,8,6,0.66)' : `${color}e0`, border: `2px solid ${color}88`,
    font: `800 50px ${SANS}`, color: color === GREY ? '#D8D2CA' : '#1a0e05', letterSpacing: 3, textShadow: color === GREY ? 'none' : `0 0 14px ${color}`, whiteSpace: 'nowrap'}}>
    <span style={{position: 'relative'}}>{text}
      {strike > 0 && <span style={{position: 'absolute', left: -10, top: '50%', height: 7, width: `calc((100% + 20px) * ${strike})`, background: AMBER, boxShadow: `0 0 12px ${AMBER}`, transform: 'rotate(-4deg)'}} />}
    </span>
  </div>
);
const fmt = (n: number) => Math.round(n).toLocaleString('en-US');
// time running: the years count up on a log scale; the sag stays at zero
const Clock: React.FC<{t: number}> = ({t}) => {
  const s = stateAt(t);
  const o = s.time * (t < CUT1 ? 1 : 0);
  if (o <= 0.01) return null;
  const y = Math.pow(10, 2 + (Math.log10(1.4e10) - 2) * s.years);
  const done = ramp(t, T.billion - 0.1, T.billion + 0.3);
  return (
    <div style={{position: 'absolute', left: 50, right: 50, top: 1300, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, opacity: o,
      padding: '24px 10px', borderRadius: 36, background: 'rgba(10,6,5,0.8)', border: '2px solid rgba(191,212,255,0.35)'}}>
      <div style={{font: `800 36px ${SANS}`, color: STAR, letterSpacing: 4}}>{done > 0.5 ? 'AGE OF THE UNIVERSE' : 'YEARS GO BY'}</div>
      <div style={{font: `800 92px ${SANS}`, color: '#fff', letterSpacing: -1, fontVariantNumeric: 'tabular-nums', textShadow: `0 0 24px ${STAR}88`}}>
        {done > 0.5 ? '14 BILLION' : fmt(y)}<span style={{font: `800 44px ${SANS}`, color: STAR}}> YRS</span>
      </div>
      <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
        <div style={{font: `800 40px ${SANS}`, color: '#F2E6D8', letterSpacing: 2}}>GLASS SAGGED:</div>
        <div style={{font: `800 54px ${SANS}`, color: GOLD, textShadow: `0 0 18px ${GOLD}aa`}}>0 mm</div>
      </div>
    </div>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const s = stateAt(t);
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const edge = (c: number, r: number, up = false) => paneCenter(c, r).clone().add(V(0, (up ? 1 : -1) * WIN.ph / 2, WIN.thick / 2));
  const top = (c: number, r: number) => paneCenter(c, r).clone().add(V(0, WIN.ph / 2, 0));
  const D = (x: number, y: number, z: number) => DISC.clone().add(V(x, y, z));
  // the hook pane's side edge (it slid out and turned its side to the camera): bottom (-1) or top (+1)
  const side = (v: number) => { const o = s.show, y = 1.4 * o; return paneCenter(0, 0).clone().add(V(0.12 * o - (WIN.pw / 2) * Math.cos(y), 0.05 * o + v * WIN.ph / 2, 0.55 * o + (WIN.pw / 2) * Math.sin(y))); };
  const sh0 = t < CUT1, sh1 = t >= CUT1 && t < CUT2, sh2 = t >= CUT2;
  return (
    <AbsoluteFill style={{background: '#0a0605'}}>
      <Finish fr={fr} bloom={0.7}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 40, near: 0.01, far: 80}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      {/* shot 0: the thick bottom, the myth, time */}
      {sh0 && <>
        <Tag t={t} p={side(-1)} o={ramp(t, T.bottom + 0.1, T.bottom + 0.4) * (1 - ramp(t, T.myth - 0.9, T.myth - 0.6))} text="THICK" color={AMBER} dx={-60} dy={240} />
        <Tag t={t} p={side(0.5)} o={ramp(t, T.bottom - 0.3, T.bottom) * (1 - ramp(t, T.myth - 0.9, T.myth - 0.6))} text="THIN" color={GREY} dx={110} dy={40} size={46} />
        <Card o={ramp(t, T.myth, T.myth + 0.3) * (1 - ramp(t, T.nope + 0.5, T.nope + 0.8))} text="MYTH: GLASS FLOWS" color={GREY} strike={ramp(t, T.nope, T.nope + 0.3)} />
        <Card o={ramp(t, T.solid - 0.1, T.solid + 0.2) * (1 - ramp(t, T.room - 0.35, T.room - 0.05))} text="GLASS IS A SOLID" color={AMBER} />
        <Clock t={t} />
        <Tag t={t} p={edge(1, 0)} o={ramp(t, T.why + 0.4, T.why + 0.7)} text="THICK" color={AMBER} dx={-70} dy={250} />
      </>}
      {/* shot 1: the glassmaker's disc */}
      {sh1 && <>
        <Card o={ramp(t, CUT1 + 0.2, CUT1 + 0.5) * (1 - ramp(t, T.spots - 0.3, T.spots))} text="CROWN GLASS: SPUN HOT" color={HOT} y={1520} />
        <Tag t={t} p={D(0, 0, 0.08)} o={s.spots} text="THICK" color={AMBER} dx={-120} dy={330} />
        <Tag t={t} p={D(Math.cos(-0.5) * R_DISC * 0.8, Math.sin(-0.5) * R_DISC * 0.8, 0.02)} o={ramp(t, T.spots + 0.3, T.spots + 0.6) * s.spots} text="THIN" color={GREY} dx={-30} dy={260} size={46} />
        <Card o={ramp(t, T.cut + 0.1, T.cut + 0.4) * (1 - ramp(t, T.uneven - 0.4, T.uneven - 0.1))} text="CUT INTO PANES" color={GOLD} y={1520} />
        {DISC_PANES.slice(2, 4).map((d, k) => {
          const lift = s.lift, p = D(d.x * (1 + 0.35 * lift), d.y * (1 + 0.3 * lift) + WIN.ph / 2 * Math.cos(0.55 * lift), 0.02 + 0.75 * lift + WIN.ph / 2 * Math.sin(0.55 * lift));
          return <Tag key={k} t={t} p={p} o={ramp(t, T.uneven + 0.2, T.uneven + 0.5)} text="THICK" color={AMBER} dx={k ? 40 : -40} dy={300} size={46} />;
        })}
        <Card o={ramp(t, T.uneven, T.uneven + 0.3)} text="EVERY PANE UNEVEN" color={AMBER} y={1520} />
      </>}
      {/* shot 2: back into the frame */}
      {sh2 && <>
        <Card o={ramp(t, CUT2 + 0.3, CUT2 + 0.6) * (1 - ramp(t, T.top - 1.0, T.top - 0.75))} text="THICK EDGE DOWN" color={AMBER} y={1560} />
        <Tag t={t} p={edge(1, 2, true)} o={s.topTag * (1 - ramp(t, T.never - 0.2, T.never + 0.1))} text="THICK" color={AMBER} dx={-60} dy={260} size={50} />
        <Card o={ramp(t, T.top - 0.7, T.top - 0.45) * (1 - ramp(t, T.never - 0.2, T.never + 0.1))} text="SOME: THICK EDGE UP" color={AMBER} y={1560} />
        <div style={{position: 'absolute', left: 540, top: 1500, transform: `translate(-50%,-50%) scale(${0.85 + 0.15 * ramp(t, T.busted - 0.1, T.busted + 0.3)})`,
          opacity: ramp(t, T.busted - 0.1, T.busted + 0.2), textAlign: 'center', font: `800 108px ${SANS}`, color: AMBER, letterSpacing: -1,
          textShadow: `${shadow}, 0 0 40px ${AMBER}66`, whiteSpace: 'nowrap', lineHeight: 1}}>
          MYTH BUSTED
        </div>
      </>}
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
