import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {random} from 'remotion';
import {planAt, camOf, toView, FOV, heightOf, R_E, R_M, MOON, TOWER, TOWER_X, MUG_X, MUG_Z, H0} from './plan';
import {T, ramp} from './timeline';

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};
const dot = canvasTex(64, 64, (x) => {
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.45)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
});
// dark walnut desk grain
const woodTex = canvasTex(1024, 1024, (g) => {
  g.fillStyle = '#4a3020'; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 900; i++) {
    const y = random(`w${i}`) * 1024, a = 0.03 + random(`wa${i}`) * 0.08;
    g.strokeStyle = random(`wc${i}`) < 0.5 ? `rgba(70,44,26,${a})` : `rgba(5,3,2,${a * 1.5})`; g.lineWidth = 1 + random(`wl${i}`) * 3;
    g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= 1024; x += 64) g.lineTo(x, y + Math.sin(x * 0.006 + i) * 6 * random(`ws${i}`)); g.stroke();
  }
});
woodTex.wrapS = woodTex.wrapT = THREE.RepeatWrapping;
// building facades: dark glass, a few warm lit windows
const winTex = canvasTex(256, 512, (g) => {
  g.fillStyle = '#07080b'; g.fillRect(0, 0, 256, 512);
  for (let r = 0; r < 64; r++) for (let c = 0; c < 16; c++) {
    const k = random(`win${r}-${c}`); if (k < 0.62) continue;
    g.fillStyle = k > 0.93 ? '#ffd69a' : k > 0.8 ? '#c98a4a' : '#5a4632'; g.fillRect(c * 16 + 4, r * 8 + 2, 9, 4);
  }
});
// moon: grey with maria and craters
const moonTex = canvasTex(1024, 512, (g) => {
  g.fillStyle = '#9a968f'; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(60,58,56,${0.25 + random(`m${i}`) * 0.3})`; g.beginPath();
    g.ellipse(random(`mx${i}`) * 1024, 120 + random(`my${i}`) * 260, 30 + random(`mr${i}`) * 90, 20 + random(`ms${i}`) * 60, 0, 0, 7); g.fill(); }
  for (let i = 0; i < 500; i++) { const x = random(`cx${i}`) * 1024, y = random(`cy${i}`) * 512, r = 2 + Math.pow(random(`cr${i}`), 3) * 26;
    g.strokeStyle = 'rgba(210,206,198,0.35)'; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke();
    g.fillStyle = 'rgba(40,38,36,0.25)'; g.beginPath(); g.arc(x + r * 0.15, y + r * 0.15, r * 0.8, 0, 7); g.fill(); }
});

const useStars = () => useMemo(() => {
  const P: number[] = [];
  for (let i = 0; i < 2400; i++) { const th = random(`sa${i}`) * Math.PI * 2, ph = Math.acos(2 * random(`sb${i}`) - 1);
    P.push(Math.sin(ph) * Math.cos(th), Math.cos(ph), Math.sin(ph) * Math.sin(th)); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P.map((v) => v * 4000), 3)); return g;
}, []);
// city blocks around the tower, metres
const useCity = () => useMemo(() => {
  const B: {x: number; z: number; w: number; d: number; h: number}[] = [];
  for (let i = 0; i < 1400; i++) {
    const r = 120 + Math.pow(random(`br${i}`), 0.7) * 7000, a = random(`ba${i}`) * Math.PI * 2;
    const x = Math.round((Math.cos(a) * r) / 60) * 60 + TOWER_X, z = Math.round((Math.sin(a) * r) / 60) * 60 - 150;
    const near = Math.max(0, 1 - r / 2500);
    B.push({x, z, w: 22 + random(`bw${i}`) * 26, d: 22 + random(`bd${i}`) * 26, h: 12 + Math.pow(random(`bh${i}`), 2.2) * (60 + 260 * near)});
  }
  return B;
}, []);
// ground lights of the city (streets), metres
const useStreet = () => useMemo(() => {
  const P: number[] = [];
  for (let i = 0; i < 5000; i++) { const r = 80 + Math.pow(random(`lr${i}`), 0.6) * 16000, a = random(`la${i}`) * Math.PI * 2;
    const g = random(`lg${i}`) < 0.5; const x = Math.cos(a) * r, z = Math.sin(a) * r;
    P.push(g ? Math.round(x / 60) * 60 + TOWER_X : x + TOWER_X, 1, g ? z - 150 : Math.round(z / 60) * 60 - 150); }
  return P;
}, []);

const paperMat = new THREE.MeshPhysicalMaterial({color: '#efe4cf', roughness: 0.55, clearcoat: 0.4, clearcoatRoughness: 0.3, emissive: new THREE.Color('#ff9a2e'), emissiveIntensity: 0.06});
const beamMat = new THREE.MeshBasicMaterial({color: new THREE.Color('#ffb347').multiplyScalar(2.2), toneMapped: false});
const earthMat = (day: THREE.Texture, night: THREE.Texture) => {
  const m = new THREE.MeshStandardMaterial({map: day, color: new THREE.Color('#a8a8a8'), roughness: 0.9, emissiveMap: night, emissive: new THREE.Color('#ffc070'), emissiveIntensity: 0.9});
  return m;
};

// One fold flap: the top half of the stack turning over the fold line.
const Box: React.FC<{p: THREE.Vector3; s: [number, number, number]; m: THREE.Material; rot?: THREE.Euler}> = ({p, s, m, rot}) => (
  <mesh position={p} scale={s} material={m} rotation={rot}><boxGeometry args={[1, 1, 1]} /></mesh>
);

const dims = (k: number) => { let w = 0.21, d = 0.297; for (let i = 0; i < k; i++) { if (d >= w) d /= 2; else w /= 2; } return {w, d}; };

export const Stack: React.FC<{t: number}> = ({t}) => {
  const p = planAt(t); const n = p.n, S = p.S;
  const minW = S * 0.0055;
  if (n <= 3.0001 && p.world === 'desk') {
    // discrete folds: base (k folds done) + a turning flap for the fold in progress
    const k = Math.floor(n + 1e-6), u = n - k;
    const {w, d} = dims(k); const h = H0 * Math.pow(2, k);
    const hv = Math.max(h, S * 0.0012);
    if (u < 0.001) return <Box p={toView(p, 0, hv / 2, 0)} s={[w / S, hv / S, d / S]} m={paperMat} />;
    const alongD = d >= w; const half = alongD ? {w, d: d / 2} : {w: w / 2, d};
    // base half sits on the far side; flap hinges at the fold line (x or z = 0) and turns over onto it
    const off = alongD ? [0, 0, -d / 4] : [-w / 4, 0, 0];
    const ang = Math.PI * (u * u * (3 - 2 * u));
    const lift = Math.sin(ang) * 0 + hv;  // hinge at the top of the base
    const flapC = alongD
      ? new THREE.Vector3(0, lift + Math.sin(ang) * (d / 4) - Math.cos(ang) * 0 - hv / 2 * (1 - Math.cos(ang)) * 0, Math.cos(ang) * (d / 4))
      : new THREE.Vector3(Math.cos(ang) * (w / 4), lift + Math.sin(ang) * (w / 4), 0);
    const rot = alongD ? new THREE.Euler(-ang, 0, 0) : new THREE.Euler(0, 0, ang);
    // flap centre measured from the hinge (0, hv, 0); it starts flat at +d/4 and ends folded at -d/4, one thickness up
    flapC.y = hv + Math.sin(ang) * (alongD ? d / 4 : w / 4) + (1 - Math.cos(ang)) * hv / 2 - hv / 2;
    return (
      <>
        <Box p={toView(p, off[0], hv / 2, off[2])} s={[half.w / S, hv / S, half.d / S]} m={paperMat} />
        <Box p={toView(p, flapC.x, flapC.y, flapC.z)} s={[half.w / S, hv / S, half.d / S]} m={paperMat} rot={rot} />
      </>
    );
  }
  const {w: w3, d: d3} = dims(3); const k = Math.pow(2, -Math.max(0, n - 3) / 2);
  const w = w3 * k, d = d3 * k, h = heightOf(n);
  const thin = Math.min(1, Math.max(0, (minW - Math.max(w, d)) / minW * 3));
  const W = Math.max(w, minW), Dd = Math.max(d, minW * 1.4);
  // the stack: paper while it's big enough to see, a glowing amber line once it's thinner than ~6 px
  const y0 = 0, y1 = h;
  const lo = Math.max(y0, p.O - p.S * 30), hi = Math.min(y1, p.O + p.S * 30);
  if (hi <= lo) return null;
  return (
    <>
      <Box p={toView(p, 0, (lo + hi) / 2, 0)} s={[W / S, (hi - lo) / S, Dd / S]} m={thin > 0.5 ? beamMat : paperMat} />
      {/* the tip: a bright point that leads the eye */}
      <sprite position={toView(p, 0, h, 0)} scale={[0.05, 0.05, 1]}>
        <spriteMaterial map={dot} color={new THREE.Color('#ffc46b').multiplyScalar(2)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} opacity={thin} />
      </sprite>
    </>
  );
};

// motes near the lens: drift in view space, so they give parallax at any scale (desk dust, city haze)
const useMotes = () => useMemo(() => Array.from({length: 70}, (_, i) => ({
  x: (random(`mx${i}`) - 0.5) * 1.6, y: (random(`my${i}`) - 0.5) * 2.2, z: 0.2 + random(`mz${i}`) * 1.3,
  vx: (random(`mvx${i}`) - 0.5) * 0.05, vy: 0.015 + random(`mvy${i}`) * 0.04, s: 0.006 + random(`ms${i}`) * 0.018, ph: random(`mp${i}`) * 6.28,
})), []);

export const Scene: React.FC<{t: number; tex: {day: THREE.Texture; night: THREE.Texture}}> = ({t, tex}) => {
  const {camera, scene, gl} = useThree();
  const p = planAt(t);
  const stars = useStars(), city = useCity(), street = useStreet(), motes = useMotes();
  const eMat = useMemo(() => earthMat(tex.day, tex.night), [tex]);
  const c = camOf(p);
  camera.position.copy(c.pos); camera.lookAt(c.target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.002; pc.far = 2e4; pc.updateProjectionMatrix();
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;
  const S = p.S, h = heightOf(p.n);
  // how far out we are (0 = city, 1 = space), on a log scale, so sky, fog and light change smoothly with the pull-back
  const lk = (Math.log10(S) - Math.log10(4e3)) / (Math.log10(4e5) - Math.log10(4e3));
  const k = p.world === 'desk' ? 0 : p.world === 'space' && t < T.sheet ? 1 : Math.min(1, Math.max(0, lk));
  const bg = p.world === 'desk' ? new THREE.Color('#0d0906') : new THREE.Color('#0a0b12').lerp(new THREE.Color('#020309'), k);
  scene.background = bg;
  scene.fog = p.world === 'desk' ? new THREE.Fog(bg, 2.5, 9) : k < 0.999 ? new THREE.Fog(bg, 3 + 400 * k * k, 14 - 6 * ramp(S, 5e3, 3e4) + 4000 * k * k) : null;
  const glow = p.world === 'desk' ? 1 : 0;
  const cityO = p.world === 'city' ? 1 - ramp(S, 1.2e4, 3.5e4) : 0;
  const earthOn = p.world === 'space' || (p.world === 'city' && S > 8e3);
  // Earth turned so Dubai (25.2 N, 55.3 E) is at the top, under the stack
  const lat = 25.2 * Math.PI / 180, lon = 55.3 * Math.PI / 180;
  const phi = lon + Math.PI;
  const eQ = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(-Math.cos(phi) * Math.cos(lat), Math.sin(lat), Math.sin(phi) * Math.cos(lat)), new THREE.Vector3(0, 1, 0));
  return (
    <>
      <hemisphereLight args={[p.world === 'desk' ? '#8a7058' : '#40486a', '#080604', p.world === 'desk' ? 0.9 : 0.4 - 0.32 * k]} />
      <directionalLight position={[-4, 3, 2]} intensity={p.world === 'desk' ? 1.1 : 1.1 + 1.6 * k} color={p.world === 'desk' ? '#ffd8b0' : new THREE.Color('#ffd8b0').lerp(new THREE.Color('#fff4e6'), k)} />
      <directionalLight position={[3, 2, -4]} intensity={p.world === 'desk' ? 0.35 : 0.9} color="#a8b8ff" />
      {glow > 0 && <pointLight position={toView(p, 0.05, Math.max(h, 0.002) + 0.02, 0.08)} intensity={0.35} distance={8} decay={1.2} color="#ffa040" />}
      {p.world === 'desk' && <spotLight position={toView(p, -0.6, 1.2, 0.9)} target-position={toView(p, 0.05, 0, 0)} angle={0.5} penumbra={0.8} intensity={1.3} decay={0} color="#ffd9b0" />}
      <Stack t={t} />
      {motes.map((m, i) => {
        if (p.world === 'space' && i % 3) return null;
        const tt = t - p.cutAt;
        const y = ((m.y + m.vy * tt + 1.1) % 2.2 + 2.2) % 2.2 - 1.1;
        return (
          <sprite key={'m' + i} position={[m.x + m.vx * tt + 0.03 * Math.sin(tt * 0.7 + m.ph), y, m.z - 0.6]} scale={[m.s, m.s, 1]}>
            <spriteMaterial map={dot} color={p.world === 'desk' ? '#ffcf96' : p.world === 'space' ? '#9fb0e8' : '#b8c6ff'} transparent opacity={0.35 + 0.25 * Math.sin(tt * 1.3 + m.ph)} depthWrite={false} blending={THREE.AdditiveBlending} fog={false} />
          </sprite>
        );
      })}
      {/* desk world */}
      {p.world === 'desk' && (
        <>
          <mesh position={toView(p, 0, 0, 0)} rotation={[-Math.PI / 2, 0, 0]} scale={[1 / S, 1 / S, 1]}>
            <planeGeometry args={[6, 6]} />
            <meshStandardMaterial map={woodTex} roughness={0.45} metalness={0.1} color="#ffd0a0" />
          </mesh>
          <group position={toView(p, MUG_X, 0, MUG_Z)} scale={1 / S}>
            <mesh>
              <latheGeometry args={[[0.0, 0, 0.036, 0, 0.04, 0.004, 0.041, 0.096, 0.0405, 0.1, 0.037, 0.1, 0.0365, 0.006, 0, 0.006].reduce<THREE.Vector2[]>((a, v, i, arr) => (i % 2 ? a : [...a, new THREE.Vector2(v, arr[i + 1])]), []), 64]} />
              <meshPhysicalMaterial color="#3a2f28" roughness={0.18} clearcoat={1} clearcoatRoughness={0.05} side={THREE.DoubleSide} />
            </mesh>
            <mesh position={[0.046, 0.05, 0]} rotation={[0, 0, Math.PI / 2]}>
              <torusGeometry args={[0.022, 0.0055, 16, 40, Math.PI]} />
              <meshPhysicalMaterial color="#3a2f28" roughness={0.18} clearcoat={1} />
            </mesh>
          </group>
          {/* warm lamps far behind, out of focus */}
          {Array.from({length: 24}, (_, i) => (
            <sprite key={i} position={toView(p, (random(`kx${i}`) - 0.5) * 4, 0.3 + random(`ky${i}`) * 1.4, -2.5 - random(`kz${i}`) * 2.5)} scale={[(0.08 + random(`ks${i}`) * 0.18) / S, (0.08 + random(`ks${i}`) * 0.18) / S, 1]}>
              <spriteMaterial map={dot} color={new THREE.Color(random(`kc${i}`) < 0.7 ? '#ffb060' : '#ffe0b0').multiplyScalar(0.55)} transparent opacity={0.6} depthWrite={false} blending={THREE.AdditiveBlending} />
            </sprite>
          ))}
        </>
      )}
      {/* city world */}
      {cityO > 0.01 && (
        <>
          <mesh position={toView(p, 0, 0, 0)} rotation={[-Math.PI / 2, 0, 0]} scale={[1 / S, 1 / S, 1]}>
            <circleGeometry args={[60000, 96]} />
            <meshStandardMaterial color="#0c0d12" roughness={0.6} transparent opacity={cityO} depthWrite={cityO > 0.98} />
          </mesh>
          {city.map((b, i) => (
            <mesh key={i} position={toView(p, b.x, b.h / 2, b.z)} scale={[b.w / S, b.h / S, b.d / S]}>
              <boxGeometry args={[1, 1, 1]} />
              <meshStandardMaterial color="#14161c" roughness={0.4} metalness={0.3} emissiveMap={winTex} emissive="#ffffff" emissiveIntensity={0.9} transparent={cityO < 0.98} opacity={cityO} />
            </mesh>
          ))}
          <points position={toView(p, 0, 0, 0)} scale={1 / S}>
            <bufferGeometry><bufferAttribute attach="attributes-position" args={[new Float32Array(street), 3]} /></bufferGeometry>
            <pointsMaterial map={dot} size={0.012} sizeAttenuation={false} color="#ffb870" transparent opacity={0.75 * cityO} depthWrite={false} blending={THREE.AdditiveBlending} />
          </points>
          {/* the tallest building: a stepped, tapering spire */}
          <group position={toView(p, TOWER_X, 0, -150)} scale={1 / S}>
            {[[0, 160, 46], [160, 330, 38], [330, 480, 30], [480, 590, 22], [590, 660, 15], [660, 730, 9], [730, 828, 3]].map(([a, b, r], i) => (
              <mesh key={i} position={[0, (a + b) / 2, 0]}>
                <cylinderGeometry args={[r * 0.82, r, b - a, i < 6 ? 6 : 8]} />
                <meshStandardMaterial color="#1e2230" roughness={0.25} metalness={0.6} emissiveMap={winTex} emissive="#ffe8c8" emissiveIntensity={0.45} transparent={cityO < 0.98} opacity={cityO} />
              </mesh>
            ))}
            <sprite position={[0, 832, 0]} scale={[70, 70, 1]}>
              <spriteMaterial map={dot} color="#dfe8ff" transparent opacity={cityO} depthWrite={false} blending={THREE.AdditiveBlending} />
            </sprite>
          </group>
        </>
      )}
      {/* space: stars, Earth (Dubai at the top, under the stack), the thin atmosphere, the Moon */}
      {p.world !== 'desk' && (
        <points geometry={stars} position={c.pos}>
          <pointsMaterial map={dot} size={0.004} sizeAttenuation={false} color="#cfd6ff" transparent opacity={p.world === 'space' ? 0.9 : 0.35 * ramp(S, 2e3, 2e4)} depthWrite={false} fog={false} />
        </points>
      )}
      {earthOn && (
        <group position={toView(p, 0, -R_E, 0)} scale={R_E / S}>
          <mesh material={eMat} quaternion={eQ}><sphereGeometry args={[1, 192, 96]} /></mesh>
          <mesh scale={1 + 1.0e5 / R_E}>
            <sphereGeometry args={[1, 128, 64]} />
            <meshBasicMaterial color="#5f8fff" transparent opacity={0.22} side={THREE.BackSide} depthWrite={false} blending={THREE.AdditiveBlending} />
          </mesh>
        </group>
      )}
      {/* far away, the Earth and the Moon keep a visible glow (at 600,000 km a real-size Moon is ~10 px) */}
      {p.world === 'space' && S > 6e7 && (
        <>
          <sprite position={toView(p, 0, -R_E, 0)} scale={[Math.max(5 * R_E / S, 0.11), Math.max(5 * R_E / S, 0.11), 1]}>
            <spriteMaterial map={dot} color="#4f7dff" transparent opacity={0.8 * ramp(S, 6e7, 2e8)} depthWrite={false} blending={THREE.AdditiveBlending} />
          </sprite>
          <sprite position={toView(p, MOON.x, MOON.y, MOON.z)} scale={[Math.max(6 * R_M / S, 0.06), Math.max(6 * R_M / S, 0.06), 1]}>
            <spriteMaterial map={dot} color="#e8e4dc" transparent opacity={0.9 * ramp(S, 6e7, 2e8)} depthWrite={false} blending={THREE.AdditiveBlending} />
          </sprite>
        </>
      )}
      {p.world === 'space' && (
        <group position={toView(p, MOON.x, MOON.y, MOON.z)} scale={R_M / S}>
          <mesh><sphereGeometry args={[1, 96, 48]} /><meshStandardMaterial map={moonTex} roughness={1} /></mesh>
        </group>
      )}
    </>
  );
};
