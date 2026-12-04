import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {random} from 'remotion';
import {camAt, FOV} from './cam';
import {T, ramp} from './timeline';
import {HW, HD, HH, GT, CY, R0, R1, TURNS, PR, PH, ICE, ironAt, aluAt, mag1At, mag2At} from './geo';

// Visual language: cyan = electricity and magnetism (coil current, field loops, swirling currents in the pot base);
// amber = heat (the lead once the pot heats: warm base, rising heat, steam lit warm); pale blue = cold (ice, aluminium).
const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const shadowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,0.9)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const fr1 = (x: number) => x - Math.floor(x);
const W = 2 * Math.PI * 1.6;   // the on-screen "flip" rate (the real one is 20,000+ a second)
const CUTA = (50 * Math.PI) / 180, CUTL = (260 * Math.PI) / 180;   // pots are cut open toward the camera

const spiralAt = (u: number, out: THREE.Vector3) => { const a = u * TURNS * Math.PI * 2, r = R0 + (R1 - R0) * u; return out.set(Math.sin(a) * r, CY, Math.cos(a) * r); };
const SPIRAL = new THREE.CatmullRomCurve3(Array.from({length: 1200}, (_, i) => spiralAt(i / 1199, new THREE.Vector3())));
// a field line of the coil: up through the middle, out over the top, down outside and back under
const loopPt = (phi: number, s: number, sz: number, out: THREE.Vector3) => {
  const a = s * Math.PI * 2, rc = 0.068 * sz, ra = 0.058 * sz;
  const r = rc - ra * Math.cos(a), y = Math.sin(a) > 0 ? 0.15 * sz * Math.sin(a) : 0.035 * Math.sin(a);
  return out.set(Math.sin(phi) * r, CY + y, Math.cos(phi) * r);
};
const NL = 14, NP = 26, NB = 220, NR = 5, NRB = 30;   // field loops x points, coil beads, base rings x beads
const NBUB = 70, NST = 90, NH = 60;                  // bubbles, steam, heat motes

const potShape = () => {
  const p = [[0, 0], [PR - 0.006, 0], [PR, 0.006], [PR, PH], [PR - 0.005, PH], [PR - 0.005, 0.009], [0, 0.009]];
  return p.map(([a, b]) => new THREE.Vector2(a, b));
};

const Pot: React.FC<{pos: THREE.Vector3; body: THREE.Material; base: THREE.Material; water: THREE.Material; rings?: React.ReactNode; bump?: number}> = ({pos, body, base, water, rings, bump = 0}) => {
  const g = useMemo(() => {
    const prof = potShape();
    const shape = new THREE.Shape(prof);
    return {
      lathe: new THREE.LatheGeometry(prof, 64, CUTA, CUTL),
      cap: new THREE.ShapeGeometry(shape),
      base: new THREE.CylinderGeometry(PR - 0.0055, PR - 0.0055, 0.0015, 64, 1, false, CUTA, CUTL),
      water: new THREE.CylinderGeometry(PR - 0.0055, PR - 0.0055, 0.05, 64, 1, false, CUTA, CUTL),
      handle: new RoundedBoxGeometry(0.14, 0.016, 0.026, 3, 0.006),
    };
  }, []);
  return (
    <group position={pos}>
      <mesh geometry={g.lathe} material={body} />
      <mesh geometry={g.cap} material={body} rotation={[0, CUTA - Math.PI / 2, 0]} />
      <mesh geometry={g.cap} material={body} rotation={[0, CUTA + CUTL - Math.PI / 2, 0]} />
      <mesh geometry={g.base} material={base} position={[0, 0.0098, 0]} />
      <mesh geometry={g.water} material={water} position={[0, 0.035 + bump, 0]} renderOrder={4} />
      <mesh geometry={g.handle} material={body} position={[-PR - 0.065, PH - 0.012, 0]} />
      {rings}
    </group>
  );
};

const Magnet: React.FC<{p: THREE.Vector3; rot?: number; red: THREE.Material; tip: THREE.Material}> = ({p, rot = 0, red, tip}) => (
  // legs point -x with the tips at p; body extends to +x
  <group position={p} rotation={[rot, 0, 0]}>
    <group rotation={[0, 0, -Math.PI / 2]}>
      <group position={[0, 0.06, 0]}>
        <mesh material={red}><torusGeometry args={[0.022, 0.008, 12, 32, Math.PI]} /></mesh>
        <mesh material={red} position={[0.022, -0.02, 0]}><cylinderGeometry args={[0.008, 0.008, 0.04, 16]} /></mesh>
        <mesh material={red} position={[-0.022, -0.02, 0]}><cylinderGeometry args={[0.008, 0.008, 0.04, 16]} /></mesh>
        <mesh material={tip} position={[0.022, -0.05, 0]}><cylinderGeometry args={[0.008, 0.008, 0.02, 16]} /></mesh>
        <mesh material={tip} position={[-0.022, -0.05, 0]}><cylinderGeometry args={[0.008, 0.008, 0.02, 16]} /></mesh>
      </group>
    </group>
  </group>
);

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const M = useMemo(() => ({
    shell: new THREE.MeshPhysicalMaterial({color: '#202227', metalness: 0.6, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.08, envMap: env, envMapIntensity: 0.9}),
    inner: new THREE.MeshStandardMaterial({color: '#141416', roughness: 0.7, envMap: env, envMapIntensity: 0.2}),
    glass: new THREE.MeshPhysicalMaterial({color: '#0b0b0e', roughness: 0.04, metalness: 0.2, clearcoat: 1, clearcoatRoughness: 0.03, transparent: true, opacity: 0.9, envMap: env, envMapIntensity: 1.5, depthWrite: false}),
    trim: new THREE.MeshBasicMaterial({color: new THREE.Color('#ffb347').multiplyScalar(1.2), toneMapped: false, transparent: true, opacity: 0.9}),
    copper: new THREE.MeshPhysicalMaterial({color: '#c9773f', metalness: 1, roughness: 0.28, clearcoat: 0.4, envMap: env, envMapIntensity: 1.1, emissive: new THREE.Color('#1aa8ff'), emissiveIntensity: 0}),
    ferrite: new THREE.MeshStandardMaterial({color: '#2b2b2e', roughness: 0.6, envMap: env, envMapIntensity: 0.4}),
    iron: new THREE.MeshPhysicalMaterial({color: '#34363b', metalness: 0.85, roughness: 0.42, clearcoat: 0.3, envMap: env, envMapIntensity: 1.0, side: THREE.DoubleSide}),
    ironBase: new THREE.MeshPhysicalMaterial({color: '#3a3b40', metalness: 0.8, roughness: 0.45, envMap: env, envMapIntensity: 0.8, emissive: new THREE.Color('#ff7a1a'), emissiveIntensity: 0}),
    alu: new THREE.MeshPhysicalMaterial({color: '#a9afb6', metalness: 1, roughness: 0.3, clearcoat: 0.3, envMap: env, envMapIntensity: 0.75, side: THREE.DoubleSide}),
    aluBase: new THREE.MeshPhysicalMaterial({color: '#9ea4ab', metalness: 1, roughness: 0.35, envMap: env, envMapIntensity: 0.7}),
    water: new THREE.MeshPhysicalMaterial({color: '#7fb6d6', roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.35, envMap: env, envMapIntensity: 1.2, depthWrite: false}),
    ice: new THREE.MeshPhysicalMaterial({color: '#dff1ff', roughness: 0.12, clearcoat: 1, transparent: true, opacity: 0.78, envMap: env, envMapIntensity: 1.6, emissive: new THREE.Color('#5aa8e0'), emissiveIntensity: 0.12}),
    puddle: new THREE.MeshPhysicalMaterial({color: '#cfe6ff', roughness: 0.02, transparent: true, opacity: 0.35, envMap: env, envMapIntensity: 1.5, depthWrite: false}),
    red: new THREE.MeshPhysicalMaterial({color: '#c8202a', roughness: 0.3, clearcoat: 1, envMap: env, envMapIntensity: 0.9}),
    tip: new THREE.MeshPhysicalMaterial({color: '#d8dce2', metalness: 1, roughness: 0.25, envMap: env, envMapIntensity: 1.1}),
  }), [env]);
  const G = useMemo(() => ({
    coil: new THREE.TubeGeometry(SPIRAL, 900, 0.0028, 8, false),
    ring: new THREE.RingGeometry(0.113, 0.117, 96),
    edge: new THREE.EdgesGeometry(new THREE.BoxGeometry(HW * 2, 0.006, HD * 2)),
  }), []);
  // all glowing points (field, coil current, base rings, bubbles, steam, heat) in one additive cloud
  const cloud = useMemo(() => {
    const n = NL * NP + NB + NR * NRB + NBUB + NST + NH, geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({map: dot, size: 0.012, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false}));
    pts.frustumCulled = false; return pts;
  }, []);
  const big = useMemo(() => {   // larger soft points: steam and heat
    const n = NST + NH, geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({map: dot, size: 0.045, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false}));
    pts.frustumCulled = false; return pts;
  }, []);
  const lines = useMemo(() => {   // faint field-line tubes under the moving points
    const geos: THREE.BufferGeometry[] = [];
    for (let i = 0; i < NL; i++) {
      const phi = (i / NL) * Math.PI * 2 + 0.2, sz = i % 2 ? 0.8 : 1.15;
      const pts = Array.from({length: 64}, (_, j) => loopPt(phi, j / 64, sz, new THREE.Vector3()));
      geos.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 96, 0.0011, 5, true));
    }
    return geos;
  }, []);
  const lineMat = useMemo(() => new THREE.MeshBasicMaterial({color: '#4fd8ff', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false}), []);
  const bokeh = useMemo(() => { const P: number[] = [];
    for (let i = 0; i < 70; i++) { const a = random(`ba${i}`) * Math.PI * 2, r = 2.5 + random(`br${i}`) * 4; P.push(Math.cos(a) * r, -0.3 + random(`by${i}`) * 2.5, Math.sin(a) * r - 1); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return geo; }, []);

  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.01; pc.far = 50; pc.updateProjectionMatrix();
  scene.background = new THREE.Color('#0b0806'); scene.fog = new THREE.Fog('#0b0806', 3, 9);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;

  // states over time
  const iron = ironAt(t), alu = aluAt(t);
  const ironOn = t < T.under ? 1 : t < T.put ? 0 : t < T.swap ? ramp(t, T.put + 0.5, T.put + 0.8) : 1 - ramp(t, T.swap - 0.1, T.swap + 0.3);
  const clear = ramp(t, T.under - 0.1, T.under + 0.8);               // glass turns see-through
  M.glass.opacity = 0.92 - 0.62 * clear;
  const elec = t < T.under + 0.3 ? 1 : ramp(t, T.elec - 0.2, T.elec + 0.4);   // current on (on in the hook: it is cooking)
  const fieldOn = t < T.under + 0.3 ? 0.35 : ramp(t, T.field - 0.1, T.field + 0.9) * (1 - 0.45 * ramp(t, T.put + 0.6, T.put + 1.4)) * (t < T.swap - 0.05 ? 1 : 0.45);
  // the iron pot's heat: boiling in the hook, cold when it comes back, heating from "Those currents heat", boiling by "boils"
  const heat = t < T.under + 0.5 ? 1 : t < T.put ? 0 : t < T.swap ? ramp(t, T.heat - 0.2, T.boils + 0.3) : 1 - 0.3 * ramp(t, T.swap, T.swap + 3);
  const boil = t < T.under + 0.5 ? 1 : t < T.put ? 0 : ramp(t, T.boils - 0.6, T.boils + 0.4);
  const swirl = t < T.under ? 0.8 : t < T.put ? 0 : t < T.swap ? ramp(t, T.swirl - 0.3, T.swirl + 0.4) : 1 - ramp(t, T.swap - 0.1, T.swap + 0.4);
  M.copper.emissiveIntensity = 0.12 * elec * (0.6 + 0.4 * Math.abs(Math.sin(W * t)));
  M.ironBase.emissiveIntensity = 0.55 * heat;
  lineMat.opacity = 0.22 * fieldOn;

  const pa = cloud.geometry.attributes.position as THREE.BufferAttribute, ca = cloud.geometry.attributes.color as THREE.BufferAttribute;
  const cyan = new THREE.Color('#4fd8ff'), amber = new THREE.Color('#ff9a2e'), white = new THREE.Color('#fff4e6');
  let j = 0; const v = new THREE.Vector3();
  const put = (p: THREE.Vector3, b: number, c: THREE.Color) => { pa.setXYZ(j, p.x, p.y, p.z); ca.setXYZ(j, c.r * b, c.g * b, c.b * b); j++; };
  const rock = Math.sin(W * t);   // back and forth
  for (let i = 0; i < NL; i++) {   // field loops: points rock back and forth along each line
    const phi = (i / NL) * Math.PI * 2 + 0.2, sz = i % 2 ? 0.8 : 1.15;
    for (let k = 0; k < NP; k++) { loopPt(phi, fr1(k / NP + 0.035 * rock), sz, v); put(v, fieldOn * (0.7 + 0.5 * Math.abs(rock)) * 1.4, cyan); }
  }
  for (let i = 0; i < NB; i++) {   // coil current
    spiralAt(Math.min(1, Math.max(0, fr1(i / NB + 0.006 * rock))), v); v.y += 0.0032;
    put(v, elec * (0.8 + 0.5 * Math.abs(rock)) * 0.75, cyan);
  }
  for (let r = 0; r < NR; r++) {   // swirling currents in the iron pot's base
    const rad = 0.022 + r * 0.017;
    for (let k = 0; k < NRB; k++) {
      const a = (k / NRB) * Math.PI * 2 + (r % 2 ? 1 : -1) * 0 + 0.5 * rock * (1 - r * 0.08);
      if (a % (Math.PI * 2) > CUTA + CUTL - Math.PI * 2 + 0.1 && a % (Math.PI * 2) < CUTA - 0.1 && false) continue;
      v.set(iron.x + Math.sin(a) * rad, iron.y + 0.0115, iron.z + Math.cos(a) * rad);
      put(v, swirl * ironOn * 1.6, cyan);
    }
  }
  for (let i = 0; i < NBUB; i++) {   // bubbles in the boiling water
    const ph = fr1(random(`bp${i}`) + 0.9 * t * (0.8 + 0.4 * random(`bs${i}`))), a = random(`ba${i}`) * Math.PI * 2, r = Math.sqrt(random(`br${i}`)) * 0.09;
    v.set(iron.x + Math.sin(a) * r, iron.y + 0.012 + ph * 0.048, iron.z + Math.cos(a) * r);
    put(v, boil * ironOn * 0.7, white);
  }
  for (; j < NL * NP + NB + NR * NRB + NBUB + NST + NH;) put(v.set(0, -5, 0), 0, white);   // unused slots
  pa.needsUpdate = true; ca.needsUpdate = true;

  const pb = big.geometry.attributes.position as THREE.BufferAttribute, cb = big.geometry.attributes.color as THREE.BufferAttribute;
  let jb = 0;
  const putB = (p: THREE.Vector3, b: number, c: THREE.Color) => { pb.setXYZ(jb, p.x, p.y, p.z); cb.setXYZ(jb, c.r * b, c.g * b, c.b * b); jb++; };
  for (let i = 0; i < NST; i++) {   // steam off the boiling water
    const ph = fr1(random(`sp${i}`) + 0.35 * t), a = random(`sa${i}`) * Math.PI * 2, r = Math.sqrt(random(`sr${i}`)) * 0.08;
    v.set(iron.x + Math.sin(a) * r * (1 + ph) + Math.sin(ph * 6 + i) * 0.01, iron.y + 0.065 + ph * 0.28, iron.z + Math.cos(a) * r * (1 + ph));
    putB(v, boil * ironOn * Math.sin(Math.PI * ph) * 0.35, white);
  }
  for (let i = 0; i < NH; i++) {   // heat shimmering up the hot pot's sides
    const ph = fr1(random(`hp${i}`) + 0.45 * t), a = random(`ha${i}`) * Math.PI * 2;
    v.set(iron.x + Math.sin(a) * (PR + 0.01 + ph * 0.02), iron.y + 0.005 + ph * 0.16, iron.z + Math.cos(a) * (PR + 0.01 + ph * 0.02));
    putB(v, heat * ironOn * Math.sin(Math.PI * ph) * 0.8, amber);
  }
  pb.needsUpdate = true; cb.needsUpdate = true;

  const m2 = mag2At(t), melt = 1 - 0.04 * ramp(t, T.ice, T.swap);   // the ice barely shrinks
  const showMag = t > T.test;
  return (
    <>
      <hemisphereLight args={['#6c5e54', '#0b0806', 0.7]} />
      <directionalLight position={[-2, 4, 3]} intensity={2.0} color="#ffd29a" />
      <directionalLight position={[2, 2, -3]} intensity={2.2} color="#ffad4a" />
      <directionalLight position={[3, 1.5, 4]} intensity={0.8} color="#dce6ff" />
      <pointLight position={[iron.x, iron.y + 0.03, iron.z]} intensity={0.25 * heat * ironOn} distance={0.5} color="#ff8a2a" />
      {/* the portable hob: graphite housing, glass top, copper coil on ferrite bars */}
      <mesh material={M.shell} position={[0, 0.004, 0]}><boxGeometry args={[HW * 2, 0.008, HD * 2]} /></mesh>
      <mesh material={M.shell} position={[0, HH / 2, -HD + 0.005]}><boxGeometry args={[HW * 2, HH, 0.01]} /></mesh>
      <mesh material={M.shell} position={[0, HH / 2, HD - 0.005]}><boxGeometry args={[HW * 2, HH, 0.01]} /></mesh>
      <mesh material={M.shell} position={[-HW + 0.005, HH / 2, 0]}><boxGeometry args={[0.01, HH, HD * 2]} /></mesh>
      <mesh material={M.shell} position={[HW - 0.005, HH / 2, 0]}><boxGeometry args={[0.01, HH, HD * 2]} /></mesh>
      <mesh material={M.inner} position={[0, 0.0085, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[HW * 2 - 0.02, HD * 2 - 0.02]} /></mesh>
      {[0, 1, 2, 3, 4, 5].map((i) => <mesh key={i} material={M.ferrite} position={[Math.sin(i * Math.PI / 3) * 0.06, CY - 0.006, Math.cos(i * Math.PI / 3) * 0.06]} rotation={[0, i * Math.PI / 3, 0]}><boxGeometry args={[0.012, 0.005, 0.085]} /></mesh>)}
      <mesh geometry={G.coil} material={M.copper} />
      <mesh material={M.glass} position={[0, HH + 0.003, 0]} renderOrder={5}><boxGeometry args={[HW * 2, 0.006, HD * 2]} /></mesh>
      <mesh geometry={G.ring} material={M.trim} position={[0, GT + 0.0004, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={6} />
      <lineSegments geometry={G.edge} position={[0, HH + 0.003, 0]}><lineBasicMaterial color={new THREE.Color('#ffb347')} transparent opacity={0.8} toneMapped={false} /></lineSegments>
      {/* field lines */}
      {lines.map((g, i) => <mesh key={i} geometry={g} material={lineMat} />)}
      {/* pots */}
      <Pot pos={iron} body={M.iron} base={M.ironBase} water={M.water} />
      {t > T.swap && <Pot pos={alu} body={M.alu} base={M.aluBase} water={M.water} />}
      {/* ice cube with a small melt puddle */}
      <mesh material={M.ice} position={[ICE.x, GT + 0.0175 * melt, ICE.z]} rotation={[0, 0.5, 0]} scale={[melt, melt, melt]}><primitive object={useMemo(() => new RoundedBoxGeometry(0.035, 0.035, 0.035, 3, 0.005), [])} attach="geometry" /></mesh>
      <mesh material={M.puddle} position={[ICE.x + 0.004, GT + 0.0006, ICE.z + 0.004]} rotation={[-Math.PI / 2, 0, 0]} scale={0.6 + 0.4 * ramp(t, T.ice, T.swap)} renderOrder={6}><circleGeometry args={[0.03, 32]} /></mesh>
      {/* magnets */}
      {showMag && <Magnet p={mag1At(t)} red={M.red} tip={M.tip} />}
      {showMag && <Magnet p={m2.p} rot={m2.rot} red={M.red} tip={M.tip} />}
      <primitive object={cloud} />
      <primitive object={big} />
      {/* stage */}
      <mesh position={[0, -0.001, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[12, 64]} />
        <meshStandardMaterial color="#140e0a" roughness={0.22} metalness={0.25} envMap={env} envMapIntensity={0.25} />
      </mesh>
      <mesh position={[0, 0.0005, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[0.6, 0.65]} />
        <meshBasicMaterial map={shadowTex} transparent depthWrite={false} />
      </mesh>
      <mesh position={[BACK_SHADOW.x, 0.0006, BACK_SHADOW.z]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[0.32, 0.32]} />
        <meshBasicMaterial map={shadowTex} transparent depthWrite={false} opacity={ramp(t, T.swap + 0.6, T.swap + 1.1)} />
      </mesh>
      <points geometry={bokeh} rotation={[0, t * 0.01, 0]}>
        <pointsMaterial map={dot} size={0.35} color="#7a4a14" transparent opacity={0.5} depthWrite={false} blending={THREE.AdditiveBlending} />
      </points>
    </>
  );
};
const BACK_SHADOW = {x: 0, z: -0.45};
