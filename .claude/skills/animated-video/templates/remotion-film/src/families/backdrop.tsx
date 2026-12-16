// What sits behind a family's text: in 2D packs the Ground and the family's SVG/HTML under the camera's push or pan;
// in 3D packs (and for 3D objects in 2D packs) the Stage3D with the family's three.js children.
import React from 'react';
import {style} from '../brand/tokens';
import {Ground, Picture, useScene} from './parts';
import {Stage3D, type Cam} from './stage3d';
import {STAGE_CAM} from '../kit/move';

export const is3d = style.dimension === '3d';
// The object sits at y 1.2, framed in the lower two thirds so the headline above stays clear (src/kit/move.ts STAGE_CAM,
// the camera the validator checks against the bands and the props' bounding spheres).
export const CAM: Cam = STAGE_CAM;

export const Backdrop: React.FC<{flat?: React.ReactNode; three?: React.ReactNode; cam?: Cam}> = ({flat, three, cam = CAM}) => {
  const {scene, p, lf, fps} = useScene();
  const t = lf / fps;
  if (is3d) return (<><Stage3D cam={cam} move={scene.camera} p={p} t={t}>{three}</Stage3D>{flat}</>);
  return (
    <>
      <Picture move={scene.camera} p={p}><Ground />{flat}</Picture>
      {three && <Stage3D cam={cam} move={scene.camera} p={p} t={t}>{three}</Stage3D>}
    </>
  );
};
