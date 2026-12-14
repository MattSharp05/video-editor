// Example picture (template): a cause sends a stream that fills its effect, starting on the scene's cue "send" and
// filling on "fill". Shows the picture contract; replace it with the film's own mechanism.
import React from 'react';
import {random} from 'remotion';
import {color, line, motion} from '../brand/tokens';
import {G, ramp} from '../families/parts';
import {useMat} from '../families/stage3d';
import type {Picture, PictureProps} from './index';

const D2: React.FC<PictureProps> = ({since, stage, anchors}) => {
  const go = since(anchors.send), fill = ramp(since(anchors.fill), motion.slow);
  const ax = stage.left + stage.width * 0.2, bx = stage.left + stage.width * 0.8, y = stage.top + stage.height * 0.5;
  const r = stage.width * 0.11;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
      <G><circle cx={ax} cy={y} r={r} fill={color.paper} /></G>
      <circle cx={bx} cy={y} r={r} fill="none" stroke={color.muted} strokeWidth={line.connector} />
      <circle cx={bx} cy={y} r={r * fill} fill={color.signal} />
      {go > 0 && Array.from({length: 14}, (_, i) => {
        const u = ((go / 30) * 0.8 + i / 14) % 1;
        return <circle key={i} cx={ax + (bx - ax) * u} cy={y + Math.sin(u * Math.PI * 2 + i) * r * 0.25 * (random(`f${i}`) + 0.3)} r={10} fill={color.signal} opacity={1 - fill * 0.6} />;
      })}
    </svg>
  );
};
const D3: React.FC<PictureProps> = ({since, anchors}) => {
  const go = since(anchors.send), fill = ramp(since(anchors.fill), motion.slow);
  const a = useMat('paper'), b = useMat('signal', true), dot = useMat('signal', true);
  return (
    <group position={[0, 1.2, 0]}>
      <mesh position={[-1.8, 0, 0]} material={a}><sphereGeometry args={[0.6, 48, 32]} /></mesh>
      <mesh position={[1.8, 0, 0]} material={b} scale={0.2 + 0.8 * fill}><sphereGeometry args={[0.6, 48, 32]} /></mesh>
      {go > 0 && Array.from({length: 12}, (_, i) => {
        const u = ((go / 30) * 0.8 + i / 12) % 1;
        return <mesh key={i} position={[-1.8 + 3.6 * u, Math.sin(u * 6.28 + i) * 0.2, 0]} material={dot}><sphereGeometry args={[0.07, 12, 8]} /></mesh>;
      })}
    </group>
  );
};
export const Flow: Picture = {d2: D2, d3: D3};
