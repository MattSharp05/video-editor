import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, fovAt, shotOf} from './cam';
import {mountainGeo, mountainMat, plinth} from './mountain';
import {T, ramp} from './timeline';
import {G, G_R, X2, EV, MK, EV_R, MK_R, EV_H, MK_H, FLOOR, TANK, globeYaw, globeScale, onGlobe, EVEREST, CHIMBORAZO, SPIKE_EV, SPIKE_CH} from './world';

const GOLD = new THREE.Color('#ffd27a');
export const PODIUM_DX = 0.62;

export const Scene: React.FC<{t: number; earth: THREE.Texture}> = ({t, earth}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const mat = useMemo(() => mountainMat(env), [env]);
  const evGeo = useMemo(() => mountainGeo({kind: 'peak', R: EV_R, H: EV_H, seed: 3, snow: 0.55}), []);
  const mkGeo = useMemo(() => mountainGeo({kind: 'shield', R: MK_R, H: MK_H, seed: 5, snow: 0.93}), []);
  const chGeo = useMemo(() => mountainGeo({kind: 'cone', R: 0.5, H: 0.95, seed: 9, snow: 0.45}), []);
  const plinths = useMemo(() => [0, 1, 2].map(() => plinth(env, 0.55, 0.34, 0.55)), [env]);
  const gold = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#d9a24a', metalness: 1, roughness: 0.22, envMap: env, envMapIntensity: 1.3}), [env]);
  const spikeMat = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#f3e7d6', roughness: 0.3, clearcoat: 1, envMap: env, envMapIntensity: 0.7}), [env]);

  const shot = shotOf(t);
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = fovAt(t); pc.near = 0.02; pc.far = 300; pc.updateProjectionMatrix();
  const onCut = shot === 'A' || shot === 'B', onG = shot === 'C', onPod = shot === 'D';
  const bg = new THREE.Color(onG ? '#07060a' : '#0b0706');
  scene.background = bg; scene.fog = new THREE.Fog(bg, onG ? 20 : onPod ? 6 : 9, onG ? 40 : onPod ? 12 : 20);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = onG ? 1.1 : 0.8;

  // the cutaway: water shows only once we pull back (the surface stays glossy and dark in shot A)
  const under = ramp(t, T.but, T.hawaii + 0.3);
  const yaw = globeYaw(t), gs = globeScale(t);
  // spikes on the globe: Everest and Chimborazo, pointing out along the radius
  const spike = (lat: number, lon: number, h: number) => {
    const base = onGlobe(t, lat, lon, -0.01), dir = base.clone().sub(G).normalize();
    return {p: base.clone().add(dir.clone().multiplyScalar(h / 2)), q: new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir), h};
  };
  const sEv = spike(EVEREST.lat, EVEREST.lon, SPIKE_EV), sCh = spike(CHIMBORAZO.lat, CHIMBORAZO.lon, SPIKE_CH);
  // podium: each figurine rises onto its plinth on its word
  const podK = [T.highest, T.tallest2, T.farthest2].map((a) => ramp(t, a - 0.25, a + 0.25));

  return (
    <>
      <hemisphereLight args={['#6a5a52', '#0a0605', 0.5]} />
      <directionalLight position={onG ? [G.x - 3, G.y + 3, 4] : [2.5, 4.5, 3.5]} intensity={onG ? 3.2 : 2.2} color="#ffd9a8" />
      <directionalLight position={onG ? [G.x + 4, G.y + 1, -3] : [-4, 2.5, -2]} intensity={onG ? 1.6 : 2.4} color="#ffb25a" />
      <directionalLight position={onG ? [G.x, G.y, 6] : [0.5, 1.5, 6]} intensity={onG ? 1.2 : 0.5} color="#ffe8cc" />

      {/* CUTAWAY: land block under Everest, sea floor, water, Everest, Mauna Kea */}
      <group visible={onCut}>
        <mesh position={[(-1.62 + -0.28) / 2, FLOOR / 2, -0.03]}><boxGeometry args={[1.34, -FLOOR, 1.45]} />
          <meshPhysicalMaterial color="#2c221c" roughness={0.45} clearcoat={0.6} envMap={env} envMapIntensity={0.3} /></mesh>
        <mesh position={[(TANK.x0 + TANK.x1) / 2, FLOOR - 0.04, 0]}><boxGeometry args={[TANK.x1 - TANK.x0 + 0.1, 0.08, TANK.z1 - TANK.z0 + 0.1]} />
          <meshPhysicalMaterial color="#1a1410" roughness={0.3} clearcoat={1} clearcoatRoughness={0.1} envMap={env} envMapIntensity={0.3} /></mesh>
        <mesh geometry={evGeo} material={mat} position={EV} />
        <mesh geometry={mkGeo} material={mat} position={MK} />
        {/* water body (a glass tank), its glossy surface, and a gold rim at sea level */}
        <mesh position={[(TANK.x0 + TANK.x1) / 2, FLOOR / 2 - 0.004, (TANK.z0 + TANK.z1) / 2]} renderOrder={2}><boxGeometry args={[TANK.x1 - TANK.x0, -FLOOR - 0.008, TANK.z1 - TANK.z0]} />
          <meshPhysicalMaterial color="#2b8fc0" transparent opacity={0.1 + 0.32 * under} roughness={0.1} depthWrite={false} envMap={env} envMapIntensity={0.4} side={THREE.DoubleSide} /></mesh>
        <mesh position={[(TANK.x0 + TANK.x1) / 2, -0.003, (TANK.z0 + TANK.z1) / 2]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={3}><planeGeometry args={[TANK.x1 - TANK.x0, TANK.z1 - TANK.z0]} />
          <meshPhysicalMaterial color="#0f3c52" transparent opacity={0.8 - 0.25 * under} roughness={0.05} clearcoat={1} envMap={env} envMapIntensity={0.9} depthWrite={false} /></mesh>
        <mesh position={[(TANK.x0 + TANK.x1) / 2, 0, TANK.z1 + 0.002]} renderOrder={4}><boxGeometry args={[TANK.x1 - TANK.x0, 0.012, 0.004]} />
          <meshBasicMaterial color={new THREE.Color('#7cc6f0').multiplyScalar(1.2)} toneMapped={false} transparent opacity={0.4 + 0.6 * under} /></mesh>
        {/* bubbles rising off Mauna Kea's flanks: the water is deep and alive */}
        {BUB.map((b, i) => { const y = FLOOR + 0.1 + ((t * b.v + b.ph) % 1) * (-FLOOR - 0.12); const o = under * Math.min(1, (0 - y) * 6);
          return <mesh key={i} position={[b.x + 0.03 * Math.sin(t * 3 + i), y, b.z]} scale={b.r}><sphereGeometry args={[1, 10, 8]} />
            <meshBasicMaterial color="#cfeeff" transparent opacity={0.55 * o} depthWrite={false} /></mesh>; })}
        {/* dark stage floor around the tank */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, FLOOR - 0.08, -2]}><planeGeometry args={[40, 30]} />
          <meshPhysicalMaterial color="#120c08" roughness={0.22} clearcoat={1} clearcoatRoughness={0.1} envMap={env} envMapIntensity={0.25} /></mesh>
      </group>

      {/* GLOBE: squashes at the equator on "bulges"; spikes for Everest and Chimborazo */}
      <group visible={onG}>
        <group position={G} scale={gs}>
          <group rotation={[0, yaw, 0]}>
            <mesh><sphereGeometry args={[G_R, 128, 96]} />
              <meshPhysicalMaterial map={earth} roughness={0.45} clearcoat={0.35} clearcoatRoughness={0.25} envMap={env} envMapIntensity={0.18} emissive={'#ffffff'} emissiveMap={earth} emissiveIntensity={0.18} /></mesh>
          </group>
          {/* gold axis pin */}
          <mesh material={gold}><cylinderGeometry args={[0.01, 0.01, 2.2, 12]} /></mesh>
        </group>
        {[sEv, sCh].map((s, i) => <mesh key={i} position={s.p} quaternion={s.q} material={spikeMat}><coneGeometry args={[0.05, s.h, 24]} /></mesh>)}
        <Stars />
      </group>

      {/* PODIUM: three plinths, a figurine on each */}
      <group visible={onPod} position={X2}>
        {plinths.map((p, i) => <primitive key={i} object={p} position={[(i - 1) * PODIUM_DX, 0, 0]} />)}
        <mesh geometry={evGeo} material={mat} position={[-PODIUM_DX, 0.355 + 0.06 * (1 - podK[0]), 0]} scale={[0.42, 0.42 * (0.7 + 0.3 * podK[0]), 0.42]} />
        <mesh geometry={mkGeo} material={mat} position={[0, 0.355 + 0.06 * (1 - podK[1]), 0]} scale={[0.27, 0.27 * (0.7 + 0.3 * podK[1]), 0.27]} />
        <mesh geometry={chGeo} material={mat} position={[PODIUM_DX, 0.355 + 0.06 * (1 - podK[2]), 0]} scale={[0.48, 0.55 * (0.7 + 0.3 * podK[2]), 0.48]} />
        {podK.map((k, i) => <mesh key={i} position={[(i - 1) * PODIUM_DX, 0.004, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.38, 0.393, 96]} />
          <meshBasicMaterial color={GOLD.clone().multiplyScalar(0.3 + 0.9 * k)} toneMapped={false} /></mesh>)}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -2]}><planeGeometry args={[30, 20]} />
          <meshPhysicalMaterial color="#140d09" roughness={0.22} clearcoat={1} clearcoatRoughness={0.1} envMap={env} envMapIntensity={0.25} /></mesh>
      </group>
    </>
  );
};

// bubbles: seeded positions over the tank, each loops bottom to top
const BUB = Array.from({length: 46}, (_, i) => ({x: -0.15 + random(`bx${i}`) * 2.1, z: 0.55 + random(`bz${i}`) * 0.35, v: 0.12 + random(`bv${i}`) * 0.15, ph: random(`bp${i}`), r: 0.012 + random(`br${i}`) * 0.02}));
// a few hundred faint warm specks behind the globe
const N_S = 500;
const starGeo = (() => {
  const g = new THREE.BufferGeometry(), a = new Float32Array(N_S * 3);
  for (let i = 0; i < N_S; i++) { a[i * 3] = G.x + (random(`sx${i}`) - 0.5) * 14; a[i * 3 + 1] = G.y + (random(`sy${i}`) - 0.5) * 22; a[i * 3 + 2] = -5 - random(`sz${i}`) * 4; }
  g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); return g;
})();
const Stars: React.FC = () => <points geometry={starGeo}><pointsMaterial size={0.02} color={new THREE.Color('#ffd9a0').multiplyScalar(0.5)} transparent depthWrite={false} toneMapped={false} fog={false} /></points>;
