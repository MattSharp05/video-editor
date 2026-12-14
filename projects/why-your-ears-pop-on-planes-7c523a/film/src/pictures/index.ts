// Film-registered pictures: the part of a scene that is this film's own idea (the mechanism acting, a hook's
// subject). A family places a picture in its stage and keeps the layout, text, camera and timing; the picture reads
// only tokens and its props. Register each as {d2, d3}: d3 (three.js objects) renders inside the 3D stage in 3D packs,
// d2 (HTML/SVG in stage coordinates) everywhere else. A picture never sets the camera or changes scenes.
import type React from 'react';
import {EAR_PICTURES} from './ear/scenes';

export type PictureProps = {
  /** t: seconds into the scene; dur: the scene length in FRAMES (t / (dur / fps) = p); p: progress 0..1 */
  t: number; dur: number; p: number; fps: number;
  /** frames since an absolute time (an anchor's `at` in the spec); negative before it */
  since: (atS: number | undefined) => number;
  /** the stage rectangle in canvas px (2D) */
  stage: {left: number; top: number; width: number; height: number};
  anchors: Record<string, number | undefined>; // the scene's cues by id -> absolute seconds
};
export type Picture = {d2?: React.FC<PictureProps>; d3?: React.FC<PictureProps>};
// Why your ears pop on planes: two sets (sky, ear section) in src/pictures/ear/, one picture per beat.
export const PICTURES: Record<string, Picture> = {...EAR_PICTURES};
