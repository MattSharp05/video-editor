// A glass tumbler on a dark glossy table, turned by a dark lab rig (stand, arm, axle, clamp ring): no hands. Amber rim
// light and dim amber bokeh behind (refs: dark stage, amber-gold on glossy objects). Units: 1 = 1 m. Water tinted blue
// so it reads; air drawn as gold specks (an illustration: real air is invisible).
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt} from './cam';
import {T, ramp, lin, shot, theta, fillAt, cardSlide, cardDip, FALL0, GH, R_TOP, R_BOT, WALL, BASE, AXY, RIM, CARD, CARD_T} from './timeline';

const rnd = (k: string) => random(k);
const L = GH - BASE;                                     // inner water column length
const rAt = (y: number) => R_BOT + (R_TOP - R_BOT) * (y + GH / 2) / GH - WALL;   // inner radius at local y
const frac = (x: number) => x - Math.floor(x);
const tri = (x: number) => Math.abs(2 * frac(x) - 1);    // 1 -> 0 -> 1
const glowTex = () => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,240,200,1)'); gr.addColorStop(0.2, 'rgba(255,200,110,0.7)');
  gr.addColorStop(0.55, 'rgba(255,170,70,0.15)'); gr.addColorStop(1, 'rgba(255,150,50,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
};
const backTex = () => {
  const c = document.createElement('canvas'); c.width = 256; c.height = 512; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(128, 300, 10, 128, 300, 300); gr.addColorStop(0, '#2a1d12'); gr.addColorStop(0.5, '#140e0a'); gr.addColorStop(1, '#060505');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 512); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const tableTex = () => {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d')!;
  g.fillStyle = '#17120e'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 260; i++) { const y = rnd(`tw${i}`) * 512; g.strokeStyle = `rgba(${60 + rnd(`tc${i}`) * 40},${40 + rnd(`td${i}`) * 25},${25},${0.08 + rnd(`ta${i}`) * 0.12})`;
    g.lineWidth = 1 + rnd(`tl${i}`) * 3; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return t;
};
const cardTex = () => {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!;
  g.fillStyle = '#efe6d6'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#d9a24a'; g.lineWidth = 10; g.strokeRect(14, 14, 228, 228);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const R = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.03).texture;
    const glassM = (side: THREE.Side, op: number) => new THREE.MeshPhysicalMaterial({color: '#f4fbff', roughness: 0.03, metalness: 0, transparent: true, opacity: op, envMap: env, envMapIntensity: 2.2,
      clearcoat: 1, clearcoatRoughness: 0.03, side, depthWrite: false, specularIntensity: 1});
    const waterM = new THREE.MeshPhysicalMaterial({color: '#3d95e0', roughness: 0.06, transparent: true, opacity: 0.5, envMap: env, envMapIntensity: 1.0, depthWrite: false, side: THREE.DoubleSide, emissive: '#0d2c4a', emissiveIntensity: 0.6});
    const surfM = new THREE.MeshPhysicalMaterial({color: '#bfe4ff', roughness: 0.03, transparent: true, opacity: 0.55, envMap: env, envMapIntensity: 2, depthWrite: false, side: THREE.DoubleSide});
    const streamM = new THREE.MeshPhysicalMaterial({color: '#4aa3ea', roughness: 0.04, transparent: true, opacity: 0.45, envMap: env, envMapIntensity: 1.8, depthWrite: false, emissive: '#123a5c', emissiveIntensity: 0.5});
    const puddleM = new THREE.MeshPhysicalMaterial({color: '#1d4a70', roughness: 0.04, transparent: true, opacity: 0.45, envMap: env, envMapIntensity: 0.5, depthWrite: false, clearcoat: 1});
    const steel = new THREE.MeshPhysicalMaterial({color: '#3a3a3e', metalness: 0.9, roughness: 0.28, envMap: env, envMapIntensity: 1.1, clearcoat: 0.5});
    const brass = new THREE.MeshPhysicalMaterial({color: '#c98f3c', metalness: 1, roughness: 0.22, envMap: env, envMapIntensity: 1.2});
    const tableM = new THREE.MeshPhysicalMaterial({map: tableTex(), roughness: 0.35, clearcoat: 0.6, clearcoatRoughness: 0.2, envMap: env, envMapIntensity: 0.12, color: '#8a7a6a'});
    const cardM = new THREE.MeshPhysicalMaterial({map: cardTex(), roughness: 0.6, envMap: env, envMapIntensity: 0.4});
    const glow = glowTex();
    const bokehM = new THREE.SpriteMaterial({map: glow, color: '#FFA94D', transparent: true, opacity: 0.22, depthWrite: false, blending: THREE.AdditiveBlending, fog: false});
    const speckM = new THREE.MeshBasicMaterial({color: '#FFD27A', transparent: true, opacity: 1, depthWrite: false, blending: THREE.AdditiveBlending});
    const flashM = new THREE.SpriteMaterial({map: glow, color: '#FFD27A', transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending});
    const skinM = new THREE.MeshBasicMaterial({color: '#7fd0ff', transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending});
    const bubbleM = new THREE.MeshPhysicalMaterial({color: '#ffffff', roughness: 0.02, transparent: true, opacity: 0.55, envMap: env, envMapIntensity: 2.5, depthWrite: false});
    const dropM = new THREE.MeshPhysicalMaterial({color: '#a9d8ff', roughness: 0.02, transparent: true, opacity: 0.75, envMap: env, envMapIntensity: 2.2, depthWrite: false});
    const bokeh = Array.from({length: 26}, (_, i) => ({x: -1.6 + rnd(`bx${i}`) * 3.2, y: 0.1 + rnd(`by${i}`) * 1.4, s: 0.08 + rnd(`bs${i}`) * 0.22, ph: rnd(`bp${i}`) * 6.28}));
    // air specks: free ones drift through a box around the set; drummers bounce between the table side and the card
    const NF = 900, ND = 220;
    const free = Array.from({length: NF}, (_, i) => {
      const d = new THREE.Vector3(rnd(`fx${i}`) - 0.5, rnd(`fy${i}`) - 0.5, rnd(`fz${i}`) - 0.5).normalize();
      return {p: new THREE.Vector3(rnd(`px${i}`), rnd(`py${i}`), rnd(`pz${i}`)), d, sp: 0.12 + rnd(`fs${i}`) * 0.25};
    });
    const drum = Array.from({length: ND}, (_, i) => { const a = rnd(`da${i}`) * 6.28, r = Math.sqrt(rnd(`dr${i}`)) * (R_TOP + 0.006);
      return {x: Math.cos(a) * r, z: Math.sin(a) * r, h: 0.03 + rnd(`dh${i}`) * 0.13, f: 0.9 + rnd(`df${i}`) * 1.6, ph: rnd(`dp${i}`)}; });
    const speckGeo = new THREE.SphereGeometry(1, 8, 6);
    const freeI = new THREE.InstancedMesh(speckGeo, speckM, NF), drumI = new THREE.InstancedMesh(speckGeo, speckM, ND);
    freeI.frustumCulled = drumI.frustumCulled = false;
    const NB = 18, bub = Array.from({length: NB}, (_, i) => ({t0: i * 0.075 + rnd(`bt${i}`) * 0.04, r: 0.002 + rnd(`br${i}`) * 0.004, dx: (rnd(`bd${i}`) - 0.5) * 0.012, w: rnd(`bw${i}`) * 6.28}));
    const NS = 70, spray = Array.from({length: NS}, (_, i) => ({a: rnd(`sa${i}`) * 6.28, v: 0.25 + rnd(`sv${i}`) * 0.6, up: 0.4 + rnd(`su${i}`) * 0.9, t0: rnd(`st${i}`) * 0.6, r: 0.0015 + rnd(`sr${i}`) * 0.003}));
    const streams = Array.from({length: 7}, (_, i) => { const a = rnd(`wa${i}`) * 6.28, r = Math.sqrt(rnd(`wr${i}`)) * 0.022; return {x: Math.cos(a) * r, z: Math.sin(a) * r, r: 0.004 + rnd(`ws${i}`) * 0.007, ph: rnd(`wp${i}`) * 6.28}; });
    const fdrops = Array.from({length: 40}, (_, i) => { const a = rnd(`fa${i}`) * 6.28, r = Math.sqrt(rnd(`fr${i}`)) * 0.03; return {x: Math.cos(a) * r, z: Math.sin(a) * r, r: 0.0015 + rnd(`fq${i}`) * 0.003, ph: rnd(`fp${i}`)}; });
    const fb = Array.from({length: 46}, (_, i) => { const a = rnd(`ea${i}`) * 6.28, r = Math.sqrt(rnd(`er${i}`)); return {a, r, sp: 0.05 + rnd(`es${i}`) * 0.09, ph: rnd(`ep${i}`), s: 0.0008 + rnd(`ez${i}`) * 0.0018}; });
    const key = new THREE.DirectionalLight('#fff1dc', 2.2); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    Object.assign(key.shadow.camera, {left: -0.4, right: 0.4, top: 0.4, bottom: -0.4, near: 0.1, far: 4}); key.shadow.bias = -0.0005;
    key.position.set(-0.6, 1.2, 0.8);
    const rim = new THREE.DirectionalLight('#FFB347', 3.2); rim.position.set(0.8, 0.6, -0.9);
    const rim2 = new THREE.DirectionalLight('#FFC27A', 1.4); rim2.position.set(-0.9, 0.3, -0.6);
    return {fb, streams, fdrops, speckM, env, glassM, waterM, surfM, streamM, puddleM, steel, brass, tableM, cardM, bokehM, flashM, skinM, bubbleM, dropM, bokeh, free, drum, freeI, drumI, bub, spray, key, rim, rim2, back: backTex(),
      glassBack: glassM(THREE.BackSide, 0.12), glassFront: glassM(THREE.FrontSide, 0.2), glassRim: glassM(THREE.FrontSide, 0.6), glassBase: glassM(THREE.FrontSide, 0.22)};
  }, [gl]);

  const s = shot(t);
  const {pos, target, fov} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = fov; pc.near = 0.005; pc.far = 50; pc.updateProjectionMatrix();
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
  scene.background = new THREE.Color('#060505');
  scene.fog = new THREE.Fog('#070605', s === 'edge' ? 0.4 : 0.9, s === 'edge' ? 1.6 : 2.6);

  const th = theta(t), f = fillAt(t), inverted = s === 'end';
  // water column in local coords: upright fills from the base up; at the end (upside down) from the rim, air on top
  const base = -GH / 2 + BASE;
  const w0 = inverted ? RIM - f * L : base, w1 = inverted ? RIM : base + f * L;
  const showWater = f > 0.004;
  const dome = !inverted && f > 0.995 ? 0.0025 : 0;     // to the brim: a slight dome over the rim
  // the card, local to the glass (until it falls)
  const slide = cardSlide(t), dip = cardDip(t);
  const fallT = inverted ? t - FALL0() : -1;
  const cardOn = s !== 'set' || t > T.card - 0.1;
  // world position of the card while it falls (from under the upside-down rim), lands and slides a little
  const cardFall = (() => {
    if (fallT < 0) return null;
    const y0 = AXY - RIM - 0.003, ft = fallT * 0.85, y = Math.max(CARD_T / 2 + 0.0005, y0 - 0.5 * 9.81 * ft * ft);
    const landed = y <= CARD_T / 2 + 0.0006, tl = Math.sqrt(2 * (y0 - CARD_T / 2) / 9.81) / 0.85;
    const x = 0.02 + 0.06 * Math.min(fallT, tl) + (landed ? 0.04 * (1 - Math.exp(-(fallT - tl) * 4)) : 0);
    const rz = landed ? 0 : 0.5 * Math.min(1, fallT / tl);
    return {x, y, rz};
  })();
  // pouring out: a stream from the rim to the table, a puddle that spreads, spray at the impact
  const pourK = inverted ? ramp(t, FALL0(), FALL0() + 0.08) * (1 - ramp(t, FALL0() + 0.6, FALL0() + 0.95)) : 0;
  const rimWorldY = AXY - RIM;
  const puddleR = inverted ? 0.13 * Math.sqrt(lin(t, FALL0() + 0.05, FALL0() + 1.4)) : 0;
  // filling: a thin stream from above into the upright glass
  const fillStream = s === 'set' && t > T.fill + 0.02 && t < T.card - 0.2;
  const surfY = AXY + base + f * L;
  // air specks
  const airO = s === 'air' ? ramp(t, T.why - 0.05, T.why + 0.5) : s === 'edge' ? 0.5 : 0;
  const drumO = s === 'air' ? ramp(t, T.here - 0.2, T.here + 0.4) : 0;
  const cardY = AXY - RIM - CARD_T - 0.0005;            // underside of the card (upside down)
  const m4 = new THREE.Matrix4();
  if (airO > 0) {
    R.free.forEach((q, i) => {
      const x = -0.35 + 0.7 * frac(q.p.x + q.d.x * q.sp * t / 0.7), y = 0.003 + 0.5 * frac(q.p.y + q.d.y * q.sp * t / 0.5), z = -0.3 + 0.55 * frac(q.p.z + q.d.z * q.sp * t / 0.55);
      const r = Math.hypot(x, z), inGlass = r < R_TOP + 0.006 && y > AXY - RIM - 0.006 && y < AXY + RIM + 0.004;
      const near = drumO > 0 && r < R_TOP + 0.01 && y < cardY;          // the drummers take over under the card
      const sc = inGlass || near ? 0 : 0.0011 * airO;
      m4.makeScale(sc, sc, sc).setPosition(x, y, z); R.freeI.setMatrixAt(i, m4);
    });
    R.freeI.instanceMatrix.needsUpdate = true;
  }
  const flashes: {x: number; z: number; k: number}[] = [];
  if (drumO > 0) {
    R.drum.forEach((q, i) => {
      const u = 1 - frac(q.ph + q.f * t), y = cardY - 0.0012 - q.h * u;   // rises into the card, flashes, starts again below
      const sc = 0.0012 * drumO; m4.makeScale(sc, sc, sc).setPosition(q.x, y, q.z); R.drumI.setMatrixAt(i, m4);
      if (u < 0.06 && flashes.length < 40) flashes.push({x: q.x, z: q.z, k: 1 - u / 0.06});
    });
    R.drumI.instanceMatrix.needsUpdate = true;
  }
  // the edge macro: the water skin at the lip, and a speck that runs at it and bounces off
  const skinO = s === 'edge' ? 0.35 + 0.65 * ramp(t, T.skin - 0.1, T.skin + 0.3) : 0;
  const lip = new THREE.Vector3(-R_TOP + 0.0005, AXY - RIM - CARD_T / 2, 0);
  const runner = (k: number) => { const per = 0.9, u = frac((t - T.edge + k * 0.37) / per), d = 0.004 + 0.03 * tri(u);
    return new THREE.Vector3(lip.x - d, lip.y + 0.0015 * Math.sin(k * 3), 0.006 * (k - 1)); };
  // bubbles rush in at the dipped edge (world x < 0 after the flip) and rise to the air pocket
  const pocketBottom = AXY - RIM + f * L;
  const bubbles = inverted ? R.bub.map((b, i) => {
    const a = t - (T.bubble + 0.55) - b.t0 - (i >= 9 ? 0.45 : 0); if (a < 0) return null;
    const y = AXY - RIM + 0.004 + 0.22 * a; if (y > pocketBottom - b.r) return null;
    return {k: i, p: [-R_TOP + 0.012 + b.dx + 0.003 * Math.sin(a * 20 + b.w) + 0.25 * (y - (AXY - RIM)) * 0.2, y, 0.004 * Math.cos(b.w)] as [number, number, number], r: b.r};
  }).filter(Boolean) as {k: number; p: [number, number, number]; r: number}[] : [];

  R.key.target.position.set(0, AXY - 0.05, 0); R.key.target.updateMatrixWorld();
  const glassScale = 1;
  return (
    <>
      <ambientLight intensity={0.08} />
      <hemisphereLight args={['#4a3a2a', '#0e0a07', 0.6]} />
      <primitive object={R.key} /><primitive object={R.key.target} /><primitive object={R.rim} /><primitive object={R.rim2} />

      {/* backdrop and bokeh */}
      <mesh position={[0, 0.6, -1.4]}><planeGeometry args={[4.5, 2.4]} /><meshBasicMaterial map={R.back} /></mesh>
      {R.bokeh.map((b, i) => <sprite key={i} material={R.bokehM} position={[b.x + 0.12 * Math.sin(t * 0.35 + b.ph), 0.1 + frac(b.y / 1.5 + t * (0.01 + 0.012 * (i % 3))) * 1.4, -1.3]} scale={[b.s * (1 + 0.08 * Math.sin(t * 0.6 + b.ph)), b.s * (1 + 0.08 * Math.sin(t * 0.6 + b.ph)), 1]} />)}
      {/* table */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} material={R.tableM} receiveShadow><planeGeometry args={[4, 3]} /></mesh>

      {/* the rig: a post behind and right, an arm, and an axle into the clamp ring */}
      <group>
        <mesh material={R.steel} castShadow position={[0.14, AXY / 2, -0.075]}><cylinderGeometry args={[0.006, 0.007, AXY, 16]} /></mesh>
        <mesh material={R.steel} castShadow position={[0.14, 0.004, -0.075]}><cylinderGeometry args={[0.04, 0.045, 0.008, 32]} /></mesh>
        <mesh material={R.steel} castShadow position={[0.07, AXY, -0.075]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.005, 0.005, 0.14, 12]} /></mesh>
        <mesh material={R.steel} position={[0.14, AXY, -0.075]}><sphereGeometry args={[0.009, 16, 12]} /></mesh>
        <mesh material={R.steel} castShadow position={[0, AXY, -0.056]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.0045, 0.0045, 0.04, 12]} /></mesh>
      </group>

      {/* the glass, turning about the axle */}
      <group position={[0, AXY, 0]} rotation={[0, 0, th]} scale={glassScale}>
        <mesh material={R.steel} position={[0, 0, -0.036]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.008, 0.008, 0.005, 20]} /></mesh>
        <mesh material={R.steel} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[(R_TOP + R_BOT) / 2 + 0.0035, 0.0022, 10, 64]} /></mesh>
        <mesh material={R.glassBack} renderOrder={1}><cylinderGeometry args={[R_TOP, R_BOT, GH, 64, 1, true]} /></mesh>
        <mesh material={R.glassBase} renderOrder={2} position={[0, -GH / 2 + BASE / 2, 0]} castShadow><cylinderGeometry args={[R_BOT - WALL * 0.6, R_BOT, BASE, 64]} /></mesh>
        {showWater && <mesh material={R.waterM} renderOrder={3} position={[0, (w0 + w1) / 2, 0]}><cylinderGeometry args={[rAt(w1), rAt(w0), Math.max(0.0005, w1 - w0), 64, 1, false]} /></mesh>}
        {showWater && (inverted ? f < 0.999 : true) && <mesh material={R.surfM} renderOrder={4} position={[0, inverted ? w0 : w1 + dome * 0.4, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[1, 1, 1]}><circleGeometry args={[rAt(inverted ? w0 : w1) * 0.995, 64]} /></mesh>}
        {dome > 0 && <mesh material={R.surfM} renderOrder={4} position={[0, RIM, 0]} scale={[1, dome / (R_TOP - WALL), 1]}><sphereGeometry args={[R_TOP - WALL * 0.5, 48, 12, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh>}
        <mesh material={R.glassFront} renderOrder={6}><cylinderGeometry args={[R_TOP, R_BOT, GH, 64, 1, true]} /></mesh>
        <mesh material={R.glassRim} renderOrder={7} position={[0, RIM, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[R_TOP - WALL / 2, WALL / 2, 10, 64]} /></mesh>
        {/* the card on the rim: slides in, later dips at one edge (pivot on the far side) */}
        {cardOn && !cardFall && (
          <group position={[-CARD / 2 + slide * 0.32, RIM + CARD_T / 2 + 0.0004 + slide * 0.03, 0]} rotation={[0, 0, dip]}>
            <mesh material={R.cardM} position={[CARD / 2, 0, 0]} castShadow><boxGeometry args={[CARD, CARD_T, CARD]} /></mesh>
          </group>)}
      </group>

      {/* the card falling and lying on the table */}
      {cardFall && <mesh material={R.cardM} position={[cardFall.x, cardFall.y, 0.01]} rotation={[0, 0.3, cardFall.rz]} castShadow><boxGeometry args={[CARD, CARD_T, CARD]} /></mesh>}
      {/* fill stream into the upright glass */}
      {fillStream && <mesh material={R.streamM} position={[0.004, (surfY + AXY + 0.5) / 2, 0]}><cylinderGeometry args={[0.0035, 0.0045, AXY + 0.5 - surfY, 16]} /></mesh>}
      {fillStream && [0, 1, 2].map((k) => { const u = frac(t * 2.2 + k / 3); return <mesh key={k} material={R.surfM} material-opacity={0.5 * (1 - u)} position={[0.004, surfY + 0.0006, 0]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.005 + 0.025 * u, 0.0065 + 0.025 * u, 48]} /></mesh>; })}
      {/* the pour drags tiny bubbles in: they rise and pop at the surface, thinning out after the card goes on */}
      {s === 'set' && t > T.fill + 0.1 && t < T.flip + 0.1 && R.fb.map((b, i) => {
        const life = 1 - ramp(t, T.card + 0.3 + (i % 10) * 0.12, T.card + 0.6 + (i % 10) * 0.12); if (life <= 0) return null;
        const top = surfY - AXY - 0.002, bot = -GH / 2 + BASE + 0.003; if (top - bot < 0.004) return null;
        const y = bot + frac(b.ph + t * b.sp / Math.max(0.01, top - bot)) * (top - bot), rr = rAt(y) * 0.9 * b.r;
        return <mesh key={i} material={R.bubbleM} position={[Math.cos(b.a) * rr + 0.0015 * Math.sin(t * 9 + i), AXY + y, Math.sin(b.a) * rr]}><sphereGeometry args={[b.s * life, 8, 6]} /></mesh>; })}
      {/* drips from the rim after the pour */}
      {inverted && t > FALL0() + 0.9 && [0, 1, 2].map((k) => { const u = frac((t - FALL0() - 0.9) * 0.9 + k / 3), y = rimWorldY - 0.5 * 9.81 * Math.pow(u * 0.17, 2) * 1;
        const a = k * 2.1 + 0.4; return <mesh key={k} material={R.dropM} position={[Math.cos(a) * (R_TOP - 0.002), y, Math.sin(a) * (R_TOP - 0.002)]}><sphereGeometry args={[0.0022, 8, 6]} /></mesh>; })}
      {/* bubbles rushing in */}
      {bubbles.map((b) => <mesh key={b.k} material={R.bubbleM} position={b.p} renderOrder={5}><sphereGeometry args={[b.r, 16, 12]} /></mesh>)}
      {/* pouring out */}
      {pourK > 0.01 && R.streams.map((q, i) => { const r = q.r * pourK * (0.8 + 0.3 * Math.sin(t * 23 + q.ph)); return <mesh key={i} material={R.streamM} material-opacity={0.55 * pourK} position={[q.x + 0.002 * Math.sin(t * 17 + q.ph), rimWorldY / 2, q.z]} renderOrder={5}><cylinderGeometry args={[r, r * 0.7, rimWorldY, 12, 1, true]} /></mesh>; })}
      {pourK > 0.01 && R.fdrops.map((q, i) => { const y = rimWorldY - frac(q.ph + t * 2.4) * rimWorldY; return <mesh key={i} material={R.dropM} position={[q.x, y, q.z]}><sphereGeometry args={[q.r * pourK, 8, 6]} /></mesh>; })}
      {puddleR > 0.001 && <mesh material={R.puddleM} position={[0, 0.0008, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[puddleR, 64]} /></mesh>}
      {inverted && R.spray.map((p, i) => { const a = t - FALL0() - 0.05 - p.t0; if (a < 0 || a > 0.7) return null; const yy = p.up * a - 4.9 * a * a; if (yy < 0) return null;
        return <mesh key={i} material={R.dropM} position={[Math.cos(p.a) * (0.03 + p.v * a), yy, Math.sin(p.a) * (0.03 + p.v * a)]}><sphereGeometry args={[p.r, 8, 6]} /></mesh>; })}
      {/* air */}
      {airO > 0 && <primitive object={R.freeI} />}
      {drumO > 0 && <primitive object={R.drumI} />}
      {flashes.map((q, i) => <sprite key={i} material={R.flashM} material-opacity={0.8 * q.k * drumO} position={[q.x, cardY - 0.001, q.z]} scale={[0.012 * q.k, 0.012 * q.k, 1]} />)}
      {/* the water skin at the lip and specks bouncing off it */}
      {skinO > 0 && <mesh material={R.skinM} material-opacity={0.75 * skinO} position={[0, lip.y + 0.0003, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[R_TOP - WALL * 0.3, 0.0016, 10, 96]} /></mesh>}
      {s === 'edge' && [0, 1, 2].map((k) => { const p = runner(k); return (
        <group key={k}><mesh material={R.speckM} position={p.toArray()}><sphereGeometry args={[0.0011, 10, 8]} /></mesh>
          <sprite material={R.flashM} material-opacity={0.9} position={p.toArray()} scale={[0.004, 0.004, 1]} /></group>); })}
    </>
  );
};
