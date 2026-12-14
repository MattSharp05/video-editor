// mechanism: the cause acting on the thing, one link of the chain per scene. The picture is the film's own
// (src/pictures, registered by id); the family keeps the headline, the labels (each on its word, in stage fractions),
// the source line, the camera and the timing.
import React from 'react';
import {alpha, color, motion, space} from '../brand/tokens';
import type {PropsOf} from '../spec/schema';
import {PICTURES} from '../pictures';
import {Headline, Source, T, ramp, stage, textIn, useScene} from './parts';
import {Backdrop, is3d} from './backdrop';

export const Mechanism: React.FC = () => {
  const s = useScene();
  const pr = s.scene.props as PropsOf<'mechanism'>;
  const pic = PICTURES[pr.picture];
  if (!pic) throw new Error(`picture "${pr.picture}" is not registered in src/pictures/index.ts`);
  const k = textIn(s.lf, s.time.i);
  const anchors = Object.fromEntries((s.scene.cues ?? []).map((c) => [c.id, c.at]));
  const pp = {t: s.lf / s.fps, dur: s.dur, p: s.p, fps: s.fps, since: s.since, stage, anchors};
  const D3 = is3d ? pic.d3 : undefined, D2 = pic.d2;
  return (
    <>
      <Backdrop three={D3 ? <D3 {...pp} /> : null} flat={!D3 && D2 ? <D2 {...pp} /> : null} />
      {/* the card leaves just before the cut, as the next line's caption comes in, so a caption never sits over the
          previous scene's card through the wipe (visual review 2026-12-14, ears-pop v3: 34.0 s and 40-42 s) */}
      <div style={{opacity: 1 - ramp(s.lf - (s.dur - 6), 6)}}><Headline text={pr.headline} k={k} fps={s.fps} /></div>
      {(pr.labels ?? []).map((l, i) => {
        const lk = s.since(l.at);
        return lk < 0 ? null : (
          <div key={i} style={{position: 'absolute', left: stage.left + stage.width * (l.x ?? 0.5), top: stage.top + stage.height * (l.y ?? 0.85),
            transform: `translate(-50%, -50%) translateY(${(1 - ramp(lk, motion.fast)) * 12}px)`, opacity: ramp(lk, motion.fast), whiteSpace: 'nowrap'}}>
            <div style={{background: alpha(color.ink, 0.72), padding: `${space(1)}px ${space(2)}px`, borderRadius: space(2)}}>{/* plate: the bare 36 px label was the one hard spot at phone size (visual review 2026-12-14) */}
              <T size="body" role="paper" face="body">{l.text}</T>
            </div>
          </div>
        );
      })}
      <Source text={pr.source} o={ramp(k - motion.slow)} />
    </>
  );
};
