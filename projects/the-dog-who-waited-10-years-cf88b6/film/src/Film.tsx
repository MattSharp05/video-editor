import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, ICE, BRONZE, GREY, ramp, win} from './timeline';
import {project} from './cam';
import {uenoAt, dogAt} from './world';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// a name tag tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number}> = ({t, p, o, text, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const a = project(t, p), bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 7, top: a.y - 7, width: 14, height: 14, borderRadius: 7, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '6px 22px', borderRadius: 30, background: 'rgba(12,8,6,0.78)', border: `2px solid ${color}88`, opacity: o,
        font: `800 50px ${SANS}`, color, whiteSpace: 'nowrap'}}>{text}</div>
    </>
  );
};
const Card: React.FC<{o: number; children: React.ReactNode; color: string; y?: number; dim?: boolean; size?: number}> = ({o, children, color, y = 1560, dim, size = 50}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '16px 36px', borderRadius: 40, background: dim ? 'rgba(12,8,6,0.72)' : `${color}e0`, border: `2px solid ${color}88`,
    font: `800 ${size}px ${SANS}`, color: dim ? color : '#160c06', letterSpacing: 2, textShadow: dim ? `0 0 20px ${color}44` : 'none', whiteSpace: 'nowrap'}}>{children}</div>
);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const d = dogAt(t), u = uenoAt(t);
  // the years fly by: 1925 -> 1935 while the prints pile up
  const year = Math.min(1935, 1925 + Math.floor(10 * Math.pow(ramp(t, T.but + 0.2, T.people - 0.2), 1.4)));
  return (
    <AbsoluteFill style={{background: '#0b0705'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 38, near: 0.02, far: 80}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <Card o={win(t, T.ten - 0.1, T.name)} color={AMBER}>ALMOST 10 YEARS</Card>
      <Tag t={t} p={d.pos.clone().add(V(0, 0.45, 0))} o={win(t, T.name + 0.1, T.morning - 0.1)} text="HACHIKO" color={AMBER} dx={-60} dy={230} />
      <Tag t={t} p={u.pos.clone().add(V(0, 1.25, 0))} o={win(t, T.tokyo + 0.6, T.morning - 0.1)} text="PROF. UENO" color={GREY} dx={150} dy={80} />
      <Card o={win(t, T.morning, T.evening - 0.1)} color={GOLD} dim>MORNING · SHIBUYA STATION</Card>
      <Card o={win(t, T.evening, T.then - 0.08, 0.3, 0.01)} color={AMBER} dim>EVERY EVENING</Card>
      <Card o={win(t, T.then - 0.08, T.never - 0.1, 0.01, 0.3)} color={GREY} dim size={64}>1925</Card>
      <Card o={win(t, T.never - 0.05, T.but - 0.05)} color={GREY} dim>HE NEVER CAME BACK</Card>
      <Card o={win(t, T.but, T.people - 0.05)} color={t < T.summer ? ICE : AMBER} dim size={64}>{year}</Card>
      <Card o={win(t, T.built - 0.1, T.today - 0.1)} color={BRONZE}>BRONZE STATUE · 1934</Card>
      <Card o={win(t, T.today + 0.3, T.still - 0.1)} color={AMBER}>TOKYO'S MEETING SPOT</Card>
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
