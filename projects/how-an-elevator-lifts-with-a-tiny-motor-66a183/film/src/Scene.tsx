import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {random} from 'remotion';
import {camAt, FOV} from './cam';
import {T, ramp} from './timeline';
import {CAR, SH, CW, FLOORS, TOPY, HITCH, NPL, PLH, PLG, SEE, CUT1, CUT2, PEOPLE, carY, cwY, carTop, personIn, seeAngle, cwDrop} from './geo';

// Visual language: amber = the car and its weight (the lead); coral = the load (people, half a full load);
// steel blue = the counterweight; green = the motor's work (the difference); red = the motor straining (no counterweight).
const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const shadowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,0.85)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const CZ = [-0.09, 0, 0.09];   // three cables per side
const NG = 40;                 // glints

const Car: React.FC<{y: number; M: Record<string, THREE.Material>; glow: number; t: number; scale?: number; people?: boolean}> = ({y, M, t, people = true}) => {
  const {w, h, d} = CAR;
  return (
    <group position={[0, y, 0]}>
      <mesh material={M.shell} position={[0, 0.06, 0]}><boxGeometry args={[w, 0.12, d]} /></mesh>
      <mesh material={M.wood} position={[0, h / 2, -d / 2 + 0.03]}><boxGeometry args={[w, h, 0.06]} /></mesh>
      <mesh material={M.side} position={[-w / 2 + 0.03, h / 2, 0]}><boxGeometry args={[0.06, h, d]} /></mesh>
      <mesh material={M.side} position={[w / 2 - 0.03, h / 2, 0]}><boxGeometry args={[0.06, h, d]} /></mesh>
      <mesh material={M.shell} position={[0, h - 0.05, 0]}><boxGeometry args={[w, 0.1, d]} /></mesh>
      <mesh material={M.lamp} position={[0, h - 0.105, 0]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[w * 0.6, d * 0.5]} /></mesh>
      {/* gold trim round the open front */}
      <mesh material={M.trim} position={[0, h - 0.02, d / 2]}><boxGeometry args={[w, 0.03, 0.03]} /></mesh>
      <mesh material={M.trim} position={[0, 0.13, d / 2]}><boxGeometry args={[w, 0.03, 0.03]} /></mesh>
      <mesh material={M.trim} position={[-w / 2, h / 2, d / 2]}><boxGeometry args={[0.03, h, 0.03]} /></mesh>
      <mesh material={M.trim} position={[w / 2, h / 2, d / 2]}><boxGeometry args={[0.03, h, 0.03]} /></mesh>
      {/* sling: stiles up the sides, crosshead on top, hitch */}
      <mesh material={M.steel} position={[-w / 2 - 0.06, (h + HITCH) / 2, 0]}><boxGeometry args={[0.08, h + HITCH, 0.16]} /></mesh>
      <mesh material={M.steel} position={[w / 2 + 0.06, (h + HITCH) / 2, 0]}><boxGeometry args={[0.08, h + HITCH, 0.16]} /></mesh>
      <mesh material={M.steel} position={[0, h + HITCH - 0.06, 0]}><boxGeometry args={[w + 0.2, 0.14, 0.2]} /></mesh>
      <mesh material={M.steel} position={[0, h + HITCH + 0.02, 0]}><boxGeometry args={[0.18, 0.06, 0.3]} /></mesh>
      <pointLight position={[0, h - 0.4, 0.1]} intensity={1.6} distance={3.2} color="#ffc27a" />
      {people && PEOPLE.map(([px, pz], i) => {
        const k = personIn(t, i); if (k <= 0) return null;
        return (
          <group key={i} position={[px, 0.12, pz + 1.3 * (1 - k)]} scale={0.9 + 0.1 * k}>
            <mesh material={M.person} position={[0, 0.72, 0]}><capsuleGeometry args={[0.16, 0.95, 6, 16]} /></mesh>
            <mesh material={M.person} position={[0, 1.42, 0]}><sphereGeometry args={[0.12, 20, 16]} /></mesh>
          </group>
        );
      })}
    </group>
  );
};

const Weight: React.FC<{M: Record<string, THREE.Material>; plates: (i: number) => THREE.Material; frame?: boolean}> = ({M, plates, frame = true}) => {
  const {w, d, h} = CW;
  return (
    <group>
      {frame && <>
        <mesh material={M.steel} position={[-w / 2 - 0.04, h / 2, 0]}><boxGeometry args={[0.06, h, 0.12]} /></mesh>
        <mesh material={M.steel} position={[w / 2 + 0.04, h / 2, 0]}><boxGeometry args={[0.06, h, 0.12]} /></mesh>
        <mesh material={M.steel} position={[0, 0.04, 0]}><boxGeometry args={[w + 0.14, 0.08, 0.14]} /></mesh>
        <mesh material={M.steel} position={[0, h - 0.05, 0]}><boxGeometry args={[w + 0.14, 0.1, 0.14]} /></mesh>
        <mesh material={M.steel} position={[0, h + 0.02, 0]}><boxGeometry args={[0.14, 0.06, 0.26]} /></mesh>
      </>}
      {Array.from({length: NPL}, (_, i) => (
        <mesh key={i} material={plates(i)} position={[0, 0.08 + PLH / 2 + i * (PLH + PLG), 0]}><primitive object={PLATE} attach="geometry" /></mesh>
      ))}
    </group>
  );
};
const PLATE = new RoundedBoxGeometry(CW.w, PLH, CW.d, 2, 0.012);

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const M = useMemo(() => ({
    shell: new THREE.MeshPhysicalMaterial({color: '#202227', metalness: 0.6, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.08, envMap: env, envMapIntensity: 0.9}),
    side: new THREE.MeshPhysicalMaterial({color: '#1a1c21', metalness: 0.5, roughness: 0.15, clearcoat: 1, transparent: true, opacity: 0.45, envMap: env, envMapIntensity: 1.2, depthWrite: false}),
    wood: new THREE.MeshStandardMaterial({color: '#6b4426', roughness: 0.45, envMap: env, envMapIntensity: 0.5}),
    lamp: new THREE.MeshBasicMaterial({color: new THREE.Color('#ffd9a0').multiplyScalar(1.3), toneMapped: false, side: THREE.DoubleSide}),
    trim: new THREE.MeshBasicMaterial({color: new THREE.Color('#ffb347').multiplyScalar(1.1), toneMapped: false}),
    steel: new THREE.MeshPhysicalMaterial({color: '#4a4d54', metalness: 0.9, roughness: 0.35, envMap: env, envMapIntensity: 1.0}),
    cable: new THREE.MeshPhysicalMaterial({color: '#b9bcc2', metalness: 1, roughness: 0.3, envMap: env, envMapIntensity: 1.3, transparent: true, opacity: 1}),
    rail: new THREE.MeshPhysicalMaterial({color: '#3a3c42', metalness: 0.9, roughness: 0.3, envMap: env, envMapIntensity: 0.8}),
    post: new THREE.MeshPhysicalMaterial({color: '#18191d', metalness: 0.6, roughness: 0.25, clearcoat: 1, envMap: env, envMapIntensity: 0.7}),
    back: new THREE.MeshStandardMaterial({color: '#120d0a', roughness: 0.6, envMap: env, envMapIntensity: 0.2}),
    wheel: new THREE.MeshPhysicalMaterial({color: '#5a5d64', metalness: 1, roughness: 0.25, envMap: env, envMapIntensity: 1.2}),
    motor: new THREE.MeshPhysicalMaterial({color: '#23262c', metalness: 0.7, roughness: 0.3, clearcoat: 1, envMap: env, envMapIntensity: 1.0, emissive: new THREE.Color('#6CFFA8'), emissiveIntensity: 0}),
    band: new THREE.MeshBasicMaterial({color: new THREE.Color('#6CFFA8'), toneMapped: false}),
    plateA: new THREE.MeshPhysicalMaterial({color: '#4f6f92', metalness: 0.85, roughness: 0.3, clearcoat: 0.6, envMap: env, envMapIntensity: 1.1, emissive: new THREE.Color('#ffb347'), emissiveIntensity: 0, transparent: true, opacity: 1}),
    plateB: new THREE.MeshPhysicalMaterial({color: '#4f6f92', metalness: 0.85, roughness: 0.3, clearcoat: 0.6, envMap: env, envMapIntensity: 1.1, emissive: new THREE.Color('#ff7a5c'), emissiveIntensity: 0, transparent: true, opacity: 1}),
    person: new THREE.MeshPhysicalMaterial({color: '#8a7a6c', roughness: 0.5, clearcoat: 0.3, envMap: env, envMapIntensity: 0.6, emissive: new THREE.Color('#ff7a5c'), emissiveIntensity: 0}),
    plank: new THREE.MeshPhysicalMaterial({color: '#7a5130', roughness: 0.4, clearcoat: 0.6, envMap: env, envMapIntensity: 0.6}),
  }), [env]);
  const G = useMemo(() => ({
    arc: new THREE.TorusGeometry(SH.r, 0.022, 8, 64, Math.PI),
    cyl: new THREE.CylinderGeometry(0.022, 0.022, 1, 8),
    ring: new THREE.EdgesGeometry(new THREE.BoxGeometry(2.9, 0.12, 2.1)),
  }), []);
  const glints = useMemo(() => {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(NG * 3), 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(NG * 3), 3));
    const p = new THREE.Points(geo, new THREE.PointsMaterial({map: dot, size: 0.28, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false}));
    p.frustumCulled = false; return p;
  }, []);
  const bokeh = useMemo(() => { const P: number[] = [];
    for (let i = 0; i < 90; i++) { const a = random(`ba${i}`) * Math.PI * 2, r = 9 + random(`br${i}`) * 14; P.push(Math.cos(a) * r, random(`by${i}`) * 18, Math.sin(a) * r - 8); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return geo; }, []);
  const bokeh2 = useMemo(() => { const P: number[] = [];
    for (let i = 0; i < 50; i++) { const a = random(`sa${i}`) * Math.PI * 2, r = 5 + random(`sr${i}`) * 8; P.push(SEE.x + Math.cos(a) * r, random(`sy${i}`) * 6, Math.sin(a) * r - 6); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return geo; }, []);

  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.05; pc.far = 200; pc.updateProjectionMatrix();
  scene.background = new THREE.Color('#0b0806'); scene.fog = new THREE.Fog('#0b0806', 30, 70);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;

  const inSee = t >= CUT1() && t < CUT2();
  const cy = carY(t), wy = cwY(t), ct = carTop(t);
  // the counterweight is gone in the last line ("Without the counterweight")
  const gone = t < CUT2() ? 0 : ramp(t, T.without + 0.1, T.without + 0.9);
  // motor: green while it works the difference, red once it has to lift everything
  const work = t < CUT2() ? 0.8 * ramp(t, T.motor0 - 0.2, T.motor0 + 0.4) * (1 - ramp(t, T.car, T.car + 0.6)) : ramp(t, T.motor - 0.2, T.motor + 0.4);
  const strain = gone;
  const mcol = new THREE.Color('#6CFFA8').lerp(new THREE.Color('#FF4A3A'), strain);
  const mot = M.motor as THREE.MeshPhysicalMaterial; mot.emissive.copy(mcol); mot.emissiveIntensity = 0.08 + 0.35 * Math.max(work, strain) * (1 + 0.25 * strain * Math.sin(t * 40));
  const band = M.band as THREE.MeshBasicMaterial; band.color.copy(mcol).multiplyScalar(0.25 + 1.2 * Math.max(work, strain));
  // plates: "as much as the car" lights the lower ten amber, "plus about half a full load" the top five coral
  const pa = M.plateA as THREE.MeshPhysicalMaterial, pb = M.plateB as THREE.MeshPhysicalMaterial;
  const fillA = t < CUT1() ? ramp(t, T.weighs + 0.2, T.weighs + 1.2) : 0, fillB = t < CUT1() ? ramp(t, T.half + 0.1, T.half + 0.9) : 0;
  const offA = fillA * (1 - ramp(t, CUT1() - 0.4, CUT1())), offB = fillB * (1 - ramp(t, CUT1() - 0.4, CUT1()));
  pa.color.set('#4f6f92').lerp(new THREE.Color('#5a3208'), offA); pb.color.set('#4f6f92').lerp(new THREE.Color('#5a1a10'), offB);
  pa.emissiveIntensity = 0.3 * offA; pb.emissiveIntensity = 0.32 * offB;
  pa.opacity = pb.opacity = 1 - 0.85 * gone; pa.depthWrite = pb.depthWrite = gone < 0.5;
  (M.person as THREE.MeshPhysicalMaterial).emissiveIntensity = t < CUT2() ? 0 : 0.35 * ramp(t, T.now, T.now + 0.4) * (1 - ramp(t, T.motor, T.motor + 0.6));
  (M.cable as THREE.MeshPhysicalMaterial).opacity = 1;

  // glints: travel up the car's cables (l02), over the wheel and down to the counterweight (l03)
  const ga = glints.geometry.attributes.position as THREE.BufferAttribute, gc = glints.geometry.attributes.color as THREE.BufferAttribute;
  const L1 = SH.y - ct, L2 = Math.PI * SH.r, L3 = SH.y - (wy + CW.h + 0.05);
  const travel = t < CUT1() ? Math.max(0, (t - T.cables) / (T.cw + 0.3 - T.cables)) : -1;
  const v = new THREE.Vector3(), gcol = new THREE.Color('#ffd28a');
  for (let i = 0; i < NG; i++) {
    const z = CZ[i % 3], u = travel - (Math.floor(i / 3) * 0.022);
    let b = travel >= 0 && u > 0 && u < 1 ? Math.sin(Math.PI * Math.min(1, (Math.floor(i / 3) + 1) / 14)) : 0;
    const s = Math.max(0, Math.min(1, u)) * (L1 + L2 + L3);
    if (s < L1) v.set(SH.x - SH.r, ct + s, z);
    else if (s < L1 + L2) { const a = Math.PI - (s - L1) / SH.r; v.set(SH.x + Math.cos(a) * SH.r, SH.y + Math.sin(a) * SH.r, z); }
    else v.set(SH.x + SH.r, SH.y - (s - L1 - L2), z);
    b *= 1 - ramp(t, T.weighs, T.weighs + 0.4);
    ga.setXYZ(i, v.x, v.y, v.z); gc.setXYZ(i, gcol.r * b, gcol.g * b, gcol.b * b);
  }
  ga.needsUpdate = true; gc.needsUpdate = true;

  const rot = -cy / SH.r;   // wheel turns with the cable (no slip)
  const SY = TOPY + 0.12 + 0.35;
  // seesaw
  const ang = seeAngle(t), drop = cwDrop(t);
  const PL = 4.2, PIV = 0.8;
  return (
    <>
      <hemisphereLight args={['#6c5e54', '#0b0806', 0.8]} />
      <directionalLight position={[-6, 12, 10]} intensity={2.0} color="#ffd29a" />
      <directionalLight position={[6, 8, -8]} intensity={2.2} color="#ffad4a" />
      <directionalLight position={[8, 4, 12]} intensity={0.8} color="#dce6ff" />
      {!inSee && <>
        {/* shaft: four corner posts, landing rings with gold edges, a dark back wall, guide rails */}
        {[[-1.45, -1.05], [1.45, -1.05], [-1.45, 1.05], [1.45, 1.05]].map(([x, z], i) => <mesh key={i} material={M.post} position={[x, TOPY / 2, z]}><boxGeometry args={[0.1, TOPY, 0.1]} /></mesh>)}
        {FLOORS.map((y, i) => <lineSegments key={i} geometry={G.ring} position={[0, y, 0]}><lineBasicMaterial color={new THREE.Color('#ffb347')} transparent opacity={0.55} toneMapped={false} /></lineSegments>)}
        {FLOORS.map((y, i) => <mesh key={`s${i}`} material={M.shell} position={[0, y - 0.08, -1.25]}><boxGeometry args={[3.1, 0.16, 0.3]} /></mesh>)}
        <mesh material={M.back} position={[0, TOPY / 2, -1.12]}><boxGeometry args={[2.9, TOPY, 0.04]} /></mesh>
        <mesh material={M.rail} position={[CAR.x - CAR.w / 2 - 0.13, TOPY / 2, 0]}><boxGeometry args={[0.06, TOPY, 0.1]} /></mesh>
        <mesh material={M.rail} position={[CAR.x + CAR.w / 2 + 0.13, TOPY / 2, 0]}><boxGeometry args={[0.06, TOPY, 0.1]} /></mesh>
        <mesh material={M.rail} position={[CW.x + CW.w / 2 + 0.11, TOPY / 2, 0]}><boxGeometry args={[0.04, TOPY, 0.08]} /></mesh>
        {/* machine bed, drive wheel and the small motor behind it */}
        <mesh material={M.shell} position={[0, TOPY + 0.06, 0]}><boxGeometry args={[3.0, 0.12, 2.2]} /></mesh>
        <lineSegments geometry={G.ring} position={[0, TOPY + 0.06, 0]} scale={[1.03, 1, 1.05]}><lineBasicMaterial color={new THREE.Color('#ffb347')} transparent opacity={0.8} toneMapped={false} /></lineSegments>
        <mesh material={M.steel} position={[SH.x, (SY + SH.y) / 2 - 0.1, 0.26]}><boxGeometry args={[0.16, SH.y - SY + 0.4, 0.1]} /></mesh>
        <group position={[SH.x, SH.y, 0]} rotation={[0, 0, rot]}>
          <mesh material={M.wheel} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[SH.r - 0.03, SH.r - 0.03, 0.3, 48]} /></mesh>
          <mesh material={M.steel} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[SH.r * 0.35, SH.r * 0.35, 0.34, 24]} /></mesh>
          {[0, 1, 2, 3, 4, 5].map((i) => <mesh key={i} material={M.post} rotation={[0, 0, (i * Math.PI) / 3]} position={[0, 0, 0.155]}><boxGeometry args={[SH.r * 1.6, 0.06, 0.01]} /></mesh>)}
        </group>
        <mesh material={M.steel} position={[SH.x, SH.y, -0.3]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.07, 0.07, 0.5, 16]} /></mesh>
        <group position={[SH.x, SH.y - 0.05, -0.78]}>
          <mesh material={M.motor} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.36, 0.36, 0.62, 32]} /></mesh>
          {[-0.18, 0, 0.18].map((z) => <mesh key={z} material={M.band} position={[0, 0, z]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.372, 0.372, 0.035, 32]} /></mesh>)}
          <mesh material={M.post} position={[0, -(SH.y - 0.05 - TOPY - 0.12) / 2 - 0.18, 0]}><boxGeometry args={[0.6, SH.y - 0.05 - TOPY - 0.12 - 0.36 + 0.36, 0.5]} /></mesh>
        </group>
        {/* cables: car side, over the wheel, counterweight side */}
        {CZ.map((z) => <mesh key={`a${z}`} geometry={G.cyl} material={M.cable} position={[SH.x - SH.r, (SH.y + ct) / 2, z]} scale={[1, SH.y - ct, 1]} />)}
        {CZ.map((z) => <mesh key={`b${z}`} geometry={G.arc} material={M.cable} position={[SH.x, SH.y, z]} />)}
        {gone < 0.98 && CZ.map((z) => <mesh key={`c${z}`} geometry={G.cyl} material={M.cable} position={[SH.x + SH.r, (SH.y + wy + CW.h) / 2, z]} scale={[1 - gone, SH.y - wy - CW.h, 1 - gone]} />)}
        <group position={[CAR.x, cy, 0]}><Car y={0} M={M} glow={0} t={t} /></group>
        {gone < 0.99 && <group position={[CW.x, wy, 0]}><Weight M={M} plates={(i) => (i < 10 ? M.plateA : M.plateB)} /></group>}
        <primitive object={glints} />
        <mesh position={[0, 0.002, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[4.2, 3.4]} /><meshBasicMaterial map={shadowTex} transparent depthWrite={false} /></mesh>
        <points geometry={bokeh} rotation={[0, t * 0.01, 0]}><pointsMaterial map={dot} size={1.1} color="#7a4a14" transparent opacity={0.5} depthWrite={false} blending={THREE.AdditiveBlending} /></points>
      </>}
      {inSee && <group position={SEE}>
        {/* a seesaw: the car on one end, the counterweight lands on the other */}
        <mesh material={M.steel} position={[0, PIV / 2, 0]}><cylinderGeometry args={[0.08, 0.5, PIV, 3]} /></mesh>
        <group position={[0, PIV + 0.05, 0]} rotation={[0, 0, ang]}>
          <mesh material={M.plank}><boxGeometry args={[PL, 0.1, 0.6]} /></mesh>
          <mesh material={M.trim} position={[0, 0.055, 0.3]}><boxGeometry args={[PL, 0.02, 0.02]} /></mesh>
          <group position={[-PL / 2 + 0.5, 0.05, 0]} scale={0.48}><Car y={0} M={M} glow={0} t={0} people={false} /></group>
          <group position={[PL / 2 - 0.5, 0.05 + drop, 0]} scale={[1.2, 0.62, 1.4]}><Weight M={M} plates={() => M.plateA} /></group>
        </group>
        <mesh position={[0, 0.003, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[5.5, 2.2]} /><meshBasicMaterial map={shadowTex} transparent depthWrite={false} /></mesh>
        <points geometry={bokeh2} position={[-SEE.x, 0, 0]}><pointsMaterial map={dot} size={0.7} color="#7a4a14" transparent opacity={0.5} depthWrite={false} blending={THREE.AdditiveBlending} /></points>
      </group>}
      <mesh position={[0, -0.001, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[120, 64]} />
        <meshStandardMaterial color="#140e0a" roughness={0.22} metalness={0.25} envMap={env} envMapIntensity={0.25} />
      </mesh>
    </>
  );
};
