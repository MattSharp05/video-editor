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
import {layersAt} from './kit/cut';
import {Captions} from './kit/captions';
const norm1 = (x: string) => x.toLowerCase().replace(/[^a-z0-9 ]/g, '').trim();
import {Finish} from './kit/finish';

const W = words as Word[];
export type FilmProps = {spec: Spec; captions?: boolean; qaHide?: 'text' | 'graphic' | null};

export const Film: React.FC<FilmProps> = ({spec, captions = true, qaHide = null}) => {
  const fr = useCurrentFrame();
  const tl = timeline(spec);
  const WF = motion.wipe.frames;
  const layers: React.ReactNode[] = [];
  // which scenes are on screen and where the wipe is: src/kit/cut.ts (tested around every cut by npm run test:cuts)
  for (const layer of layersAt(tl.scenes, fr, WF, style.twos)) {
    const i = layer.i, st = tl.scenes[i];
    const Comp = FAMILY_COMPONENTS[st.family as keyof typeof FAMILY_COMPONENTS];
    if (!Comp) throw new Error(`family "${st.family}" has no component`);
    const inWipe = layer.wipe !== null;
    const {edge, p} = wipeClip(layer.wipe ?? WF);
    layers.push(
      <AbsoluteFill key={st.id} style={{clipPath: inWipe ? `inset(${edge}% 0 0 0)` : undefined, background: color.ink, overflow: 'hidden'}}>
        <Ctx.Provider value={{scene: spec.scenes[i], time: st, fr: layer.frame, fps: spec.fps, total: tl.total}}><Comp /></Ctx.Provider>
      </AbsoluteFill>,
    );
    if (inWipe) layers.push(<WipeBar key={`${st.id}-wipe`} edge={edge} p={p} />);
  }
  return (
    <AbsoluteFill style={{background: color.ink}}>
      {qaHide && <style>{`.qa-${qaHide}, .qa-${qaHide} * { visibility: hidden !important; }`}</style>}
      <Finish fr={fr} bloom={style.finish.bloom}>{layers}</Finish>
      {captions && <Captions t={fr / spec.fps} words={W} lines={spec.captions}
        hideFirst={norm1(spec.captions[0]) === norm1(String((spec.scenes[0].props as {headline?: string}).headline ?? ''))} />}
    </AbsoluteFill>
  );
};
