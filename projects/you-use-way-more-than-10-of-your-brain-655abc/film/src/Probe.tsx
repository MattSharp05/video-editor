import React from 'react';
import {AbsoluteFill} from 'remotion';
import * as THREE from 'three';
import {ThreeCanvas} from './kit/three-canvas';
import {useBrain} from './brain';
// Orientation probe: the brain from +x, +y, +z with coloured axis markers (x red, y green, z blue).
const View: React.FC<{geo: THREE.BufferGeometry; eye: [number, number, number]}> = ({geo, eye}) => (
  <ThreeCanvas width={540} height={640} camera={{position: eye, fov: 40, up: eye[1] > 3 ? [0, 0, -1] : [0, 1, 0]}}
    onCreated={({camera}) => camera.lookAt(0, 0, 0)}>
    <ambientLight intensity={0.6} /><directionalLight position={[3, 4, 5]} intensity={2} />
    <mesh geometry={geo}><meshStandardMaterial color="#d9b8a8" roughness={0.6} /></mesh>
    <mesh position={[1.2, 0, 0]}><sphereGeometry args={[0.08]} /><meshBasicMaterial color="red" /></mesh>
    <mesh position={[0, 1.2, 0]}><sphereGeometry args={[0.08]} /><meshBasicMaterial color="lime" /></mesh>
    <mesh position={[0, 0, 1.2]}><sphereGeometry args={[0.08]} /><meshBasicMaterial color="blue" /></mesh>
  </ThreeCanvas>
);
export const Probe: React.FC = () => {
  const geo = useBrain();
  if (!geo) return null;
  return <AbsoluteFill style={{background: '#333', flexDirection: 'row', flexWrap: 'wrap'}}>
    <View geo={geo} eye={[5, 0, 0]} /><View geo={geo} eye={[0, 0, 5]} /><View geo={geo} eye={[0.01, 5, 0]} /><View geo={geo} eye={[-5, 0, 0]} />
  </AbsoluteFill>;
};
