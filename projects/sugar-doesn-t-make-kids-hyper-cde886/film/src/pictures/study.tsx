// Beats 5-11: the party, the two groups of mums with the same cup (told / rating / closer), the caveat row, the payoff.
import React from 'react';
import {interpolate} from 'remotion';
import {alpha, color, line, motion} from '../brand/tokens';
import {ramp} from '../families/parts';
import {Adult, Balloon, Cake, Clipboard, Cube, Cup, Glow, Kid, Scribbles, Svg, Table, bounce} from './draw';
import type {Picture, PictureProps} from './index';

const SM = 1.0; // mums' scale
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const mix = (a: string, b: string, k: number) => {
  const p = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const [x, y] = [p(a), p(b)];
  return `rgb(${x.map((v, i) => Math.round(v + (y[i] - v) * k)).join(',')})`;
};

/** A party table: cake (never glows), balloons, kids running a game of tag in front. `fun` 0..1 lights the game. */
const PartyScene: React.FC<{t: number; x0: number; x1: number; floor: number; s: number; fun: number; arrive: number; bh?: number}> = ({t, x0, x1, floor, s, fun, arrive, bh = 330}) => {
  const w = x1 - x0, tableY = floor - 210 * s;
  const speed = 1 + fun * 1.4;
  return (
    <g>
      <Glow x={x0 + w * 0.5} y={floor - 120 * s} r={w * 0.55} k={fun * (0.75 + 0.25 * Math.sin(t * 8))} />
      {[0.1, 0.24, 0.8, 0.93].map((u, i) => (
        <g key={i} transform={`translate(0 ${(1 - arrive) * 260})`} opacity={arrive}>
          <Glow x={x0 + w * u} y={tableY - bh * s} r={110 * s} k={fun} />
          <Balloon x={x0 + w * u} y={tableY - bh * s + Math.sin(t * 2 + i) * 10} r={52 * s} fill={fun > 0.3 ? mix(color.muted, color.signal, fun) : color.muted} sway={Math.sin(t * 1.6 + i) * 8} />
        </g>
      ))}
      <Table x0={x0 + w * 0.2} x1={x0 + w * 0.8} y={tableY} />
      <Cake x={x0 + w * 0.5} y={tableY} s={s * 1.1} flame={Math.sin(t * 20)} />
      {[0, 1, 2].map((i) => {
        const u = ((t * 0.22 * speed + i / 3) % 1);
        const x = x0 + w * (0.08 + 0.84 * u) - (1 - arrive) * w;
        return <Kid key={i} x={x} y={floor} s={0.62 * s} hop={bounce(t, 2 * speed, 30 * s, i * 0.3)} arms={0.5 + 0.5 * fun}
          lean={8} hat={fun > 0.3 ? mix(color.muted, color.signal, fun) : color.muted} />;
      })}
    </g>
  );
};

const Party: React.FC<PictureProps> = ({t, since, stage, anchors}) => {
  const arrive = ramp(since(anchors.parties) + 8, motion.slow);
  const fun = ramp(since(anchors.fun), motion.slow);
  return <Svg><PartyScene t={t} x0={stage.left} x1={(stage.left + stage.width)} floor={(stage.top + stage.height) - 10} s={1.25} fun={fun} arrive={Math.max(0.25, arrive)} /></Svg>;
};

// ── the two groups (one study): left = told sugar (coral tag), right = told sugar-free (teal tag)
const groups = (stage: PictureProps['stage']) => {
  const floor = (stage.top + stage.height) - 60;
  return {floor, mums: [stage.left + 95, stage.left + stage.width / 2 + 100], boys: [stage.left + 315, (stage.left + stage.width) - 85]};
};

type Mode = 'told' | 'rating' | 'closer';
const Mums = (mode: Mode): React.FC<PictureProps> => {
  const Comp: React.FC<PictureProps> = ({t, fps, since, stage, anchors}) => {
    const fr = Math.round(t * fps);
    const {floor, mums, boys} = groups(stage);
    const told = mode === 'told';
    const slide = told ? ramp(since(anchors.told), motion.slow) : 1;
    const tagL = told ? ramp(since(anchors.sugar), motion.slow) : 1;
    const tagR = told ? ramp(since(anchors.free), motion.slow) : 1;
    const flip = told ? ramp(since(anchors.flip), motion.base) : 0;
    const rated = mode === 'rating' ? ramp(since(anchors.rated), motion.slow * 2) : 0;
    const hyper = mode === 'rating' ? ramp(since(anchors.hyper), motion.base) : 0;
    const closer = mode === 'closer' ? ramp(since(anchors.closer), motion.slow * 1.5) : 0;
    const hop = mode === 'rating' ? bounce(t, 1.6, 26) : bounce(t, 0.8, 6);
    const mumX = [mums[0] + closer * 75, mums[1]];
    return (
      <Svg>
        <defs>
          <clipPath id="cone"><path d={`M ${mumX[0] + 20} ${floor - 395 * SM} L ${boys[0] + 280} ${floor - 480} L ${boys[0] + 280} ${floor + 40} Z`} /></clipPath>
        </defs>
        {[0, 1].map((i) => {
          const tag = i === 0 ? tagL : tagR, fill = i === 0 ? color.problem : color.second;
          const cupX = boys[i] + (i === 0 ? 95 : -95) * 0 + 0, cupY = floor + 4;
          const cx = interpolate(slide, [0, 1], [stage.left + stage.width / 2, boys[i] - 95], clamp);
          const bub = i === 0 ? tagL : tagR;
          return (
            <g key={i}>
              <Adult x={mumX[i]} y={floor} s={SM} lean={i === 0 ? closer * 8 : told ? Math.sin(t * 1.9 + i * 1.3) * 4 : 0}
                arm={mode === 'rating' ? 0.15 : 0}
                hand={mode === 'rating' ? <Clipboard x={10} y={40} s={0.95} fill={(i === 0 ? 0.88 : 0.3) * rated} /> : undefined} />
              <Kid x={boys[i]} y={floor} s={0.8} hop={told ? bounce(t + i * 0.37, 1.1 + i * 0.2, 14) : hop} look={i === 0 ? -0.6 : -0.6} />
              {/* the same white cup, with the tag the mum was told */}
              <g>
                <Cup x={cx} y={cupY} s={0.8} tip={flip} />
                {flip > 0 && <Cube x={cx - 30 * flip} y={cupY - 90 - 80 * flip + Math.sin(t * 3 + i) * 10 * flip} size={36} fill={color.second} glow={flip} />}
                <Tag x={cx + 22} y={cupY - 66} fill={fill} k={tag} />
              </g>
              {/* what the researcher told the mum: a bubble with the cube colour (no words in the picture) */}
              {told && bub > 0 && (
                <g transform={`translate(${mumX[i] + 80},${floor - 530 + Math.sin(t * 2.3 + i * 2) * 8}) scale(${bub})`}>
                  <path d="M -60 -50 L 60 -50 Q 80 -50 80 -30 L 80 20 Q 80 40 60 40 L -10 40 L -40 70 L -30 40 L -60 40 Q -80 40 -80 20 L -80 -30 Q -80 -50 -60 -50 Z"
                    fill={color.paper} stroke={color.shade} strokeWidth={line.rule} />
                  <Cube x={0} y={-5} size={46} fill={fill} />
                </g>
              )}
              {mode === 'closer' && (
                <g opacity={0.95}>
                  {(() => {
                    const a = mumX[i] + 40, b = boys[i] - 40, y = floor + 40;
                    const col = i === 0 ? color.problem : color.muted;
                    return (
                      <>
                        <line x1={a} y1={y} x2={b} y2={y} stroke={col} strokeWidth={line.connector} strokeDasharray="16 12" />
                        <line x1={a} y1={y - 18} x2={a} y2={y + 18} stroke={col} strokeWidth={line.connector} />
                        <line x1={b} y1={y - 18} x2={b} y2={y + 18} stroke={col} strokeWidth={line.connector} />
                      </>
                    );
                  })()}
                </g>
              )}
            </g>
          );
        })}
        {mode === 'rating' && (
          <>
            <path d={`M ${mumX[0] + 20} ${floor - 395 * SM} L ${boys[0] + 280} ${floor - 480} M ${mumX[0] + 20} ${floor - 395 * SM} L ${boys[0] + 280} ${floor + 40}`}
              stroke={alpha(color.paper, 0.5)} strokeWidth={line.rule} strokeDasharray="12 12" opacity={rated} />
            <g clipPath="url(#cone)"><Scribbles cx={boys[0]} cy={floor - 190 - hop} r={170} amp={hyper} fr={fr} seed="cone" n={6} /></g>
          </>
        )}
        {mode !== 'told' && <rect x={stage.left + stage.width / 2 + 5} y={stage.top + 60} width={line.rule} height={stage.height - 80} fill={alpha(color.muted, 0.35)} />}
      </Svg>
    );
  };
  return Comp;
};

const Tag: React.FC<{x: number; y: number; fill: string; k: number}> = ({x, y, fill, k}) => {
  if (k <= 0) return null;
  const drop = (1 - k) * -50, swing = Math.sin(k * 10) * (1 - k) * 20;
  return (
    <g transform={`translate(${x},${y + drop}) rotate(${swing})`} opacity={Math.min(1, k * 2)}>
      <line x1={0} y1={0} x2={16} y2={22} stroke={color.paper} strokeWidth={line.rule} />
      <path d="M 10 20 L 26 12 L 84 12 L 84 62 L 26 62 L 10 54 Z" fill={fill} stroke={color.shade} strokeWidth={line.rule} strokeLinejoin="round" />
      <circle cx={24} cy={37} r={5} fill={color.ink} />
      <Cube x={58} y={37} size={24} fill={color.paper} />
    </g>
  );
};

/** Four kids, each with a coral (sugar) and a teal (sugar-free) day line; on "small" one coral line lifts a hair; on
 *  "some" a dotted ring with a question mark circles two kids. Fair, not alarming. */
const Caveat: React.FC<PictureProps> = ({t, since, stage, anchors}) => {
  const draw = ramp(since(anchors.small) + 40, motion.slow * 2);
  const lift = ramp(since(anchors.small), motion.slow);
  const ring = ramp(since(anchors.some), motion.slow);
  const xs = [-1.5, -0.5, 0.5, 1.5].map((u) => 540 + u * 185);   // centred on the frame (scorer: off-centre, 24 px from the left)
  const floor = (stage.top + stage.height) - 20, lineY = stage.top + 150;
  return (
    <Svg>
      {xs.map((x, i) => {
        const up = i === 1 ? lift * 22 : 0, wob = (k: number) => Math.sin(t * 2 + i + k) * 3;
        return (
          <g key={i}>
            <rect x={x - 82} y={lineY - 70} width={164} height={140} rx={16} fill={color.surface} stroke={color.edge} strokeWidth={line.hair} />
            <line x1={x - 62} y1={lineY + 12 + wob(1)} x2={x - 62 + 124 * draw} y2={lineY + 12 + wob(2)} stroke={color.second} strokeWidth={line.connector * 1.4} strokeLinecap="round" />
            <line x1={x - 62} y1={lineY + 4 - up + wob(3)} x2={x - 62 + 124 * draw} y2={lineY + 4 - up + wob(4)} stroke={color.problem} strokeWidth={line.connector * 1.4} strokeLinecap="round" />
            <Kid x={x} y={floor} s={0.78} hop={bounce(t, 0.9, 8, i * 0.4)} look={0} />
          </g>
        );
      })}
      {ring > 0 && (
        <g opacity={ring}>
          <ellipse cx={(xs[1] + xs[2]) / 2} cy={floor - 150} rx={260 * (0.9 + 0.1 * ring)} ry={230} fill="none" stroke={color.paper} strokeWidth={line.rule} strokeDasharray="4 18" strokeLinecap="round" />
          <g transform={`translate(${(xs[1] + xs[2]) / 2},${floor - 430})`}>
            <circle r={38} fill={color.paper} />
            <path d="M -12 -10 Q -12 -24 0 -24 Q 14 -24 14 -10 Q 14 0 0 4 L 0 10" fill="none" stroke={color.ink} strokeWidth={line.connector} strokeLinecap="round" />
            <circle cx={0} cy={22} r={4.5} fill={color.ink} />
          </g>
        </g>
      )}
    </Svg>
  );
};

/** Split payoff: the party glowing amber on top, the SUGAR tag on the white cup below; on "expect" the tag turns amber. */
const Payoff: React.FC<PictureProps> = ({t, since, stage, anchors}) => {
  const party = ramp(since(anchors.party), motion.slow);
  const exp = ramp(since(anchors.expect), motion.slow);
  const mid = stage.top + stage.height * 0.5;
  const cupX = stage.left + stage.width * 0.42, cupY = (stage.top + stage.height) - 40;
  const tagFill = mix(color.problem, color.signal, exp);
  return (
    <Svg>
      <PartyScene t={t} x0={stage.left + 40} x1={(stage.left + stage.width) - 40} floor={mid - 20} s={0.78} bh={200} fun={0.35 + 0.65 * party} arrive={1} />
      <rect x={stage.left + 40} y={mid + 6} width={stage.width - 80} height={line.rule} fill={alpha(color.muted, 0.5)} />
      <Glow x={cupX + 120} y={cupY - 140} r={230} k={exp} />
      <Cup x={cupX} y={cupY} s={1.9} />
      <g transform={`translate(${cupX + 60},${cupY - 120}) scale(${1.9 + 0.15 * exp}) rotate(${Math.sin(t * 2) * 3})`}>
        <Tag x={0} y={0} fill={tagFill} k={1} />
      </g>
    </Svg>
  );
};

export const PARTY: Picture = {d2: Party};
export const MUMS_TOLD: Picture = {d2: Mums('told')};
export const MUMS_RATING: Picture = {d2: Mums('rating')};
export const MUMS_CLOSER: Picture = {d2: Mums('closer')};
export const CAVEAT: Picture = {d2: Caveat};
export const PAYOFF: Picture = {d2: Payoff};
