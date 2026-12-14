// The missing dollar: the film's objects, drawn flat from the tokens (motion-graphics pack). One look per state
// (the film's visual language):
//   paid money (what the friends handed over)  -> `second` bills
//   returned money (the $5 change, then $2 + $3) -> `signal` bills (the thing to follow)
//   the riddle's "missing" dollar               -> a `muted` dashed outline, never a real bill
//   a ghost copy (counted twice)                -> translucent `signal` fill with a dashed edge
//   the riddle's wrong sum ($29)                -> `problem`
// Amounts printed on bills, tags and the till display are the riddle's own (research.json F01-F07, F10).
import React from 'react';
import {random} from 'remotion';
import {alpha, color, font, line, type, weight, type ColorRole} from '../brand/tokens';

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const easeIO = (x: number) => { const u = clamp01(x); return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; };
/** A point on a quadratic arc from a to b that rises `lift` px above the straight line. */
export const arc = (ax: number, ay: number, bx: number, by: number, lift: number, u: number) => {
  const cx = (ax + bx) / 2, cy = Math.min(ay, by) - lift;
  const v = 1 - u;
  return {x: v * v * ax + 2 * v * u * cx + u * u * bx, y: v * v * ay + 2 * v * u * cy + u * u * by};
};
/** 0 -> 1 -> 0 bump over d frames from k = 0. */
export const bump = (k: number, d: number) => (k < 0 || k > d ? 0 : Math.sin((k / d) * Math.PI));

export type BillMode = 'real' | 'ghost' | 'missing';
export const Bill: React.FC<{x: number; y: number; w: number; h: number; role?: ColorRole; value?: string; rot?: number; o?: number;
  mode?: BillMode; glow?: number; s?: number}> = ({x, y, w, h, role = 'second', value, rot = 0, o = 1, mode = 'real', glow = 0, s = 1}) => {
  if (o <= 0.001 || s <= 0.001) return null;
  const r = Math.min(w, h) * 0.12;
  const fill = mode === 'real' ? color[role] : mode === 'ghost' ? alpha(color[role], 0.16) : 'none';
  const edge = mode === 'real' ? 'none' : mode === 'ghost' ? color[role] : color.muted;
  const dash = mode === 'real' ? undefined : `${Math.max(8, h * 0.2)} ${Math.max(6, h * 0.13)}`;
  const fs = h >= 110 ? type.h2 : h >= 80 ? type.body : type.label;
  const ink = mode === 'real' ? color.ink : mode === 'ghost' ? color[role] : color.muted;
  return (
    <g className="qa-graphic" opacity={o} transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}
      style={glow > 0 ? {filter: `drop-shadow(0 0 ${Math.round(18 * glow)}px ${alpha(color.signal, 0.9 * glow)})`} : undefined}>
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={r} fill={fill} stroke={edge} strokeWidth={line.rule} strokeDasharray={dash} />
      {mode === 'real' && (
        <>
          <rect x={-w / 2 + h * 0.1} y={-h / 2 + h * 0.1} width={w - h * 0.2} height={h * 0.8} rx={r * 0.6} fill="none"
            stroke={alpha(color.ink, 0.3)} strokeWidth={line.hair} />
          {!value && <ellipse cx={0} cy={0} rx={h * 0.26} ry={h * 0.26} fill={alpha(color.ink, 0.16)} />}
        </>
      )}
      {value && h >= 44 && (
        <text className="qa-text" x={0} y={fs * 0.36} textAnchor="middle" fill={ink}
          style={{fontFamily: font.headline, fontWeight: weight.headline, fontSize: fs}}>{value}</text>
      )}
    </g>
  );
};

/** On-picture text (amounts on tags and totals): tokens only, marked qa-text. */
export const Tag: React.FC<{x: number; y: number; text: string; role?: ColorRole; size?: keyof typeof type; o?: number; s?: number;
  anchor?: 'start' | 'middle' | 'end'; face?: 'headline' | 'body'}> = ({x, y, text, role = 'paper', size = 'label', o = 1, s = 1, anchor = 'middle', face = 'headline'}) =>
  o <= 0.001 ? null : (
    <g opacity={o} transform={`translate(${x} ${y}) scale(${s})`}>
      <text className="qa-text" x={0} y={type[size] * 0.36} textAnchor={anchor} fill={color[role]}
        style={{fontFamily: font[face], fontWeight: face === 'headline' ? weight.headline : weight.body, fontSize: type[size]}}>{text}</text>
    </g>
  );

/** A friend (head and shoulders), or the bellhop (pillbox cap, uniform, a pocket). y is the head's centre. */
export const Person: React.FC<{x: number; y: number; s?: number; bellhop?: boolean; o?: number; pocketGlow?: number}> = ({x, y, s = 1, bellhop, o = 1, pocketGlow = 0}) => (
  <g className="qa-graphic" opacity={o} transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -86 160 Q -86 64 0 64 Q 86 64 86 160 Z" fill={bellhop ? color.surface : alpha(color.muted, 0.75)}
      stroke={bellhop ? color.paper : 'none'} strokeWidth={line.rule} />
    <circle cx={0} cy={0} r={48} fill={color.paper} />
    {bellhop && (
      <>
        <rect x={-38} y={-78} width={76} height={36} rx={6} fill={color.paper} />
        <rect x={-50} y={-46} width={100} height={10} rx={5} fill={color.muted} />
        <circle cx={-30} cy={100} r={6} fill={color.paper} />
        <circle cx={-30} cy={128} r={6} fill={color.paper} />
        <rect x={14} y={98} width={48} height={36} rx={6} fill={pocketGlow > 0 ? alpha(color.signal, 0.35 * pocketGlow) : 'none'}
          stroke={pocketGlow > 0.05 ? color.signal : color.paper} strokeWidth={line.rule} />
      </>
    )}
  </g>
);
/** Where a bill goes into the bellhop's pocket, in canvas px. */
export const pocketOf = (x: number, y: number, s = 1) => ({x: x + 38 * s, y: y + 116 * s});

/** The hotel till: a counter-top register with a display (what is inside) and a slot bills go into. x, y = centre. */
export const Till: React.FC<{x: number; y: number; w: number; h: number; display: string; lit?: number; o?: number}> = ({x, y, w, h, display, lit = 0, o = 1}) => {
  const L = x - w / 2, T = y - h / 2;
  return (
    <g opacity={o}>
      <g className="qa-graphic">
        <rect x={L} y={T} width={w} height={h} rx={line.rule * 4} fill={color.surface} stroke={lit > 0.05 ? color.second : color.muted} strokeWidth={line.rule} />
        <rect x={L + w * 0.1} y={T + h * 0.08} width={w * 0.8} height={h * 0.32} rx={line.rule * 2} fill={color.shade} />
        <rect x={L + w * 0.18} y={T + h * 0.52} width={w * 0.64} height={line.connector * 2} rx={line.connector} fill={color.shade} />
        <rect x={L + w * 0.06} y={T + h * 0.7} width={w * 0.88} height={h * 0.22} rx={line.rule * 2} fill="none" stroke={color.edge} strokeWidth={line.rule} />
        <rect x={x - w * 0.12} y={T + h * 0.79} width={w * 0.24} height={line.connector} rx={line.hair} fill={color.muted} />
      </g>
      <text className="qa-text" x={x} y={T + h * 0.24 + type.h2 * 0.36} textAnchor="middle" fill={color.second}
        style={{fontFamily: font.headline, fontWeight: weight.headline, fontSize: type.h2}}>{display}</text>
    </g>
  );
};
/** The till's slot, where bills disappear. */
export const slotOf = (x: number, y: number, h: number) => ({x, y: y - h / 2 + h * 0.52 + line.connector});

/** The film's world behind every scene (registered as `world`, drawn by the families' Backdrop on the film clock):
 *  bill outlines drifting up through the frame at different sizes and speeds, about a fifth of the foreground's
 *  speed, muted and low-contrast so they never compete (money in circulation). */
export const Drift: React.FC<{t: number}> = ({t}) => (
  <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
    {Array.from({length: 18}, (_, i) => {
      const sp = 22 + random(`ds${i}`) * 26, span = 2300;
      const y = ((((random(`dy${i}`) * span - t * sp) % span) + span) % span) - 190;
      const x = 40 + random(`dx${i}`) * 1000 + Math.sin(t * 0.6 + i) * 24;
      const rot = (random(`dr${i}`) - 0.5) * 60 + t * 7 * (i % 2 ? 1 : -1);
      const sc = 0.8 + random(`dz${i}`) * 0.9;
      return <rect key={i} x={-70} y={-33} width={140} height={66} rx={10} fill="none" stroke={alpha(color.muted, 0.12)} strokeWidth={line.connector}
        transform={`translate(${x} ${y}) rotate(${rot}) scale(${sc})`} />;
    })}
  </svg>
);

/** A horizontal bracket over a span (ticks down at both ends), drawn left to right by u. */
export const Bracket: React.FC<{x1: number; x2: number; y: number; u: number; role?: ColorRole}> = ({x1, x2, y, u, role = 'paper'}) => {
  if (u <= 0) return null;
  const xe = lerp(x1, x2, clamp01(u));
  return (
    <g className="qa-graphic" stroke={color[role]} strokeWidth={line.rule} fill="none" strokeLinecap="round">
      <path d={`M ${x1} ${y + 26} L ${x1} ${y} L ${xe} ${y}`} />
      {u >= 1 && <path d={`M ${x2} ${y} L ${x2} ${y + 26}`} />}
    </g>
  );
};

/** The friends' 27 paid dollars as $1 bills: three rows of nine (each friend paid $9). Bill centre by index. */
export const PILE = {w: 74, h: 38, gap: 8, cols: 9, x0: 100};
export const pileXY = (i: number, top: number, rowStep: number) => {
  const c = i % PILE.cols, r = Math.floor(i / PILE.cols);
  return {x: PILE.x0 + PILE.w / 2 + c * (PILE.w + PILE.gap), y: top + r * rowStep};
};
export const PILE_RIGHT = PILE.x0 + PILE.cols * PILE.w + (PILE.cols - 1) * PILE.gap;
