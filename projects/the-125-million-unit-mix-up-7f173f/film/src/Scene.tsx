import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {T, ramp, shotAt} from './timeline';
import * as W from './world';
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// ---------- textures, built once (canvas, no fonts)
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};
const glowTex = canvasTex(128, 128, (g) => {
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,0.55)'); r.addColorStop(0.6, 'rgba(255,255,255,0.12)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
});
const crinkle = canvasTex(512, 512, (g) => {
  g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 900; i++) {
    const x = random(`cx${i}`) * 512, y = random(`cy${i}`) * 512, w = 8 + random(`cw${i}`) * 60, h = 4 + random(`ch${i}`) * 30, v = Math.round(90 + random(`cv${i}`) * 90);
    g.save(); g.translate(x, y); g.rotate(random(`cr${i}`) * Math.PI); g.fillStyle = `rgba(${v},${v},${v},0.35)`;
    g.beginPath(); g.moveTo(-w / 2, 0); g.lineTo(0, -h / 2); g.lineTo(w / 2, h * 0.1); g.lineTo(0, h / 2); g.closePath(); g.fill(); g.restore();
  }
}, false);
crinkle.wrapS = crinkle.wrapT = THREE.RepeatWrapping;
const cells = canvasTex(512, 256, (g) => {
  g.fillStyle = '#0b1530'; g.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 16; i++) for (let j = 0; j < 6; j++) {
    const s = 0.85 + random(`pc${i}-${j}`) * 0.3;
    g.fillStyle = `rgb(${Math.round(24 * s)},${Math.round(40 * s)},${Math.round(84 * s)})`; g.fillRect(4 + i * 32, 4 + j * 42, 28, 38);
  }
  g.strokeStyle = 'rgba(200,210,230,0.35)'; g.lineWidth = 2; for (let i = 0; i <= 16; i++) { g.beginPath(); g.moveTo(2 + i * 32, 0); g.lineTo(2 + i * 32, 256); g.stroke(); }
});
const noise2 = (x: number, y: number, seed: string) => {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, s = (a: number) => a * a * (3 - 2 * a);
  const h = (a: number, b: number) => random(`${seed}${a},${b}`);
  return (h(xi, yi) * (1 - s(xf)) + h(xi + 1, yi) * s(xf)) * (1 - s(yf)) + (h(xi, yi + 1) * (1 - s(xf)) + h(xi + 1, yi + 1) * s(xf)) * s(yf);
};
const planetTex = (kind: 'mars' | 'earth') => canvasTex(512, 256, (g) => {
  const d = g.createImageData(512, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 512; x++) {
    const n = 0.5 * noise2(x / 40, y / 40, kind) + 0.3 * noise2(x / 14, y / 14, kind + 'b') + 0.2 * noise2(x / 5, y / 5, kind + 'c');
    let r, gg, b;
    if (kind === 'mars') { const k = 0.55 + 0.6 * n; r = 176 * k; gg = 86 * k; b = 52 * k;  }
    else if (n > 0.55) { r = 70 + 90 * n; gg = 110 + 60 * n; b = 60; } else { r = 18; gg = 60; b = 140 + 60 * n; }
    if (kind === 'earth' && noise2(x / 18, y / 9, 'cl') > 0.62) { r = gg = b = 235; }
    const i = (y * 512 + x) * 4; d.data[i] = r; d.data[i + 1] = gg; d.data[i + 2] = b; d.data[i + 3] = 255;
  }
  g.putImageData(d, 0, 0);
});
const MARS_TEX = planetTex('mars'), EARTH_TEX = planetTex('earth');

// an atmosphere: a back-faced shell, bright at the rim
const atmoMat = (color: string, power = 3, strength = 1.4) => new THREE.ShaderMaterial({
  uniforms: {uC: {value: new THREE.Color(color)}, uS: {value: strength}},
  vertexShader: 'varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }',
  fragmentShader: `uniform vec3 uC; uniform float uS; varying vec3 vN; varying vec3 vV; void main(){ float f = 1.0 - abs(dot(vN, vV)); float a = f * f * f * ${power === 3 ? '1.0' : 'f'}; gl_FragColor = vec4(uC * uS, a); }`,
  side: THREE.BackSide, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false,
});

// ---------- the probe: a gold-foil box bus, one solar wing, a dish, small thruster nozzles
type Mats = {foil: THREE.Material; panel: THREE.Material; metal: THREE.Material; dish: THREE.Material};
const Probe: React.FC<{m: Mats; ghost?: boolean; heat?: number; panelOff?: number; t?: number}> = ({m, ghost, heat = 0, panelOff = 0}) => {
  const g = useMemo(() => new THREE.MeshBasicMaterial({color: '#5FD3FF', wireframe: true, transparent: true, opacity: 0.55}), []);
  const hot = useMemo(() => {
    const f = (m.foil as THREE.MeshStandardMaterial).clone(); return f;
  }, [m.foil]);
  (hot as THREE.MeshStandardMaterial).emissive = new THREE.Color('#ff5a1a'); (hot as THREE.MeshStandardMaterial).emissiveIntensity = heat * 0.8;
  const foil = ghost ? g : heat > 0 ? hot : m.foil, panel = ghost ? g : m.panel, metal = ghost ? g : m.metal, dish = ghost ? g : m.dish;
  const po = panelOff;
  return (
    <group>
      <mesh material={foil}><boxGeometry args={[0.7, 0.9, 0.7, 1, 1, 1]} /></mesh>
      <mesh material={metal} position={[0, 0.47, 0]}><boxGeometry args={[0.74, 0.04, 0.74]} /></mesh>
      <mesh material={metal} position={[0, -0.47, 0]}><boxGeometry args={[0.74, 0.04, 0.74]} /></mesh>
      {/* main engine and four small thrusters */}
      <mesh material={metal} position={[0, -0.6, 0]}><cylinderGeometry args={[0.07, 0.16, 0.22, 20, 1, true]} /></mesh>
      {[[-0.3, -0.3], [0.3, -0.3], [-0.3, 0.3], [0.3, 0.3]].map(([x, z], i) => (
        <mesh key={i} material={metal} position={[x, -0.52, z]}><cylinderGeometry args={[0.025, 0.05, 0.09, 12, 1, true]} /></mesh>
      ))}
      {/* the solar wing on +x */}
      <group position={[0.36 + po * 1.2, po * 0.6, 0]} rotation={[po * 2.2, 0, -po * 1.4]}>
        <mesh material={metal} position={[0.22, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.02, 0.02, 0.44, 8]} /></mesh>
        <mesh material={panel} position={[1.35, 0, 0]}><boxGeometry args={[1.9, 0.02, 0.62]} /></mesh>
      </group>
      {/* high-gain dish on top */}
      <group position={[0, 0.62, -0.05]} rotation={[0.5, 0, 0]}>
        <mesh material={metal} position={[0, -0.08, 0]}><cylinderGeometry args={[0.025, 0.025, 0.18, 8]} /></mesh>
        <mesh material={dish} rotation={[Math.PI, 0, 0]} position={[0, 0.05, 0]}><sphereGeometry args={[0.32, 32, 8, 0, Math.PI * 2, 0, 0.75]} /></mesh>
      </group>
    </group>
  );
};

// a puff of thruster gas: a short additive burst moving away from the nozzle
const Puff: React.FC<{t: number; at: number; pos: THREE.Vector3; dir: THREE.Vector3; size: number; color: string; life?: number}> = ({t, at, pos, dir, size, color, life = 1.1}) => {
  const k = (t - at) * 1.1 / life; if (k < 0 || k > 1.1) return null;
  const grow = ramp(k, 0, 0.18), fade = 1 - ramp(k, 0.2, 1.1);
  const p = pos.clone().add(dir.clone().multiplyScalar(size * (0.35 + 0.9 * ramp(k, 0, 0.9))));
  return (
    <>
      {[0, 1, 2, 3].map((j) => (
        <sprite key={j} position={pos.clone().add(dir.clone().multiplyScalar(size * (0.25 + j * 0.45) * (0.5 + 0.7 * ramp(k, 0, 0.6))))} scale={[size * (0.35 + 0.22 * j) * (0.6 + 0.6 * grow), size * (0.35 + 0.22 * j) * (0.6 + 0.6 * grow), 1]}>
          <spriteMaterial map={glowTex} color={color} transparent opacity={Math.min(1, (1.0 - 0.18 * j) * fade * grow)} blending={THREE.AdditiveBlending} depthWrite={false} />
        </sprite>
      ))}
      <sprite position={pos.clone().add(dir.clone().multiplyScalar(size * 0.3))} scale={[size * 0.3, size * 0.75, 1]}>
        <spriteMaterial map={glowTex} color="#ffffff" transparent opacity={fade * (1 - ramp(k, 0.05, 0.35))} blending={THREE.AdditiveBlending} depthWrite={false} />
      </sprite>
    </>
  );
};
const Glow: React.FC<{p: THREE.Vector3; s: number; color: string; o?: number}> = ({p, s, color, o = 1}) => o <= 0.005 ? null : (
  <sprite position={p} scale={[s, s, 1]}><spriteMaterial map={glowTex} color={color} transparent opacity={o} blending={THREE.AdditiveBlending} depthWrite={false} /></sprite>
);
// a glowing tube along points (rebuilt per frame: tens of points only)
const Tube: React.FC<{pts: THREE.Vector3[]; r: number; color: string; o?: number; emissive?: number}> = ({pts, r, color, o = 1}) => {
  if (pts.length < 2 || o <= 0.005) return null;
  const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), Math.max(8, pts.length * 2), r, 6, false);
  return <mesh geometry={geo}><meshBasicMaterial color={color} transparent opacity={o} toneMapped={false} /></mesh>;
};
const Dashed: React.FC<{pts: THREE.Vector3[]; r: number; color: string; o?: number; dash?: number}> = ({pts, r, color, o = 1, dash = 0.22}) => {
  const segs: THREE.Vector3[][] = []; let acc = 0, cur: THREE.Vector3[] = [], on = true;
  for (let i = 0; i < pts.length; i++) {
    if (i) acc += pts[i].distanceTo(pts[i - 1]);
    if (acc > dash) { acc = 0; if (on && cur.length > 1) segs.push(cur); cur = []; on = !on; }
    if (on) cur.push(pts[i]);
  }
  if (on && cur.length > 1) segs.push(cur);
  return <>{segs.map((s, i) => <Tube key={i} pts={s} r={r} color={color} o={o} />)}</>;
};

const Stars: React.FC<{center: THREE.Vector3}> = ({center}) => {
  const geo = useMemo(() => {
    const n = 1400, p = new Float32Array(n * 3), c = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = random(`su${i}`) * 2 - 1, a = random(`sa${i}`) * Math.PI * 2, r = Math.sqrt(1 - u * u);
      p.set([Math.cos(a) * r * 500, u * 500, Math.sin(a) * r * 500], i * 3);
      const b = 0.35 + 0.65 * random(`sb${i}`) ** 3, w = random(`sw${i}`);
      c.set([b * (w > 0.7 ? 1 : 0.85), b * 0.9, b * (w < 0.3 ? 1 : 0.8)], i * 3);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
  }, []);
  return <points geometry={geo} position={center}><pointsMaterial size={2.2} sizeAttenuation={false} vertexColors transparent opacity={0.9} depthWrite={false} /></points>;
};
// soft particles whose positions are a pure function of (i, t)
const Particles: React.FC<{n: number; at: (i: number) => [number, number, number] | null; size: number; color: string; o?: number}> = ({n, at, size, color, o = 0.8}) => {
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { const p = at(i); pos.set(p ?? [0, -999, 0], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  return <points geometry={g} frustumCulled={false}><pointsMaterial map={glowTex} size={size} color={color} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} /></points>;
};
// out-of-focus motes close to the lens: big soft discs (pixel-sized) drifting on their own paths, with parallax
const Bokeh: React.FC<{c: W.Cam; t: number; color: string; n: number; px: number; seed: string; o: number}> = ({c, t, color, n, px, seed, o}) => {
  const f = c.target.clone().sub(c.pos).normalize(), r = new THREE.Vector3().crossVectors(f, V(0, 1, 0)).normalize(), u = new THREE.Vector3().crossVectors(r, f);
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const d = 1.6 + random(`${seed}d${i}`) * 2.2, h = d * 0.36;
    const x = wrap((random(`${seed}x${i}`) - 0.5) * 2 * h * 0.62 + (random(`${seed}vx${i}`) - 0.5) * 0.5 * t, 2 * h * 0.62 * 1.3);
    const y = wrap((random(`${seed}y${i}`) - 0.5) * 2 * h + (0.08 + random(`${seed}vy${i}`) * 0.25) * t, 2 * h * 1.3);
    const p = c.pos.clone().add(f.clone().multiplyScalar(d)).add(r.clone().multiplyScalar(x)).add(u.clone().multiplyScalar(y));
    pos.set([p.x, p.y, p.z], i * 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  return <points geometry={g} frustumCulled={false}><pointsMaterial map={glowTex} size={px} sizeAttenuation={false} color={color} transparent opacity={o} depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending} /></points>;
};
const wrap = (v: number, s: number) => ((v % s) + s * 1.5) % s - s / 2;
// dust drifting near the lens, each mote on its own slow path: depth and life in every shot
const Dust: React.FC<{center: THREE.Vector3; t: number; scale?: number; color?: string}> = ({center, t, scale = 1, color = '#ffcf8a'}) => (
  <Particles n={170} size={0.13 * scale} color={color} o={0.75} at={(i) => {
    const vx = (random(`vx${i}`) - 0.5) * 0.5, vy = (random(`vy${i}`) - 0.3) * 0.4, vz = (random(`vz${i}`) - 0.5) * 0.5;
    return [center.x + wrap((random(`dx${i}`) - 0.5) * 9 + vx * t, 9) * scale, center.y + wrap((random(`dy${i}`) - 0.5) * 14 + vy * t, 14) * scale,
      center.z + wrap((random(`dz${i}`) - 0.5) * 9 + vz * t, 9) * scale];
  }} />
);

const Planet: React.FC<{p: THREE.Vector3; r: number; kind: 'mars' | 'earth'; atmo?: number; rot?: number}> = ({p, r, kind, atmo = 1, rot = 0}) => {
  const mat = useMemo(() => new THREE.MeshStandardMaterial({map: kind === 'mars' ? MARS_TEX : EARTH_TEX, roughness: 0.95, metalness: 0}), [kind]);
  const a = useMemo(() => atmoMat(kind === 'mars' ? '#ff7a3a' : '#5aa8ff', 3, 1.6), [kind]);
  return (
    <group position={p}>
      <mesh material={mat} rotation={[0.2, rot, 0]}><sphereGeometry args={[r, 96, 48]} /></mesh>
      <mesh material={a} scale={1 + 0.06 * atmo}><sphereGeometry args={[r, 96, 48]} /></mesh>
    </group>
  );
};

// sparks streaming off the burning probe
const Sparks: React.FC<{t: number; at: number; n: number}> = ({t, at, n}) => {
  const k = t - at; if (k < 0) return null;
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const born = random(`kb${i}`) * 2.6, age = k - born;
    const life = 0.6 + random(`kl${i}`) * 0.8;
    if (age < 0 || age > life) { pos.set([0, -99, 0], i * 3); continue; }
    const sp = 2.2 + random(`ks${i}`) * 2.5;
    pos.set([0.2 + age * sp, (random(`ky${i}`) - 0.5) * 0.9 + age * (random(`kv${i}`) - 0.3) * 0.8, (random(`kz${i}`) - 0.5) * 0.9], i * 3);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  return <points geometry={g}><pointsMaterial map={glowTex} size={0.13} color="#ffb070" transparent opacity={Math.min(1, k * 3)} depthWrite={false} blending={THREE.AdditiveBlending} /></points>;
};

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {scene, camera, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const mats = useMemo<Mats>(() => ({
    foil: new THREE.MeshStandardMaterial({color: '#b8842c', metalness: 1, roughness: 0.36, bumpMap: crinkle, bumpScale: 2.6, envMap: env, envMapIntensity: 1.0}),
    panel: new THREE.MeshStandardMaterial({map: cells, metalness: 0.4, roughness: 0.28, envMap: env, envMapIntensity: 0.9}),
    metal: new THREE.MeshStandardMaterial({color: '#6d6d76', metalness: 0.9, roughness: 0.35, envMap: env, envMapIntensity: 1}),
    dish: new THREE.MeshStandardMaterial({color: '#e8e4da', metalness: 0.2, roughness: 0.45, side: THREE.DoubleSide, envMap: env, envMapIntensity: 0.6}),
  }), [env]);
  const cubeMat = useMemo(() => ({
    lb: new THREE.MeshStandardMaterial({color: '#b0681a', emissive: '#ff8a1a', emissiveIntensity: 0.12, metalness: 0.7, roughness: 0.25, envMap: env, envMapIntensity: 1.2}),
    n: new THREE.MeshStandardMaterial({color: '#2a8fb8', emissive: '#3fc6ff', emissiveIntensity: 0.45, metalness: 0.5, roughness: 0.25, envMap: env, envMapIntensity: 1.1}),
  }), [env]);
  const c = W.camAt(t), sh = shotAt(t);
  const cam = camera as THREE.PerspectiveCamera;
  cam.fov = c.fov; cam.near = 0.02; cam.far = 3000; cam.position.copy(c.pos); cam.lookAt(c.target); cam.updateProjectionMatrix();
  scene.background = new THREE.Color('#050307');
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;
  const lights = (
    <>
      <ambientLight intensity={0.12} color="#8a90b0" />
      <directionalLight position={[-5, 4, 5]} intensity={2.2} color="#fff2dc" />
      <directionalLight position={[4, -1, -4]} intensity={1.1} color="#ff9a5a" />
    </>
  );
  let body: React.ReactNode = null;
  switch (sh.name) {
    case 'probe': {
      const tip = ramp(t, T.mixup + 0.5, T.l02);
      body = (<>
        <Planet p={V(5.5, -4.6, -17)} r={6.5} kind="mars" rot={t * 0.02} />
        <group rotation={[0.15 + 0.1 * tip, -0.5 + 0.08 * t, -0.08 - 0.35 * tip]} position={[0, -0.25 * tip, 0]}><Probe m={mats} /></group>
      </>);
      break;
    }
    case 'trip': {
      const u = W.tripU(t), pts = Array.from({length: 61}, (_, i) => W.tripAt((i / 60) * u)), all = Array.from({length: 61}, (_, i) => W.tripAt(i / 60));
      const head = W.tripAt(u);
      body = (<>
        <Planet p={W.EARTH} r={0.5} kind="earth" rot={t * 0.3} />
        <Planet p={W.MARS_TRIP} r={0.62} kind="mars" rot={t * 0.2} />
        <Dashed pts={all} r={0.012} color="#6a5a40" o={0.6} />
        <Tube pts={pts} r={0.028} color="#FFB347" />
        <Particles n={60} size={0.09} color="#FFD27A" at={(i) => { const age = (i / 60) * 1.8, uu = W.tripU(t - age); if (uu < 0.05) return null;
          const q = W.tripAt(uu); return [q.x + (random(`tx${i}`) - 0.5) * age * 0.5, q.y + (random(`ty${i}`) - 0.5) * age * 0.5, (random(`tz${i}`) - 0.5) * age * 0.3]; }} />
        <Particles n={140} size={0.12} color="#c8a080" o={0.75} at={(i) => { const a = random(`ba${i}`) * 6.28 + t * (0.05 + 0.04 * random(`bs${i}`)), r = 3.6 + random(`br${i}`) * 1.0;
          return [Math.cos(a) * r * 0.7 + 0.2, Math.sin(a) * r + 0.2, -1 - random(`bz${i}`)]; }} />
        <Glow p={head} s={0.9} color="#FFD27A" />
        <Glow p={head} s={0.25} color="#ffffff" />
        <Glow p={V(0, 0, -30)} s={60} color="#3a1a10" o={0.5} />
      </>);
      break;
    }
    case 'chase': case 'teams': {
      const p = W.chasePos(t);
      const past = Array.from({length: 40}, (_, i) => { const tt = t - (39 - i) * 0.2; return W.chasePos(Math.max(T.l03 - 3, tt)).setZ(-W.SPEED * (tt - T.l03)); });
            body = (<>
        <Planet p={V(5, -2, -110)} r={11} kind="mars" />
        <Tube pts={past} r={0.018} color="#FFB347" />
        <Dashed pts={Array.from({length: 150}, (_, i) => V(0, -0.02, p.z + 4 - i * 0.2))} r={0.03} color="#5FD3FF" o={0.85} dash={0.5} />
        <group position={p} rotation={[0, 0.6, 0.12]} scale={0.6}><Probe m={mats} /></group>
        <Particles n={120} size={0.09} color="#ffe2b0" o={0.8} at={(i) => [(random(`sx${i}`) - 0.5) * 6, (random(`sy${i}`) - 0.5) * 6, p.z - wrap(random(`sz${i}`) * 20 + 2.5 * (t - T.l03), 20) - 4]} />
        {W.PUFFS.map((a, i) => <Puff key={i} t={t} at={a} pos={p.clone().add(V(i % 2 ? 0.25 : -0.25, -0.25, 0.1))} dir={V(i % 2 ? 1 : -1, -0.4, 0.2).normalize()} size={0.35} color="#FFB347" />)}
      </>);
      break;
    }
    case 'cube': {
      const split = ramp(t, T.half - 0.1, T.half + 0.6);
      const row = [0, 1, 2, 3, 4];
      body = (<>
        <Glow p={V(3, -6, -30)} s={40} color="#5a2210" o={0.6} />
        <mesh material={cubeMat.lb} position={[0, 0.9, 0]} rotation={[0.45, 0.6 + 0.25 * t, 0]}><boxGeometry args={[1.15, 1.15, 1.15]} /></mesh>
        <Glow p={V(0, 0.9, 0)} s={3.2} color="#FFB347" o={0.35} />
        <Particles n={50} size={0.06} color="#FFD27A" at={(i) => { const a = random(`ca${i}`) * 6.28 + t * (0.6 + random(`cs${i}`)), r = 1.0 + random(`cr${i}`) * 0.5;
          return [Math.cos(a) * r, 0.9 + (random(`cy${i}`) - 0.5) * 1.2, Math.sin(a) * r]; }} />
        <Particles n={50} size={0.05} color="#7fe0ff" at={(i) => { if (split <= 0.01) return null; const a = random(`na${i}`) * 6.28 - t * (0.6 + random(`ns${i}`)), r = 1.6 + random(`nr${i}`) * 0.6;
          return [Math.cos(a) * r, -1.05 + (random(`ny${i}`) - 0.5) * 0.8, Math.sin(a) * r * 0.5]; }} />
        {row.map((i) => {
          const at = T.half + 0.05 + i * 0.16, k = ramp(t, at, at + 0.35), half = i === 4;
          if (k <= 0) return null;
          const x = -1.25 + i * 0.62 - (half ? 0.11 : 0);
          return <mesh key={i} material={cubeMat.n} position={[x, -1.05 + 1.5 * (1 - k), 0]} scale={[k * (half ? 0.5 : 1), k, k]} rotation={[0.45 * (1 - k) + 0.3, 0.5, 0]}><boxGeometry args={[0.5, 0.5, 0.5]} /></mesh>;
        })}
        <Glow p={V(0, -1.05, 0)} s={4.5} color="#5FD3FF" o={0.25 * split} />
      </>);
      break;
    }
    case 'twins': {
      const r = W.twinRise(t);
      body = (<>
        <group position={[W.GHOST_X, r.ghost, 0]} rotation={[0.25, 0.5, 0]} scale={0.75}><Probe m={mats} ghost /></group>
        <group position={[W.REAL_X, r.real, 0]} rotation={[0.25, -0.5, 0]} scale={0.75}><Probe m={mats} /></group>
        <Puff t={t} at={W.TWIN_PUFF} pos={V(W.GHOST_X, -0.45, 0.1)} dir={V(0, -1, 0.15)} size={0.32} color="#5FD3FF" life={2.2} />
        <Particles n={80} size={0.06} color="#ffc070" at={(i) => { const k = t - W.TWIN_PUFF - random(`pb${i}`) * 0.4; if (k < 0 || k > 1.6) return null;
          const sp = 0.8 + random(`pv${i}`) * 1.6; return [W.REAL_X + (random(`px${i}`) - 0.5) * k * 0.8, -0.5 - sp * k, (random(`pz${i}`) - 0.5) * k * 0.6]; }} />
        <Particles n={20} size={0.04} color="#7fe0ff" at={(i) => { const k = t - W.TWIN_PUFF - random(`gb${i}`) * 0.3; if (k < 0 || k > 1.2) return null;
          return [W.GHOST_X + (random(`gx${i}`) - 0.5) * k * 0.3, -0.5 - (0.2 + random(`gv${i}`) * 0.35) * k, 0]; }} />
        <Puff t={t} at={W.TWIN_PUFF} pos={V(W.REAL_X, -0.45, 0.1)} dir={V(0, -1, 0.15)} size={0.32 * 4.45} color="#FFB347" life={2.2} />
      </>);
      break;
    }
    case 'drift': {
      const s = W.driftS(t), N = 80;
      const plan = Array.from({length: N + 1}, (_, i) => { const q = (i / N) * s; return V(W.planX(q), W.driftY(q), 0); });
      const planAll = Array.from({length: N + 1}, (_, i) => { const q = i / N; return V(W.planX(q), W.driftY(q), 0); });
      const real = Array.from({length: N + 1}, (_, i) => { const q = (i / N) * s; return V(W.realX(q), W.driftY(q), 0); });
      const gap = new THREE.BufferGeometry(); const gp: number[] = [];
      for (let i = 0; i < N; i++) { const a = plan[i], b = plan[i + 1], c2 = real[i], d = real[i + 1]; gp.push(a.x, a.y, -0.01, c2.x, c2.y, -0.01, b.x, b.y, -0.01, b.x, b.y, -0.01, c2.x, c2.y, -0.01, d.x, d.y, -0.01); }
      gap.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3));
      body = (<>
        <Planet p={W.MARS_DRIFT} r={W.MARS_DRIFT_R} kind="mars" rot={t * 0.1} />
        <Dashed pts={planAll} r={0.02} color="#2a6a80" o={0.7} />
        <Tube pts={plan} r={0.03} color="#5FD3FF" />
        <Tube pts={real} r={0.035} color="#FFB347" />
        <mesh geometry={gap}><meshBasicMaterial color="#FFB347" transparent opacity={0.22} side={THREE.DoubleSide} depthWrite={false} /></mesh>
        <Particles n={70} size={0.1} color="#FFD27A" at={(i) => { const q = s - (i / 70) * 0.35; if (q < 0.02) return null; const age = s - q;
          return [W.realX(q) + (random(`rx${i}`) - 0.5) * age * 2, W.driftY(q) + (random(`ry${i}`) - 0.5) * age, 0.1]; }} />
        <Glow p={real[N]} s={0.8} color="#FFD27A" /><Glow p={plan[N]} s={0.5} color="#5FD3FF" o={0.8} />
        {[0.18, 0.34, 0.5, 0.66, 0.82].map((d, i) => { const k = (s - d) / 0.08; return k > 0 && k < 1 ? <Glow key={i} p={V(W.realX(d), W.driftY(d), 0)} s={0.9 * (1 - k)} color="#FFB347" /> : null; })}
      </>);
      break;
    }
    case 'limb': {
      const xs = (a: number, b: number) => Array.from({length: 70}, (_, i) => a + ((b - a) * i) / 69);
      const pf = W.planFront(t), rf = W.realFront(t);
      const plan = xs(-3.8, pf).map((x) => V(x, W.limbY(x, W.planAlt(x)), 0));
      const real = xs(-3.8, rf).map((x) => V(x, W.limbY(x, W.realAlt(x)), 0));
      const head = V(rf, W.limbY(rf, W.realAlt(rf)), 0);
      body = (<>
        <mesh position={[0, -W.LIMB_R, 0]} rotation={[0.3, t * 0.01, 0]}><sphereGeometry args={[W.LIMB_R, 160, 80]} /><meshStandardMaterial map={MARS_TEX} roughness={0.95} /></mesh>
        <mesh position={[0, -W.LIMB_R, 0]}><sphereGeometry args={[W.LIMB_R + 1.1, 160, 80]} /><primitive object={atmoMat('#ff6a2a', 3, 2.2)} attach="material" /></mesh>
        <Glow p={V(0, 0.2, -2)} s={14} color="#ff5a2a" o={0.18} />
        {plan.length > 1 && pf > -3.7 && <Dashed pts={plan} r={0.025} color="#5FD3FF" dash={0.16} />}
        <Particles n={160} size={0.09} color="#ff9a5a" o={0.55} at={(i) => { const alt = random(`ha${i}`) * 1.2, x = wrap(random(`hx${i}`) * 12 - (0.6 + random(`hv${i}`)) * t, 12);
          return [x, W.limbY(x, alt), (random(`hz${i}`) - 0.5) * 6]; }} />
        <Particles n={50} size={0.08} color="#FFD27A" at={(i) => { const age = (i / 50) * 1.2, x = W.realFront(t - age); if (x < -3.7 || rf < -3.7) return null;
          return [x + (random(`lx${i}`) - 0.5) * age * 0.4, W.limbY(x, W.realAlt(x)) + (random(`ly${i}`) - 0.5) * age * 0.4, 0]; }} />
        {rf > -3.7 && <Tube pts={real} r={0.035} color="#FFB347" />}
        {rf > -3.7 && <><Glow p={head} s={0.8} color="#FFD27A" /><Glow p={head} s={0.22} color="#fff" /></>}
      </>);
      break;
    }
    case 'burn': {
      const heat = ramp(t, T.l10 - 0.1, T.l10 + 0.8), off = ramp(t, T.destroyed - 0.1, T.destroyed + 1.4);
      body = (<>
        <mesh position={[0, -W.LIMB_R - 1.2, -6]}><sphereGeometry args={[W.LIMB_R, 120, 60]} /><meshStandardMaterial map={MARS_TEX} roughness={0.95} emissive="#3a1206" /></mesh>
        <Glow p={V(0, -1.5, -5)} s={18} color="#ff5a2a" o={0.35} />
        <group rotation={[0.2 + 0.4 * off, -0.9 + 0.15 * (t - T.l10), 0.2 + 0.6 * off]} position={[0.2 * off, -0.1 * off, 0]} scale={0.7}><Probe m={mats} heat={heat} panelOff={off} /></group>
        <Glow p={V(-0.45, 0, 0.2)} s={2.2} color="#ff7a2a" o={0.55 * heat} />
        <Sparks t={t} at={T.l10 + 0.2} n={260} />
        <Particles n={120} size={0.07} color="#ff8a4a" o={0.7 * heat} at={(i) => [wrap(random(`fx${i}`) * 10 + (4 + 3 * random(`fv${i}`)) * t, 10), (random(`fy${i}`) - 0.5) * 4, (random(`fz${i}`) - 0.5) * 4 - 1]} />
      </>);
      break;
    }
    case 'cost': {
      body = (<>
        <mesh position={[0, -W.LIMB_R - 2, -4]}><sphereGeometry args={[W.LIMB_R, 120, 60]} /><meshStandardMaterial map={MARS_TEX} roughness={0.95} /></mesh>
        <mesh position={[0, -W.LIMB_R - 2, -4]}><sphereGeometry args={[W.LIMB_R + 1.1, 120, 60]} /><primitive object={atmoMat('#ff6a2a', 3, 1.6)} attach="material" /></mesh>
        <Glow p={V(1.6, -0.2, -3)} s={0.6} color="#ffb070" o={1 - ramp(t, T.l11, T.l11 + 2)} />
        <Particles n={120} size={0.1} color="#ffb070" o={0.7} at={(i) => { const k = (t - T.l11 + random(`eb${i}`) * 4) % 4;
          return [(random(`ex${i}`) - 0.5) * 9 + Math.sin(k * 2 + i) * 0.2, -1.5 + k * (0.6 + random(`ev${i}`) * 0.6), -2 + (random(`ez${i}`) - 0.5) * 4]; }} />
      </>);
      break;
    }
  }
  const warm = sh.name === 'limb' || sh.name === 'burn' || sh.name === 'cost';
  const ds = sh.name === 'trip' || sh.name === 'drift' || sh.name === 'cost' || sh.name === 'limb' ? 2.4 : 1;
  return (<>{lights}<Stars center={c.pos} />{body}<Bokeh c={c} t={t} n={14} px={150} seed="bk" o={0.22} color={warm ? '#ff9a5a' : '#ffcf8a'} />
    <Bokeh c={c} t={t} n={26} px={60} seed="bm" o={0.35} color={warm ? '#ffb070' : '#ffe0b0'} />
    <Dust center={c.target} t={t} scale={ds} color={sh.name === 'limb' || sh.name === 'burn' || sh.name === 'cost' ? '#ffa070' : '#ffd9a0'} /></>);
};
