// signoff: the brand wordmark with its signature (a signal-coloured mark that lands after the name; the brand kit's
// `signature` describes the move, the never-list what it may not do) and one closing line. Identical in every video
// of a brand: only `line` changes.
import React from 'react';
import {interpolate} from 'remotion';
import {brand, color, motion, space, layout, safe} from '../brand/tokens';
import type {PropsOf} from '../spec/schema';
import {G, T, pop, ramp, stage, textIn, useScene} from './parts';
import {Backdrop} from './backdrop';

export const Signoff: React.FC = () => {
  const s = useScene();
  const pr = s.scene.props as PropsOf<'signoff'>;
  const k = textIn(s.lf, s.time.i);
  const name = brand.name ?? '';
  const mark = pop(k - motion.slow, s.fps);
  const dot = space(4);
  return (
    <>
      <Backdrop />
      <div style={{position: 'absolute', top: stage.top + stage.height * 0.25, left: safe.left, right: safe.right, display: 'flex', alignItems: 'baseline', gap: space(1),
        opacity: ramp(k, motion.base), transform: `translateY(${(1 - ramp(k, motion.base)) * space(4)}px)`}}>
        {name && <T size="h1" role="paper">{name}</T>}
        <G style={{width: dot, height: dot, borderRadius: dot, background: color.signal, transform: `scale(${interpolate(mark, [0, 1], [0, 1])})`}} />
      </div>
      <div style={{position: 'absolute', top: stage.top + stage.height * 0.25 + space(16), left: safe.left, right: safe.right, opacity: ramp(k - motion.base, motion.base)}}>
        <T size="body" role="paper" face="body">{pr.line}</T>
      </div>
      {brand.promise && <div style={{position: 'absolute', top: layout.sourceY, left: safe.left, opacity: ramp(k - motion.slow, motion.base)}}><T size="small" role="muted" face="body">{brand.promise}</T></div>}
    </>
  );
};
