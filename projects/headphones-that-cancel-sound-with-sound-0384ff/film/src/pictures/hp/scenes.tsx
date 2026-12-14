// The nine pictures of "Headphones that cancel sound with sound", one per line (script.md). Each is a d3 picture in
// the luminous stage: the cabin, the headphone, and the waves acting on the line's words (cues from spec.json).
// Colour meanings: world.tsx header. Lanes are world y; the stage camera frames world y ~0.2-2.7 inside the stage.
import React from 'react';
import * as THREE from 'three';
import {STAGE_CAM, assertCameraClear} from '../../kit/move';
import type {Picture, PictureProps} from '../index';
import {COPY, NOISE, QUIET, VOICE, Cabin, Headphone, Passenger, Spark, Wave, after, along, clamp01, cupPoint, hum, smooth, voice, type V3} from './world';

const N = 150, XR = 2.6;
/** Seconds since a cue (negative before it). */
const useCue = ({since, anchors, fps}: PictureProps) => (id: string) => since(anchors[id]) / fps;
const clear = (pos: V3, scale: number) => assertCameraClear('push', STAGE_CAM, [{name: 'headphone', center: pos, radius: 1.4 * scale}]);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

/** The hum on its way in from the left, ending at the back of the cup (front = how far it has reached). */
const humIn = (x0: number, back: V3, t: number, front = 99, A?: number): V3[] =>
  along(x0, Math.min(back[0], front), N, (x) => [back[1] + hum(x, t, A), back[2]]);

// 1 · hook: the hum is already rolling into the ear cup; on "playing" the speaker answers with a cyan twin.
const HOOK_POS: V3 = [-0.6, 1.4, 0.3];
const Hook: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  clear(HOOK_POS, 1);
  const back = cupPoint([0, 0, 0], HOOK_POS), mouth = cupPoint([0.9, 0, 0], HOOK_POS);
  const front = -2.4 + 1.5 * (t + 1.2);
  const g = after(c('play') + 0.1, 0.9);
  const ear = (x: number): [number, number] => [mouth[1] + hum(x, t) * 0.9, mouth[2]];
  return (
    <group>
      <Cabin t={t} />
      <Headphone pos={HOOK_POS} t={t} s={{micOut: 0.5 + 0.5 * Math.sin(-HUM_W(t) + 0.5), micColor: NOISE, speaker: g, speakerColor: COPY, cone: g}} />
      <Wave pts={humIn(-2.8, back, t, front)} c={NOISE} li={3} />
      {front > back[0] + 0.2 && <Wave pts={along(mouth[0], Math.min(XR, front), N, ear)} c={NOISE} o={0.55} lights={1} />}
      <Wave pts={along(mouth[0], XR, N, (x) => [mouth[1] + 0.62 * g - hum(x, t) * g, mouth[2]])} c={COPY} o={g} li={3} />
    </group>
  );
};
const HUM_W = (t: number) => 2 * Math.PI * 0.75 * t;

// 2 · parts: closer on the cup; the two microphones light on "microphones", the speaker on "speaker".
export const PARTS_POS: V3 = [-0.5, 1.12, 0.9], PARTS_SCALE = 1.45;
const Parts: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  clear(PARTS_POS, PARTS_SCALE);
  const m = after(c('mics'), 0.4), s = after(c('speaker'), 0.4);
  const back = cupPoint([0, 0, 0], PARTS_POS, PARTS_SCALE);
  return (
    <group>
      <Cabin t={t} />
      <Headphone pos={PARTS_POS} scale={PARTS_SCALE} t={t} s={{micOut: m, micIn: m, speaker: s, cone: s}} />
      <Wave pts={humIn(-3, back, t)} c={NOISE} o={0.3} lights={1} li={1.5} />
    </group>
  );
};

// 3 · catch: the hum comes down the aisle from the back of the plane and the outside microphone catches it,
//     pulsing red with every crest; on "hum" the whole cabin is humming (fainter waves deeper in the plane).
const CATCH_POS: V3 = [-0.25, 1.35, 0.3];
/** A smooth path through the given points (Catmull-Rom), sampled at s in 0..1. */
const pathOf = (pts: V3[]) => { const c = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))); return (s: number): V3 => { const v = c.getPointAt(clamp01(s)); return [v.x, v.y, v.z]; }; };
const ENGINE_WIN: V3 = [-3.22, 2.25, -12.25]; // the window of row 7, with the engine behind it
const Catch: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  clear(CATCH_POS, 1);
  const mic = cupPoint([0.08, 0.56, -0.05], CATCH_POS);
  const paths = React.useMemo(() => [
    pathOf([ENGINE_WIN, [-2.3, 1.7, -8.0], [-1.6, 1.6, -3.6], [-1.3, 1.85, -0.8], mic]),
    pathOf([[3.2, 2.25, -12.2], [2.2, 2.7, -8], [1.4, 2.9, -4.6], [0.9, 2.7, -3.2]]),
    pathOf([[-3.2, 2.25, -15.3], [-2.2, 1.2, -11], [-1.2, 0.9, -7.5], [-0.6, 1.0, -5.5]]),
  ], [mic[0], mic[1], mic[2]]);
  const reach = clamp01(0.45 + 0.55 * after(c('catch') + 0.2, 0.9));
  const wave = (path: (s: number) => V3, len: number, A: number, ph: number, rch: number) => Array.from({length: N}, (_, i) => {
    const s = (i / (N - 1)) * rch, p = path(s);
    return [p[0], p[1] + A * Math.min(1, 0.3 + 2 * s) * Math.sin(HUM_K * (1 - s) * len - HUM_W(t) + ph), p[2]] as V3;
  });
  const arrived = reach > 0.985 ? 1 : 0;
  const pulse = 0.5 + 0.5 * Math.sin(-HUM_W(t));
  const more = after(c('hum'), 0.8);
  return (
    <group>
      <Cabin t={t} />
      {/* the engine outside the window: the hum's source glows through the glass */}
      <mesh position={[ENGINE_WIN[0] + 0.03, ENGINE_WIN[1], ENGINE_WIN[2]]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[0.46, 0.66]} />
        <meshBasicMaterial color={NOISE} toneMapped={false} transparent opacity={0.55 + 0.25 * pulse} blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>
      <pointLight position={[ENGINE_WIN[0] + 0.4, ENGINE_WIN[1], ENGINE_WIN[2]]} color={NOISE} intensity={4 + 2 * pulse} distance={5} decay={1.5} />
      <Headphone pos={CATCH_POS} t={t} s={{micOut: arrived * (0.35 + 0.65 * pulse), micColor: NOISE}} />
      <Wave pts={wave(paths[0], 11, 0.22, 0, reach)} c={NOISE} li={3} lights={4} />
      <Wave pts={wave(paths[1], 10, 0.22, 1.3, 1)} c={NOISE} o={0.5 * more} lights={1} li={2} />
      <Wave pts={wave(paths[2], 11, 0.22, 2.6, 1)} c={NOISE} o={0.45 * more} lights={1} li={2} />
    </group>
  );
};
const HUM_K = (2 * Math.PI) / 0.95;

// 4 · flip: the speaker plays a copy of the hum (cyan) that peels up off it and turns over its own axis.
const SIDE_POS: V3 = [-1.4, 1.42, 0.2], SIDE_SCALE = 0.9;
const Flip: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  clear(SIDE_POS, SIDE_SCALE);
  const back = cupPoint([0, 0, 0], SIDE_POS, SIDE_SCALE), mouth = cupPoint([0.9, 0, 0], SIDE_POS, SIDE_SCALE);
  const y0 = mouth[1] - 0.25, z0 = mouth[2];
  const appear = after(c('copy'), 0.35), rise = after(c('copy') - 0.25, 0.6), th = Math.PI * after(c('flip'), 0.9);
  const yc = y0 + 0.6 * rise;
  return (
    <group>
      <Cabin t={t} />
      <Headphone pos={SIDE_POS} scale={SIDE_SCALE} t={t} band={false} s={{micOut: 0.6, micColor: NOISE, speaker: appear, speakerColor: COPY, cone: appear}} />
      <Wave pts={humIn(-2.9, back, t)} c={NOISE} li={2} lights={1} />
      <Wave pts={along(mouth[0], XR, N, (x) => [lerp(mouth[1], y0, smooth((x - mouth[0]) / 0.5)) + hum(x, t), z0])} c={NOISE} li={3} />
      <Wave pts={along(mouth[0], XR, N, (x) => { const h = hum(x, t) * appear; const k = smooth((x - mouth[0]) / 0.5);
        return [lerp(mouth[1], yc, k) + h * Math.cos(th), z0 + h * Math.sin(th)]; })} c={COPY} o={appear} li={3} />
    </group>
  );
};

// 5 · cancel: the flipped copy above, the hum below; they slide together, every peak meets a dip (sparks), and on
//     "cancel" both collapse into one flat amber line that lights the cabin.
const LANE_POS: V3 = [-2.0, 1.45, 0.0], LANE_SCALE = 0.75;
const Cancel: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  clear(LANE_POS, LANE_SCALE);
  const mouth = cupPoint([0.9, 0, 0], LANE_POS, LANE_SCALE), back = cupPoint([0, 0, 0], LANE_POS, LANE_SCALE);
  const y0 = 1.45, z0 = 0.35;
  const meet = after(c('peak') - 0.2, 1.0), gone = after(c('cancel'), 0.5);
  const d = lerp(lerp(0.62, 0.27, meet), 0, after(c('cancel') - 0.15, 0.35));
  const A = 0.26 * (1 - gone);
  // the hum below its lane centre, the flipped copy above: each hum peak points up at a copy dip
  const humLane = (x: number): [number, number] => { const k = smooth((x - mouth[0]) / 0.7); return [lerp(mouth[1], y0 - d, k) + A * Math.sin(HUM_K * x - HUM_W(t)), lerp(mouth[2], z0, k)]; };
  const copyLane = (x: number): [number, number] => { const k = smooth((x - mouth[0]) / 0.7); return [lerp(mouth[1], y0 + d, k) - A * Math.sin(HUM_K * x - HUM_W(t)), lerp(mouth[2], z0, k)]; };
  const spark = after(c('dip') - 0.1, 0.25) * (1 - after(c('cancel'), 0.3));
  const peaks: number[] = [];
  for (let n = -6; n < 12; n++) { const x = (Math.PI / 2 + HUM_W(t) + 2 * Math.PI * n) / HUM_K; if (x > mouth[0] + 0.6 && x < 1.9) peaks.push(x); }
  const flat = after(c('cancel') + 0.1, 0.5);
  return (
    <group>
      <Cabin t={t} />
      <Headphone pos={LANE_POS} scale={LANE_SCALE} t={t} band={false} s={{micOut: 0.6, micColor: NOISE, speaker: 1, speakerColor: COPY, cone: 1}} />
      <Wave pts={humIn(-3, back, t)} c={NOISE} lights={1} li={1.5} />
      <Wave pts={along(mouth[0], XR, N, humLane)} c={NOISE} o={1 - flat} li={3} />
      <Wave pts={along(mouth[0], XR, N, copyLane)} c={COPY} o={1 - flat} li={3} />
      <Wave pts={along(mouth[0] + 0.2, XR, N, (x) => [y0 + 0.01 * Math.sin(x * 9 - t * 6), z0])} c={QUIET} o={flat} r={0.045} li={6} lights={4} hot={0.5} />
      {peaks.map((x, i) => <Spark key={i} p={[x, y0, z0 + 0.02]} c={QUIET} s={spark * (0.8 + 0.2 * Math.sin(t * 20 + i))} />)}
    </group>
  );
};

// 6 · voice: the hum is now a flat amber line in the ear; a passenger turns and talks, and a jagged violet voice
//     wave leaves his mouth and heads for the ear cup.
const VOICE_POS: V3 = [0.2, 1.35, 0.2], VOICE_SCALE = 0.85;
const PAX: V3 = [-1.3, 1.3, -0.95];
const VoiceIn: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  clear(VOICE_POS, VOICE_SCALE);
  const back = cupPoint([0, 0, 0], VOICE_POS, VOICE_SCALE), mouth = cupPoint([0.9, 0, 0], VOICE_POS, VOICE_SCALE);
  const lips: V3 = [PAX[0] + 0.28, PAX[1] + 0.44, PAX[2]];
  const talk = after(c('voices') - 0.2, 0.2);
  const front = lips[0] + 2.2 * Math.max(0, c('voices') + 0.1);
  const vpath = (x: number): [number, number] => {
    const k = smooth((x - lips[0]) / (back[0] - lips[0]));
    const amp = Math.min(1, (x - lips[0]) / 0.3);
    return [lerp(lips[1], back[1] + 0.2, k) + voice(x, t) * amp, lerp(lips[2], back[2], k)];
  };
  return (
    <group>
      <Cabin t={t} />
      <Passenger pos={PAX} talk={talk} t={t} />
      <Headphone pos={VOICE_POS} scale={VOICE_SCALE} t={t} s={{micOut: 0.5, micColor: NOISE, speaker: 1, speakerColor: COPY}} />
      <Wave pts={humIn(-3, back, t, 99, 0.18)} c={NOISE} o={0.5} lights={1} li={1.5} />
      <Wave pts={along(mouth[0] + 0.1, XR, N, (x) => [mouth[1] - 0.05 + 0.01 * Math.sin(x * 9 - t * 6), mouth[2]])} c={QUIET} r={0.04} li={4} />
      {front > lips[0] + 0.05 && <Wave pts={along(lips[0], Math.min(front, XR), N, vpath)} c={VOICE} r={0.03} li={3} />}
    </group>
  );
};

// 7 · steady: the hum and its copy, perfectly in step, sum to a flat amber line; on "steady" the last ripple is gone.
const Steady: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  clear(SIDE_POS, SIDE_SCALE);
  const back = cupPoint([0, 0, 0], SIDE_POS, SIDE_SCALE), mouth = cupPoint([0.9, 0, 0], SIDE_POS, SIDE_SCALE);
  const y0 = mouth[1] - 0.1, z0 = mouth[2];
  const lag = 0.18 * (1 - after(c('steady') - 0.2, 0.8));
  const k = (x: number) => smooth((x - mouth[0]) / 0.6);
  return (
    <group>
      <Cabin t={t} />
      <Headphone pos={SIDE_POS} scale={SIDE_SCALE} t={t} band={false} s={{micOut: 0.6 + 0.4 * Math.sin(-HUM_W(t)), micColor: NOISE, speaker: 1, speakerColor: COPY, cone: 1}} />
      <Wave pts={humIn(-2.9, back, t)} c={NOISE} li={3} lights={2} />
      <Wave pts={along(mouth[0], XR, N, (x) => [lerp(mouth[1], y0 + 0.62, k(x)) + hum(x, t) * 0.8, z0])} c={NOISE} o={0.55} lights={1} li={1.5} r={0.022} />
      <Wave pts={along(mouth[0], XR, N, (x) => [lerp(mouth[1], y0 + 0.62, k(x)) - hum(x, t - lag) * 0.8, z0])} c={COPY} o={0.55} lights={1} li={1.5} r={0.022} />
      <Wave pts={along(mouth[0], XR, N, (x) => [lerp(mouth[1], y0 - 0.25, k(x)) + (hum(x, t) - hum(x, t - lag)) * 0.8 * k(x), z0])} c={QUIET} r={0.045} li={5} lights={3} />
    </group>
  );
};

// 8 · lag: the voice changes too fast; the cyan copy is always a moment late, so the violet voice gets through.
const Lag: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  clear(SIDE_POS, SIDE_SCALE);
  const back = cupPoint([0, 0, 0], SIDE_POS, SIDE_SCALE), mouth = cupPoint([0.9, 0, 0], SIDE_POS, SIDE_SCALE);
  const y0 = mouth[1] - 0.1, z0 = mouth[2];
  const lag = 0.06 + 0.2 * after(c('fast') - 0.2, 0.8);
  const leak = after(c('keep'), 0.6);
  const k = (x: number) => smooth((x - mouth[0]) / 0.6);
  const V = (x: number, tt: number) => voice(x, tt, 0.32);
  return (
    <group>
      <Cabin t={t} />
      <Headphone pos={SIDE_POS} scale={SIDE_SCALE} t={t} band={false} s={{micOut: 0.8, micColor: VOICE, speaker: 1, speakerColor: COPY, cone: 1}} />
      <Wave pts={along(-2.9, back[0], N, (x) => [back[1] + V(x, t), back[2]])} c={VOICE} li={3} lights={2} r={0.03} />
      <Wave pts={along(mouth[0], XR, N, (x) => [lerp(mouth[1], y0 + 0.62, k(x)) + V(x, t) * 0.9, z0])} c={VOICE} o={0.6} lights={1} li={1.5} r={0.022} />
      <Wave pts={along(mouth[0], XR, N, (x) => [lerp(mouth[1], y0 + 0.62, k(x)) - V(x, t - lag) * 0.9, z0])} c={COPY} o={0.9} lights={1} li={1.5} r={0.026} />
      <Wave pts={along(mouth[0], XR, N, (x) => [lerp(mouth[1], y0 - 0.25, k(x)) + (V(x, t) - V(x, t - lag)) * (0.9 + 0.5 * leak) * k(x), z0])} c={VOICE} r={0.04} li={4 + 3 * leak} lights={3} />
    </group>
  );
};

// 9 · payoff: wide on the headphone; the hum and its flipped copy slide together into the flat amber line, which
//     lights the cabin; a small violet wiggle (a voice) still rides on it ("mostly").
const PAY_POS: V3 = [-0.75, 1.38, 0.3];
const Payoff: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  clear(PAY_POS, 1);
  const back = cupPoint([0, 0, 0], PAY_POS), mouth = cupPoint([0.9, 0, 0], PAY_POS);
  const y0 = mouth[1], z0 = mouth[2];
  const meet = after(c('cancelled') - 0.6, 0.9), flat = after(c('cancelled') + 0.15, 0.5);
  const d = 0.55 * (1 - meet), A = 0.26 * (1 - flat);
  const k = (x: number) => smooth((x - mouth[0]) / 0.6);
  const wig = after(c('copy') - 0.4, 0.6);
  return (
    <group>
      <Cabin t={t} />
      <Headphone pos={PAY_POS} t={t} s={{micOut: 0.6 + 0.4 * Math.sin(-HUM_W(t)), micColor: NOISE, speaker: 1, speakerColor: COPY, cone: 1}} />
      <Wave pts={humIn(-2.9, back, t)} c={NOISE} li={3} lights={2} />
      <Wave pts={along(mouth[0], XR, N, (x) => [lerp(mouth[1], y0 - d, k(x)) + A * Math.sin(HUM_K * x - HUM_W(t)), z0])} c={NOISE} o={1 - flat} li={2} />
      <Wave pts={along(mouth[0], XR, N, (x) => [lerp(mouth[1], y0 + d, k(x)) - A * Math.sin(HUM_K * x - HUM_W(t)), z0])} c={COPY} o={1 - flat} li={2} />
      <Wave pts={along(mouth[0] + 0.15, XR, N, (x) => [y0 + 0.008 * Math.sin(x * 9 - t * 6), z0])} c={QUIET} o={flat} r={0.05} li={8} lights={4} hot={0.5} />
      {wig > 0.01 && <Wave pts={along(mouth[0] + 0.3, XR, N, (x) => [y0 + 0.07 + voice(x, t, 0.06) * k(x), z0 + 0.03])} c={VOICE} o={0.8 * wig * flat} r={0.014} lights={0} />}
    </group>
  );
};

export const HP_PICTURES: Record<string, Picture> = {
  'hp-hook': {d3: Hook}, 'hp-parts': {d3: Parts}, 'hp-catch': {d3: Catch}, 'hp-flip': {d3: Flip}, 'hp-cancel': {d3: Cancel},
  'hp-voice': {d3: VoiceIn}, 'hp-steady': {d3: Steady}, 'hp-lag': {d3: Lag}, 'hp-payoff': {d3: Payoff},
};
