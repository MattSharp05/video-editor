import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {random} from 'remotion';
import {rigAt, headAt, headU, PATH, JUP, SAT, EARTH0, HELIOPAUSE, uAtDist} from './rig';
import {T, ramp} from './timeline';

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, srgb = true) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const dot = canvasTex(64, 64, (x) => {
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.25, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
});
const ring = canvasTex(128, 128, (x) => { x.strokeStyle = 'rgba(255,255,255,1)'; x.lineWidth = 4; x.beginPath(); x.arc(64, 64, 58, 0, 7); x.stroke(); });
// Milky Way band behind everything
const milky = canvasTex(1024, 512, (g) => {
  g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 2600; i++) {
    const x = random(`mw${i}`) * 1024, y = 256 + (random(`mwy${i}`) + random(`mwz${i}`) - 1) * 120 + Math.sin(x / 160) * 30;
    const r = 6 + random(`mwr${i}`) * 40;
    const gr = g.createRadialGradient(x, y, 0, x, y, r); const warm = random(`mwc${i}`) < 0.5;
    gr.addColorStop(0, warm ? 'rgba(120,96,80,0.06)' : 'rgba(80,92,130,0.06)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
  }
});
// Jupiter's bands
const jupTex = canvasTex(512, 256, (g) => {
  const cols = ['#c9a27a', '#e6d2b4', '#a87a55', '#efe2cc', '#b88a62', '#d8bf9c', '#9c6e4c', '#e8d8be'];
  for (let y = 0; y < 256; y += 4) { g.fillStyle = cols[Math.floor((Math.sin(y * 0.09) * 0.5 + 0.5) * 7.99)]; g.fillRect(0, y, 512, 4); }
  g.fillStyle = 'rgba(180,90,60,0.8)'; g.beginPath(); g.ellipse(330, 165, 26, 14, 0, 0, 7); g.fill();
});
const satTex = canvasTex(512, 256, (g) => {
  for (let y = 0; y < 256; y += 4) { const k = Math.sin(y * 0.07) * 0.5 + 0.5; g.fillStyle = `rgb(${200 + 30 * k},${175 + 25 * k},${125 + 20 * k})`; g.fillRect(0, y, 512, 4); }
});
const ringTex = canvasTex(512, 8, (g) => {
  for (let x = 0; x < 512; x++) { const r = x / 512; const a = r < 0.05 ? 0 : (0.35 + 0.5 * Math.abs(Math.sin(r * 40))) * (r > 0.62 && r < 0.67 ? 0.1 : 1);
    g.fillStyle = `rgba(222,205,170,${a})`; g.fillRect(x, 0, 1, 8); }
});
// golden record: grooves, centre label, a cover with the engraved diagrams' feel
const recordTex = canvasTex(1024, 1024, (g) => {
  const c = 512;
  g.fillStyle = '#b8862e'; g.fillRect(0, 0, 1024, 1024);
  for (let r = 120; r < 505; r += 2.2) { g.strokeStyle = `rgba(${random(`gr${r}`) < 0.5 ? '255,230,160' : '90,60,15'},${0.18 + random(`ga${r}`) * 0.25})`; g.lineWidth = 1.2; g.beginPath(); g.arc(c, c, r, 0, 7); g.stroke(); }
  g.fillStyle = '#d9a640'; g.beginPath(); g.arc(c, c, 118, 0, 7); g.fill();
  g.strokeStyle = 'rgba(80,50,10,0.7)'; g.lineWidth = 3;
  g.beginPath(); g.arc(c, c, 12, 0, 7); g.stroke();
  for (let i = 0; i < 14; i++) { const a = (i / 14) * Math.PI * 2; g.beginPath(); g.moveTo(c + Math.cos(a) * 40, c + Math.sin(a) * 40); g.lineTo(c + Math.cos(a) * (60 + 50 * random(`ps${i}`)), c + Math.sin(a) * (60 + 50 * random(`ps${i}`))); g.stroke(); }
});
// thermal blanket / panels on the bus
const busTex = canvasTex(512, 256, (g) => {
  g.fillStyle = '#3a3530'; g.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 10; i++) { g.fillStyle = i % 2 ? '#4a423a' : '#2e2a26'; g.fillRect(i * 51.2 + 2, 6, 47, 244); }
  g.strokeStyle = 'rgba(255,220,160,0.25)'; g.lineWidth = 2; for (let i = 0; i < 10; i++) g.strokeRect(i * 51.2 + 2, 6, 47, 244);
  for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(255,255,255,${random(`bt${i}`) * 0.05})`; g.fillRect(random(`bx${i}`) * 512, random(`by${i}`) * 256, 6, 2); }
});
const foilTex = canvasTex(256, 256, (g) => {
  g.fillStyle = '#b07a2a'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 160; i++) { g.strokeStyle = `rgba(${random(`f${i}`) < 0.5 ? '255,220,140' : '60,35,10'},0.35)`; g.lineWidth = 1 + random(`fl${i}`) * 2;
    g.beginPath(); const x = random(`fx${i}`) * 256, y = random(`fy${i}`) * 256; g.moveTo(x, y); g.lineTo(x + (random(`fa${i}`) - 0.5) * 60, y + (random(`fb${i}`) - 0.5) * 60); g.stroke(); }
});

const M = {
  dish: new THREE.MeshPhysicalMaterial({color: '#e9e4da', roughness: 0.35, metalness: 0.15, clearcoat: 0.6, clearcoatRoughness: 0.25, side: THREE.DoubleSide}),
  dishBack: new THREE.MeshStandardMaterial({color: '#8d877d', roughness: 0.6, metalness: 0.4, side: THREE.DoubleSide}),
  bus: new THREE.MeshStandardMaterial({map: busTex, roughness: 0.5, metalness: 0.55}),
  foil: new THREE.MeshPhysicalMaterial({map: foilTex, color: '#ffffff', roughness: 0.28, metalness: 0.9, clearcoat: 0.5}),
  metal: new THREE.MeshStandardMaterial({color: '#9c968c', roughness: 0.35, metalness: 0.8}),
  dark: new THREE.MeshStandardMaterial({color: '#2a2724', roughness: 0.5, metalness: 0.6}),
  rtg: new THREE.MeshStandardMaterial({color: '#3b3632', roughness: 0.45, metalness: 0.7, emissive: new THREE.Color('#ff5a1a'), emissiveIntensity: 0.06}),
  record: new THREE.MeshPhysicalMaterial({map: recordTex, color: '#ffe2a0', roughness: 0.22, metalness: 1, clearcoat: 1, clearcoatRoughness: 0.08}),
};

// a cylinder between two points
const Rod: React.FC<{a: THREE.Vector3; b: THREE.Vector3; r: number; m: THREE.Material}> = ({a, b, r, m}) => {
  const d = b.clone().sub(a), L = d.length();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
  return <mesh position={a.clone().add(b).multiplyScalar(0.5)} quaternion={q} material={m}><cylinderGeometry args={[r, r, L, 8]} /></mesh>;
};
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// Voyager 1, metres. Dish (3.66 m) faces +Z; ten-sided bus behind it; booms for the RTGs, the science platform,
// the 13 m magnetometer and the two 10 m radio whips. Golden record on the bus's +X face.
const dishPts = Array.from({length: 24}, (_, i) => { const r = (i / 23) * 1.83; return new THREE.Vector2(r, (r * r) / (4 * 2.0)); });
export const RECORD_POS = V(1.0, 0.0, -0.05);
export const Voyager: React.FC<{feed: number}> = ({feed}) => (
  <group>
    {/* bus */}
    <mesh material={M.bus} rotation={[Math.PI / 2, 0, 0]} position={[0, 0, -0.1]}><cylinderGeometry args={[0.95, 0.95, 0.47, 10]} /></mesh>
    <mesh material={M.foil} rotation={[Math.PI / 2, 0, 0]} position={[0, 0, -0.42]}><cylinderGeometry args={[0.7, 0.88, 0.2, 10]} /></mesh>
    {/* dish: paraboloid opening toward +Z, rim, struts, feed */}
    <group position={[0, 0, 0.2]} rotation={[-Math.PI / 2, 0, 0]}>
      <mesh material={M.dish}><latheGeometry args={[dishPts, 72]} /></mesh>
      <mesh position={[0, 0.418, 0]} rotation={[Math.PI / 2, 0, 0]} material={M.metal}><torusGeometry args={[1.83, 0.025, 8, 96]} /></mesh>
    </group>
    {[0, 1, 2, 3].map((i) => { const a = (i / 4) * Math.PI * 2 + 0.4; return <Rod key={i} a={V(Math.cos(a) * 1.5, Math.sin(a) * 1.5, 0.48)} b={V(0, 0, 1.55)} r={0.012} m={M.metal} />; })}
    <mesh position={[0, 0, 1.6]} rotation={[Math.PI / 2, 0, 0]} material={M.dark}><cylinderGeometry args={[0.16, 0.1, 0.22, 16]} /></mesh>
    <mesh position={[0, 0, 1.72]}>
      <sphereGeometry args={[0.07, 16, 12]} />
      <meshBasicMaterial color={new THREE.Color('#ffb347').multiplyScalar(0.6 + 2.2 * feed)} toneMapped={false} />
    </mesh>
    {/* RTG boom: three finned cylinders */}
    <Rod a={V(-0.7, -0.5, -0.1)} b={V(-3.0, -2.0, -0.4)} r={0.035} m={M.metal} />
    {[0, 1, 2].map((i) => { const p = V(-1.6, -1.05, -0.22).lerp(V(-2.9, -1.93, -0.4), i / 2); return (
      <group key={i} position={p} rotation={[0, 0, 0.98]}>
        <mesh material={M.rtg}><cylinderGeometry args={[0.2, 0.2, 0.5, 6]} /></mesh>
        {[0, 1, 2, 3, 4, 5].map((k) => <mesh key={k} material={M.dark} rotation={[0, (k / 6) * Math.PI, 0]}><boxGeometry args={[0.62, 0.48, 0.02]} /></mesh>)}
      </group>
    ); })}
    {/* science boom with the scan platform (cameras) */}
    <Rod a={V(0.6, 0.6, -0.15)} b={V(2.3, 2.1, -0.5)} r={0.03} m={M.metal} />
    <group position={[2.4, 2.2, -0.5]}>
      <mesh material={M.foil}><boxGeometry args={[0.5, 0.4, 0.45]} /></mesh>
      <mesh position={[0.05, 0.05, 0.4]} rotation={[Math.PI / 2, 0, 0]} material={M.dark}><cylinderGeometry args={[0.1, 0.1, 0.5, 16]} /></mesh>
      <mesh position={[-0.18, 0.12, 0.35]} rotation={[Math.PI / 2, 0, 0]} material={M.dark}><cylinderGeometry args={[0.07, 0.07, 0.4, 16]} /></mesh>
    </group>
    {/* magnetometer boom (13 m) and the two plasma-wave whips */}
    <Rod a={V(-0.4, 0.85, -0.2)} b={V(-6.0, 11.5, -0.9)} r={0.018} m={M.metal} />
    <Rod a={V(0.2, -0.8, -0.3)} b={V(4.5, -9.0, -1.2)} r={0.008} m={M.metal} />
    <Rod a={V(-0.2, -0.8, -0.3)} b={V(-1.2, -9.8, -1.4)} r={0.008} m={M.metal} />
    {/* the golden record on the bus face */}
    <group position={RECORD_POS} rotation={[0, Math.PI / 2, 0]}>
      <mesh material={M.dark} position={[0, 0, -0.01]}><boxGeometry args={[0.36, 0.36, 0.02]} /></mesh>
      <mesh material={M.record} position={[0, 0, 0.005]}><circleGeometry args={[0.155, 96]} /></mesh>
    </group>
  </group>
);

const useStars = () => useMemo(() => {
  const P: number[] = [], C: number[] = [];
  for (let i = 0; i < 3500; i++) {
    const th = random(`sa${i}`) * Math.PI * 2, ph = Math.acos(2 * random(`sb${i}`) - 1);
    P.push(Math.sin(ph) * Math.cos(th), Math.cos(ph), Math.sin(ph) * Math.sin(th));
    const b = 0.25 + Math.pow(random(`sc${i}`), 3) * 0.9, w = random(`sw${i}`);
    const c = new THREE.Color(w < 0.15 ? '#ffd6a8' : w < 0.3 ? '#bcd0ff' : '#ffffff').multiplyScalar(b); C.push(c.r, c.g, c.b);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return g;
}, []);

// dust near the lens: parallax in every shot
const useMotes = () => useMemo(() => Array.from({length: 45}, (_, i) => ({
  x: (random(`mx${i}`) - 0.5) * 1.6, y: (random(`my${i}`) - 0.5) * 2.4, z: 0.3 + random(`mz${i}`) * 1.2,
  vx: (random(`mvx${i}`) - 0.5) * 0.04, vy: (random(`mvy${i}`) - 0.5) * 0.04, s: 0.004 + random(`ms${i}`) * 0.012, ph: random(`mp${i}`) * 6.28,
})), []);

const orbitGeo = (r: number) => new THREE.BufferGeometry().setFromPoints(Array.from({length: 257}, (_, i) => new THREE.Vector3(Math.cos((i / 256) * Math.PI * 2) * r, 0, Math.sin((i / 256) * Math.PI * 2) * r)));
const ORBITS = [1, 1.52, 5.2, 9.5, 19.2, 30.1].map(orbitGeo);
const AMBER = new THREE.Color('#ffb347');

// the path drawn so far, as a glowing tube
const trailMat = new THREE.MeshBasicMaterial({color: AMBER.clone().multiplyScalar(1.8), toneMapped: false});
const trailDim = new THREE.MeshBasicMaterial({color: AMBER.clone().multiplyScalar(0.35), toneMapped: false});
const Trail: React.FC<{u: number; w: number; dim?: boolean}> = ({u, w, dim}) => {
  const wq = Math.exp(Math.round(Math.log(w) * 12) / 12);   // width in steps, so the tube is rebuilt rarely
  const geo = useMemo(() => new THREE.TubeGeometry(PATH, 1400, wq, 6, false), [wq]);
  geo.setDrawRange(0, Math.max(1, Math.floor(u * 1400)) * 6 * 6);
  return <mesh geometry={geo} material={dim ? trailDim : trailMat} />;
};

export const Scene: React.FC<{t: number; tex: {day: THREE.Texture}}> = ({t, tex}) => {
  const {camera, scene, gl} = useThree();
  const r = rigAt(t);
  camera.position.copy(r.pos); camera.lookAt(r.target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = r.fov; pc.near = r.near; pc.far = r.far; pc.updateProjectionMatrix();
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;
  scene.background = new THREE.Color('#020205'); scene.fog = null;
  const stars = useStars(), motes = useMotes();
  const tt = t - r.cutAt;
  const camD = r.pos.distanceTo(r.target);

  // signal pulses leaving the dish (hook, radio) — rings travelling +Z
  const pulses = r.shot === 'probe' && t < T.cut3 ? [0, 1, 2, 3].map((i) => ((tt * 0.55 + i * 0.25) % 1)) : [];
  const feed = r.shot === 'probe' ? (t < T.cut1 ? 0.6 + 0.4 * Math.sin(t * 5) : t < T.cut3 ? 0.25 + 0.2 * Math.sin(t * 7) : 0.3) : 0;

  // system world state
  const u = headU(t), head = headAt(u);
  const sig = r.shot === 'system' && t >= T.cut3 ? ramp(t, T.light - 0.2, T.reach + 0.15) : 0;   // 0 at Voyager, 1 at Earth
  const earth = EARTH0.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), t >= T.cut3 ? 0.9 : 0);
  const sigPos = headAt(1).lerp(earth, sig);
  const arrived = t >= T.cut3 ? ramp(t, T.reach + 0.1, T.reach + 0.3) * (1 - ramp(t, T.reach + 0.9, T.cut4)) : 0;
  const gS = (px: number) => camD * Math.tan((r.fov * Math.PI) / 360) * 2 * (px / 1920);   // world size of px pixels at the target
  const sz = (p: THREE.Vector3, px: number) => p.distanceTo(r.pos) * Math.tan((r.fov * Math.PI) / 360) * 2 * (px / 1920);

  return (
    <>
      {/* the sky: stars and the Milky Way, always at infinity */}
      <group position={r.pos}>
        <points geometry={stars} scale={r.far * 0.8}>
          <pointsMaterial map={dot} size={r.shot === 'probe' ? 3.2 : 2.8} sizeAttenuation={false} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} />
        </points>
        <mesh scale={r.far * 0.85} rotation={[0.5, 0.3, 0.9]}>
          <sphereGeometry args={[1, 32, 16]} />
          <meshBasicMaterial map={milky} side={THREE.BackSide} transparent opacity={0.9} depthWrite={false} blending={THREE.AdditiveBlending} />
        </mesh>
      </group>
      {motes.map((m, i) => {
        const y = ((m.y + m.vy * tt + 1.2) % 2.4 + 2.4) % 2.4 - 1.2;
        const p = new THREE.Vector3(m.x + m.vx * tt, y, -m.z).applyMatrix4(camera.matrixWorld);
        return (
          <sprite key={'m' + i} position={p} scale={[m.s, m.s, 1]}>
            <spriteMaterial map={dot} color="#d8c0a0" transparent opacity={0.25 + 0.2 * Math.sin(tt * 1.3 + m.ph)} depthWrite={false} blending={THREE.AdditiveBlending} />
          </sprite>
        );
      })}

      {r.shot === 'probe' && (
        <>
          {/* the far Sun: a warm key from +Z (Earth and the Sun are nearly in line, behind the dish's gaze) */}
          <directionalLight position={[2, 1.5, 6]} intensity={2.4} color="#fff1dc" />
          <directionalLight position={[-3, 1, -5]} intensity={1.4} color="#ffb060" />
          <directionalLight position={[4, -2, -3]} intensity={0.5} color="#7f98ff" />
          <hemisphereLight args={['#3a3f5a', '#120c08', 0.35]} />
          <pointLight position={[0, 0, 1.9]} intensity={0.9 * feed} distance={4} decay={1.5} color="#ffa040" />
          <group rotation={[0.08, -0.25, 0.12]}>
            <Voyager feed={feed} />
            {pulses.map((p, i) => (
              <mesh key={i} position={[0, 0, 1.8 + p * 14]} scale={1.2 + p * 1.6}>
                <torusGeometry args={[1, 0.012, 8, 96]} />
                <meshBasicMaterial color={AMBER.clone().multiplyScalar(2.2)} transparent opacity={(1 - p) * 0.9 * (t < T.cut1 ? 1 : 0.45)} toneMapped={false} depthWrite={false} blending={THREE.AdditiveBlending} />
              </mesh>
            ))}
            {/* glints across the record while it is the subject */}
            {t > T.cut4 && (
              <pointLight position={[RECORD_POS.x + 0.6, 0.3 + 0.4 * Math.sin(tt * 0.8), -0.05 + 0.5 * Math.cos(tt * 0.8)]} intensity={0.9 * (1 - ramp(t, T.incase, T.incase + 1))} distance={2} decay={1.5} color="#ffd890" />
            )}
          </group>
          {/* Earth: a pale blue dot far beyond the dish (only the hook sees that way) */}
          <sprite position={[30, 10, 900]} scale={[14, 14, 1]}>
            <spriteMaterial map={dot} color="#6f9cff" transparent opacity={0.9} depthWrite={false} blending={THREE.AdditiveBlending} />
          </sprite>
          {/* the Sun, a bright star */}
          <sprite position={[-260, 160, 1400]} scale={[70, 70, 1]}>
            <spriteMaterial map={dot} color="#fff0d0" transparent depthWrite={false} blending={THREE.AdditiveBlending} />
          </sprite>
        </>
      )}

      {r.shot === 'system' && (
        <>
          <pointLight position={[0, 0, 0]} intensity={3} decay={0} color="#fff2dc" />
          <hemisphereLight args={['#5a5f7a', '#2a2018', 0.9]} />
          <directionalLight position={r.pos.clone().sub(r.target).normalize()} intensity={0.6} color="#c8d0ff" />
          {/* the Sun */}
          <sprite scale={[Math.max(gS(140), 0.8), Math.max(gS(140), 0.8), 1]}>
            <spriteMaterial map={dot} color="#ffe6b8" transparent depthWrite={false} blending={THREE.AdditiveBlending} />
          </sprite>
          <mesh scale={0.12}><sphereGeometry args={[1, 32, 16]} /><meshBasicMaterial color="#fff6e0" /></mesh>
          {/* planets' orbits: quiet grey lines */}
          {ORBITS.map((g, i) => (
            <lineLoop key={i} geometry={g}><lineBasicMaterial color="#7d7a86" transparent opacity={0.4} /></lineLoop>
          ))}
          {/* Earth */}
          <group position={earth}>
            <mesh scale={Math.max(0.09, sz(earth, 9))}><sphereGeometry args={[1, 48, 24]} /><meshStandardMaterial map={tex.day} roughness={0.8} emissive="#16305f" emissiveIntensity={0.6} /></mesh>
            <sprite scale={[sz(earth, 60 + 220 * arrived), sz(earth, 60 + 220 * arrived), 1]}>
              <spriteMaterial map={dot} color="#5f8fff" transparent opacity={0.85} depthWrite={false} blending={THREE.AdditiveBlending} />
            </sprite>
          </group>
          {/* Jupiter and Saturn, enlarged so they read */}
          <group position={JUP}>
            <mesh scale={Math.max(0.3, sz(JUP, 10))} rotation={[0.05, t * 0.4, 0]}><sphereGeometry args={[1, 64, 32]} /><meshStandardMaterial map={jupTex} roughness={0.7} /></mesh>
          </group>
          <group position={SAT}>
            <mesh scale={Math.max(0.26, sz(SAT, 9))} rotation={[0.1, t * 0.4, 0]}><sphereGeometry args={[1, 64, 32]} /><meshStandardMaterial map={satTex} roughness={0.7} /></mesh>
            <mesh scale={Math.max(0.26, sz(SAT, 9))} rotation={[-Math.PI / 2 + 0.45, 0, 0.2]}>
              <ringGeometry args={[1.25, 2.3, 96, 1]} />
              <meshStandardMaterial map={ringTex} transparent side={THREE.DoubleSide} roughness={0.8} depthWrite={false} />
            </mesh>
          </group>
          {/* the edge of the Sun's bubble (heliopause): a faint shell the path pierces */}
          {camD > 60 && (
            <mesh scale={HELIOPAUSE}>
              <sphereGeometry args={[1, 96, 48]} />
              <shaderMaterial transparent depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.FrontSide}
                uniforms={{uO: {value: (t >= T.cut3 ? 0.22 : 0.75) * ramp(camD, 50, 130)}}}
                vertexShader={`varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`}
                fragmentShader={`uniform float uO; varying vec3 vN; varying vec3 vV; void main(){ float f = pow(1.0 - abs(dot(vN, vV)), 3.0); gl_FragColor = vec4(vec3(0.35,0.5,1.0) * f * uO, 1.0); }`} />
            </mesh>
          )}
          {/* the path so far, and Voyager at its head */}
          <Trail u={t >= T.cut3 ? 1 : u} w={Math.max(0.01, gS(t >= T.cut3 ? 2 : 3.2))} dim={t >= T.cut3} />
          <sprite position={head} scale={[gS(t >= T.cut3 ? 70 : 90), gS(t >= T.cut3 ? 70 : 90), 1]}>
            <spriteMaterial map={dot} color={AMBER.clone().multiplyScalar(1.6)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
          </sprite>
          {t >= T.cut3 && t < T.reach && [0, 1, 2].map((i) => { const ph = ((t - T.cut3) * 0.8 + i / 3) % 1; return (
            <sprite key={'rg' + i} position={headAt(1)} scale={[gS(40 + 260 * ph), gS(40 + 260 * ph), 1]}>
              <spriteMaterial map={ring} color={AMBER.clone().multiplyScalar(1.4)} transparent opacity={0.7 * (1 - ph)} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
            </sprite>); })}
          {/* the signal: a bright pulse running home, its trail behind it */}
          {sig > 0 && sig < 1 && (
            <>
              {Array.from({length: 26}, (_, k) => {
                const q = Math.max(0, sig - (k + 1) * 0.008);
                const jit = new THREE.Vector3(random(`jx${k}`) - 0.5, random(`jy${k}`) - 0.5, random(`jz${k}`) - 0.5).multiplyScalar(gS(30) * (k / 26));
                return (
                  <sprite key={'st' + k} position={headAt(1).lerp(earth, q).add(jit)} scale={[gS(60 * (1 - k / 30)), gS(60 * (1 - k / 30)), 1]}>
                    <spriteMaterial map={dot} color={AMBER.clone().multiplyScalar(1.6)} transparent opacity={0.8 * (1 - k / 26)} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
                  </sprite>
                );
              })}
              <sprite position={sigPos} scale={[gS(150), gS(150), 1]}>
                <spriteMaterial map={dot} color={AMBER.clone().multiplyScalar(2.4)} transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
              </sprite>
              <line>
                <bufferGeometry><bufferAttribute attach="attributes-position" args={[new Float32Array([...headAt(1).toArray(), ...sigPos.toArray()]), 3]} /></bufferGeometry>
                <lineBasicMaterial color={AMBER.clone().multiplyScalar(2)} toneMapped={false} />
              </line>
            </>
          )}
        </>
      )}
    </>
  );
};
export {uAtDist};
