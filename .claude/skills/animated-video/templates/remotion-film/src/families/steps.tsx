// steps: a process in 2-5 steps, each arriving on its word; the current step wears signal, earlier ones settle to
// paper, the connector draws between them (common fate: one event per step).
import React from 'react';
import {color, line as lw, motion, space} from '../brand/tokens';
import type {PropsOf} from '../spec/schema';
import {G, Headline, Panel, T, pop, ramp, stage, textIn, useScene} from './parts';
import {Backdrop} from './backdrop';

export const Steps: React.FC = () => {
  const s = useScene();
  const pr = s.scene.props as PropsOf<'steps'>;
  const k = textIn(s.lf, s.time.i);
  const n = pr.items.length, rowH = Math.min(space(22), stage.height / n), dot = space(5);
  const ks = pr.items.map((it) => s.since(it.at));
  const current = ks.reduce((c, kk, i) => (kk >= 0 ? i : c), -1);
  return (
    <>
      <Backdrop />
      <Headline text={pr.headline} k={k} fps={s.fps} />
      {pr.items.map((it, i) => {
        const kk = ks[i];
        if (kk < 0) return null;
        const y = stage.top + i * rowH, hot = i === current;
        const line = i + 1 < n && ks[i + 1] >= 0 ? ramp(ks[i + 1], motion.base) : 0;
        return (
          <div key={i} style={{position: 'absolute', left: stage.left, top: y, width: stage.width, height: rowH, opacity: ramp(kk, motion.fast),
            transform: `translateX(${(1 - pop(kk, s.fps)) * -space(6)}px)`}}>
            <G style={{position: 'absolute', left: 0, top: rowH / 2 - dot / 2, width: dot, height: dot, borderRadius: dot, background: hot ? color.signal : color.paper}} />
            {line > 0 && <G style={{position: 'absolute', left: dot / 2 - lw.connector / 2, top: rowH / 2 + dot / 2, width: lw.connector, height: (rowH - dot) * line, background: color.muted}} />}
            <Panel w={stage.width - dot - space(4)} h={rowH - space(4)} x={dot + space(4)} y={space(2)} seed={`step${i}`} fr={s.fr}>
              <T size="body" role={hot ? 'signal' : 'paper'} face="body">{it.text}</T>
            </Panel>
          </div>
        );
      })}
    </>
  );
};
