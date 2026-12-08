// The film shell: one three.js track world, a scene per act chosen by the time, and the HTML layer
// (title, split board, labels) over it. Every time comes from cue() on the words, so the real VO
// re-times it. Colours: green (ACCENT) = marathon-record pace and the runner holding it (Sawe), all film;
// blue (BOLT) = the sprinter; white = clocks, distances and "your lane".
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {SANS} from './kit/fonts';
import {Set, ACCENT, laneX, LANE, LANES, ROAD_FINISH, SetOpts} from './Scene';
import {Runner, run, stand, blocks, Pose} from './Runner';
import {cue, cueEnd, FPS, VO_END, prog, lerp, clamp} from './lib';
import {interpolate} from 'remotion';

export const BOLT = '#3fa9ff';
const PACE = 100 / 17; // m/s, marathon record average (5.885)
const BOLT_V = 100 / 9.58;
const W = LANES * LANE;

export const ACTS = {
  hook: 0,
  road: cue('That is the marathon') - 0.08,
  finish: cue('He finished') - 0.08,
  split: cue('Every') - 0.08,
  you: cue('Try') - 0.08,
  turn: cue('So how') - 0.08,
  bolt: cue('Usain') - 0.08,
  race: cue('Race') - 0.08,
  bars: cue('So Bolt') - 0.08,
  on: cue('But Bolt') - 0.08,
  cta: cue('Could') - 0.08,
} as const;
type Act = keyof typeof ACTS;
const actAt = (t: number): Act => {
  let a: Act = 'hook';
  for (const k of Object.keys(ACTS) as Act[]) if (t >= ACTS[k]) a = k;
  return a;
};

type Cam = {pos: [number, number, number]; look: [number, number, number]; mm: number; up?: [number, number, number]};
type Fig = {x: number; z: number; pose: Pose; kit: string; ghost?: boolean; heading?: number};
type Shot = {cam: Cam; lit: [number, number]; figs: Fig[]; set?: SetOpts; exposure?: number};

const SET_CAM = (cam: Cam) => (c: THREE.PerspectiveCamera) => {
  c.position.set(...cam.pos);
  c.up.set(...(cam.up ?? [0, 1, 0]));
  c.filmGauge = 36;
  c.setFocalLength(cam.mm);
  c.near = 0.05; c.far = 30000;
  c.lookAt(...cam.look);
  c.updateProjectionMatrix();
};
const CamRig: React.FC<{cam: Cam}> = ({cam}) => {
  const c = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  SET_CAM(cam)(c);
  return null;
};
// World point → pixel on the 1080×1920 frame, for labels that sit on 3D things.
const toScreen = (cam: Cam, p: [number, number, number]) => {
  const c = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.05, 9000);
  SET_CAM(cam)(c);
  c.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(c);
  return {x: ((v.x + 1) / 2) * 1080, y: ((1 - v.y) / 2) * 1920};
};

// Sawe's position: running the track straight from z = 0 at t0 at record pace.
const saweZ = (t: number, t0: number, z0 = 0) => z0 - PACE * (t - t0);
const sawe = (z: number, t: number): Fig => ({x: laneX(1), z, pose: run(t * 1.45), kit: ACCENT});
const lit = (z: number): [number, number] => [z + 0.6, z - 3.4];

// The race replay runs fast: Bolt's 9.58 s play out between "Race" and "only at 56", so the freeze
// lands on the words. d9(t) is race time in seconds.
const RATE = () => 9.58 / (cue('only at') - 0.2 - (ACTS.race + 0.4));
const d9 = (t: number) => Math.min(9.58, Math.max(0, (t - ACTS.race - 0.4) * RATE()));

const shot = (act: Act, t: number): Shot => {
  const a = ACTS[act];
  switch (act) {
    case 'hook': {
      const z = saweZ(t, 0, -12);
      return {cam: {pos: [laneX(1) + 3.4, 0.7, z + 1.8], look: [laneX(1) + 0.2, 1.05, z - 0.6], mm: 26}, lit: lit(z), figs: [sawe(z, t)]};
    }
    case 'road': {
      const z = saweZ(t, a, -170), k = prog(t * FPS, a * FPS, 4 * FPS);
      return {
        cam: {pos: [laneX(1) + lerp(2, 2.5, k), lerp(1.5, 4.5, k), z + lerp(5, 11, k)], look: [laneX(1) + 1.2, lerp(1, 0.6, k), z - lerp(6, 14, k)], mm: 28},
        lit: lit(z), figs: [sawe(z, t)], set: {road: true},
      };
    }
    case 'finish': {
      const z = ROAD_FINISH + PACE * (cueEnd('under two hours') - t);
      return {cam: {pos: [W / 2 - 1.6, 1.3, ROAD_FINISH - 8.5], look: [W / 2 - 0.8, 2.3, ROAD_FINISH + 6], mm: 26}, lit: [0, 0], figs: [{...sawe(z, t), x: 1.6}], set: {road: true}};
    }
    case 'split': {
      const z = -100 + PACE * (cue('17 seconds', 1) + 0.3 - t);
      return {cam: {pos: [laneX(1) + 2.6, 0.5, z - 4.6], look: [laneX(1) - 0.3, 1.0, z + 1.2], mm: 24}, lit: lit(z), figs: [sawe(z, t)], set: {marks: [-100]}};
    }
    case 'you': {
      const z = saweZ(t, a, -6), k = prog(t * FPS, (a + 0.3) * FPS, 18);
      return {
        cam: {pos: [laneX(3) + 2.2, 1.5, z - 6.5], look: [laneX(1.5), 0.95, z + 0.5], mm: 26}, lit: lit(z),
        figs: [sawe(z, t), {x: laneX(2), z: z + 0.2, pose: run(t * 1.45 + 0.5), kit: '#ffffff', ghost: true}],
        set: {lane: {i: 2, a: k}},
      };
    }
    case 'turn':
      return {cam: {pos: [laneX(3) + 1.0, 0.45, -4.2], look: [laneX(3) - 0.1, 0.55, 0.6], mm: 30}, lit: [0, 0], figs: [{x: laneX(3), z: 0.35, pose: blocks(), kit: BOLT}]};
    case 'bolt': {
      const go = cue('Bolt ran') - 0.1, d = Math.max(0, t - go);
      const z = -(d < 2 ? 0.5 * (BOLT_V / 2) * d * d : BOLT_V * (d - 1)); // up to speed in ~2 s, then 10.44 m/s
      return {cam: {pos: [laneX(3) + 3.4, 0.7, z - 5.5], look: [laneX(3) - 0.2, 0.9, z + 0.4], mm: 26}, lit: [0, 0], figs: [{x: laneX(3), z: z + 0.35, pose: d > 0 ? run(d * 2.3, 1) : blocks(), kit: BOLT}]};
    }
    case 'race':
    case 'bars': {
      const start = ACTS.race + 0.4, d = Math.min(9.58, Math.max(0, (t - start) * RATE()));
      const zb = -Math.min(100, BOLT_V * d), zs = -PACE * d;
      const k = act === 'bars' ? 1 : 0;
      return {
        cam: {pos: [laneX(1.5) + 1.2, 24, 10], look: [laneX(1.5), 0, -56], mm: 24},
        lit: lit(zs), exposure: 0.24,
        figs: [{x: laneX(1), z: zs, pose: run(d * 1.45), kit: ACCENT}, {x: laneX(2), z: zb, pose: run(d * 2.3, 1), kit: BOLT}],
        set: {strips: [{lane: 1, to: -zs, color: ACCENT}, {lane: 2, to: -zb, color: BOLT}], marks: k ? [-100, -56.4] : [-100]},
      };
    }
    case 'on': {
      const z = saweZ(t, a, -100);
      return {
        cam: {pos: [laneX(1) + 4.2, 0.9, z + 3.4], look: [laneX(1) - 0.2, 1.0, z - 2.0], mm: 24}, lit: lit(z),
        figs: [sawe(z, t), {x: laneX(2) + 0.3, z: -128, pose: stand(), kit: BOLT, heading: 0.6}],
      };
    }
    case 'cta':
      return {
        cam: {pos: [laneX(2) + 0.2, 1.3, -6.2], look: [laneX(2) - 0.1, 0.85, 1.5], mm: 30}, lit: [1.5, -2.5],
        figs: [{x: laneX(2), z: 0.2, pose: stand(), kit: '#ffffff', ghost: true}], set: {lane: {i: 2, a: 1}},
      };
  }
};

// ——— HTML layer ———
const Title: React.FC<{lines: [string, string?][]}> = ({lines}) => (
  <AbsoluteFill style={{alignItems: 'center', paddingTop: 250, fontFamily: SANS, textAlign: 'center'}}>
    {lines.map(([s, c], i) => (
      <div key={i} style={{fontSize: 92, fontWeight: 800, color: c ?? '#fff', letterSpacing: -2, lineHeight: 1.04, textShadow: '0 4px 30px rgba(0,0,0,0.55)'}}>{s}</div>
    ))}
  </AbsoluteFill>
);

// The split board: the film's thread. Split time for the last 100 m and the count of 100 m done.
const Board: React.FC<{split: string; n: number; color?: string}> = ({split, n, color = ACCENT}) => (
  <div style={{position: 'absolute', left: 90, right: 150, top: 1290, height: 170, borderRadius: 22, background: 'rgba(8,10,12,0.78)', border: '2px solid rgba(255,255,255,0.12)', display: 'flex', alignItems: 'center', fontFamily: SANS, color: '#fff', padding: '0 40px'}}>
    <div style={{flex: 1}}>
      <div style={{fontSize: 30, fontWeight: 700, opacity: 0.6, letterSpacing: 2}}>LAST 100 M</div>
      <div style={{fontSize: 84, fontWeight: 800, color, fontVariantNumeric: 'tabular-nums', lineHeight: 1}}>{split}</div>
    </div>
    <div style={{textAlign: 'right'}}>
      <div style={{fontSize: 30, fontWeight: 700, opacity: 0.6, letterSpacing: 2}}>100 M DONE</div>
      <div style={{fontSize: 84, fontWeight: 800, fontVariantNumeric: 'tabular-nums', lineHeight: 1}}>{n}<span style={{opacity: 0.5, fontSize: 52}}> / 422</span></div>
    </div>
  </div>
);

const Tag: React.FC<{x: number; y: number; text: string; sub?: string; color: string; up?: boolean}> = ({x, y, text, sub, color, up = true}) => (
  <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, ${up ? '-100%' : '0'})`, fontFamily: SANS, textAlign: 'center', whiteSpace: 'nowrap'}}>
    <div style={{display: 'inline-block', padding: '10px 22px', borderRadius: 14, background: 'rgba(8,10,12,0.72)', borderLeft: `6px solid ${color}`}}>
      <div style={{fontSize: 40, fontWeight: 800, color: '#fff'}}>{text}</div>
      {sub && <div style={{fontSize: 28, fontWeight: 500, color: '#fff', opacity: 0.75}}>{sub}</div>}
    </div>
  </div>
);

const Clock: React.FC<{x: number; y: number; text: string; ghost?: string; size?: number; color?: string}> = ({x, y, text, ghost, size = 120, color = '#fff'}) => (
  <div style={{position: 'absolute', left: x, top: y, transform: 'translate(-50%, -50%)', fontFamily: SANS, fontWeight: 800, fontVariantNumeric: 'tabular-nums', fontSize: size, color, textShadow: '0 0 24px rgba(0,0,0,0.6)'}}>
    {ghost && <div style={{position: 'absolute', left: 0, right: 0, top: -size * 0.95, fontSize: size * 0.5, color: '#fff', opacity: 0.35, textAlign: 'center', textDecoration: 'line-through'}}>{ghost}</div>}
    {text}
  </div>
);

const Dial: React.FC<{v: number}> = ({v}) => {
  const a = -120 + 240 * (v / 40);
  return (
    <div style={{position: 'absolute', left: 280, top: 960, transform: 'translate(-50%, -50%)', fontFamily: SANS}}>
      <svg width={340} height={300} viewBox="-170 -170 340 300">
        <path d="M -129 75 A 150 150 0 1 1 129 75" fill="none" stroke="rgba(255,255,255,0.25)" strokeWidth={18} strokeLinecap="round" />
        <path d={`M -129 75 A 150 150 0 ${a > 60 ? 1 : 0} 1 ${150 * Math.sin((a * Math.PI) / 180)} ${-150 * Math.cos((a * Math.PI) / 180)}`} fill="none" stroke={ACCENT} strokeWidth={18} strokeLinecap="round" />
        <line x1={0} y1={0} x2={128 * Math.sin((a * Math.PI) / 180)} y2={-128 * Math.cos((a * Math.PI) / 180)} stroke="#fff" strokeWidth={8} strokeLinecap="round" />
        <circle r={14} fill="#fff" />
      </svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 200, textAlign: 'center', fontSize: 76, fontWeight: 800, color: '#fff'}}>{v.toFixed(0)} <span style={{fontSize: 40, opacity: 0.7}}>km/h</span></div>
    </div>
  );
};

const Overlay: React.FC<{act: Act; t: number; s: Shot}> = ({act, t, s}) => {
  const fr = t * FPS;
  const at = (p: [number, number, number]) => toScreen(s.cam, p);
  switch (act) {
    case 'hook': {
      const n = Math.round(interpolate(t, [cue('422', 0) - 0.1, cueEnd('422 times', 0) - 0.1], [1, 422], clamp));
      return <><Title lines={[['100 m in 17 s.'], ['Now 422 times.', ACCENT]]} /><Board split="17.0 s" n={n} /></>;
    }
    case 'road': {
      const z = s.figs[0].z, p = at([W / 2, 0, z - 420]), r = at([laneX(1), 1.9, z]);
      return (
        <>
          <Title lines={[['SAWE · LONDON 2026']]} />
          <Tag x={p.x} y={p.y - 20} text="MARATHON · 42.2 km" color={ACCENT} />
          {t > cue('Sabastian') - 0.2 && <Tag x={Math.min(820, Math.max(260, r.x))} y={r.y - 30} text="Sabastian Sawe" sub="London, 26 Apr 2026" color={ACCENT} />}
        </>
      );
    }
    case 'finish': {
      const c = at([W / 2, 6.1, ROAD_FINISH]);
      return <><Clock x={c.x} y={c.y} text="1:59:30" ghost="2:00:00" size={110} color={ACCENT} /></>;
    }
    case 'split': {
      const n = 1 + Math.max(0, Math.floor((t - cue('17 seconds', 1)) / 0.45)), on = t > cue('21') - 0.2;
      return (
        <>
          <Title lines={[on ? ['21 km/h', ACCENT] : ['17 s per 100 m']]} />
          {on && <Dial v={interpolate(t, [cue('21') - 0.2, cue('21') + 0.6], [0, 21.2], clamp)} />}
          <Board split="17.0 s" n={Math.min(n, 6)} />
        </>
      );
    }
    case 'you': {
      const g = at([laneX(2), 2.0, s.figs[1].z]);
      return <><Title lines={[['One 100 m?']]} /><Tag x={g.x} y={g.y} text="YOUR LANE · 100 m" sub="at 17 seconds" color="#ffffff" /></>;
    }
    case 'turn':
      return <Title lines={[['The fastest sprint ever?', BOLT]]} />;
    case 'bolt': {
      const go = cue('Bolt ran') - 0.1, v = Math.min(9.58, Math.max(0, t - go)) * (9.58 / 9.58);
      const b = at([laneX(3), 2.1, s.figs[0].z]);
      return (
        <>
          <Title lines={[['9.58 s', BOLT]]} />
          <Tag x={Math.min(800, Math.max(280, b.x))} y={b.y} text="Usain Bolt" sub="100 m · Berlin 2009" color={BOLT} />
                  </>
      );
    }
    case 'race':
    case 'bars': {
      const zs = s.figs[0].z, zb = s.figs[1].z, done = zb <= -99.99;
      const sp = at([laneX(1), 0, zs]), bp = at([laneX(2), 0, zb]);
      const bars = act === 'bars';
      return (
        <>
          <Title lines={bars ? [['Not even'], ['2× faster']] : [['Same start']]} />
          <Tag x={bp.x + 150} y={bp.y + 30} text={`${(-zb).toFixed(0)} m`} sub="Bolt" color={BOLT} />
          <Tag x={sp.x - 150} y={sp.y + 30} up={false} text={`${(-zs).toFixed(0)} m`} sub="marathon pace" color={ACCENT} />
          {done ? <Tag x={540} y={1400} up={false} text="9.58 s · Bolt finishes" color={BOLT} /> : <Tag x={540} y={1400} up={false} text={`${(d9(t)).toFixed(2)} s`} sub="replay, sped up" color="#ffffff" />}
          {bars && <div style={{position: 'absolute', left: 0, right: 0, top: 1530, textAlign: 'center', fontFamily: SANS, fontSize: 70, fontWeight: 800, color: '#fff'}}><span style={{display: 'inline-block', padding: '8px 30px', borderRadius: 18, background: 'rgba(8,10,12,0.78)'}}>100 ÷ 56 = <span style={{color: BOLT}}>1.8×</span></span></div>}
        </>
      );
    }
    case 'on': {
      const n = Math.round(interpolate(t, [cue('Sawe keeps') - 0.3, cueEnd('422 times', 1) + 0.3], [2, 422], clamp));
      const b = at([laneX(2) + 0.3, 2.1, -128]);
      return <><Title lines={[['422 in a row', ACCENT]]} />{b.x > 230 && <Tag x={Math.min(860, b.x)} y={b.y} text="Bolt: done" sub="after 9.58 s" color={BOLT} />}<Board split="17.0 s" n={n} /></>;
    }
    case 'cta':
      return <><Title lines={[['Could you do'], ['even one?', ACCENT]]} /><Board split="17.0 s" n={0} /></>;
  }
};

export const Film: React.FC<{captions?: boolean}> = () => {
  const fr = useCurrentFrame(), t = fr / FPS, act = actAt(t), s = shot(act, t);
  return (
    <AbsoluteFill style={{background: '#1a1410'}}>
      <Finish fr={fr} bloom={0}>
        <ThreeCanvas width={1080} height={1920} dpr={2} shadows="percentage"
          onCreated={({gl}) => { gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = s.exposure ?? 0.22; }}>
          <CamRig cam={s.cam} />
          <Set lit={s.lit} {...s.set} />
          {s.figs.map((g, i) => <Runner key={i} {...g} />)}
        </ThreeCanvas>
      </Finish>
      <Overlay act={act} t={t} s={s} />
    </AbsoluteFill>
  );
};
export const TOTAL_S = VO_END + 1.2;
