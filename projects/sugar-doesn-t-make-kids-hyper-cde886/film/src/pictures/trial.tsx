// Beats 1-4: the hook kid, the blind-trial calendar (two days, the same kid), the parent's eye.
import React from 'react';
import {interpolate} from 'remotion';
import {alpha, color, line, motion} from '../brand/tokens';
import {ramp} from '../families/parts';
import {Adult, Cube, Cup, Kid, Scribbles, Svg, bounce} from './draw';
import type {Picture, PictureProps} from './index';

/** Hook: one kid already mid-bounce, coral scribbles, a coral sugar cube in his hand. A parent's arm points on
 *  "swear"; on "Blind" a blindfold slides across his eyes; on "no" the scribbles flatten and the bounce settles. */
const HyperKid: React.FC<PictureProps> = ({t, fps, since, stage, anchors}) => {
  const fr = Math.round(t * fps);
  const point = ramp(since(anchors.swear), motion.base);
  const blind = ramp(since(anchors.blind), motion.base);
  const calm = ramp(since(anchors.calm), motion.slow);
  const cx = stage.left + stage.width * 0.6, feet = (stage.top + stage.height) - 10;
  const hop = bounce(t, 2.4, 70) * (1 - calm);
  const arms = (0.6 + 0.4 * Math.sin(t * 15)) * (1 - calm);
  const s = 1.55;
  return (
    <Svg>
      <Scribbles cx={cx} cy={feet - hop - 180 * s} r={215} amp={1 - calm} fr={fr} seed="hk" n={7} />
      <Kid x={cx} y={feet} s={s} hop={hop} arms={arms} blind={blind}
        hand={<Cube x={0} y={-8} size={56} fill={color.problem} rot={t * 90 * (1 - calm)} />} />
      {/* the parent: head and pointing arm, whole inside the frame (frame 0) */}
      <g transform={`translate(${stage.left + 80},${stage.top + 330})`}>
        <path d={`M 40 120 L ${40 + 60 + point * 140} ${110 - point * 40}`} stroke={color.paper} strokeWidth={22} strokeLinecap="round" />
        <circle cx={40 + 60 + point * 150} cy={108 - point * 42} r={16} fill={color.paper} />
        <rect x={-80} y={80} width={150} height={260} rx={50} fill={color.surface} stroke={color.muted} strokeWidth={line.connector} />
        <circle cx={0} cy={20} r={72} fill={color.paper} stroke={color.shade} strokeWidth={line.connector} />
        <path d="M -74 10 C -74 -80 74 -80 74 10 C 50 -30 -50 -30 -74 10 Z" fill={color.edge} />
        <circle cx={26} cy={18} r={8} fill={color.ink} />
        <path d="M 14 56 Q 34 46 50 56" fill="none" stroke={color.ink} strokeWidth={6} strokeLinecap="round" />
      </g>
    </Svg>
  );
};

/** Two calendar pages (day one, day two) with the same kid; a coral cube drops into day one's cup on "sugar", a teal
 *  one into day two's on "fake"; on "Nobody" blindfolds land on the kid(s), the parent, then the researcher. */
const Calendar: React.FC<PictureProps> = ({t, fps, since, stage, anchors}) => {
  const ks = since(anchors.sugar), kf = since(anchors.fake), kn = since(anchors.nobody);
  // centred on the frame (x 195-885), not the stage: the camera push spreads the edges (scorer: 24 px from the left)
  const pageW = 320, gap = 50, top = stage.top + 80, pageH = 330;
  const pages = [540 - gap / 2 - pageW, 540 + gap / 2];
  const fall = (k: number) => interpolate(k, [0, 12], [-260, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const blindK = (d: number) => ramp(kn - d, motion.fast + 4);
  const second = ramp(kf + 10, motion.base); // day two's page turns in just before "fake"
  return (
    <Svg>
      {pages.map((x, i) => {
        const on = i === 0 ? 1 : Math.max(second, ramp(since(anchors.sugar) - 20, motion.base));
        const k = i === 0 ? ks : kf, fill = i === 0 ? color.problem : color.second;
        const cupX = x + pageW * 0.74, cupY = top + pageH - 30;
        return (
          <g key={i} opacity={0.35 + 0.65 * on} transform={`translate(0 ${(1 - on) * 30})`}>
            <rect x={x} y={top} width={pageW} height={pageH} rx={22} fill={color.surface} stroke={color.edge} strokeWidth={line.rule} />
            <rect x={x} y={top} width={pageW} height={46} rx={22} fill={k >= 0 ? fill : color.edge} />
            {[0.25, 0.5, 0.75].map((u) => <rect key={u} x={x + pageW * u - 8} y={top - 22} width={16} height={44} rx={8} fill={color.muted} stroke={color.shade} strokeWidth={line.hair} />)}
            <Kid x={x + pageW * 0.36} y={top + pageH - 22} s={0.74} hop={bounce(t, 1.1, 10, i * 0.5)} blind={blindK(0)} look={0.6} />
            {k >= 0 && <Cube x={cupX} y={cupY - 120 + fall(k)} size={44} fill={fill} rot={k < 12 ? k * 8 : 0} glow={1 - ramp(k - 12, 20)} />}
            <Cup x={cupX} y={cupY} s={0.95} />
          </g>
        );
      })}
      <Adult x={stage.left + 150} y={(stage.top + stage.height)} s={0.58} blind={blindK(9)} />
      <Adult x={(stage.left + stage.width) - 150} y={(stage.top + stage.height)} s={0.58} coat blind={blindK(18)} arm={0.3}
        hand={<rect x={-30} y={-40} width={60} height={80} rx={8} fill={color.edge} stroke={color.paper} strokeWidth={line.hair} />} />
    </Svg>
  );
};

/** The parent's eye opens on "see" and looks down at a calm kid; on "hyper" coral scribbles appear only inside the
 *  eye's reflection. A slow blink near the end. */
const Eye: React.FC<PictureProps> = ({t, fps, dur, since, stage, anchors}) => {
  const fr = Math.round(t * fps);
  const open0 = ramp(since(anchors.see) + 6, motion.slow);
  const blinkT = dur - 0.9, blink = t > blinkT && t < blinkT + 0.3 ? Math.sin(((t - blinkT) / 0.3) * Math.PI) : 0;
  const open = Math.max(0.12, (0.25 + 0.75 * open0) * (1 - blink));
  const hy = ramp(since(anchors.hyper), motion.base);
  const cx = stage.left + stage.width / 2, cy = stage.top + 230, w = 340, h = 190 * open;
  const look = Math.sin(t * 0.9) * 10;
  const kidX = cx + 40 + Math.sin(t * 0.7) * 20;
  return (
    <Svg>
      <defs>
        <clipPath id="eye-open"><path d={`M ${cx - w} ${cy} Q ${cx} ${cy - h * 1.6} ${cx + w} ${cy} Q ${cx} ${cy + h * 1.6} ${cx - w} ${cy} Z`} /></clipPath>
        <clipPath id="iris"><circle cx={cx + look} cy={cy + 30} r={150} /></clipPath>
      </defs>
      <path d={`M ${cx - w - 40} ${cy} Q ${cx} ${cy - h * 1.9 - 40} ${cx + w + 40} ${cy} Q ${cx} ${cy + h * 1.9 + 40} ${cx - w - 40} ${cy} Z`} fill={color.surface} />
      <g clipPath="url(#eye-open)">
        <rect x={cx - w} y={cy - 400} width={w * 2} height={800} fill={color.paper} />
        <circle cx={cx + look} cy={cy + 30} r={150} fill={color.muted} />
        <circle cx={cx + look} cy={cy + 30} r={70} fill={color.shade} />
        <g clipPath="url(#iris)" opacity={hy}>
          <Scribbles cx={cx + look} cy={cy + 20} r={95} amp={1} fr={fr} seed="eye" n={6} />
          <Kid x={cx + look} y={cy + 85} s={0.32} hop={bounce(t, 2.4, 12)} arms={0.8} />
        </g>
        <ellipse cx={cx + look - 60} cy={cy - 40} rx={26} ry={18} fill={alpha(color.paper, 0.85)} />
      </g>
      <path d={`M ${cx - w} ${cy} Q ${cx} ${cy - h * 1.6} ${cx + w} ${cy}`} fill="none" stroke={color.shade} strokeWidth={line.connector * 2} strokeLinecap="round" />
      <path d={`M ${cx - w} ${cy} Q ${cx} ${cy + h * 1.6} ${cx + w} ${cy}`} fill="none" stroke={color.shade} strokeWidth={line.connector} strokeLinecap="round" />
      {Array.from({length: 7}, (_, i) => {
        const u = (i + 1) / 8, x = cx - w + 2 * w * u, y = cy - (1 - (2 * u - 1) ** 2) * h * 0.8 - 4;
        return <line key={i} x1={x} y1={y} x2={x + (u - 0.5) * 50} y2={y - 34 * open} stroke={color.shade} strokeWidth={line.connector} strokeLinecap="round" />;
      })}
      {/* the real kid below: calm, standing still */}
      <Kid x={kidX} y={(stage.top + stage.height) - 6} s={0.72} look={-0.5} />
      <path d={`M ${cx} ${cy + h + 40} L ${kidX} ${(stage.top + stage.height) - 230}`} stroke={alpha(color.muted, 0.6)} strokeWidth={line.rule} strokeDasharray="14 14" strokeDashoffset={-t * 40} opacity={open0} />
    </Svg>
  );
};

export const HYPER_KID: Picture = {d2: HyperKid};
export const CALENDAR: Picture = {d2: Calendar};
export const EYE: Picture = {d2: Eye};
