import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {useEarth} from './kit/globe';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, CORAL, ICE, ramp} from './timeline';
import {project, shotAt, SATS, YOU, DIST_KM, DELAY_S, arriveAt, dayOf, driftKm, DRIFT_DIR, SLOWMO} from './world';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const LINES = [
  'Your phone finds you', 'by listening to [clocks] in [space.]',
  'Dozens of [GPS] [satellites]', 'circle high above the Earth.',
  'Each one sends out mainly two things:', 'the [time,] and [where] it is.',
  'The signal flies at the [speed] [of] [light.]',
  'Your phone checks how [late] each one arrives.',
  '[Later] means [farther] away.',
  'Hear [four] satellites,', 'and only [one] [spot] fits.',
  "But here's the [weird] part.",
  'Up there, their clocks run [faster|#FF6A4A] than ours.',
  'About [38] millionths of a second a day.',
  "That's Einstein's [relativity.]",
  'Left alone, GPS would be off', 'by about [11|#FF6A4A] [kilometers|#FF6A4A] in a day.',
  'So engineers set the clocks', 'a little [slow] before launch.',
  "And that's how your phone [finds] [you.]",
];

const shadow = '0 0 14px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8)';
const MONO = `'SF Mono', 'DejaVu Sans Mono', monospace`;

// a label tied to a screen point by a short leader
const Tag: React.FC<{at: {x: number; y: number}; o: number; text: string; sub?: string; color: string; dx: number; dy: number; size?: number}> = ({at, o, text, sub, color, dx, dy, size = 54}) => {
  if (o <= 0.01) return null;
  const len = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
  return (
    <>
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
    padding: '20px 36px', borderRadius: 28, background: 'linear-gradient(rgba(22,18,14,0.72), rgba(10,9,8,0.72))', border: `2px solid ${color}77`,
    boxShadow: `inset 0 1px 0 rgba(255,255,255,0.18), 0 10px 40px rgba(0,0,0,0.5), 0 0 30px ${color}22`, color: '#fff', textAlign: 'center', whiteSpace: 'nowrap'}}>{children}</div>
);
const Small: React.FC<{c?: string; children: React.ReactNode}> = ({c = '#cfc6ba', children}) => <div style={{font: `700 34px ${SANS}`, letterSpacing: 4, color: c}}>{children}</div>;
const Big: React.FC<{c?: string; size?: number; mono?: boolean; children: React.ReactNode}> = ({c = '#fff', size = 66, mono, children}) =>
  <div style={{font: `800 ${size}px ${mono ? MONO : SANS}`, color: c, textShadow: c === '#fff' ? undefined : `0 0 24px ${c}66`, letterSpacing: mono ? 0 : -1, lineHeight: 1.12}}>{children}</div>;

const clockStr = (hours: number, us: number) => {
  const h = Math.floor(hours) % 24, m = Math.floor((hours * 60) % 60), s = Math.floor((hours * 3600) % 60);
  const p = (n: number, k = 2) => String(n).padStart(k, '0');
  return `${p(h)}:${p(m)}:${p(s)}.${p(Math.floor(us), 6)}`;
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const tex = useEarth();
  const s = shotAt(t);
  const between = (a: number, b: number, fi = 0.25, fo = 0.25) => ramp(t, a, a + fi) * (1 - ramp(t, b - fo, b));
  const satA = project(t, SATS[0]);
  const you = project(t, YOU);
  const fade = ramp(t, DUR_S - 0.5, DUR_S);
  const day = dayOf(t);
  const km = driftKm(t);
  // ticking clock on the satellite (hook + say): real time running, microseconds racing
  const tick = (8 + (t * 1.0) / 3600);
  return (
    <AbsoluteFill style={{background: '#030305'}}>
      <Finish fr={fr} bloom={0.85}>
        <AbsoluteFill>
          {tex && (
            <ThreeCanvas width={1080} height={1920} camera={{fov: 35, near: 0.005, far: 400}} gl={{antialias: true}} dpr={1}>
              <Scene t={t} fr={fr} tex={tex} />
            </ThreeCanvas>
          )}
        </AbsoluteFill>
      </Finish>

      {/* hook: the satellite's clock */}
      {s.name === 'hook' && <Tag at={satA} o={between(0.35, s.b, 0.35, 0.1)} text={clockStr(tick, (t * 1e6 * 0.37) % 1e6)} sub="ATOMIC CLOCK" color={AMBER} dx={-60} dy={300} size={60} />}
      {/* the constellation */}
      {s.name === 'wide' && <Card o={between(s.a + 0.3, s.b, 0.3, 0.1)} y={1560} color={AMBER}><Big c={GOLD}>~31 SATELLITES</Big><Small>20,200 KM UP</Small></Card>}
      {/* what each one sends */}
      {s.name === 'say' && (
        <Card o={between(s.a + 0.2, s.b, 0.3, 0.1)} y={1480} color={AMBER} w={860}>
          <div style={{opacity: ramp(t, T.cut[2] + 0.3, T.cut[2] + 0.6)}}><Small c={AMBER}>THE TIME</Small><Big mono size={64}>{clockStr(tick, (t * 1e6 * 0.37) % 1e6)}</Big></div>
          <div style={{height: 2, background: 'rgba(255,255,255,0.15)', margin: '16px 0'}} />
          <div style={{opacity: ramp(t, T.l[2] + 2.3, T.l[2] + 2.7)}}><Small c={AMBER}>WHERE IT IS</Small><Big size={50}>20,200 KM UP · OVER THE U.S.</Big></div>
        </Card>
      )}
      {/* the race: speed of light, slowed; each arrival prints its delay */}
      {s.name === 'race' && (
        <>
          <Card o={between(s.a + 0.2, T.checks + 0.1, 0.3, 0.2)} y={1580} color={AMBER}><Big c={GOLD}>300,000 KM / SECOND</Big><Small>SLOWED {SLOWMO}×</Small></Card>
          {SATS.map((p, i) => {
            const raw = project(t, p); const at = {...raw, x: Math.min(1000, Math.max(80, raw.x))}; const o = ramp(t, arriveAt(i), arriveAt(i) + 0.25);
            const left = at.x > 540;
            return <Tag key={i} at={at} o={o} text={`${DELAY_S[i].toFixed(3)} s`} sub={t > T.later ? `${(Math.round(DIST_KM[i] / 100) * 100).toLocaleString('en-US')} km` : undefined}
              color={AMBER} dx={left ? -50 : 50} dy={i === 0 ? 70 : i === 3 ? 120 : -70} size={50} />;
          })}
          <Tag at={you} o={between(T.checks - 0.2, s.b, 0.3, 0.1)} text="YOUR PHONE" color={ICE} dx={-40} dy={150} size={44} />
        </>
      )}
      {/* one spot fits */}
      {s.name === 'fix' && (
        <>
          <Card o={between(T.four, s.b, 0.3, 0.1)} y={1600} color={AMBER}><Big c={GOLD}>4 SIGNALS = 1 SPOT</Big></Card>
          <Tag at={you} o={between(T.spot, s.b, 0.25, 0.1)} text="YOU" color={AMBER} dx={-60} dy={-170} size={60} />
        </>
      )}
      {/* the twist: a day passes */}
      {s.name === 'clocks' && (
        <Card o={between(T.faster - 0.3, s.b, 0.3, 0.1)} y={1450} color={AMBER} w={800}>
          <Small c={AMBER}>IN ORBIT</Small><Big mono size={58} c={GOLD}>{clockStr(8 + day * 24, 38 * day)}</Big>
          <div style={{height: 14}} />
          <Small c={ICE}>ON THE GROUND</Small><Big mono size={58}>{clockStr(8 + day * 24, 0)}</Big>
          <div style={{height: 2, background: 'rgba(255,255,255,0.15)', margin: '16px 0'}} />
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
            <Small>{day >= 0.999 ? '1 DAY LATER' : `${Math.floor(day * 24)} H LATER`}</Small>
            <Big c={CORAL} size={64}>+{Math.round(38 * day)} µs</Big>
          </div>
          <div style={{overflow: 'hidden', maxHeight: 170 * ramp(t, T.relativity - 0.1, T.relativity + 0.25), opacity: ramp(t, T.relativity - 0.1, T.relativity + 0.25)}}>
            <div style={{height: 2, background: 'rgba(255,255,255,0.15)', margin: '16px 0'}} />
            <Big c={ICE} size={50}>RELATIVITY</Big><Small>LESS GRAVITY = FASTER TIME</Small>
          </div>
        </Card>
      )}
      {/* uncorrected drift */}
      {s.name === 'drift' && (() => {
        const pin = project(t, DRIFT_DIR.clone().multiplyScalar(km).setY(0.8));
        return (
          <>
            <Tag at={you} o={between(s.a + 0.1, s.b, 0.3, 0.1)} text="YOU" color={AMBER} dx={60} dy={140} size={52} />
            <Tag at={pin} o={km > 0.6 ? between(s.a + 0.4, s.b, 0.3, 0.1) : 0} text={`${km.toFixed(1)} km off`} sub="GPS THINKS YOU'RE HERE" color={CORAL} dx={40} dy={170} size={56} />
            <Card o={between(s.a + 0.2, s.b, 0.3, 0.1)} y={1620} color={CORAL}><Small>CLOCKS NOT FIXED · AFTER {Math.round(24 * km / 11.4)} H</Small></Card>
          </>
        );
      })()}
      {/* the fix */}
      {s.name === 'setslow' && (
        <Card o={between(s.a + 0.15, s.b, 0.3, 0.1)} y={1470} color={AMBER} w={760}>
          <Small c={AMBER}>BEFORE LAUNCH</Small>
          <Big c={GOLD} size={70}>−{Math.round(38 * ramp(t, T.slow - 0.2, T.launch + 0.3))} µs / DAY</Big>
          <Small>CLOCK SET A LITTLE SLOW</Small>
        </Card>
      )}
      {s.name === 'home' && (() => {
        const pin = project(t, DRIFT_DIR.clone().multiplyScalar(km).setY(0.8));
        return (
          <>
            <Tag at={pin} o={km > 0.8 ? between(s.a, T.l[13] + 0.8, 0.2, 0.25) : 0} text={`${km.toFixed(1)} km`} color={CORAL} dx={40} dy={150} size={52} />
            <Card o={between(s.a + 0.05, T.l[13] + 0.85, 0.2, 0.2)} y={1560} color={AMBER}><Big c={GOLD} size={60}>CLOCKS FIXED</Big><Small>THE PIN COMES HOME</Small></Card>
            <Card o={between(T.l[13] + 0.85, DUR_S + 1, 0.3, 0.3)} y={1560} color={AMBER}><Big c={GOLD} size={72}>YOU ARE HERE</Big><Small>4 CLOCKS IN SPACE</Small></Card>
          </>
        );
      })()}

      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="6,6,10" />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
