import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, FOV} from './cam';
import {PARTS, NECK, Part, capsule, surface} from './body';
import {stateAt, bareAt, hatAt, hatLift, suitAt, coatAt, shortsAt, trousersAt, mittsAt} from './state';
import {TILES} from './tiles';
import {T, ramp} from './timeline';

const dotTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.55)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const shadowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,0.85)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const frac = (x: number) => x - Math.floor(x);
const LIFE = 1.5;
const HEAT = new THREE.Color('#ffa035'), HEAT_HOT = new THREE.Color('#ffd27a');

// heat particles: per part, count by its skin share; each reads how bare its part was when it was born
type Pt = {part: Part; u: number; ang: number; ph: number; sp: number; dx: number; dz: number; big: number};
const mkPts = (n: number, pick: (i: number) => Part, seed: string): Pt[] => Array.from({length: n}, (_, i) => ({part: pick(i),
  u: random(`${seed}u${i}`), ang: random(`${seed}a${i}`) * Math.PI * 2, ph: random(`${seed}p${i}`), sp: 0.8 + 0.4 * random(`${seed}s${i}`),
  dx: random(`${seed}x${i}`) - 0.5, dz: random(`${seed}z${i}`) - 0.5, big: random(`${seed}b${i}`)}));
const W = PARTS.reduce((a, p) => a + p.w, 0);
const pickByShare = (i: number, n: number) => { let x = ((i + 0.5) / n) * W; for (const p of PARTS) { if (x < p.w) return p; x -= p.w; } return PARTS[0]; };
const N_BODY = 3600, N_MYTH = 1400, N_TILE = 1400, N_SNOW = 1600;
const BODY = mkPts(N_BODY, (i) => pickByShare(i, N_BODY), 'b');
const MYTH = mkPts(N_MYTH, () => PARTS[0], 'm');
const pointsGeo = (n: number) => { const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3)); return g; };

const Shell: React.FC<{p: Part; k: number; grow: number; color: string; env: THREE.Texture; thermal: number; half?: boolean; rough?: number}> = ({p, k, grow, color, env, thermal, half, rough = 0.45}) => {
  const c = useMemo(() => { const q = half ? {...p, b: [(p.a[0] + p.b[0]) / 2, (p.a[1] + p.b[1]) / 2 - 0.04, (p.a[2] + p.b[2]) / 2] as [number, number, number]} : p; return capsule(q, grow); }, [p, grow, half]);
  if (k <= 0.01) return null;
  const s = (p.r + grow * k) / (p.r + grow);
  const col = new THREE.Color(color).lerp(new THREE.Color('#0d1424'), thermal * 0.85);
  return <mesh geometry={c.g} position={c.pos} quaternion={c.q} scale={[s, 1, s]}>
    <meshPhysicalMaterial color={col} roughness={rough} clearcoat={0.5} clearcoatRoughness={0.4} envMap={env} envMapIntensity={0.55 * (1 - 0.7 * thermal)} />
  </mesh>;
};

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const body = useMemo(() => [...PARTS, NECK].map((p) => ({p, c: capsule(p), m: new THREE.MeshPhysicalMaterial({color: '#4a3a30', roughness: 0.22, metalness: 0.1,
    clearcoat: 1, clearcoatRoughness: 0.12, envMap: env, envMapIntensity: 0.9, transparent: false})})), [env]);
  const heat = useMemo(() => pointsGeo(N_BODY + N_MYTH), []);
  const tileHeat = useMemo(() => pointsGeo(N_TILE), []);
  const snow = useMemo(() => { const g = pointsGeo(N_SNOW); return g; }, []);
  const tiles = useMemo(() => { const m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.086, 0.086, 0.018), new THREE.MeshPhysicalMaterial({roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.1, envMap: env, envMapIntensity: 1}), 100);
    TILES.forEach((x, i) => m.setColorAt(i, new THREE.Color(x.head ? '#ffb020' : '#3a2c24'))); return m; }, [env]);
  const bokeh = useMemo(() => { const P: number[] = []; for (let i = 0; i < 260; i++) { const a = random(`ba${i}`) * Math.PI * 2, r = 5 + random(`br${i}`) * 7;
    P.push(Math.cos(a) * r, random(`by${i}`) * 6 - 0.5, -Math.abs(Math.sin(a) * r) - 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return g; }, []);

  const s = stateAt(t);
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.01; pc.far = 60; pc.updateProjectionMatrix();
  const bg = new THREE.Color('#0b0705').lerp(new THREE.Color('#05080d'), s.cold * (1 - ramp(t, T.wear, T.voEnd)));
  scene.background = bg; scene.fog = new THREE.Fog(bg, 6, 16);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;

  // body: fades out while it is tiles; bare skin glows warm, stronger in the thermal view
  const bodyO = 1 - s.tiles;
  body.forEach(({p, m}) => { const bare = p.id === 'neck' ? bareAt(t, PARTS[0]) : bareAt(t, p);
    m.opacity = bodyO; m.visible = bodyO > 0.01; const tr = bodyO < 0.99; if (m.transparent !== tr) { m.transparent = tr; m.needsUpdate = true; }
    m.emissive.set(HEAT).multiplyScalar(bare * (0.12 + 0.75 * s.thermal) * (1 - s.cold * 0.4));
    m.color.set('#4a3a30').lerp(new THREE.Color('#1a1210'), s.thermal * 0.6); });

  // heat particles
  const P = heat.attributes.position as THREE.BufferAttribute, C = heat.attributes.color as THREE.BufferAttribute;
  const up = new THREE.Vector3();
  const place = (j: number, q: Pt, alpha: number, rise: number, spread: number, bright: number) => {
    const a = frac(t / (LIFE * q.sp) + q.ph);
    const sf = surface(q.part, q.u, q.ang);
    const env_ = Math.sin(Math.PI * Math.min(1, a * 1.15)) * alpha;
    up.copy(sf.p).addScaledVector(sf.n, 0.015 + 0.05 * a);
    up.y += rise * Math.pow(a, 1.25); up.x += q.dx * spread * a + 0.02 * Math.sin(t * 2.3 + q.ph * 9) * a; up.z += q.dz * spread * a;
    P.setXYZ(j, up.x, up.y, up.z);
    const c = HEAT.clone().lerp(HEAT_HOT, q.big * 0.6).multiplyScalar(env_ * bright);
    C.setXYZ(j, c.r, c.g, c.b);
    return a;
  };
  const thermalBoost = 1 + 0.9 * s.thermal;
  BODY.forEach((q, i) => { const a = frac(t / (LIFE * q.sp) + q.ph); const born = t - a * LIFE * q.sp;
    const alpha = bareAt(born, q.part) * bodyO * (1 - 0.55 * s.myth * (q.part.id === 'head' ? 0 : 1)) * (1 - 0.35 * s.cold * (1 - s.thermal));
    place(i, q, alpha, q.part.kind === 'head' ? 0.55 : 0.42, 0.12, 0.55 * thermalBoost); });
  MYTH.forEach((q, i) => place(N_BODY + i, q, s.myth, 1.4, 0.55, 0.9));
  P.needsUpdate = true; C.needsUpdate = true;

  // tiles: burst out of the body into the grid, then back
  const m4 = new THREE.Matrix4(), qt = new THREE.Quaternion(), sc = new THREE.Vector3(1, 1, 1), v = new THREE.Vector3();
  if (s.tiles > 0.001) {
    TILES.forEach((x, i) => {
      const k = ramp(s.tiles * 1.35 - x.delay, 0, 1);
      v.copy(x.from).lerp(x.to, k); v.z += Math.sin(Math.PI * k) * 0.35;
      // settled grid breathes; the head's tiles lift toward the camera on "skin"
      v.z += k * (0.03 * Math.sin(t * 2.2 + x.to.x * 9 + x.to.y * 5) + (x.head ? 0.1 * ramp(t, T.skin - 0.3, T.skin + 0.3) : 0));
      qt.setFromUnitVectors(new THREE.Vector3(0, 0, 1), x.n.clone().lerp(new THREE.Vector3(0, 0, 1), k).normalize());
      sc.setScalar((0.6 + 0.4 * k) * Math.min(1, s.tiles * 4) * (t > T.where ? Math.min(1, k * 6) : 1)); m4.compose(v, qt, sc); tiles.setMatrixAt(i, m4);
    });
    tiles.instanceMatrix.needsUpdate = true;
  }
  const TP = tileHeat.attributes.position as THREE.BufferAttribute, TC = tileHeat.attributes.color as THREE.BufferAttribute;
  for (let j = 0; j < N_TILE; j++) { const x = TILES[j % 100]; const ph = random(`tp${j}`), a = frac(t / 1.3 + ph);
    const e = Math.sin(Math.PI * Math.min(1, a * 1.15)) * s.tileHeat;
    TP.setXYZ(j, x.to.x + (random(`tx${j}`) - 0.5) * 0.07, x.to.y + 0.03 + a * 0.16, x.to.z + 0.03 + (random(`tz${j}`) - 0.5) * 0.04);
    const c = HEAT.clone().multiplyScalar(e * 0.7); TC.setXYZ(j, c.r, c.g, c.b); }
  TP.needsUpdate = true; TC.needsUpdate = true;

  // snow
  const SP = snow.attributes.position as THREE.BufferAttribute, SC = snow.attributes.color as THREE.BufferAttribute;
  for (let j = 0; j < N_SNOW; j++) { const y = 3.6 - frac(random(`sy${j}`) + t * (0.12 + 0.08 * random(`sv${j}`))) * 3.8;
    SP.setXYZ(j, (random(`sx${j}`) - 0.5) * 5 + 0.25 * Math.sin(t * 0.9 + j) + t * 0.18 - 2, y, (random(`sz${j}`) - 0.5) * 4 - 0.2);
    const c = 0.8 * s.snow; SC.setXYZ(j, c * 0.85, c * 0.92, c); }
  SP.needsUpdate = true; SC.needsUpdate = true;

  const key = new THREE.Color('#ffb860').lerp(new THREE.Color('#9cc4ff'), s.cold * (1 - ramp(t, T.wear, T.voEnd) * 0.5));
  const hat = hatAt(t), lift = hatLift(t);
  const hatY = 1.665 + Math.max(0, lift) * 1.2, hatO = Math.min(1, Math.max(hat, lift > 0.02 && lift < 0.98 ? 1 : 0));
  const flyX = t > T.myth - 0.1 && t < T.wear ? ramp(t, T.myth - 0.1, T.myth + 0.4) * 0.9 : 0;
  const stage = new THREE.Color('#1a120d').lerp(new THREE.Color('#1c2a38'), s.cold * 0.8);
  return (
    <>
      <hemisphereLight args={['#6a5a52', '#0a0605', 0.45]} />
      <directionalLight position={[-3, 2.6, -2.5]} intensity={3.2} color={key} />
      <directionalLight position={[2.5, 2.2, -2]} intensity={2.4} color={key} />
      <directionalLight position={[-1.5, 1.8, 4]} intensity={0.9} color="#ffd6a8" />
      <directionalLight position={[3, 1.2, 3]} intensity={0.55} color="#cfdcff" />
      {body.map(({p, c, m}) => <mesh key={p.id} geometry={c.g} position={c.pos} quaternion={c.q} material={m} />)}
      {/* garments */}
      {PARTS.filter((p) => p.id !== 'head').map((p) => <Shell key={'s' + p.id} p={p} k={suitAt(t, p.id)} grow={p.r * 0.75 + 0.03} color="#5e6b3f" env={env} thermal={s.thermal} rough={0.5} />)}
      {PARTS.map((p) => <Shell key={'c' + p.id} p={p} k={coatAt(t, p.id)} grow={0.035} color="#22314f" env={env} thermal={s.thermal} />)}
      {PARTS.map((p) => <Shell key={'h' + p.id} p={p} k={shortsAt(t, p.id)} grow={0.028} color="#6d6a5f" env={env} thermal={s.thermal} half={/thigh/.test(p.id)} />)}
      {PARTS.map((p) => <Shell key={'t' + p.id} p={p} k={trousersAt(t, p.id)} grow={0.022} color="#3b3f47" env={env} thermal={s.thermal} />)}
      {PARTS.map((p) => <Shell key={'m' + p.id} p={p} k={mittsAt(t, p.id)} grow={0.02} color="#22314f" env={env} thermal={s.thermal} />)}
      {/* the beanie */}
      {hatO > 0.01 && (
        <group position={[flyX, hatY, 0]} rotation={[0, 0, -flyX * 0.8]}>
          <mesh scale={[1, 0.9, 1]}><sphereGeometry args={[0.118, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2]} />
            <meshPhysicalMaterial color={new THREE.Color('#9a2a1e').lerp(new THREE.Color('#0d1424'), s.thermal * 0.85)} roughness={0.75} sheen={0.6} sheenColor={new THREE.Color('#ff9a6a')} envMap={env} envMapIntensity={0.4} /></mesh>
          <mesh position={[0, 0.005, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.116, 0.022, 12, 48]} />
            <meshPhysicalMaterial color={new THREE.Color('#7a1f16').lerp(new THREE.Color('#0d1424'), s.thermal * 0.85)} roughness={0.8} envMap={env} envMapIntensity={0.3} /></mesh>
          <mesh position={[0, 0.115, 0]}><sphereGeometry args={[0.035, 16, 12]} /><meshPhysicalMaterial color="#c9a46a" roughness={0.9} /></mesh>
        </group>
      )}
      {/* zip line: a gold line runs up the coat */}
      {s.zipLine > 0.01 && (
        <mesh position={[0, 0.95 + 0.215 * s.zipLine, 0.21]} scale={[1, s.zipLine, 1]}>
          <boxGeometry args={[0.012, 0.43, 0.012]} /><meshBasicMaterial color={new THREE.Color('#ffd27a').multiplyScalar(1.6)} toneMapped={false} />
        </mesh>
      )}
      {s.tiles > 0.001 && <primitive object={tiles} />}
      <points geometry={heat}><pointsMaterial map={dotTex} size={0.035} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>
      {s.tileHeat > 0.01 && <points geometry={tileHeat}><pointsMaterial map={dotTex} size={0.03} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>}
      {s.snow > 0.01 && <points geometry={snow}><pointsMaterial map={dotTex} size={0.03} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} /></points>}
      {/* stage */}
      <mesh position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[1.3, 96]} />
        <meshPhysicalMaterial color={stage} roughness={0.18} clearcoat={1} clearcoatRoughness={0.1} envMap={env} envMapIntensity={0.35} />
      </mesh>
      <mesh position={[0, -0.03, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[1.29, 1.33, 96]} />
        <meshBasicMaterial color={new THREE.Color('#ffb347').lerp(new THREE.Color('#8cc8ff'), s.cold * 0.8).multiplyScalar(0.9)} toneMapped={false} />
      </mesh>
      <mesh position={[0, -0.06, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[40, 48]} /><meshStandardMaterial color="#080504" roughness={0.6} /></mesh>
      <mesh position={[0, 0.003, 0.02]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.9, 0.7]} /><meshBasicMaterial map={shadowTex} transparent depthWrite={false} /></mesh>
      {/* the world behind: warm motes of heat drifting up in the dark, cooling with the cold */}
      <points geometry={bokeh} position={[0, (t * 0.06) % 1, 0]}>
        <pointsMaterial map={dotTex} size={0.28} color={new THREE.Color('#7a4a1a').lerp(new THREE.Color('#1d3550'), s.cold * (1 - ramp(t, T.wear, T.voEnd) * 0.6))} transparent opacity={0.6} depthWrite={false} blending={THREE.AdditiveBlending} />
      </points>
    </>
  );
};
