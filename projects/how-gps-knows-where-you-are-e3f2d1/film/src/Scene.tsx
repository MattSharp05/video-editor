import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {random} from 'remotion';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Earth, Stars, ll, EarthTex} from './kit/globe';
import {T, ramp} from './timeline';
import {camOf, FOV, SATS, YOU, YOU_LL, R_ORBIT, SIG_T0, SIG_V, DIST, arriveAt, dayOf, driftKm, DRIFT_DIR} from './world';

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const dot = canvasTex(64, 64, (x) => {
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.25, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
});
// crinkled gold foil (multi-layer insulation): patches of slightly different tone and creases
const foilTex = canvasTex(512, 512, (g) => {
  g.fillStyle = '#b8862c'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 260; i++) {
    const x = random(`fx${i}`) * 512, y = random(`fy${i}`) * 512, r = 20 + random(`fr${i}`) * 70, l = random(`fl${i}`);
    g.fillStyle = l < 0.5 ? `rgba(255,214,140,${0.08 + l * 0.2})` : `rgba(90,55,10,${0.05 + (l - 0.5) * 0.25})`;
    g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 5; k++) g.lineTo(x + (random(`fa${i}${k}`) - 0.5) * r * 2, y + (random(`fb${i}${k}`) - 0.5) * r * 2); g.fill();
  }
  for (let i = 0; i < 120; i++) { g.strokeStyle = `rgba(255,235,190,${0.15 + random(`fc${i}`) * 0.25})`; g.lineWidth = 1 + random(`fw${i}`) * 1.5;
    g.beginPath(); const x = random(`fd${i}`) * 512, y = random(`fe${i}`) * 512; g.moveTo(x, y); g.lineTo(x + (random(`ff${i}`) - 0.5) * 140, y + (random(`fg${i}`) - 0.5) * 140); g.stroke(); }
});
// solar cells: dark blue cells in a silver grid
const cellTex = canvasTex(512, 256, (g) => {
  g.fillStyle = '#c9ccd4'; g.fillRect(0, 0, 512, 256);
  for (let r = 0; r < 8; r++) for (let c = 0; c < 16; c++) {
    const k = random(`cell${r}-${c}`);
    g.fillStyle = `rgb(${14 + k * 10},${24 + k * 14},${58 + k * 30})`; g.fillRect(c * 32 + 2, r * 32 + 2, 28, 28);
    g.strokeStyle = 'rgba(120,150,220,0.25)'; g.lineWidth = 1; g.beginPath(); g.moveTo(c * 32 + 2, r * 32 + 16); g.lineTo(c * 32 + 30, r * 32 + 16); g.stroke();
  }
});
// a city at night seen from above: street grid with warm lights, km scale (one texture = 60 km)
const CITY_KM = 60;
const cityTex = canvasTex(4096, 4096, (g) => {
  g.fillStyle = '#07080c'; g.fillRect(0, 0, 4096, 4096);
  const px = 4096 / CITY_KM;
  // a river
  g.strokeStyle = '#020305'; g.lineWidth = 0.9 * px; g.beginPath(); g.moveTo(0, 2048 + 6 * px);
  for (let x = 0; x <= 4096; x += 64) g.lineTo(x, 2048 + 6 * px + Math.sin(x / 700) * 2.2 * px - x * 0.12); g.stroke();
  for (let i = 0; i < 2200; i++) {
    const vert = random(`sv${i}`) < 0.5, pos = Math.round(random(`sp${i}`) * 4096 / 9) * 9;
    const a = random(`sa${i}`) * 4096, len = 80 + random(`sl${i}`) * 900;
    const c = Math.hypot((vert ? pos : a) - 2048, (vert ? a : pos) - 2048) / 2048;   // brighter downtown
    const k = Math.max(0.05, 1 - c * 1.1) * (0.4 + random(`sk${i}`) * 0.6);
    g.strokeStyle = random(`sc${i}`) < 0.75 ? `rgba(255,170,90,${0.55 * k})` : `rgba(255,236,200,${0.6 * k})`;
    g.lineWidth = random(`sw${i}`) < 0.12 ? 3.2 : 1.4;
    g.beginPath(); if (vert) { g.moveTo(pos, a); g.lineTo(pos, a + len); } else { g.moveTo(a, pos); g.lineTo(a + len, pos); } g.stroke();
  }
  for (let i = 0; i < 9000; i++) { const x = random(`lx${i}`) * 4096, y = random(`ly${i}`) * 4096, c = Math.hypot(x - 2048, y - 2048) / 2048;
    if (random(`lq${i}`) > 1.15 - c) continue; g.fillStyle = `rgba(255,${190 + random(`lc${i}`) * 50},140,${0.3 + random(`lo${i}`) * 0.5})`; g.fillRect(x, y, 2, 2); }
});
const winTex = canvasTex(128, 256, (g) => {
  g.fillStyle = '#06070a'; g.fillRect(0, 0, 128, 256);
  for (let r = 0; r < 32; r++) for (let c = 0; c < 8; c++) { const k = random(`w${r}-${c}`); if (k < 0.6) continue;
    g.fillStyle = k > 0.93 ? '#ffd69a' : k > 0.8 ? '#c98a4a' : '#4a3a2a'; g.fillRect(c * 16 + 4, r * 8 + 2, 9, 4); }
});

const AMBER = new THREE.Color('#FFB347');
const hot = (hex: string, k: number) => new THREE.Color(hex).multiplyScalar(k);

// a signal shell: a sphere that glows only at its rim (fresnel), additive
const SHELL_VERT = `varying vec3 vN; varying vec3 vV;
  void main() { vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`;
const SHELL_FRAG = `uniform vec3 uCol; uniform float uO; uniform float uRim; varying vec3 vN; varying vec3 vV;
  void main() { float f = 1.0 - abs(dot(normalize(vN), normalize(vV))); float a = (f * f * f * uRim + 0.025) * uO; gl_FragColor = vec4(uCol, a); }`;
const shellMat = (col: THREE.Color) => new THREE.ShaderMaterial({uniforms: {uCol: {value: col}, uO: {value: 1}, uRim: {value: 1}}, vertexShader: SHELL_VERT, fragmentShader: SHELL_FRAG,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide});
const Shell: React.FC<{at: THREE.Vector3; r: number; o: number; rim?: number; col?: THREE.Color}> = ({at, r, o, rim = 1, col}) => {
  const m = useMemo(() => shellMat(col ?? hot('#FFB347', 0.6)), [col]);
  // a shell whose surface passes the camera fills the frame for a frame: fade it near the lens
  const camD = Math.abs(useThree((st) => st.camera).position.distanceTo(at) - r);
  m.uniforms.uO.value = o * ramp(camD, 0.05, 0.45); m.uniforms.uRim.value = rim;
  if (o <= 0.005 || r <= 0) return null;
  return <mesh position={at} scale={r} material={m}><sphereGeometry args={[1, 96, 64]} /></mesh>;
};

// A GPS satellite (Block III-like): gold-foil bus, two long solar wings on a boom, an antenna array
// (helix "cups") on the Earth-facing face, a clock glow. Earth-facing = local -y. Size ~1 unit long.
const useSatMats = (env: THREE.Texture) => useMemo(() => ({
  foil: new THREE.MeshPhysicalMaterial({map: foilTex, color: '#ffd08a', metalness: 1, roughness: 0.32, envMap: env, envMapIntensity: 1.1, clearcoat: 0.3}),
  white: new THREE.MeshStandardMaterial({color: '#d8d8d4', metalness: 0.2, roughness: 0.5, envMap: env, envMapIntensity: 0.6}),
  cell: new THREE.MeshPhysicalMaterial({map: cellTex, metalness: 0.6, roughness: 0.22, envMap: env, envMapIntensity: 1.4, clearcoat: 1, clearcoatRoughness: 0.08}),
  metal: new THREE.MeshStandardMaterial({color: '#9aa0a8', metalness: 0.9, roughness: 0.3, envMap: env}),
  clock: new THREE.MeshBasicMaterial({color: hot('#FFB347', 2.4), toneMapped: false}),
}), [env]);
type SatM = ReturnType<typeof useSatMats>;
const Sat: React.FC<{m: SatM; at: THREE.Vector3; size: number; spin: number; clock: number; dial?: number}> = ({m, at, size, spin, clock, dial = 0}) => {
  // orient: local -y toward Earth's centre, wings along the orbit tangent
  const q = useMemo(() => new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), at.clone().negate().normalize()), [at]);
  return (
    <group position={at} quaternion={q} scale={size}>
      <group rotation={[0, spin, 0]}>
        <mesh material={m.foil}><boxGeometry args={[0.24, 0.26, 0.22]} /></mesh>
        <mesh material={m.white} position={[0, 0.14, 0]}><boxGeometry args={[0.2, 0.02, 0.18]} /></mesh>
        {/* antenna array: a ring of helix cups on the Earth face */}
        <mesh material={m.white} position={[0, -0.14, 0]}><boxGeometry args={[0.2, 0.02, 0.18]} /></mesh>
        {Array.from({length: 12}, (_, i) => { const a = (i / 12) * Math.PI * 2, r = i % 2 ? 0.055 : 0.075;
          return <mesh key={i} material={m.white} position={[Math.cos(a) * r, -0.175, Math.sin(a) * r]}><cylinderGeometry args={[0.012, 0.016, 0.05, 10]} /></mesh>; })}
        <mesh material={m.metal} position={[0, -0.19, 0]}><cylinderGeometry args={[0.028, 0.028, 0.08, 16]} /></mesh>
        {/* the clock: an amber ring on the side, turning (the dial) */}
        <group position={[0, 0.02, 0.112]} rotation={[0, 0, dial]}>
          <mesh material={m.clock} scale={clock}><torusGeometry args={[0.05, 0.006, 8, 48]} /></mesh>
          <mesh material={m.clock} position={[0.018, 0, 0.002]} scale={clock}><boxGeometry args={[0.036, 0.006, 0.004]} /></mesh>
        </group>
        {/* boom + wings */}
        {[-1, 1].map((s) => (
          <group key={s}>
            <mesh material={m.metal} position={[s * 0.2, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.008, 0.008, 0.18, 8]} /></mesh>
            {[0, 1, 2].map((k) => (
              <mesh key={k} material={m.cell} position={[s * (0.36 + k * 0.205), 0, 0]} rotation={[0.35, 0, 0]}><boxGeometry args={[0.2, 0.006, 0.3]} /></mesh>
            ))}
          </group>
        ))}
      </group>
    </group>
  );
};

// the constellation: 6 planes x 4, inclined 55 deg, in Earth-local coords
const PLANES = Array.from({length: 6}, (_, p) => {
  const raan = (p / 6) * Math.PI * 2, inc = 55 * Math.PI / 180;
  const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, raan, 0)).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), inc));
  return {q, phase: p * 0.52};
});
const orbitPoint = (p: number, k: number, t: number) => {
  const a = PLANES[p].phase + (k / 4) * Math.PI * 2 + t * 0.06;
  return new THREE.Vector3(Math.cos(a) * R_ORBIT, 0, Math.sin(a) * R_ORBIT).applyQuaternion(PLANES[p].q);
};
const ringMat = new THREE.MeshBasicMaterial({color: '#6f7fae', transparent: true, opacity: 0.35, depthWrite: false});

export const Scene: React.FC<{t: number; fr: number; tex: EarthTex}> = ({t, fr, tex}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const m = useSatMats(env);
  const c = camOf(t), s = c.shot;
  camera.position.copy(c.pos); camera.lookAt(c.target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = s.world === 'city' ? 0.01 : 0.005; pc.far = 400; pc.updateProjectionMatrix();
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;
  scene.background = new THREE.Color(s.world === 'city' ? '#05060a' : '#020308');
  scene.fog = s.world === 'city' ? new THREE.Fog('#070810', 12, 46) : null;
  // Earth turned so YOU is at the top
  const eQ = useMemo(() => new THREE.Quaternion().setFromUnitVectors(ll(YOU_LL), new THREE.Vector3(0, 1, 0)), []);
  const day = dayOf(t);
  // the sun: night over YOU, except while a day passes in the clocks shot (sun sweeps once round)
  const sunLon = YOU_LL.lon + 180 - 360 * day;
  const sunOn = s.name === 'clocks' && day > 0.001 && day < 0.999;
  const sats = useMemo(() => SATS.map((p) => p.clone()), []);
  const wideRings = s.name === 'wide' || s.name === 'race' || s.name === 'fix';
  return (
    <>
      <hemisphereLight args={['#3a4466', '#080604', 0.5]} />
      <directionalLight position={[-6, 4, 5]} intensity={2.4} color="#fff1dc" />
      <directionalLight position={[5, 1, -5]} intensity={1.1} color="#8fb0ff" />
      {s.world === 'space' && (
        <>
          <Stars fr={fr} count={6000} />
          <group quaternion={eQ}>
            <Earth tex={tex} night={1.1} day={0.45} air={1.1} sun={sunOn ? {lat: -22, lon: sunLon} : null} />
          </group>
          {/* YOU: a warm point on the city */}
          <sprite position={YOU.clone().multiplyScalar(1.004)} scale={[s.name === 'fix' ? 0.09 + 0.12 * ramp(t, T.spot, T.spot + 0.4) : 0.07, s.name === 'fix' ? 0.09 + 0.12 * ramp(t, T.spot, T.spot + 0.4) : 0.07, 1]}>
            <spriteMaterial map={dot} color={hot('#FFC46B', 2)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false}
              opacity={s.name === 'race' ? 0.5 + 0.5 * ramp(t, arriveAt(0) - 0.05, arriveAt(0) + 0.2) : s.name === 'hook' || s.name === 'say' || s.name === 'clocks' || s.name === 'setslow' ? 0.8 : 1} />
          </sprite>
          {/* the constellation rings and its satellites (wide shots) */}
          {wideRings && PLANES.map((pl, p) => (
            <group key={p} quaternion={eQ}>
              <mesh quaternion={pl.q} material={ringMat}><torusGeometry args={[R_ORBIT, s.name === 'wide' ? 0.008 : 0.006, 6, 256]} /></mesh>
              {[0, 1, 2, 3].map((k) => { const at = orbitPoint(p, k, t);
                const blink = 0.55 + 0.45 * Math.max(0, Math.sin(t * 5 + p * 1.7 + k * 2.3));
                return (
                  <group key={k}>
                    <Sat m={m} at={at} size={s.name === 'wide' ? 0.12 : 0.09} spin={0} clock={1} />
                    <sprite position={at} scale={[0.16, 0.16, 1]}><spriteMaterial map={dot} color={hot('#FFB347', 1.6)} transparent opacity={blink * (s.name === 'wide' ? 0.9 : 0.35)} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></sprite>
                  </group>
                );
              })}
            </group>
          ))}
          {/* the four satellites the phone hears */}
          {sats.map((p, i) => {
            const show = s.name !== 'wide' || i === 0;
            if (!show) return null;
            const close = s.name === 'hook' || s.name === 'say' || s.name === 'clocks' || s.name === 'setslow';
            const dial = s.name === 'clocks' ? day * Math.PI * 2 * 3 : s.name === 'setslow' ? -ramp(t, T.slow - 0.2, T.launch + 0.4) * Math.PI * 1.5 : t * 0.8;
            return (
              <group key={i}>
                <Sat m={m} at={p} size={close ? 0.34 : 0.12} spin={0.4 + i + (s.name === 'setslow' || s.name === 'clocks' ? (t - s.a) * 0.12 : 0)} clock={1} dial={dial} />
                {!close && <sprite position={p} scale={[0.22, 0.22, 1]}><spriteMaterial map={dot} color={hot('#FFB347', 2)} transparent opacity={0.9} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></sprite>}
              </group>
            );
          })}
          {/* signals */}
          {s.name === 'hook' && [0, 1, 2].map((k) => { const tt = t - (0.15 + k * 0.9); const r = tt * 0.55;
            return <Shell key={k} at={sats[0]} r={r} o={tt > 0 ? Math.max(0, 1 - r / 1.6) : 0} />; })}
          {s.name === 'setslow' && [0, 1, 2].map((k) => { const tt = t - (s.a + 0.1 + k * 1.0); const r = tt * 0.5;
            return <Shell key={k} at={sats[0]} r={r} o={tt > 0 ? Math.max(0, 1 - r / 1.4) * 0.8 : 0} />; })}
          {s.name === 'say' && [0, 1].map((k) => { const tt = t - (s.a + 0.2 + k * 1.2); const r = tt * 0.5;
            return <Shell key={k} at={sats[0]} r={r} o={tt > 0 ? Math.max(0, 1 - r / 1.4) : 0} />; })}
          {s.name === 'race' && sats.map((p, i) => { const r = Math.min(DIST[i], (t - SIG_T0) * SIG_V); const done = t > arriveAt(i);
            return <Shell key={i} at={p} r={r} o={t > SIG_T0 ? (done ? 0.45 : 1) : 0} rim={done ? 0.5 : 0.9} />; })}
          {s.name === 'fix' && sats.map((p, i) => (
            <Shell key={i} at={p} r={DIST[i]} o={0.3 + 0.35 * ramp(t, T.four + i * 0.12, T.four + 0.3 + i * 0.12)} rim={0.9} />
          ))}
          {/* sight lines from each satellite to YOU once its signal arrived */}
          {(s.name === 'race' || s.name === 'fix') && sats.map((p, i) => {
            const o = s.name === 'race' ? ramp(t, arriveAt(i), arriveAt(i) + 0.25) : 1;
            if (o < 0.01) return null;
            const mid = p.clone().add(YOU).multiplyScalar(0.5), len = p.distanceTo(YOU);
            const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), p.clone().sub(YOU).normalize());
            return <mesh key={i} position={mid} quaternion={q}><cylinderGeometry args={[0.006, 0.006, len, 6]} /><meshBasicMaterial color={hot('#FFB347', 1.6)} transparent opacity={0.8 * o} toneMapped={false} depthWrite={false} /></mesh>;
          })}
        </>
      )}
      {s.world === 'city' && <City t={t} />}
    </>
  );
};

// The city at night, from above (km). YOU = amber pulse at the origin; the uncorrected fix = a coral pin.
const City: React.FC<{t: number}> = ({t}) => {
  const blocks = useMemo(() => Array.from({length: 900}, (_, i) => {
    const r = Math.pow(random(`br${i}`), 0.8) * 7, a = random(`ba${i}`) * Math.PI * 2;
    const x = Math.round(Math.cos(a) * r / 0.15) * 0.15, z = Math.round(Math.sin(a) * r / 0.15) * 0.15;
    return {x, z, w: 0.05 + random(`bw${i}`) * 0.06, d: 0.05 + random(`bd${i}`) * 0.06, h: 0.02 + Math.pow(random(`bh${i}`), 2.5) * 0.35 * Math.max(0.15, 1 - r / 5)};
  }), []);
  const bMat = useMemo(() => new THREE.MeshStandardMaterial({color: '#151821', roughness: 0.5, metalness: 0.3, emissiveMap: winTex, emissive: '#ffffff', emissiveIntensity: 0.8}), []);
  const km = driftKm(t), pin = DRIFT_DIR.clone().multiplyScalar(km);
  const home = t > T.l[13] + 0.8;
  const pulse = (k: number) => ((t * 0.9 + k / 3) % 1);
  return (
    <>
      <mesh rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[CITY_KM, CITY_KM]} /><meshStandardMaterial map={cityTex} emissiveMap={cityTex} emissive="#ffffff" emissiveIntensity={1.1} color="#333" roughness={0.9} /></mesh>
      {blocks.map((b, i) => <mesh key={i} material={bMat} position={[b.x, b.h / 2, b.z]} scale={[b.w, b.h, b.d]}><boxGeometry args={[1, 1, 1]} /></mesh>)}
      {/* YOU: amber rings pulsing on the ground */}
      {[0, 1, 2].map((k) => { const u = pulse(k); return (
        <mesh key={k} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]} scale={0.1 + u * 0.9}>
          <ringGeometry args={[0.9, 1, 64]} /><meshBasicMaterial color={hot('#FFB347', 2)} transparent opacity={(1 - u) * 0.8} toneMapped={false} depthWrite={false} />
        </mesh>); })}
      <sprite position={[0, 0.05, 0]} scale={[home ? 0.9 : 0.6, home ? 0.9 : 0.6, 1]}><spriteMaterial map={dot} color={hot('#FFC46B', 2.2)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></sprite>
      <pointLight position={[0, 0.4, 0]} intensity={3} distance={3} decay={1.5} color="#ffb347" />
      {/* the drifting fix: a coral pin + its track */}
      {km > 0.05 && (
        <>
          <group position={[pin.x, 0, pin.z]}>
            <mesh position={[0, 0.32, 0]} rotation={[Math.PI, 0, 0]}><coneGeometry args={[0.12, 0.42, 24]} /><meshStandardMaterial color="#FF6A4A" emissive="#FF6A4A" emissiveIntensity={1.4} roughness={0.3} /></mesh>
            <mesh position={[0, 0.6, 0]}><sphereGeometry args={[0.17, 24, 16]} /><meshStandardMaterial color="#FF6A4A" emissive="#FF6A4A" emissiveIntensity={1.4} roughness={0.3} /></mesh>
            <sprite position={[0, 0.05, 0]} scale={[0.9, 0.9, 1]}><spriteMaterial map={dot} color={hot('#FF6A4A', 2)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></sprite>
          </group>
          <mesh position={[pin.x / 2, 0.03, pin.z / 2]} rotation={[0, -Math.atan2(pin.z, pin.x), 0]}>
            <boxGeometry args={[km, 0.01, 0.05]} /><meshBasicMaterial color={hot('#FF6A4A', 1.5)} transparent opacity={0.7} toneMapped={false} />
          </mesh>
        </>
      )}
    </>
  );
};
