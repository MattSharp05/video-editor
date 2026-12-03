import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {random} from 'remotion';
import {camAt, FOV} from './cam';
import {T, ramp} from './timeline';
import {FW, FH, FZ0, FZ1, WALL, EZ, CZ, COMP, SHELF, MILK, APPLE, CURVE, Part, S, S_COND_ROWS, tempAt, tempColor, liquidAt, FLOW} from './loop';

// Visual language: amber motes = heat (the lead, always the brightest thing); refrigerant beads blue when cold,
// white when cool, orange when hot; copper pipes; graphite fridge with a clear door and side so the inside shows.
const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const shadowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,0.9)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();

const box = (w: number, h: number, d: number, r = 0.012) => new RoundedBoxGeometry(w, h, d, 3, r);
const NB = 340;                        // refrigerant beads
const KI = 110, KO = 170, KH = 90, KC = 36, KM = 140;   // heat motes: inside, outside, hook, compressor; cold mist
const fr1 = (x: number) => x - Math.floor(x);

const milkGeo = () => {
  const p = [[0, 0], [0.05, 0], [0.055, 0.01], [0.055, 0.15], [0.045, 0.19], [0.022, 0.22], [0.022, 0.25], [0, 0.25]].map(([a, b]) => new THREE.Vector2(a, b));
  return new THREE.LatheGeometry(p, 40);
};
const appleGeo = () => {
  const g = new THREE.SphereGeometry(0.055, 40, 28); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i), r = Math.hypot(p.getX(i), p.getZ(i)); const k = 1 - 0.28 * Math.exp(-r * r / 0.0004) * (y > 0 ? 1 : 0.6);
    p.setY(i, y * k * 0.92); }
  g.computeVertexNormals(); return g;
};

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const G = useMemo(() => ({
    evap: new THREE.TubeGeometry(new Part(S.evap, S.suction), 420, 0.011, 10, false),
    suction: new THREE.TubeGeometry(new Part(S.suction, S.comp), 120, 0.011, 10, false),
    disch: new THREE.TubeGeometry(new Part(S.comp + 0.004, S_COND_ROWS), 120, 0.009, 10, false),
    cond: new THREE.TubeGeometry(new Part(S_COND_ROWS, S.cap), 520, 0.01, 10, false),
    cap: new THREE.TubeGeometry(new Part(S.cap, 1 + S.evap), 260, 0.0045, 8, false),
    bead: new THREE.SphereGeometry(1, 12, 8),
    milk: milkGeo(), apple: appleGeo(),
  }), []);
  const M = useMemo(() => ({
    shell: new THREE.MeshPhysicalMaterial({color: '#23262b', metalness: 0.55, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.08, envMap: env, envMapIntensity: 0.9}),
    liner: new THREE.MeshStandardMaterial({color: '#5d656d', roughness: 0.5, envMap: env, envMapIntensity: 0.35}),
    glass: new THREE.MeshPhysicalMaterial({color: '#d6e6f0', roughness: 0.05, clearcoat: 1, transparent: true, opacity: 0.13, envMap: env, envMapIntensity: 1.4, depthWrite: false, side: THREE.DoubleSide}),
    shelf: new THREE.MeshPhysicalMaterial({color: '#e8f2f8', roughness: 0.08, transparent: true, opacity: 0.28, envMap: env, envMapIntensity: 1.0, depthWrite: false}),
    trim: new THREE.LineBasicMaterial({color: new THREE.Color('#ffb347').multiplyScalar(1.3), toneMapped: false, transparent: true, opacity: 0.85}),
    gold: new THREE.MeshPhysicalMaterial({color: '#d9a441', metalness: 1, roughness: 0.25, clearcoat: 0.5, envMap: env, envMapIntensity: 1.1}),
    copper: new THREE.MeshPhysicalMaterial({color: '#c9773f', metalness: 1, roughness: 0.28, clearcoat: 0.4, envMap: env, envMapIntensity: 1.0}),
    condM: new THREE.MeshPhysicalMaterial({color: '#7a4a2a', metalness: 0.9, roughness: 0.35, envMap: env, envMapIntensity: 0.8, emissive: new THREE.Color('#ff5a10')}),
    evapM: new THREE.MeshPhysicalMaterial({color: '#b9c9d6', metalness: 1, roughness: 0.3, envMap: env, envMapIntensity: 1.0, emissive: new THREE.Color('#2a7bff')}),
    wire: new THREE.MeshStandardMaterial({color: '#3a3d42', metalness: 0.9, roughness: 0.4, envMap: env, envMapIntensity: 0.6}),
    comp: new THREE.MeshPhysicalMaterial({color: '#141518', metalness: 0.4, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.05, envMap: env, envMapIntensity: 1.2, emissive: new THREE.Color('#ff4a0a')}),
    milk: new THREE.MeshPhysicalMaterial({color: '#f4f2ec', roughness: 0.25, clearcoat: 0.6, envMap: env, envMapIntensity: 0.8}),
    cap: new THREE.MeshStandardMaterial({color: '#2f7fe0', roughness: 0.4}),
    apple: new THREE.MeshPhysicalMaterial({color: '#b3121c', roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.1, envMap: env, envMapIntensity: 0.9}),
    cheese: new THREE.MeshStandardMaterial({color: '#f0c04a', roughness: 0.55}),
    bowl: new THREE.MeshPhysicalMaterial({color: '#2e6f7a', roughness: 0.2, clearcoat: 1, envMap: env, envMapIntensity: 0.8}),
  }), [env]);
  const beads = useMemo(() => {
    const m = new THREE.InstancedMesh(G.bead, new THREE.MeshBasicMaterial({toneMapped: false}), NB);
    m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(NB * 3), 3); m.frustumCulled = false; return m;
  }, [G]);
  // heat motes and cold mist share one additive points cloud; brightness lives in the colour
  const motes = useMemo(() => {
    const n = KI + KO + KH + KC + KM, geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    const R = (k: string) => random(k);
    const src = (i: number) => { const f = R(`f${i}`) < 0.55 ? MILK : APPLE; return new THREE.Vector3(f.x + (R(`sx${i}`) - 0.5) * 0.1, SHELF + 0.03 + R(`sy${i}`) * 0.2, f.z + (R(`sz${i}`) - 0.5) * 0.1); };
    const P = Array.from({length: n}, (_, i) => ({src: src(i), r: R(`r${i}`), a: R(`a${i}`), b: R(`b${i}`), c: R(`c${i}`)}));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({map: dot, size: 0.075, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false}));
    pts.frustumCulled = false;
    return {pts, P, n};
  }, []);
  const wires = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.0025, 0.0025, 1.22, 6), M.wire, 17); const o = new THREE.Object3D();
    for (let i = 0; i < 17; i++) { o.position.set(-0.36 + i * 0.045, 1.08, CZ - 0.016); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }
    return m;
  }, [M]);
  const bokeh = useMemo(() => { const P: number[] = [];
    for (let i = 0; i < 70; i++) { const a = random(`ba${i}`) * Math.PI * 2, r = 7 + random(`br${i}`) * 10; P.push(Math.cos(a) * r, -0.5 + random(`by${i}`) * 7, Math.sin(a) * r); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return geo; }, []);
  const trimGeo = useMemo(() => new THREE.EdgesGeometry(new THREE.BoxGeometry(FW * 2, FH - 0.1, FZ1 - FZ0)), []);
  const doorTrim = useMemo(() => new THREE.EdgesGeometry(new THREE.BoxGeometry(FW * 2, FH - 0.12, 0.03)), []);

  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.05; pc.far = 100; pc.updateProjectionMatrix();
  scene.background = new THREE.Color('#0b0806'); scene.fog = new THREE.Fog('#0b0806', 9, 24);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;

  // states over time
  const hook = 1 - ramp(t, T.loop - 0.2, T.loop + 0.7);
  const reveal = ramp(t, T.loop - 0.1, T.loop + 2.2);                 // beads trace the loop once
  const inside = Math.max(ramp(t, T.soaks - 0.5, T.soaks + 0.3) * (1 - ramp(t, T.pump + 0.2, T.pump + 1.0)), 0.75 * ramp(t, T.why, T.why + 0.6));
  const outside = Math.max(ramp(t, T.spills - 0.5, T.spills + 0.3) * (1 - 0.6 * ramp(t, T.cools, T.cools + 1.0)), 0.8 * ramp(t, T.why, T.why + 0.6));
  const door = ramp(t, T.door, T.door + 1.3);
  const outAll = Math.min(1.2, outside + 0.4 * ramp(t, T.warmer - 0.6, T.warmer + 0.4));
  const compHeat = ramp(t, T.squeezes, T.hot + 0.3) * (1 - 0.7 * ramp(t, T.cools, T.cools + 1)) + 0.4 * door;
  const squeeze = ramp(t, T.squeezes - 0.1, T.squeezes + 0.2) * (1 - ramp(t, T.back - 0.2, T.back + 0.2));
  const boil = ramp(t, T.boils - 0.1, T.boils + 0.4);
  M.condM.emissiveIntensity = 0.06 + 0.55 * ramp(t, T.back - 0.3, T.back + 0.6) * (1 - 0.5 * ramp(t, T.cools, T.cools + 1)) + 0.35 * ramp(t, T.why, T.why + 0.6);
  M.evapM.emissiveIntensity = 0.05 + 0.25 * ramp(t, T.coils, T.coils + 0.8);
  M.comp.emissiveIntensity = 0;

  // refrigerant beads
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), sc = new THREE.Vector3(), col = new THREE.Color();
  const head = S.cap - 0.02 + reveal * 1.0;   // reveal runs from the tiny tube's start once round
  for (let i = 0; i < NB; i++) {
    const s = fr1(i / NB + FLOW * t);
    const ahead = fr1(s - (S.cap - 0.02)) <= fr1(head - (S.cap - 0.02)) || reveal >= 1;
    const liq = liquidAt(s), k = tempAt(s);
    CURVE.getPointAt(s, v);
    const inComp = s > S.comp - 0.002 && s < S.comp + 0.006;
    let r = (ahead && reveal > 0 && !inComp ? 1 : 0) * (liq ? 0.016 : 0.011);
    const inEvap = s > S.evap && s < S.suction;
    if (!liq && inEvap) { const j = random(`j${i}${Math.floor(t * 10)}`); v.y += (j - 0.5) * 0.012 * boil; r *= 0.8 + 0.6 * boil * j; }
    if (s > S.comp - 0.02 && s < S.comp + 0.02) r *= 1 - 0.35 * squeeze;
    sc.setScalar(Math.max(1e-5, r)); m4.compose(v, q, sc); beads.setMatrixAt(i, m4);
    tempColor(k, col).multiplyScalar(1.5); beads.setColorAt(i, col);
  }
  beads.instanceMatrix.needsUpdate = true; beads.instanceColor!.needsUpdate = true;

  // motes
  const pa = motes.pts.geometry.attributes.position as THREE.BufferAttribute, ca = motes.pts.geometry.attributes.color as THREE.BufferAttribute;
  const amber = new THREE.Color('#ff9a2e'), cold = new THREE.Color('#7cc4ff');
  let j = 0;
  const put = (x: number, y: number, z: number, b: number, c: THREE.Color) => { pa.setXYZ(j, x, y, z); ca.setXYZ(j, c.r * b, c.g * b, c.b * b); j++; };
  for (let i = 0; i < KI; i++) {   // food -> inside coils
    const p = motes.P[i], ph = fr1(p.r + 0.32 * t), s = p.src;
    const tx = -0.3 + p.a * 0.6, ty = 1.18 + p.b * 0.4, tz = EZ + 0.03, e = ph * ph * (3 - 2 * ph);
    const mx = (s.x + tx) / 2 + (p.c - 0.5) * 0.12, my = Math.max(s.y, ty) + 0.05, mz = (s.z + tz) / 2 + 0.08;
    const u = 1 - e;
    put(u * u * s.x + 2 * u * e * mx + e * e * tx, u * u * s.y + 2 * u * e * my + e * e * ty, u * u * s.z + 2 * u * e * mz + e * e * tz, inside * Math.sin(Math.PI * ph) * 2.0, amber);
  }
  for (let i = 0; i < KO; i++) {   // outside coils -> into the kitchen
    const p = motes.P[KI + i], ph = fr1(p.r + 0.28 * t);
    const x0 = -0.36 + p.a * 0.72, y0 = 0.55 + p.b * 1.05;
    put(x0 + Math.sin(ph * 5 + p.c * 6) * 0.05 + (x0) * ph * 0.6, y0 + ph * 0.9, CZ - 0.03 - ph * 1.0, outAll * Math.sin(Math.PI * Math.min(1, ph * 1.4)) * 1.2, amber);
  }
  for (let i = 0; i < KH; i++) {   // hook: one stream from the food, through the back wall, out into the room
    const p = motes.P[KI + KO + i], ph = fr1(p.r + 0.3 * t), s = p.src;
    const a = Math.min(1, ph / 0.45), b = Math.max(0, (ph - 0.45) / 0.55);
    const x = s.x + (p.a - 0.5) * 0.3 * a, y = s.y + (1.25 + p.b * 0.3 - s.y) * a + b * 0.8, z = s.z + (FZ0 - s.z) * a - b * 1.3;
    put(x + Math.sin(ph * 7 + p.c * 5) * 0.03, y, z, hook * Math.sin(Math.PI * ph) * 3.2, amber);
  }
  for (let i = 0; i < KC; i++) {   // the compressor's own heat
    const p = motes.P[KI + KO + KH + i], ph = fr1(p.r + 0.3 * t), a = p.a * Math.PI * 2;
    put(COMP.x + Math.cos(a) * 0.15, COMP.y + 0.05 + ph * 0.55, COMP.z + Math.sin(a) * 0.15 - ph * 0.2, compHeat * Math.sin(Math.PI * ph) * 0.9, amber);
  }
  for (let i = 0; i < KM; i++) {   // open door: cold air spills out and falls
    const p = motes.P[KI + KO + KH + KC + i], ph = fr1(p.r + 0.35 * t);
    put(-0.4 + p.a * 0.8, 0.3 + p.b * 1.25 - ph * ph * 0.5, FZ1 + ph * 0.7, door * Math.sin(Math.PI * ph) * 0.55, cold);
  }
  pa.needsUpdate = true; ca.needsUpdate = true;

  const D = FZ1 - FZ0, IW = FW * 2 - 2 * WALL;
  return (
    <>
      <hemisphereLight args={['#6c5e54', '#0b0806', 0.6]} />
      <directionalLight position={[-4, 5, 4]} intensity={2.0} color="#ffd29a" />
      <directionalLight position={[3, 3, -5]} intensity={2.2} color="#ffad4a" />
      <directionalLight position={[-3, 1.5, -4]} intensity={1.0} color="#ffc27a" />
      <directionalLight position={[4, 1, 6]} intensity={0.7} color="#dce6ff" />
      <pointLight position={[0, FH - 0.2, 0.05]} intensity={0.35 + 0.4 * door} distance={2.0} color="#cfe4ff" />
      <group position={[0, 0, 0]}>
        {/* graphite shell: top, base, right side, back wall */}
        <mesh geometry={useMemo(() => box(FW * 2, WALL + 0.02, D), [D])} material={M.shell} position={[0, FH - WALL / 2, (FZ0 + FZ1) / 2]} />
        <mesh geometry={useMemo(() => box(FW * 2, 0.14, D), [D])} material={M.shell} position={[0, 0.07, (FZ0 + FZ1) / 2]} />
        <mesh geometry={useMemo(() => box(WALL, FH, D), [D])} material={M.shell} position={[FW - WALL / 2, FH / 2, (FZ0 + FZ1) / 2]} />
        <mesh geometry={useMemo(() => box(FW * 2, FH, WALL), [])} material={M.shell} position={[0, FH / 2, FZ0 + WALL / 2]} />
        {/* white liner inside */}
        <mesh material={M.liner} position={[0.0, FH / 2 + 0.02, FZ0 + WALL + 0.002]}><planeGeometry args={[IW + 0.04, FH - 0.2]} /></mesh>
        <mesh material={M.liner} position={[FW - WALL - 0.002, FH / 2 + 0.02, 0]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[D, FH - 0.2]} /></mesh>
        <mesh material={M.liner} position={[0, 0.142, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[IW + 0.04, D]} /></mesh>
        {/* clear left side */}
        <mesh material={M.glass} position={[-FW + 0.01, FH / 2, (FZ0 + FZ1) / 2]} renderOrder={5}><boxGeometry args={[0.02, FH - 0.02, D]} /></mesh>
        <lineSegments geometry={trimGeo} material={M.trim} position={[0, FH / 2 + 0.02, (FZ0 + FZ1) / 2]} />
        {/* shelves and food */}
        <mesh material={M.shelf} position={[0, SHELF - 0.006, 0]} renderOrder={3}><boxGeometry args={[IW, 0.012, D - 0.08]} /></mesh>
        <mesh material={M.shelf} position={[0, 0.5, 0]} renderOrder={3}><boxGeometry args={[IW, 0.012, D - 0.08]} /></mesh>
        <mesh geometry={G.milk} material={M.milk} position={[MILK.x, SHELF, MILK.z]} />
        <mesh material={M.cap} position={[MILK.x, SHELF + 0.26, MILK.z]}><cylinderGeometry args={[0.026, 0.026, 0.025, 24]} /></mesh>
        <mesh geometry={G.apple} material={M.apple} position={[APPLE.x, SHELF + 0.05, APPLE.z]} />
        <mesh material={M.cheese} position={[0.02, SHELF + 0.035, 0.12]} rotation={[0, 0.5, 0]}><cylinderGeometry args={[0.07, 0.07, 0.07, 3, 1, false, 0, Math.PI * 0.6]} /></mesh>
        <mesh material={M.bowl} position={[-0.1, 0.55, 0.02]}><sphereGeometry args={[0.1, 32, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /></mesh>
        <mesh material={M.apple} position={[0.2, 0.545, -0.05]} geometry={G.apple} scale={0.85} />
        {/* the door: clear, hinged on the right, gold handle */}
        <group position={[FW, 0, FZ1]} rotation={[0, door * 1.3, 0]}>
          <mesh material={M.glass} position={[-FW, FH / 2 + 0.02, -0.015]} renderOrder={6}><boxGeometry args={[FW * 2, FH - 0.12, 0.03]} /></mesh>
          <lineSegments geometry={doorTrim} material={M.trim} position={[-FW, FH / 2 + 0.02, -0.015]} />
        </group>
      </group>
      {/* the loop */}
      <mesh geometry={G.evap} material={M.evapM} />
      <mesh geometry={G.suction} material={M.copper} />
      <mesh geometry={G.disch} material={M.copper} />
      <mesh geometry={G.cond} material={M.condM} />
      <mesh geometry={G.cap} material={M.copper} />
      <primitive object={wires} />
      <group position={[COMP.x, COMP.y, COMP.z]} scale={[1 + 0.06 * squeeze * Math.max(0, Math.sin(t * 18)), 1 - 0.1 * squeeze * Math.max(0, Math.sin(t * 18)), 1]}>
        <mesh material={M.comp}><capsuleGeometry args={[0.12, 0.08, 10, 32]} /></mesh>
        <mesh material={M.gold} position={[0, -0.16, 0]}><boxGeometry args={[0.34, 0.02, 0.26]} /></mesh>
      </group>
      {compHeat > 0.01 && <sprite position={[COMP.x, COMP.y + 0.02, COMP.z]} scale={[0.75, 0.75, 1]} renderOrder={4}>
        <spriteMaterial map={dot} color={new THREE.Color('#ff7a1a').multiplyScalar(1.4 * compHeat)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
      </sprite>}
      <primitive object={beads} />
      <primitive object={motes.pts} />
      {/* stage */}
      <mesh position={[0, -0.002, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[30, 64]} />
        <meshStandardMaterial color="#140e0a" roughness={0.2} metalness={0.25} envMap={env} envMapIntensity={0.25} />
      </mesh>
      <mesh position={[0, 0.001, -0.1]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[1.9, 1.7]} />
        <meshBasicMaterial map={shadowTex} transparent depthWrite={false} />
      </mesh>
      <points geometry={bokeh} rotation={[0, t * 0.01, 0]}>
        <pointsMaterial map={dot} size={0.9} color="#7a4a14" transparent opacity={0.5} depthWrite={false} blending={THREE.AdditiveBlending} />
      </points>
    </>
  );
};
