// What sits behind a family's text: in 2D packs the Ground and the family's SVG/HTML under the camera's push or pan;
// in 3D packs (and for 3D objects in 2D packs) the Stage3D with the family's three.js children.
import React from 'react';
import {style} from '../brand/tokens';
import {Ground, Picture, useScene} from './parts';
import {Stage3D, type Cam} from './stage3d';
import {STAGE_CAM} from '../kit/move';
import {PICTURES} from '../pictures';

export const is3d = style.dimension === '3d';
// The object sits at y 1.2, framed in the lower two thirds so the headline above stays clear (src/kit/move.ts STAGE_CAM,
// the camera the validator checks against the bands and the props' bounding spheres).
export const CAM: Cam = STAGE_CAM;

export const Backdrop: React.FC<{flat?: React.ReactNode; three?: React.ReactNode; cam?: Cam}> = ({flat, three, cam = CAM}) => {
  const {scene, p, lf, fps, fr, since} = useScene();
  const t = lf / fps;
  // The film's world behind every 2D scene (motion principles: "the background is the film's world"): a picture
  // registered as `world` in src/pictures/index.ts, drawn on the film's clock (fr) so it runs on across the wipes.
  const World = PICTURES.world?.d2;
  const world = World ? <World t={fr / fps} dur={0} p={p} fps={fps} since={since} anchors={{}} stage={{left: 0, top: 0, width: 1080, height: 1920}} /> : null;
  if (is3d) return (<><Stage3D cam={cam} move={scene.camera} p={p} t={t}>{three}</Stage3D>{flat}</>);
  return (
    <>
      <Picture move={scene.camera} p={p}><Ground />{world}{flat}</Picture>
      {three && <Stage3D cam={cam} move={scene.camera} p={p} t={t}>{three}</Stage3D>}
    </>
  );
};
