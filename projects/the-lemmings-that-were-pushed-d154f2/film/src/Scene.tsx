import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {random} from 'remotion';
import {camAt, fovAt} from './cam';
import {makeLemming, lemmingMats} from './lemming';
import {T, ramp} from './timeline';
import {CH, EDGE, CLIFF_X0, CLIFF_Z, TT, TT_R, TT_H, CRATE, CRATE_S, CAMERA_AT, ISLE_R, setA, ttAngle, boardX, boardO, crateY, lidOpen,
  SPLASHES, LEMMINGS, lemmingsAt} from './world';

const canvasTex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};
const dotTex = canvasTex(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
const shadowTex = canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(0,0,0,0.8)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
const speckle = (base: string, n: number, cols: string[], rep: number) => { const t = canvasTex(512, 512, (x) => { x.fillStyle = base; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < n; i++) { x.fillStyle = cols[Math.floor(random(`c${base}${i}`) * cols.length)]; x.fillRect(random(`x${base}${i}`) * 512, random(`y${base}${i}`) * 512, 1 + 3 * random(`w${base}${i}`), 1 + 3 * random(`h${base}${i}`)); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); return t; };
const rockTex = speckle('#5a4636', 30000, ['rgba(30,20,14,0.5)', 'rgba(120,96,74,0.4)', 'rgba(15,10,8,0.6)'], 2);
const snowTex = speckle('#e8eef2', 9000, ['rgba(190,205,215,0.5)', 'rgba(255,255,255,0.8)'], 3);
const woodTex = canvasTex(256, 256, (x) => { x.fillStyle = '#b07a3e'; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 60; i++) { x.strokeStyle = `rgba(70,40,15,${0.15 + 0.25 * random(`wg${i}`)})`; x.lineWidth = 1 + 2 * random(`wl${i}`); x.beginPath(); const y = random(`wy${i}`) * 256; x.moveTo(0, y); x.bezierCurveTo(80, y + 6, 170, y - 6, 256, y + 3); x.stroke(); } });
const HEAT = new THREE.Color('#ffb347');

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const mats = useMemo(() => lemmingMats(env), [env]);
  const lem = useMemo(() => Array.from({length: LEMMINGS}, () => makeLemming(mats)), [mats]);
  const M = useMemo(() => ({
    rock: new THREE.MeshPhysicalMaterial({color: '#8a6e58', map: rockTex, roughness: 0.55, clearcoat: 0.6, clearcoatRoughness: 0.3, envMap: env, envMapIntensity: 0.5}),
    snow: new THREE.MeshPhysicalMaterial({color: '#a9b2b8', map: snowTex, roughness: 0.5, clearcoat: 0.6, clearcoatRoughness: 0.2, envMap: env, envMapIntensity: 0.6, sheen: 0.6, sheenColor: new THREE.Color('#cfe6ff')}),
    gold: new THREE.MeshPhysicalMaterial({color: '#d9a24a', metalness: 1, roughness: 0.22, envMap: env, envMapIntensity: 1.3}),
    black: new THREE.MeshPhysicalMaterial({color: '#141010', roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.08, envMap: env, envMapIntensity: 1.0}),
    wood: new THREE.MeshPhysicalMaterial({color: '#ffffff', map: woodTex, roughness: 0.45, clearcoat: 0.8, clearcoatRoughness: 0.2, envMap: env, envMapIntensity: 0.7}),
    water: new THREE.MeshPhysicalMaterial({color: '#0a1114', roughness: 0.08, metalness: 0.1, clearcoat: 1, clearcoatRoughness: 0.05, envMap: env, envMapIntensity: 0.55}),
    moss: new THREE.MeshPhysicalMaterial({color: '#7f9a5e', roughness: 0.6, clearcoat: 0.4, envMap: env, envMapIntensity: 0.5}),
  }), [env]);
  const cliffGeo = useMemo(() => new RoundedBoxGeometry(EDGE - CLIFF_X0, CH + 0.3, CLIFF_Z * 2, 4, 0.06), []);
  const capGeo = useMemo(() => new RoundedBoxGeometry(EDGE - CLIFF_X0 + 0.02, 0.07, CLIFF_Z * 2 + 0.02, 3, 0.03), []);
  // rocks at the cliff foot and on the island
  const rocks = useMemo(() => Array.from({length: 14}, (_, i) => ({p: new THREE.Vector3(EDGE + 0.05 + 0.35 * random(`rx${i}`), 0.02, -CLIFF_Z + 2 * CLIFF_Z * random(`rz${i}`)), s: 0.08 + 0.14 * random(`rs${i}`), r: random(`rr${i}`) * 3})), []);
  const moss = useMemo(() => { const N = 90, m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 14, 8), M.moss, N), m4 = new THREE.Matrix4();
    for (let i = 0; i < N; i++) { const r = (ISLE_R - 0.15) * Math.sqrt(random(`mr${i}`)), a = random(`ma${i}`) * 6.283, s = 0.06 + 0.12 * random(`ms${i}`);
      m4.compose(new THREE.Vector3(Math.cos(a) * r, 0.06, Math.sin(a) * r), new THREE.Quaternion(), new THREE.Vector3(s * 1.4, s * 0.25, s)); m.setMatrixAt(i, m4); }
    return m; }, [M]);
  const N_SPL = 60 * SPLASHES.length;
  const spl = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N_SPL * 3), 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(N_SPL * 3), 3)); return g; }, [N_SPL]);
  const N_SN = 400;
  const snowfall = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N_SN * 3), 3)); return g; }, []);

  // camera
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = fovAt(t); pc.near = 0.02; pc.far = 200; pc.updateProjectionMatrix();
  const bg = new THREE.Color('#0b0706');
  scene.background = bg; scene.fog = new THREE.Fog(bg, 7, 22);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;

  const A = setA(t);
  lemmingsAt(t).forEach((p, i) => lem[i].pose(p));
  // splashes: a burst of droplets per splash
  const SP = spl.attributes.position as THREE.BufferAttribute, SC = spl.attributes.color as THREE.BufferAttribute;
  SPLASHES.forEach((s, k) => { for (let j = 0; j < 60; j++) { const n = k * 60 + j, age = t - s.t - 0.03 * random(`sd${n}`), life = 0.8;
    if (age < 0 || age > life || !A) { SP.setXYZ(n, 0, -5, 0); SC.setXYZ(n, 0, 0, 0); continue; }
    const a = random(`sa${n}`) * 6.283, v = 0.25 + 0.5 * random(`sv${n}`), up = 1.2 + 1.6 * random(`su${n}`);
    const y = up * age - 3 * age * age; const f = (1 - age / life) * (y > 0 ? 1 : 0);
    SP.setXYZ(n, s.x + Math.cos(a) * v * age, Math.max(0, y), s.z + Math.sin(a) * v * age); SC.setXYZ(n, 0.95 * f, 0.85 * f, 0.7 * f); } });
  SP.needsUpdate = true; SC.needsUpdate = true;
  // light snow drifting over the tundra
  const NP = snowfall.attributes.position as THREE.BufferAttribute;
  for (let j = 0; j < N_SN; j++) NP.setXYZ(j, -3 + 6 * random(`nx${j}`) + 0.3 * Math.sin(t * 0.7 + j), 0.1 + ((random(`ny${j}`) * 3.5 - t * (0.18 + 0.12 * random(`nv${j}`))) % 3.5 + 3.5) % 3.5, -3 + 6 * random(`nz${j}`));
  NP.needsUpdate = true;

  const ang = ttAngle(t), bo = boardO(t), cy = crateY(t), lid = lidOpen(t);
  const rolling = t >= T.faked;
  const reel = rolling ? (t - T.faked) * 5 : 0;
  // the film camera aims at the ledge
  const camHead = new THREE.Vector3(CAMERA_AT.x, 1.12, CAMERA_AT.z), aim = new THREE.Vector3(0.1, CH + 0.1, 0);
  const camYaw = Math.atan2(aim.x - camHead.x, aim.z - camHead.z), camPitch = Math.atan2(aim.y - camHead.y, Math.hypot(aim.x - camHead.x, aim.z - camHead.z));
  const rec = rolling && Math.floor(t * 2) % 2 === 0 ? 1 : 0.15;
  const crowdGlow = ramp(t, T.boom - 0.3, T.boom + 0.2) * (1 - ramp(t, T.crash, T.crash + 0.5));
  // ripples where they splashed
  const ripples = SPLASHES.map((s, k) => { const age = t - s.t; if (age < 0 || age > 1.6 || !A) return null; return {k, s, r: 0.05 + 0.5 * age, o: 1 - age / 1.6}; });

  return (
    <>
      <hemisphereLight args={['#6a6670', '#0a0605', 0.5]} />
      <directionalLight position={[3, 4, 3]} intensity={2.6} color="#ffc47a" />
      <directionalLight position={[-3.5, 2.6, -2]} intensity={2.0} color="#ffb25a" />
      <directionalLight position={[0.5, 1.4, 5]} intensity={0.7} color="#ffe2bd" />
      {A && <pointLight position={[CAMERA_AT.x - 0.4, 1.6, CAMERA_AT.z - 0.3]} intensity={rolling ? 0.8 : 0} distance={3} decay={1.5} color="#fff0d8" />}
      {!A && <pointLight position={[0, 2.2, 0.6]} intensity={1.2 + 1.5 * crowdGlow} distance={5} decay={1.4} color="#ffd6a0" />}

      {/* dark water floor */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} material={M.water}><circleGeometry args={[40, 96]} /></mesh>
      {ripples.map((r) => r && <mesh key={r.k} rotation={[-Math.PI / 2, 0, 0]} position={[r.s.x, 0.004, r.s.z]}><ringGeometry args={[r.r, r.r + 0.02, 64]} />
        <meshBasicMaterial color={HEAT.clone().multiplyScalar(0.9 * r.o)} transparent opacity={r.o} toneMapped={false} depthWrite={false} /></mesh>)}
      <points geometry={spl}><pointsMaterial map={dotTex} size={0.05} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>

      {A && <group>
        {/* the cliff: dark rock with a snow cap */}
        <mesh geometry={cliffGeo} material={M.rock} position={[(EDGE + CLIFF_X0) / 2, (CH - 0.3) / 2, 0]} />
        <mesh geometry={capGeo} material={M.snow} position={[(EDGE + CLIFF_X0) / 2, CH - 0.01, 0]} />
                {/* the turntable: snowy top, gold rim, dark marks so the spin reads */}
        <group position={[TT.x, CH, TT.z]} rotation={[0, ang, 0]}>
          <mesh material={M.gold} position={[0, 0.01, 0]}><cylinderGeometry args={[TT_R + 0.02, TT_R + 0.04, 0.03, 64]} /></mesh>
          <mesh material={M.snow} position={[0, TT_H / 2 + 0.01, 0]}><cylinderGeometry args={[TT_R, TT_R, TT_H - 0.01, 64]} /></mesh>
          <mesh material={M.gold} position={[0, TT_H + 0.004, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[TT_R, 0.012, 10, 64]} /></mesh>
          {[0, 1, 2, 3, 4, 5, 6, 7].map((k) => <mesh key={k} material={M.gold} position={[Math.cos(k * 0.785) * (TT_R - 0.05), TT_H + 0.003, Math.sin(k * 0.785) * (TT_R - 0.05)]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.02, 16]} /></mesh>)}
          <mesh material={M.gold} position={[0, TT_H + 0.02, 0]}><cylinderGeometry args={[0.03, 0.03, 0.04, 20]} /></mesh>
        </group>
        {/* the crate (drops in on "But the crew"), lid hinged at the back */}
        {cy < 5 && <group position={[CRATE.x, cy, CRATE.z]}>
          <mesh material={M.wood} position={[0, CRATE_S / 2, 0]}><boxGeometry args={[CRATE_S, CRATE_S, CRATE_S]} /></mesh>
          {[-1, 1].map((s) => <mesh key={s} material={M.wood} position={[0, CRATE_S / 2, s * (CRATE_S / 2 + 0.01)]}><boxGeometry args={[CRATE_S + 0.02, 0.05, 0.02]} /></mesh>)}
          {[-1, 1].map((s) => <mesh key={`v${s}`} material={M.wood} position={[s * (CRATE_S / 2 + 0.01), CRATE_S / 2, 0]}><boxGeometry args={[0.02, 0.05, CRATE_S + 0.02]} /></mesh>)}
          {[0, 1, 2].map((k) => <mesh key={`h${k}`} material={M.black} position={[CRATE_S / 2 + 0.012, 0.1 + 0.11 * k, -0.09 + 0.09 * k]}><boxGeometry args={[0.004, 0.035, 0.035]} /></mesh>)}
          <group position={[0, CRATE_S, -CRATE_S / 2]} rotation={[-2.0 * lid, 0, 0]}>
            <mesh material={M.wood} position={[0, 0.012, CRATE_S / 2]}><boxGeometry args={[CRATE_S + 0.03, 0.025, CRATE_S + 0.03]} /></mesh>
          </group>
        </group>}
        {/* the push board: a gold plank on a pole, swept by an unseen hand */}
        {bo > 0.01 && <group position={[boardX(t) - 0.03, CH + TT_H + 0.08, TT.z]}>
          <mesh material={M.gold}><boxGeometry args={[0.06, 0.2, 1.1]} /></mesh>
          <mesh position={[0.032, 0, 0]}><boxGeometry args={[0.004, 0.2, 1.1]} /><meshBasicMaterial color={HEAT.clone().multiplyScalar(1.4)} toneMapped={false} /></mesh>
          <mesh material={M.gold} position={[-0.3, 0.38, 0]} rotation={[0, 0, 0.9]}><cylinderGeometry args={[0.025, 0.025, 0.95, 12]} /></mesh>
        </group>}
        {/* the film camera on its tripod */}
        <group position={[CAMERA_AT.x, 0, CAMERA_AT.z]}>
          {[0, 1, 2].map((k) => { const a = k * 2.094 + 0.4, fx = Math.sin(a) * 0.32, fz = Math.cos(a) * 0.32;
            const d = new THREE.Vector3(-fx, 1.0, -fz), L = d.length();
            return <mesh key={k} material={M.gold} position={[fx / 2, 0.5, fz / 2]} quaternion={new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize())}><cylinderGeometry args={[0.014, 0.018, L, 10]} /></mesh>; })}
          <group position={[0, 1.12, 0]} rotation={[0, camYaw, 0]}><group rotation={[-camPitch, 0, 0]}>
            <mesh material={M.black}><boxGeometry args={[0.16, 0.2, 0.32]} /></mesh>
            <mesh material={M.black} position={[0, 0, 0.22]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.055, 0.065, 0.14, 24]} /></mesh>
            <mesh material={M.gold} position={[0, 0, 0.29]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.056, 0.008, 8, 32]} /></mesh>
            {[0.07, -0.11].map((z, k) => <group key={k} position={[0, 0.2, z]} rotation={[reel * (k ? 1 : 1.3), 0, 0]}>
              <mesh material={M.black} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.11, 0.11, 0.04, 32]} /></mesh>
              {[-1, 1].map((s) => <mesh key={s} material={M.gold} position={[0.021 * s, 0, 0]} rotation={[0, 0, Math.PI / 2]}><torusGeometry args={[0.075, 0.01, 8, 6]} /></mesh>)}
            </group>)}
            <mesh position={[0.06, 0.07, 0.14]}><sphereGeometry args={[0.014, 12, 10]} /><meshBasicMaterial color={new THREE.Color('#ff3a2a').multiplyScalar(1.5 * rec)} toneMapped={false} /></mesh>
          </group></group>
        </group>
      </group>}

      {!A && <group>
        {/* the tundra: a snowy island with moss, in the same dark water */}
        <mesh material={M.snow} position={[0, 0.0, 0]}><cylinderGeometry args={[ISLE_R, ISLE_R + 0.06, 0.12, 96]} /></mesh>
        <primitive object={moss} />
        {/* the water around the island: lit blue, a bright shoreline, ripples behind swimmers */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 0]}><ringGeometry args={[ISLE_R, ISLE_R + 2.2, 96, 1]} />
          <meshPhysicalMaterial color="#1f4f6e" emissive="#0d3550" emissiveIntensity={0.7} roughness={0.1} clearcoat={1} envMap={env} envMapIntensity={0.8} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 0]}><ringGeometry args={[ISLE_R + 0.04, ISLE_R + 0.09, 96]} /><meshBasicMaterial color={new THREE.Color('#8cc8ff').multiplyScalar(0.8)} toneMapped={false} /></mesh>
        {lemmingsAt(t).map((p, i) => { const r = Math.hypot(p.pos.x, p.pos.z); if (p.sc < 0.01 || r < ISLE_R + 0.05) return null;
          const w = 0.12 + 0.05 * Math.sin(t * 6 + i); return <mesh key={`w${i}`} rotation={[-Math.PI / 2, 0, 0]} position={[p.pos.x, 0.015, p.pos.z]}><ringGeometry args={[w, w + 0.018, 32]} /><meshBasicMaterial color="#cfe8ff" transparent opacity={0.8} toneMapped={false} /></mesh>; })}
        <points geometry={snowfall}><pointsMaterial map={dotTex} size={0.035} color="#ffffff" transparent opacity={0.7} depthWrite={false} /></points>
      </group>}

      {lem.map((l, i) => <primitive key={i} object={l.group} />)}
      {/* contact shadows */}
      {lemmingsAt(t).map((p, i) => p.sc > 0.01 && p.sink === 0 && <mesh key={`s${i}`} rotation={[-Math.PI / 2, 0, 0]} position={[p.pos.x, p.pos.y + 0.003 + (A ? 0 : 0), p.pos.z]} scale={p.sc}><planeGeometry args={[0.32, 0.4]} /><meshBasicMaterial map={shadowTex} transparent opacity={0.8} depthWrite={false} /></mesh>)}
    </>
  );
};
