import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {
  L, DUR_S, AMBER, GOLD, ICE, CORAL, ramp, shotAt, project, FOV, tau, deepPos, guess, tripClock, VMAX, speedFrac,
  DEEP, CHORD, along, fanTau, T_PAUSE,
} from './timeline';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const LINES = [
  'Jump into a [hole] through [Earth.]', "How long's the [trip?]",
  'Say you dig a [tunnel] straight through,', 'with [no] [air] to slow you down.',
  'You [jump] in.', 'Pause here, and make a [guess.]',
  'Gravity pulls you [faster] and [faster,]', 'all the way to the [center.]',
  "There, you're flying at almost", '[8] [kilometers] a [second.]',
  'Then gravity pulls [back.|#9FD4FF]', 'You [slow] [down,] and [stop,]', 'right at the other side.',
  'The whole trip takes about', '[42|#FFD27A] [minutes.|#FFD27A]',
  'Now the [weird] part.', 'Dig a [short] [tunnel,]', 'from one city to another.',
  'That trip takes the [same]', '[42|#FFD27A] [minutes!|#FFD27A]',
  'A short tunnel is [less] [steep,]', 'so you speed up [slower.]', 'It [evens] [out.]',
  'Any straight tunnel through Earth:', '[42|#FFD27A] [minutes.|#FFD27A]',
];

const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const MONO = `'DejaVu Sans Mono', monospace`;

// a label tied to a screen point by a short leader
const Tag: React.FC<{at: {x: number; y: number}; o: number; text: string; sub?: string; color: string; dx: number; dy: number; size?: number}> = ({at, o, text, sub, color, dx, dy, size = 54}) => {
  if (o <= 0.01) return null;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: at.x - 9, top: at.y - 9, width: 18, height: 18, borderRadius: 9, border: `3px solid ${color}`, opacity: o, boxShadow: `0 0 10px ${color}`}} />
      <div style={{position: 'absolute', left: at.x, top: at.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: at.x + dx, top: at.y + dy, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o, textAlign: dx < 0 ? 'right' : 'left',
        font: `800 ${size}px ${SANS}`, color: '#fff', textShadow: shadow, whiteSpace: 'nowrap', lineHeight: 1.05}}>
        {text}{sub && <div style={{font: `700 ${Math.round(size * 0.6)}px ${SANS}`, color, letterSpacing: 2, marginTop: 4}}>{sub}</div>}
      </div>
    </>
  );
};

// a glass card (dark tint, bright edge) for readouts
const Card: React.FC<{o: number; x?: number; y: number; children: React.ReactNode; color: string; w?: number}> = ({o, x = 540, y, children, color, w}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: x, top: y, width: w, transform: `translate(-50%,-50%) translateY(${(1 - o) * 16}px)`, opacity: o,
    padding: '20px 36px', borderRadius: 28, background: 'linear-gradient(rgba(22,18,14,0.74), rgba(10,9,8,0.74))', border: `2px solid ${color}77`,
    boxShadow: `inset 0 1px 0 rgba(255,255,255,0.18), 0 10px 40px rgba(0,0,0,0.5), 0 0 30px ${color}22`, color: '#fff', textAlign: 'center', whiteSpace: 'nowrap'}}>{children}</div>
);
const Small: React.FC<{c?: string; size?: number; children: React.ReactNode}> = ({c = '#cfc6ba', size = 32, children}) => <div style={{font: `700 ${size}px ${SANS}`, letterSpacing: 3, color: c}}>{children}</div>;
const Big: React.FC<{c?: string; size?: number; mono?: boolean; children: React.ReactNode}> = ({c = '#fff', size = 66, mono, children}) =>
  <div style={{font: `800 ${size}px ${mono ? MONO : SANS}`, color: c, textShadow: c === '#fff' ? undefined : `0 0 24px ${c}66`, letterSpacing: mono ? 2 : -1, lineHeight: 1.12}}>{children}</div>;

// the trip readout: clock and speed side by side
const Readout: React.FC<{o: number; clock: string; speed: number; y?: number; clockC?: string}> = ({o, clock, speed, y = 1660, clockC = GOLD}) => (
  <Card o={o} y={y} color={AMBER} w={880}>
    <div style={{display: 'flex', justifyContent: 'space-around', alignItems: 'center'}}>
      <div><Small>TRIP TIME</Small><Big mono c={clockC} size={84}>{clock}</Big></div>
      <div style={{width: 2, height: 110, background: '#ffffff22'}} />
      <div><Small>SPEED</Small><Big mono c={AMBER} size={84}>{speed.toFixed(1)}<span style={{font: `700 38px ${SANS}`, color: '#cfc6ba'}}> km/s</span></Big></div>
    </div>
  </Card>
);

// the guess: four answers and a countdown ring
const Guess: React.FC<{o: number; t: number}> = ({o, t}) => {
  if (o <= 0.01) return null;
  const span = L[3] - 0.15 - T_PAUSE, k = Math.min(1, Math.max(0, (t - T_PAUSE) / span));
  const opts = ['4 MINUTES', '42 MINUTES', '4 HOURS', '1 DAY'];
  return (
    <AbsoluteFill style={{opacity: o}}>
      <AbsoluteFill style={{background: 'rgba(4,3,6,0.45)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1160, textAlign: 'center', font: `900 92px ${SANS}`, color: GOLD, textShadow: `0 0 30px ${AMBER}88, ${shadow}`, letterSpacing: 2}}>PAUSE &amp; GUESS</div>
      <svg width={240} height={240} style={{position: 'absolute', left: 420, top: 900}}>
        <circle cx={120} cy={120} r={100} stroke="#ffffff22" strokeWidth={14} fill="rgba(10,8,6,0.6)" />
        <circle cx={120} cy={120} r={100} stroke={GOLD} strokeWidth={14} fill="none" strokeLinecap="round"
          strokeDasharray={`${2 * Math.PI * 100 * (1 - k)} 999`} transform="rotate(-90 120 120)" style={{filter: `drop-shadow(0 0 10px ${AMBER})`}} />
        <text x={120} y={150} textAnchor="middle" style={{font: `900 96px ${SANS}`, fill: '#fff'}}>?</text>
      </svg>
      <div style={{position: 'absolute', left: 90, right: 90, top: 1310, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 26}}>
        {opts.map((s, i) => {
          const oi = ramp(t, T_PAUSE + i * 0.1, T_PAUSE + 0.3 + i * 0.1);
          return (
            <div key={s} style={{opacity: oi, transform: `translateY(${(1 - oi) * 20}px)`, padding: '26px 0', borderRadius: 24, textAlign: 'center',
              background: 'linear-gradient(rgba(30,24,18,0.85), rgba(12,10,9,0.85))', border: `2px solid ${AMBER}66`, font: `800 54px ${SANS}`, color: '#fff',
              boxShadow: `inset 0 1px 0 rgba(255,255,255,0.15), 0 8px 30px rgba(0,0,0,0.5)`}}>
              <span style={{color: AMBER, marginRight: 14}}>{'ABCD'[i]}</span>{s}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const s = shotAt(t);
  const between = (a: number, b: number, fi = 0.25, fo = 0.25) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const tt = tau(t);
  const dp = deepPos(t);
  const cap = project(t, dp);
  const showRead = t >= L[3] - 0.1 && t < L[6] - 0.1;
  const v = VMAX * speedFrac(tt);
  return (
    <AbsoluteFill style={{background: '#040306'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: FOV, near: 0.1, far: 3000}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} fr={fr} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>

      {s.name === 'hook' && (
        <Card o={between(0.8, s.b, 0.3, 0.1)} y={1660} color={GOLD} w={620}>
          <Small>TRIP TIME</Small><Big mono c={GOLD} size={96}>??:??</Big>
        </Card>
      )}
      {s.name === 'noair' && <Tag at={project(t, new THREE.Vector3(0.15, 6.3, 0.3))} o={between(L[1] + 1.3, s.b, 0.3, 0.1)} text="NO AIR" sub="NOTHING TO SLOW YOU" color={CORAL} dx={60} dy={420} size={64} />}
      {s.name === 'jump' && <Tag at={cap} o={between(L[2] + 0.2, T_PAUSE - 0.1, 0.25, 0.15)} text="YOU" color={AMBER} dx={-130} dy={330} size={66} />}
      <Guess o={guess(t)} t={t} />

      {showRead && <Readout o={between(L[3] - 0.1, L[6] - 0.1, 0.3, 0.05)} clock={tripClock(tt)} speed={v} />}
      {s.name === 'fall' && <Tag at={project(t, dp.clone().add(new THREE.Vector3(0, -dp.y * 0.3, 0)))} o={between(L[3] + 1.0, s.b, 0.3, 0.1)} text="GRAVITY" sub="PULLS TO THE CENTER" color={ICE} dx={-120} dy={-30} size={56} />}
      {s.name === 'centre' && <Tag at={cap} o={between(L[4] + 0.9, s.b, 0.3, 0.1)} text="7.9 km/s" sub="TOP SPEED · THE CENTER" color={AMBER} dx={-60} dy={420} size={72} />}
      {s.name === 'slow' && <Tag at={project(t, dp.clone().add(new THREE.Vector3(0, -dp.y * 0.3, 0)))} o={between(L[5] + 0.6, L[6] - 0.6, 0.3, 0.2)} text="GRAVITY" sub="NOW PULLS BACK" color={ICE} dx={130} dy={-120} size={56} />}
      {s.name === 'answer' && (
        <>
          <Tag at={cap} o={between(L[6] - 0.1, s.b, 0.3, 0.1)} text="ARRIVED" sub="SPEED: 0" color={AMBER} dx={110} dy={-90} size={52} />
          <Card o={between(L[6] + 0.8, s.b, 0.3, 0.1)} y={1650} color={GOLD} w={900}>
            <Small>THE WHOLE TRIP</Small><Big c={GOLD} size={128}>42 MIN</Big>
            <Small size={26} c="#a89f93">IDEAL EARTH: SAME DENSITY ALL THE WAY, NO AIR</Small>
          </Card>
        </>
      )}
      {s.name === 'chord' && (
        <>
          <Tag at={project(t, CHORD.a.clone().multiplyScalar(1.004))} o={between(L[7] + 0.6, s.b, 0.3, 0.1)} text="CITY A" color={GOLD} dx={60} dy={-250} size={50} />
          <Tag at={project(t, CHORD.b.clone().multiplyScalar(1.004))} o={between(L[7] + 0.85, s.b, 0.3, 0.1)} text="CITY B" color={GOLD} dx={-60} dy={-300} size={50} />
        </>
      )}
      {s.name === 'race' && (
        <Card o={between(L[8] + 0.1, s.b, 0.3, 0.1)} y={1650} color={GOLD} w={900}>
          {[['THROUGH THE CENTER', 0], ['CITY TO CITY', 1]].map(([label, i]) => (
            <div key={label as string} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '4px 10px'}}>
              <Small size={34}>{label}</Small><Big mono c={tt >= 0.999 ? GOLD : '#fff'} size={72}>{tripClock(tt)}</Big>
            </div>
          ))}
        </Card>
      )}
      {s.name === 'steep' && (() => {
        const pd = project(t, along(DEEP, tt).setZ(0.5)), pc = project(t, along(CHORD, tt).setZ(0.5));
        return (
          <>
            <Tag at={pd} o={between(L[9] + 0.5, s.b, 0.3, 0.1)} text="STEEP" sub="BIG PULL · LONG TRIP" color={ICE} dx={60} dy={380} size={54} />
            <Tag at={pc} o={between(L[9] + 1.0, s.b, 0.3, 0.1)} text="GENTLE" sub="SMALL PULL · SHORT TRIP" color={ICE} dx={40} dy={-200} size={54} />
            <Card o={between(L[9] + 2.2, s.b, 0.3, 0.1)} y={1720} color={GOLD} w={900}><Big c={GOLD} size={62}>SAME 42 MIN</Big></Card>
          </>
        );
      })()}
      {s.name === 'end' && (
        <Card o={between(L[10] + 0.4, DUR_S + 1, 0.3, 0.3)} y={1680} color={GOLD} w={900}>
          <Small>ANY STRAIGHT TUNNEL</Small><Big c={GOLD} size={120}>{fanTau(t) >= 0.999 ? '42 MIN' : tripClock(fanTau(t))}</Big>
        </Card>
      )}

      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="6,5,8" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
