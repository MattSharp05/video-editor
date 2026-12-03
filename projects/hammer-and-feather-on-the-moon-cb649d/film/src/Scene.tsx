// Two worlds, one race. Moon: grey regolith, black sky, Earth overhead, hard low sun, an amber rim light that
// gives the glossy hammer its gold edge (refs: dark stage, amber-gold highlights). Earth: grass, blue sky, air.
// Units: 1 = 1 m. Everything is a pure function of t.
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, FOV} from './cam';
import {T, Y0, ramp, tauAt, moonY, GHOSTS, world, earthFall, TAU_LAND} from './timeline';

const rnd = (k: string) => random(k);
const n2 = (x: number, z: number) => // cheap value noise, deterministic
  Math.sin(x * 1.7 + Math.sin(z * 0.9)) * 0.5 + Math.sin(z * 2.3 + Math.sin(x * 1.3) * 1.5) * 0.3 + Math.sin((x + z) * 4.1) * 0.12 + Math.sin((x * 0.7 - z) * 9.3) * 0.04;
export const HX = -0.2, FX = 0.2; // hammer and feather lanes (x)

// lunar ground: rolling regolith with craters, flat where they land
const CRATERS = Array.from({length: 26}, (_, i) => ({x: (rnd(`cx${i}`) - 0.5) * 60, z: -rnd(`cz${i}`) * 55 + 6, r: 0.6 + rnd(`cr${i}`) ** 2 * 5}))
  .filter((c) => Math.hypot(c.x, c.z) > c.r + 2.2);
const moonH = (x: number, z: number) => {
  const d0 = Math.hypot(x, z);
  let h = 0.07 * n2(x * 0.5, z * 0.5) + 0.02 * n2(x * 3.1, z * 2.7) + 0.35 * n2(x * 0.06, z * 0.06);
  for (const c of CRATERS) {
    const d = Math.hypot(x - c.x, z - c.z) / c.r;
    if (d < 1.5) h += c.r * (d < 1 ? -0.22 * (1 - d * d) + 0.06 : 0.06 * Math.max(0, 1 - (d - 1) / 0.5) ** 2);
  }
  return h * Math.min(1, Math.max(0, (d0 - 1.2) / 2.5)) ** 1.5;
};
const grainTex = (base: number, spread: number, size = 512, seed = 'g') => {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d')!; const d = g.createImageData(size, size);
  for (let i = 0; i < size * size; i++) { const v = base + (rnd(`${seed}${i}`) - 0.5) * spread; d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = 255; }
  g.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
};
const moonGround = () => {
  const g = new THREE.PlaneGeometry(90, 90, 220, 220); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, col = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i); p.setY(i, moonH(x, z));
    const v = 0.5 + 0.08 * n2(x * 0.8 + 3, z * 0.8) + 0.05 * n2(x * 0.15, z * 0.15);
    col[i * 3] = v; col[i * 3 + 1] = v * 0.985; col[i * 3 + 2] = v * 0.96;
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
};
// Earth in the sky: ocean, blobby continents, cloud streaks (canvas texture)
const earthTex = () => {
  const W = 512, H = 256, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d')!; const d = g.createImageData(W, H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const lo = x / W * Math.PI * 2, la = (y / H - 0.5) * Math.PI;
    const px = Math.cos(la) * Math.cos(lo), py = Math.sin(la), pz = Math.cos(la) * Math.sin(lo);
    const land = Math.sin(px * 3.1 + Math.sin(pz * 2.2) * 1.4) * 0.5 + Math.sin(pz * 3.7 + py * 2.1) * 0.35 + Math.sin(py * 5.3 + px * 4.4) * 0.2;
    const cloud = Math.max(0, Math.sin(py * 14 + Math.sin(px * 6 + pz * 3) * 2.5) * 0.6 + Math.sin(px * 9 - pz * 7) * 0.3 - 0.25);
    let r = 18, gg = 52, b = 120;
    if (land > 0.32) { r = 70 + 40 * Math.sin(px * 13); gg = 95 + 25 * Math.cos(pz * 11); b = 45; }
    if (Math.abs(py) > 0.9) { r = gg = b = 235; }
    const k = Math.min(1, cloud * 1.6); r = r + (240 - r) * k; gg = gg + (244 - gg) * k; b = b + (250 - b) * k;
    const i = (y * W + x) * 4; d.data[i] = r; d.data[i + 1] = gg; d.data[i + 2] = b; d.data[i + 3] = 255;
  }
  g.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
// a falcon-ish feather: tapered vane with barbs, a darker tip band, white shaft
const featherTex = () => {
  const W = 512, H = 128, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d')!;
  const gr = g.createLinearGradient(0, 0, W, 0); gr.addColorStop(0, '#efe6d6'); gr.addColorStop(0.55, '#b59a78'); gr.addColorStop(1, '#5e4630');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 700; i++) { const x = (i / 700) * W, j = rnd(`fb${i}`); g.strokeStyle = j > 0.5 ? 'rgba(255,250,240,0.35)' : 'rgba(60,40,25,0.35)'; g.lineWidth = 0.8;
    g.beginPath(); g.moveTo(x, H / 2); g.quadraticCurveTo(x + 10, H * 0.25, x + 30 + j * 8, 0); g.moveTo(x, H / 2); g.quadraticCurveTo(x + 10, H * 0.75, x + 30 + j * 8, H); g.stroke(); }
  for (let k = 0; k < 40; k++) { g.fillStyle = 'rgba(70,48,30,0.25)'; g.beginPath(); g.ellipse(150 + rnd(`fs${k}`) * 330, 10 + rnd(`ft${k}`) * 108, 6, 3, 0.6, 0, 7); g.fill(); }
  g.fillStyle = '#f3ede2'; g.fillRect(0, H / 2 - 3, W, 6);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const featherGeo = () => {
  const L = 0.26, s = new THREE.Shape();
  s.moveTo(0, 0); s.bezierCurveTo(0.03, 0.034, 0.18, 0.038, L, 0.006); s.lineTo(L, -0.003); s.bezierCurveTo(0.19, -0.03, 0.06, -0.03, 0, 0);
  const g = new THREE.ShapeGeometry(s, 24); const p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i); uv.setXY(i, x / L, 0.5 + y / 0.08);
    p.setZ(i, 0.12 * (x - L / 2) ** 2 - 0.25 * y * y); // a gentle curl
  }
  g.rotateX(-Math.PI / 2); g.translate(-L / 2, 0, 0); g.computeVertexNormals(); return g;
};

const Hammer: React.FC<{m: THREE.Material[]}> = ({m}) => (
  <group>
    <mesh material={m[0]} castShadow position={[0, 0.03, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.012, 0.015, 0.34, 20]} /></mesh>
    <mesh material={m[1]} castShadow position={[0.1, 0.03, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.019, 0.019, 0.13, 20]} /></mesh>
    <mesh material={m[2]} castShadow position={[-0.17, 0.03, 0]}><boxGeometry args={[0.035, 0.04, 0.13]} /></mesh>
    <mesh material={m[2]} castShadow position={[-0.17, 0.03, 0.09]} rotation={[Math.PI / 2, 0, 0]}><coneGeometry args={[0.017, 0.07, 4]} /></mesh>
    <mesh material={m[2]} castShadow position={[-0.17, 0.03, -0.075]}><boxGeometry args={[0.045, 0.05, 0.03]} /></mesh>
  </group>
);

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const R = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    const gold = (o: number) => new THREE.MeshBasicMaterial({color: '#FFC861', transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending});
    const regolith = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 1, color: '#bdb8b0', bumpMap: grainTex(128, 120, 512, 'r'), bumpScale: 1.6});
    regolith.bumpMap!.repeat.set(70, 70);
    const metal = new THREE.MeshPhysicalMaterial({color: '#c9ccd0', metalness: 1, roughness: 0.28, envMap: env, envMapIntensity: 1.1, clearcoat: 0.3});
    const steel = new THREE.MeshPhysicalMaterial({color: '#8c8f94', metalness: 1, roughness: 0.35, envMap: env, envMapIntensity: 1.0});
    const grip = new THREE.MeshStandardMaterial({color: '#2a2622', roughness: 0.75, envMap: env, envMapIntensity: 0.4});
    const feather = new THREE.MeshStandardMaterial({map: featherTex(), side: THREE.DoubleSide, roughness: 0.85, envMap: env, envMapIntensity: 0.35});
    // stars
    const N = 2600, sp = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) { const u = rnd(`su${i}`), v = rnd(`sv${i}`) * 0.92 + 0.04; const th = u * Math.PI * 2, ph = Math.acos(1 - v);
      sp[i * 3] = 140 * Math.sin(ph) * Math.cos(th); sp[i * 3 + 1] = 140 * Math.cos(ph) - 4; sp[i * 3 + 2] = 140 * Math.sin(ph) * Math.sin(th); }
    const stars = new THREE.BufferGeometry(); stars.setAttribute('position', new THREE.BufferAttribute(sp, 3));
    // rocks
    const rocks = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 1), new THREE.MeshStandardMaterial({color: '#8d8983', roughness: 1, flatShading: true}), 220);
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    let k = 0;
    for (let i = 0; i < 400 && k < 220; i++) {
      const x = (rnd(`rx${i}`) - 0.5) * 30, z = 4 - rnd(`rz${i}`) * 34; if (Math.hypot(x, z) < 1.6) continue;
      const s = 0.03 + rnd(`rs${i}`) ** 3 * 0.45; e.set(rnd(`ra${i}`) * 3, rnd(`rb${i}`) * 3, 0); q.setFromEuler(e);
      m4.compose(new THREE.Vector3(x, moonH(x, z) + s * 0.3, z), q, new THREE.Vector3(s * (1 + rnd(`rw${i}`)), s * 0.6, s)); rocks.setMatrixAt(k++, m4);
    }
    rocks.count = k; rocks.castShadow = true; rocks.receiveShadow = true;
    // landing dust: ballistic arcs (no air, so no billowing cloud), one fan per object
    const dust = new THREE.InstancedMesh(new THREE.SphereGeometry(0.006, 6, 4), new THREE.MeshStandardMaterial({color: '#cfc9bf', roughness: 1}), 220);
    const dv = Array.from({length: 220}, (_, i) => { const a = rnd(`da${i}`) * Math.PI * 2, sp2 = 0.25 + rnd(`ds${i}`) * 0.7, up = 0.25 + rnd(`du${i}`) * 0.9;
      return {x0: i < 150 ? HX + (rnd(`dx${i}`) - 0.5) * 0.3 : FX + (rnd(`dx${i}`) - 0.5) * 0.15, vx: Math.cos(a) * sp2, vz: Math.sin(a) * sp2, vy: up * (i < 150 ? 1 : 0.35)}; });
    // Earth set
    const sky = new THREE.Mesh(new THREE.SphereGeometry(120, 32, 16), new THREE.ShaderMaterial({side: THREE.BackSide, depthWrite: false,
      vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: 'varying vec3 vP; void main(){ float h = clamp(vP.y, 0.0, 1.0); vec3 c = mix(vec3(0.62,0.74,0.88), vec3(0.12,0.3,0.62), pow(h, 0.5)); gl_FragColor = vec4(c, 1.0); }'}));
    const grassG = new THREE.PlaneGeometry(90, 90, 120, 120); grassG.rotateX(-Math.PI / 2);
    { const p = grassG.attributes.position, col = new Float32Array(p.count * 3);
      for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), v = 0.5 + 0.25 * n2(x * 0.9, z * 0.9); col[i * 3] = 0.16 * v; col[i * 3 + 1] = 0.36 * v + 0.05; col[i * 3 + 2] = 0.08 * v;
        p.setY(i, 0.25 * n2(x * 0.05, z * 0.05) * Math.min(1, Math.hypot(x, z) / 8)); }
      grassG.setAttribute('color', new THREE.BufferAttribute(col, 3)); grassG.computeVertexNormals(); }
    const grassM = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.95, bumpMap: grainTex(128, 200, 512, 'gr'), bumpScale: 2.5});
    grassM.bumpMap!.repeat.set(140, 140);
    // air: short streaks that flow up past the feather (Earth only)
    const air = new THREE.InstancedMesh(new THREE.BoxGeometry(0.0025, 0.05, 0.0025), new THREE.MeshBasicMaterial({color: '#BFE2FF', transparent: true, opacity: 0.75, depthWrite: false, blending: THREE.AdditiveBlending}), 160);
    const av = Array.from({length: 160}, (_, i) => ({dx: (rnd(`ax${i}`) - 0.5) * 0.3, dz: (rnd(`az${i}`) - 0.5) * 0.12, ph: rnd(`ap${i}`), sp: 0.6 + rnd(`as${i}`) * 0.5}));
    return {env, gold, regolith, metal, steel, grip, feather, stars, rocks, dust, dv, sky, grassG, grassM, air, av, earthMap: earthTex(), fGeo: featherGeo(),
      ghostH: new THREE.MeshBasicMaterial({color: '#FFB347', transparent: true, opacity: 0.4, depthWrite: false}), ghostF: new THREE.MeshBasicMaterial({color: '#FFC861', transparent: true, opacity: 0.4, depthWrite: false, side: THREE.DoubleSide}), lineM: new THREE.MeshBasicMaterial({color: '#FFC861', transparent: true, opacity: 1, depthWrite: false, blending: THREE.AdditiveBlending}),
      moonG: moonGround()};
  }, [gl]);

  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.02; pc.far = 300; pc.updateProjectionMatrix();
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
  const W = world(t);
  gl.toneMappingExposure = W === 'moon' ? 1.0 : 0.95;
  scene.background = new THREE.Color(W === 'moon' ? '#000000' : '#6f9fd6');

  // Moon state
  const tau = tauAt(t), my = moonY(tau), landed = tau >= TAU_LAND - 1e-4;
  const hoverBob = t < T.rel ? 0.012 * Math.sin(t * 2.1) : 0;
  const heavy = ramp(t, T.heavier - 0.1, T.heavier + 0.3) * (1 - ramp(t, T.drop - 0.3, T.drop)); // hammer sags, feather lifts
  const hy = (t < T.rel ? Y0 + hoverBob - 0.035 * heavy : my);
  const fy = (t < T.rel ? Y0 - hoverBob * 0.7 + 0.03 * heavy : my);
  const lineO = (1 - 0.45 * ramp(t, T.rel, T.rel + 0.35)) * ramp(t, 0.05, 0.6) * (1 - ramp(t, T.nothing + 0.8, T.nothing + 1.4)); // stays as the height reference through the freeze
  const flash = landed ? Math.max(0, 1 - (t - T.land) / 1.2) : 0;
  const finishO = ramp(t, T.nothing, T.nothing + 0.6) * (1 - ramp(t, T.y1971 + 1.5, T.y1971 + 2.5)) * 0.55 + flash;
  const ghostO = ramp(t, T.nothing, T.nothing + 0.3) * (1 - ramp(t, T.tie + 0.4, T.y1971 + 0.6));
  const dT = landed ? (t - T.land) * 0.55 : -1; // dust in the same slow motion

  // Earth state
  const ef = earthFall(t);

  return (
    <>
      <ambientLight intensity={W === 'moon' ? 0.05 : 0.35} />
      <hemisphereLight args={[W === 'moon' ? '#000000' : '#bcd8ff', W === 'moon' ? '#6d6a66' : '#3b5a2a', W === 'moon' ? 0.35 : 0.9]} />
      <directionalLight castShadow position={W === 'moon' ? [-5, 3.2, 3.5] : [-4, 7, 3]} intensity={W === 'moon' ? 3.4 : 2.6} color={W === 'moon' ? '#fff8ee' : '#fff1dc'}
        shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={5} shadow-camera-bottom={-5} shadow-camera-near={0.5} shadow-camera-far={20} shadow-bias={-0.0004} />
      <directionalLight position={[2.5, 2.2, -4]} intensity={W === 'moon' ? 2.2 : 0.6} color="#FFB347" />

      {W === 'moon' && (
        <>
          <points geometry={R.stars}><pointsMaterial color="#ffffff" size={1.6} sizeAttenuation={false} transparent opacity={0.85} /></points>
          <mesh position={[-4, 12, -95]} rotation={[0.35, 2.4 + t * 0.004, 0.1]}>
            <sphereGeometry args={[7.5, 64, 32]} />
            <meshStandardMaterial map={R.earthMap} roughness={0.7} emissive="#0a1830" emissiveIntensity={0.3} />
          </mesh>
          <mesh geometry={R.moonG} material={R.regolith} receiveShadow />
          <primitive object={R.rocks} />
          {/* lunar module, seen when the camera cranes back (gold foil descent stage, grey ascent stage) */}
          <group position={[-9, moonH(-9, -20), -20]} rotation={[0, 0.9, 0]} visible={t >= T.moon}>
            <mesh castShadow position={[0, 1.2, 0]}><cylinderGeometry args={[1.5, 1.5, 1.3, 8]} /><meshPhysicalMaterial color="#d9a441" metalness={0.9} roughness={0.38} envMap={R.env} envMapIntensity={1.4} flatShading /></mesh>
            <mesh castShadow position={[0, 2.45, 0]}><boxGeometry args={[2.1, 1.3, 2.0]} /><meshStandardMaterial color="#a7a7a2" roughness={0.55} metalness={0.4} envMap={R.env} /></mesh>
            <mesh position={[0.2, 2.7, 1.01]}><planeGeometry args={[0.5, 0.45]} /><meshStandardMaterial color="#1a1a1c" roughness={0.2} /></mesh>
            {[0, 1, 2, 3].map((i) => { const a = i * Math.PI / 2 + Math.PI / 4; return (
              <group key={i}>
                <mesh castShadow position={[Math.cos(a) * 2.05, 0.75, Math.sin(a) * 2.05]} rotation={[Math.sin(a) * 0.5, 0, -Math.cos(a) * 0.5]}><cylinderGeometry args={[0.05, 0.05, 1.9, 8]} /><meshStandardMaterial color="#9a9a96" metalness={0.6} roughness={0.4} envMap={R.env} /></mesh>
                <mesh castShadow position={[Math.cos(a) * 2.5, 0.05, Math.sin(a) * 2.5]}><cylinderGeometry args={[0.3, 0.32, 0.08, 16]} /><meshStandardMaterial color="#c9a04a" metalness={0.8} roughness={0.4} envMap={R.env} /></mesh>
              </group>); })}
          </group>
          {/* start line (gold) and finish line in the dust */}
          <mesh position={[0, Y0 + 0.07, -0.06]} material={R.lineM} material-opacity={lineO * 0.9} visible={lineO > 0.01}><boxGeometry args={[0.9, 0.004, 0.004]} /></mesh>
          <mesh position={[0, 0.004, 0.03]} rotation={[-Math.PI / 2, 0, 0]} material={R.lineM} material-opacity={Math.min(1, finishO)} visible={finishO > 0.01}><planeGeometry args={[0.95, 0.012]} /></mesh>
          {/* the hammer and the feather */}
          <group position={[HX, hy, 0]} rotation={[0, 0.25, 0]}><Hammer m={[R.metal, R.grip, R.steel]} /></group>
          <mesh geometry={R.fGeo} material={R.feather} castShadow position={[FX, fy + 0.012 + 0.06 * (1 - ramp(t, T.land - 0.05, T.land + 0.05)) * (fy < 0.08 ? fy / 0.08 : 1), 0]} rotation={[0.9 - 0.55 * (landed ? ramp(t, T.land, T.land + 0.5) : 0), -0.2, 0.1]} />
          {/* gold ghosts: where each was every 0.17 s of fall; the gaps grow the same for both */}
          {ghostO > 0.01 && GHOSTS.filter((g) => g <= tau + 1e-6).map((g, i) => (
            <group key={i}>
              <mesh position={[HX - 0.05, moonY(g) + 0.03, 0]} rotation={[0, 0.25, Math.PI / 2]} material={R.ghostH} material-opacity={0.45 * ghostO}><cylinderGeometry args={[0.012, 0.012, 0.38, 10]} /></mesh>
              <mesh geometry={R.fGeo} position={[FX, moonY(g) + 0.012, 0]} rotation={[0.9, -0.2, 0.1]} material={R.ghostF} material-opacity={0.4 * ghostO} />
            </group>))}
          {dT > 0 && dT < 3 && <DustUpdate mesh={R.dust} dv={R.dv} dT={dT} />}
        </>
      )}

      {W === 'earth' && (
        <>
          <primitive object={R.sky} />
          <mesh geometry={R.grassG} material={R.grassM} receiveShadow />
          <group position={[HX, ef.hy + (ef.hy === 0 ? 0.0 : 0), 0]} rotation={[0, 0.25, ef.hy === 0 ? 0 : 0]}><Hammer m={[R.metal, R.grip, R.steel]} /></group>
          <mesh geometry={R.fGeo} material={R.feather} castShadow position={[FX + ef.sway, ef.fy + 0.02, 0]} rotation={[0.8 + ef.tilt * 0.5, -0.2 + ef.tilt * 0.4, ef.tilt]} />
          <AirUpdate mesh={R.air} av={R.av} t={t} fx={FX + ef.sway} fy={ef.fy} o={ramp(t, T.earth + 0.5, T.air) * 0.8 + 0.2 * ramp(t, T.air, T.air + 0.3)} />
        </>
      )}
    </>
  );
};

const DustUpdate: React.FC<{mesh: THREE.InstancedMesh; dv: {x0: number; vx: number; vz: number; vy: number}[]; dT: number}> = ({mesh, dv, dT}) => {
  const m = new THREE.Matrix4(); let k = 0;
  dv.forEach((d) => { const y = d.vy * dT - 0.81 * dT * dT; if (y < -0.001) return;
    m.makeTranslation(d.x0 + d.vx * dT * 0.6, y + 0.01, d.vz * dT * 0.6); mesh.setMatrixAt(k++, m); });
  mesh.count = k; mesh.instanceMatrix.needsUpdate = true; mesh.castShadow = true;
  return <primitive object={mesh} />;
};
const AirUpdate: React.FC<{mesh: THREE.InstancedMesh; av: {dx: number; dz: number; ph: number; sp: number}[]; t: number; fx: number; fy: number; o: number}> = ({mesh, av, t, fx, fy, o}) => {
  const m = new THREE.Matrix4(); let k = 0;
  av.forEach((a) => { const u = ((t * a.sp + a.ph) % 1); const y = fy - 0.22 + u * 0.45; if (y < 0.02) return;
    const near = Math.max(0, 1 - Math.abs(a.dx) / 0.2);
    m.makeScale(1, 0.6 + near, 1).setPosition(fx + a.dx * (1 + 0.6 * Math.sin(u * Math.PI)), y, a.dz); mesh.setMatrixAt(k++, m); });
  mesh.count = k; mesh.instanceMatrix.needsUpdate = true; (mesh.material as THREE.MeshBasicMaterial).opacity = 0.4 * o;
  return <primitive object={mesh} />;
};
