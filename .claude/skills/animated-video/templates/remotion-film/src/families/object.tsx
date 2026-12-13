// object: a three.js object showcase inside the scene contract: the object turns slowly (at most 45 degrees over
// the scene; the object moves, the camera only pushes or pans), labels point at its parts on their words.
// In 2D packs it renders with toon shading over the 2D ground.
import React from 'react';
import {color, line, motion, space} from '../brand/tokens';
import type {PropsOf} from '../spec/schema';
import {G, Headline, T, ramp, textIn, useScene} from './parts';
import {Backdrop, CAM} from './backdrop';
import {Object3D, useGlb} from './objects';
import {cameraAt, project} from './stage3d';

export const ObjectShowcase: React.FC = () => {
  const s = useScene();
  const pr = s.scene.props as PropsOf<'object'>;
  const k = textIn(s.lf, s.time.i);
  const glb = useGlb(pr.object.kind === 'glb' ? pr.object.src : undefined);
  const rot = (((pr.spin ?? 20) * (s.p - 0.5)) * Math.PI) / 180;
  const cam = cameraAt(s.scene.camera, s.p, CAM);
  const y0 = 1.2, sc = 1.3;
  return (
    <>
      <Backdrop three={<Object3D spec={pr.object} glb={glb} rotY={rot} y={y0} scale={sc} />} />
      {pr.headline && <Headline text={pr.headline} k={k} fps={s.fps} />}
      {(pr.labels ?? []).map((l, i) => {
        const lk = s.since(l.at);
        if (lk < 0) return null;
        const [x, y, z] = l.point, c = Math.cos(rot), sn = Math.sin(rot);
        const p = project(cam, [(x * c + z * sn) * sc, y * sc + y0, (-x * sn + z * c) * sc]);
        const right = p.x < 540, o = ramp(lk, motion.fast), lx = right ? p.x + space(10) : p.x - space(10);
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
