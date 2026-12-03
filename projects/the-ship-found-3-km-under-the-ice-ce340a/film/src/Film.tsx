import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, ICE, ramp, shipX} from './timeline';
import {project, BOATP} from './cam';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);
const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const fade = (t: number, a: number, b: number, d = 0.25) => ramp(t, a, a + d) * (1 - ramp(t, b - d, b));

// a pill card: small grey kicker + big line, the key part in the accent
const Card: React.FC<{o: number; kick?: string; text: React.ReactNode; y?: number; size?: number}> = ({o, kick, text, y = 1440, size = 64}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 16}px) scale(${0.96 + 0.04 * o})`, opacity: o,
    padding: '16px 40px 18px', borderRadius: 44, background: 'rgba(6,9,12,0.66)', border: '2px solid rgba(255,179,71,0.35)', textAlign: 'center', whiteSpace: 'nowrap',
    boxShadow: '0 10px 40px rgba(0,0,0,0.5)'}}>
    {kick && <div style={{font: `700 34px ${SANS}`, color: '#B9C3CB', letterSpacing: 5, marginBottom: 4}}>{kick}</div>}
    <div style={{font: `800 ${size}px ${SANS}`, color: '#fff', letterSpacing: 1}}>{text}</div>
  </div>
);
const Gold: React.FC<{children: React.ReactNode; c?: string}> = ({children, c = GOLD}) => <span style={{color: c, textShadow: `0 0 24px ${c}88`}}>{children}</span>;
// a label tied to a world point by a short leader
const Tag: React.FC<{t: number; p: THREE.Vector3; o: number; text: string; color: string; dx: number; dy: number}> = ({t, p, o, text, color, dx, dy}) => {
  if (o <= 0.01) return null;
  const a = project(t, p), len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 7, top: a.y - 7, width: 14, height: 14, borderRadius: 7, background: color, opacity: o, boxShadow: `0 0 14px ${color}`}} />
      <div style={{position: 'absolute', left: a.x + dx, top: a.y + dy, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o,
        font: `800 54px ${SANS}`, color, textShadow: shadow, whiteSpace: 'nowrap'}}>{text}</div>
    </>
  );
};
// a big rolling number (years, then metres)
const Counter: React.FC<{o: number; value: string; unit: string; kick: string; color?: string}> = ({o, value, unit, kick, color = GOLD}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: '50%', top: 1330, transform: 'translateX(-50%)', textAlign: 'center', opacity: o, padding: '14px 46px 6px', borderRadius: 48, background: 'rgba(4,8,12,0.55)', whiteSpace: 'nowrap'}}>
    <div style={{font: `700 36px ${SANS}`, color: '#B9C3CB', letterSpacing: 6}}>{kick}</div>
    <div style={{font: `800 150px ${SANS}`, color, letterSpacing: -2, lineHeight: 1.05, textShadow: `${shadow}, 0 0 40px ${color}55`, fontVariantNumeric: 'tabular-nums'}}>
      {value}<span style={{fontSize: 80, marginLeft: 12}}>{unit}</span>
    </div>
  </div>
);

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const end = ramp(t, DUR_S - 0.5, DUR_S);
  const yr = Math.max(1, Math.round(106 * ramp(t, T.lost + 0.2, T.robot - 0.2) ** 1.1));
  const depth = Math.round(3008 * ramp(t, T.robot + 0.1, T.down + 0.35));
  const lit = Math.max(0, Math.min(28, Math.floor((t - T.home - 0.3) / 0.045) + 1));
  return (
    <AbsoluteFill style={{background: '#020407'}}>
      <Finish fr={fr} bloom={0.5}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 40, near: 0.1, far: 4000}} gl={{antialias: true}} dpr={1} shadows>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      {/* opening: the wreck's stern */}
      <Card o={fade(t, 0.15, T.sail + 0.05, 0.2)} kick="SANK" text={<Gold c="#E8EEF2">1915</Gold>} y={1360} size={72} />
      <Card o={fade(t, T.y2022 - 0.05, T.sail + 0.05, 0.2)} kick="FOUND" text={<Gold>2022</Gold>} y={1530} size={72} />
      {/* sailing */}
      <Tag t={t} p={V(shipX(t) - 6, 3, 3)} o={fade(t, T.sail + 0.4, T.antarctica - 0.1, 0.25)} text="ENDURANCE" color={GOLD} dx={-40} dy={330} />
      <Card o={fade(t, T.antarctica - 0.1, T.thick + 0.2)} kick="1914 · SAILING SOUTH" text={<>TO <Gold c={ICE}>ANTARCTICA</Gold></>} />
      <Card o={fade(t, T.trapped, T.squeezed)} kick="JANUARY 1915" text={<Gold c={ICE}>TRAPPED</Gold>} />
      <Card o={fade(t, T.sank - 0.05, T.men + 0.05, 0.2)} kick="NOVEMBER 1915" text={<>SHE <Gold c={ICE}>SANK</Gold></>} />
      {/* the floe */}
      <Card o={fade(t, T.men + 0.2, T.boat + 0.05, 0.2)} kick="STRANDED" text={<><Gold>28</Gold> MEN</>} y={1380} size={84} />
      <Card o={fade(t, T.months - 0.1, T.boat + 0.05, 0.2)} kick="ON THE ICE" text={<><Gold c={ICE}>5</Gold> MONTHS</>} y={1560} />
      {/* the boat */}
      <Tag t={t} p={V(BOATP.x, 2, BOATP.z)} o={fade(t, T.boat + 0.4, T.help - 0.2, 0.25)} text="7 m BOAT" color={GOLD} dx={60} dy={260} />
      <Card o={fade(t, T.help - 0.15, T.home + 0.05, 0.2)} kick="ACROSS THE OCEAN" text={<><Gold>1,300 km</Gold> FOR HELP</>} y={1560} />
      {/* home */}
      <Counter o={fade(t, T.home + 0.2, T.lost + 0.05, 0.2)} value={`${lit}/28`} unit="" kick={lit >= 28 ? 'ALL CAME HOME' : 'COMING HOME'} />
      {/* lost, then the dive */}
      <Counter o={fade(t, T.lost + 0.15, T.robot + 0.1, 0.2)} value={`${yr}`} unit={yr === 1 ? 'YEAR' : 'YEARS'} kick="LOST FOR" color="#E8EEF2" />
      <Counter o={fade(t, T.robot + 0.05, T.shape + 0.4, 0.2)} value={depth.toLocaleString('en-US')} unit="m" kick="DEPTH" />
      <Card o={fade(t, T.name + 0.7, DUR_S + 1, 0.3)} kick="107 YEARS LATER" text={<>STILL <Gold>ENDURANCE</Gold></>} y={1560} />
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="2,5,8" scrimAlpha={0.8} />}
      <AbsoluteFill style={{background: '#000', opacity: end}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
