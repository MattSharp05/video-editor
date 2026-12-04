// A night firing range on a dark stage: a lab test barrel on a stand fires one copper bullet down the lane while an
// electromagnet beside the muzzle drops another from the same 1.5 m. Amber-gold highlights on the glossy bullets
// (refs: dark stage, amber-gold on glossy objects). Units: 1 = 1 m, x runs down the range. Bullets drawn 2x size
// (60 mm) so they read at phone size; every position and time is the real physics (timeline.ts).
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, View} from './cam';
import {T, H, TL, ramp, tauF, tauD, yAt, xFired, DROP_X, DROP_Z, shot, LANDS_D, LANDS_F} from './timeline';

const rnd = (k: string) => random(k);
const BL = 0.06, BR = 0.0078;                              // bullet length and radius (2x real)
const grainTex = (base: number, spread: number, size = 512, seed = 'g') => {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d')!; const d = g.createImageData(size, size);
  for (let i = 0; i < size * size; i++) { const v = base + (rnd(`${seed}${i}`) - 0.5) * spread; d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = 255; }
  g.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
};
const glowTex = () => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,240,200,1)'); gr.addColorStop(0.18, 'rgba(255,200,110,0.75)');
  gr.addColorStop(0.5, 'rgba(255,170,70,0.18)'); gr.addColorStop(1, 'rgba(255,150,50,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
};
const boardTex = (label: string) => {
  const c = document.createElement('canvas'); c.width = 512; c.height = 320; const g = c.getContext('2d')!;
  g.fillStyle = '#14110e'; g.fillRect(0, 0, 512, 320); g.strokeStyle = '#FFB347'; g.lineWidth = 14; g.strokeRect(10, 10, 492, 300);
  g.fillStyle = '#FFD27A'; g.font = '800 150px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(label, 256, 150);
  g.font = '700 60px sans-serif'; g.fillStyle = '#F2E6D8'; g.fillText('METRES', 256, 262);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
// copper-jacketed spitzer with a boat tail, nose along +x
const bulletGeo = () => {
  // profile from the base centre to the tip: boat tail, shank, then a tangent ogive to the point
  const pts = [new THREE.Vector2(0.0001, -BL * 0.55), new THREE.Vector2(BR * 0.8, -BL * 0.55), new THREE.Vector2(BR, -BL * 0.4), new THREE.Vector2(BR, 0)];
  const n = 18;
  for (let i = 1; i <= n; i++) { const u = i / n; pts.push(new THREE.Vector2(Math.max(0.0001, BR * Math.sqrt(1 - u * u)), BL * 0.45 * u)); }
  const g = new THREE.LatheGeometry(pts, 40); g.rotateZ(-Math.PI / 2); return g;   // lathe axis y -> nose along +x
};

export const Scene: React.FC<{t: number; view: View}> = ({t, view}) => {
  const {camera, scene, gl} = useThree();
  const R = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    const copper = new THREE.MeshPhysicalMaterial({color: '#d0874a', metalness: 1, roughness: 0.2, envMap: env, envMapIntensity: 1.3, clearcoat: 0.6, clearcoatRoughness: 0.15});
    const steel = new THREE.MeshPhysicalMaterial({color: '#4a4d52', metalness: 0.9, roughness: 0.32, envMap: env, envMapIntensity: 0.9, clearcoat: 0.4});
    const dark = new THREE.MeshStandardMaterial({color: '#1c1b1a', metalness: 0.5, roughness: 0.5, envMap: env, envMapIntensity: 0.5});
    const goldM = new THREE.MeshPhysicalMaterial({color: '#e0a640', metalness: 1, roughness: 0.25, envMap: env, envMapIntensity: 1.2});
    const floorM = new THREE.MeshStandardMaterial({color: '#3a3631', roughness: 0.82, metalness: 0.0, bumpMap: grainTex(128, 140, 512, 'f'), bumpScale: 1.2});
    floorM.bumpMap!.repeat.set(1200, 60);
    const berm = new THREE.PlaneGeometry(1400, 14, 700, 6); berm.rotateX(-Math.PI / 2);
    { const p = berm.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), u = (z + 7) / 14;
        p.setY(i, (1 - u) * (3.2 + 0.6 * Math.sin(x * 0.05) + 0.3 * Math.sin(x * 0.31 + 1))); } berm.computeVertexNormals(); }
    const bermM = new THREE.MeshStandardMaterial({color: '#2b2620', roughness: 1});
    const lampM = new THREE.MeshBasicMaterial({color: '#FFC27A'});
    const glow = glowTex();
    const glowM = new THREE.SpriteMaterial({map: glow, color: '#FFC861', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending});
    const lampGlowM = new THREE.SpriteMaterial({map: glow, color: '#FFB060', transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending});
    const ghostM = new THREE.MeshBasicMaterial({color: '#FFC861', transparent: true, opacity: 0.35, depthWrite: false});
    const trailM = new THREE.MeshBasicMaterial({color: '#FFD27A', transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending});
    const ringM = new THREE.MeshBasicMaterial({color: '#FFD27A', transparent: true, opacity: 1, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide});
    const shadowM = new THREE.MeshBasicMaterial({color: '#000000', transparent: true, opacity: 0.5, depthWrite: false});
    const boards = [100, 200, 300, 400, 500].map((d) => ({d, m: new THREE.MeshBasicMaterial({map: boardTex(String(d))})}));
    // stars over the berm
    const N = 900, sp = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) { const th = rnd(`st${i}`) * Math.PI * 0.9 + 0.05 * Math.PI, ph = rnd(`sp${i}`) * 0.6 + 0.08;
      sp[i * 3] = 900 * Math.cos(th) + 200; sp[i * 3 + 1] = 900 * Math.sin(ph); sp[i * 3 + 2] = -900 * Math.sin(th) * Math.cos(ph); }
    const stars = new THREE.BufferGeometry(); stars.setAttribute('position', new THREE.BufferAttribute(sp, 3));
    const sparks = Array.from({length: 26}, (_, i) => ({a: rnd(`ka${i}`) * Math.PI * 2, s: 0.4 + rnd(`ks${i}`) * 1.1, up: 0.4 + rnd(`ku${i}`) * 1.2}));
    const key = new THREE.DirectionalLight('#fff3e2', 2.4); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    Object.assign(key.shadow.camera, {left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 20}); key.shadow.bias = -0.0004;
    const rim = new THREE.DirectionalLight('#FFB347', 2.6);
    const NM = 500, mo = Array.from({length: NM}, (_, i) => ({x: rnd(`mx${i}`) * 14, y: 0.1 + rnd(`my${i}`) * 3, z: -3.5 + rnd(`mz${i}`) * 7, ph: rnd(`mp${i}`) * 6.28}));
    const motes = new THREE.BufferGeometry(); motes.setAttribute('position', new THREE.BufferAttribute(new Float32Array(NM * 3), 3));
    const smokeM = new THREE.SpriteMaterial({map: glow, color: '#9a8f84', transparent: true, depthWrite: false});
    const smoke = Array.from({length: 10}, (_, i) => ({vx: 0.15 + rnd(`sx${i}`) * 0.5, vy: 0.04 + rnd(`sy${i}`) * 0.12, vz: (rnd(`sz${i}`) - 0.5) * 0.2, s: 0.06 + rnd(`ss${i}`) * 0.08}));
    const glowF = glowM.clone(), glowD = glowM.clone(), glowL = [glowM.clone(), glowM.clone()], ringL = [ringM.clone(), ringM.clone()], sparkL = [trailM.clone(), trailM.clone()];
    return {glowF, glowD, glowL, ringL, sparkL, mo, motes, smokeM, smoke, key, rim, env, copper, steel, dark, goldM, floorM, berm, bermM, lampM, glowM, lampGlowM, ghostM, trailM, ringM, shadowM, boards, stars, sparks, bGeo: bulletGeo()};
  }, [gl]);

  const s = shot(t);
  const {pos, target, fov} = camAt(t, view);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = fov; pc.near = 0.02; pc.far = 2500; pc.updateProjectionMatrix();
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
  scene.background = new THREE.Color('#05070c');
  scene.fog = new THREE.Fog('#070a12', s === 'range' ? 60 : 25, s === 'range' ? 1100 : 260);

  const tau = tauF(t), td = tauD(t), y = yAt(tau), yd = yAt(td), xf = xFired(tau);
  const focusX = view === 'top' ? xf : 0;
  const fireFlash = s === 'a' ? Math.max(0, 1 - (t - T.fire) / 0.35) * (t >= T.fire ? 1 : 0) : 0;
    // landing burst: the latest landing at or before t, while both rest on the ground
  const sinceOf = (lands: number[], tb: number) => { const L = lands.filter((x) => x <= t + 1e-6).pop(); return L !== undefined && tb >= TL - 1e-4 ? t - L : -1; };
  const sinces = [sinceOf(LANDS_F(), tau), sinceOf(LANDS_D(), td)];
  // muzzle smoke: ages in the film's slow motion, frozen with the freeze
  const smokeAge = s === 'a' && t >= T.fire ? Math.min(t, T.pause) - T.fire : -1;
  const ghostO = view !== 'main' ? ramp(t, T.look + 0.2, T.look + 0.5) * (1 - ramp(t, T.half - 0.2, T.half)) : 0;
  const ghosts = [0.1, 0.2, 0.3, 0.4, 0.5].filter((g) => g <= td);
  // the fired bullet's trail: a short tracer streak, or (crane view) the whole path drawn so far
  const trailFrom = s === 'range' ? 0 : Math.max(0, tau - 0.012);
  const trailPts = Array.from({length: 24}, (_, i) => { const u = trailFrom + (tau - trailFrom) * i / 23; return new THREE.Vector3(xFired(u), yAt(u), 0); });
  const showTrail = tau > 0.002 && tau < TL + 1 && (s === 'range' || (tau < TL - 1e-4 && s !== 'end'));
  const trailR = s === 'range' ? 0.05 : 0.0035;
  const glowScale = (p: THREE.Vector3, k: number) => Math.max(0.05, p.distanceTo(pos) * k);
  const fp = new THREE.Vector3(xf, y, 0), dp = new THREE.Vector3(DROP_X, yd, DROP_Z);
  const glowK = view === 'main' ? (s === 'range' ? 0.03 : 0.012) : 0.035;
  R.key.position.set(focusX - 3, 6, 5); R.key.target.position.set(focusX, 0, 0); R.key.target.updateMatrixWorld();
  R.rim.position.set(focusX + 4, 2.5, -4); R.rim.target.position.set(focusX, 1, 0); R.rim.target.updateMatrixWorld();
  { const a = R.motes.attributes.position as THREE.BufferAttribute, c0 = (s === 'range' ? -2 : focusX) - 7;
    R.mo.forEach((m, i) => { const x = c0 + ((((m.x + 0.08 * t - c0) % 14) + 14) % 14);
      a.setXYZ(i, x, m.y + 0.05 * Math.sin(t * 0.7 + m.ph), m.z + 0.05 * Math.cos(t * 0.5 + m.ph)); });
    a.needsUpdate = true; }
  const lampXs = Array.from({length: 48}, (_, i) => -37.5 + i * 25).filter((x) => Math.abs(x - focusX) < 280 || s === 'range');

  return (
    <>
      <ambientLight intensity={0.12} />
      <hemisphereLight args={['#3a4a70', '#1a140e', 0.7]} />
      <primitive object={R.key} /><primitive object={R.key.target} /><primitive object={R.rim} /><primitive object={R.rim.target} />

      <points geometry={R.stars}><pointsMaterial color="#ffffff" size={1.4} sizeAttenuation={false} transparent opacity={0.7} fog={false} /></points>
      <mesh position={[550, 0, 0]} rotation={[-Math.PI / 2, 0, 0]} material={R.floorM} receiveShadow><planeGeometry args={[1300, 60]} /></mesh>
      <mesh geometry={R.berm} material={R.bermM} position={[550, 0, -14]} />
      {/* lane edges and 50 m ticks */}
      {[-1.4, 1.4].map((z) => <mesh key={z} position={[550, 0.003, z]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[1300, 0.05]} /><meshBasicMaterial color="#6b5132" /></mesh>)}
      {Array.from({length: 11}, (_, i) => i * 50).map((x) => <mesh key={x} position={[x, 0.004, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.08, 2.8]} /><meshBasicMaterial color={x % 100 === 0 ? '#9c7a4a' : '#4d4436'} /></mesh>)}
      {/* lamp posts behind the lane every 25 m */}
      {lampXs.map((x) => (
        <group key={x} position={[x, 0, -4.5]}>
          <mesh material={R.dark} position={[0, 1.6, 0]}><cylinderGeometry args={[0.04, 0.05, 3.2, 8]} /></mesh>
          <mesh material={R.lampM} position={[0, 3.2, 0.15]}><boxGeometry args={[0.3, 0.06, 0.2]} /></mesh>
          <sprite material={R.lampGlowM} position={[0, 3.15, 0.3]} scale={[1.6, 1.6, 1]} />
        </group>))}
      {/* distance boards */}
      {R.boards.map(({d, m}) => (
        <group key={d} position={[d, 0, -2.3]}>
          <mesh material={m} position={[0, 0.95, 0]}><planeGeometry args={[1.6, 1.0]} /></mesh>
          {[-0.6, 0.6].map((dx) => <mesh key={dx} material={R.dark} position={[dx, 0.25, -0.02]}><boxGeometry args={[0.06, 0.5, 0.06]} /></mesh>)}
          {s === 'range' && <sprite material={R.lampGlowM} position={[0, 1.4, 0.4]} scale={[14, 10, 1]} />}
        </group>))}
      {/* the test barrel on its stand */}
      <group>
        <mesh material={R.steel} castShadow position={[-0.35, H, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.02, 0.024, 0.7, 32]} /></mesh>
        <mesh material={R.goldM} position={[-0.004, H, 0]} rotation={[0, Math.PI / 2, 0]}><torusGeometry args={[0.019, 0.0035, 10, 32]} /></mesh>
        <mesh material={R.dark} castShadow position={[-0.82, H, 0]}><boxGeometry args={[0.26, 0.11, 0.1]} /></mesh>
        <mesh material={R.dark} castShadow position={[-0.45, H / 2 - 0.04, 0]}><cylinderGeometry args={[0.03, 0.035, H - 0.08, 12]} /></mesh>
        <mesh material={R.dark} castShadow position={[-0.45, 0.02, 0]}><boxGeometry args={[0.5, 0.04, 0.4]} /></mesh>
        <mesh material={R.steel} castShadow position={[-0.45, H - 0.05, 0]}><boxGeometry args={[0.1, 0.06, 0.07]} /></mesh>
      </group>
      {/* the electromagnet arm over the dropped bullet */}
      <group>
        <mesh material={R.dark} castShadow position={[DROP_X + 0.4, 0.82, DROP_Z]}><cylinderGeometry args={[0.022, 0.026, 1.64, 12]} /></mesh>
        <mesh material={R.dark} castShadow position={[DROP_X + 0.4, 0.02, DROP_Z]}><boxGeometry args={[0.3, 0.04, 0.3]} /></mesh>
        <mesh material={R.dark} castShadow position={[DROP_X + 0.2, 1.62, DROP_Z]}><boxGeometry args={[0.42, 0.025, 0.025]} /></mesh>
        <mesh material={R.steel} castShadow position={[DROP_X, H + BR + 0.017, DROP_Z]}><cylinderGeometry args={[0.013, 0.013, 0.03, 20]} /></mesh>
        <mesh material={R.goldM} position={[DROP_X, H + BR + 0.004, DROP_Z]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.013, 0.002, 8, 24]} /></mesh>
        <mesh material={R.steel} position={[DROP_X, H + BR + 0.06, DROP_Z]}><cylinderGeometry args={[0.003, 0.003, 0.08, 6]} /></mesh>
      </group>
      {/* the two bullets */}
      <mesh geometry={R.bGeo} material={R.copper} castShadow position={[fp.x + (s === 'a' && t < T.fire ? -0.04 : 0), fp.y, 0]} />
      <mesh geometry={R.bGeo} material={R.copper} castShadow position={dp.toArray()} />
      {/* glows mark each bullet at any distance; contact shadows read the height */}
      <sprite material={R.glowF} position={fp.toArray()} scale={Array(3).fill(glowScale(fp, glowK)) as [number, number, number]} material-opacity={s === 'a' ? (t < T.fire ? 0 : 0.45) : 0.95} />
      <sprite material={R.glowD} position={dp.toArray()} scale={Array(3).fill(glowScale(dp, glowK)) as [number, number, number]} material-opacity={s === 'a' ? 0 : 0.95} />
      {[fp, dp].map((p, i) => <mesh key={i} material={R.shadowM} material-opacity={0.55 * (1 - 0.6 * p.y / H)} position={[p.x, 0.006, p.z]} rotation={[-Math.PI / 2, 0, 0]} scale={[1 + p.y * 1.5, 0.45 + p.y * 0.5, 1]}><circleGeometry args={[0.045, 24]} /></mesh>)}
      {showTrail && <mesh material={R.trailM}><tubeGeometry args={[new THREE.CatmullRomCurve3(trailPts), 48, trailR, 6, false]} /></mesh>}
      {/* ghosts every 0.1 s of fall (both panels, the "same height" replay) */}
      {ghostO > 0.01 && ghosts.map((g) => (
        <group key={g}>
          <mesh geometry={R.bGeo} material={R.ghostM} material-opacity={0.45 * ghostO} position={[xFired(g), yAt(g), 0]} />
          <mesh geometry={R.bGeo} material={R.ghostM} material-opacity={0.45 * ghostO} position={[DROP_X, yAt(g), DROP_Z]} />
        </group>))}
      <points geometry={R.motes}><pointsMaterial color="#FFD9A0" size={view === 'main' ? 3 : 2.4} sizeAttenuation={false} transparent opacity={0.45} depthWrite={false} blending={THREE.AdditiveBlending} /></points>
      {smokeAge > 0 && R.smoke.map((p, i) => { const a = smokeAge * 0.9;
        return <sprite key={i} material={R.smokeM} material-opacity={0.22 * Math.max(0, 1 - a / 6)} position={[0.05 + p.vx * a, H + p.vy * a, p.vz * a]} scale={[p.s + 0.12 * a, p.s + 0.12 * a, 1]} />; })}
      {/* muzzle flash */}
      {fireFlash > 0.01 && <group position={[0.03, H, 0]}>
        <sprite material={R.glowM} scale={[0.5 * fireFlash + 0.1, 0.32 * fireFlash + 0.08, 1]} position={[0.08, 0, 0]} />
        <mesh rotation={[0, 0, -Math.PI / 2]} position={[0.09, 0, 0]} material={R.trailM} material-opacity={fireFlash}><coneGeometry args={[0.05 * fireFlash, 0.18, 16, 1, true]} /></mesh>
      </group>}
      {/* landing: a gold ring and sparks at each bullet, same frame */}
      {[new THREE.Vector3(xf, 0, 0), new THREE.Vector3(DROP_X, 0, DROP_Z)].map((p, i) => {
        const since = sinces[i]; if (since < 0 || since >= 0.9) return null;
        const k = since / 0.9, big = view === 'main' && s === 'range' ? (i === 0 ? 30 : 1) : 1;
        return (
          <group key={i} position={[p.x, 0.01, p.z]}>
            <mesh rotation={[-Math.PI / 2, 0, 0]} material={R.ringL[i]} material-opacity={1 - k} scale={[big * (0.05 + 0.4 * k), big * (0.05 + 0.4 * k), 1]}><ringGeometry args={[0.8, 1, 48]} /></mesh>
            {R.sparks.map((sp, j) => { const d = since * 0.6, yy = sp.up * d - 2.5 * d * d; if (yy < 0) return null;
              return <mesh key={j} material={R.sparkL[i]} material-opacity={1 - k} position={[Math.cos(sp.a) * sp.s * d * big, yy * big, Math.sin(sp.a) * sp.s * d * big]} scale={[big, big, big]}><sphereGeometry args={[0.0035, 6, 4]} /></mesh>; })}
            <sprite material={R.glowL[i]} material-opacity={1 - k} scale={[big * 0.25 * (1 - k * 0.5), big * 0.25 * (1 - k * 0.5), 1]} position={[0, 0.02, 0]} />
          </group>);
      })}
    </>
  );
};
