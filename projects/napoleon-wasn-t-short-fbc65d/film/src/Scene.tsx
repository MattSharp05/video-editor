import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {camAt, fovAt, shotOf} from './cam';
import {T, ramp, flip} from './timeline';
import {NAP_H, STICK, STICK_H, MEN, R, C, CARD_W, CARD_H} from './world';
import {figureGeo, hatGeo, hatTrimGeo, HAT_Y, HEAD, ARM, NAP_PAL, MAN_PAL, stickFace, rulerFace, cartoonCard, RULER_L, RULER_W} from './props';

const GOLD = new THREE.Color('#ffd27a');

// the figurine: lathe body, porcelain head, arms; Napoleon gets the bicorne
const Figure: React.FC<{geo: THREE.BufferGeometry; body: THREE.Material; arm: THREE.Material; head: THREE.Material; hat?: {geo: THREE.BufferGeometry; trim: THREE.BufferGeometry; mat: THREE.Material; gold: THREE.Material}; s?: number; sy?: number; pos: [number, number, number]; yaw?: number}> = ({geo, body, arm, head, hat, s = 1, sy = 1, pos, yaw = 0}) => (
  <group position={pos} rotation={[0, yaw, 0]} scale={[s * (1 + (1 - sy) * 0.35), s * sy, s * (1 + (1 - sy) * 0.35)]}>
    <mesh geometry={geo} material={body} />
    {[0.98, 1.1, 1.22, 1.34].map((y) => <mesh key={y} position={[0, y, 0.2]} material={hat ? hat.gold : arm}><sphereGeometry args={[0.018, 12, 8]} /></mesh>)}
    <mesh position={[0, HEAD.y, 0]} material={head}><sphereGeometry args={[HEAD.r, 40, 28]} /></mesh>
    {[-1, 1].map((k) => <mesh key={k} position={[k * ARM.x, ARM.y, 0.01]} rotation={[0, 0, k * 0.08]} material={arm}>
      <capsuleGeometry args={[ARM.r, ARM.len, 8, 16]} /></mesh>)}
    {hat && <group position={[0, HAT_Y, 0]}>
      <mesh geometry={hat.geo} material={hat.mat} />
      <mesh geometry={hat.trim} material={hat.gold} position={[0, 0, 0.038]} />
      <mesh position={[0.05, 0.065, 0.04]} material={hat.gold}><cylinderGeometry args={[0.028, 0.028, 0.012, 24]} /></mesh>
    </group>}
  </group>
);

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const M = useMemo(() => {
    const phys = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial({envMap: env, envMapIntensity: 0.9, clearcoat: 1, clearcoatRoughness: 0.08, roughness: 0.28, ...o});
    return {
      nap: phys({vertexColors: true}), man: phys({vertexColors: true, envMapIntensity: 0.6}),
      head: phys({color: '#ecd9c2', roughness: 0.35}), manHead: phys({color: '#9a948d', roughness: 0.35, envMapIntensity: 0.6}),
      hat: phys({color: '#0b0b0d', roughness: 0.4, envMapIntensity: 0.5}),
      napArm: phys({color: '#1d2c58'}), manArm: phys({color: '#77726c', envMapIntensity: 0.6}),
      gold: new THREE.MeshPhysicalMaterial({color: '#d9a24a', metalness: 1, roughness: 0.2, envMap: env, envMapIntensity: 1.4}),
      stickFr: phys({map: stickFace('fr'), roughness: 0.35, clearcoat: 0.6}), stickEn: phys({map: stickFace('en'), roughness: 0.35, clearcoat: 0.6}),
      wood: phys({color: '#3a2618', roughness: 0.4}),
      rulerFr: phys({map: rulerFace('fr'), roughness: 0.45, clearcoat: 0.3, envMapIntensity: 0.4}), rulerEn: phys({map: rulerFace('en'), roughness: 0.45, clearcoat: 0.3, envMapIntensity: 0.4}),
      card: new THREE.MeshPhysicalMaterial({map: cartoonCard(), roughness: 0.75, envMap: env, envMapIntensity: 0.25}),
      floor: phys({color: '#120c08', roughness: 0.22, clearcoatRoughness: 0.1, envMapIntensity: 0.25}),
      plinth: phys({color: '#1c1410', roughness: 0.25, envMapIntensity: 0.5}),
    };
  }, [env]);
  const G = useMemo(() => ({nap: figureGeo(NAP_PAL), man: figureGeo(MAN_PAL), hat: hatGeo(), trim: hatTrimGeo()}), []);

  const shot = shotOf(t);
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = fovAt(t); pc.near = 0.02; pc.far = 300; pc.updateProjectionMatrix();
  const onStage = shot === 'A' || shot === 'A2' || shot === 'E', onR = shot === 'R', onK = shot === 'K';
  const bg = new THREE.Color('#0b0706');
  scene.background = bg; scene.fog = new THREE.Fog(bg, 7, 16);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.85;

  // l01: on "made him short" the figurine squashes (the myth), and springs back on "After he died"
  const squash = ramp(t, T.made - 0.05, T.made + 0.35) * (1 - ramp(t, T.after - 0.1, T.after + 0.25));
  const sy = 1 - 0.3 * squash + 0.04 * Math.sin(Math.max(0, t - T.after) * 18) * Math.exp(-Math.max(0, t - T.after) * 5) * (t > T.after ? 1 : 0);
  // the slider drops from the top of the stick onto the head on "measured him"
  const sl = ramp(t, T.measured - 0.25, T.measured + 0.45);
  const sliderY = STICK_H - 0.05 + (NAP_H - (STICK_H - 0.05)) * sl;
  const fl = flip(t);
  // l05: the grey men slide in from the sides, one after another
  const menK = MEN.map((m, i) => ramp(t, T.tall + 0.15 + i * 0.12, T.tall + 0.75 + i * 0.12) * (shot === 'E' ? 0 : 1));
  // l06: the card rises on its easel; l07: the stamp hits (camera-side glow on the figurine)
  const rise = ramp(t, T.so - 0.4, T.so + 0.35);
  const glow = ramp(t, T.notMan - 0.1, T.notMan + 0.4);

  return (
    <>
      <hemisphereLight args={['#6a5a52', '#0a0605', 0.55]} />
      <directionalLight position={[2.5, 4.5, 3.5]} intensity={2.3} color="#ffd9a8" />
      <directionalLight position={[-4, 2.5, -2]} intensity={2.4} color="#ffb25a" />
      <directionalLight position={[0.5, 1.5, 6]} intensity={0.6} color="#ffe8cc" />

      {/* STAGE: the figurine, the measuring stick, the lineup */}
      <group visible={onStage}>
        <Figure geo={G.nap} body={M.nap} arm={M.napArm} head={M.head} hat={{geo: G.hat, trim: G.trim, mat: M.hat, gold: M.gold}} sy={sy} pos={[0, 0, 0]} />
        {MEN.map((m, i) => menK[i] > 0.001 && <Figure key={i} geo={G.man} body={M.man} arm={M.manArm} head={M.manHead} s={m.h / NAP_H}
          pos={[m.x + (m.x < 0 ? -1 : 1) * 2.6 * (1 - menK[i]), 0, -0.25]} />)}
        {/* the stick: a lacquered board on a gold foot, French face front, English face back; it turns on its axis */}
        <group position={STICK} rotation={[0, Math.PI * fl, 0]}>
          <mesh position={[0, STICK_H / 2, 0]} material={M.wood}><boxGeometry args={[0.13, STICK_H, 0.035]} /></mesh>
          <mesh position={[0, STICK_H / 2, 0.0181]} material={M.stickFr}><planeGeometry args={[0.13, STICK_H]} /></mesh>
          <mesh position={[0, STICK_H / 2, -0.0181]} rotation={[0, Math.PI, 0]} material={M.stickEn}><planeGeometry args={[0.13, STICK_H]} /></mesh>
          <mesh position={[0, 0.02, 0]} material={M.gold}><cylinderGeometry args={[0.13, 0.15, 0.04, 40]} /></mesh>
        </group>
        {/* the slider: a gold arm from the stick to over the head */}
        <group visible={t > T.measured - 0.3} position={[0, sliderY, STICK.z]}>
          <mesh position={[STICK.x - 0.085, 0, 0]} material={M.gold}><boxGeometry args={[0.07, 0.07, 0.07]} /></mesh>
          <mesh position={[STICK.x / 2 - 0.08, 0, 0]} material={M.gold}><boxGeometry args={[STICK.x - 0.05, 0.016, 0.05]} /></mesh>
        </group>
        <mesh position={[0, 0.003, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.24, 0.255, 96]} />
          <meshBasicMaterial color={GOLD.clone().multiplyScalar(0.35 + 1.0 * glow)} toneMapped={false} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -2]}><planeGeometry args={[30, 20]} /><primitive object={M.floor} attach="material" /></mesh>
      </group>

      {/* RULERS: French (left, ticks on its right edge) and English (right, ticks on its left edge), 0 marks level */}
      <group visible={onR} position={R}>
        <mesh position={[-RULER_W / 2 - 0.01, RULER_L / 2, 0]} material={M.wood}><boxGeometry args={[RULER_W, RULER_L, 0.04]} /></mesh>
        <mesh position={[-RULER_W / 2 - 0.01, RULER_L / 2, 0.0201]} material={M.rulerFr}><planeGeometry args={[RULER_W, RULER_L]} /></mesh>
        <mesh position={[RULER_W / 2 + 0.01, RULER_L / 2, 0]} material={M.wood}><boxGeometry args={[RULER_W, RULER_L, 0.04]} /></mesh>
        <mesh position={[RULER_W / 2 + 0.01, RULER_L / 2, 0.0201]} material={M.rulerEn}><planeGeometry args={[RULER_W, RULER_L]} /></mesh>
        <mesh position={[0, 0.03, 0]} material={M.plinth}><boxGeometry args={[1.0, 0.06, 0.3]} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -2]}><planeGeometry args={[30, 20]} /><primitive object={M.floor} attach="material" /></mesh>
      </group>

      {/* CARTOON: the paper card on a gold easel */}
      <group visible={onK} position={C}>
        <group position={[0, 1.0 - 0.6 * (1 - rise), 0]} rotation={[-0.06, 0, 0]}>
          <mesh material={M.card}><planeGeometry args={[CARD_W, CARD_H]} /></mesh>
          <mesh position={[0, 0, -0.012]} material={M.plinth}><boxGeometry args={[CARD_W + 0.06, CARD_H + 0.06, 0.02]} /></mesh>
        </group>
        {[-0.45, 0.45].map((x) => <mesh key={x} position={[x, 0.42, -0.08]} rotation={[0.12, 0, x < 0 ? 0.08 : -0.08]} material={M.gold}><cylinderGeometry args={[0.018, 0.018, 0.9, 12]} /></mesh>)}
        <mesh position={[0, 0.03, 0]} material={M.plinth}><boxGeometry args={[1.4, 0.06, 0.4]} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -2]}><planeGeometry args={[30, 20]} /><primitive object={M.floor} attach="material" /></mesh>
      </group>
    </>
  );
};
