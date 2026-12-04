import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {random} from 'remotion';
import {camAt, fovAt} from './cam';
import {makeBat} from './bat';
import {T, ramp} from './timeline';
import {BAR_Y, ROWS, COLONY, colonyEye, FIG, fruitAt, MX, mothAt, microAt, PULSES, MOUTH, lunge, DX, duskAt, headPoint, EYE_L, NOSE_L} from './world';

const canvasTex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};
const dotTex = canvasTex(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
const skyTex = canvasTex(16, 512, (x) => { const g = x.createLinearGradient(0, 0, 0, 512);
  g.addColorStop(0, '#120a10'); g.addColorStop(0.35, '#3a1a1c'); g.addColorStop(0.6, '#a2441c'); g.addColorStop(0.72, '#f08a2a'); g.addColorStop(0.78, '#ffd27a'); g.addColorStop(0.82, '#c0601c'); g.addColorStop(1, '#2a140c');
  x.fillStyle = g; x.fillRect(0, 0, 16, 512); });
const sunTex = canvasTex(256, 256, (x) => { const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, 'rgba(255,240,200,1)'); g.addColorStop(0.12, 'rgba(255,210,120,0.9)'); g.addColorStop(0.4, 'rgba(255,140,40,0.25)'); g.addColorStop(1, 'rgba(255,120,30,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); });
// a hill ridge: alpha silhouette with a noisy top edge
const hillTex = (seed: number) => canvasTex(1024, 256, (x) => {
  x.fillStyle = '#fff'; x.beginPath(); x.moveTo(0, 256);
  for (let i = 0; i <= 64; i++) { const u = i / 64; const h = 120 + 60 * Math.sin(u * 6.3 + seed) + 35 * Math.sin(u * 17 + seed * 2) + 14 * (random(`h${seed}-${i}`) - 0.5); x.lineTo(u * 1024, 256 - h); }
  x.lineTo(1024, 256); x.closePath(); x.fill(); });
const HILLS = [0, 1, 2].map((i) => hillTex(i * 1.7 + 0.3));
const ringGeo = new THREE.RingGeometry(0.94, 1, 48, 1, -0.9, 1.8); // an arc facing +x
const AMBER = new THREE.Color('#ffb347'), ICE = new THREE.Color('#9fd4ff');

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const fruit = useMemo(() => makeBat(env, 'fruit'), [env]);
  const micro = useMemo(() => makeBat(env, 'micro'), [env]);
  const dusk = useMemo(() => makeBat(env, 'micro'), [env]);
  const gold = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#d9a24a', metalness: 1, roughness: 0.22, envMap: env, envMapIntensity: 1.3}), [env]);

  // colony: one merged wrapped-bat shape, instanced; two eye glints per bat
  const colony = useMemo(() => {
    const parts: THREE.BufferGeometry[] = [];
    const b = new THREE.SphereGeometry(1, 16, 12); b.scale(0.13, 0.32, 0.12); b.translate(0, 0.02, 0); parts.push(b);
    const h = new THREE.SphereGeometry(1, 14, 10); h.scale(0.1, 0.09, 0.09); h.translate(0, -0.33, 0.02); parts.push(h);
    [-1, 1].forEach((s) => { const e = new THREE.ConeGeometry(0.035, 0.1, 8); e.rotateZ(Math.PI + 0.4 * s); e.translate(0.06 * s, -0.42, 0); parts.push(e); });
    const ft = new THREE.CylinderGeometry(0.015, 0.015, 0.16, 6); ft.translate(0, 0.38, 0); parts.push(ft);
    const geo = mergeGeometries(parts.map((p) => p.toNonIndexed()));
    const mat = new THREE.MeshPhysicalMaterial({color: '#2a1b12', roughness: 0.36, clearcoat: 1, clearcoatRoughness: 0.15, envMap: env, envMapIntensity: 1.0, sheen: 1, sheenColor: new THREE.Color('#a06a34')});
    const m = new THREE.InstancedMesh(geo, mat, COLONY.length);
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
    COLONY.forEach((c, i) => { q.setFromEuler(new THREE.Euler(0, c.yaw, 0.05 * Math.sin(i))); m4.compose(c.p.clone().add(new THREE.Vector3(0, 0.47 * c.s - 0.47 * c.s, 0)), q, new THREE.Vector3(c.s, c.s, c.s)); m.setMatrixAt(i, m4); });
    return m;
  }, [env]);
  const glints = useMemo(() => new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshBasicMaterial({color: AMBER.clone().multiplyScalar(1.6), toneMapped: false}), COLONY.length * 2), []);
  const bars = useMemo(() => ROWS.map((r) => ({p: new THREE.Vector3(0, r.y, r.z), L: 2 * r.half + 0.6})), []);

  // motes for the void and the dusk air
  const N_M = 400;
  const motes = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(N_M * 3), 3)); return g; }, []);
  const scent = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(120 * 3), 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(120 * 3), 3)); return g; }, []);

  // camera
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = fovAt(t); pc.near = 0.02; pc.far = 300; pc.updateProjectionMatrix();
  const inCave = t < T.small || t >= T.end, inVoid = t >= T.small && t < T.but, inDusk = t >= T.but && t < T.end;
  const bg = new THREE.Color(inDusk ? '#1a0d0a' : '#0b0706');
  scene.background = bg;
  scene.fog = inDusk ? new THREE.Fog(new THREE.Color('#3a1c12'), 8, 70) : new THREE.Fog(bg, 4, inVoid ? 14 : 22);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;

  // bats
  const fp = fruitAt(t); fruit.update(fp); fruit.group.visible = inCave;
  const mp = microAt(t); micro.update(mp); micro.group.visible = inVoid;
  const dp = duskAt(t); dusk.update(dp); dusk.group.visible = inDusk;

  // colony eyes
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion();
  COLONY.forEach((c, i) => {
    const e = inCave ? (t >= T.end ? 1 : colonyEye(t, c.d)) : 0;
    const pop = e > 0 && e < 1 ? 1 + 0.6 * Math.sin(e * Math.PI) : 1;
    [-1, 1].forEach((s, j) => {
      const r = 0.03 * c.s * e * pop;
      const off = new THREE.Vector3(0.045 * s * c.s, -0.31 * c.s, 0.085 * c.s).applyAxisAngle(new THREE.Vector3(0, 1, 0), c.yaw - Math.PI);
      m4.compose(c.p.clone().add(off), q, new THREE.Vector3(r, r, r)); glints.setMatrixAt(i * 2 + j, m4);
    });
  });
  glints.instanceMatrix.needsUpdate = true;
  const allEyes = inCave ? (t >= T.end ? 1 : ramp(t, T.canSee - 0.2, T.canSee + 0.6)) : 0;

  // fig: glows from "They find"; drops into view on its stem
  const figIn = ramp(t, T.find - 0.1, T.find + 0.5), figGlow = 0.35 + 0.65 * ramp(t, T.sight - 0.1, T.sight + 0.3);
  const figP = FIG.clone().add(new THREE.Vector3(0, 0.5 * (1 - figIn), 0));
  // sight line: from the bat's eye to the fig, drawn on "sight"
  const sightK = ramp(t, T.sight - 0.05, T.sight + 0.35) * (1 - ramp(t, T.smell + 0.3, T.smell + 0.6));
  const eyeW = headPoint(fp, EYE_L);
  // scent: wisps from the fig drifting to the nose, on "smell"
  const SP = scent.attributes.position as THREE.BufferAttribute, SC = scent.attributes.color as THREE.BufferAttribute;
  const noseW = headPoint(fp, NOSE_L);
  for (let j = 0; j < 120; j++) {
    const te = T.smell - 0.4 + (j / 120) * 1.0, age = t - te, life = 0.9;
    if (age < 0 || age > life || t > T.smell + 1.0) { SC.setXYZ(j, 0, 0, 0); SP.setXYZ(j, 0, -9, 0); continue; }
    const u = age / life, w = Math.sin(u * 9 + j) * 0.05 * Math.sin(u * Math.PI);
    const p = figP.clone().lerp(noseW, u * 0.92); p.y += w + 0.06 * Math.sin(u * Math.PI); p.z += 0.04 * Math.cos(u * 7 + j);
    const f = Math.sin(u * Math.PI) * 0.9; SP.setXYZ(j, p.x, p.y, p.z); SC.setXYZ(j, 0.75 * f, 0.95 * f, 0.55 * f);
  }
  SP.needsUpdate = true; SC.needsUpdate = true;

  // motes: drift past (void: against the flight; dusk: dust in the low sun)
  const MP = motes.attributes.position as THREE.BufferAttribute;
  for (let j = 0; j < N_M; j++) {
    if (inVoid) { const x = MX.x - 3 + ((random(`mx${j}`) * 8 - t * (0.9 + 0.8 * random(`mv${j}`))) % 8 + 8) % 8;
      MP.setXYZ(j, x, MX.y - 1.5 + 3 * random(`my${j}`), MX.z - 2 + 3.5 * random(`mz${j}`)); }
    else if (inDusk) { const c = duskAt(t).pos; MP.setXYZ(j, DX.x - 4 + 8 * random(`dx${j}`), 0.5 + 4 * random(`dy${j}`) + 0.1 * Math.sin(t + j), c.z - 6 + ((random(`dz${j}`) * 14 + t * 0.6) % 14)); }
    else MP.setXYZ(j, 0, -50, 0);
  }
  MP.needsUpdate = true;

  // sound rings: out from the mouth (amber) and back from the moth (ice)
  const moth = mothAt(t), L = lunge(t);
  const mouthW = mp.pos.clone().add(MOUTH);
  const rings: {p: THREE.Vector3; r: number; o: number; c: THREE.Color; flip: boolean}[] = [];
  if (inVoid) PULSES.forEach((p0, i) => {
    const a = t - p0; if (a > 0 && a < 0.9) rings.push({p: mouthW, r: 0.08 + 1.6 * a, o: (1 - a / 0.9) * 0.9, c: AMBER, flip: false});
    const b = t - (T.echo - 0.05 + i * 0.28); if (b > 0 && b < 0.8 && L < 0.5) rings.push({p: moth, r: 0.06 + 1.7 * b, o: (1 - b / 0.8) * 0.9, c: ICE, flip: true});
  });
  const hit = inVoid ? Math.max(0, ...PULSES.map((p0) => { const a = t - p0 - 1.3 / 1.6; return a > 0 && a < 0.25 ? 1 - a / 0.25 : 0; })) : 0;
  const mothGone = L > 0.85;
  const flapM = Math.sin(t * 2 * Math.PI * 9) * 0.9;

  // dusk set
  const duskK = inDusk ? 1 : 0;
  const duskLine = inDusk ? ramp(t, T.eyes - 0.1, T.eyes + 0.6) : 0;

  return (
    <>
      <hemisphereLight args={['#6a5a52', '#0a0605', inDusk ? 0.35 : 0.5]} />
      <directionalLight position={inDusk ? [DX.x - 2, 6, -40] : [3, 4, 3]} intensity={inDusk ? 3.2 : 2.6} color={inDusk ? '#ff9a40' : '#ffc47a'} />
      <directionalLight position={inDusk ? [DX.x + 4, 3, 10] : [-3.5, 2.6, -2]} intensity={inDusk ? 0.6 : 2.0} color="#ffb25a" />
      <directionalLight position={[0.5, 1.4, 5]} intensity={0.55} color="#ffe2bd" />
      {inCave && <pointLight position={[0.4, 1.0, 0.9]} intensity={0.35} distance={2.2} decay={1.6} color="#ffd29a" />}
      {inCave && figIn > 0.01 && <pointLight position={figP.toArray()} intensity={1.6 * figGlow * figIn} distance={1.8} decay={1.5} color="#ffb04a" />}
      {inVoid && <pointLight position={[MX.x + 0.8, MX.y + 1.5, 1.5]} intensity={3} distance={6} decay={1.2} color="#ffc070" />}

      {/* cave: floor, gold bars, colony */}
      {inCave && <>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -6]}><planeGeometry args={[60, 40]} />
          <meshPhysicalMaterial color="#140d09" roughness={0.25} clearcoat={1} clearcoatRoughness={0.1} envMap={env} envMapIntensity={0.25} /></mesh>
        {bars.map((b, i) => <mesh key={i} position={b.p} rotation={[0, 0, Math.PI / 2]} material={gold}><cylinderGeometry args={[0.028, 0.028, b.L, 16]} /></mesh>)}
        <primitive object={colony} />
        <primitive object={glints} />
        {/* the fig on its stem */}
        {figIn > 0.01 && <group position={figP}>
          <mesh scale={[0.11, 0.13, 0.11]}><sphereGeometry args={[1, 32, 24]} />
            <meshPhysicalMaterial color="#7a2a3a" roughness={0.3} clearcoat={1} clearcoatRoughness={0.1} envMap={env} envMapIntensity={1} emissive={new THREE.Color('#ff8a3a')} emissiveIntensity={0.35 * figGlow} /></mesh>
          <mesh position={[0, 0.5, 0]} material={gold}><cylinderGeometry args={[0.008, 0.008, 0.8, 8]} /></mesh>
          <mesh scale={0.7} position={[0, 0, 0]}><planeGeometry args={[1, 1]} /><meshBasicMaterial map={dotTex} color={AMBER.clone().multiplyScalar(0.35 * figGlow)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></mesh>
        </group>}
        {sightK > 0.01 && (() => { const d = figP.clone().sub(eyeW), Ln = d.length() * sightK, mid = eyeW.clone().add(d.clone().normalize().multiplyScalar(Ln / 2));
          const qq = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
          return <mesh position={mid} quaternion={qq}><cylinderGeometry args={[0.006, 0.006, Ln, 8]} /><meshBasicMaterial color={AMBER.clone().multiplyScalar(1.5)} toneMapped={false} transparent opacity={0.9} /></mesh>; })()}
        <points geometry={scent}><pointsMaterial map={dotTex} size={0.05} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>
      </>}
      <primitive object={fruit.group} />

      {/* void: the small bat, the moth, the rings */}
      <primitive object={micro.group} />
      {inVoid && !mothGone && <group position={moth}>
        {[-1, 1].map((s) => <group key={s} rotation={[s * 0.5 * flapM, 0, 0]}><mesh position={[0, 0, 0.1 * s]} rotation={[-Math.PI / 2, 0, 0]} scale={[0.75, 1, 1]}><circleGeometry args={[0.12, 20]} />
          <meshPhysicalMaterial color={new THREE.Color('#e8d2a0')} side={THREE.DoubleSide} roughness={0.5} emissive={ICE} emissiveIntensity={1.2 * hit} /></mesh></group>)}
        <mesh scale={[0.09, 0.03, 0.03]}><sphereGeometry args={[1, 12, 8]} /><meshStandardMaterial color="#6a5030" /></mesh>
        <mesh scale={0.5}><planeGeometry args={[1, 1]} /><meshBasicMaterial map={dotTex} color={ICE.clone().multiplyScalar(0.25 + 0.6 * hit)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></mesh>
      </group>}
      {rings.map((r, i) => <mesh key={i} geometry={ringGeo} position={r.p} rotation={[0, r.flip ? 0 : 0, r.flip ? Math.PI : 0]} scale={[r.r, r.r, 1]}
        quaternion={undefined}><meshBasicMaterial color={r.c.clone().multiplyScalar(1.4)} transparent opacity={r.o} side={THREE.DoubleSide} toneMapped={false} depthWrite={false} /></mesh>)}

      {/* dusk: sky, sun, hills, ground */}
      {duskK > 0 && <>
        <mesh position={[DX.x - 40, 14, -110]}><planeGeometry args={[300, 60]} /><meshBasicMaterial map={skyTex} toneMapped={false} fog={false} /></mesh>
        <mesh position={[DX.x - 88, 7, -108]}><planeGeometry args={[56, 56]} /><meshBasicMaterial map={sunTex} transparent toneMapped={false} fog={false} depthWrite={false} blending={THREE.AdditiveBlending} /></mesh>
        {HILLS.map((h, i) => <mesh key={i} position={[DX.x - 40 + (i - 1) * 6, [6, 3.5, 1.6][i], [-95, -70, -45][i]]}><planeGeometry args={[[280, 220, 180][i], [26, 15, 8][i]]} />
          <meshBasicMaterial map={h} alphaTest={0.5} color={['#5a2a1a', '#33180f', '#1a0d08'][i]} fog={false} /></mesh>)}
        <group position={[DX.x - 48, -1.5, -60]} scale={0.85}>
          <mesh position={[0, 4, 0]}><cylinderGeometry args={[0.3, 0.55, 8, 8]} /><meshBasicMaterial color="#0e0705" fog={false} /></mesh>
          {[0, 1, 2, 3, 4].map((i) => <mesh key={i} position={[Math.sin(i * 2.3) * 2.4, 8.6 + (i % 3) * 1.2, 0]} scale={[2.8 - (i % 2) * 0.7, 1.9, 0.6]}><sphereGeometry args={[1, 12, 8]} /><meshBasicMaterial color="#0e0705" fog={false} /></mesh>)}
        </group>
        {duskLine > 0.01 && (() => { const a = headPoint(dp, new THREE.Vector3(0, 0.04, 0.17)), b = new THREE.Vector3(DX.x - 48, 6.0, -59); const d = b.clone().sub(a), Ln = d.length() * duskLine;
          const mid = a.clone().add(d.clone().normalize().multiplyScalar(Ln / 2)), qq = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
          return <mesh position={mid} quaternion={qq}><cylinderGeometry args={[0.02, 0.02, Ln, 8]} /><meshBasicMaterial color={AMBER.clone().multiplyScalar(1.6)} toneMapped={false} transparent opacity={0.85} fog={false} /></mesh>; })()}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[DX.x, 0, -40]}><planeGeometry args={[200, 120]} /><meshStandardMaterial color="#120906" roughness={0.9} /></mesh>
      </>}
      <primitive object={dusk.group} />

      {(inVoid || inDusk) && <points geometry={motes}><pointsMaterial map={dotTex} size={inDusk ? 0.06 : 0.035} color={AMBER.clone().multiplyScalar(inDusk ? 0.55 : 0.4)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>}
      {allEyes < 0 && null}
    </>
  );
};
