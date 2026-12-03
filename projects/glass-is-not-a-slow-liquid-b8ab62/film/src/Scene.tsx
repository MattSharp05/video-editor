import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, FOV, WIN, paneCenter, DISC} from './cam';
import {stateAt} from './state';
import {T, CUT1, CUT2} from './timeline';

// ---------- geometry: a glass slab whose thickness varies over its face ----------
// map(u,v) -> [x,y] on the face; th(u,v) -> thickness (centred on z = 0); wob(u,v) -> a small z wave (old glass is wavy).
type F2 = (u: number, v: number) => number;
type Slab = {geo: THREE.BufferGeometry; set: (th: F2, wob?: F2, dy?: F2) => void};
const slab = (nx: number, ny: number, map: (u: number, v: number) => [number, number], edges: ('u0' | 'u1' | 'v0' | 'v1')[], uvScale: (q: number) => number = (q) => q): Slab => {
  const grid = (nx + 1) * (ny + 1);
  const edgeLen = (e: string) => (e[0] === 'u' ? ny : nx) + 1;
  const sideCount = edges.reduce((a, e) => a + edgeLen(e) * 2, 0);
  const N = grid * 2 + sideCount;
  const P = new Float32Array(N * 3), idx: number[] = [];
  const g = (i: number, j: number) => j * (nx + 1) + i;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const a = g(i, j), b = g(i + 1, j), c = g(i + 1, j + 1), d = g(i, j + 1);
    idx.push(a, b, c, a, c, d);                                   // front (+z)
    idx.push(grid + a, grid + c, grid + b, grid + a, grid + d, grid + c); // back
  }
  // side strips: pairs (front, back) along each edge
  const sides: {e: string; base: number; n: number}[] = [];
  let base = grid * 2;
  for (const e of edges) {
    const n = edgeLen(e); sides.push({e, base, n});
    for (let k = 0; k < n - 1; k++) {
      const f0 = base + k * 2, b0 = f0 + 1, f1 = f0 + 2, b1 = f0 + 3;
      if (e === 'v0' || e === 'u1') idx.push(f0, b0, b1, f0, b1, f1); else idx.push(f0, b1, b0, f0, f1, b1);
    }
    base += n * 2;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(P, 3)); geo.setIndex(idx);
  const uv = new Float32Array(N * 2);
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const [x0, y0] = map(i / nx, j / ny), x = uvScale(x0), y = uvScale(y0); uv[g(i, j) * 2] = uv[(grid + g(i, j)) * 2] = x; uv[g(i, j) * 2 + 1] = uv[(grid + g(i, j)) * 2 + 1] = y; }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  const set = (th: F2, wob: F2 = () => 0, dy: F2 = () => 0) => {
    const put = (o: number, u: number, v: number, s: number) => {
      const [x, y] = map(u, v); P[o * 3] = x; P[o * 3 + 1] = y + dy(u, v); P[o * 3 + 2] = wob(u, v) + s * th(u, v) / 2;
    };
    for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = i / nx, v = j / ny; put(g(i, j), u, v, 1); put(grid + g(i, j), u, v, -1); }
    for (const s of sides) for (let k = 0; k < s.n; k++) {
      const q = k / (s.n - 1);
      const [u, v] = s.e === 'u0' ? [0, q] : s.e === 'u1' ? [1, q] : s.e === 'v0' ? [q, 0] : [q, 1];
      put(s.base + k * 2, u, v, 1); put(s.base + k * 2 + 1, u, v, -1);
    }
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere();
  };
  return {geo, set};
};
// a pane, thick edge at the bottom (v = 0), a little wavy
const paneTh = (seed: number): F2 => (u, v) => WIN.thin + (WIN.thick - WIN.thin) * Math.pow(1 - v, 1.3) + 0.004 * Math.sin(u * 9 + seed) * Math.sin(v * 7 + seed * 2);
const paneWob = (seed: number): F2 => (u, v) => 0.003 * Math.sin(u * 6.5 + v * 3 + seed) + 0.002 * Math.sin(v * 11 - u * 4 + seed * 3);
const paneMap = (u: number, v: number): [number, number] => [(u - 0.5) * WIN.pw, (v - 0.5) * WIN.ph];
const makePane = (seed: number) => { const s = slab(24, 30, paneMap, ['u0', 'u1', 'v0', 'v1']); s.set(paneTh(seed), paneWob(seed)); return s; };
// the crown disc: polar grid; thick bullseye in the middle, wavy rings, a bead at the rim
export const R_DISC = 1.5;
const discTh: F2 = (u, v) => 0.035 * (1 - 0.55 * v) + 0.12 * Math.exp(-Math.pow(v / 0.11, 2)) + 0.007 * Math.sin(v * 38 + Math.sin(u * Math.PI * 2 * 3) * 1.5) + 0.02 * Math.exp(-Math.pow((1 - v) / 0.035, 2));

// ---------- textures ----------
const canvasTex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const backTex = canvasTex(256, 512, (x) => {
  const g = x.createRadialGradient(128, 230, 10, 128, 260, 300);
  g.addColorStop(0, '#ffe2a0'); g.addColorStop(0.22, '#e08a2a'); g.addColorStop(0.55, '#4a200a'); g.addColorStop(1, '#0a0605');
  x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  x.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 9; i++) { x.fillStyle = `rgba(255,200,120,${0.05 + 0.04 * random(`ray${i}`)})`; const cx = 40 + random(`rx${i}`) * 176, w = 6 + random(`rw${i}`) * 18;
    x.beginPath(); x.moveTo(cx - w, 0); x.lineTo(cx + w, 0); x.lineTo(cx + w * 3 - 40, 512); x.lineTo(cx - w * 3 - 40, 512); x.fill(); }
});
const heatTex = canvasTex(512, 512, (x) => {
  const g = x.createRadialGradient(256, 256, 0, 256, 256, 256);
  g.addColorStop(0, '#ffffff'); g.addColorStop(0.1, '#ffd060'); g.addColorStop(0.3, '#ff8a20'); g.addColorStop(0.8, '#c03a08'); g.addColorStop(0.97, '#ff7a1a'); g.addColorStop(1, '#ffb050');
  x.fillStyle = g; x.fillRect(0, 0, 512, 512);
  x.globalCompositeOperation = 'multiply';
  for (let r = 30; r < 250; r += 9) { x.strokeStyle = `rgba(150,60,20,${0.25 + 0.2 * random(`hr${r}`)})`; x.lineWidth = 3; x.beginPath(); x.arc(256 + 3 * Math.sin(r), 256, r, 0, Math.PI * 2); x.stroke(); }
});
const dot = canvasTex(64, 64, (x) => { const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); });
const blob = canvasTex(128, 128, (x) => { const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,0.8)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); });

const glassMat = (env: THREE.Texture, tint = '#f6dcac') => new THREE.MeshPhysicalMaterial({
  color: tint, metalness: 0, roughness: 0.05, transmission: 1, thickness: 0.06, ior: 1.5,
  attenuationColor: new THREE.Color('#d9a85a'), attenuationDistance: 0.13, envMap: env, envMapIntensity: 0.45,
  clearcoat: 0.3, clearcoatRoughness: 0.04, specularIntensity: 1});

// a glowing amber line along a pane's thick edge (pane-local: bottom edge, front face) = "this is the thick edge"
const EdgeGlow: React.FC<{o: number}> = ({o}) => o <= 0.01 ? null : (
  <mesh position={[0, -WIN.ph / 2 + 0.004, WIN.thick / 2 + 0.004]}>
    <boxGeometry args={[WIN.pw * 0.94, 0.008, 0.008]} />
    <meshBasicMaterial color={new THREE.Color('#ffb347').multiplyScalar(1.5)} transparent opacity={o} toneMapped={false} blending={THREE.AdditiveBlending} depthWrite={false} />
  </mesh>
);

const STARS_N = 700;
const STARS = (() => { const N = STARS_N, P: number[] = [];
  for (let i = 0; i < N; i++) { const a = random(`sa${i}`) * Math.PI * 2, r = 9 + random(`sr${i}`) * 14, y = (random(`sy${i}`) - 0.35) * 18;
    // a loose spiral: more stars along two arms
    const arm = random(`sm${i}`) < 0.6 ? (Math.floor(random(`sk${i}`) * 2) * Math.PI + r * 0.35) : a;
    P.push(Math.cos(arm) * r, y * 0.6 + 1.9, Math.sin(arm) * r - 6); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return g; })();
const DUST = (() => { const N = 260, P: number[] = [];
  for (let i = 0; i < N; i++) P.push((random(`dx${i}`) - 0.5) * 7, random(`dy${i}`) * 4.2, (random(`dz${i}`) - 0.3) * 4);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return g; })();

// window slot of pane k (k = row * 2 + col)
const slot = (k: number) => paneCenter(k % 2, Math.floor(k / 2));
// disc panes: four around the bullseye; each one's thick edge faces the middle of the disc
export const DISC_PANES = [[-0.42, 0.5], [0.42, 0.5], [-0.42, -0.5], [0.42, -0.5]].map(([x, y]) => ({x, y, roll: y > 0 ? 0 : Math.PI}));

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const panes = useMemo(() => [0, 1, 2, 3, 4, 5].map((k) => makePane(k * 1.7 + 0.4)), []);
  const discPanes = useMemo(() => [0, 1, 2, 3].map((k) => makePane(k * 2.3 + 5)), []);
  const glass = useMemo(() => glassMat(env), [env]);
  const disc = useMemo(() => { const s = slab(96, 40, (u, v) => [Math.cos(u * Math.PI * 2) * v * R_DISC, Math.sin(u * Math.PI * 2) * v * R_DISC], ['v1'], (q) => q / (2 * R_DISC) + 0.5); s.set(discTh); return s; }, []);
  const discMat = useMemo(() => { const m = glassMat(env, '#f2d2a0'); m.emissiveMap = heatTex; m.emissive = new THREE.Color('#ffffff'); return m; }, [env]);
  const drip = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#ffb347', roughness: 0.04, clearcoat: 1, transparent: true, opacity: 0.85, emissive: new THREE.Color('#8a4a10'), envMap: env, envMapIntensity: 1.0}), [env]);
  const lead = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#2b2622', metalness: 0.85, roughness: 0.38, envMap: env, envMapIntensity: 0.9, clearcoat: 0.3}), [env]);
  const stone = useMemo(() => new THREE.MeshStandardMaterial({color: '#4a3d33', roughness: 0.8, envMap: env, envMapIntensity: 0.3}), [env]);
  const stars = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshBasicMaterial({color: '#d8e6ff', toneMapped: false}), STARS_N);
    const P = STARS.attributes.position, m4 = new THREE.Matrix4();
    for (let i = 0; i < STARS_N; i++) { const r = 0.05 + 0.1 * Math.pow(random(`ss${i}`), 3); m4.makeScale(r, r, r).setPosition(P.getX(i), P.getY(i), P.getZ(i)); m.setMatrixAt(i, m4); }
    return m; }, []);
  const s = stateAt(t);
  (stars.material as THREE.MeshBasicMaterial).color.set('#d8e6ff').multiplyScalar(1.6 * s.time);
  glass.envMapIntensity = 0.45 * (1 - s.time);
  // the myth pane (bottom-left) slumps: thicker toward the bottom, the bottom bellies down
  if (s.shot === 0) {
    const base = paneTh(0.4), wob = paneWob(0.4), k = s.sag;
    panes[0].set((u, v) => base(u, v) * (1 + k * 2.2 * Math.pow(1 - v, 3)), wob, (u, v) => -k * 0.03 * Math.pow(1 - v, 4) * Math.sin(Math.PI * u));
  }
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.01; pc.far = 80; pc.updateProjectionMatrix();
  scene.background = new THREE.Color('#0a0605'); scene.fog = new THREE.Fog('#0a0605', 9, 28);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;

  const Wt = 2 * WIN.pw + 3 * WIN.lead, Ht = 3 * WIN.ph + 4 * WIN.lead, cy = WIN.y0 - WIN.lead + Ht / 2;
  const showWindow = s.shot !== 1;
  // pane transforms
  const paneXf = (k: number) => {
    const p = slot(k);
    if (s.shot === 0) { const o = k === 0 ? s.show : 0;
      return {p: p.clone().add(new THREE.Vector3(0.12 * o, 0.05 * o, 0.55 * o)), roll: 0, tilt: 0, yaw: 1.4 * o, edge: s.edgeA * (k === 1 ? 1 : k === 0 ? 1 - s.show : 0)}; }
    const last = k === 5, f = last ? s.flyLast : s.fly(k);
    const start = new THREE.Vector3(2.6 + 0.3 * k, 1.0 + 0.45 * k, 1.6);
    const ease = 1 - Math.pow(1 - f, 3);
    const q = start.clone().lerp(p, ease); q.z = p.z + 1.2 * (1 - ramp01((f - 0.65) / 0.35));
    const r0 = [Math.PI / 2, -Math.PI / 2, Math.PI, Math.PI / 2, -Math.PI / 2, Math.PI / 2][k];
    const roll = last ? r0 + (Math.PI - r0) * ease : r0 * (1 - ease);
    return {p: q, roll, tilt: (1 - ease) * 0.6, edge: (f > 0 ? 1 : 0) * (last ? 1 : 1 - 0.55 * s.finale), vis: f > 0.001};
  };
  // disc
  const spin = t < CUT1 ? 0 : Math.min(t, T.cut) * 6.5 + Math.max(0, t - T.cut) * 0.0;
  const spread = 0.22 + 0.78 * s.spread;
  discMat.emissiveIntensity = 0.5 * s.heat; discMat.transmission = 0.12 + 0.88 * (1 - s.heat);
  discMat.color.set('#f2d2a0').multiplyScalar(0.25 + 0.75 * (1 - s.heat));
  const timeRot = s.time > 0 ? Math.pow(s.years, 2) * 5.5 : 0;
  return (
    <>
      <hemisphereLight args={['#6a5a52', '#0a0605', 0.55]} />
      <directionalLight position={[-3, 4, -4]} intensity={2.6} color="#ffb860" />
      <directionalLight position={[3, 2.5, 5]} intensity={1.2} color="#ffd8a8" />
      <directionalLight position={[-5, 1.5, 3]} intensity={0.8} color="#c8d6ff" />
      {/* stage */}
      <mesh position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[40, 64]} />
        <meshStandardMaterial color="#120c09" roughness={0.28} envMap={env} envMapIntensity={0.2} />
      </mesh>
      {/* stars: time running (shot 0 only) */}
      {s.shot === 0 && s.time > 0.01 && (
        <group rotation={[0.25, timeRot, 0]}><primitive object={stars} /></group>
      )}
      <points geometry={DUST} rotation={[0, t * 0.02, 0]}>
        <pointsMaterial map={dot} size={0.05} color="#ffc070" transparent opacity={0.5} depthWrite={false} blending={THREE.AdditiveBlending} />
      </points>
      {showWindow && (
        <group>
          {/* warm light behind the window (dims while time runs, so the stars read) */}
          <mesh position={[0, cy + 0.1, -1.3]} visible={s.time < 0.98}>
            <planeGeometry args={[5.5, 7.5]} />
            <meshBasicMaterial map={backTex} toneMapped={false} color={new THREE.Color('#ffffff').multiplyScalar(1.0 * (1 - s.time))} />
          </mesh>
          {/* stone frame and sill */}
          {[[-1, 0], [1, 0]].map(([sx], i) => <mesh key={`fv${i}`} material={stone} position={[sx * (Wt / 2 + 0.09), cy, 0]}><boxGeometry args={[0.18, Ht + 0.36, 0.34]} /></mesh>)}
          <mesh material={stone} position={[0, cy + Ht / 2 + 0.09, 0]}><boxGeometry args={[Wt + 0.36, 0.18, 0.34]} /></mesh>
          <mesh material={stone} position={[0, WIN.y0 - WIN.lead - 0.12, 0.05]}><boxGeometry args={[Wt + 0.6, 0.24, 0.5]} /></mesh>
          <mesh material={stone} position={[0, (WIN.y0 - WIN.lead - 0.24) / 2, 0]}><boxGeometry args={[Wt + 0.4, WIN.y0 - WIN.lead - 0.24, 0.38]} /></mesh>
          {/* lead came */}
          {[-1, 0, 1].map((k) => <mesh key={`cv${k}`} material={lead} position={[k * (WIN.pw + WIN.lead), cy, 0]}><boxGeometry args={[WIN.lead, Ht, 0.095]} /></mesh>)}
          {[0, 1, 2, 3].map((k) => <mesh key={`ch${k}`} material={lead} position={[0, WIN.y0 - WIN.lead / 2 + k * (WIN.ph + WIN.lead), 0]}><boxGeometry args={[Wt, WIN.lead, 0.095]} /></mesh>)}
          {/* panes */}
          {panes.map((pn, k) => { const x = paneXf(k) as ReturnType<typeof paneXf> & {vis?: boolean}; if (x.vis === false) return null;
            return (
              <group key={k} position={x.p} rotation={[x.tilt, (x as {yaw?: number}).yaw ?? 0, x.roll]}>
                <mesh geometry={pn.geo} material={glass} />
                <EdgeGlow o={x.edge} />
              </group>
            ); })}
          {/* the myth's drip under the bottom-left pane */}
          {s.shot === 0 && s.sag > 0.01 && (() => { const c = slot(0), y0 = WIN.y0 - WIN.lead; return (
            <group position={[c.x + 0.05, y0 + 0.01, 0.31]}>
              {/* the glass "flowing" out of the pane's foot, over the sill to its front edge */}
              <mesh material={drip} position={[0, 0.005, -0.15]} scale={[0.07 * Math.min(1, s.sag * 2) + 0.001, 0.018 * Math.min(1, s.sag * 2) + 0.001, 0.17 * Math.min(1, s.sag * 1.6) + 0.001]}><sphereGeometry args={[1, 24, 16]} /></mesh>
              <mesh material={drip} position={[0, -0.12 * s.sag, 0]} scale={[0.04, 0.13 * s.sag + 0.001, 0.035]}><sphereGeometry args={[1, 24, 16]} /></mesh>
              <mesh material={drip} position={[0, -0.06 - 0.26 * s.sag, 0.0]} scale={[0.075 * s.sag + 0.001, 0.095 * s.sag + 0.001, 0.07 * s.sag + 0.001]}><sphereGeometry args={[1, 32, 20]} /></mesh>
            </group>); })()}
          <mesh position={[0, 0.004, 0.2]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[3.2, 1.4]} /><meshBasicMaterial map={blob} transparent depthWrite={false} /></mesh>
        </group>
      )}
      {s.shot === 1 && (
        <group position={DISC}>
          <pointLight position={[0.6, 0.8, 1.4]} intensity={6 * s.heat} distance={6} color="#ff8a30" />
          {/* the glow behind the glassmaker's disc */}
          <mesh position={[0, 0.2, -2.6]}><planeGeometry args={[9, 9]} /><meshBasicMaterial map={backTex} color={new THREE.Color('#ffffff').multiplyScalar(0.5 - 0.15 * s.heat)} toneMapped={false} /></mesh>
          {/* the rod (pontil) */}
          <group rotation={[0.12, -0.75, 0]}><mesh material={lead} position={[0, 0, -1.85]}><boxGeometry args={[0.05, 0.05, 3.6]} /></mesh></group>
          <group position={[0, 0, -0.25 * s.lift]}>
            <mesh geometry={disc.geo} material={discMat} rotation={[0, 0, spin]} scale={[spread, spread, 1.6 - 0.6 * s.spread]} />
          </group>
          {/* scribe lines: four rectangles drawn round the bullseye */}
          {s.scribe > 0.01 && s.lift < 0.05 && DISC_PANES.map((d, k) => (
            <group key={`sc${k}`} position={[d.x, d.y, 0.075]}>
              {[[0, WIN.ph / 2, WIN.pw, 0.012], [0, -WIN.ph / 2, WIN.pw, 0.012], [WIN.pw / 2, 0, 0.012, WIN.ph], [-WIN.pw / 2, 0, 0.012, WIN.ph]].map(([x, y, w, h], j) => (
                <mesh key={j} position={[x, y, 0]} scale={[w > 0.1 ? s.scribe : 1, h > 0.1 ? s.scribe : 1, 1]}>
                  <planeGeometry args={[w, h]} />
                  <meshBasicMaterial color={new THREE.Color('#ffd27a').multiplyScalar(1.8)} toneMapped={false} transparent opacity={0.95} />
                </mesh>
              ))}
            </group>
          ))}
          {/* the panes lift out; each shows its thick edge (toward the bullseye) */}
          {s.lift > 0.01 && DISC_PANES.map((d, k) => (
            <group key={`dp${k}`} position={[d.x * (1 + 0.35 * s.lift), d.y * (1 + 0.3 * s.lift), 0.02 + 0.75 * s.lift]} rotation={[(d.y > 0 ? -1 : 1) * 0.55 * s.lift, (d.x > 0 ? 1 : -1) * 0.35 * s.lift, d.roll]}>
              <mesh geometry={discPanes[k].geo} material={glass} />
              <EdgeGlow o={s.lift} />
            </group>
          ))}
        </group>
      )}
    </>
  );
};
export {CUT2};
const ramp01 = (x: number) => { const y = Math.min(1, Math.max(0, x)); return y * y * (3 - 2 * y); };
