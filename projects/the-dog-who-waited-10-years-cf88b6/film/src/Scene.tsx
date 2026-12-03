import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, FOV} from './cam';
import {poseAt, capGeo, poseSeg, SIT} from './dog';
import {T, ramp} from './timeline';
import {light, dogAt, uenoAt, personAt, N_PEOPLE, PEOPLE, PRINTS, WALK_PRINTS, daysAt, N_DAYS, SPOT, GATE, PLINTH_H, plinthAt, bronzeAt, clockAt, FACE_GATE} from './world';

const canvasTex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};
const dotTex = canvasTex(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
const poolTex = canvasTex(256, 256, (x) => { const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.45, 'rgba(255,255,255,0.55)'); g.addColorStop(0.8, 'rgba(255,255,255,0.12)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); });
const shadowTex = canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(0,0,0,0.8)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
const pawTex = canvasTex(128, 128, (x) => { x.fillStyle = '#fff';
  x.beginPath(); x.ellipse(64, 84, 26, 22, 0, 0, Math.PI * 2); x.fill();
  [[34, 48], [54, 34], [76, 34], [96, 48]].forEach(([a, b]) => { x.beginPath(); x.ellipse(a, b, 11, 14, 0, 0, Math.PI * 2); x.fill(); }); });
const signTex = canvasTex(1024, 160, (x) => { x.fillStyle = '#1b120c'; x.fillRect(0, 0, 1024, 160);
  x.fillStyle = '#ffcf7a'; x.font = '700 92px "Hanken Grotesk", sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('SHIBUYA STATION', 512, 84); });
const clockTex = canvasTex(256, 256, (x) => { x.fillStyle = '#f3e6cc'; x.beginPath(); x.arc(128, 128, 120, 0, Math.PI * 2); x.fill();
  x.strokeStyle = '#2a1a10'; x.lineWidth = 8; x.stroke(); x.fillStyle = '#2a1a10';
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; x.fillRect(128 + Math.sin(a) * 96 - 5, 128 - Math.cos(a) * 96 - 5, 10, 10); } });
const HEAT = new THREE.Color('#ffb347');
const CREAM = new THREE.Color('#efe0c6'), BRONZE = new THREE.Color('#8a5a2e'), DARK = new THREE.Color('#1a1210');

// a faceless figurine: coat, head, optional bowler hat, legs that swing when walking
const Figure: React.FC<{pos: THREE.Vector3; rot: number; o: number; walk: number; t: number; coat: string; hat?: boolean; env: THREE.Texture; gold?: number; scale?: number}> = ({pos, rot, o, walk, t, coat, hat, env, gold = 0, scale = 1}) => {
  if (o <= 0.01) return null;
  const sw = Math.sin(t * 9 + pos.x * 3) * 0.32 * walk;
  const bob = Math.abs(Math.cos(t * 9 + pos.x * 3)) * 0.018 * walk;
  const mat = (c: string, r = 0.3) => <meshPhysicalMaterial color={c} roughness={r} clearcoat={1} clearcoatRoughness={0.15} envMap={env} envMapIntensity={0.9}
    emissive={HEAT} emissiveIntensity={0.18 * gold} transparent={o < 0.99} opacity={o} />;
  return (
    <group position={[pos.x, pos.y + bob, pos.z]} rotation={[0, rot, 0]} scale={scale}>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[0.07 * s, 0.42, 0]} rotation={[sw * s, 0, 0]}>
          <capsuleGeometry args={[0.055, 0.72, 6, 14]} /><group position={[0, 0, 0]} />{mat('#1c1714', 0.4)}
        </mesh>))}
      <mesh position={[0, 1.08, 0]}><capsuleGeometry args={[0.19, 0.62, 8, 24]} />{mat(coat)}</mesh>
      <mesh position={[0, 0.9, 0]}><cylinderGeometry args={[0.2, 0.25, 0.5, 24]} />{mat(coat)}</mesh>
      {[-1, 1].map((s) => (
        <mesh key={'a' + s} position={[0.22 * s, 1.08, 0]} rotation={[-sw * s * 0.7, 0, 0.08 * s]}><capsuleGeometry args={[0.05, 0.5, 6, 12]} />{mat(coat)}</mesh>))}
      <mesh position={[0, 1.62, 0]}><sphereGeometry args={[0.105, 24, 18]} />{mat('#d9c2a6', 0.35)}</mesh>
      {hat && <>
        <mesh position={[0, 1.7, 0]}><sphereGeometry args={[0.105, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2]} />{mat('#14100d', 0.35)}</mesh>
        <mesh position={[0, 1.7, 0]}><cylinderGeometry args={[0.17, 0.17, 0.015, 32]} />{mat('#14100d', 0.35)}</mesh>
      </>}
    </group>
  );
};

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const L = light(t);

  // dog parts: own material each so the bronze front can climb part by part
  const dogParts = useMemo(() => SIT.map((s) => ({id: s.id, dark: s.kind === 'dark', mesh: new THREE.Mesh(capGeo(s.r), new THREE.MeshPhysicalMaterial({
    color: s.kind === 'dark' ? DARK : CREAM, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.1, envMap: env, envMapIntensity: 1}))})), [env]);
  const dogGroup = useMemo(() => { const g = new THREE.Group(); dogParts.forEach((p) => g.add(p.mesh)); return g; }, [dogParts]);

  // paw prints: walk-in trail + one per day around the spot
  const N_PR = WALK_PRINTS.length + N_DAYS;
  const prints = useMemo(() => { const m = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.09, 0.09), new THREE.MeshBasicMaterial({map: pawTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false}), N_PR);
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    [...WALK_PRINTS, ...PRINTS].forEach((p, i) => { e.set(-Math.PI / 2, 0, -p.rot + Math.PI, 'YXZ'); q.setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0)).premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), p.rot));
      m4.compose(new THREE.Vector3(p.x, 0.004 + (i % 7) * 0.0003, p.z), q, new THREE.Vector3(1, 1, 1)); m.setMatrixAt(i, m4); m.setColorAt(i, new THREE.Color(0, 0, 0)); });
    return m; }, [N_PR]);

  // weather
  const N_RAIN = 900, N_SNOW = 900, N_SHIM = 300;
  const rain = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N_RAIN * 6), 3)); return g; }, []);
  const snow = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N_SNOW * 3), 3)); return g; }, []);
  const shim = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N_SHIM * 3), 3)); return g; }, []);
  // city behind: dark blocks with windows that light up "today"
  const city = useMemo(() => { const B: {x: number; z: number; w: number; h: number; d: number}[] = [];
    for (let i = 0; i < 46; i++) { const x = -9 + 18 * random(`cx${i}`), z = -5 - 7 * random(`cz${i}`); B.push({x, z, w: 0.6 + random(`cw${i}`) * 1.4, h: 1.5 + random(`ch${i}`) * 5, d: 0.8 + random(`cd${i}`)}); }
    return B; }, []);
  const winPts = useMemo(() => { const P: number[] = []; city.forEach((b, i) => { for (let k = 0; k < 14; k++) { if (random(`w${i}_${k}`) < 0.45) continue;
    P.push(b.x + (random(`wx${i}_${k}`) - 0.5) * b.w * 0.8, 0.3 + random(`wy${i}_${k}`) * (b.h - 0.4), b.z + b.d / 2 + 0.01); } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return g; }, [city]);

  // camera
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.02; pc.far = 80; pc.updateProjectionMatrix();
  const bg = new THREE.Color('#0d0806').lerp(new THREE.Color('#16110c'), L.morning).lerp(new THREE.Color('#05080e'), L.cold * (1 - L.summer)).lerp(new THREE.Color('#140a05'), L.summer);
  scene.background = bg; scene.fog = new THREE.Fog(bg, 7, 22);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0 + 0.25 * L.morning - 0.1 * L.dim;
  const key = new THREE.Color('#ffb25a').lerp(new THREE.Color('#ffe7c2'), L.morning).lerp(new THREE.Color('#7fa6e0'), L.cold * (1 - L.summer)).lerp(new THREE.Color('#ff8a3a'), L.summer);
  const keyI = (2.6 + 1.2 * L.morning) * (1 - 0.45 * L.dim) * (1 - 0.25 * L.cold);

  // dog
  const d = dogAt(t);
  const pose = poseAt(d.stand, d.walk, d.ph, d.wag);
  const bz = bronzeAt(t), lift = plinthAt(t) * PLINTH_H;
  dogGroup.position.copy(d.pos); dogGroup.rotation.set(0, d.rot, 0);
  pose.forEach((s, i) => {
    const p = dogParts[i];
    let a = s.a.clone(), b = s.b.clone();
    if (/head|muzzle|nose|eye|ear/.test(s.id) && d.look) { // the head turns to look (around the neck top)
      const piv = new THREE.Vector3(0, 0.6, 0.2); const r = new THREE.Matrix4().makeRotationY(d.look);
      a = a.sub(piv).applyMatrix4(r).add(piv); b = b.sub(piv).applyMatrix4(r).add(piv);
    }
    poseSeg(p.mesh, a, b, s.r);
    const m = p.mesh.material as THREE.MeshPhysicalMaterial;
    const y = (a.y + b.y) / 2, k = Math.min(1, Math.max(0, (bz - y + 0.04) / 0.1));
    const edge = Math.max(0, 1 - Math.abs(bz - y) / 0.1) * (bz > 0.01 && bz < 0.94 ? 1 : 0);
    if (!p.dark) { m.color.copy(CREAM).lerp(BRONZE, k); m.metalness = 0.95 * k; m.roughness = 0.28 + 0.04 * k; }
    m.emissive.copy(HEAT).multiplyScalar(edge * 1.6 + 0.04 * L.pool);
  });

  // prints
  const days = daysAt(t);
  const walkU = ramp(t, -0.4, T.ten + 0.2);
  const printsFade = 1 - ramp(t, T.people + 0.2, T.today + 0.6) * 0.7;
  const pc2 = new THREE.Color();
  WALK_PRINTS.forEach((p, i) => { const on = p.u <= walkU ? 1 : 0; pc2.copy(HEAT).multiplyScalar(on * (0.9 - 0.6 * ramp(t, T.name, T.morning)) * printsFade); prints.setColorAt(i, pc2); });
  for (let i = 0; i < N_DAYS; i++) { const on = i < days ? 1 : 0; const fresh = on ? Math.max(0, 1 - (days - i) / 80) : 0;
    pc2.copy(HEAT).multiplyScalar(on * (0.22 + 0.9 * fresh) * printsFade); prints.setColorAt(WALK_PRINTS.length + i, pc2); }
  prints.instanceColor!.needsUpdate = true;

  // weather particles
  const RP = rain.attributes.position as THREE.BufferAttribute;
  for (let j = 0; j < N_RAIN; j++) { const x = (random(`rx${j}`) - 0.5) * 6 + SPOT.x, z = (random(`rz${j}`) - 0.5) * 5 + SPOT.z;
    const y = 3.2 - ((random(`ry${j}`) * 3.4 + t * 5.5) % 3.4); RP.setXYZ(j * 2, x, y, z); RP.setXYZ(j * 2 + 1, x - 0.01, y - 0.14, z); }
  RP.needsUpdate = true;
  const SP = snow.attributes.position as THREE.BufferAttribute;
  for (let j = 0; j < N_SNOW; j++) { const y = 3.2 - ((random(`sy${j}`) * 3.4 + t * 0.55) % 3.4);
    SP.setXYZ(j, (random(`sx${j}`) - 0.5) * 6 + SPOT.x + 0.15 * Math.sin(t * 1.3 + j), y, (random(`sz${j}`) - 0.5) * 5 + SPOT.z); }
  SP.needsUpdate = true;
  const HP = shim.attributes.position as THREE.BufferAttribute;
  for (let j = 0; j < N_SHIM; j++) { const y = ((random(`hy${j}`) * 1.6 + t * 0.7) % 1.6);
    HP.setXYZ(j, (random(`hx${j}`) - 0.5) * 4 + SPOT.x + 0.05 * Math.sin(t * 3 + j), y, (random(`hz${j}`) - 0.5) * 3 + SPOT.z); }
  HP.needsUpdate = true;

  // train on the viaduct behind the station: morning (in, out as a streak), today/end (light wash)
  const trainX = (() => {
    if (t > T.train - 1.0 && t < T.evening) { const a = ramp(t, T.train - 1.0, T.train + 0.1), b = Math.pow(Math.max(0, (t - T.train - 0.35) / 0.6), 2);
      return -7 + 7 * a + 14 * b; }
    if (t > T.still - 0.6) return -7 + (t - T.still + 0.6) * 4.2;
    return 99;
  })();
  const streak = t > T.train + 0.35 && t < T.evening ? ramp(t, T.train + 0.35, T.train + 0.6) * (1 - ramp(t, T.train + 0.8, T.train + 1.1)) : 0;

  const h = clockAt(t);
  const ueno = uenoAt(t);
  const poolC = HEAT.clone().multiplyScalar(L.pool * (0.75 - 0.3 * L.cold));
  const statueSpot = SPOT.clone();
  const trails = ramp(t, T.today, T.today + 0.6) * (1 - ramp(t, T.still - 0.3, T.still + 0.4));
  const towerX = -0.75;

  return (
    <>
      <hemisphereLight args={[new THREE.Color('#6a5a52').lerp(new THREE.Color('#40506a'), L.cold), '#0a0605', 0.5 + 0.3 * L.morning]} />
      <directionalLight position={[3, 3.5, 2.5]} intensity={keyI} color={key} />
      <directionalLight position={[-3, 2.4, -1]} intensity={1.6 * (1 - 0.4 * L.dim)} color={key} />
      <directionalLight position={[-1, 1.5, 4]} intensity={0.5} color="#ffd6a8" />
      <pointLight position={[SPOT.x, 1.4 + lift, SPOT.z + 0.3]} intensity={L.pool * 2.2} distance={3} decay={1.6} color="#ffb04a" />
      {trainX < 50 && <pointLight position={[trainX, 1.9, -1.9]} intensity={t > T.still - 0.6 ? 6 : 3} distance={5} decay={1.4} color="#ffd08a" />}

      {/* stage floor (a plaza) */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]}><circleGeometry args={[4.2, 96]} />
        <meshPhysicalMaterial color={new THREE.Color('#1c130d').lerp(new THREE.Color('#16202c'), L.cold * 0.7)} roughness={0.2} clearcoat={1} clearcoatRoughness={0.08 + 0.4 * L.snow} envMap={env} envMapIntensity={0.3} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]}><ringGeometry args={[4.18, 4.24, 128]} /><meshBasicMaterial color={new THREE.Color('#ffb347').multiplyScalar(0.7)} toneMapped={false} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, 0]}><circleGeometry args={[60, 32]} /><meshStandardMaterial color="#070403" /></mesh>

      {/* the amber pool he waits in */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[statueSpot.x, 0.006, statueSpot.z]} scale={L.poolR * 2}>
        <planeGeometry args={[1, 1]} /><meshBasicMaterial map={poolTex} color={poolC} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></mesh>

      {/* station: facade, arches lit inside, sign, clock tower */}
      <group position={[GATE.x, 0, GATE.z]}>
        <mesh position={[0, 0.8, -0.2]}><boxGeometry args={[2.6, 1.6, 0.4]} /><meshPhysicalMaterial color="#3a271b" roughness={0.45} clearcoat={0.6} envMap={env} envMapIntensity={0.5} /></mesh>
        {[-0.85, 0, 0.85].map((x) => (
          <group key={x} position={[x, 0, 0.005]}>
            <mesh position={[0, 0.5, 0]}><planeGeometry args={[0.58, 1.0]} /><meshBasicMaterial color={new THREE.Color('#ffb860').multiplyScalar((x === 0 ? 1.0 : 0.6) * (1 - 0.5 * L.cold) * (1 - 0.4 * L.dim))} toneMapped={false} /></mesh>
            <mesh position={[0, 1.0, 0]}><circleGeometry args={[0.29, 32, 0, Math.PI]} /><meshBasicMaterial color={new THREE.Color('#ffb860').multiplyScalar((x === 0 ? 1.0 : 0.6) * (1 - 0.5 * L.cold) * (1 - 0.4 * L.dim))} toneMapped={false} /></mesh>
            <mesh position={[0, 0.66, 0.02]}><torusGeometry args={[0.31, 0.025, 8, 32, Math.PI]} /><meshPhysicalMaterial color="#c08a4a" metalness={0.9} roughness={0.25} envMap={env} /></mesh>
          </group>))}
        <mesh position={[0, 1.42, 0.01]}><planeGeometry args={[1.9, 0.3]} /><meshBasicMaterial map={signTex} color={new THREE.Color(1, 1, 1).multiplyScalar(0.9 - 0.3 * L.cold)} toneMapped={false} /></mesh>
        <mesh position={[0, 1.62, -0.15]}><boxGeometry args={[2.75, 0.06, 0.55]} /><meshPhysicalMaterial color="#20150e" roughness={0.3} clearcoat={1} envMap={env} envMapIntensity={0.6} /></mesh>
        {/* clock tower */}
        <group position={[towerX, 0, 0.06]}>
          <mesh position={[0, 2.05, -0.25]}><boxGeometry args={[0.55, 0.9, 0.42]} /><meshPhysicalMaterial color="#3a271b" roughness={0.45} clearcoat={0.6} envMap={env} envMapIntensity={0.5} /></mesh>
          <mesh position={[0, 2.12, -0.035]}><circleGeometry args={[0.2, 48]} /><meshBasicMaterial map={clockTex} color={new THREE.Color(1, 1, 1).multiplyScalar(0.85 - 0.35 * L.cold)} toneMapped={false} /></mesh>
          <mesh position={[0, 2.12, -0.03]} rotation={[0, 0, -(h / 12) * Math.PI * 2]}><boxGeometry args={[0.018, 0.2, 0.005]} /><meshBasicMaterial color="#1a0f08" /></mesh>
          <mesh position={[0, 2.12, -0.028]} rotation={[0, 0, -h * Math.PI * 2]}><boxGeometry args={[0.012, 0.3, 0.005]} /><meshBasicMaterial color="#1a0f08" /></mesh>
          <mesh position={[0, 2.12, -0.04]}><torusGeometry args={[0.205, 0.018, 8, 48]} /><meshPhysicalMaterial color="#c08a4a" metalness={0.9} roughness={0.25} envMap={env} /></mesh>
        </group>
        {/* viaduct + train */}
        <mesh position={[0, 1.78, -0.9]}><boxGeometry args={[16, 0.1, 0.5]} /><meshStandardMaterial color="#1e140d" roughness={0.6} /></mesh>
        {trainX < 50 && <group position={[trainX, 1.98, -0.9]}>
          <mesh><boxGeometry args={[3.2, 0.32, 0.34]} /><meshPhysicalMaterial color="#5a6a50" roughness={0.3} clearcoat={1} envMap={env} envMapIntensity={0.8} /></mesh>
          {Array.from({length: 9}, (_, i) => <mesh key={i} position={[-1.4 + i * 0.35, 0.04, 0.172]}><planeGeometry args={[0.24, 0.12]} /><meshBasicMaterial color={new THREE.Color('#ffd38a').multiplyScalar(1.6)} toneMapped={false} /></mesh>)}
        </group>}
        {streak > 0.01 && <mesh position={[3.5, 1.98, -0.7]}><planeGeometry args={[9, 0.08]} /><meshBasicMaterial color={new THREE.Color('#ffd38a').multiplyScalar(2 * streak)} transparent opacity={streak} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></mesh>}
      </group>

      {/* city behind */}
      {city.map((b, i) => <mesh key={i} position={[b.x, b.h / 2, b.z]}><boxGeometry args={[b.w, b.h, b.d]} /><meshStandardMaterial color="#120c09" roughness={0.8} /></mesh>)}
      <points geometry={winPts}><pointsMaterial map={dotTex} size={0.16} color={new THREE.Color('#ffb860').multiplyScalar(0.35 + 0.9 * L.city + 0.25 * L.morning - 0.2 * L.cold)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>

      {/* the dog, on his plinth once he is bronze */}
      <primitive object={dogGroup} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[d.pos.x, 0.003 + lift, d.pos.z]}><planeGeometry args={[0.6, 0.6]} /><meshBasicMaterial map={shadowTex} transparent depthWrite={false} /></mesh>
      {lift > 0.001 && <mesh position={[SPOT.x, lift / 2, SPOT.z]} rotation={[0, FACE_GATE, 0]}>
        <boxGeometry args={[0.46, lift, 0.66]} /><meshPhysicalMaterial color="#4a4038" roughness={0.35} clearcoat={0.8} envMap={env} envMapIntensity={0.7} /></mesh>}

      {/* Ueno */}
      <Figure pos={ueno.pos} rot={ueno.rot} o={ueno.o} walk={ueno.walk} t={t} coat="#2c2521" hat env={env} gold={1} />
      {/* commuters */}
      {PEOPLE.map((q, i) => { const s = personAt(i, t); if (!s) return null;
        const c = new THREE.Color('#2a2622').lerp(new THREE.Color('#57504a'), q.tone).getStyle();
        return <Figure key={i} pos={s.pos} rot={s.rot} o={s.o} walk={s.walk} t={t + i} coat={c} hat={q.hat} env={env} />; })}

      {/* gold trails converging on the statue (today) */}
      {trails > 0.01 && PEOPLE.map((q, i) => { const r0 = 4.2, a = q.ring; const len = r0 - 0.5;
        return <mesh key={'tr' + i} position={[SPOT.x + Math.sin(a) * (0.5 + len / 2), 0.008, SPOT.z + Math.cos(a) * (0.5 + len / 2)]} rotation={[-Math.PI / 2, 0, a]}>
          <planeGeometry args={[0.025, len]} /><meshBasicMaterial color={HEAT.clone().multiplyScalar(0.9 * trails)} transparent opacity={trails} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></mesh>; })}

      <primitive object={prints} />
      {L.rain > 0.01 && <lineSegments geometry={rain}><lineBasicMaterial color={new THREE.Color('#bcd6ff').multiplyScalar(0.9 * L.rain)} transparent opacity={0.7 * L.rain} blending={THREE.AdditiveBlending} depthWrite={false} /></lineSegments>}
      {L.snow > 0.01 && <points geometry={snow}><pointsMaterial map={dotTex} size={0.05} color={new THREE.Color('#eef4ff').multiplyScalar(L.snow)} transparent depthWrite={false} blending={THREE.AdditiveBlending} /></points>}
      {L.summer > 0.01 && <points geometry={shim}><pointsMaterial map={dotTex} size={0.12} color={new THREE.Color('#ff9a40').multiplyScalar(0.45 * L.summer)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>}
    </>
  );
};
