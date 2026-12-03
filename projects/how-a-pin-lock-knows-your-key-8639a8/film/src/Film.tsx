import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, RED, ramp} from './timeline';
import {project} from './cam';
import {XS, TOPS, R, L, PX0, CH, DEPTH, pinAt} from './lock';
const GREY = '#9A958F';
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

const Ruler: React.FC<{t: number}> = ({t}) => {
  const o = ramp(t, 0.15, 0.6) * (1 - ramp(t, T.inside - 0.1, T.inside + 0.25));
  if (o <= 0.01) return null;
  return (<>{XS.map((x, i) => {
    const a = project(t, V(x + 0.2, TOPS[i], 0.06)), b = project(t, V(x + 0.2, R, 0.06)), n = project(t, V(x, -0.62, 0.06));
    const k = ramp(t, 0.3 + i * 0.16, 0.6 + i * 0.16) * o;
    return (<React.Fragment key={i}>
      <div style={{position: 'absolute', left: a.x - 2, top: b.y, width: 4, height: (a.y - b.y) * k, background: AMBER, boxShadow: `0 0 10px ${AMBER}`, opacity: o}} />
      {[a, b].map((p, j) => <div key={j} style={{position: 'absolute', left: p.x - 12, top: p.y - 2, width: 24, height: 4, background: AMBER, opacity: k}} />)}
      <div style={{position: 'absolute', left: n.x, top: n.y, transform: 'translate(-50%,0)', font: `800 54px ${SANS}`, color: AMBER, textShadow: shadow, opacity: k}}>{DEPTH[i]}</div>
    </React.Fragment>);
  })}
  {(() => { const p = project(t, V(0, -0.62, 0.06)); return <div style={{position: 'absolute', left: 540, top: p.y + 72, transform: 'translate(-50%,0)', font: `800 34px ${SANS}`, letterSpacing: 4, color: '#F2E6D8', textShadow: shadow, opacity: o * ramp(t, 0.9, 1.3)}}>CUT DEPTHS</div>; })()}
  </>);
};
const Count: React.FC<{t: number}> = ({t}) => {
  const o = ramp(t, T.ten - 0.1, T.ten + 0.2);
  if (o <= 0.01) return null;
  const big = ramp(t, T.hundred - 0.1, T.hundred + 0.25);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1290, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, opacity: o}}>
      <div style={{display: 'flex', gap: 14, font: `800 58px ${SANS}`, color: '#F2E6D8', textShadow: shadow, opacity: 1 - 0.45 * big}}>
        {XS.map((_, i) => { const k = ramp(t, T.ten + i * 0.22, T.ten + i * 0.22 + 0.15);
          return <span key={i} style={{opacity: k, transform: `translateY(${(1 - k) * 16}px)`}}>{i ? <span style={{color: GREY, marginRight: 14}}>×</span> : null}10</span>; })}
      </div>
      <div style={{font: `800 150px ${SANS}`, color: AMBER, letterSpacing: -2, lineHeight: 1, opacity: big, transform: `scale(${0.8 + 0.2 * big})`, textShadow: `${shadow}, 0 0 40px ${AMBER}66`}}>100,000</div>
      <div style={{font: `800 50px ${SANS}`, color: '#fff', letterSpacing: 4, opacity: ramp(t, T.hundred + 0.5, T.hundred + 0.8), textShadow: shadow}}>POSSIBLE KEYS</div>
    </div>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const p2 = pinAt(t, 2), p1 = pinAt(t, 1), p3 = pinAt(t, 3);
  const lab = ramp(t, T.stack + 0.3, T.stack + 0.6) * (1 - ramp(t, T.bottom - 0.2, T.bottom + 0.1));
  return (
    <AbsoluteFill style={{background: '#0b0806'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.05, far: 100}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <Ruler t={t} />
      <Card o={ramp(t, 0, 0.01) * (1 - ramp(t, T.inside - 0.1, T.inside + 0.2))} text="5 PINS. 1 KEY." color={AMBER} y={1490} />
      <Tag t={t} p={V(0.1, (CH + p2.drvTop) / 2, 0)} o={lab * ramp(t, T.spring - 0.1, T.spring + 0.2)} text="SPRING" color="#C9D2DC" dx={130} dy={40} />
      <Tag t={t} p={V(0.1, (p2.drvBot + p2.drvTop) / 2, 0)} o={lab} text="TOP PIN" color="#C9D2DC" dx={200} dy={40} />
      <Tag t={t} p={V(-0.1, (p2.keyBot + p2.keyTop) / 2, 0)} o={lab} text="BOTTOM PIN" color={AMBER} dx={170} dy={170} />
      <Tag t={t} p={V(PX0 + 0.55, R, 0.47)} o={ramp(t, T.shear + 0.1, T.shear + 0.4) * (1 - ramp(t, T.turns - 0.2, T.turns + 0.1))} text="SHEAR LINE" color={AMBER} dx={40} dy={360} />
      <Card o={ramp(t, T.turn + 0.1, T.turn + 0.4) * (1 - ramp(t, T.stack - 0.3, T.stack))} text="JAMMED" color={GREY} y={1470} />
      <Card o={ramp(t, T.wrong - 0.05, T.wrong + 0.25) * (1 - ramp(t, T.five - 0.3, T.five))} text="WRONG KEY" color={RED} y={1470} />
      <Tag t={t} p={V(XS[1], p1.keyTop, 0)} o={ramp(t, T.high, T.high + 0.25) * (1 - ramp(t, T.five - 0.3, T.five))} text="TOO HIGH" color={RED} dx={40} dy={-210} />
      <Tag t={t} p={V(XS[3], p3.keyTop, 0)} o={ramp(t, T.low, T.low + 0.25) * (1 - ramp(t, T.five - 0.3, T.five))} text="TOO LOW" color={RED} dx={60} dy={-300} />
      <Count t={t} />
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="11,8,6" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
