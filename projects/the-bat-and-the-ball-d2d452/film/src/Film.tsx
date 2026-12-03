// The bat and the ball: one device for the whole film. One coin = 5¢, the $1 is a gold slab, the $1.10 total is a
// line across the stage. Hook: a stopwatch hand slams (the fast answer) -> coins pour into one stack that reaches the
// $1.10 line -> 20 coins fuse into the $1 slab on the bat's column, both columns start with the same unknown "?"
// -> pause and guess (ring closes) -> the fast guess: two coral coins (10¢) on the ball, the same on the bat ($1.10,
// already at the line) -> stack them: $1.20 pokes past the line -> one gold coin each: 5¢ and $1.05 -> stacked they
// land exactly on the line; side by side the slab is the $1 difference -> the stopwatch returns, the hand keeps
// going this time, a gold check. Visual language: gold = money, coral = the fast (wrong) answer, white-gold glow =
// checked and right. Times: timeline.ts (from the voice).
import React from 'react';
import {AbsoluteFill, Audio, random, staticFile, useCurrentFrame} from 'remotion';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {T} from './timeline';
import words from './words.json';

export const FPS = 30;
export const DUR = Math.round(T.total * FPS);
const W = 1080, H = 1920;
const GOLD = '#FFB547', HOT = '#FFE9B0', CORAL = '#FF6B4A', INK = '#0C0A08';
const BASE = 1400, U = 30, SLAB = 20 * U, CEIL = BASE - 22 * U;   // 22 coins = $1.10
const XB = 330, XL = 750, CW = 190;
const ez = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.pow(1 - t, 3));
const eio = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const span = (t: number, a: number, b: number) => (b <= a ? (t >= b ? 1 : 0) : Math.min(1, Math.max(0, (t - a) / (b - a))));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
// keyframes: [[time, value], ...], eased in-out between neighbours
const kf = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], eio(span(t, keys[i - 1][0], keys[i][0])));
  return keys[keys.length - 1][1];
};
const pulse = (t: number, at: number, d = 0.45) => (t >= at && t < at + d ? Math.sin(Math.PI * (t - at) / d) : 0);

// ---------- props ----------
const Coin: React.FC<{x: number; yb: number; fill: string; o?: number; glow?: number}> = ({x, yb, fill, o = 1, glow = 0}) => (
  <g opacity={o}>
    {glow > 0 && <rect x={x - CW / 2 - 14} y={yb - U - 10} width={CW + 28} height={U + 20} rx={20} fill={fill === 'url(#cr)' ? CORAL : HOT} opacity={0.35 * glow} filter="url(#blur)" />}
    <rect x={x - CW / 2} y={yb - U + 1} width={CW} height={U - 2} rx={7} fill={fill} />
    <rect x={x - CW / 2 + 6} y={yb - U + 3} width={CW - 12} height={4} rx={2} fill="rgba(255,255,255,0.55)" />
    {[...Array(15)].map((_, i) => <line key={i} x1={x - CW / 2 + 12 + i * 12} x2={x - CW / 2 + 12 + i * 12} y1={yb - U + 10} y2={yb - 4} stroke="rgba(60,30,0,0.22)" strokeWidth={2} />)}
  </g>
);
const Slab: React.FC<{x: number; yb: number; o: number; glow: number; shine: number}> = ({x, yb, o, glow, shine}) => (
  <g opacity={o}>
    {glow > 0 && <rect x={x - CW / 2 - 24} y={yb - SLAB - 24} width={CW + 48} height={SLAB + 48} rx={34} fill={HOT} opacity={0.35 * glow} filter="url(#blur)" />}
    <rect x={x - CW / 2} y={yb - SLAB + 2} width={CW} height={SLAB - 4} rx={18} fill="url(#sg)" />
    <rect x={x - CW / 2 + 10} y={yb - SLAB + 10} width={22} height={SLAB - 20} rx={11} fill="rgba(255,255,255,0.35)" />
    <rect x={x - CW / 2} y={yb - SLAB + 2} width={CW} height={SLAB - 4} rx={18} fill="none" stroke="rgba(255,240,200,0.7)" strokeWidth={3} />
    {(() => { const y0 = yb - SLAB - 60 + (shine % 1) * (SLAB + 60), a = Math.max(y0, yb - SLAB + 8), b = Math.min(y0 + 60, yb - 8);
      return b > a ? <rect x={x - CW / 2 + 4} y={a} width={CW - 8} height={b - a} fill="rgba(255,255,255,0.2)" /> : null; })()}
    <text x={x} y={yb - SLAB / 2 + 50} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={150} fill="rgba(70,35,0,0.85)">$1</text>
  </g>
);
const Unknown: React.FC<{x: number; yb: number; o: number; s: number}> = ({x, yb, o, s}) => (
  <g opacity={o}>
    <rect x={x - CW / 2} y={yb - 46} width={CW} height={44} rx={10} fill="rgba(255,220,160,0.14)" stroke="rgba(255,225,170,0.75)" strokeWidth={3} strokeDasharray="10 7" />
    <text x={x} y={yb - 10} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={46 * s} fill={HOT}>?</text>
  </g>
);
const Bat: React.FC<{x: number; y: number; s: number; rot?: number}> = ({x, y, s, rot = 0}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <ellipse cx={0} cy={34} rx={135} ry={10} fill="rgba(0,0,0,0.5)" />
    <path d="M -130 -4 Q -132 -13 -122 -13 L -100 -12 Q -40 -11 20 -18 Q 90 -26 125 -22 Q 140 -20 140 0 Q 140 20 125 22 Q 90 26 20 18 Q -40 11 -100 12 L -122 13 Q -132 13 -130 4 Z" fill="url(#bat)" />
    <ellipse cx={-130} cy={0} rx={6} ry={16} fill="#b77a26" />
    <path d="M -95 -7 Q 20 -15 128 -14" stroke="rgba(255,255,255,0.7)" strokeWidth={4} fill="none" strokeLinecap="round" />
  </g>
);
const Ball: React.FC<{x: number; y: number; s: number}> = ({x, y, s}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <ellipse cx={0} cy={34} rx={30} ry={7} fill="rgba(0,0,0,0.5)" />
    <circle cx={0} cy={0} r={32} fill="url(#ball)" />
    <path d="M -18 -26 Q -6 0 -18 26" stroke="#c0392b" strokeWidth={3} fill="none" strokeDasharray="4 4" />
    <path d="M 18 -26 Q 6 0 18 26" stroke="#c0392b" strokeWidth={3} fill="none" strokeDasharray="4 4" />
    <ellipse cx={-10} cy={-13} rx={10} ry={6} fill="rgba(255,255,255,0.8)" />
  </g>
);
const Dial: React.FC<{cx: number; cy: number; r: number; o: number; hand: number; hot: number; coral: number}> = ({cx, cy, r, o, hand, hot, coral}) => (
  <g opacity={o}>
    <circle cx={cx} cy={cy} r={r} fill="rgba(255,181,71,0.04)" stroke="rgba(255,200,120,0.35)" strokeWidth={6} />
    <circle cx={cx} cy={cy} r={r - 18} fill="none" stroke={coral > 0 ? CORAL : HOT} strokeWidth={10}
      strokeDasharray={`${2 * Math.PI * (r - 18) * Math.min(1, hand / 360)} ${2 * Math.PI * r}`} transform={`rotate(-90 ${cx} ${cy})`} opacity={0.35 + 0.65 * Math.max(hot, coral)} />
    {[...Array(60)].map((_, i) => { const a = (i / 60) * Math.PI * 2, lit = i / 60 * 360 <= hand; const l = i % 5 === 0 ? 34 : 16;
      return <line key={i} x1={cx + Math.sin(a) * (r - 40)} y1={cy - Math.cos(a) * (r - 40)} x2={cx + Math.sin(a) * (r - 40 - l)} y2={cy - Math.cos(a) * (r - 40 - l)}
        stroke={lit ? GOLD : 'rgba(255,220,170,0.3)'} strokeWidth={i % 5 === 0 ? 6 : 3} strokeLinecap="round" />; })}
    <rect x={cx - 34} y={cy - r - 46} width={68} height={40} rx={10} fill="url(#sg)" />
    <line x1={cx} y1={cy} x2={cx + Math.sin(hand * Math.PI / 180) * (r - 70)} y2={cy - Math.cos(hand * Math.PI / 180) * (r - 70)} stroke={coral > 0.5 ? CORAL : HOT} strokeWidth={12} strokeLinecap="round" />
    <circle cx={cx} cy={cy} r={18} fill="url(#sg)" />
  </g>
);

const Big: React.FC<{y: number; size: number; color: string; o: number; s?: number; children: React.ReactNode; glow?: string; weight?: number; ls?: number; dx?: number}> =
  ({y, size, color, o, s = 1, children, glow, weight = 800, ls = -1, dx = 0}) => o <= 0 ? null : (
  <div style={{position: 'absolute', left: dx, width: W, top: y - size * 0.6, textAlign: 'center', fontFamily: SANS, fontWeight: weight,
    fontSize: size, lineHeight: 1.2, letterSpacing: ls, color, opacity: o, transform: `scale(${s})`,
    textShadow: glow ? `0 0 40px ${glow}, 0 4px 24px rgba(0,0,0,0.6)` : '0 4px 24px rgba(0,0,0,0.6)'}}>{children}</div>
);
const Tag: React.FC<{x: number; y: number; o: number; color: string; children: React.ReactNode; s?: number}> = ({x, y, o, color, children, s = 1}) => o <= 0 ? null : (
  <div style={{position: 'absolute', left: x - 200, width: 400, top: y - 34, textAlign: 'center', opacity: o, transform: `scale(${s})`}}>
    <span style={{fontFamily: SANS, fontWeight: 800, fontSize: 46, color, padding: '2px 18px', borderRadius: 14, background: 'rgba(12,10,8,0.72)',
      border: `3px solid ${color}`, boxShadow: `0 0 26px ${color}55`}}>{children}</span>
  </div>
);

// background: drifting coin bokeh (the money world), dim
const BOKEH = [...Array(44)].map((_, i) => ({x: random('bx' + i) * W, y: 300 + random('by' + i) * 1500, r: 10 + random('br' + i) * 38, sp: 14 + random('bs' + i) * 30, ph: random('bp' + i) * 6}));
const RAIN = [...Array(16)].map((_, i) => ({x: 500 + random('rx' + i) * 500, d: random('rd' + i) * 0.9, sp: 900 + random('rs' + i) * 500, s: 0.55 + random('rz' + i) * 0.5}));

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const {L, wrong, pourA, together, split, more, ask, pauseA, ten, most, bat110, add, over, reset, five, oneFive, tog, fit, still, fast, check, total} = T;

  // ---------- camera: slow breathe plus pushes on the key beats ----------
  const camS = 1 + 0.025 * Math.sin(t * 0.55) + kf(t, [[add - 0.6, 0], [over, 0.1], [reset - 0.2, 0.1], [reset + 1.0, 0], [tog - 0.6, 0], [fit, 0.08], [still - 0.2, 0.08], [still + 1.0, 0]]);
  const camY = kf(t, [[add - 0.6, 0], [over, 120], [reset - 0.2, 120], [reset + 1.0, 0], [tog - 0.6, 0], [fit, 90], [still - 0.2, 90], [still + 1.0, 0]]);
  const camX = 10 * Math.sin(t * 0.43);

  // ---------- hook: stopwatch + big props ----------
  const hand = t < wrong ? 25 + 305 * ez(span(t, 0, wrong) ** 0.8) : 330 + 14 * Math.exp(-(t - wrong) * 4) * Math.sin((t - wrong) * 22);
  const slam = pulse(t, wrong, 0.5);
  const hookOut = eio(span(t, L[1] - 0.25, L[1] + 0.55));
  const dialBack = fast - 0.3;
  const dialO = t < dialBack ? lerp(1, 0.12, hookOut) : lerp(0.12, 0.95, eio(span(t, dialBack, fast + 0.4)));
  const endHand = 330 * ez(span(t, fast - 0.1, fast + 0.5)) + 30 * ez(span(t, fast + 0.5, check)) + 330 * eio(span(t, check, check + 1.4)) + Math.max(0, t - check - 1.4) * 40;
  const dialHand = t < dialBack ? hand : endHand;
  const endHot = span(t, check, check + 0.4);
  const dialR = t < dialBack ? lerp(340, 620, hookOut) : lerp(620, 360, eio(span(t, dialBack, fast + 0.5)));
  const dialCY = t < dialBack ? lerp(1100, 1000, hookOut) : lerp(1000, 1050, eio(span(t, dialBack, fast + 0.5)));

  // props travel from the hook (big, centre) to the floor under their columns
  const batX = lerp(480, XB, hookOut), batY = lerp(1110, BASE + 50, hookOut), batS = lerp(1.45, 0.95, hookOut);
  const ballX = lerp(770, XL, hookOut), ballY = lerp(1120, BASE + 50, hookOut), ballS = lerp(1.9, 1.3, hookOut);
  const bob = (1 - hookOut) * 10 * Math.sin(t * 3);

  // ---------- money ----------
  // pour: 22 coins fall into one stack on the bat's column (l02); it reaches the total line at "together"
  const pourT = (k: number) => pourA + 0.12 + k * 0.072;
  const fuse = eio(span(t, split + 0.25, split + 0.7));   // 20 coins become the $1 slab
  const pourO = 1 - span(t, split + 0.55, split + 0.75);
  // bottom parts (the cents of each item): 0 = unknown "?", then coral 10¢ (2 coins), then gold 5¢ (1 coin)
  const unkIn = span(t, split + 0.3, split + 0.65);
  const unkOut = (at: number) => 1 - span(t, at - 0.15, at + 0.05);
  const qO_ball = unkIn * unkOut(ten), qO_bat = unkIn * unkOut(bat110);
  // coins on each column: list of {n, fill, from}
  const drop = (at: number) => ez(span(t, at, at + 0.45));
  const ballWrong = t >= ten && t < reset + 0.5, batWrong = t >= bat110 && t < reset + 0.5;
  const ballRight = t >= five, batRight = t >= oneFive;
  // height of the bat's bottom part (the slab sits on it)
  const hbat = t < bat110 ? 46 : t < reset + 0.5 ? 2 * U * drop(bat110) + 46 * (1 - drop(bat110)) : t < oneFive ? lerp(2 * U, 0, ez(span(t, reset + 0.5, reset + 0.9))) : U * drop(oneFive);
  const batTop = BASE - hbat - SLAB;
  // the ball's coins hop onto the bat's stack (add) and back (reset); again for the right answer (tog) and back (still)
  const hop1 = eio(span(t, add + 0.05, add + 0.65)) * (1 - eio(span(t, reset - 0.1, reset + 0.3)));
  const hop2 = eio(span(t, tog + 0.05, tog + 0.6)) * (1 - eio(span(t, still - 0.25, still + 0.3)));
  const hop = Math.max(hop1, hop2);
  const arc = Math.sin(Math.PI * Math.min(1, hop)) * 140 * (hop > 0 && hop < 1 ? 1 : 0);
  const ballN = ballWrong ? 2 : ballRight ? 1 : 0;
  const ballBX = lerp(XL, XB, hop), ballBY = lerp(BASE, batTop, hop) - arc;
  const overK = span(t, over - 0.1, over + 0.2) * (1 - span(t, reset - 0.2, reset));
  const shake = overK > 0 ? Math.sin(t * 60) * 5 * overK : 0;
  const fitK = pulse(t, fit - 0.1, 1.2);
  const lineHot = Math.max(pulse(t, together - 0.05, 0.9), fitK);
  const slabGlow = Math.max(pulse(t, more - 0.05, 0.9), span(t, still, still + 0.3) * (1 - span(t, fast - 0.2, fast + 0.2)));
  const equalK = span(t, more, more + 0.3) * (1 - span(t, ask + 0.2, ask + 0.5)) + span(t, still + 0.3, still + 0.6) * (1 - span(t, fast - 0.2, fast + 0.2));
  const endDim = 1 - 0.93 * eio(span(t, fast - 0.3, fast + 0.4));
  const lineO = 0.45 * span(t, pourA, pourA + 0.4) + 0.55 * span(t, together - 0.15, together + 0.15);
  const qPulse = 1 + 0.25 * Math.max(0, Math.sin((t - ask) * 7)) * (t > ask && t < L[4] ? 1 : 0);

  const coinFill = (wrongK: boolean) => (wrongK ? 'url(#cr)' : 'url(#cg)');
  const rightGlow = (at: number) => pulse(t, at, 0.8);

  // pause-and-guess ring around the ball's "?"
  const inPause = t > pauseA - 0.1 && t < L[4] + 0.2;
  const pauseK = span(t, pauseA, L[4] - 0.05);
  const pauseO = span(t, pauseA - 0.1, pauseA + 0.2) * (1 - span(t, L[4] - 0.1, L[4] + 0.15));

  const headY = 600;
  const sum = kf(t, [[add + 0.65, 110], [over, 120]]);

  return (
    <AbsoluteFill style={{background: INK, overflow: 'hidden'}}>
      <Audio src={staticFile('mix.wav')} />
      <AbsoluteFill style={{transform: `translate(${camX}px, ${camY}px) scale(${camS})`, transformOrigin: '540px 1000px'}}>
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <defs>
          <radialGradient id="spot" cx="50%" cy="38%" r="70%"><stop offset="0" stopColor="#3a2a16" /><stop offset="0.55" stopColor="#1a130b" /><stop offset="1" stopColor="#0a0806" /></radialGradient>
          <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2b1f12" /><stop offset="1" stopColor="#0a0806" /></linearGradient>
          <linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFE3A0" /><stop offset="0.45" stopColor="#F2A93B" /><stop offset="1" stopColor="#9A5E12" /></linearGradient>
          <linearGradient id="cr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFC1A8" /><stop offset="0.45" stopColor="#F26A45" /><stop offset="1" stopColor="#8E2C16" /></linearGradient>
          <linearGradient id="sg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#FFE9B0" /><stop offset="0.35" stopColor="#FFC45E" /><stop offset="1" stopColor="#B87318" /></linearGradient>
          <linearGradient id="bat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFE2A3" /><stop offset="0.5" stopColor="#E09A3A" /><stop offset="1" stopColor="#7A4710" /></linearGradient>
          <radialGradient id="ball" cx="35%" cy="30%" r="75%"><stop offset="0" stopColor="#FFF6E0" /><stop offset="0.5" stopColor="#F4D9A6" /><stop offset="1" stopColor="#A57B3C" /></radialGradient>
          <radialGradient id="bok"><stop offset="0" stopColor={GOLD} stopOpacity={0.5} /><stop offset="1" stopColor={GOLD} stopOpacity={0} /></radialGradient>
          <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14" /></filter>
        </defs>
        <rect width={W} height={H} fill="url(#spot)" />
        {BOKEH.map((b, i) => <circle key={i} cx={(b.x + t * b.sp * 0.6) % (W + 80) - 40} cy={b.y - ((t * b.sp) % 1700) + (b.y - ((t * b.sp) % 1700) < 200 ? 1700 : 0)} r={b.r}
          fill="url(#bok)" opacity={0.3 + 0.2 * Math.sin(t * 1.7 + b.ph)} />)}
        <rect x={0} y={BASE} width={W} height={H - BASE} fill="url(#floor)" />
        <line x1={0} x2={W} y1={BASE} y2={BASE} stroke="rgba(255,200,120,0.25)" strokeWidth={2} />

        <Dial cx={540} cy={dialCY} r={dialR} o={dialO} hand={dialHand} hot={t < dialBack ? 0 : endHot} coral={t < dialBack ? Math.max(slam, span(t, wrong, wrong + 0.1) * (1 - hookOut)) : t < check ? span(t, fast + 0.3, fast + 0.5) : 0} />
        {slam > 0 && <circle cx={540} cy={1100} r={340 + 260 * span(t, wrong, wrong + 0.5)} fill="none" stroke={CORAL} strokeWidth={8} opacity={slam * 0.7} />}

        <g opacity={endDim} transform={`translate(${shake} 0)`}>
          {/* total line */}
          <g opacity={lineO}>
            {lineHot > 0 && <rect x={90} y={CEIL - 14} width={900} height={28} rx={14} fill={HOT} opacity={0.45 * lineHot} filter="url(#blur)" />}
            <line x1={90} x2={990} y1={CEIL} y2={CEIL} stroke={lineHot > 0.2 ? HOT : 'rgba(255,225,170,0.85)'} strokeWidth={5 + 3 * lineHot} strokeDasharray="22 14" />
          </g>
          {overK > 0 && <rect x={XB - CW / 2 - 30} y={CEIL - 2 * U - 6} width={CW + 60} height={2 * U + 6} rx={12} fill={CORAL} opacity={0.22 * overK} />}
          {/* equal line: the same unknown/cents under both, the bat has $1 more on top */}
          {equalK > 0 && <line x1={XB - CW / 2 - 20} x2={XL + CW / 2 + 20} y1={BASE - (t < still ? 46 : U)} y2={BASE - (t < still ? 46 : U)} stroke={HOT} strokeWidth={4} strokeDasharray="10 8" opacity={equalK} />}

          {/* the pour (l02) and the fuse into the slab (l03) */}
          {pourO > 0 && [...Array(22)].map((_, k) => {
            const ft = ez(span(t, pourT(k), pourT(k) + 0.32));
            if (ft <= 0) return null;
            const fo = span(t, pourT(k), pourT(k) + 0.08);
            const yb0 = BASE - U * k;
            const yb = lerp(330, yb0, ft ** 1.6);
            const tx = k === 21 ? XL : XB, ty = k === 21 ? BASE : k === 20 ? BASE : BASE - 46 - U * k;
            return <Coin key={k} x={lerp(540, tx, fuse)} yb={lerp(yb, ty, fuse)} fill="url(#cg)" o={fo * (1 - span(t, split + (k >= 20 ? 0.3 : 0.5), split + (k >= 20 ? 0.6 : 0.75)))} />;
          })}
          {/* slab on the bat's column */}
          <Slab x={XB} yb={BASE - hbat} o={fuse} glow={slabGlow} shine={t * 0.45} />
          {/* bottom parts */}
          <Unknown x={XB} yb={BASE} o={qO_bat} s={1} />
          <Unknown x={XL} yb={BASE} o={qO_ball} s={qPulse} />
          {t >= bat110 && [...Array(batWrong ? 2 : batRight ? 1 : 0)].map((_, k) => (
            <Coin key={'b' + k} x={lerp(batWrong ? XL : -120, XB, drop(batWrong ? bat110 + k * 0.08 : oneFive))} yb={BASE - U * k} fill={coinFill(batWrong)}
              o={batWrong ? 1 - span(t, reset, reset + 0.3) : 1} glow={batWrong ? 0 : rightGlow(oneFive + 0.25)} />))}
          {ballN > 0 && [...Array(ballN)].map((_, k) => {
            const yb = ballBY - U * k;
            const at = ballWrong ? ten + k * 0.08 : five;
            const dk = drop(at);
            const isOver = ballWrong && hop1 > 0.95;
            return <Coin key={'l' + k} x={ballBX} yb={lerp(yb - 300, yb, dk) - (ballWrong ? 160 * ez(span(t, reset, reset + 0.5)) : 0)} fill={coinFill(ballWrong)} o={ballWrong ? 1 - span(t, reset, reset + 0.3) : 1}
              glow={isOver ? overK : ballWrong ? 0 : Math.max(rightGlow(five + 0.25), fitK)} />;
          })}

          {/* pause-and-guess ring */}
          {inPause && <g opacity={pauseO}>
            <circle cx={XL} cy={BASE - 24} r={150} fill="none" stroke="rgba(255,225,170,0.18)" strokeWidth={10} />
            <circle cx={XL} cy={BASE - 24} r={150} fill="none" stroke={GOLD} strokeWidth={10}
              strokeDasharray={`${2 * Math.PI * 150 * (1 - pauseK)} ${2 * Math.PI * 150}`} transform={`rotate(-90 ${XL} ${BASE - 24})`} strokeLinecap="round" />
          </g>}

          {/* the props */}
          <Bat x={batX} y={batY + bob} s={batS} rot={-6 * (1 - hookOut)} />
          <Ball x={ballX} y={ballY - bob} s={ballS} />
        </g>

        {/* the end: a gold check inside the dial */}
        {t > check && <path d="M 400 1060 L 500 1160 L 700 920" fill="none" stroke={HOT} strokeWidth={34} strokeLinecap="round" strokeLinejoin="round"
          strokeDasharray="520" strokeDashoffset={520 * (1 - ez(span(t, check + 0.3, check + 0.9)))} style={{filter: 'drop-shadow(0 0 24px rgba(255,200,110,0.8))'}} />}
      </svg>

      {/* ---------- words in the picture ---------- */}
      {/* hook */}
      <Big y={900} size={130} color={HOT} o={(1 - hookOut) * (1 - slam * 0.3)} glow="rgba(255,181,71,0.6)" s={1 + 0.08 * slam}>?</Big>
      <Big y={headY} size={62} color="#fff" o={1 - hookOut} ls={1}>BAT + BALL = <span style={{color: GOLD}}>$1.10</span></Big>
      <Tag x={790} y={BASE - 200} o={span(t, pourT(0) + 0.3, pourT(0) + 0.5) * (1 - span(t, split, split + 0.2))} color={HOT}>1 coin = 5¢</Tag>
      {/* total line label */}
      <Big y={CEIL + 46} size={48} color={lineHot > 0.2 ? HOT : '#e9d3a8'} o={lineO * endDim} ls={3} dx={270} weight={800}>TOTAL $1.10</Big>
      {/* price tags */}
      <Tag x={XL} y={BASE - 120} o={unkIn * unkOut(ten) * (1 - span(t, ask - 0.1, ask + 0.1)) * endDim} color={HOT}>BALL ?</Tag>
      <Tag x={XB} y={batTop - 50} o={span(t, more - 0.1, more + 0.2) * (1 - span(t, pauseA - 0.2, pauseA)) * endDim} color={HOT}>BAT = BALL + $1</Tag>
      <Tag x={XL} y={BASE - 2 * U - 60} o={span(t, ten + 0.2, ten + 0.4) * (1 - span(t, add - 0.1, add + 0.1))} color={CORAL}>BALL 10¢?</Tag>
      <Tag x={XB} y={batTop - 50} o={span(t, bat110 + 0.3, bat110 + 0.5) * (1 - span(t, add - 0.1, add + 0.1))} color={CORAL}>BAT $1.10</Tag>
      <Tag x={XL} y={BASE - U - 60} o={span(t, five + 0.2, five + 0.4) * (1 - span(t, tog - 0.1, tog + 0.1)) * endDim} color={HOT}>BALL 5¢</Tag>
      <Tag x={XB} y={batTop - 50} o={span(t, oneFive + 0.3, oneFive + 0.5) * (1 - span(t, tog - 0.1, tog + 0.1))} color={HOT}>BAT $1.05</Tag>
      <Tag x={XL} y={BASE - U - 60} o={span(t, still + 0.3, still + 0.5) * (1 - span(t, fast - 0.3, fast)) } color={HOT}>BALL 5¢</Tag>
      <Tag x={XB} y={batTop - 50} o={span(t, still + 0.3, still + 0.5) * (1 - span(t, fast - 0.3, fast))} color={HOT}>BAT $1.05</Tag>
      {/* pause */}
      <Big y={headY} size={64} color="#fff" o={pauseO} ls={6}>PAUSE &amp; GUESS</Big>
      {/* most people do */}
      {t > most - 0.2 && t < bat110 + 0.6 && RAIN.map((r, i) => {
        const tt = t - most - r.d * 0.6; if (tt < 0) return null;
        const yy = 520 + tt * r.sp * 0.4; const o = Math.min(1, tt * 4) * (1 - span(t, bat110, bat110 + 0.5)) * (1 - span(yy, 1050, 1250)) * 0.45;
        return <div key={i} style={{position: 'absolute', left: r.x - 60, top: yy, width: 120, textAlign: 'center', fontFamily: SANS, fontWeight: 800,
          fontSize: 44 * r.s, color: CORAL, opacity: o}}>10¢</div>;
      })}
      {/* the check that breaks it */}
      <Big y={headY} size={84} color={CORAL} o={span(t, add + 0.1, add + 0.3) * (1 - span(t, reset - 0.2, reset + 0.1))} glow="rgba(255,107,74,0.5)">
        $1.10 + 10¢ = {t < over - 0.05 ? '?' : '$1.20'}</Big>
      <Tag x={XL} y={CEIL - 2 * U + 10} o={span(t, over + 0.4, over + 0.6) * (1 - span(t, reset - 0.2, reset + 0.1))} color={CORAL} s={1 + 0.1 * pulse(t, over + 0.4, 0.3)}>+10¢ TOO MUCH</Tag>
      {/* the fit */}
      <Big y={headY} size={84} color={HOT} o={span(t, tog + 0.1, tog + 0.3) * (1 - span(t, still - 0.3, still))} glow="rgba(255,200,110,0.6)">$1.05 + 5¢ = $1.10 ✓</Big>
      <Big y={headY} size={84} color={HOT} o={span(t, still + 0.2, still + 0.4) * (1 - span(t, fast - 0.3, fast))} glow="rgba(255,200,110,0.6)">$1.05 − 5¢ = $1.00 ✓</Big>
      {/* the end */}
      <Big y={headY - 10} size={92} color={CORAL} o={span(t, fast, fast + 0.25) * (1 - span(t, check - 0.2, check))} ls={2}>FAST ANSWER</Big>
      <Big y={headY - 10} size={110} color={HOT} o={span(t, check, check + 0.25)} glow="rgba(255,200,110,0.7)" ls={4} s={lerp(0.85, 1, ez(span(t, check, check + 0.4)))}>CHECK IT</Big>
      </AbsoluteFill>
      {captions && <Captions t={t} words={words} lines={T.captions} accent={GOLD} font={SANS} scrim="12,8,4" />}
    </AbsoluteFill>
  );
};
