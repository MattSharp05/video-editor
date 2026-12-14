// comparison: myth vs fact, before vs after. The left side (top) arrives on its word in the problem colour; the right
// side (bottom) on its word in signal; on the verdict word the left is struck through and dims to muted (the accent
// moves to what matters now). Same layout in every pack; 3D packs put the panels on glass over the stage.
import React from 'react';
import {interpolate} from 'remotion';
import {color, motion, space} from '../brand/tokens';
import type {PropsOf} from '../spec/schema';
import {G, Headline, Panel, T, pop, ramp, stage, textIn, useScene} from './parts';
import {Backdrop} from './backdrop';

export const Comparison: React.FC = () => {
  const s = useScene();
  const pr = s.scene.props as PropsOf<'comparison'>;
  const k = textIn(s.lf, s.time.i);
  const lk = s.since(pr.left.at), rk = s.since(pr.right.at), vk = pr.verdict ? s.since(pr.verdict.at) : rk;
  const verdict = ramp(vk, motion.base);
  const h = stage.height * 0.36, gap = stage.height * 0.1;
  const side = (key: 'left' | 'right', y: number, kk: number) => {
    const sd = pr[key];
    const won = key === 'right';
    const role = won ? 'signal' : verdict > 0.5 ? 'muted' : 'problem';
    const sc = interpolate(pop(kk, s.fps), [0, 1], [0.85, 1]) * (won ? 1 + 0.03 * verdict : 1);
    return kk < 0 ? null : (
      <div style={{position: 'absolute', left: stage.left, top: y, width: stage.width, height: h, transform: `scale(${sc})`, opacity: ramp(kk, motion.fast)}}>
        <Panel w={stage.width} h={h} x={0} y={0} seed={key} fr={s.fr}>
          <div style={{display: 'flex', flexDirection: 'column', gap: space(2)}}>
            <T size="h2" role={role}>{sd.label}</T>
            {sd.num && <T size="hero" role={role}>{sd.num.text}</T>}
          </div>
        </Panel>
        {!won && <G style={{position: 'absolute', left: space(3), top: h / 2, height: space(1), width: (stage.width - space(6)) * verdict, background: color.problem}} />}
      </div>
    );
  };
  return (
    <>
      <Backdrop />
      {pr.headline && <Headline text={pr.headline} k={k} fps={s.fps} />}
      {side('left', stage.top, lk)}
      {side('right', stage.top + h + gap, rk)}
    </>
  );
};
