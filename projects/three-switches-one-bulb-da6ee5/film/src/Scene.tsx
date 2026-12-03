import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, FOV, WALL, PLATE, SW_DX, BULB_A, HOUSE, floorY, bulbB} from './cam';
import {stateAt} from './state';
import {T, ramp} from './timeline';

// ---------- textures ----------
const canvasTex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const backTex = canvasTex(256, 512, (x) => {
  const g = x.createRadialGradient(128, 230, 10, 128, 260, 300);
  g.addColorStop(0, '#c98a3a'); g.addColorStop(0.25, '#6a3612'); g.addColorStop(0.6, '#1e0e06'); g.addColorStop(1, '#0a0605');
  x.fillStyle = g; x.fillRect(0, 0, 256, 512);
});
const dot = canvasTex(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.25, 'rgba(255,255,255,0.45)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
const plateTex = canvasTex(512, 220, (x) => {
  const g = x.createLinearGradient(0, 0, 512, 220); g.addColorStop(0, '#d9a957'); g.addColorStop(0.5, '#f3d28a'); g.addColorStop(1, '#b98a3c');
  x.fillStyle = g; x.fillRect(0, 0, 512, 220);
  for (let i = 0; i < 220; i += 2) { x.fillStyle = `rgba(90,60,20,${0.04 + 0.05 * random(`br${i}`)})`; x.fillRect(0, i, 512, 1); }
  x.fillStyle = 'rgba(40,24,8,0.92)'; x.font = '800 54px sans-serif'; x.textAlign = 'center';
  [1, 2, 3].forEach((n, k) => x.fillText(String(n), 256 + (k - 1) * 146, 206));
  x.strokeStyle = 'rgba(60,38,12,0.6)'; x.lineWidth = 4; x.strokeRect(6, 6, 500, 208);
});

// ---------- the bulb: an A19 lathe envelope on a brass screw base, hanging from a cord ----------
const BULB_PTS = (() => { const p: THREE.Vector2[] = [];
  for (let i = 0; i <= 24; i++) { const a = -Math.PI / 2 + (i / 24) * Math.PI * 0.82; p.push(new THREE.Vector2(Math.cos(a) * 0.06, Math.sin(a) * 0.06)); }
  p.push(new THREE.Vector2(0.034, 0.075), new THREE.Vector2(0.026, 0.095), new THREE.Vector2(0.025, 0.1)); return p; })();
const bulbGeo = new THREE.LatheGeometry(BULB_PTS, 40);
const filGeo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[-0.016, 0.03], [-0.012, -0.004], [-0.006, 0.006], [0, -0.006], [0.006, 0.006], [0.012, -0.004], [0.016, 0.03]].map(([x, y]) => new THREE.Vector3(x, y, 0))), 40, 0.0016, 6);
type BulbMode = {lit: number; warm: number; cold: number};
const Bulb: React.FC<{p: THREE.Vector3; m: BulbMode; cordTop: number; mats: ReturnType<typeof useMats>; t: number; seed: number; light?: boolean}> = ({p, m, cordTop, mats, t, seed, light = true}) => {
  const S = 1.7;   // a little larger than life so it reads at phone size
  const glass = useMemo(() => mats.glass.clone(), [mats]);
  const fil = useMemo(() => new THREE.MeshBasicMaterial({toneMapped: false}), []);
  glass.emissive.set('#ff6a1a').multiplyScalar(0.0);
  glass.color.set('#fff4e0');
  if (m.lit > 0) { glass.emissive.set('#fff0c8').multiplyScalar(1.1 * m.lit); }
  if (m.warm > 0) { const flick = 0.85 + 0.15 * Math.sin(t * 5 + seed); glass.emissive.set('#c8400a').multiplyScalar(0.55 * m.warm * flick); }
  if (m.cold > 0) { glass.color.lerp(new THREE.Color('#9cc8ff'), m.cold); }
  fil.color.set('#3a2a1a');
  if (m.lit > 0) fil.color.set('#fff6d8').multiplyScalar(3 * m.lit);
  if (m.warm > 0) fil.color.set('#ff4a10').multiplyScalar(0.9 * m.warm);
  const cordLen = cordTop - (p.y + 0.1 * S);
  return (
    <group position={p}>
      <mesh position={[0, 0.1 * S + cordLen / 2, 0]} material={mats.cord}><cylinderGeometry args={[0.006, 0.006, cordLen, 6]} /></mesh>
      <group scale={S}>
        {/* brass screw base */}
        <mesh position={[0, 0.112, 0]} material={mats.brass}><cylinderGeometry args={[0.024, 0.026, 0.03, 20]} /></mesh>
        {[0, 1, 2].map((k) => <mesh key={k} position={[0, 0.102 + k * 0.009, 0]} rotation={[Math.PI / 2, 0, 0]} material={mats.brass}><torusGeometry args={[0.026, 0.0025, 6, 24]} /></mesh>)}
        <mesh position={[0, 0.128, 0]} material={mats.cord}><cylinderGeometry args={[0.012, 0.018, 0.012, 12]} /></mesh>
        <mesh geometry={bulbGeo} material={glass} rotation={[Math.PI, 0, 0]} position={[0, 0.1 + -0.0, 0]} scale={[1, 1, 1]} />
        <mesh geometry={filGeo} material={fil} position={[0, 0.0, 0]} />
        <mesh position={[0, 0.06, 0]} material={mats.stem}><cylinderGeometry args={[0.002, 0.004, 0.06, 6]} /></mesh>
      </group>
      {/* glow halo (lit = big warm white; warm = small ember) */}
      {(m.lit > 0.01 || m.warm > 0.01) && (
        <sprite scale={m.lit > 0 ? [0.6 * m.lit, 0.6 * m.lit, 1] : [0.32, 0.32, 1]} position={[0, -0.01 * S, 0.02]}>
          <spriteMaterial map={dot} color={m.lit > 0 ? new THREE.Color('#ffd590').multiplyScalar(1.3) : new THREE.Color('#ff5a10').multiplyScalar(0.7 * m.warm)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </sprite>
      )}
      {light && m.lit > 0.01 && <pointLight intensity={2.2 * m.lit} distance={4} decay={1.4} color="#ffcf8a" />}
      {m.cold > 0.01 && <pointLight intensity={0.2 * m.cold} distance={2.2} decay={1.4} color="#6aa8ff" />}
      {m.warm > 0.01 && <pointLight intensity={0.6 * m.warm} distance={1.6} decay={1.5} color="#ff5a1a" />}
      {/* heat rising off the warm bulb: embers of shimmer drifting up */}
      {m.warm > 0.01 && [0, 1, 2, 3, 4, 5].map((k) => { const ph = ((t * 0.45 + k / 6 + seed * 0.13) % 1); const x = 0.05 * Math.sin(ph * 9 + k * 2.1);
        return <sprite key={k} position={[x, 0.08 + ph * 0.45, 0.01]} scale={[0.07, 0.11, 1]}>
          <spriteMaterial map={dot} color={new THREE.Color('#ff7a2a').multiplyScalar(0.55 * m.warm * Math.sin(Math.PI * ph))} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </sprite>; })}
      {/* cold: a faint blue rim */}
      {m.cold > 0.01 && <sprite scale={[0.22, 0.22, 1]} position={[0, -0.01 * S, -0.02]}>
        <spriteMaterial map={dot} color={new THREE.Color('#6aa8ff').multiplyScalar(0.18 * m.cold)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
      </sprite>}
    </group>
  );
};

// ---------- a toggle switch: dark housing, brass lever (up = on, glowing amber) ----------
const Toggle: React.FC<{p: THREE.Vector3; on: number; mats: ReturnType<typeof useMats>}> = ({p, on, mats}) => {
  const lever = useMemo(() => mats.brass.clone(), [mats]);
  lever.emissive.set('#ffa030').multiplyScalar(0.9 * on);
  const ang = -0.55 + 1.1 * on;   // rotation about x: + tips the lever up
  return (
    <group position={p}>
      <mesh material={mats.housing} position={[0, 0, 0.012]}><boxGeometry args={[0.07, 0.1, 0.024]} /></mesh>
      <mesh material={mats.housing} position={[0, 0, 0.026]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.018, 0.02, 0.012, 16]} /></mesh>
      <group position={[0, 0, 0.03]} rotation={[Math.PI / 2 - ang, 0, 0]}>
        <mesh material={lever} position={[0, 0.045, 0]}><cylinderGeometry args={[0.007, 0.01, 0.09, 12]} /></mesh>
        <mesh material={lever} position={[0, 0.092, 0]}><sphereGeometry args={[0.013, 14, 10]} /></mesh>
      </group>
      {on > 0.01 && <sprite position={[0, 0.06 * Math.sin(ang) + 0.0, 0.08]} scale={[0.16 * on, 0.16 * on, 1]}>
        <spriteMaterial map={dot} color={new THREE.Color('#ffb347').multiplyScalar(0.8)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
      </sprite>}
    </group>
  );
};

const useMats = (env: THREE.Texture) => useMemo(() => ({
  brass: new THREE.MeshPhysicalMaterial({color: '#d8a64e', metalness: 1, roughness: 0.24, envMap: env, envMapIntensity: 1.1, clearcoat: 0.6, clearcoatRoughness: 0.08}),
  glass: new THREE.MeshPhysicalMaterial({color: '#fff4e0', metalness: 0, roughness: 0.04, transparent: true, opacity: 0.42, envMap: env, envMapIntensity: 1.4, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false, emissive: new THREE.Color('#000000')}),
  cord: new THREE.MeshStandardMaterial({color: '#141010', roughness: 0.5}),
  stem: new THREE.MeshBasicMaterial({color: '#b8a890', transparent: true, opacity: 0.5}),
  housing: new THREE.MeshPhysicalMaterial({color: '#1b1512', roughness: 0.3, clearcoat: 0.8, envMap: env, envMapIntensity: 0.5}),
  plaster: new THREE.MeshStandardMaterial({color: '#4a372b', roughness: 0.86}),
  inner: new THREE.MeshStandardMaterial({color: '#5a4434', roughness: 0.9}),
  trim: new THREE.MeshPhysicalMaterial({color: '#2a1b12', roughness: 0.35, clearcoat: 0.7, envMap: env, envMapIntensity: 0.6}),
  door: new THREE.MeshPhysicalMaterial({color: '#3d2416', roughness: 0.42, clearcoat: 0.8, clearcoatRoughness: 0.15, envMap: env, envMapIntensity: 0.7}),
}), [env]);

const DUST = (() => { const N = 220, P: number[] = [];
  for (let i = 0; i < N; i++) P.push((random(`dx${i}`) - 0.5) * 7, random(`dy${i}`) * 4.6, (random(`dz${i}`) - 0.2) * 5);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return g; })();

const Box: React.FC<{m: THREE.Material; x0: number; x1: number; y0: number; y1: number; z0: number; z1: number}> = ({m, x0, x1, y0, y1, z0, z1}) => (
  <mesh material={m} position={[(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]}><boxGeometry args={[x1 - x0, y1 - y0, z1 - z0]} /></mesh>
);

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const mats = useMats(env);
  const plateMat = useMemo(() => new THREE.MeshPhysicalMaterial({map: plateTex, metalness: 0.85, roughness: 0.28, envMap: env, envMapIntensity: 0.9, clearcoat: 0.5}), [env]);
  const s = stateAt(t);
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.02; pc.far = 80; pc.updateProjectionMatrix();
  scene.background = new THREE.Color('#0a0605'); scene.fog = new THREE.Fog('#0a0605', 9, 26);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.25;
  const W = WALL, zb = W.z - W.th;
  return (
    <>
      <hemisphereLight args={['#7a6a60', '#140c08', 0.85]} />
      <directionalLight position={[-3, 4.5, 5]} intensity={1.6} color="#ffd2a0" />
      <directionalLight position={[3, 3, 4]} intensity={0.6} color="#c8d6ff" />
      <directionalLight position={[-2, 5, -4]} intensity={1.4} color="#ffb860" />
      {/* stage */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[s.shot ? HOUSE.x : 0, 0, 0]}>
        <circleGeometry args={[30, 64]} />
        <meshStandardMaterial color="#120c09" roughness={0.3} envMap={env} envMapIntensity={0.25} />
      </mesh>
      <points geometry={DUST} rotation={[0, t * 0.02, 0]} position={[s.shot ? HOUSE.x : 0, 0, 0]}>
        <pointsMaterial map={dot} size={0.045} color="#ffc070" transparent opacity={0.45} depthWrite={false} blending={THREE.AdditiveBlending} />
      </points>
      {s.shot === 0 && (
        <group>
          {/* warm glow far behind the set */}
          <mesh position={[0, 2.2, -5.5]}><planeGeometry args={[12, 10]} /><meshBasicMaterial map={backTex} toneMapped={false} /></mesh>
          {/* the wall around the door */}
          <Box m={mats.plaster} x0={W.x0} x1={W.doorX0} y0={0} y1={W.h} z0={zb} z1={W.z} />
          <Box m={mats.plaster} x0={W.doorX1} x1={W.x1} y0={0} y1={W.h} z0={zb} z1={W.z} />
          <Box m={mats.plaster} x0={W.doorX0} x1={W.doorX1} y0={W.doorH} y1={W.h} z0={zb} z1={W.z} />
          {/* door trim */}
          <Box m={mats.trim} x0={W.doorX0 - 0.06} x1={W.doorX0} y0={0} y1={W.doorH + 0.06} z0={zb - 0.01} z1={W.z + 0.025} />
          <Box m={mats.trim} x0={W.doorX1} x1={W.doorX1 + 0.06} y0={0} y1={W.doorH + 0.06} z0={zb - 0.01} z1={W.z + 0.025} />
          <Box m={mats.trim} x0={W.doorX0 - 0.06} x1={W.doorX1 + 0.06} y0={W.doorH} y1={W.doorH + 0.06} z0={zb - 0.01} z1={W.z + 0.025} />
          {/* the door, hinged on its right edge, swinging out toward us */}
          <group position={[W.doorX1 - 0.005, 0, W.z - 0.03]} rotation={[0, s.door * 1.0, 0]}>
            <mesh material={mats.door} position={[-(W.doorX1 - W.doorX0 - 0.01) / 2, W.doorH / 2, 0]}><boxGeometry args={[W.doorX1 - W.doorX0 - 0.01, W.doorH - 0.01, 0.045]} /></mesh>
            {[[0.35, 1.45], [0.35, 0.55]].map(([fx, fy], k) => <mesh key={k} material={mats.trim} position={[-(W.doorX1 - W.doorX0) / 2, fy, 0.026]}><boxGeometry args={[(W.doorX1 - W.doorX0) * 0.68, k ? 0.7 : 0.62, 0.01]} /></mesh>)}
            <mesh material={mats.brass} position={[-(W.doorX1 - W.doorX0) + 0.08, 1.0, 0.05]}><sphereGeometry args={[0.032, 16, 12]} /></mesh>
            <mesh material={mats.brass} position={[-(W.doorX1 - W.doorX0) + 0.08, 1.0, 0.03]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.012, 0.012, 0.04, 10]} /></mesh>
          </group>
          {/* switch plate and its three toggles */}
          <mesh material={plateMat} position={[PLATE.x, PLATE.y, W.z + 0.008]}><boxGeometry args={[3 * SW_DX + 0.12, 0.3, 0.016]} /></mesh>
          {[0, 1, 2].map((k) => <Toggle key={k} p={new THREE.Vector3(PLATE.x + (k - 1) * SW_DX, PLATE.y + 0.025, W.z + 0.016)} on={s.sw[k]} mats={mats} />)}
          {/* a cable from the plate up and over the wall (hidden path to the bulb) */}
          <Box m={mats.trim} x0={PLATE.x - 0.012} x1={PLATE.x + 0.012} y0={PLATE.y + 0.15} y1={W.h} z0={W.z} z1={W.z + 0.02} />
          {/* the room behind: back and side walls, a beam, the bulb */}
          <Box m={mats.inner} x0={W.x0} x1={W.x1} y0={0} y1={W.h} z0={-2.15} z1={-2.0} />
          <Box m={mats.inner} x0={W.x0} x1={W.x0 + 0.15} y0={0} y1={W.h} z0={-2.0} z1={zb} />
          <Box m={mats.inner} x0={W.x1 - 0.15} x1={W.x1} y0={0} y1={W.h} z0={-2.0} z1={zb} />
          <Box m={mats.trim} x0={W.x0} x1={W.x1} y0={W.h - 0.1} y1={W.h} z0={BULB_A.z - 0.06} z1={BULB_A.z + 0.06} />
          <Bulb p={BULB_A} m={{lit: s.hookLit, warm: 0, cold: 0}} cordTop={W.h - 0.1} mats={mats} t={t} seed={0} />
        </group>
      )}
      {s.shot === 1 && (
        <group>
          <mesh position={[HOUSE.x, 2.6, -5.5]}><planeGeometry args={[12, 12]} /><meshBasicMaterial map={backTex} toneMapped={false} /></mesh>
          {[0, 1, 2].map((i) => { const y = floorY(i), x0 = HOUSE.x - HOUSE.w / 2, x1 = HOUSE.x + HOUSE.w / 2, d = HOUSE.d;
            const mode = i === 2 ? {lit: s.lit, warm: 0, cold: 0} : i === 1 ? {lit: 0, warm: s.warm * ramp(t, T.boff - 0.4, T.boff), cold: 0} : {lit: 0, warm: 0, cold: s.cold * ramp(t, T.cold - 0.5, T.cold - 0.1)};
            const wallM = i === 0 ? mats.inner : mats.inner;
            return (
              <group key={i}>
                <Box m={mats.trim} x0={x0 - 0.08} x1={x1 + 0.08} y0={y} y1={y + HOUSE.slab} z0={-d - 0.1} z1={0.08} />
                <Box m={wallM} x0={x0} x1={x1} y0={y + HOUSE.slab} y1={y + HOUSE.fh} z0={-d - 0.1} z1={-d} />
                <Box m={mats.plaster} x0={x0 - 0.08} x1={x0} y0={y + HOUSE.slab} y1={y + HOUSE.fh} z0={-d - 0.1} z1={0.08} />
                <Box m={mats.plaster} x0={x1} x1={x1 + 0.08} y0={y + HOUSE.slab} y1={y + HOUSE.fh} z0={-d - 0.1} z1={0.08} />
                <Bulb p={bulbB(i)} m={mode} cordTop={y + HOUSE.fh} mats={mats} t={t} seed={i * 3.1} />
              </group>
            ); })}
          <Box m={mats.trim} x0={HOUSE.x - HOUSE.w / 2 - 0.1} x1={HOUSE.x + HOUSE.w / 2 + 0.1} y0={3 * HOUSE.fh} y1={3 * HOUSE.fh + 0.1} z0={-HOUSE.d - 0.12} z1={0.1} />
        </group>
      )}
    </>
  );
};
