// Film-registered pictures: the part of a scene that is this film's own idea (the mechanism acting, a hook's
// subject). A family places a picture in its stage and keeps the layout, text, camera and timing; the picture reads
// only tokens and its props. Register each as {d2, d3}: d3 (three.js objects) renders inside the 3D stage in 3D packs,
// d2 (HTML/SVG in stage coordinates) everywhere else. A picture never sets the camera or changes scenes.
import type React from 'react';
import {Flow} from './flow';
import {Bellhop, Desk, Follow, Ghost, Payoff, Total, World, WrongSum} from './dollar';

export type PictureProps = {
  t: number; dur: number; p: number; fps: number;
  /** frames since an absolute time (an anchor's `at` in the spec); negative before it */
  since: (atS: number | undefined) => number;
  /** the stage rectangle in canvas px (2D) */
  stage: {left: number; top: number; width: number; height: number};
  anchors: Record<string, number | undefined>; // the scene's cues by id -> absolute seconds
};
export type Picture = {d2?: React.FC<PictureProps>; d3?: React.FC<PictureProps>};
export const PICTURES: Record<string, Picture> = {
  flow: Flow, // template example (unused by this film)
  world: World,       // the film's world behind every scene (families/backdrop.tsx): drifting bill outlines
  desk: Desk,         // hook: $10 bills into the till, the dashed $1 gap
  bellhop: Bellhop,   // the $5 change splits: 2 to the pocket, 1 to each friend
  wrongsum: WrongSum, // 3 x paid $9 -> $27 pile + the bellhop's 2 = $29, one outline short
  follow: Follow,     // the $27 splits: 25 into the till, 2 into the pocket
  ghost: Ghost,       // the +2 of the wrong sum are ghost copies of the 2 inside the $27
  payoff: Payoff,     // every dollar lights where it sits; the $29 shatters; $30 lands
  total: Total,       // 25 + 2 + 3 = 30; the outline and $29 dissolve
};
