// The one transition (Explainer Playbook ch 4, Matthew 2026-12-13, every style, 3D included): the incoming scene is
// revealed bottom-to-top behind a bar in the accent (signal) colour, over motion.wipe.frames (15). Its whoosh starts
// motion.wipe.whooshLead (4) frames before the wipe; scripts/facts.mts writes that cue into sound/cues.json.
// Film.tsx draws every scene change with it; nothing else changes scenes.
import React from 'react';
import {Easing} from 'remotion';
import {color, motion} from '../brand/tokens';

const ease = Easing.bezier(...motion.ease);
/** Clip style for the incoming scene at frame `k` of the wipe (0..frames). */
export const wipeClip = (k: number) => {
  const p = ease(Math.min(1, Math.max(0, k / motion.wipe.frames)));
  return {edge: (1 - p) * 100, p};
};
export const WipeBar: React.FC<{edge: number; p: number}> = ({edge, p}) =>
  p >= 1 ? null : (
    <div className="qa-graphic" style={{position: 'absolute', left: 0, right: 0, top: `${edge}%`, height: motion.wipe.bar,
      transform: 'translateY(-50%)', background: color.signal}} />
  );
