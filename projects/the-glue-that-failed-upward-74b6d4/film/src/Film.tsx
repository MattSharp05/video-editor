// The glue that failed upward. Thread: the glue's gold drop becomes the yellow note.
// Hook: a yellow note slaps onto the stage, peels away to show a glue bottle, FAILED stamp slams on it ->
// 1968: a gold glue blob is meant to hold a steel weight (SUPER STRONG?) -> it stretches, the weight drops; a paper
// strip sticks, peels right off, the surface is left clean (WEAK GLUE / NO MESS) -> the stamped bottle on a shelf
// gathers dust while the calendar flips 1968 -> 1973 (NO USE) -> 1974: a hymn book slides in, ART FRY, "?" ->
// the book opens, the paper bookmarks fly out like birds -> a gold dab on a bookmark turns it yellow; it sticks to
// the page and peels off clean, sticks again -> the FAILED stamp flips to FEATURE under the sticking note ->
// 1980: the note becomes a pad, notes fly out and tile the stage (POST-IT NOTE) -> timeline 1968 -> 1980, 12 YEARS.
// Visual language: gold/yellow = the weak glue and the note (the thing to follow); coral = "failed"; cream = plain
// paper; steel grey = the strong-glue goal. Times: timeline.ts (from the voice).
import React from 'react';
import {AbsoluteFill, Audio, random, staticFile, useCurrentFrame} from 'remotion';
import {Captions} from './kit/captions';
import {SANS} from './kit/fonts';
import {T} from './timeline';
import words from './words.json';

export const FPS = 30;
export const DUR = Math.round(T.total * FPS);
const W = 1080;
const GOLD = '#FFB547', HOT = '#FFE9B0', CORAL = '#FF6B4A', CREAM = '#EFE3C8', NOTE = '#FFD84D';
const ez = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.pow(1 - t, 3));
const eio = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const ein = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * t);
const span = (t: number, a: number, b: number) => (b <= a ? (t >= b ? 1 : 0) : Math.min(1, Math.max(0, (t - a) / (b - a))));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const kf = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], eio(span(t, keys[i - 1][0], keys[i][0])));
  return keys[keys.length - 1][1];
};
const pulse = (t: number, at: number, d = 0.45) => (t >= at && t < at + d ? Math.sin(Math.PI * (t - at) / d) : 0);
// spring-ish pop: 0 -> overshoot -> 1
const pop = (t: number, at: number, d = 0.45) => { const k = span(t, at, at + d); return k <= 0 ? 0 : k >= 1 ? 1 : 1 + 0.18 * Math.sin(k * Math.PI * 1.5) * (1 - k) - Math.pow(1 - k, 3); };

// ---------- props ----------
const Defs: React.FC = () => (
  <defs>
    <linearGradient id="note" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#FFF0A0" /><stop offset="0.45" stopColor={NOTE} /><stop offset="1" stopColor="#E9A92A" /></linearGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#FFF1C4" /><stop offset="0.4" stopColor={GOLD} /><stop offset="1" stopColor="#A8620E" /></linearGradient>
    <linearGradient id="bottle" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#7a4a10" /><stop offset="0.3" stopColor="#E7A23A" /><stop offset="0.55" stopColor="#FFD98A" /><stop offset="1" stopColor="#6b3d08" /></linearGradient>
    <linearGradient id="steel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#c9d2dc" /><stop offset="0.5" stopColor="#6e7b89" /><stop offset="1" stopColor="#323a44" /></linearGradient>
    <linearGradient id="cream" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFF8E8" /><stop offset="1" stopColor="#D9CBAA" /></linearGradient>
    <linearGradient id="book" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#8E2F22" /><stop offset="1" stopColor="#3E120C" /></linearGradient>
    <linearGradient id="shelf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#6a4a2a" /><stop offset="1" stopColor="#2a1a0c" /></linearGradient>
    <radialGradient id="stage" cx="0.5" cy="0.55" r="0.6"><stop offset="0" stopColor="#3a2510" /><stop offset="0.55" stopColor="#160e07" /><stop offset="1" stopColor="#080605" /></radialGradient>
    <radialGradient id="floor" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="rgba(255,181,71,0.22)" /><stop offset="1" stopColor="rgba(255,181,71,0)" /></radialGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18" /></filter>
    <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" /></filter>
  </defs>
);

// a square sticky note; peel: 0 flat -> 1 lifted (bottom edge curls up toward the viewer)
const Note: React.FC<{x: number; y: number; s?: number; rot?: number; peel?: number; o?: number; glow?: number; text?: string; tsize?: number}> =
  ({x, y, s = 1, rot = 0, peel = 0, o = 1, glow = 0, text, tsize = 44}) => {
  const S = 260, h = S / 2, lift = peel * 0.55;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={o}>
      {glow > 0 && <rect x={-h - 30} y={-h - 30} width={S + 60} height={S + 60} rx={40} fill={GOLD} opacity={0.45 * glow} filter="url(#blur)" />}
      <rect x={-h + 10} y={-h + 18 + peel * 40} width={S - 8} height={S - 10} rx={6} fill="rgba(0,0,0,0.45)" filter="url(#soft)" />
      <g transform={`translate(0 ${-h}) scale(1 ${1 - lift}) translate(0 ${h})`}>
        <rect x={-h} y={-h} width={S} height={S} rx={6} fill="url(#note)" />
        <rect x={-h} y={-h} width={S} height={34} rx={6} fill="rgba(255,255,255,0.18)" />
        <path d={`M ${-h} ${h - 40} Q 0 ${h - 22 - 30 * peel} ${h} ${h - 40} L ${h} ${h} L ${-h} ${h} Z`} fill={`rgba(160,95,10,${0.12 + 0.25 * peel})`} />
        <rect x={-h + 8} y={-h + 6} width={S - 16} height={5} rx={2} fill="rgba(255,255,255,0.65)" />
        {text && <text x={0} y={12} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={tsize} fill="rgba(70,40,0,0.85)">{text}</text>}
      </g>
    </g>
  );
};

const Bottle: React.FC<{x: number; y: number; s?: number; rot?: number; dust?: number}> = ({x, y, s = 1, rot = 0, dust = 0}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <ellipse cx={0} cy={6} rx={130} ry={18} fill="rgba(0,0,0,0.55)" />
    <path d="M -110 0 L -110 -250 Q -110 -300 -60 -310 L 60 -310 Q 110 -300 110 -250 L 110 0 Q 0 14 -110 0 Z" fill="url(#bottle)" />
    <path d="M -40 -310 L -26 -380 L 26 -380 L 40 -310 Z" fill="url(#gold)" />
    <path d="M -10 -380 L -4 -440 L 4 -440 L 10 -380 Z" fill="#E7A23A" />
    <rect x={-84} y={-230} width={168} height={150} rx={12} fill="rgba(255,248,232,0.92)" />
    <text x={0} y={-168} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={50} fill="#5a3306">GLUE</text>
    <text x={0} y={-118} textAnchor="middle" fontFamily={SANS} fontWeight={700} fontSize={26} fill="#8a5a1a">LAB SAMPLE</text>
    <rect x={-92} y={-292} width={20} height={270} rx={10} fill="rgba(255,255,255,0.35)" />
    {dust > 0 && <>
      <path d="M -112 -250 Q -110 -300 -60 -312 L 60 -312 Q 110 -300 112 -250 L 112 -236 L -112 -236 Z" fill={`rgba(170,160,145,${0.75 * dust})`} />
      <path d={`M -40 -312 L -26 -382 L 26 -382 L 40 -312`} fill={`rgba(170,160,145,${0.6 * dust})`} />
      <path d={`M 110 -200 Q 170 -260 230 -230 M 110 -200 Q 175 -200 230 -230 M 140 -238 Q 160 -210 180 -205`} stroke={`rgba(230,225,215,${0.5 * dust})`} strokeWidth={2} fill="none" />
    </>}
  </g>
);

const Stamp: React.FC<{x: number; y: number; s: number; rot: number; o: number; text: string; color: string; flip?: number}> = ({x, y, s, rot, o, text, color, flip = 1}) => o <= 0 ? null : (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s * flip} ${s})`} opacity={o}>
    <rect x={-210} y={-62} width={420} height={124} rx={16} fill="rgba(12,8,6,0.55)" stroke={color} strokeWidth={12} />
    <rect x={-194} y={-46} width={388} height={92} rx={8} fill="none" stroke={color} strokeWidth={4} opacity={0.8} />
    <text x={0} y={27} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={84} letterSpacing={6} fill={color}>{text}</text>
  </g>
);

const Book: React.FC<{x: number; y: number; open: number; s?: number; children?: React.ReactNode}> = ({x, y, open, s = 1, children}) => {
  const PW = 330, PH = 440;
  const cover = Math.cos(open * Math.PI);          // 1 closed -> -1 fully open (right cover swings to the left)
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={PH / 2 + 24} rx={PW * 1.15} ry={26} fill="rgba(0,0,0,0.55)" />
      {/* back cover + left page (visible once open) */}
      <rect x={-PW - 14} y={-PH / 2 - 12} width={PW * 2 + 28} height={PH + 24} rx={14} fill="url(#book)" opacity={span(open, 0.25, 0.5)} />
      <rect x={0} y={-PH / 2 - 12} width={PW + 14} height={PH + 24} rx={14} fill="url(#book)" />
      <g opacity={span(open, 0.3, 0.6)}>
        <rect x={-PW} y={-PH / 2} width={PW - 4} height={PH} rx={6} fill="url(#cream)" />
        {[0, 1, 2, 3].map((k) => [0, 1, 2, 3, 4].map((j) => <line key={k + '-' + j} x1={-PW + 30} x2={-34} y1={-PH / 2 + 60 + k * 95 + j * 9} y2={-PH / 2 + 60 + k * 95 + j * 9} stroke="rgba(80,60,30,0.45)" strokeWidth={2} />))}
      </g>
      <rect x={4} y={-PH / 2} width={PW - 4} height={PH} rx={6} fill="url(#cream)" />
      {[0, 1, 2, 3].map((k) => [0, 1, 2, 3, 4].map((j) => <line key={k + '_' + j} x1={34} x2={PW - 30} y1={-PH / 2 + 60 + k * 95 + j * 9} y2={-PH / 2 + 60 + k * 95 + j * 9} stroke="rgba(80,60,30,0.45)" strokeWidth={2} />))}
      {[0, 1, 2, 3].map((k) => [0, 1, 2, 3, 4, 5].map((j) => <ellipse key={k + 'n' + j} cx={60 + j * 42} cy={-PH / 2 + 60 + k * 95 + ((j * 7 + k * 3) % 5) * 9} rx={8} ry={6} fill="rgba(60,40,20,0.7)" />))}
      {children}
      {/* front cover swinging open around the spine */}
      {cover > -0.98 && <g transform={`scale(${cover} 1)`}>
        <rect x={0} y={-PH / 2 - 12} width={PW + 14} height={PH + 24} rx={14} fill={cover > 0 ? 'url(#book)' : '#5a1d14'} />
        {cover > 0.2 && <>
          <rect x={40} y={-PH / 2 + 30} width={PW - 66} height={PH - 60} rx={10} fill="none" stroke="rgba(255,200,120,0.55)" strokeWidth={4} />
          <text x={(PW + 14) / 2} y={-30} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={58} letterSpacing={4} fill="url(#gold)">HYMNS</text>
          <text x={(PW + 14) / 2} y={30} textAnchor="middle" fontFamily={SANS} fontWeight={700} fontSize={30} fill="rgba(255,210,140,0.8)">CHOIR</text>
        </>}
      </g>}
    </g>
  );
};

// a paper bookmark strip (cream, or yellow once it has the glue)
const Slip: React.FC<{x: number; y: number; rot?: number; s?: number; yellow?: number; peel?: number; dab?: number; glow?: number; o?: number}> = ({x, y, rot = 0, s = 1, yellow = 0, peel = 0, dab = 0, glow = 0, o = 1}) => {
  const w = 110, h = 300;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} opacity={o}>
      {glow > 0 && <rect x={-w / 2 - 26} y={-h / 2 - 26} width={w + 52} height={h + 52} rx={30} fill={GOLD} opacity={0.5 * glow} filter="url(#blur)" />}
      <rect x={-w / 2 + 8} y={-h / 2 + 14 + peel * 30} width={w} height={h} rx={5} fill="rgba(0,0,0,0.35)" filter="url(#soft)" />
      <g transform={`translate(0 ${-h / 2}) scale(1 ${1 - 0.5 * peel}) translate(0 ${h / 2})`}>
        <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={5} fill="url(#cream)" />
        <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={5} fill="url(#note)" opacity={yellow} />
        <rect x={-w / 2 + 6} y={-h / 2 + 5} width={w - 12} height={4} rx={2} fill="rgba(255,255,255,0.7)" />
        {dab > 0 && <rect x={-w / 2 + 6} y={-h / 2 + 14} width={(w - 12) * dab} height={26} rx={10} fill="url(#gold)" opacity={0.95} />}
      </g>
    </g>
  );
};

const Big: React.FC<{y: number; size: number; color: string; o: number; s?: number; children: React.ReactNode; glow?: string; ls?: number}> =
  ({y, size, color, o, s = 1, children, glow, ls = -1}) => o <= 0 ? null : (
  <div style={{position: 'absolute', left: 0, width: W, top: y - size * 0.6, textAlign: 'center', fontFamily: SANS, fontWeight: 800,
    fontSize: size, lineHeight: 1.2, letterSpacing: ls, color, opacity: o, transform: `scale(${s})`,
    textShadow: glow ? `0 0 40px ${glow}, 0 4px 24px rgba(0,0,0,0.6)` : '0 4px 24px rgba(0,0,0,0.6)'}}>{children}</div>
);
const Tag: React.FC<{x: number; y: number; o: number; color: string; children: React.ReactNode; s?: number; size?: number}> = ({x, y, o, color, children, s = 1, size = 54}) => o <= 0 ? null : (
  <div style={{position: 'absolute', left: x - 300, width: 600, top: y - 34, textAlign: 'center', opacity: o, transform: `scale(${s})`}}>
    <span style={{fontFamily: SANS, fontWeight: 800, fontSize: size, color, padding: '4px 20px', borderRadius: 14, background: 'rgba(12,10,8,0.78)',
      border: `3px solid ${color}`, boxShadow: `0 0 26px ${color}55`, whiteSpace: 'nowrap'}}>{children}</span>
  </div>
);

// background: dim drifting paper squares (the world of notes), a fifth of the foreground's speed
const BOKEH = [...Array(30)].map((_, i) => ({x: random('bx' + i) * W, y: 480 + random('by' + i) * 1200, r: 14 + random('br' + i) * 34, sp: 8 + random('bs' + i) * 16, ph: random('bp' + i) * 6, rot: random('bt' + i) * 40 - 20}));
const DUST = [...Array(40)].map((_, i) => ({x: 340 + random('dx' + i) * 400, d: random('dd' + i), sp: 60 + random('ds' + i) * 80}));
const BIRDS = [...Array(5)].map((_, i) => ({dx: (random('wx' + i) - 0.5) * 900, dy: -500 - random('wy' + i) * 500, d: i * 0.22, r: (random('wr' + i) - 0.5) * 140}));
const MUSIC = [...Array(8)].map((_, i) => ({x: 300 + random('mx' + i) * 480, d: random('md' + i) * 1.5, sp: 90 + random('ms' + i) * 60}));
const GRID = [...Array(12)].map((_, i) => ({c: i % 4, r: Math.floor(i / 4), d: random('gd' + i) * 0.5, rot: (random('gr' + i) - 0.5) * 14}));

export const Film: React.FC<{captions?: boolean}> = ({captions = true}) => {
  const fr = useCurrentFrame(), t = fr / FPS;
  const {L} = T;
  const scene = L.filter((s) => t >= s - 0.001).length - 1;   // 0..9, cut on each line start
  const sIn = pop(t, L[Math.max(0, scene)] , 0.5);                  // each scene settles in
  const camS = 1.05 - 0.05 * sIn + 0.03 * Math.sin(t * 0.7);
  const camX = 18 * Math.sin(t * 0.6), camY = 14 * Math.cos(t * 0.5);
  const shake = (at: number, a = 14) => (t > at && t < at + 0.35 ? a * Math.sin((t - at) * 70) * (1 - (t - at) / 0.35) : 0);

  let svg: React.ReactNode = null, html: React.ReactNode = null;

  if (scene <= 0) {
    // ---------- l01 hook: the note slaps down, peels away: a glue bottle; FAILED slams on ----------
    const peel = ez(span(t, T.glue - 0.15, T.glue + 0.45));
    const noteY = lerp(lerp(780, 1040, ez(span(t, 0, 0.35))), -300, ein(span(t, T.glue + 0.2, T.glue + 0.9)));
    const st = pop(t, T.failed - 0.05, 0.3);
    svg = <>
      <ellipse cx={540} cy={1290} rx={420} ry={60} fill="url(#floor)" />
      <g transform={`translate(${shake(T.failed, 12)} 0)`}><Bottle x={540} y={1290} s={1.15} /></g>
      <Stamp x={540} y={1225} s={lerp(2.2, 0.85, st)} rot={-12} o={span(t, T.failed - 0.05, T.failed + 0.05)} text="FAILED" color={CORAL} />
      <Note x={540 + 20 * peel} y={noteY} s={2.1} rot={lerp(-4, 18, peel)} peel={peel} glow={1 - peel} />
    </>;
  } else if (scene === 1) {
    // ---------- l02 1968: the glue is meant to hold a steel weight ----------
    const lift = ez(span(t, T.strong - 0.3, T.strong + 0.5));
    const slide = ez(span(t, L[1] + 0.15, L[1] + 1.3));
    const wob = 1 + 0.12 * Math.sin(t * 7) * (1 - lift * 0.6);
    const yr = Math.round(lerp(1940, 1968, ez(span(t, L[1], L[1] + 0.9))));
    svg = <>
      <rect x={180} y={720} width={720} height={36} rx={10} fill="url(#shelf)" />
      <ellipse cx={540} cy={770 + 6 * (wob - 1) * 4} rx={60 * wob} ry={30 / wob + 6} fill="url(#gold)" />
      <path d={`M 520 770 L 520 ${lerp(1300, 880, lift)} L 560 ${lerp(1300, 880, lift)} L 560 770 Z`} fill="url(#gold)" opacity={lift} />
      <ellipse cx={540} cy={1430} rx={300} ry={40} fill="rgba(0,0,0,0.5)" />
      <g transform={`translate(${lerp(1450, 540, slide) + shake(L[1] + 1.3, 8)} ${lerp(1320, 1080, lift)}) rotate(${-6 * (1 - slide) * Math.sin(t * 12)})`}>
        <path d="M -60 -200 Q 0 -260 60 -200" stroke="url(#steel)" strokeWidth={22} fill="none" />
        <path d="M -200 -190 L 200 -190 L 250 110 L -250 110 Z" fill="url(#steel)" />
        <text x={0} y={-20} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={86} fill="#1f252c">1 TON</text>
      </g>
    </>;
    html = <>
      <Big y={600} size={150} color={GOLD} o={pop(t, L[1], 0.4)} glow="rgba(255,181,71,0.5)">{yr}</Big>
      <Tag x={540} y={1560} o={span(t, T.silver - 0.1, T.silver + 0.2)} color={HOT}>SPENCER SILVER · 3M</Tag>
      <Tag x={540} y={1650} o={span(t, T.strong - 0.2, T.strong + 0.1)} color="#C9D2DC">GOAL: SUPER STRONG</Tag>
    </>;
  } else if (scene === 2) {
    // ---------- l03 weak: the weight drops; a strip sticks, peels right off, no mess ----------
    const drop = ein(span(t, L[2] + 0.15, T.weak + 0.1));
    const stretch = span(t, L[2], L[2] + 0.4);
    const stick = ez(span(t, T.stuck - 0.35, T.stuck));
    const peel = ez(span(t, T.peeled - 0.1, T.peeled + 0.5));
    const away = eio(span(t, T.peeled + 0.25, T.mess + 0.2));
    const clean = span(t, T.mess - 0.2, T.mess + 0.3);   // T.mess: just after 'off' (the surface left behind)
    const pane = span(t, T.weak + 0.2, T.stuck - 0.4);
    svg = <>
      <g opacity={1 - pane}>
        <rect x={180} y={620} width={720} height={36} rx={10} fill="url(#shelf)" />
        <ellipse cx={540} cy={670} rx={60} ry={30} fill="url(#gold)" />
        <path d={`M 525 670 L ${532} ${lerp(780, 980, stretch)} L 548 ${lerp(780, 980, stretch)} L 555 670 Z`} fill="url(#gold)" opacity={1 - drop} />
        <g transform={`translate(${540 + shake(T.weak + 0.1, 10)} ${lerp(980, 1320, drop)})`}>
          <path d="M -60 -200 Q 0 -260 60 -200" stroke="url(#steel)" strokeWidth={22} fill="none" />
          <path d="M -200 -190 L 200 -190 L 250 110 L -250 110 Z" fill="url(#steel)" />
          <text x={0} y={-20} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={86} fill="#1f252c">1 TON</text>
        </g>
      </g>
      <g opacity={pane}>
        <rect x={190} y={760} width={700} height={620} rx={30} fill="#1d1510" stroke="rgba(255,200,120,0.35)" strokeWidth={4} />
        <rect x={210} y={780} width={40} height={580} rx={20} fill="rgba(255,255,255,0.05)" />
        {clean > 0 && [0, 1, 2].map((k) => { const a = pulse(t, T.mess - 0.1 + k * 0.15, 0.6); const cx = 470 + k * 80, cy = 1040 + (k % 2) * 60;
          return <path key={k} d={`M ${cx} ${cy - 40 * a} L ${cx + 8} ${cy - 8} L ${cx + 40 * a} ${cy} L ${cx + 8} ${cy + 8} L ${cx} ${cy + 40 * a} L ${cx - 8} ${cy + 8} L ${cx - 40 * a} ${cy} L ${cx - 8} ${cy - 8} Z`} fill={HOT} />; })}
        <Slip x={540 + 120 * away} y={lerp(lerp(640, 1070, stick), 820, away)} rot={lerp(-10, 0, stick) + 14 * away} s={1.5} yellow={0} peel={peel * (1 - away)} dab={1} o={span(t, T.weak + 0.3, T.stuck - 0.35)} />
      </g>
    </>;
    html = <>
      <Tag x={540} y={1560} o={span(t, T.weak - 0.1, T.weak + 0.15)} color={GOLD}>WEAK GLUE</Tag>
      <Tag x={540} y={1660} o={span(t, T.peeled - 0.1, T.peeled + 0.2)} color={HOT}>PEELS RIGHT OFF</Tag>
    </>;
  } else if (scene === 3) {
    // ---------- l04 years on a shelf: dust gathers, the calendar flips, NO USE ----------
    const k = span(t, L[3] + 0.2, L[4] - 0.3);
    const year = 1968 + Math.min(5, Math.floor(k * 6));
    const flip = (k * 6) % 1;
    svg = <>
      <rect x={120} y={1290} width={840} height={40} rx={10} fill="url(#shelf)" />
      <Bottle x={420} y={1290} s={0.95} dust={k} />
      <Stamp x={420} y={1245} s={0.5} rot={-8} o={1} text="FAILED" color={CORAL} />
      {DUST.map((d, i) => { const y = 600 + ((t * d.sp + d.d * 900) % 700); return <circle key={i} cx={d.x} cy={y} r={2.5} fill="rgba(220,210,190,0.45)" />; })}
      <g transform="translate(760 1010)">
        <rect x={-120} y={-150} width={240} height={280} rx={16} fill="url(#cream)" />
        <rect x={-120} y={-150} width={240} height={70} rx={16} fill={CORAL} />
        <text x={0} y={60} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={86 * (1 + 0.12 * Math.max(0, 1 - flip / 0.25) * (k < 1 && k > 0 ? 1 : 0))} fill="#3a2410">{year}</text>
      </g>
    </>;
    html = <>
      <Tag x={540} y={1600} o={span(t, T.nobody - 0.1, T.nobody + 0.2)} color={CORAL}>NO USE</Tag>
    </>;
  } else if (scene === 4) {
    // ---------- l05 1974: the hymn book, Art Fry, a problem ----------
    const inn = ez(span(t, L[4], L[4] + 0.7));
    const q = pop(t, T.problem - 0.1, 0.4);
    svg = <>
      <ellipse cx={540} cy={1330} rx={420} ry={60} fill="url(#floor)" />
      <g transform={`translate(${lerp(700, 0, inn)} 0) rotate(${3 * Math.sin(t * 2.2)} 760 1300)`}>
        {[0, 1, 2].map((i) => <Slip key={i} x={640 + i * 95} y={850 - 40 * Math.abs(Math.sin(t * 3.1 + i * 1.7)) * span(t, L[4] + 0.6, L[4] + 1)} rot={10 * Math.sin(t * 4 + i * 2)} s={0.8} />)}
        <Book x={540} y={1080} open={0} s={1.15} />
      </g>
      {q > 0 && <text x={790} y={840} textAnchor="middle" fontFamily={SANS} fontWeight={800} fontSize={200 * q} fill={HOT} transform={`rotate(${8 * Math.sin(t * 5)} 790 780)`}>?</text>}
    </>;
    html = <>
      <Big y={600} size={150} color={GOLD} o={pop(t, L[4], 0.4)} glow="rgba(255,181,71,0.5)">1974</Big>
      <Tag x={540} y={1560} o={span(t, T.art - 0.1, T.art + 0.2)} color={HOT}>ART FRY · 3M</Tag>
    </>;
  } else if (scene === 5) {
    // ---------- l06 the book opens; the paper bookmarks fly out like birds ----------
    const open = ez(span(t, L[5], L[5] + 0.6));
    svg = <>
      <ellipse cx={540} cy={1340} rx={460} ry={60} fill="url(#floor)" />
      <Book x={540} y={1090} open={open} s={1.15} />
      {BIRDS.map((b, i) => { const k = ein(span(t, T.falling - 0.4 + b.d, T.falling + 1.4 + b.d));
        const flap = Math.sin(t * 16 + i) * 22 * Math.min(1, k * 4);
        return <Slip key={i} x={540 + 60 + i * 30 + b.dx * k} y={1000 + b.dy * k + 600 * k * k} rot={b.r * k + flap} s={1.0 - 0.2 * k} />; })}
      {MUSIC.map((m, i) => { const y = 1000 - ((t - L[5]) * m.sp + m.d * 120); const o = span(t, L[5] + 0.3 + m.d * 0.5, L[5] + 0.8 + m.d * 0.5) * (1 - span(y, 700, 560));
        return o > 0 ? <text key={i} x={m.x + 20 * Math.sin(t * 2 + i)} y={y} fontSize={56} fill={GOLD} opacity={o * 0.8} fontFamily={SANS}>♪</text> : null; })}
    </>;
    html = <>
      <Tag x={540} y={1600} o={span(t, T.book - 0.2, T.book + 0.1)} color={HOT}>HYMN BOOK</Tag>
    </>;
  } else if (scene === 6) {
    // ---------- l07 a dab of the glue: the slip turns yellow, sticks to the page, peels clean, sticks again ----------
    const dab = ez(span(t, T.little - 0.1, T.little + 0.5));
    const stick1 = ez(span(t, T.stuck2 - 0.35, T.stuck2));
    const peel = ez(span(t, T.peeled2 - 0.1, T.peeled2 + 0.45));
    const move = eio(span(t, T.peeled2 + 0.35, T.clean + 0.35));
    const stick2 = span(t, T.clean + 0.15, T.clean + 0.35);
    const x = lerp(lerp(860, 690, stick1), 400, move);
    const y = lerp(lerp(800, 1060, stick1), 1060, move) - 90 * Math.sin(Math.PI * move);
    svg = <>
      <ellipse cx={540} cy={1340} rx={460} ry={60} fill="url(#floor)" />
      <Book x={540} y={1090} open={1} s={1.15} />
      {stick1 > 0.95 && t < T.stuck2 + 0.4 && <circle cx={690} cy={1060} r={60 + 200 * span(t, T.stuck2, T.stuck2 + 0.4)} fill="none" stroke={HOT} strokeWidth={6} opacity={1 - span(t, T.stuck2, T.stuck2 + 0.4)} />}
      <Slip x={x} y={y} rot={lerp(lerp(14, 0, stick1), -4, move)} s={1.05} yellow={dab} dab={dab} peel={stick2 > 0 ? 0 : peel * (1 - move * 0.5)} glow={dab * 0.6} />
      {move > 0.3 && <g opacity={span(t, T.peeled2 + 0.4, T.peeled2 + 0.7) * (1 - span(t, T.clean + 1.0, T.clean + 1.4))}>
        {[0, 1].map((k) => { const a = pulse(t, T.peeled2 + 0.45 + k * 0.2, 0.6); const cx = 670 + k * 50, cy = 1010 + k * 70;
          return <path key={k} d={`M ${cx} ${cy - 34 * a} L ${cx + 7} ${cy - 7} L ${cx + 34 * a} ${cy} L ${cx + 7} ${cy + 7} L ${cx} ${cy + 34 * a} L ${cx - 7} ${cy + 7} L ${cx - 34 * a} ${cy} L ${cx - 7} ${cy - 7} Z`} fill={HOT} />; })}
      </g>}
    </>;
    html = <>
      <Tag x={540} y={1600} o={span(t, T.little - 0.1, T.little + 0.2)} color={GOLD}>SILVER'S WEAK GLUE</Tag>
    </>;
  } else if (scene === 7) {
    // ---------- l08 the weak glue was the point: FAILED flips to FEATURE, the note sticks and peels on it ----------
    const flip = span(t, T.point - 0.3, T.point - 0.05);
    const f = Math.cos(Math.PI * flip);
    const cyc = (t - L[7]) * 1.6;
    const peel = Math.max(0, Math.sin(cyc * Math.PI)) * 0.45;
    svg = <>
      <ellipse cx={540} cy={1330} rx={420} ry={60} fill="url(#floor)" />
      <Stamp x={540} y={1260} s={1.1} rot={-6 + 6 * flip} o={1} text={f > 0 ? 'FAILED' : 'FEATURE'} color={f > 0 ? CORAL : GOLD} flip={Math.max(0.4, Math.abs(f))} />
      <Note x={540} y={900} s={1.6} rot={-3 + 4 * Math.sin(t * 1.3)} peel={peel} glow={0.6 + 0.4 * pulse(t, T.point, 0.6)} />
    </>;
    html = <>
      <Big y={1500} size={60} color={HOT} o={span(t, T.point - 0.1, T.point + 0.2)} glow="rgba(255,181,71,0.4)">STICKS · PEELS · STICKS AGAIN</Big>
    </>;
  } else if (scene === 8) {
    // ---------- l09 1980: the note becomes a pad; notes fly out and tile the stage ----------
    const out = (i: number) => ez(span(t, T.sale - 0.3 + GRID[i].d, T.sale + 0.5 + GRID[i].d));
    svg = <>
      {GRID.map((g, i) => { const k = out(i); const tx = 225 + g.c * 210, ty = 830 + g.r * 200;
        return <Note key={i} x={lerp(540, tx, k)} y={lerp(1150, ty, k)} s={lerp(0.5, 0.66, k)} rot={g.rot * k} o={span(k, 0, 0.1)} />; })}
      {[...Array(8)].map((_, i) => <Note key={'p' + i} x={540} y={1150 - i * 6} s={0.95} rot={0} o={1 - span(t, T.america - 0.2, T.america + 0.4)} />)}
    </>;
    html = <>
      <Big y={600} size={150} color={GOLD} o={pop(t, L[8], 0.4)} glow="rgba(255,181,71,0.5)">1980</Big>
      <Tag x={540} y={1530} o={span(t, T.postit - 0.1, T.postit + 0.2)} s={1.15} color={GOLD} size={52}>POST-IT NOTE</Tag>
    </>;
  } else {
    // ---------- l10 twelve years: 1968 drop -> 1980 note, the line draws, 12 YEARS ----------
    const draw = eio(span(t, L[9] - 0.1, T.twelve + 0.6));
    const yrs = Math.max(2, Math.round(12 * draw));
    const end = ez(span(t, T.failed2, T.failed2 + 0.6));
    svg = <>
      <line x1={200} x2={880} y1={1100} y2={1100} stroke="rgba(255,220,170,0.2)" strokeWidth={10} strokeLinecap="round" />
      <line x1={200} x2={lerp(200, 880, draw)} y1={1100} y2={1100} stroke={GOLD} strokeWidth={10} strokeLinecap="round" />
      {[...Array(13)].map((_, i) => <line key={i} x1={200 + i * 680 / 12} x2={200 + i * 680 / 12} y1={1080} y2={1120} stroke={i / 12 <= draw ? GOLD : 'rgba(255,220,170,0.25)'} strokeWidth={5} />)}
      <ellipse cx={200} cy={990} rx={48} ry={58} fill="url(#gold)" />
      {(() => { const fl = span(t, T.failed2 + 0.2, T.failed2 + 0.5); const f = Math.cos(Math.PI * fl);
        return <Stamp x={250} y={1180} s={0.5 + 0.06 * pulse(t, T.failed2 + 0.5, 0.5)} rot={-10} o={1} text={f > 0 ? 'FAILED' : 'FEATURE'} color={f > 0 ? CORAL : GOLD} flip={Math.max(0.4, Math.abs(f))} />; })()}
      <Note x={880} y={970 - 10 * Math.sin(t * 3) * end} s={0.55 + 0.08 * pulse(t, T.twelve + 0.6, 0.5) + 0.08 * end} rot={6} o={span(draw, 0.85, 1)} glow={span(draw, 0.9, 1)} />
      {[...Array(6)].map((_, i) => { const y = 1500 - ((t - L[9]) * (60 + i * 14) + i * 90) % 900; return <Note key={'u' + i} x={140 + i * 160} y={y} s={0.16} rot={20 * Math.sin(t + i)} o={0.35} />; })}
    </>;
    html = <>
      <Big y={1300} size={46} color="rgba(255,225,180,0.85)" o={1}>
        <span style={{display: 'inline-block', width: 360, textAlign: 'left', marginLeft: 20}}>1968</span><span style={{display: 'inline-block', width: 360, textAlign: 'right'}}>1980</span>
      </Big>
      <Big y={800} size={150} color={GOLD} o={span(draw, 0.02, 0.1)} glow="rgba(255,181,71,0.5)" s={1 + 0.08 * pulse(t, T.twelve + 0.6, 0.5)}>{yrs} YEARS</Big>
    </>;
  }

  return (
    <AbsoluteFill style={{background: '#080605'}}>
      <Audio src={staticFile('mix.wav')} />
      <svg width={1080} height={1920} style={{position: 'absolute'}}>
        <Defs />
        <rect width={1080} height={1920} fill="url(#stage)" />
        {BOKEH.map((b, i) => { const y = ((b.y - t * b.sp) % 1300 + 1300) % 1300 + 450; const o = 0.06 + 0.05 * Math.sin(t * 0.8 + b.ph);
          return <rect key={i} x={b.x + camX * 0.2} y={y} width={b.r * 2} height={b.r * 2} rx={4} fill={NOTE} opacity={o} transform={`rotate(${b.rot} ${b.x + b.r} ${y + b.r})`} filter="url(#soft)" />; })}
        <g transform={`translate(${540 + camX} ${1000 + camY}) scale(${camS}) translate(-540 -1000)`}>{svg}</g>
      </svg>
      <AbsoluteFill style={{transform: `translate(${camX * 0.5}px, ${camY * 0.5}px)`}}>{html}</AbsoluteFill>
      {captions && <Captions t={t} words={words} lines={T.captions} accent={GOLD} font={SANS} scrim="12,8,6" />}
    </AbsoluteFill>
  );
};
