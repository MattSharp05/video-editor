import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, fovAt} from './cam';
import {makeOstrich} from './ostrich';
import {T, ramp} from './timeline';
import {birdAt, groundK, groundH, see, EGGS, eggIn, eggPos, eggRoll, TURN_EGG, shadowAt, PEBBLES, distAt, speedAt, HOME, NEST_R} from './world';

const canvasTex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};
const dotTex = canvasTex(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
const poolTex = canvasTex(256, 256, (x) => { const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.45, 'rgba(255,255,255,0.55)'); g.addColorStop(0.8, 'rgba(255,255,255,0.12)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); });
const shadowTex = canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, 'rgba(0,0,0,0.85)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });
// sand: speckled grain so the mound and bowl read as sand, not plastic
const sandTex = canvasTex(512, 512, (x) => { x.fillStyle = '#b98a52'; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 26000; i++) { const v = random(`sg${i}`); x.fillStyle = v < 0.5 ? 'rgba(90,60,30,0.35)' : v < 0.85 ? 'rgba(240,205,150,0.35)' : 'rgba(60,38,20,0.5)';
    x.fillRect(random(`sx${i}`) * 512, random(`sy${i}`) * 512, 1 + 2 * random(`sz${i}`), 1 + 2 * random(`sw${i}`)); } });
sandTex.wrapS = sandTex.wrapT = THREE.RepeatWrapping; sandTex.repeat.set(3, 3);
const HEAT = new THREE.Color('#ffb347');

// a lathe of the ground profile around the nest (mound -> flat -> bowl)
const PROFILE_N = 64, R_MAX = 2.2;
const latheGeo = (k: number) => {
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i <= PROFILE_N; i++) { const r = (i / PROFILE_N) * R_MAX; pts.push(new THREE.Vector2(Math.max(0.0001, r), groundH(r, k) - (i === PROFILE_N ? 0.01 : 0))); }
  return new THREE.LatheGeometry(pts, 96);
};

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const bird = useMemo(() => makeOstrich(env), [env]);
  const sandMat = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#d9a866', map: sandTex, roughness: 0.82, clearcoat: 0.25, clearcoatRoughness: 0.5, envMap: env, envMapIntensity: 0.5, side: THREE.DoubleSide, transparent: true}), [env]);
  const sand = useMemo(() => new THREE.Mesh(new THREE.BufferGeometry(), sandMat), [sandMat]);
  const eggMat = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#cdb995', roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.08, envMap: env, envMapIntensity: 0.55, emissive: HEAT, emissiveIntensity: 0}), [env]);
  const eggGeo = useMemo(() => { const g = new THREE.SphereGeometry(1, 32, 24); g.scale(0.09, 0.09, 0.11); return g; }, []);

  const pebbles = useMemo(() => { const m = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshPhysicalMaterial({color: '#4a3424', roughness: 0.35, clearcoat: 1, envMap: env, envMapIntensity: 0.9}), PEBBLES.length);
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    PEBBLES.forEach((p, i) => { q.setFromEuler(new THREE.Euler(random(`pq${i}`) * 3, random(`pr${i}`) * 3, 0)); m4.compose(new THREE.Vector3(p.x, p.s * 0.4, p.z), q, new THREE.Vector3(p.s, p.s * 0.6, p.s * 1.2)); m.setMatrixAt(i, m4); });
    return m; }, [env]);
  // amber dashes on the ground along the run line (speed read)
  const dashes = useMemo(() => { const N = 160; const m = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 0.035), new THREE.MeshBasicMaterial({color: new THREE.Color('#ffb347').multiplyScalar(0.55), toneMapped: false, transparent: true, opacity: 0.8}), N);
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0));
    for (let i = 0; i < N; i++) { const z = HOME.z + (random(`dz${i}`) - 0.5) * 7; if (Math.abs(z - HOME.z) < 0.5) { m.setMatrixAt(i, new THREE.Matrix4().makeScale(0, 0, 0)); continue; } const x = 5 + random(`dx${i}`) * 160;
      m4.compose(new THREE.Vector3(x, 0.004, z), q, new THREE.Vector3(0.6 + random(`dl${i}`) * 1.6, 1, 1)); m.setMatrixAt(i, m4); }
    return m; }, []);
  // particles: sand spray (dig) and dust (run)
  const N_SPRAY = 500, N_DUST = 700, N_DRIFT = 500;
  const drift = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N_DRIFT * 3), 3)); return g; }, []);
  const spray = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N_SPRAY * 3), 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(N_SPRAY * 3), 3)); return g; }, []);
  const dust = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N_DUST * 3), 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(N_DUST * 3), 3)); return g; }, []);

  // camera
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = fovAt(t); pc.near = 0.02; pc.far = 200; pc.updateProjectionMatrix();
  const bg = new THREE.Color('#0d0806');
  scene.background = bg; scene.fog = new THREE.Fog(bg, t >= T.runs ? 14 : 9, t >= T.runs ? 46 : 26);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;

  // bird
  const b = birdAt(t);
  bird.update(b, t);
  // ground
  const k = groundK(t);
  sand.geometry.dispose(); sand.geometry = latheGeo(k);
  const s = see(t);
  sandMat.opacity = 1 - 0.72 * s; sandMat.depthWrite = s < 0.05;
  // eggs
  const eggs = EGGS.map((e, i) => { const a = eggIn(t, i); if (a <= 0.001) return null; const p = eggPos(i);
    const roll = i === TURN_EGG ? eggRoll(t) : 0; const glint = i === TURN_EGG ? Math.sin(Math.min(1, Math.max(0, (t - T.turns) / 0.9)) * Math.PI) : 0;
    return {p: p.clone().add(new THREE.Vector3(0, -0.15 * (1 - a), 0)), yaw: e.yaw, roll, sc: 0.6 + 0.4 * a, glint, key: i}; });
  // spray: from the scraping foot, thrown back
  const SPP = spray.attributes.position as THREE.BufferAttribute, SPC = spray.attributes.color as THREE.BufferAttribute;
  for (let j = 0; j < N_SPRAY; j++) {
    const te = T.dig + (j / N_SPRAY) * (T.eggs - T.dig + 0.2), age = t - te, life = 0.9;
    if (b.dig < 0.01 && age < 0 || age < 0 || age > life || te > T.eggs) { SPC.setXYZ(j, 0, 0, 0); SPP.setXYZ(j, 0, -5, 0); continue; }
    const a = (random(`sa${j}`) - 0.5) * 1.4, v = 1.4 + 1.6 * random(`sv${j}`), up = 1.8 + 1.8 * random(`su${j}`);
    const x = 0.2 + Math.sin(a) * v * age, z = HOME.z - 0.1 - Math.cos(a) * v * age, y = 0.05 + up * age - 4.9 * age * age;
    const f = (1 - age / life) * (y > 0 ? 1 : 0); SPP.setXYZ(j, x, Math.max(0, y), z); SPC.setXYZ(j, 0.95 * f, 0.68 * f, 0.38 * f);
  }
  SPP.needsUpdate = true; SPC.needsUpdate = true;
  // dust: kicked up behind the running feet, hangs and fades
  const DP = dust.attributes.position as THREE.BufferAttribute, DC = dust.attributes.color as THREE.BufferAttribute;
  for (let j = 0; j < N_DUST; j++) {
    const te = T.runs + (j / N_DUST) * (T.voEnd + 1.2 - T.runs), age = t - te, life = 1.6;
    if (age < 0 || age > life) { DC.setXYZ(j, 0, 0, 0); DP.setXYZ(j, 0, -5, 0); continue; }
    const x0 = HOME.x + distAt(te) - 0.3, sp = speedAt(te) / 19.4;
    const x = x0 - 0.6 * age * random(`dv${j}`) + (random(`dx${j}`) - 0.5) * 0.4, y = 0.05 + (0.3 + 0.7 * random(`du${j}`)) * Math.sqrt(age) * 0.7, z = HOME.z + (random(`dz${j}`) - 0.5) * (0.4 + 1.0 * age);
    const f = sp * (1 - age / life) * 0.55; DP.setXYZ(j, x, y, z); DC.setXYZ(j, 0.9 * f, 0.62 * f, 0.34 * f);
  }
  DP.needsUpdate = true; DC.needsUpdate = true;

  // blowing sand across the ground in the far shot
  const DRP = drift.attributes.position as THREE.BufferAttribute;
  for (let j = 0; j < N_DRIFT; j++) { const x = -5 + ((random(`fx${j}`) * 10 + t * (1.2 + 1.4 * random(`fv${j}`))) % 10);
    DRP.setXYZ(j, x, 0.02 + 0.25 * random(`fy${j}`) ** 2 + 0.04 * Math.sin(t * 3 + j), -3 + 8 * random(`fz${j}`)); }
  DRP.needsUpdate = true;
  const driftO = t >= T.far && t < T.runs ? 1 : 0;
  const sh = shadowAt(t);
  const nestGlow = ramp(t, T.nest - 0.1, T.nest + 0.4) * (1 - ramp(t, T.dig, T.dig + 1.0)) * (1 - ramp(t, T.far - 0.1, T.far));
  const eggGlow = ramp(t, T.eggs, T.eggs + 1.2) * (1 - ramp(t, T.runs, T.runs + 1.5));
  const runGlow = ramp(t, T.runs, T.runs + 0.6);

  return (
    <>
      <hemisphereLight args={['#6a5a52', '#0a0605', 0.55]} />
      <directionalLight position={[3, 4, 3]} intensity={2.8} color="#ffc47a" />
      <directionalLight position={[-3.5, 2.6, -2]} intensity={2.2} color="#ffb25a" />
      <directionalLight position={[0.5, 1.4, 5]} intensity={0.6} color="#ffe2bd" />
      <pointLight position={[0.3, 1.4, 0.6]} intensity={0.18 * eggGlow + 0.15 * nestGlow} distance={2.6} decay={1.6} color="#ffb04a" />
      {t >= T.runs && <pointLight position={[HOME.x + distAt(t) + 0.5, 2.2, HOME.z + 1.2]} intensity={6 * runGlow} distance={6} decay={1.4} color="#ffc070" />}

      {/* stage floor */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.002, 0]}><ringGeometry args={[R_MAX - 0.02, 4.2, 128, 1]} />
        <meshPhysicalMaterial color="#1e140d" roughness={0.22} clearcoat={1} clearcoatRoughness={0.08} envMap={env} envMapIntensity={0.3} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.006, 0]}><ringGeometry args={[4.18, 4.24, 128]} /><meshBasicMaterial color={new THREE.Color('#ffb347').multiplyScalar(0.7)} toneMapped={false} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]}><ringGeometry args={[4.2, 220, 128, 1]} /><meshStandardMaterial color="#120b07" roughness={0.6} /></mesh>
      <primitive object={pebbles} />
      <primitive object={dashes} />

      {/* the sand: mound -> flat -> nest bowl */}
      <primitive object={sand} />
      {/* the glow that marks the nest */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 0]} scale={NEST_R * 3.2}>
        <planeGeometry args={[1, 1]} /><meshBasicMaterial map={poolTex} color={HEAT.clone().multiplyScalar(0.3 * nestGlow)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></mesh>
      {nestGlow > 0.01 && <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.2, 0]}><ringGeometry args={[NEST_R + 0.12, NEST_R + 0.16, 96]} />
        <meshBasicMaterial color={HEAT.clone().multiplyScalar(1.3 * nestGlow)} transparent opacity={nestGlow} toneMapped={false} /></mesh>}

      {eggs.map((e) => e && <mesh key={e.key} geometry={eggGeo} material={e.glint > 0.01 ? (() => { const m = eggMat.clone(); m.emissiveIntensity = 0.45 * e.glint; return m; })() : eggMat}
        position={e.p} rotation={new THREE.Euler(e.roll, e.yaw, 0, 'YXZ')} scale={e.sc} />)}

      <primitive object={bird.group} />
      {/* contact shadow under the bird */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[b.pos.x, 0.012 + (t < T.dig ? 0 : 0), b.pos.z]}><planeGeometry args={[1.5, 1.5]} /><meshBasicMaterial map={shadowTex} transparent depthWrite={false} /></mesh>
      {/* a predator's shadow sweeping over */}
      {sh.o > 0 && <mesh rotation={[-Math.PI / 2, 0, 0.5]} position={[-6 + 12 * sh.u, 0.03, -0.4 + 2.5 * sh.u]}><planeGeometry args={[7, 3.6]} /><meshBasicMaterial map={shadowTex} transparent opacity={Math.sin(sh.u * Math.PI)} depthWrite={false} /></mesh>}

      <points geometry={spray}><pointsMaterial map={dotTex} size={0.07} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>
      {driftO > 0 && <points geometry={drift}><pointsMaterial map={dotTex} size={0.05} color={new THREE.Color('#ffb860').multiplyScalar(0.55)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>}
      <points geometry={dust}><pointsMaterial map={dotTex} size={0.35} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>
    </>
  );
};
