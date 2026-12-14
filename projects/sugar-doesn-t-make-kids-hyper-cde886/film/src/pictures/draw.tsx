// The film's figures and props, flat SVG (motion-graphics pack): kids, adults, a researcher, cups, sugar cubes, the
// SUGAR tag, the blindfold, the hyper scribbles, a clipboard rating bar, party things. Colour language (whole film):
// problem (coral) = sugar, second (teal) = sugar-free, ink band = blindfold (nobody knows), signal (amber) = the answer.
// Everything else is paper / muted. Coordinates are canvas px; a figure stands on (x, y) = its feet.
import React from 'react';
import {random} from 'remotion';
import {alpha, color, line} from '../brand/tokens';

const OUT = color.shade;
const W = line.connector; // outline width

/** Zig-zag "hyper" scribbles around a figure: amp 1 = wild coral zig-zags, 0 = flat calm lines (muted). */
export const Scribbles: React.FC<{cx: number; cy: number; r: number; amp: number; fr: number; seed: string; n?: number}> = ({cx, cy, r, amp, fr, seed, n = 6}) => {
  const step = Math.floor(fr / 3); // boil on threes
  const col = amp > 0.5 ? color.problem : color.muted;
  return (
    <g opacity={0.35 + 0.65 * Math.max(amp, 0.4)}>
      {Array.from({length: n}, (_, i) => {
        const a = (i / n) * Math.PI * 2 + 0.4 + (random(`${seed}a${i}`) - 0.5) * 0.4;
        const ox = cx + Math.cos(a) * r, oy = cy + Math.sin(a) * r * 1.15;
        const len = r * 0.42, seg = 5;
        const pts = Array.from({length: seg + 1}, (_, k) => {
          const u = k / seg - 0.5;
          const zig = (k % 2 ? 1 : -1) * r * 0.09 * amp * (0.7 + random(`${seed}${i}${k}${step}`) * 0.6);
          const tx = -Math.sin(a), ty = Math.cos(a); // tangent
          return `${ox + tx * u * len + Math.cos(a) * zig},${oy + ty * u * len + Math.sin(a) * zig}`;
        }).join(' ');
        return <polyline key={i} points={pts} fill="none" stroke={col} strokeWidth={W} strokeLinecap="round" strokeLinejoin="round" />;
      })}
    </g>
  );
};

/** A sugar cube (role colour) as a rounded square with a highlight. */
export const Cube: React.FC<{x: number; y: number; size: number; fill: string; rot?: number; glow?: number}> = ({x, y, size, fill, rot = 0, glow = 0}) => (
  <g transform={`translate(${x},${y}) rotate(${rot})`}>
    {glow > 0 && <circle r={size * 1.1} fill={alpha(fill, 0.25 * glow)} />}
    <rect x={-size / 2} y={-size / 2} width={size} height={size} rx={size * 0.18} fill={fill} stroke={OUT} strokeWidth={line.rule} />
    <rect x={-size * 0.3} y={-size * 0.3} width={size * 0.22} height={size * 0.22} rx={size * 0.05} fill={alpha(color.paper, 0.55)} />
  </g>
);

/** A plain white cup (no liquid colour: the source doesn't say the placebo was a drink). */
export const Cup: React.FC<{x: number; y: number; s: number; tip?: number}> = ({x, y, s, tip = 0}) => (
  <g transform={`translate(${x},${y}) rotate(${tip * -28}) scale(${s})`}>
    <path d="M -40 -90 L 40 -90 L 32 0 L -32 0 Z" fill={color.paper} stroke={OUT} strokeWidth={W / s} strokeLinejoin="round" />
    <path d="M 40 -70 C 66 -70 66 -30 36 -28" fill="none" stroke={color.paper} strokeWidth={10} />
    <ellipse cx={0} cy={-90} rx={40} ry={10} fill={alpha(color.muted, 0.8)} stroke={OUT} strokeWidth={line.rule / s} />
  </g>
);

/** The luggage-style SUGAR tag (role colour) on a string, hanging from (x, y). `k` 0..1 clips it on (drops + swings). */
export const Tag: React.FC<{x: number; y: number; s: number; fill: string; k: number; glow?: number}> = ({x, y, s, fill, k, glow = 0}) => {
  if (k <= 0) return null;
  const drop = (1 - Math.min(1, k)) * -60, swing = Math.sin(k * 9) * (1 - Math.min(1, k)) * 18;
  return (
    <g transform={`translate(${x},${y + drop}) rotate(${swing}) scale(${s})`} opacity={Math.min(1, k * 2)}>
      <line x1={0} y1={0} x2={22} y2={34} stroke={color.paper} strokeWidth={4} />
      {glow > 0 && <rect x={0} y={20} width={110} height={64} rx={14} fill={alpha(fill, 0.35 * glow)} transform="scale(1.25) translate(-11,-8)" />}
      <path d="M 18 30 L 40 20 L 110 20 L 110 84 L 40 84 L 18 74 Z" fill={fill} stroke={OUT} strokeWidth={line.rule} strokeLinejoin="round" />
      <circle cx={34} cy={52} r={7} fill={color.ink} />
      <Cube x={78} y={52} size={30} fill={color.paper} />
    </g>
  );
};

/** A child: round head, shirt, legs; `hop` lifts him (px), `arms` 0 = down, 1 = up; `blind` 0..1 slides the band on. */
export const Kid: React.FC<{x: number; y: number; s: number; hop?: number; arms?: number; blind?: number; hat?: string | null;
  lean?: number; hand?: React.ReactNode; look?: number}> = ({x, y, s, hop = 0, arms = 0, blind = 0, hat = null, lean = 0, hand, look = 0}) => {
  const ay = -205 + arms * -80, ax = 70 + arms * 10;
  return (
    <g transform={`translate(${x},${y - hop}) rotate(${lean}) scale(${s})`}>
      <ellipse cx={0} cy={hop / s + 4} rx={60 * Math.max(0.5, 1 - hop / 300)} ry={10} fill={alpha(color.shade, 0.5)} />
      <path d="M -22 -100 L -28 0 M 22 -100 L 28 0" stroke={color.muted} strokeWidth={22} strokeLinecap="round" />
      <path d={`M -40 -190 L ${-ax} ${ay} M 40 -190 L ${ax} ${ay}`} stroke={color.paper} strokeWidth={18} strokeLinecap="round" />
      <rect x={-50} y={-215} width={100} height={125} rx={34} fill={color.muted} stroke={OUT} strokeWidth={W} />
      <circle cx={0} cy={-275} r={58} fill={color.paper} stroke={OUT} strokeWidth={W} />
      <circle cx={-20 + look * 8} cy={-280} r={7} fill={color.ink} />
      <circle cx={20 + look * 8} cy={-280} r={7} fill={color.ink} />
      <path d="M -16 -250 Q 0 -238 16 -250" fill="none" stroke={color.ink} strokeWidth={5} strokeLinecap="round" />
      {blind > 0 && (
        <g transform={`translate(${(1 - blind) * 160},0)`} opacity={Math.min(1, blind * 3)}>
          <rect x={-66} y={-298} width={132} height={34} rx={10} fill={color.ink} stroke={color.paper} strokeWidth={line.hair} />
          <path d="M 64 -284 L 92 -262 M 64 -278 L 86 -250" stroke={color.ink} strokeWidth={10} strokeLinecap="round" />
        </g>
      )}
      {hat && <path d="M -34 -322 L 0 -410 L 34 -322 Z" fill={hat} stroke={OUT} strokeWidth={line.rule} strokeLinejoin="round" />}
      {hand && <g transform={`translate(${ax},${ay})`}>{hand}</g>}
    </g>
  );
};

/** An adult (a mum, a parent): taller, hair, long top. `blind` like Kid. `lean` degrees toward +x. */
export const Adult: React.FC<{x: number; y: number; s: number; blind?: number; lean?: number; coat?: boolean; arm?: number;
  hand?: React.ReactNode; flip?: boolean}> = ({x, y, s, blind = 0, lean = 0, coat = false, arm = 0, hand, flip = false}) => {
  const hx = 70 + arm * 70, hy = -250 - arm * 30;
  return (
    <g transform={`translate(${x},${y}) scale(${flip ? -s : s},${s}) rotate(${flip ? -lean : lean}, 0, 0)`}>
      <ellipse cx={0} cy={4} rx={70} ry={10} fill={alpha(color.shade, 0.5)} />
      <path d="M -24 -150 L -28 0 M 24 -150 L 28 0" stroke={color.edge} strokeWidth={24} strokeLinecap="round" />
      <path d={`M -44 -300 L -70 -170 M 44 -300 L ${hx} ${hy}`} stroke={color.paper} strokeWidth={18} strokeLinecap="round" />
      <rect x={-56} y={-330} width={112} height={coat ? 230 : 190} rx={36} fill={coat ? color.paper : color.surface} stroke={coat ? OUT : color.muted} strokeWidth={W} />
      {coat && <path d="M 0 -326 L 0 -110" stroke={color.muted} strokeWidth={4} />}
      <circle cx={0} cy={-392} r={56} fill={color.paper} stroke={OUT} strokeWidth={W} />
      <path d="M -58 -400 C -58 -470 58 -470 58 -400 C 40 -430 -40 -430 -58 -400 Z" fill={color.edge} />
      <circle cx={-18} cy={-396} r={6.5} fill={color.ink} />
      <circle cx={18} cy={-396} r={6.5} fill={color.ink} />
      <path d="M -14 -370 Q 0 -362 14 -370" fill="none" stroke={color.ink} strokeWidth={5} strokeLinecap="round" />
      {blind > 0 && (
        <g transform={`translate(${(1 - blind) * 160},0)`} opacity={Math.min(1, blind * 3)}>
          <rect x={-64} y={-414} width={128} height={34} rx={10} fill={color.ink} stroke={color.paper} strokeWidth={line.hair} />
        </g>
      )}
      {hand && <g transform={`translate(${hx},${hy})`}>{hand}</g>}
    </g>
  );
};

/** A clipboard with one rating bar (no numbers, no scale marks): `fill` 0..1 of the bar, in the problem colour. */
export const Clipboard: React.FC<{x: number; y: number; s: number; fill: number}> = ({x, y, s, fill}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <rect x={-70} y={-95} width={140} height={190} rx={14} fill={color.edge} stroke={OUT} strokeWidth={line.rule} />
    <rect x={-58} y={-80} width={116} height={164} rx={8} fill={color.paper} />
    <rect x={-26} y={-104} width={52} height={22} rx={6} fill={color.muted} stroke={OUT} strokeWidth={line.rule} />
    <rect x={-22} y={-60} width={44} height={128} rx={8} fill="none" stroke={color.ink} strokeWidth={line.rule} />
    <rect x={-16} y={62 - 116 * fill} width={32} height={116 * fill} rx={5} fill={color.problem} />
  </g>
);

export const Balloon: React.FC<{x: number; y: number; r: number; fill: string; sway: number}> = ({x, y, r, fill, sway}) => (
  <g transform={`translate(${x},${y}) rotate(${sway})`}>
    <path d={`M 0 ${r * 1.15} Q ${r * 0.3} ${r * 2} 0 ${r * 3}`} fill="none" stroke={color.muted} strokeWidth={line.rule} />
    <ellipse cx={0} cy={0} rx={r} ry={r * 1.15} fill={fill} stroke={OUT} strokeWidth={line.rule} />
    <ellipse cx={-r * 0.35} cy={-r * 0.4} rx={r * 0.18} ry={r * 0.28} fill={alpha(color.paper, 0.5)} />
  </g>
);

export const Cake: React.FC<{x: number; y: number; s: number; flame: number}> = ({x, y, s, flame}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <rect x={-90} y={-90} width={180} height={90} rx={14} fill={color.paper} stroke={OUT} strokeWidth={line.rule} />
    <path d="M -90 -60 Q -60 -40 -30 -60 Q 0 -40 30 -60 Q 60 -40 90 -60" fill="none" stroke={color.muted} strokeWidth={8} />
    {[-40, 0, 40].map((cx) => (
      <g key={cx}>
        <rect x={cx - 5} y={-128} width={10} height={38} fill={color.muted} />
        <ellipse cx={cx} cy={-138} rx={7} ry={12 + flame * 3} fill={color.paper} opacity={0.9} />
      </g>
    ))}
  </g>
);

/** A table top with legs, from x0 to x1 at height y. */
export const Table: React.FC<{x0: number; x1: number; y: number}> = ({x0, x1, y}) => (
  <g>
    <rect x={x0} y={y} width={x1 - x0} height={22} rx={8} fill={color.edge} stroke={OUT} strokeWidth={line.rule} />
    <path d={`M ${x0 + 40} ${y + 22} L ${x0 + 40} ${y + 150} M ${x1 - 40} ${y + 22} L ${x1 - 40} ${y + 150}`} stroke={color.edge} strokeWidth={14} />
  </g>
);

/** A soft glow (the answer: signal) behind something. */
export const Glow: React.FC<{x: number; y: number; r: number; k: number; fill?: string}> = ({x, y, r, k, fill = color.signal}) =>
  k <= 0 ? null : (
    <g opacity={k}>
      <circle cx={x} cy={y} r={r} fill={alpha(fill, 0.12)} />
      <circle cx={x} cy={y} r={r * 0.7} fill={alpha(fill, 0.16)} />
      <circle cx={x} cy={y} r={r * 0.42} fill={alpha(fill, 0.2)} />
    </g>
  );

/** A full-canvas SVG layer, as the family expects. */
export const Svg: React.FC<{children: React.ReactNode}> = ({children}) => (
  <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>{children}</svg>
);

/** A bounce: |sin| at `hz` hops per second, height h. */
export const bounce = (t: number, hz: number, h: number, phase = 0) => Math.abs(Math.sin((t * hz + phase) * Math.PI)) * h;
