import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, FOV, worldAt} from './cam';
import {poseAt, capGeo, poseSeg, SIT} from './dog';
import {T, ramp, CUTS} from './timeline';
import {dogAt, georgeAt, PLANTS, BURRS, N_BURR, HERO, burrAt, MICRO} from './world';
import {burrGeo, burrTips, hookGeo, loopGeo, soleGeo} from './geo';
import {stripAt, SB, BIG, N_SPINE, BURR_R, BURR_L, GRID, N_LOOPS_FUR, furLoopAt, XC, penAt} from './macro';

const canvasTex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};
const poolTex = canvasTex(256, 256, (x) => { const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.45, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); });
const shadowTex = canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(0,0,0,0.8)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
const HEAT = new THREE.Color('#ffb347');
const CREAM = new THREE.Color('#cdb894'), DARK = new THREE.Color('#1a1210');
const GOLD = new THREE.Color('#c98a2a'), COTTON = new THREE.Color('#9c9282');
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

type MatP = {env: THREE.Texture};
const Gloss: React.FC<MatP & {c: string | THREE.Color; r?: number; m?: number; e?: number; ec?: string}> = ({env, c, r = 0.3, m = 0, e = 0, ec = '#ffb347'}) =>
  <meshPhysicalMaterial color={c} roughness={r} metalness={m} clearcoat={1} clearcoatRoughness={0.12} envMap={env} envMapIntensity={0.9} emissive={ec} emissiveIntensity={e} />;

// a faceless figurine: coat, head, optional hat or helmet, legs that swing when walking
const Figure: React.FC<{pos: THREE.Vector3; rot: number; walk: number; t: number; coat: string; hat?: boolean; helmet?: boolean; env: THREE.Texture; skin?: string}> = ({pos, rot, walk, t, coat, hat, helmet, env, skin = '#d9c2a6'}) => {
  const sw = Math.sin(t * 9) * 0.32 * walk, bob = Math.abs(Math.cos(t * 9)) * 0.018 * walk;
  return (
    <group position={[pos.x, pos.y + bob, pos.z]} rotation={[0, rot, 0]}>
      {[-1, 1].map((s) => <mesh key={s} position={[0.07 * s, 0.42, 0]} rotation={[sw * s, 0, 0]}><capsuleGeometry args={[0.055, 0.72, 6, 14]} /><Gloss env={env} c={helmet ? coat : '#1c1714'} r={0.4} /></mesh>)}
      <mesh position={[0, 1.08, 0]}><capsuleGeometry args={[0.19, 0.62, 8, 24]} /><Gloss env={env} c={coat} /></mesh>
      <mesh position={[0, 0.9, 0]}><cylinderGeometry args={[0.2, 0.25, 0.5, 24]} /><Gloss env={env} c={coat} /></mesh>
      {[-1, 1].map((s) => <mesh key={'a' + s} position={[0.22 * s, 1.08, 0]} rotation={[-sw * s * 0.7, 0, 0.08 * s]}><capsuleGeometry args={[0.05, 0.5, 6, 12]} /><Gloss env={env} c={coat} /></mesh>)}
      {!helmet && <mesh position={[0, 1.62, 0]}><sphereGeometry args={[0.105, 24, 18]} /><Gloss env={env} c={skin} r={0.35} /></mesh>}
      {hat && <>
        <mesh position={[0, 1.7, 0]}><sphereGeometry args={[0.105, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2]} /><Gloss env={env} c="#2a2018" r={0.35} /></mesh>
        <mesh position={[0, 1.7, 0]}><cylinderGeometry args={[0.16, 0.16, 0.015, 32]} /><Gloss env={env} c="#2a2018" r={0.35} /></mesh>
      </>}
      {helmet && <>
        <mesh position={[0, 1.64, 0]}><sphereGeometry args={[0.17, 32, 24]} /><Gloss env={env} c={coat} r={0.25} /></mesh>
        <mesh position={[0, 1.64, 0.06]} scale={[1, 0.8, 0.75]}><sphereGeometry args={[0.15, 32, 24]} /><meshPhysicalMaterial color="#7a5214" metalness={1} roughness={0.08} envMap={env} envMapIntensity={1.4} /></mesh>
        <mesh position={[0, 1.38, 0]}><cylinderGeometry args={[0.15, 0.17, 0.06, 32]} /><Gloss env={env} c="#cfcac2" /></mesh>
        <mesh position={[0, 1.1, -0.24]}><boxGeometry args={[0.34, 0.45, 0.14]} /><Gloss env={env} c={coat} /></mesh>
      </>}
    </group>
  );
};

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const C = CUTS(), W = worldAt(t);

  // ---------- shared geometry
  const smallBurr = useMemo(() => burrGeo(0.028, 0.03, 34, 0.0028, 0), []);
  const bigBurr = useMemo(() => burrGeo(BURR_R, BURR_L, N_SPINE, 0.012, 1), []);
  const tips = useMemo(() => burrTips(BURR_R, BURR_L, N_SPINE), []);
  const goldMat = useMemo(() => new THREE.MeshPhysicalMaterial({color: GOLD, metalness: 0.55, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08, envMap: env, envMapIntensity: 1.2, emissive: HEAT, emissiveIntensity: 0.08}), [env]);
  const heroMat = useMemo(() => new THREE.MeshPhysicalMaterial({color: new THREE.Color('#8a5216'), metalness: 0.6, roughness: 0.2, clearcoat: 1, envMap: env, envMapIntensity: 1.2, emissive: HEAT, emissiveIntensity: 0.06}), [env]);
  const creamMat = useMemo(() => new THREE.MeshPhysicalMaterial({color: CREAM, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.15, envMap: env, envMapIntensity: 0.9}), [env]);

  // ---------- dog
  const dogParts = useMemo(() => SIT.map((s) => ({id: s.id, mesh: new THREE.Mesh(capGeo(s.r), new THREE.MeshPhysicalMaterial({
    color: s.kind === 'dark' ? DARK : new THREE.Color('#d2b98f'), roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.1, envMap: env, envMapIntensity: 1}))})), [env]);
  const dogGroup = useMemo(() => { const g = new THREE.Group(); dogParts.forEach((p) => g.add(p.mesh)); return g; }, [dogParts]);
  const burrMesh = useMemo(() => { const m = new THREE.InstancedMesh(smallBurr, goldMat, N_BURR); m.frustumCulled = false; return m; }, [smallBurr, goldMat]);

  // ---------- macro: strip hooks (three wear levels), loops, fur loops
  const NH = GRID.cols * GRID.rows;
  const hookLv = useMemo(() => [0, 0.55, 1.15].map((dr) => { const m = new THREE.InstancedMesh(hookGeo(0.13, 0.011, 0.03, dr, 28, 8), goldMat.clone(), NH); m.frustumCulled = false; return m; }), [goldMat, NH]);
  const loopMesh = useMemo(() => { const m = new THREE.InstancedMesh(loopGeo(0.045, 0.008), creamMat, NH); m.frustumCulled = false; return m; }, [creamMat, NH]);
  const furMesh = useMemo(() => { const m = new THREE.InstancedMesh(new THREE.TorusGeometry(0.12, 0.016, 8, 40), creamMat, N_LOOPS_FUR); m.frustumCulled = false; return m; }, [creamMat]);
  const sole = useMemo(() => soleGeo(), []);

  // ---------- camera + grade
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.02; pc.far = 80; pc.updateProjectionMatrix();
  const bg = new THREE.Color(W === 'B' ? '#0a0604' : '#0c0806');
  scene.background = bg; scene.fog = new THREE.Fog(bg, W === 'A' ? 8 : 4, W === 'A' ? 26 : 12);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 0.78;

  // ---------- world A state
  const d = dogAt(t), g = georgeAt(t);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1);
  if (W === 'A') {
    const pose = poseAt(d.stand, d.walk, d.ph, d.wag);
    dogGroup.position.copy(d.pos); dogGroup.rotation.set(0, d.rot, 0);
    pose.forEach((s, i) => poseSeg(dogParts[i].mesh, s.a, s.b, s.r));
    for (let i = 0; i < N_BURR; i++) {
      const p = burrAt(i, t); q.setFromEuler(new THREE.Euler(t * 0.3 + i, i * 1.7, 0));
      const hs = i === HERO ? (t >= C.c4 ? 1.8 : 1.25) : 1; m4.compose(p, q, new THREE.Vector3(hs, hs, hs)); burrMesh.setMatrixAt(i, m4);
      burrMesh.setColorAt(i, i === HERO && t > T.george - 0.2 ? new THREE.Color(2.2, 1.6, 0.8) : new THREE.Color(1, 1, 1));
    }
    burrMesh.instanceMatrix.needsUpdate = true; if (burrMesh.instanceColor) burrMesh.instanceColor.needsUpdate = true;
  }
  const heroGlow = W === 'A' ? (t < C.c4 ? ramp(t, T.george - 0.2, T.george + 0.4) : 1) : 0;
  const heroP = W === 'A' ? burrAt(HERO, t) : V(0, -50, 0);

  // ---------- world B state
  const st = stripAt(t);
  const burrRot = t * 0.18;
  const burrQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.3, burrRot, 0));
  if (W === 'B') {
    // strip hooks: fly from the burr's tips to their slots, then hang from the hook strip
    hookLv.forEach((m, lv) => {
      const mat = m.material as THREE.MeshPhysicalMaterial;
      mat.color.copy(GOLD).lerp(COTTON, st.cotton); mat.roughness = 0.22 + 0.6 * st.cotton; mat.metalness = 0.55 * (1 - st.cotton); mat.clearcoat = 1 - st.cotton;
      mat.emissiveIntensity = (0.08 + st.flash * 0.9) * (1 - st.cotton); m.visible = lv === st.wear;
    });
    const m = hookLv[st.wear];
    for (let i = 0; i < NH; i++) {
      const c = i % GRID.cols, r = (i / GRID.cols) | 0;
      const slot = V(SB.x + (c - (GRID.cols - 1) / 2) * GRID.dx + (r % 2) * GRID.dx * 0.5, st.hookY, SB.z + (r - (GRID.rows - 1) / 2) * GRID.dz);
      const down = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI, (random(`hr${i}`) - 0.5) * 0.8, 0));
      let p = slot, qq = down, s = 1;
      const fly = st.fly(i);
      if (fly < 1) {
        const tip = tips[(i * 7) % N_SPINE].clone().applyQuaternion(burrQ).add(BIG);
        p = tip.clone().lerp(slot, fly).add(V(0, Math.sin(fly * Math.PI) * 0.25, 0)); qq = new THREE.Quaternion().slerpQuaternions(new THREE.Quaternion(), down, fly); s = fly <= 0 ? 0 : 1;
      }
      m4.compose(p, qq, new THREE.Vector3(s, s, s)); m.setMatrixAt(i, m4);
    }
    m.instanceMatrix.needsUpdate = true;
    for (let i = 0; i < NH; i++) {
      const c = i % GRID.cols, r = (i / GRID.cols) | 0;
      const p = V(SB.x + (c - (GRID.cols - 1) / 2) * GRID.dx + 0.03, st.loopY, SB.z + (r - (GRID.rows - 1) / 2) * GRID.dz + 0.02);
      q.setFromEuler(new THREE.Euler(0, (random(`lr${i}`) - 0.5) * 1.2 + Math.PI / 2, 0));
      const s = st.loopsIn; m4.compose(p, q, new THREE.Vector3(s, s, s)); loopMesh.setMatrixAt(i, m4);
    }
    loopMesh.instanceMatrix.needsUpdate = true;
    for (let i = 0; i < N_LOOPS_FUR; i++) {
      const f = furLoopAt(i, t, tips, burrQ);
      m4.compose(f.pos, f.q, new THREE.Vector3(f.s, f.s, f.s)); furMesh.setMatrixAt(i, m4);
    }
    furMesh.instanceMatrix.needsUpdate = true;
  }

  // ---------- world C state
  const strap = ramp(t, T.now + 0.15, T.now + 0.75);          // sneaker strap swings shut
  const cuff = ramp(t, T.jackets + 0.05, T.jackets + 0.55);    // jacket cuff tab closes
  const pen = penAt(t);

  return (
    <>
      <hemisphereLight args={['#6a5a52', '#0a0605', 0.55]} />
      <directionalLight position={[3, 3.5, 2.5]} intensity={2.1} color="#ffc27a" />
      <directionalLight position={[-3, 2.4, -1.5]} intensity={1.8} color="#ffb25a" />
      <directionalLight position={[-1, 1.5, 4]} intensity={0.6} color="#ffe0bc" />

      {W === 'A' && <group>
        {/* stage */}
        <mesh rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[4.2, 96]} /><meshPhysicalMaterial color="#1c130d" roughness={0.22} clearcoat={1} clearcoatRoughness={0.08} envMap={env} envMapIntensity={0.3} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]}><ringGeometry args={[4.18, 4.24, 128]} /><meshBasicMaterial color={new THREE.Color('#ffb347').multiplyScalar(0.7)} toneMapped={false} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, 0]}><circleGeometry args={[60, 32]} /><meshStandardMaterial color="#070403" /></mesh>
        {/* the path: a pale gravel ribbon */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-0.4, 0.003, 0.25]}><planeGeometry args={[6.5, 0.6]} /><meshPhysicalMaterial color="#3a2a1e" roughness={0.6} clearcoat={0.4} envMap={env} envMapIntensity={0.3} /></mesh>
        {/* mountains: glossy dark peaks with cream snow caps */}
        {[[-5.5, -9, 4.2, 2.6], [-1.5, -11, 5.6, 3.2], [3.2, -9.5, 4.6, 2.8], [7, -12, 5.2, 3.0], [-9, -12, 4.8, 3.0], [0.8, -7.5, 2.8, 1.9]].map(([x, z, h, r], i) => (
          <group key={i} position={[x, 0, z]}>
            <mesh position={[0, h / 2, 0]}><coneGeometry args={[r, h, 7]} /><Gloss env={env} c="#2a1d15" r={0.35} /></mesh>
            <mesh position={[0, h * 0.82, 0]}><coneGeometry args={[r * 0.36 + 0.02, h * 0.36, 7]} /><Gloss env={env} c="#e9dcc4" r={0.25} /></mesh>
          </group>))}
        {/* burr plants */}
        {PLANTS.map((p, i) => <group key={i} position={[p.x, 0, p.z]}>
          <mesh position={[0, p.h / 2, 0]}><cylinderGeometry args={[0.012, 0.018, p.h, 8]} /><Gloss env={env} c="#4a5a2a" r={0.4} /></mesh>
          {[0, 1, 2].map((k) => <mesh key={k} position={[Math.cos(k * 2.1) * 0.12, 0.08, Math.sin(k * 2.1) * 0.12]} rotation={[0, -k * 2.1, 0.5]} scale={[0.16, 0.025, 0.09]}>
            <sphereGeometry args={[1, 16, 10]} /><Gloss env={env} c="#3b4a22" r={0.35} /></mesh>)}
        </group>)}
        <primitive object={burrMesh} />
        {heroGlow > 0.01 && <mesh position={heroP} scale={0.5 * heroGlow}><planeGeometry args={[1, 1]} /><meshBasicMaterial map={poolTex} color={HEAT.clone().multiplyScalar(0.9)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></mesh>}
        {/* microscope (brass) */}
        {t < C.c4 && <group position={[MICRO.x, 0, MICRO.z]} rotation={[0, -0.5, 0]}>
          <mesh position={[0, 0.03, 0]}><boxGeometry args={[0.34, 0.06, 0.42]} /><Gloss env={env} c="#2a1a10" /></mesh>
          <mesh position={[0, 0.3, -0.13]}><cylinderGeometry args={[0.04, 0.05, 0.5, 20]} /><meshPhysicalMaterial color="#c08a4a" metalness={0.95} roughness={0.22} envMap={env} /></mesh>
          <mesh position={[0, 0.52, 0.0]}><boxGeometry args={[0.26, 0.025, 0.26]} /><meshPhysicalMaterial color="#1e140d" metalness={0.4} roughness={0.25} clearcoat={1} envMap={env} /></mesh>
          <mesh position={[0, 0.72, -0.08]} rotation={[0.35, 0, 0]}><cylinderGeometry args={[0.055, 0.05, 0.42, 24]} /><meshPhysicalMaterial color="#c08a4a" metalness={0.95} roughness={0.2} envMap={env} /></mesh>
          <mesh position={[0, 0.58, 0.0]}><cylinderGeometry args={[0.03, 0.035, 0.08, 20]} /><meshPhysicalMaterial color="#d9a35a" metalness={1} roughness={0.15} envMap={env} /></mesh>
          <mesh position={[0, 0.94, -0.16]} rotation={[0.35, 0, 0]}><cylinderGeometry args={[0.035, 0.04, 0.1, 20]} /><meshPhysicalMaterial color="#1e140d" metalness={0.4} roughness={0.25} envMap={env} /></mesh>
          <mesh position={[0, 0.55, -0.13]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.12, 0.018, 10, 32, Math.PI]} /><meshPhysicalMaterial color="#c08a4a" metalness={0.95} roughness={0.22} envMap={env} /></mesh>
          <mesh position={[0, 1.0, -0.19]} rotation={[0.35, 0, 0]}><cylinderGeometry args={[0.045, 0.045, 0.02, 24]} /><meshPhysicalMaterial color="#9fd0ff" metalness={0.2} roughness={0.05} transmission={0.5} envMap={env} /></mesh>
          <mesh position={[0, 0.63, 0.02]}><cylinderGeometry args={[0.022, 0.03, 0.09, 20]} /><meshPhysicalMaterial color="#e0b060" metalness={1} roughness={0.12} envMap={env} /></mesh>
          <mesh position={[0, 0.2, 0.02]} rotation={[-0.6, 0, 0]}><circleGeometry args={[0.07, 32]} /><meshPhysicalMaterial color="#ffffff" metalness={1} roughness={0.05} envMap={env} /></mesh>
          <pointLight position={[0, 0.5, 0.0]} intensity={1.2 * heroGlow} distance={0.8} color="#ffd08a" />
        </group>}
        {/* the dog and George */}
        <primitive object={dogGroup} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[d.pos.x, 0.004, d.pos.z]}><planeGeometry args={[0.7, 0.7]} /><meshBasicMaterial map={shadowTex} transparent depthWrite={false} /></mesh>
        <Figure pos={g.pos} rot={g.rot} walk={g.walk} t={t} coat="#3a2c22" hat env={env} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[g.pos.x, 0.004, g.pos.z]}><planeGeometry args={[0.8, 0.8]} /><meshBasicMaterial map={shadowTex} transparent depthWrite={false} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[d.pos.x, 0.006, d.pos.z]} scale={2.4}><planeGeometry args={[1, 1]} /><meshBasicMaterial map={poolTex} color={HEAT.clone().multiplyScalar(0.28)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></mesh>
      </group>}

      {W === 'B' && <group>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[SB.x, -0.35, SB.z]}><circleGeometry args={[6, 64]} /><meshPhysicalMaterial color="#120b07" roughness={0.25} clearcoat={1} envMap={env} envMapIntensity={0.25} /></mesh>
        {/* soft fibres far behind: the world of fur at this scale */}
        {Array.from({length: 26}, (_, i) => <mesh key={i} position={[SB.x - 3 + 6 * random(`fx${i}`), 1.2 + 1.5 * random(`fy${i}`), SB.z - 2.5 - 2 * random(`fz${i}`)]} rotation={[0, 0, (random(`fa${i}`) - 0.5) * 2]}>
          <torusGeometry args={[0.3 + 0.3 * random(`fr${i}`), 0.02, 6, 32, Math.PI * 1.4]} /><meshStandardMaterial color="#3a2a1c" roughness={0.6} /></mesh>)}
        {st.burrOn && <mesh geometry={bigBurr} material={heroMat} position={BIG} quaternion={burrQ} />}
        <primitive object={hookLv[0]} /><primitive object={hookLv[1]} /><primitive object={hookLv[2]} />
        <primitive object={loopMesh} />
        <primitive object={furMesh} />
        {/* the two tapes */}
        {st.hookBase > 0.01 && <mesh position={[SB.x, st.hookY + 0.02, SB.z]} scale={[st.hookBase, 1, 1]}><boxGeometry args={[GRID.cols * GRID.dx + 0.12, 0.04, GRID.rows * GRID.dz + 0.1]} />
          <meshPhysicalMaterial color={new THREE.Color('#3a2412').lerp(new THREE.Color('#6b6253'), st.cotton)} roughness={0.35 + 0.5 * st.cotton} clearcoat={1 - st.cotton} envMap={env} envMapIntensity={0.6} /></mesh>}
        {st.loopsIn > 0.01 && <mesh position={[SB.x, st.loopY - 0.02, SB.z]} scale={[st.loopsIn, 1, 1]}><boxGeometry args={[GRID.cols * GRID.dx + 0.12, 0.04, GRID.rows * GRID.dz + 0.1]} />
          <meshPhysicalMaterial color="#9c8a6a" roughness={0.45} clearcoat={0.6} envMap={env} envMapIntensity={0.6} /></mesh>}
        <pointLight position={[SB.x, 0.9, SB.z + 0.8]} intensity={1.5 + 4 * st.flash} distance={3} color="#ffc27a" />
      </group>}

      {W === 'C' && <group>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[XC, 0, 0]}><circleGeometry args={[4.5, 96]} /><meshPhysicalMaterial color="#1c130d" roughness={0.22} clearcoat={1} envMap={env} envMapIntensity={0.3} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[XC, -0.05, 0]}><circleGeometry args={[60, 32]} /><meshStandardMaterial color="#070403" /></mesh>
        {/* sneaker (2x scale): sole, upper, strap that swings shut onto a gold patch */}
        <group position={[XC - 0.75, 0, 0.1]} rotation={[0, 1.35, 0]} scale={2.2}>
          <mesh geometry={sole}><Gloss env={env} c="#2a1f18" r={0.3} /></mesh>
          <mesh position={[0, 0.12, -0.01]} scale={[0.06, 0.07, 0.15]}><sphereGeometry args={[1, 32, 20]} /><Gloss env={env} c="#b9ab94" r={0.3} /></mesh>
          <mesh position={[0, 0.16, -0.09]} scale={[0.055, 0.065, 0.06]}><sphereGeometry args={[1, 32, 20]} /><Gloss env={env} c="#b9ab94" r={0.3} /></mesh>
          <mesh position={[0, 0.2, -0.1]} rotation={[Math.PI / 2 - 0.25, 0, 0]}><torusGeometry args={[0.042, 0.012, 10, 28]} /><Gloss env={env} c="#2a1f18" r={0.3} /></mesh>
          <mesh position={[0, 0.2, -0.1]} rotation={[-Math.PI / 2 - 0.25, 0, 0]}><circleGeometry args={[0.04, 24]} /><meshStandardMaterial color="#0b0705" /></mesh>
          <mesh position={[0, 0.085, 0.12]} scale={[0.058, 0.045, 0.055]}><sphereGeometry args={[1, 24, 16]} /><Gloss env={env} c="#2a1f18" r={0.3} /></mesh>
          <mesh position={[0.0, 0.17, 0.01]}><boxGeometry args={[0.1, 0.008, 0.12]} /><primitive object={goldMat} attach="material" /></mesh>
          {[-0.03, 0.05].map((z) => <group key={z} position={[-0.062, 0.12, z]} rotation={[0, 0, -(1 - strap) * 1.9]}>
            <mesh position={[0.06, 0.06, 0]} rotation={[0, 0, -0.35]}><boxGeometry args={[0.16, 0.016, 0.055]} /><Gloss env={env} c="#e8a93a" r={0.25} m={0.4} e={0.15 + 0.8 * (strap > 0.98 ? Math.max(0, 1 - (t - T.now - 0.75) * 3) : 0)} /></mesh>
          </group>)}
        </group>
        {/* jacket on a stand: torso, sleeves, a cuff tab that closes */}
        <group position={[XC + 0.25, 0, -0.55]}>
          <mesh position={[0, 0.6, 0]}><cylinderGeometry args={[0.015, 0.015, 1.2, 8]} /><Gloss env={env} c="#5a4636" /></mesh>
          <mesh position={[0, 1.25, 0]}><capsuleGeometry args={[0.2, 0.42, 8, 24]} /><Gloss env={env} c="#3c2a20" r={0.35} /></mesh>
          {[-1, 1].map((s) => <mesh key={s} position={[0.26 * s, 1.15, 0.02]} rotation={[0, 0, 0.18 * s]}><capsuleGeometry args={[0.06, 0.46, 6, 14]} /><Gloss env={env} c="#3c2a20" r={0.35} /></mesh>)}
          <mesh position={[0, 1.25, 0.2]}><boxGeometry args={[0.02, 0.62, 0.01]} /><primitive object={goldMat} attach="material" /></mesh>
          <mesh position={[0, 1.55, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.13, 0.04, 10, 32]} /><Gloss env={env} c="#3c2a20" r={0.35} /></mesh>
          <mesh position={[0.3, 0.9, 0.06]}><boxGeometry args={[0.13, 0.03, 0.02]} /><primitive object={goldMat} attach="material" /></mesh>
          <group position={[0.24, 0.9, 0.075]} rotation={[0, -(1 - cuff) * 1.6, 0]}>
            <mesh position={[0.08, 0, 0]}><boxGeometry args={[0.17, 0.06, 0.014]} /><Gloss env={env} c="#e8a93a" r={0.25} m={0.4} e={0.2} /></mesh>
          </group>
        </group>
        {/* astronaut figurine with a gold patch; a pen drifts in and sticks */}
        <Figure pos={V(XC + 1.15, 0, 0.05)} rot={-0.45} walk={0} t={t} coat="#c9c4bb" helmet env={env} />
        <mesh position={[XC + 1.15 - 0.08, 1.12, 0.05 + 0.2]} rotation={[0, -0.45, 0]}><boxGeometry args={[0.13, 0.08, 0.015]} /><primitive object={goldMat} attach="material" /></mesh>
        <group position={pen.pos} rotation={[0, 0, pen.rot]}>
          <mesh><cylinderGeometry args={[0.012, 0.012, 0.2, 12]} /><Gloss env={env} c="#2b4f7a" r={0.25} /></mesh>
          <mesh position={[0, 0.11, 0]}><coneGeometry args={[0.012, 0.03, 12]} /><meshPhysicalMaterial color="#c0c0c0" metalness={1} roughness={0.2} envMap={env} /></mesh>
        </group>
      </group>}
    </>
  );
};
