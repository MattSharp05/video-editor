// Film-registered pictures: the part of a scene that is this film's own idea (the mechanism acting, a hook's
// subject). A family places a picture in its stage and keeps the layout, text, camera and timing; the picture reads
// only tokens and its props. Register each as {d2, d3}: d3 (three.js objects) renders inside the 3D stage in 3D packs,
// d2 (HTML/SVG in stage coordinates) everywhere else. A picture never sets the camera or changes scenes.
import type React from 'react';
import {CALENDAR, EYE, HYPER_KID} from './trial';
import {CAVEAT, MUMS_CLOSER, MUMS_RATING, MUMS_TOLD, PARTY, PAYOFF} from './study';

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
  'hyper-kid': HYPER_KID,     // hook: the bouncing kid with coral scribbles; blindfold on "Blind", calm on "no"
  calendar: CALENDAR,         // the blind trial: day one (coral cube) and day two (teal cube), blindfolds on "Nobody"
  eye: EYE,                   // the parent's eye: hyper only in the reflection, the real kid calm
  party: PARTY,               // the party table: the fun glows amber, the cake doesn't
  'mums-told': MUMS_TOLD,     // two mums, the same white cup, a coral vs teal tag; both cups hold teal
  'mums-rating': MUMS_RATING, // clipboards: the told-sugar mum's bar climbs; scribbles only in her sight cone
  'mums-closer': MUMS_CLOSER, // the told-sugar mum moves in; the other gap stays wide
  caveat: CAVEAT,             // four kids' day lines; one lifts a hair; a dotted ring and a question mark
  payoff: PAYOFF,             // the party (amber) above, the SUGAR tag turning amber below
};
