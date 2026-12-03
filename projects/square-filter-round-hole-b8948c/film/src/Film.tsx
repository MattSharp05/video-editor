import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, CO2, RED, ICE, STEEL, ramp, STEPS, co2Level, shotOf, socketPose} from './timeline';
import {project} from './cam';
import {LINES} from './lines';
import {useAssets} from './assets';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const fade = (t: number, a: number, b: number, d = 0.25) => ramp(t, a, a + d) * (1 - ramp(t, b - d, b));

const Card: React.FC<{o: number; kick?: string; text: React.ReactNode; y?: number; size?: number}> = ({o, kick, text, y = 1440, size = 64}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 16}px) scale(${0.96 + 0.04 * o})`, opacity: o,
    padding: '16px 40px 18px', borderRadius: 44, background: 'rgba(8,7,6,0.62)', border: '2px solid rgba(255,179,71,0.35)', textAlign: 'center', whiteSpace: 'nowrap',
    boxShadow: '0 10px 40px rgba(0,0,0,0.5)'}}>
    {kick && <div style={{font: `700 38px ${SANS}`, color: '#B9C3CB', letterSpacing: 5, marginBottom: 4}}>{kick}</div>}
    <div style={{font: `800 ${size}px ${SANS}`, color: '#fff', letterSpacing: 1}}>{text}</div>
  </div>
);
const Hi: React.FC<{children: React.ReactNode; c?: string}> = ({children, c = GOLD}) => <span style={{color: c, textShadow: `0 0 24px ${c}88`}}>{children}</span>;
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number}> = ({t, p, o, text, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const a = project(t, p), len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 7, top: a.y - 7, width: 14, height: 14, borderRadius: 7, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: a.x + dx, top: a.y + dy, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o,
        font: `800 58px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap'}}>{text}</div>
    </>
  );
};
// a number tile that rolls from the old value to the new one, the old one struck through as it goes
const Tile: React.FC<{o: number; x: number; kick: string; from: string; to: string; k: number}> = ({o, x, kick, from, to, k}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: 1440, transform: 'translate(-50%,-50%)', opacity: o, textAlign: 'center', padding: '14px 34px 10px', borderRadius: 36, background: 'rgba(8,7,6,0.62)', border: '2px solid rgba(255,179,71,0.3)', minWidth: 250}}>
    <div style={{font: `700 32px ${SANS}`, color: STEEL, letterSpacing: 5}}>{kick}</div>
    <div style={{position: 'relative', height: 132, overflow: 'hidden'}}>
      <div style={{font: `800 120px ${SANS}`, color: '#fff', lineHeight: '132px', transform: `translateY(${-132 * k}px)`, opacity: 1 - k}}>{from}</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, font: `800 120px ${SANS}`, color: RED, lineHeight: '132px', transform: `translateY(${132 * (1 - k)}px)`, textShadow: `0 0 30px ${RED}66`}}>{to}</div>
    </div>
  </div>
);
// the CO2 gauge: a glass tube on the left, filling grey-green, red past the danger line
const Gauge: React.FC<{o: number; lvl: number}> = ({o, lvl}) => {
  if (o <= 0.01) return null;
  const H = 520, fill = Math.min(1, lvl) * H, hot = Math.max(0, Math.min(1, (lvl - 0.55) / 0.25));
  const col = `rgb(${Math.round(169 + (255 - 169) * hot)},${Math.round(194 - 104 * hot)},${Math.round(174 - 114 * hot)})`;
  return (
    <div style={{position: 'absolute', left: 64, top: 640, opacity: o, width: 120, textAlign: 'center'}}>
      <div style={{font: `800 46px ${SANS}`, color: CO2, textShadow: shadow, marginBottom: 12}}>CO₂</div>
      <div style={{position: 'relative', margin: '0 auto', width: 54, height: H, borderRadius: 27, background: 'rgba(10,12,12,0.6)', border: '3px solid rgba(220,230,230,0.5)', overflow: 'hidden', boxShadow: '0 8px 30px rgba(0,0,0,0.6)'}}>
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: fill, background: col, boxShadow: `0 0 24px ${col}`}} />
      </div>
      <div style={{position: 'absolute', left: 18, width: 84, top: 70 + H * 0.12, height: 4, background: RED, boxShadow: `0 0 10px ${RED}`}} />
      <div style={{position: 'absolute', left: 104, top: 70 + H * 0.12 - 22, font: `800 30px ${SANS}`, color: RED, textShadow: shadow, whiteSpace: 'nowrap'}}>DANGER</div>
    </div>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const A = useAssets();
  const end = ramp(t, DUR_S - 0.45, DUR_S);
  const shot = shotOf(t);
  const S = STEPS();
  const stepNames = ['CARD ARCH', 'BAG OVER', 'TAPE IT', 'HOSE IN'];
  const curStep = S.reduce((n, s, i) => (t >= s - 0.05 ? i : n), -1);
  return (
    <AbsoluteFill style={{background: '#020203'}}>
      <Finish fr={fr} bloom={0.45}>
        <AbsoluteFill>
          {A && (
            <ThreeCanvas width={1080} height={1920} camera={{fov: 40, near: 0.05, far: 6000}} gl={{antialias: true}} dpr={1} shadows>
              <Scene t={t} A={A} />
            </ThreeCanvas>
          )}
        </AbsoluteFill>
      </Finish>
      {/* cold open: name the two objects */}
      <Card o={fade(t, 0.0, T.space + 0.02, 0.2)} kick="WHAT SAVED APOLLO 13" text={<><Hi>GRAY TAPE</Hi> + A <Hi>PLASTIC BAG</Hi></>} y={1460} size={60} />
      {/* space */}
      <Card o={fade(t, T.apollo - 0.1, T.blew - 0.05, 0.2)} kick="APRIL 1970" text={<>APOLLO <Hi c={STEEL}>13</Hi></>} y={1460} />
      <Card o={fade(t, T.blew + 0.05, T.crew + 0.1, 0.2)} kick="OXYGEN TANK" text={<Hi c={RED}>EXPLODED</Hi>} y={1460} />
      <Card o={fade(t, T.built - 0.05, T.cabin + 0.02, 0.2)} kick="THE LANDER WAS BUILT FOR" text={<><Hi>2</Hi> PEOPLE{t > T.twoD - 0.1 ? <> · <Hi>2</Hi> DAYS</> : null}</>} y={1460} />
      {/* cabin */}
      <Tile o={fade(t, T.cabin + 0.05, T.breath + 0.1, 0.2)} x={350} kick="PEOPLE" from="2" to="3" k={ramp(t, T.threeP - 0.05, T.threeP + 0.35)} />
      <Tile o={fade(t, T.cabin + 0.05, T.breath + 0.1, 0.2)} x={730} kick="DAYS" from="2" to="~4" k={ramp(t, T.four - 0.05, T.four + 0.35)} />
      <Gauge o={(shot === 'cabin' || shot === 'drain') ? fade(t, shot === 'cabin' ? T.breath - 0.2 : T.drain, shot === 'cabin' ? T.socket + 0.02 : T.home + 0.02, 0.2) : 0} lvl={co2Level(t)} />
      {/* socket */}
      <Tag t={t} p={V(-0.95 * Math.cos(socketPose(t).ry) - 0.95 * Math.sin(socketPose(t).ry), socketPose(t).y + 0.85, 0.95 * Math.cos(socketPose(t).ry) - 0.95 * Math.sin(socketPose(t).ry))} o={shot === 'socket' ? fade(t, T.square - 0.05, T.roundW + 0.15, 0.2) : 0} text="SQUARE" color={STEEL} dx={-30} dy={230} />
      <Tag t={t} p={V(-0.5, 0.65, 1.15)} o={shot === 'socket' ? fade(t, T.roundW - 0.05, T.table + 0.02, 0.2) : 0} text="ROUND" color={STEEL} dx={-40} dy={300} />
      <Card o={shot === 'socket' ? fade(t, T.socket + 0.1, T.square - 0.1, 0.2) : 0} kick="SPARE FROM THE COMMAND MODULE" text={<><Hi c={CO2}>CO₂</Hi> FILTER</>} y={1500} />
      {/* table */}
      <Card o={shot === 'table' ? fade(t, T.board - 0.1, T.build + 0.02, 0.2) : 0} kick="HOUSTON'S RULE" text={<>ONLY WHAT'S <Hi>ON BOARD</Hi></>} y={1500} />
      {/* build */}
      <Card o={shot === 'build' ? fade(t, T.build + 0.1, T.drain + 0.02, 0.2) * (1 - ramp(t, T.builtIt + 0.3, T.builtIt + 0.5)) : 0} kick={`STEP ${Math.max(1, curStep + 1)} OF 4 · READ UP BY RADIO`} text={<Hi>{stepNames[Math.max(0, curStep)]}</Hi>} y={1500} />
      <Card o={shot === 'build' ? fade(t, T.builtIt + 0.45, T.drain + 0.02, 0.2) : 0} kick="NASA CALLED IT" text={<>THE <Hi>MAILBOX</Hi></>} y={1500} />
      {/* home */}
      <Card o={fade(t, T.came - 0.1, DUR_S + 1, 0.3)} kick="APRIL 17, 1970" text={<>ALL <Hi>3</Hi> HOME</>} y={1460} size={80} />
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="6,5,4" scrimAlpha={0.8} />}
      <AbsoluteFill style={{background: '#000', opacity: end}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
void ICE;
