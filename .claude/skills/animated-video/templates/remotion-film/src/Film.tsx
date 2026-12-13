// The film shell: draws the spec. Every scene is its family's component; every scene change is the one brand wipe
// (the incoming scene revealed bottom-to-top behind the accent bar over 15 frames, the outgoing one still playing
// under it); captions sit on top. Absolute frames throughout: a scene's times are its window from the voice.
// Props: spec (validated by calculateMetadata), captions (off for the mute test), qaHide ('text' | 'graphic': the
// visual check renders a frame without text or key graphics to measure contrast against what is behind them).
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {color, motion, style} from './brand/tokens';
import './brand/fonts';
import type {Spec} from './spec/schema';
import {timeline} from './spec/check';
import type {Word} from './spec/words';
import words from './words.json';
import {FAMILY_COMPONENTS} from './families';
import {Ctx} from './families/parts';
import {wipeClip, WipeBar} from './kit/wipe';
import {Captions} from './kit/captions';
import {Finish} from './kit/finish';

const W = words as Word[];
export type FilmProps = {spec: Spec; captions?: boolean; qaHide?: 'text' | 'graphic' | null};

export const Film: React.FC<FilmProps> = ({spec, captions = true, qaHide = null}) => {
  const fr = useCurrentFrame();
  const tl = timeline(spec);
  const WF = motion.wipe.frames;
  const layers: React.ReactNode[] = [];
  tl.scenes.forEach((st, i) => {
    const last = i === tl.scenes.length - 1;
    if (fr < st.from || fr >= st.to + (last ? 0 : WF)) return;
    const Comp = FAMILY_COMPONENTS[st.family as keyof typeof FAMILY_COMPONENTS];
    if (!Comp) throw new Error(`family "${st.family}" has no component`);
    const inWipe = i > 0 && fr < st.from + WF;
    const {edge, p} = wipeClip(fr - st.from);
    layers.push(
      <AbsoluteFill key={st.id} style={{clipPath: inWipe ? `inset(${edge}% 0 0 0)` : undefined, background: color.ink, overflow: 'hidden'}}>
        <Ctx.Provider value={{scene: spec.scenes[i], time: st, fr, fps: spec.fps, total: tl.total}}><Comp /></Ctx.Provider>
      </AbsoluteFill>,
    );
    if (inWipe) layers.push(<WipeBar key={`${st.id}-wipe`} edge={edge} p={p} />);
  });
  return (
    <AbsoluteFill style={{background: color.ink}}>
      {qaHide && <style>{`.qa-${qaHide}, .qa-${qaHide} * { visibility: hidden !important; }`}</style>}
      <Finish fr={fr} bloom={style.finish.bloom}>{layers}</Finish>
      {captions && <Captions t={fr / spec.fps} words={W} lines={spec.captions} />}
    </AbsoluteFill>
  );
};
