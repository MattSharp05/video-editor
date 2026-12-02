import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, interpolate, staticFile} from 'remotion';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {useBrain} from './brain';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, CORAL, GREY, ramp} from './timeline';
import {REG, DMG, stateAt} from './state';
import {brainPoint} from './cam';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const LINES = [
  "You don't use just [10%] of your brain,", 'not even close.',
  'The myth says the other [90%|#B9B4AE]', 'just sits there, switched off.',
  'But brain [scans] tell a different story.',
  '[Walk,] [talk,] [read.]', 'Each job leans on its own spots.',
  'Scan enough jobs', 'and almost [every] [part] lights up.',
  'Even when you [sleep,]', 'your brain stays [busy.]',
  'And if 90% did nothing,', "a small injury there wouldn't matter.",
  'But in lots of spots,', 'even a small [injury|#FF5A3C]', 'can change how you [move,] [see,] or [talk.]',
  'Your brain is [2%] of your weight,', 'but it burns about [20%] of your energy', 'even at rest.',
  'Nothing that hungry', 'is sitting [idle.]',
];

const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const Big: React.FC<{x: number; y: number; o: number; color: string; size: number; children: React.ReactNode; sub?: string}> = ({x, y, o, color, size, children, sub}) =>
  o <= 0.01 ? null : (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${0.85 + 0.15 * o})`, opacity: o, textAlign: 'center',
      font: `800 ${size}px ${SANS}`, color, letterSpacing: -2, textShadow: `${shadow}, 0 0 40px ${color}66`, whiteSpace: 'nowrap', lineHeight: 1}}>
      {children}
      {sub && <div style={{font: `700 40px ${SANS}`, color: '#E9E2DA', letterSpacing: 1, marginTop: 10, textTransform: 'uppercase'}}>{sub}</div>}
    </div>
  );

// a label tied to a point on the brain by a short leader
const Tag: React.FC<{t: number; p: import('three').Vector3; o: number; text: string; color: string; dx: number; dy: number; strike?: number}> = ({t, p, o, text, color, dx, dy, strike = 0}) => {
  if (o <= 0.01) return null;
  const a = brainPoint(t, p), bx = a.x + dx, by = a.y + dy;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
      <div style={{position: 'absolute', left: a.x, top: a.y, width: len * o, height: 3, background: color, opacity: 0.85 * o, transformOrigin: '0 50%', transform: `rotate(${ang}rad)`, boxShadow: `0 0 8px ${color}`}} />
      <div style={{position: 'absolute', left: a.x - 9, top: a.y - 9, width: 18, height: 18, borderRadius: 9, background: color, opacity: o, boxShadow: `0 0 16px ${color}`}} />
      <div style={{position: 'absolute', left: bx, top: by, transform: `translate(${dx < 0 ? '-100%' : '0'},-50%)`, padding: '0 14px', opacity: o,
        font: `800 58px ${SANS}`, color: '#fff', textShadow: shadow, whiteSpace: 'nowrap'}}>
        <span style={{position: 'relative'}}>{text}
          {strike > 0 && <span style={{position: 'absolute', left: -6, top: '52%', height: 7, width: `calc((100% + 12px) * ${strike})`, background: CORAL, boxShadow: `0 0 12px ${CORAL}`}} />}
        </span>
      </div>
    </>
  );
};

const Lesion: React.FC<{t: number; p: import('three').Vector3; o: number}> = ({t, p, o}) => {
  if (o <= 0.01) return null;
  const a = brainPoint(t, p), k = 0.6 + 0.4 * o;
  return (
    <svg style={{position: 'absolute', left: a.x - 60, top: a.y - 60, width: 120, height: 120, opacity: o, overflow: 'visible', transform: `scale(${k})`, filter: `drop-shadow(0 0 10px ${CORAL})`}} viewBox="-60 -60 120 120">
      <circle r="30" fill="rgba(10,4,2,0.85)" stroke={CORAL} strokeWidth="6" />
      <path d="M-44,-30 L-14,-8 L-22,6 L6,4 L2,22 L40,40 M6,4 L30,-26" fill="none" stroke={CORAL} strokeWidth="6" strokeLinejoin="round" strokeLinecap="round" />
    </svg>
  );
};

const Card: React.FC<{o: number; text: string; color: string}> = ({o, text, color}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: 1400, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '14px 34px', borderRadius: 40, background: 'rgba(12,9,7,0.6)', border: `2px solid ${color}88`,
    font: `800 50px ${SANS}`, color, letterSpacing: 4, textShadow: `0 0 20px ${color}66`, whiteSpace: 'nowrap'}}>{text}</div>
);

const Bars: React.FC<{t: number}> = ({t}) => {
  const o = ramp(t, T.two - 0.2, T.two + 0.2) * (1 - ramp(t, T.end - 0.2, T.end + 0.3));
  if (o <= 0.01) return null;
  const w1 = ramp(t, T.two, T.two + 0.5), w2 = ramp(t, T.twenty, T.twenty + 0.8);
  const row = (label: string, pct: string, frac: number, col: string, vis: number) => (
    <div style={{display: 'flex', alignItems: 'center', gap: 22, opacity: vis, height: 96}}>
      <div style={{width: 240, font: `800 44px ${SANS}`, color: '#E9E2DA', textAlign: 'right', letterSpacing: 1}}>{label}</div>
      <div style={{width: 560, height: 42, borderRadius: 21, background: 'rgba(255,255,255,0.08)', border: '2px solid rgba(255,255,255,0.18)', overflow: 'hidden'}}>
        <div style={{width: `${frac * 100}%`, height: '100%', background: col, borderRadius: 21, boxShadow: `0 0 24px ${col}`}} />
      </div>
      <div style={{width: 150, font: `800 64px ${SANS}`, color: col, textShadow: `0 0 24px ${col}88`}}>{pct}</div>
    </div>
  );
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1240, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o,
      padding: '26px 0', background: 'radial-gradient(ellipse at center, rgba(0,0,0,0.55), rgba(0,0,0,0) 70%)'}}>
      {row('WEIGHT', '2%', 0.1 * w1, '#D9D2CA', 1)}
      {row('ENERGY', '20%', w2, AMBER, ramp(t, T.twenty - 0.3, T.twenty))}
    </div>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const geo = useBrain();
  const s = stateAt(t);
  const tenO = 1 * (1 - ramp(t, T.myth - 0.3, T.myth));
  const tenStrike = ramp(t, T.tenEnd, T.tenEnd + 0.35);
  const ninetyO = ramp(t, T.ninety - 0.1, T.ninety + 0.3) * (1 - ramp(t, T.scan - 0.2, T.scan + 0.1));
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  return (
    <AbsoluteFill style={{background: '#0b0806'}}>
      <Finish fr={fr} bloom={1}>
        <AbsoluteFill>
          {geo && (
            <ThreeCanvas width={1080} height={1920} camera={{fov: 35, near: 0.1, far: 100}} gl={{antialias: true}} dpr={1}>
              <Scene t={t} geo={geo} />
            </ThreeCanvas>
          )}
        </AbsoluteFill>
      </Finish>
      {/* the myth's numbers */}
      <Big x={540} y={1380} o={tenO} color={AMBER} size={200} sub="of your brain?">
        <span style={{position: 'relative'}}>10%
          {tenStrike > 0 && <span style={{position: 'absolute', left: -20, top: '48%', height: 16, width: `calc((100% + 40px) * ${tenStrike})`, background: '#fff', boxShadow: '0 0 18px #fff', transform: 'rotate(-8deg)'}} />}
        </span>
      </Big>
      <Big x={540} y={1380} o={ninetyO} color={GREY} size={200} sub="switched off?">90%</Big>
      {/* jobs and their spots */}
      <Tag t={t} p={REG.motor.c.clone().setY(0.78)} o={s.reg[0] * (1 - ramp(t, T.jobs, T.jobs + 0.4))} text="WALK" color={AMBER} dx={190} dy={-40} />
      <Tag t={t} p={REG.broca.c} o={s.reg[1] * (1 - ramp(t, T.jobs, T.jobs + 0.4))} text="TALK" color={AMBER} dx={130} dy={230} />
      <Tag t={t} p={REG.vision.c} o={s.reg[2] * (1 - ramp(t, T.jobs, T.jobs + 0.4))} text="READ" color={AMBER} dx={-130} dy={230} />
      {/* injuries and what they change */}
      {DMG.map((d, i) => (
        <Tag key={d.label} t={t} p={d.c} o={s.dmg[i] * (1 - ramp(t, T.weight + 0.2, T.weight + 0.5))} text={d.label} color={CORAL}
          dx={[170, -140, 140][i]} dy={[-60, 220, 220][i]} strike={ramp(t, d.at + 0.25, d.at + 0.55)} />
      ))}
      {/* the hypothetical hit on the "idle" 90%: nothing happens */}
      <Tag t={t} p={DMG[0].c} o={s.mythSpot} text="…no change?" color={GREY} dx={170} dy={60} />
      {DMG.map((d, i) => <Lesion key={'l' + d.label} t={t} p={d.c} o={s.dmg[i]} />)}
      <Lesion t={t} p={DMG[0].c} o={s.mythSpot} />
      <Card o={ramp(t, T.scan, T.scan + 0.3) * (1 - ramp(t, T.walk - 0.3, T.walk))} text="BRAIN SCAN" color="#FFE2B0" />
      <Card o={ramp(t, T.sleep, T.sleep + 0.4) * (1 - ramp(t, T.ifNot - 0.3, T.ifNot))} text="☾  ASLEEP" color="#AFC0FF" />
      <Card o={ramp(t, T.injury2 - 0.2, T.injury2 + 0.2) * (1 - ramp(t, T.weight - 0.3, T.weight))} text="SMALL INJURY" color={CORAL} />
      <Bars t={t} />
      <Big x={540} y={1400} o={ramp(t, T.idle - 0.3, T.idle + 0.2)} color={AMBER} size={92} sub="the 10% myth">BUSTED</Big>
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,7,4" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
