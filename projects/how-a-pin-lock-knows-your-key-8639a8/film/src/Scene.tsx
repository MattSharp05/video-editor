import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, FOV} from './cam';
import {T, ramp} from './timeline';
import {R, PX0, PX1, CH, XS, PIN_R, L, PROF_OK, PROF_BAD, keyX, wrongX, plugRot, pinAt, flick} from './lock';

const W0 = -1.68, W1 = PX1, TOPY = 2.25, BOT = -0.98, GAP = 0.015, CW = 0.125, DZ = 0.9;
const extrude = (s: THREE.Shape, depth: number) => {
  const g = new THREE.ExtrudeGeometry(s, {depth, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 2, curveSegments: 24});
  g.translate(0, 0, -depth / 2); return g;
};
// clear acrylic housing in two pieces: the top block with the five chambers, and the shell under and behind the plug
const bibleGeo = () => {
  const s = new THREE.Shape(); s.moveTo(W0, R + GAP);
  XS.forEach((x) => { s.lineTo(x - CW, R + GAP); s.lineTo(x - CW, CH); s.lineTo(x + CW, CH); s.lineTo(x + CW, R + GAP); });
  s.lineTo(W1, R + GAP); s.lineTo(W1, TOPY); s.lineTo(W0, TOPY); s.closePath(); return extrude(s, DZ);
};
const shellGeo = () => {
  const s = new THREE.Shape(); s.moveTo(W0, BOT); s.lineTo(W1, BOT); s.lineTo(W1, -R - GAP); s.lineTo(PX0 - GAP, -R - GAP);
  s.lineTo(PX0 - GAP, R + GAP - 0.001); s.lineTo(W0, R + GAP - 0.001); s.closePath(); return extrude(s, DZ);
};
// a key: blade profile + bow with a hole, in key-local u (tip -1.45, shoulder 1.5)
const keyGeo = (prof: [number, number][]) => {
  const s = new THREE.Shape(); s.moveTo(-1.45, -0.48); s.lineTo(1.5, -0.48); s.lineTo(1.5, -0.8);
  s.quadraticCurveTo(1.5, -0.9, 1.62, -0.92); s.lineTo(2.7, -0.92); s.quadraticCurveTo(2.9, -0.92, 2.9, -0.7);
  s.lineTo(2.9, 0.52); s.quadraticCurveTo(2.9, 0.74, 2.7, 0.74); s.lineTo(1.62, 0.74); s.quadraticCurveTo(1.5, 0.72, 1.5, 0.62);
  for (let i = prof.length - 1; i >= 0; i--) s.lineTo(prof[i][0], prof[i][1]);
  s.closePath();
  const h = new THREE.Path(); h.absarc(2.5, -0.09, 0.19, 0, Math.PI * 2, true); s.holes.push(h);
  const g = new THREE.ExtrudeGeometry(s, {depth: 0.09, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 2, curveSegments: 20});
  g.translate(0, 0, -0.045); return g;
};
// the brass face of the plug with its keyway
const faceGeo = () => {
  const s = new THREE.Shape(); s.absarc(0, 0, R, 0, Math.PI * 2, false);
  const h = new THREE.Path(); h.moveTo(-0.075, -0.52); h.lineTo(0.075, -0.52); h.lineTo(0.075, 0.36); h.lineTo(-0.075, 0.36); h.closePath(); s.holes.push(h);
  const g = new THREE.ExtrudeGeometry(s, {depth: 0.06, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.015, bevelSegments: 2, curveSegments: 48});
  g.rotateY(Math.PI / 2); return g; // local z -> +x; the keyway runs along y, the key's flat in the x-y plane... (face normal +x)
};
// a pin of unit height with chamfered ends
const pinGeo = (chamfer: number, round: boolean) => {
  const pts: THREE.Vector2[] = [new THREE.Vector2(0, 0)];
  if (round) for (let k = 0; k <= 6; k++) { const a = (k / 6) * Math.PI / 2; pts.push(new THREE.Vector2(PIN_R * Math.sin(a), chamfer * (1 - Math.cos(a)))); }
  else pts.push(new THREE.Vector2(PIN_R - chamfer * 0.5, 0), new THREE.Vector2(PIN_R, chamfer * 0.5));
  pts.push(new THREE.Vector2(PIN_R, 1 - chamfer * 0.5), new THREE.Vector2(PIN_R - chamfer * 0.5, 1), new THREE.Vector2(0, 1));
  return new THREE.LatheGeometry(pts, 40);
};
const springGeo = () => {
  const turns = 8, pts: THREE.Vector3[] = [];
  for (let i = 0; i <= turns * 32; i++) { const a = (i / 32) * Math.PI * 2; pts.push(new THREE.Vector3(0.085 * Math.cos(a), i / (turns * 32), 0.085 * Math.sin(a))); }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), turns * 48, 0.016, 8, false);
};
const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.45)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const shadowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(64, 64, 4, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,0.85)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();

const NK = 140;
export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const g = useMemo(() => ({bible: bibleGeo(), shell: shellGeo(), key: keyGeo(PROF_OK), bad: keyGeo(PROF_BAD), face: faceGeo(),
    kpin: pinGeo(0.06, true), dpin: pinGeo(0.04, false), spring: springGeo()}), []);
  const M = useMemo(() => ({
    acrylic: new THREE.MeshPhysicalMaterial({color: '#cfe0ea', roughness: 0.06, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.04, transparent: true, opacity: 0.2,
      envMap: env, envMapIntensity: 1.3, depthWrite: false, side: THREE.DoubleSide}),
    plug: new THREE.MeshPhysicalMaterial({color: '#ffcf8a', roughness: 0.08, clearcoat: 1, transparent: true, opacity: 0.24, envMap: env, envMapIntensity: 1.1, depthWrite: false, side: THREE.DoubleSide}),
    brass: new THREE.MeshPhysicalMaterial({color: '#d9a441', metalness: 1, roughness: 0.3, clearcoat: 0.4, envMap: env, envMapIntensity: 1.0}),
    keyM: new THREE.MeshPhysicalMaterial({color: '#c4923a', metalness: 1, roughness: 0.38, clearcoat: 0.3, envMap: env, envMapIntensity: 0.7}),
    steel: new THREE.MeshPhysicalMaterial({color: '#b8c2cc', metalness: 1, roughness: 0.2, envMap: env, envMapIntensity: 1.1}),
    spring: new THREE.MeshPhysicalMaterial({color: '#9aa6b2', metalness: 1, roughness: 0.3, envMap: env, envMapIntensity: 1.0}),
    nickel: new THREE.MeshPhysicalMaterial({color: '#6f7880', metalness: 1, roughness: 0.34, envMap: env, envMapIntensity: 0.6}),
    field: new THREE.MeshPhysicalMaterial({color: '#a87a30', metalness: 1, roughness: 0.35, envMap: env, envMapIntensity: 0.5}),
  }), [env]);
  const kpinM = useMemo(() => XS.map(() => M.brass.clone()), [M]);
  const dpinM = useMemo(() => XS.map(() => M.steel.clone()), [M]);
  const field = useMemo(() => {
    const m = new THREE.InstancedMesh(g.key, M.field, NK);
    const P = Array.from({length: NK}, (_, i) => ({
      x: (random(`kx${i}`) - 0.5) * 22, y: -0.6 + random(`ky${i}`) * 6.5, z: -5 - random(`kz${i}`) * 16,
      rx: (random(`ka${i}`) - 0.5) * 1.2, ry: (random(`kb${i}`) - 0.5) * 2.4, rz: (random(`kc${i}`) - 0.5) * 3, d: random(`kd${i}`)}));
    return {m, P};
  }, [g, M]);
  const bokeh = useMemo(() => { const P: number[] = [];
    for (let i = 0; i < 70; i++) P.push((random(`bx${i}`) - 0.5) * 30, -1 + random(`by${i}`) * 12, -9 - random(`bz${i}`) * 12);
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return geo; }, []);

  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.05; pc.far = 100; pc.updateProjectionMatrix();
  scene.background = new THREE.Color('#0b0806'); scene.fog = new THREE.Fog('#0b0806', 14, 34);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;

  const rot = plugRot(t), kx = keyX(t), wx = wrongX(t);
  const pins = XS.map((_, i) => pinAt(t, i));
  // states: l02 the drivers that block flash; l04 bottom pins glow one by one; l06 the gaps; l08 the wrong pins in red
  const block = ramp(t, T.block - 0.1, T.block + 0.2) * (1 - ramp(t, T.stack - 0.4, T.stack));
  const shear = ramp(t, T.shear - 0.15, T.shear + 0.5) * (1 - ramp(t, T.wrong - 0.5, T.wrong - 0.1));
  const shearAgain = ramp(t, T.high - 0.2, T.high + 0.2) * (1 - ramp(t, T.five - 0.3, T.five + 0.1));
  const gapsLit = ramp(t, T.gap + 0.3, T.gap + 0.7) * (1 - ramp(t, T.turns - 0.2, T.turns + 0.2));
  XS.forEach((_, i) => {
    const glow = ramp(t, T.bottom + 0.35 + i * 0.22, T.bottom + 0.55 + i * 0.22) * (1 - ramp(t, T.slide - 0.2, T.slide + 0.2));
    const bad = (i === 1 ? ramp(t, T.high - 0.05, T.high + 0.2) : i === 3 ? ramp(t, T.low - 0.05, T.low + 0.2) : 0) * (1 - ramp(t, T.five - 0.3, T.five));
    const fl = flick(t, i) !== 0 ? 0.6 : 0;
    kpinM[i].emissive.set(i === 1 && bad > 0 ? '#ff2a1a' : '#ff9a20'); kpinM[i].emissiveIntensity = i === 1 && bad > 0 ? 1.1 * bad : 0.9 * glow + fl;
    dpinM[i].emissive.set(i === 3 && bad > 0 ? '#ff2a1a' : '#ffd9a0'); dpinM[i].emissiveIntensity = i === 3 && bad > 0 ? 1.1 * bad : 0.35 * block;
  });
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  const grow = ramp(t, T.hundred - 0.6, T.hundred + 1.2);
  field.P.forEach((p, i) => {
    const k = ramp(grow * 1.6 - p.d * 0.6, 0, 1);
    e.set(p.rx + t * 0.05, p.ry + t * 0.08 * (p.d - 0.5), p.rz); q.setFromEuler(e); v.set(p.x, p.y + (1 - k) * 0.6, p.z); sc.setScalar(Math.max(1e-5, 0.75 * k));
    m4.compose(v, q, sc); field.m.setMatrixAt(i, m4);
  });
  field.m.instanceMatrix.needsUpdate = true;
  const pinsY = (p: {keyBot: number; keyTop: number}) => ({y: p.keyBot, h: p.keyTop - p.keyBot});
  return (
    <>
      <hemisphereLight args={['#6c5e54', '#0b0806', 0.55]} />
      <directionalLight position={[-4, 5, 5]} intensity={2.2} color="#ffd29a" />
      <directionalLight position={[5, 3, -4]} intensity={2.4} color="#ffad4a" />
      <directionalLight position={[4, 1, 6]} intensity={0.9} color="#dce6ff" />
      {/* the plug (the "cylinder"), with the key and the bottom pins riding in it */}
      <group rotation={[rot, 0, 0]}>
        <mesh position={[(PX0 + PX1) / 2, 0, 0]} rotation={[0, 0, -Math.PI / 2]} material={M.plug} renderOrder={1}>
          <cylinderGeometry args={[R, R, PX1 - PX0, 72, 1, false]} />
        </mesh>
        <mesh geometry={g.face} material={M.brass} position={[PX1, 0, 0]} />
        <mesh geometry={g.key} material={M.keyM} position={[kx, 0, 0]} />
        {wx < 50 && <mesh geometry={g.bad} material={M.nickel} position={[wx, 0, 0]} />}
        {pins.map((p, i) => { const {y, h} = pinsY(p); return <mesh key={i} geometry={g.kpin} material={kpinM[i]} position={[XS[i], y, 0]} scale={[1, Math.max(0.01, h), 1]} />; })}
      </group>
      {/* top pins and springs stay in the housing */}
      {pins.map((p, i) => (
        <React.Fragment key={i}>
          <mesh geometry={g.dpin} material={dpinM[i]} position={[XS[i], p.drvBot, 0]} scale={[1, p.drvTop - p.drvBot, 1]} />
          <mesh geometry={g.spring} material={M.spring} position={[XS[i], p.drvTop, 0]} scale={[1, Math.max(0.05, CH - p.drvTop), 1]} />
        </React.Fragment>
      ))}
      <mesh geometry={g.bible} material={M.acrylic} renderOrder={2} />
      <mesh geometry={g.shell} material={M.acrylic} renderOrder={2} />
      {/* the shear line: where plug meets housing */}
      {(shear + shearAgain) > 0.01 && (
        <>
          <mesh position={[PX0 + (PX1 - PX0) * 0.5 * Math.min(1, ramp(t, T.shear - 0.15, T.shear + 0.5) + shearAgain), R, 0.47]} scale={[(PX1 - PX0) * Math.min(1, ramp(t, T.shear - 0.15, T.shear + 0.5) + shearAgain), 1, 1]}>
            <boxGeometry args={[1, 0.022, 0.022]} />
            <meshBasicMaterial color={new THREE.Color('#ffb347').multiplyScalar(2.2)} toneMapped={false} transparent opacity={Math.max(shear, shearAgain)} />
          </mesh>
          <mesh position={[(PX0 + PX1) / 2, R, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={3}>
            <planeGeometry args={[PX1 - PX0, 0.94]} />
            <meshBasicMaterial color="#ffa030" transparent opacity={0.16 * Math.max(shear, shearAgain)} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} side={THREE.DoubleSide} />
          </mesh>
        </>
      )}
      {gapsLit > 0.01 && XS.map((x, i) => (
        <sprite key={i} position={[x, pins[i].keyTop, 0.14]} scale={[0.42 * gapsLit, 0.42 * gapsLit, 1]} renderOrder={4}>
          <spriteMaterial map={dot} color={new THREE.Color('#ffb347').multiplyScalar(1.6)} transparent depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </sprite>
      ))}
      {/* stage */}
      <mesh position={[0, BOT - 0.03, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[40, 64]} />
        <meshStandardMaterial color="#140e0a" roughness={0.22} metalness={0.2} envMap={env} envMapIntensity={0.25} />
      </mesh>
      <mesh position={[0, BOT - 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[5.5, 2.6]} />
        <meshBasicMaterial map={shadowTex} transparent depthWrite={false} />
      </mesh>
      <primitive object={field.m} />
      <points geometry={bokeh} position={[t * 0.04, 0, 0]}>
        <pointsMaterial map={dot} size={0.9} color="#7a4a14" transparent opacity={0.5} depthWrite={false} blending={THREE.AdditiveBlending} />
      </points>
    </>
  );
};
