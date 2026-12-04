import React from 'react';
import {AbsoluteFill, Audio, useCurrentFrame, staticFile} from 'remotion';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {Scene} from './Scene';
import {WORDS, FPS} from './lib';
import {T, DUR_S, AMBER, GOLD, RED, ICE, MOSS, ramp, win} from './timeline';
import {LINES} from './lines';

export {FPS};
export const DUR = Math.round(DUR_S * FPS);

const Card: React.FC<{o: number; children: React.ReactNode; color: string; y?: number; dim?: boolean; size?: number}> = ({o, children, color, y = 1560, dim, size = 54}) => o <= 0.01 ? null : (
  <div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) translateY(${(1 - o) * 14}px)`, opacity: o,
    padding: '16px 38px', borderRadius: 40, background: dim ? 'rgba(12,8,6,0.74)' : `${color}e6`, border: `2px solid ${color}88`,
    font: `800 ${size}px ${SANS}`, color: dim ? color : '#160c06', letterSpacing: 2, textShadow: dim ? `0 0 20px ${color}44` : 'none', whiteSpace: 'nowrap', textAlign: 'center'}}>{children}</div>
);

// population over one cycle: low, boom, crash (drawn as the voice says it)
const PTS = [[0, 0.12], [0.1, 0.14], [0.2, 0.2], [0.3, 0.3], [0.4, 0.45], [0.5, 0.64], [0.6, 0.85], [0.7, 0.97], [0.76, 0.9], [0.82, 0.55], [0.88, 0.25], [0.94, 0.12], [1, 0.1]];
const Graph: React.FC<{t: number}> = ({t}) => {
  const o = win(t, T.every - 0.1, T.crowded + 0.1, 0.3, 0.35);
  if (o <= 0.01) return null;
  const u = t < T.boom ? 0.7 * ramp(t, T.every, T.boom) : 0.7 + 0.3 * ramp(t, T.boom + 0.2, T.crash + 0.45);
  const W = 780, H = 250, X = (x: number) => 30 + x * (W - 60), Y = (y: number) => H - 30 - y * (H - 60);
  const pts: number[][] = [];
  for (let i = 0; i < PTS.length; i++) { if (PTS[i][0] <= u) pts.push(PTS[i]); else { const a = PTS[i - 1], b = PTS[i], k = (u - a[0]) / (b[0] - a[0]); pts.push([u, a[1] + (b[1] - a[1]) * k]); break; } }
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(' ');
  const head = pts[pts.length - 1];
  const boomO = ramp(u, 0.66, 0.72), crashO = ramp(u, 0.9, 0.97);
  return (
    <div style={{position: 'absolute', left: 540 - W / 2, top: 1300, width: W, height: H + 150, opacity: o, borderRadius: 34, background: 'rgba(12,8,6,0.88)', border: `2px solid ${AMBER}55`}}>
      <div style={{position: 'absolute', top: 16, left: 0, right: 0, textAlign: 'center', font: `800 46px ${SANS}`, color: AMBER, letterSpacing: 2}}>EVERY 3–4 YEARS</div>
      <svg width={W} height={H + 30} viewBox={`0 -30 ${W} ${H + 30}`} style={{position: 'absolute', top: 100, left: 0}}>
        <line x1={30} y1={H - 30} x2={W - 30} y2={H - 30} stroke="#ffffff33" strokeWidth={3} />
        <path d={d} fill="none" stroke={GOLD} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" style={{filter: `drop-shadow(0 0 10px ${AMBER})`}} />
        <circle cx={X(head[0])} cy={Y(head[1])} r={13} fill={GOLD} />
        <text x={X(0.7)} y={Y(0.97) - 18} textAnchor="middle" opacity={boomO} style={{font: `900 52px ${SANS}`, fill: GOLD}}>BOOM</text>
        <text x={X(0.94)} y={Y(0.12) - 34} textAnchor="end" dx={0} opacity={crashO} style={{font: `900 52px ${SANS}`, fill: RED}}>CRASH</text>
      </svg>
    </div>
  );
};

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const fade = ramp(t, DUR_S - 0.6, DUR_S);
  const st = ramp(t, T.stagedW - 0.05, T.stagedW + 0.18);
  const yr = win(t, T.l02 - 0.05, T.shipped - 0.1, 0.25, 0.25);
  return (
    <AbsoluteFill style={{background: '#0b0706'}}>
      <Finish fr={fr} bloom={0.6}>
        <AbsoluteFill>
          <ThreeCanvas width={1080} height={1920} camera={{fov: 46, near: 0.02, far: 200}} gl={{antialias: true}} dpr={1}>
            <Scene t={t} />
          </ThreeCanvas>
        </AbsoluteFill>
      </Finish>
      <Card o={win(t, 0.15, T.faked - 0.05)} color={RED} dim size={64}>MYTH</Card>
      <Card o={win(t, T.faked + 0.15, T.l02 - 0.05)} color={RED} size={64}>FAKED</Card>
      {yr > 0.01 && <div style={{position: 'absolute', left: 540, top: 1540, transform: `translate(-50%,-50%) scale(${0.92 + 0.08 * yr})`, opacity: yr, textAlign: 'center',
        padding: '10px 48px 20px', borderRadius: 44, background: 'rgba(12,8,6,0.74)', border: `2px solid ${AMBER}88`}}>
        <div style={{font: `800 150px ${SANS}`, color: GOLD, lineHeight: 1.05, textShadow: `0 0 30px ${AMBER}88`}}>1958</div>
        <div style={{font: `800 44px ${SANS}`, color: AMBER, letterSpacing: 6}}>NATURE FILM</div>
      </div>}
      <Card o={win(t, T.shipped + 0.9, T.turn - 0.05)} color={AMBER}>SHIPPED IN</Card>
      <Card o={win(t, T.turn + 0.3, T.few - 0.05)} color={GOLD} dim>SPUN ON A TURNTABLE</Card>
      <Card o={win(t, T.few, T.pushed - 0.05)} color={GOLD} dim>A FEW = A “CROWD”</Card>
      <Card o={win(t, T.pushed + 0.3, T.real - 0.05)} color={RED}>PUSHED</Card>
      <Card o={win(t, T.real + 0.1, T.every - 0.05)} color={MOSS}>REAL LEMMINGS</Card>
      <Graph t={t} />
      <Card o={win(t, T.spread, T.notJump - 0.05)} color={ICE} dim>LOOKING FOR ROOM</Card>
      <Card o={win(t, T.notJump - 0.1, T.staged + 0.05, 0.2, 0.2)} color={ICE}>NOT TO JUMP</Card>
      {st > 0.01 && <div style={{position: 'absolute', left: 540, top: 1500, transform: `translate(-50%,-50%) rotate(-8deg) scale(${1.6 - 0.6 * st})`, opacity: st,
        padding: '10px 50px', border: `10px solid ${RED}`, borderRadius: 22, font: `900 150px ${SANS}`, color: RED, letterSpacing: 10,
        background: 'rgba(12,8,6,0.55)', textShadow: `0 0 30px ${RED}66`, boxShadow: `0 0 40px ${RED}55`}}>STAGED</div>}
      {captions && <Captions t={t} words={WORDS} lines={LINES} accent={AMBER} font={SANS} scrim="10,6,5" box />}
      <AbsoluteFill style={{background: '#000', opacity: fade}} />
      <Audio src={staticFile('mix.wav')} />
    </AbsoluteFill>
  );
};
