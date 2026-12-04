import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, fovAt, shotOf} from './cam';
import {makeToilet, spiralTex} from './toilet';
import {T, ramp} from './timeline';
import {G, G_R, X2, PAIR_DX, TILT, MINI_N, MINI_S, ll, globeYaw, heroSpin, pairSpin, miniSpin} from './world';

const AMBER = new THREE.Color('#ffb347'), RED = new THREE.Color('#ff6b4a'), GOLD = new THREE.Color('#ffd27a');
const cloudTex = spiralTex(4, '255,248,236');

// an arrow arc round the globe's axis (Earth spins west to east)
const spinArrow = (mat: THREE.Material) => {
  const g = new THREE.Group();
  const arc = new THREE.Mesh(new THREE.TorusGeometry(1, 0.03, 8, 96, Math.PI * 0.9), mat); g.add(arc);
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.22, 16), mat);
  const a = Math.PI * 0.9; head.position.set(Math.cos(a), Math.sin(a), 0); head.rotation.z = a; g.add(head);
  return g;
};

export const Scene: React.FC<{t: number; earth: THREE.Texture}> = ({t, earth}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const hero = useMemo(() => makeToilet(env, 'h'), [env]);
  const pairL = useMemo(() => makeToilet(env, 'l'), [env]);
  const pairR = useMemo(() => makeToilet(env, 'r'), [env]);
  const miniN = useMemo(() => makeToilet(env, 'n'), [env]);
  const miniS = useMemo(() => makeToilet(env, 's'), [env]);
  const arrowMat = useMemo(() => new THREE.MeshBasicMaterial({color: AMBER.clone().multiplyScalar(1.3), toneMapped: false, transparent: true}), []);
  const arrow = useMemo(() => spinArrow(arrowMat), [arrowMat]);
  const gold = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#d9a24a', metalness: 1, roughness: 0.22, envMap: env, envMapIntensity: 1.3}), [env]);

  const shot = shotOf(t);
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = fovAt(t); pc.near = 0.02; pc.far = 300; pc.updateProjectionMatrix();
  const onGlobe = shot === 'B', onPair = shot === 'D', onHero = !onGlobe && !onPair;
  const bg = new THREE.Color(onGlobe ? '#07060a' : '#0b0706');
  scene.background = bg; scene.fog = new THREE.Fog(bg, onGlobe ? 20 : 3, onGlobe ? 40 : 7);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = onGlobe ? 1.1 : shot === 'C' ? 0.45 : 0.55;

  // hero toilet: arrow ring in the hook and the end; jets in the rim close-up
  hero.group.visible = onHero;
  hero.update(heroSpin(t), t, {
    arrow: shot === 'A' ? ramp(t, 0.5, 1.0) : shot === 'C' ? ramp(t, T.angle, T.angle + 0.4) : shot === 'E' ? 1 : 0,
    jets: shot === 'C' ? ramp(t, T.shoot - 0.1, T.shoot + 0.25) : shot === 'E' ? 0 : 0,
  });
  // the pair: both counterclockwise, both amber
  [pairL, pairR].forEach((p, i) => {
    p.group.visible = onPair; p.group.position.set(X2.x + (i ? PAIR_DX : -PAIR_DX), 0, 0); p.group.scale.setScalar(0.82);
    p.update(pairSpin(t) + i * 0.4, t, {arrow: ramp(t, T.same + 0.2, T.same + 0.6), arrowK: 1.5, arrowY: 0.44});
  });

  // globe group: tilt, then the day's spin
  const yaw = globeYaw(t);
  const placeMini = (m: typeof miniN, lat: number, lon: number) => {
    // stand on the surface, front turned toward the camera (in the globe's spinning frame)
    const n = ll(lat, lon), cam = new THREE.Vector3(0, 0, 1).applyAxisAngle(new THREE.Vector3(0, 0, 1), -TILT).applyAxisAngle(new THREE.Vector3(0, 1, 0), -yaw);
    const f = cam.clone().sub(n.clone().multiplyScalar(cam.dot(n))).normalize(), x = new THREE.Vector3().crossVectors(n, f);
    m.group.position.copy(n.clone().multiplyScalar(G_R * 0.995)); m.group.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, n, f)); m.group.scale.setScalar(0.42);
  };
  placeMini(miniN, MINI_N.lat, MINI_N.lon); placeMini(miniS, MINI_S.lat, MINI_S.lon);
  const myth = ramp(t, T.other - 0.1, T.other + 0.3) * (1 - ramp(t, T.real - 0.3, T.real));
  const miniK = 1 - ramp(t, T.real - 0.3, T.real);
  miniN.group.visible = miniS.group.visible = onGlobe && miniK > 0.02;
  miniN.update(miniSpin(t, false), t, {arrow: myth, arrowK: 2.2, arrowY: 0.5, arrowColor: AMBER});
  miniS.update(miniSpin(t, true), t, {arrow: myth, arrowK: 2.2, arrowY: 0.5, arrowColor: RED});

  // storms: tangent spirals, north counterclockwise, south clockwise (seen from space)
  const stormK = ramp(t, T.storms - 0.15, T.storms + 0.4) * (1 - ramp(t, T.but - 0.2, T.but + 0.2));
  const storms = [{lat: 24, lon: -150, s: 1}, {lat: -20, lon: 172, s: -1}, {lat: 16, lon: -175, s: 1}, {lat: -14, lon: -150, s: -1}].map((c, i) => {
    const n = ll(c.lat, c.lon), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), n);
    const spinQ = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), c.s * 1.6 * t + i);
    const k = ramp(t, T.storms - 0.15 + i * 0.12, T.storms + 0.35 + i * 0.12) * (1 - ramp(t, T.but - 0.2, T.but + 0.2));
    // mirror the arms for the clockwise ones so they trail the turn
    return {p: n.clone().multiplyScalar(G_R * 1.012), q: q.multiply(spinQ), k, r: (i < 2 ? 0.26 : 0.17) * (0.6 + 0.4 * k), flip: c.s < 0};
  });

  // spin arrow round the axis on "Earth spins", and kept faint while the day ring runs
  const arrowK = ramp(t, T.spins - 0.1, T.spins + 0.3) * (1 - ramp(t, T.real + 0.2, T.real + 0.6));
  arrowMat.opacity = arrowK;

  return (
    <>
      <hemisphereLight args={['#6a5a52', '#0a0605', 0.45]} />
      <directionalLight position={onGlobe ? [G.x - 3, G.y + 3, 4] : [2.5, 3.5, 2.5]} intensity={onGlobe ? 3.2 : 1.6} color="#ffd9a8" />
      <directionalLight position={onGlobe ? [G.x + 4, G.y + 1, -3] : [-3, 2.2, -1.5]} intensity={onGlobe ? 1.6 : 1.8} color="#ffb25a" />
      <directionalLight position={onGlobe ? [G.x, G.y, 6] : [0.3, 1.6, 4]} intensity={onGlobe ? 1.2 : 0.35} color="#ffe8cc" />
      {onHero && <pointLight position={[0.0, 0.85, 0.25]} intensity={0.5} distance={1.6} decay={1.5} color="#ffd29a" />}

      {/* stage floor (hero and pair) */}
      {!onGlobe && <mesh rotation={[-Math.PI / 2, 0, 0]} position={[onPair ? X2.x : 0, 0, -2]}><planeGeometry args={[30, 20]} />
        <meshPhysicalMaterial color="#140d09" roughness={0.22} clearcoat={1} clearcoatRoughness={0.1} envMap={env} envMapIntensity={0.25} /></mesh>}
      {!onGlobe && <mesh position={[onPair ? X2.x : 0, 0.004, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[onPair ? 0.95 : 0.5, onPair ? 0.965 : 0.512, 96]} />
        <meshBasicMaterial color={GOLD.clone().multiplyScalar(0.6)} toneMapped={false} /></mesh>}
      <primitive object={hero.group} />
      <primitive object={pairL.group} />
      <primitive object={pairR.group} />

      {/* globe */}
      <group position={G} rotation={[0, 0, TILT]} visible={onGlobe}>
        <group rotation={[0, yaw, 0]}>
          <mesh><sphereGeometry args={[G_R, 128, 96]} />
            <meshPhysicalMaterial map={earth} roughness={0.45} clearcoat={0.35} clearcoatRoughness={0.25} envMap={env} envMapIntensity={0.18} emissive={'#ffffff'} emissiveMap={earth} emissiveIntensity={0.18} /></mesh>
          <primitive object={miniN.group} />
          <primitive object={miniS.group} />
          {storms.map((s, i) => s.k > 0.01 && <mesh key={i} position={s.p} quaternion={s.q} scale={[s.flip ? -s.r : s.r, s.r, 1]}>
            <circleGeometry args={[1, 48]} /><meshBasicMaterial map={cloudTex} transparent opacity={0.95 * s.k} depthWrite={false} side={THREE.DoubleSide} /></mesh>)}
        </group>
        {/* spin arrow: around the axis, in the equator plane, tipped toward us so it reads as a loop */}
        <group rotation={[Math.PI / 2 - 0.55, 0, 0]} scale={1.3} visible={arrowK > 0.01}>
          <group rotation={[0, 0, Math.PI * 1.05 + 0.6 * ramp(t, T.spins, T.real + 0.6)]}><primitive object={arrow} /></group>
        </group>
        {/* gold axis pin */}
        <mesh material={gold}><cylinderGeometry args={[0.012, 0.012, 2.5, 12]} /></mesh>
        {[-1, 1].map((s) => <mesh key={s} position={[0, 1.25 * s, 0]} material={gold}><sphereGeometry args={[0.03, 16, 12]} /></mesh>)}
      </group>
      {onGlobe && <Stars t={t} />}
    </>
  );
};

// a few hundred faint warm specks behind the globe
const N_S = 500;
const starGeo = (() => {
  const g = new THREE.BufferGeometry(), a = new Float32Array(N_S * 3);
  for (let i = 0; i < N_S; i++) { a[i * 3] = G.x + (random(`sx${i}`) - 0.5) * 14; a[i * 3 + 1] = G.y + (random(`sy${i}`) - 0.5) * 22; a[i * 3 + 2] = -5 - random(`sz${i}`) * 4; }
  g.setAttribute('position', new THREE.Float32BufferAttribute(a, 3)); return g;
})();
const Stars: React.FC<{t: number}> = () => <points geometry={starGeo}><pointsMaterial size={0.02} color={new THREE.Color('#ffd9a0').multiplyScalar(0.5)} transparent depthWrite={false} toneMapped={false} fog={false} /></points>;
