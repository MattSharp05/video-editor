// object: a three.js object showcase inside the scene contract: the object turns slowly (at most 45 degrees over
// the scene; the object moves, the camera only pushes or pans), labels point at its parts on their words.
// In 2D packs it renders with toon shading over the 2D ground.
import React from 'react';
import {color, line, motion, space} from '../brand/tokens';
import type {PropsOf} from '../spec/schema';
import {G, Headline, T, ramp, textIn, useScene} from './parts';
import {Backdrop, CAM} from './backdrop';
import {Object3D, useGlb} from './objects';
import {move3d, screenOf} from '../kit/move';
import {LABEL_GAP, OBJECT_PLACE, objectPoint, objectTurn} from '../spec/layout';

export const ObjectShowcase: React.FC = () => {
  const s = useScene();
  const pr = s.scene.props as PropsOf<'object'>;
  const k = textIn(s.lf, s.time.i);
  const glb = useGlb(pr.object.kind === 'glb' ? pr.object.src : undefined);
  const rot = objectTurn('object', s.p, pr.spin);
  const cam = move3d(s.scene.camera, s.p, CAM);
  const place = OBJECT_PLACE.object;
  return (
    <>
      <Backdrop three={<Object3D spec={pr.object} glb={glb} rotY={rot} place={place} />} />
      {pr.headline && <Headline text={pr.headline} k={k} fps={s.fps} />}
      {(pr.labels ?? []).map((l, i) => {
        const lk = s.since(l.at);
        if (lk < 0) return null;
        // the same projection and placement the validator checks against the lead band (src/spec/layout.ts)
        const p = screenOf(cam, objectPoint(l.point, rot, place));
        const right = p.x < 540, o = ramp(lk, motion.fast), lx = right ? p.x + LABEL_GAP : p.x - LABEL_GAP;
        return (
          <div key={i} style={{position: 'absolute', inset: 0, opacity: o}}>
            <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}} className="qa-graphic">
              <circle cx={p.x} cy={p.y} r={space(1.5)} fill={color.signal} />
              <line x1={p.x} y1={p.y} x2={lx} y2={p.y} stroke={color.paper} strokeWidth={line.rule} />
            </svg>
            <div style={{position: 'absolute', top: p.y, left: right ? lx + space(2) : undefined, right: right ? undefined : 1080 - lx + space(2), transform: 'translateY(-50%)', whiteSpace: 'nowrap'}}>
              <G style={{background: color.ink, padding: `${space(1)}px ${space(2)}px`, borderRadius: space(1)}}><T size="label" role="paper" face="body">{l.text}</T></G>
            </div>
          </div>
        );
      })}
    </>
  );
};
