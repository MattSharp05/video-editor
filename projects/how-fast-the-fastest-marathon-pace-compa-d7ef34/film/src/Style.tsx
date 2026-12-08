// Style frame for the hook beat: the realistic-3d look, the accent (the green pace light) and the hook card type.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from './kit/three-canvas';
import {Finish} from './kit/finish';
import {SANS} from './kit/fonts';
import {Set, ACCENT} from './Scene';

const Cam: React.FC<{pos: [number, number, number]; look: [number, number, number]; mm: number}> = ({pos, look, mm}) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  cam.position.set(...pos);
  cam.filmGauge = 36;
  cam.setFocalLength(mm);
  cam.near = 0.05; cam.far = 3000;
  cam.lookAt(...look);
  cam.updateProjectionMatrix();
  return null;
};

type P = {cam?: [number, number, number]; look?: [number, number, number]; mm?: number; exposure?: number; title?: boolean; lit?: [number, number]};
export const Style: React.FC<P> = ({cam = [1.1, 0.42, 1.2], look = [2.2, 1.6, -60], mm = 24, exposure = 0.22, title = true, lit = [-3, -13]}) => (
  <AbsoluteFill style={{background: '#1a1410'}}>
    <Finish fr={0} bloom={0}>
      <ThreeCanvas width={1080} height={1920} dpr={2} shadows="percentage"
        onCreated={({gl}) => { gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = exposure; }}>
        <Cam pos={cam} look={look} mm={mm} />
        <Set lit={lit} />
      </ThreeCanvas>
    </Finish>
    {title && (
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 230, fontFamily: SANS, textAlign: 'center'}}>
        <div style={{fontSize: 96, fontWeight: 800, color: '#fff', letterSpacing: -2, lineHeight: 1.02, textShadow: '0 4px 30px rgba(0,0,0,0.5)'}}>100 m in 17 s.</div>
        <div style={{fontSize: 96, fontWeight: 800, color: ACCENT, letterSpacing: -2, lineHeight: 1.08, textShadow: '0 4px 30px rgba(0,0,0,0.5)'}}>Now 422 times.</div>
      </AbsoluteFill>
    )}
  </AbsoluteFill>
);
