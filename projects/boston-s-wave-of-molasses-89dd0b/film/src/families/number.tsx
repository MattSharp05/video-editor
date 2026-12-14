// number: one number the narration stresses (display size, signal), landing on its word; optional comparison bars
// on a shared zero baseline (position/length, direct labels), growing on their words. 3D packs: the bars are lit
// pillars on the stage floor.
import React from 'react';
import {interpolate} from 'remotion';
import {color, line, motion, space} from '../brand/tokens';
import type {NumSpec, PropsOf} from '../spec/schema';
import {G, Headline, Panel, Source, T, pop, ramp, stage, textIn, useScene} from './parts';
import {Backdrop, is3d} from './backdrop';
import {useMat} from './stage3d';
import {PICTURES} from '../pictures';

const count = (n: NumSpec, k: number) => {
  if (n.value === undefined) return n.text;
  const dp = Number.isInteger(n.value) ? 0 : 1, v = n.value * ramp(k, motion.slow);
  return n.text.replace(/[\d,.]+/, v.toLocaleString('en-US', {minimumFractionDigits: dp, maximumFractionDigits: dp}));
};
const Pillar: React.FC<{x: number; h: number; role: 'signal' | 'second'}> = ({x, h, role}) => {
  const m = useMat(role, role === 'signal');
  if (h < 0.02) return null;
  return <mesh position={[x, h / 2, -2]} scale={[1, h, 1]} material={m} castShadow><boxGeometry args={[1.1, 1, 1.1]} /></mesh>;
};

export const NumberScene: React.FC = () => {
  const s = useScene();
  const pr = s.scene.props as PropsOf<'number'>;
  const k = textIn(s.lf, s.time.i);
  const nk = s.since(pr.num.at), ck = pr.compare ? s.since(pr.compare.num.at) : -1;
  const max = Math.max(pr.num.value ?? 1, pr.compare?.num.value ?? 0) || 1;
  const bars = pr.compare && pr.num.value !== undefined && pr.compare.num.value !== undefined;
  const grow = (kk: number, v: number) => (v / max) * ramp(kk, motion.slow);
  // a film picture behind the number (molasses 2026-12-14): the number lands over the film's own world, not pillars
  const pic = pr.picture ? PICTURES[pr.picture] : undefined;
  if (pr.picture && !pic) throw new Error(`picture "${pr.picture}" is not registered in src/pictures/index.ts`);
  const anchors = Object.fromEntries((s.scene.cues ?? []).map((c) => [c.id, c.at]));
  const PD3 = is3d ? pic?.d3 : undefined;
  const three = PD3 ? <PD3 t={s.lf / s.fps} dur={s.dur} p={s.p} fps={s.fps} since={s.since} stage={stage} anchors={anchors} /> : is3d && (bars || pr.num.value !== undefined) ? (
    <group position={[0, 0, 0]}>
      <Pillar x={bars ? 1 : 0} h={2.2 * grow(nk, pr.num.value ?? max)} role="signal" />
      {bars && <Pillar x={-1} h={2.2 * grow(ck, pr.compare!.num.value!)} role="second" />}
    </group>
  ) : null;
  const barW = stage.width * 0.86, row = (y: number, label: string, n: NumSpec, kk: number, role: 'signal' | 'second') => (
    <div key={label} style={{position: 'absolute', top: y, left: stage.left, width: stage.width, opacity: ramp(kk, motion.fast)}}>
      <T size="label" role="paper" face="body">{label} · <T size="label" role={role} face="headline">{n.text}</T></T>
      <G style={{marginTop: space(2), height: space(7), width: barW * grow(kk, n.value!), background: color[role], borderRadius: space(1)}} />
    </div>
  );
  const flat = !is3d && bars ? (
    <>
      <div className="qa-graphic" style={{position: 'absolute', left: stage.left - line.connector / 2, top: stage.top + stage.height * 0.5, width: line.connector, height: space(40), background: color.muted}} />
      {row(stage.top + stage.height * 0.5, pr.label ?? '', pr.num, nk, 'signal')}
      {row(stage.top + stage.height * 0.5 + space(18), pr.compare!.label, pr.compare!.num, ck, 'second')}
    </>
  ) : null;
  const numTop = bars ? stage.top : stage.top + stage.height * (is3d ? 0.0 : 0.25);
  return (
    <>
      <Backdrop flat={flat} three={three} />
      {pr.headline && <Headline text={pr.headline} k={k} fps={s.fps} />}
      {nk >= 0 && (
        <div style={{position: 'absolute', top: numTop, left: stage.left, width: stage.width, textAlign: 'center',
          transform: `scale(${interpolate(pop(nk, s.fps), [0, 1], [0.7, 1])})`,
          opacity: interpolate(nk, [0, 15], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) /* the dark panel popped in one frame, then stepped 3.1 a frame over a 6-frame fade: render.flicker 31.7 s; 15 frames */}}>
          {is3d ? <Panel w={stage.width} h={pr.label && !bars ? space(40) : space(30)} x={0} y={0} seed="num" fr={s.fr}>
            <div style={{width: '100%', textAlign: 'center'}}>
              <T size="display" role="signal">{count(pr.num, nk)}</T>
              {pr.label && !bars && <div><T size="body" role="paper" face="body">{pr.label}</T></div>}
            </div>
          </Panel> : <T size="display" role="signal">{count(pr.num, nk)}</T>}
          {pr.label && !bars && !is3d && <div style={{marginTop: space(2)}}><T size="body" role="paper" face="body">{pr.label}</T></div>}
        </div>
      )}
      <Source text={pr.source} o={ramp(k - motion.slow)} />
    </>
  );
};
