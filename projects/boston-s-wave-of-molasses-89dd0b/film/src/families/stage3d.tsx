// The 3D stage a family renders inside the same scene contract: one ThreeCanvas per scene, the ground of the style
// pack, and the only camera (move3d: a 1.05 -> 1.10 push or a small pan). Families put their objects in `children`.
//   luminous-3d  fog: dark fogged world, an emissive grid floor, drifting motes, a signal-tinted rim light
//   realistic-3d sky: a sky gradient, a lit ground with sun shadows, haze
//   2D packs     toon: transparent over the 2D Ground, flat toon shading (an object family in a 2D film)
// Scene-wide state (background, fog, tone mapping, camera) is set here every frame (three.md), never by a child.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {random} from 'remotion';
import {ThreeCanvas} from '../kit/three-canvas';
import {FAR, NEAR, move3d, type Move} from '../kit/move';
import {color, style, type ColorRole} from '../brand/tokens';

type V3 = [number, number, number];
export type Cam = {pos: V3; look: V3; fov: number};
export const ground = style.dimension === '3d' ? style.ground : 'toon';

/** Same camera as the stage, for projecting 3D points to the screen (labels drawn in HTML). */
export const cameraAt = (move: Move, p: number, base: Cam) => {
  const m = move3d(move, p, base);
  const cam = new THREE.PerspectiveCamera(m.fov, 1080 / 1920, NEAR, FAR);
  cam.position.set(...m.pos); cam.lookAt(...m.look); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  return cam;
};
export const project = (cam: THREE.PerspectiveCamera, p: V3) => {
  const v = new THREE.Vector3(...p).project(cam);
  return {x: (v.x * 0.5 + 0.5) * 1080, y: (-v.y * 0.5 + 0.5) * 1920};
};

const gridTexture = () => {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = color.ink; g.fillRect(0, 0, 512, 512);
  g.strokeStyle = color.edge; g.lineWidth = 3; g.globalAlpha = 0.55;
  for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, 512); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(512, i * 64); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(20, 20); t.colorSpace = THREE.SRGBColorSpace;
  return t;
};
const skyTexture = () => {
  const c = document.createElement('canvas'); c.width = 4; c.height = 256;
  const g = c.getContext('2d')!, gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, color.ink); gr.addColorStop(0.7, color.edge); gr.addColorStop(1, color.muted);
  g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};

const Shell: React.FC<{cam: Cam; move: Move; p: number}> = ({cam, move, p}) => {
  const {scene, camera, gl} = useThree();
  const sky = useMemo(() => (ground === 'sky' ? skyTexture() : null), []);
  const m = move3d(move, p, cam);
  const c = camera as THREE.PerspectiveCamera;
  c.fov = m.fov; c.near = NEAR; c.far = FAR; c.position.set(...m.pos); c.lookAt(...m.look); c.updateProjectionMatrix();
  gl.toneMapping = ground === 'toon' ? THREE.NoToneMapping : THREE.ACESFilmicToneMapping;
  gl.toneMappingExposure = style.stage?.exposure ?? 1;
  scene.background = ground === 'fog' ? new THREE.Color(color.ink) : sky;
  const fogR = style.stage?.fog ?? [10, 60];
  scene.fog = ground === 'toon' ? null : new THREE.Fog(ground === 'fog' ? color.ink : color.edge, fogR[0], fogR[1]);
  return null;
};

const Motes: React.FC<{t: number; n: number}> = ({t, n}) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry(), a = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { a[i * 3] = (random(`mx${i}`) - 0.5) * 30; a[i * 3 + 1] = random(`my${i}`) * 9; a[i * 3 + 2] = (random(`mz${i}`) - 0.5) * 30 - 4; }
    g.setAttribute('position', new THREE.BufferAttribute(a, 3)); return g;
  }, [n]);
  return <points geometry={geo} position={[Math.sin(t * 0.05) * 0.6, t * 0.04, 0]}>
    <pointsMaterial color={color.paper} size={0.05} transparent opacity={0.5} depthWrite={false} />
  </points>;
};

const Grounds: React.FC<{t: number}> = ({t}) => {
  const grid = useMemo(() => (ground === 'fog' ? gridTexture() : null), []);
  if (ground === 'fog') return (
    <>
      <ambientLight intensity={0.25} />
      <directionalLight position={[4, 8, 6]} intensity={1.6} color={color.paper} />
      <pointLight position={[-4, 3, -3]} intensity={30} distance={18} color={color.signal} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]}>
        <planeGeometry args={[120, 120]} />
        <meshStandardMaterial color={color.ink} emissive={color.edge} emissiveMap={grid!} emissiveIntensity={1.4} roughness={0.9} />
      </mesh>
      <Motes t={t} n={style.stage?.particles ?? 200} />
    </>
  );
  if (ground === 'sky') return (
    <>
      <hemisphereLight args={[color.paper, color.shade, 0.7]} />
      <directionalLight position={[6, 10, 5]} intensity={2.4} color={color.paper} castShadow shadow-mapSize={[1024, 1024]}
        shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-8} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[160, 160]} />
        <meshStandardMaterial color={color.surface} roughness={1} />
      </mesh>
    </>
  );
  return (<><ambientLight intensity={0.9} /><directionalLight position={[3, 6, 5]} intensity={1.8} /></>);
};

/** A material in the pack's technique for a colour role. */
export const useMat = (role: ColorRole = 'paper', glow = false) => useMemo(() => {
  const c = color[role];
  if (ground === 'toon') return new THREE.MeshToonMaterial({color: c});
  if (ground === 'fog') return new THREE.MeshStandardMaterial({color: c, roughness: 0.35, metalness: 0.2,
    emissive: glow || role === 'signal' ? c : new THREE.Color(0, 0, 0), emissiveIntensity: glow || role === 'signal' ? 0.55 : 0});
  return new THREE.MeshPhysicalMaterial({color: c, roughness: 0.45, metalness: 0.1, clearcoat: 0.3});
}, [role, glow]);

export const Stage3D: React.FC<{cam: Cam; move: Move; p: number; t: number; children?: React.ReactNode}> = ({cam, move, p, t, children}) => (
  <ThreeCanvas width={1080} height={1920} shadows={ground === 'sky'} gl={{antialias: true, alpha: ground === 'toon'}} style={{position: 'absolute', inset: 0}}>
    <Shell cam={cam} move={move} p={p} />
    <Grounds t={t} />
    {children}
  </ThreeCanvas>
);
