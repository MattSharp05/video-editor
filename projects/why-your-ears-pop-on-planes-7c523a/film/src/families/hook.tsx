// hook: frame 0 with the subject already moving and the claim in one line (frame-0 rules, video-script hook-types).
// Props: headline (+ highlight in signal), kicker, and one subject: num (counts up on its word), object (3D) or a
// film picture. Words are already arriving at frame 0.
import React from 'react';
import {interpolate} from 'remotion';
import {motion} from '../brand/tokens';
import type {PropsOf} from '../spec/schema';
import {PICTURES} from '../pictures';
import {Headline, T, pop, ramp, stage, textIn, useScene} from './parts';
import {Backdrop, is3d} from './backdrop';
import {Object3D, useGlb} from './objects';
import {KICKER_TOP, OBJECT_PLACE, headlineTop, objectTurn} from '../spec/layout';

export const Hook: React.FC = () => {
  const s = useScene();
  const pr = s.scene.props as PropsOf<'hook'>;
  // Frame-0 rule (one card read in under a second): the film's opening card is already settled at frame 0, not
  // arriving word by word (render 2026-12-14, two-trains: +60 frames covers 4 words' stagger and the spring).
  const k = textIn(s.lf, s.time.i) + (s.time.i === 0 ? 60 : 0);
  const glb = useGlb(pr.object?.kind === 'glb' ? pr.object.src : undefined);
  const pic = pr.picture ? PICTURES[pr.picture] : undefined;
  if (pr.picture && !pic) throw new Error(`picture "${pr.picture}" is not registered in src/pictures/index.ts`);
  const anchors = Object.fromEntries((s.scene.cues ?? []).map((c) => [c.id, c.at]));
  const pp = {t: s.lf / s.fps, dur: s.dur, p: s.p, fps: s.fps, since: s.since, stage, anchors};
  const n = pr.num, nk = n ? s.since(n.at) : -1;
  const shown = n?.value !== undefined ? Math.round(n.value * ramp(nk, motion.slow)) : null;
  const numText = n ? (shown !== null ? n.text.replace(/[\d,.]+/, shown.toLocaleString('en-US')) : n.text) : '';
  const D3 = is3d ? pic?.d3 : undefined, D2 = pic?.d2;
  const three = pr.object ? <Object3D spec={pr.object} glb={glb} rotY={objectTurn('hook', s.p)} place={OBJECT_PLACE.hook} /> : D3 ? <D3 {...pp} /> : null;
  const flat = !D3 && D2 ? <D2 {...pp} /> : null;
  return (
    <>
      <Backdrop flat={flat} three={three} />
      {pr.kicker && <div style={{position: 'absolute', top: KICKER_TOP, left: stage.left, opacity: ramp(k)}}><T size="label" role="muted" face="body">{pr.kicker}</T></div>}
      <Headline text={pr.headline} highlight={pr.highlight} k={k} fps={s.fps} size={pr.headline.length > 16 ? "h2" : "h1"} top={headlineTop(Boolean(pr.kicker))} />{/* a long card (the spoken line) at h2 so it stays one line at frame 0 */}
      {n && nk >= 0 && (
        <div style={{position: 'absolute', top: stage.top + stage.height * 0.3, left: stage.left, right: 1080 - stage.right, textAlign: 'center',
          transform: `scale(${interpolate(pop(nk, s.fps), [0, 1], [0.6, 1])})`, opacity: ramp(nk, motion.fast)}}>
          <T size="display" role="signal">{numText}</T>
        </div>
      )}
    </>
  );
};
