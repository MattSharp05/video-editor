// The pictures of "Two trains and a fly", one per scene (script.md's table). All share one set (world.tsx) and the
// fixed stage camera; each scene sets puzzle time tau from its own clock and its cues (words), so a new voice re-times
// it. On-screen numbers are drawn here as tags, each from research.json: 100 km / 50 km/h (F01), 75 km/h (F02),
// 50 + 50 = 100 km/h and 1 hour (F03), 60 km and 12 km (F05, F07), 50 km meeting mark (F09), running sum (F08), 75 km (F04).
import React from 'react';
import {STAGE_CAM, assertCameraClear} from '../../kit/move';
import type {Picture, PictureProps} from '../index';
import {
  Fly, GapBar, L, LEGS, LIVERY, NOSE_H, RULER_Z, Ruler, Set, Tag, Trail, Train, after, flyAt, leftNose, rightNose, smooth, toWorld, trailPoints,
  type V3,
} from './world';

const useCue = ({since, anchors, fps}: PictureProps) => (id: string) => since(anchors[id]) / fps; // seconds since a cue
const frameOf = (pp: PictureProps) => Math.round(pp.t * pp.fps);
// the camera never comes near the set (nearest prop ~10 units away); checked once per picture as the kit asks
const clear = () => assertCameraClear('push', STAGE_CAM, [{name: 'near train', center: toWorld(0, 0.3, 0), radius: 1.2}]);
const TrackFrame: React.FC<{children: React.ReactNode}> = ({children}) => {
  const o = toWorld(0, 0, 0), x = toWorld(1, 0, 0);
  return <group position={o} rotation={[0, Math.atan2(-(x[2] - o[2]), x[0] - o[0]), 0]}>{children}</group>;
};

/** the world at puzzle time tau: trains, fly, trail */
const World: React.FC<{tau: number; fr: number; fly?: number; trail?: number; ruler?: number; flat?: (k: number) => number; showFly?: boolean}> = ({tau, fr, fly = 1, trail = 1, ruler = 0, flat, showFly = true}) => {
  const f = flyAt(tau);
  return (
    <group>
      <Set />
      <Ruler o={ruler} />
      <TrackFrame>
        <Train u={leftNose(tau)} facing={1} livery={LIVERY.left} />
        <Train u={rightNose(tau)} facing={-1} livery={LIVERY.right} />
        {showFly && <Fly at={[f.x, f.y + 0.09, 0]} dir={f.dir} fr={fr} o={fly} />}
      </TrackFrame>
      <Trail pts={trailPoints(tau, flat).map(([x, y, z]) => [x, y + 0.09, z] as V3)} o={trail} />
    </group>
  );
};
const flyTip = (tau: number): V3 => { const f = flyAt(tau); return [f.x, f.y + 0.09, 0]; };
const rulerAt = (u: number): V3 => [u * L, 0.02, RULER_Z];

// 1 · hook: both trains already rolling in, the fly already leaving the left nose; only the fly and trail move fast.
const Hook: React.FC<PictureProps> = (pp) => {
  clear();
  const tau = 0.06 + 0.06 * pp.t; // render redo: faster than v1 (0.045/s), the motion preview flagged 1-3 s as a hold
  return <World tau={tau} fr={frameOf(pp)} />;
};
// 2 · the setup: the ruler fades in under the track (0 .. 100 km on "hundred"), a 50 km/h tag rides each train.
const Setup: React.FC<PictureProps> = (pp) => {
  const c = useCue(pp);
  const tau = 0.3 + 0.04 * pp.t, r = after(-0.2, 0.6, pp.t), hu = after(0, 0.35, c('hundred')), fi = after(0, 0.3, c('fifty'));
  return (
    <group>
      <World tau={tau} fr={frameOf(pp)} ruler={r} />
      <Tag text="0" at={rulerAt(0)} anchor="below" o={r} px={38} />
      <Tag text="100 km" at={rulerAt(1)} anchor="below" o={hu} px={40} ax={1.2} lift={2} />
      <Tag text="50 km/h" at={[leftNose(tau) * L - 0.7, 0.5, 0]} o={fi} px={40} />
      <Tag text="50 km/h" at={[rightNose(tau) * L + 0.7, 0.5, 0]} o={fi} px={40} />
    </group>
  );
};
// 3 · the fly: its 75 km/h tag rides beside it; it reaches the right nose and turns back (trail now has one bend).
const Zips: React.FC<PictureProps> = (pp) => {
  const c = useCue(pp);
  const tau = Math.min(0.9, 0.46 + 0.42 * smooth(pp.p));
  const sv = after(0, 0.3, c('seventy'));
  return (
    <group>
      <World tau={tau} fr={frameOf(pp)} ruler={0.5} />
      <Tag text="75 km/h" at={flyTip(tau)} lift={40} o={sv} role="signal" px={42} />
    </group>
  );
};
// 4 · the guess: everything slows to a crawl; HOW FAR? pulses once beside the fly. (hold)
const Guess: React.FC<PictureProps> = (pp) => {
  const c = useCue(pp);
  const tau = 0.9 + 0.004 * pp.t;
  const g = c('guess'), pulse = 1 + 0.12 * Math.sin(Math.PI * Math.min(1, Math.max(0, g / 0.5)));
  return (
    <group>
      <World tau={tau} fr={frameOf(pp)} ruler={0.5} />
      <Tag text="HOW FAR?" at={flyTip(tau)} lift={44} px={52} o={after(-0.1, 0.4, pp.t)} scale={pulse} role="signal" />
    </group>
  );
};
// 5 · add every zig-zag: replay from just before the first turn; "60 km" lands on leg one, "12 km" on leg two,
//     then legs too small to label pile up.
const legTop = (k: number): V3 => { const lg = LEGS[k]; return [((lg.u0 + lg.u1) / 2) * L, NOSE_H + 0.16 * Math.abs(lg.u1 - lg.u0) * L + 0.09, 0]; };
const Sum: React.FC<PictureProps> = (pp) => {
  const c = useCue(pp);
  const tau = 1 - 0.23 * Math.pow(0.32, pp.t / 1.5);
  return (
    <group>
      <World tau={tau} fr={frameOf(pp)} ruler={0.5} />
      <Tag text="60 km" at={legTop(0)} o={after(0, 0.3, c('sixty'))} role="signal" px={42} />
      <Tag text="12 km" at={legTop(1)} lift={22} o={after(0, 0.3, c('twelve'))} role="signal" px={40} />
    </group>
  );
};
// 6 · never end: the legs keep halving into a pile between the nearly met trains.
const Never: React.FC<PictureProps> = (pp) => {
  const tau = 1 - 0.02 * Math.pow(0.2, pp.t / 1.2);
  return <World tau={tau} fr={frameOf(pp)} ruler={0.5} />;
};
// 7 · watch the gap: back near the start (after the wipe), both whole trains in frame (render redo: tau 0 put the red
//     train off the left edge); the fly and trail dim; the gap between the noses lights.
const Gap: React.FC<PictureProps> = (pp) => {
  const c = useCue(pp);
  const tau = 0.26 + 0.01 * pp.t, g = after(0, 0.35, c('gap'));
  return (
    <group>
      <World tau={tau} fr={frameOf(pp)} ruler={0.7} fly={0.35} trail={0.3} />
      <GapBar tau={tau} o={g} />
      <Tag text="gap" at={[0.5 * L, NOSE_H + 0.35, 0]} o={g} role="second" px={44} />
    </group>
  );
};
// 8 · the gap shrinks from both ends at once: 50 + 50 = 100 km/h.
const Close: React.FC<PictureProps> = (pp) => {
  const c = useCue(pp);
  const tau = 0.28 + 0.22 * (0.6 * smooth(pp.p) + 0.4 * pp.p); // picks up where the gap scene left the trains
  const h = after(0, 0.35, c('hundred')), fi = after(0, 0.3, c('fifty'));
  return (
    <group>
      <World tau={tau} fr={frameOf(pp)} ruler={0.7} showFly={false} trail={0} />
      <GapBar tau={tau} o={1} arrows={1} />
      <Tag text="50 km/h" at={[leftNose(tau) * L - 0.6, 0, 0.3]} anchor="below" o={fi} px={38} />
      <Tag text="50 km/h" at={[rightNose(tau) * L + 0.6, 0, 0.3]} anchor="below" o={fi} px={38} />
      <Tag text="50 + 50 = 100 km/h" at={[0.5 * L, NOSE_H + 0.55, 0]} o={h} role="second" px={46} />
    </group>
  );
};
// 9 · one hour: a clock above the gap runs 0:00 -> 1:00 as the bar closes; the trains meet at the 50 km mark.
const clock = (tau: number) => (tau >= 0.999 ? '1:00' : `0:${String(Math.min(59, Math.floor(tau * 60))).padStart(2, '0')}`);
const Hour: React.FC<PictureProps> = (pp) => {
  const c = useCue(pp);
  const hourAt = Math.max(0.6, pp.t - c('exactly')); // seconds from the scene start to "exactly": 1:00 as it is said
  const tau = 0.5 + 0.5 * Math.min(1, pp.t / hourAt);
  const done = c('hour') >= 0;
  return (
    <group>
      <World tau={tau} fr={frameOf(pp)} ruler={0.7} showFly={false} trail={0} />
      <GapBar tau={tau} o={1 - after(0, 0.3, c('hour'))} />
      <Tag text={done ? '1 HOUR' : clock(tau)} at={[0.5 * L, NOSE_H + 0.7, 0]} role="second" px={done ? 64 : 52} />
      <Tag text="50 km" at={rulerAt(0.5)} anchor="below" o={after(0, 0.3, c('hour'))} px={40} />
    </group>
  );
};
// 10 · the whole hour again: the fly lit with its 75 km/h tag, zig-zagging while the clock runs beside it.
const Replay: React.FC<PictureProps> = (pp) => {
  const c = useCue(pp);
  const tau = Math.min(1, 0.02 + (0.98 * pp.p) / 0.93);
  return (
    <group>
      <World tau={tau} fr={frameOf(pp)} ruler={0.5} />
      <Tag text="75 km/h" at={flyTip(tau)} lift={40} o={after(0, 0.3, c('seventy'))} role="signal" px={42} />
      <Tag text={clock(tau)} at={[0.5 * L, 1.75, 0]} px={48} />
    </group>
  );
};
// 11 · payoff: the trail's legs lay down straight along the ruler one after another, end to end; a running sum ticks
//     60 -> 72 -> 74.4 -> 75 as they land; 75 KM on "seventy-five". From 0.6 s the fly runs the straightened 75 km
//     line again and again (render redo: the motion preview flagged 40-42 s as sparse).
const SUMS = ['60 km', '60 + 12 = 72 km', '60 + 12 + 2.4 = 74.4 km', '60 + 12 + 2.4 + … = 75 km'];
const Payoff: React.FC<PictureProps> = (pp) => {
  const c = useCue(pp);
  const land = [0.15, 0.85, 1.4, 1.8]; // seconds after the cut each leg (the rest together) lies flat
  const flat = (k: number) => after(land[Math.min(k, 3)], 0.5, pp.t);
  const n = land.filter((s) => pp.t >= s + 0.5).length;
  const sv = c('seventy');
  return (
    <group>
      <World tau={1} fr={frameOf(pp)} ruler={1} flat={flat} showFly={false} />
      {pp.t > 0.6 && (() => { const ph = ((pp.t - 0.6) % 1.4) / 1.4; return (
        <TrackFrame><Fly at={[0.75 * L * smooth(ph), 0.11 + 0.05 * Math.sin(Math.PI * ph), RULER_Z - 0.14]} dir={1} fr={frameOf(pp)} o={after(0.6, 0.3, pp.t) * (1 - after(0.85, 0.15, ph))} /></TrackFrame>); })()}
      <Tag text="0" at={rulerAt(0)} anchor="below" px={38} />
      <Tag text="100 km" at={rulerAt(1)} anchor="below" px={38} ax={1.2} lift={2} />
      {n > 0 && <Tag text={SUMS[n - 1]} at={[0.3 * L, 1.55, 0.3]} px={42} role="paper" />}
      <Tag text="75 KM" at={[0.42 * L, 0.9, 0.3]} anchor="above" lift={0} px={84} role="signal" o={after(0, 0.3, sv)} scale={1 + 0.1 * Math.sin(Math.PI * Math.min(1, Math.max(0, sv / 0.4)))} />
    </group>
  );
};

export const TRAIN_PICTURES: Record<string, Picture> = {
  'trains-hook': {d3: Hook}, 'trains-setup': {d3: Setup}, 'trains-zips': {d3: Zips}, 'trains-guess': {d3: Guess},
  'trains-sum': {d3: Sum}, 'trains-never': {d3: Never}, 'trains-gap': {d3: Gap}, 'trains-close': {d3: Close},
  'trains-hour': {d3: Hour}, 'trains-replay': {d3: Replay}, 'trains-payoff': {d3: Payoff},
};
