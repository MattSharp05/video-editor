import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {random} from 'remotion';
import {camAt, FOV, spinAt} from './cam';
import {REG, DMG, stateAt} from './state';
import {T} from './timeline';

const NOISE = /* glsl */ `
float h3(vec3 p){ p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vn(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p){ return 0.55 * vn(p) + 0.3 * vn(p * 2.03) + 0.15 * vn(p * 4.1); }
`;

const brainMaterial = () => {
  const m = new THREE.MeshPhysicalMaterial({color: '#2b2522', roughness: 0.34, metalness: 0.0, clearcoat: 1, clearcoatRoughness: 0.12, sheen: 0.3, sheenColor: new THREE.Color('#5a4030')});
  const u = {
    uT: {value: 0}, uSliver: {value: 0}, uFlood: {value: 0}, uGrey: {value: 0}, uScanY: {value: 2}, uScanL: {value: 0},
    uRc: {value: [REG.motor.c, REG.broca.c, REG.vision.c]}, uRr: {value: [REG.motor.r, REG.broca.r, REG.vision.r]}, uRl: {value: [0, 0, 0]},
    uFill: {value: 0}, uFillL: {value: 0}, uWave: {value: 0}, uWaveL: {value: 0},
    uDc: {value: DMG.map((d) => d.c)}, uDl: {value: [0, 0, 0]}, uMs: {value: 0}, uGlobal: {value: 1},
  };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vBp;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvBp = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vBp;
uniform float uT, uSliver, uFlood, uGrey, uScanY, uScanL, uFill, uFillL, uWave, uWaveL, uMs, uGlobal;
uniform vec3 uRc[3]; uniform vec3 uRr[3]; uniform float uRl[3]; uniform vec3 uDc[3]; uniform float uDl[3];
${NOISE}`)
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );', `vec4 diffuseColor = vec4( diffuse, opacity );
  float front = smoothstep(0.66, 0.74, vBp.x);
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.30, 0.30, 0.31), uGrey * (1.0 - front));`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  {
  vec3 p = vBp;
  float a = uSliver * front * (0.7 + 0.3 * vn(p * 7.0));
  a = max(a, uFlood * smoothstep(0.0, 0.25, (1.0 - p.x) * 0.5 - (1.0 - uFlood) * 1.2 + 0.25) * (0.35 + 0.45 * vn(p * 6.0)));
  for (int i = 0; i < 3; i++) { float e = length((p - uRc[i]) / uRr[i]); a = max(a, uRl[i] * smoothstep(1.0, 0.55, e) * (0.75 + 0.25 * vn(p * 9.0 + float(i)))); }
  float n = fbm(p * 2.6 + 3.0);
  a = max(a, uFillL * smoothstep(n - 0.04, n + 0.04, uFill) * (0.25 + 0.5 * vn(p * 5.0 + vec3(uT * 0.7))) * (0.6 + 0.4 * step(0.5, vn(p * 3.0 + 7.0))));
  float sp = step(0.62, vn(p * 6.5)) * step(uScanY, p.y);
  a = max(a, uScanL * sp * 0.9);
  float band = exp(-pow((p.x + uWave) / 0.2, 2.0));
  a = max(a, uWaveL * band * 0.75 * (0.6 + 0.4 * vn(p * 6.0)));
  a *= 0.85 + 0.15 * vn(p * 5.0 + vec3(uT * 1.7));
  vec3 inj = vec3(0.0);
  for (int i = 0; i < 3; i++) { float d = length(p - uDc[i]);
    a *= 1.0 - uDl[i] * smoothstep(0.24, 0.13, d);
    diffuseColor.rgb *= 1.0 - 0.8 * uDl[i] * smoothstep(0.24, 0.13, d);
    inj += vec3(1.0, 0.18, 0.08) * uDl[i] * smoothstep(0.2, 0.1, d) * 0.15; }
  
  vec3 heat = mix(vec3(0.6, 0.12, 0.01), vec3(1.0, 0.5, 0.1), smoothstep(0.1, 0.8, a));
  heat = mix(heat, vec3(1.0, 0.8, 0.5), smoothstep(0.9, 1.0, a) * 0.6);
  totalEmissiveRadiance += heat * a * 1.1 * uGlobal + inj * 2.0;
  }`);
  };
  m.customProgramCacheKey = () => 'brain-v1';
  return {m, u};
};

// The world behind: a dim web of neurons (points joined by thin lines) far around the brain.
const useWeb = () => useMemo(() => {
  const N = 900, P: number[] = [], L: number[] = [];
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i < N; i++) {
    const th = random(`a${i}`) * Math.PI * 2, ph = Math.acos(2 * random(`b${i}`) - 1), r = 9 + random(`c${i}`) * 14;
    const v = new THREE.Vector3(r * Math.sin(ph) * Math.cos(th), r * Math.cos(ph) * 0.7, r * Math.sin(ph) * Math.sin(th));
    pts.push(v); P.push(v.x, v.y, v.z);
  }
  for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) if (pts[i].distanceTo(pts[j]) < 2.6 && random(`l${i}-${j}`) < 0.5) L.push(...pts[i].toArray(), ...pts[j].toArray());
  const gp = new THREE.BufferGeometry(); gp.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  const gl = new THREE.BufferGeometry(); gl.setAttribute('position', new THREE.Float32BufferAttribute(L, 3));
  const D: number[] = [];
  for (let i = 0; i < 260; i++) D.push((random(`dx${i}`) - 0.5) * 9, (random(`dy${i}`) - 0.5) * 7, (random(`dz${i}`) - 0.5) * 9);
  const gd = new THREE.BufferGeometry(); gd.setAttribute('position', new THREE.Float32BufferAttribute(D, 3));
  return {gp, gl, gd};
}, []);

const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.35, 'rgba(255,255,255,0.5)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();

// energy: particles streaming up into the brain from below
const useStreams = () => useMemo(() => {
  const n = 500, P = new Float32Array(n * 3), seeds = Array.from({length: n}, (_, i) => [random(`s${i}`), random(`t${i}`), random(`u${i}`)]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  return {g, P, seeds, n};
}, []);

export const Scene: React.FC<{t: number; geo: THREE.BufferGeometry}> = ({t, geo}) => {
  const {camera, scene, gl} = useThree();
  const {m, u} = useMemo(brainMaterial, []);
  const web = useWeb();
  const st = useStreams();
  const s = stateAt(t);
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  (camera as THREE.PerspectiveCamera).fov = FOV; (camera as THREE.PerspectiveCamera).updateProjectionMatrix();
  const bg = new THREE.Color('#0b0806').lerp(new THREE.Color('#060a18'), s.night);
  scene.background = bg; scene.fog = new THREE.Fog(bg, 9, 26);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;
  Object.assign(u, {});
  u.uT.value = t; u.uSliver.value = s.sliver; u.uFlood.value = s.flood; u.uGrey.value = s.grey; u.uScanY.value = s.scanY; u.uScanL.value = s.scanL;
  u.uRl.value = s.reg; u.uFill.value = s.fill; u.uFillL.value = s.fillL; u.uWave.value = s.wave; u.uWaveL.value = s.waveL; u.uDl.value = s.dmg; u.uMs.value = s.mythSpot; u.uGlobal.value = s.global;
  // how much of the brain glows, for the light it throws on the stage
  const glow = Math.max(s.sliver * 0.15, s.flood, s.fillL * Math.min(1, s.fill), s.reg.reduce((a, b) => a + b, 0) * 0.25, s.waveL * 0.4, s.scanL * 0.3) * s.global;
  const spin = spinAt(t);
  for (let i = 0; i < st.n; i++) {
    const [a, b, c] = st.seeds[i]; const k = ((t * (0.35 + 0.3 * a) + b) % 1);
    const ang = c * Math.PI * 2 + k * 2.2, r = 2.2 * (1 - k) + 0.15;
    st.P[i * 3] = Math.cos(ang) * r; st.P[i * 3 + 1] = -2.6 + k * 2.6; st.P[i * 3 + 2] = Math.sin(ang) * r;
  }
  st.g.attributes.position.needsUpdate = true;
  const ringR = Math.sqrt(Math.max(0, 1.15 - s.scanY * s.scanY * 0.8)) * 1.15;
  const drift = t * 0.012;
  return (
    <>
      <hemisphereLight args={[new THREE.Color('#8a7a6a').lerp(new THREE.Color('#4a5a9a'), s.night), '#0a0806', 0.35]} />
      <directionalLight position={[-3, 5, -4]} intensity={1.6} color={new THREE.Color('#ffd9b0').lerp(new THREE.Color('#9fb4ff'), s.night)} />
      <directionalLight position={[4, 2.5, 5]} intensity={2.2} color={new THREE.Color('#c8d8ff')} />
      <pointLight position={[0, 0.2, 0]} intensity={14 * glow} distance={9} decay={1.6} color="#ffa040" />
      <group rotation={[0, spin, 0]}>
        <mesh geometry={geo} material={m} />
      </group>
      {/* scanner ring */}
      {s.ring > 0.01 && (
        <mesh position={[0, s.scanY, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[Math.max(0.2, ringR), 0.018, 8, 96]} />
          <meshBasicMaterial color={new THREE.Color('#ffe2b0').multiplyScalar(2.5)} transparent opacity={s.ring} toneMapped={false} />
        </mesh>
      )}
      {/* stage: a dark glossy floor that catches the brain's light */}
      <mesh position={[0, -1.25, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[30, 64]} />
        <meshLambertMaterial color="#0a0705" />
      </mesh>
      {/* energy streams */}
      {s.hunger > 0.01 && (
        <points geometry={st.g}>
          <pointsMaterial map={dot} size={0.09} color={new THREE.Color('#ffb347').multiplyScalar(1.6)} transparent opacity={s.hunger * (1 - s.blaze * 0.6)} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </points>
      )}
      {/* the neuron web: the film's world, dim and slow */}
      <group rotation={[0, drift, 0]}>
        <points geometry={web.gp}>
          <pointsMaterial map={dot} size={0.28} color={new THREE.Color('#ffb347').lerp(new THREE.Color('#7f99ff'), s.night).multiplyScalar(0.55 + 0.5 * s.blaze)} transparent depthWrite={false} blending={THREE.AdditiveBlending} />
        </points>
        <lineSegments geometry={web.gl}>
          <lineBasicMaterial color={new THREE.Color('#6a4a2a').lerp(new THREE.Color('#2a3a6a'), s.night)} transparent opacity={0.35 + 0.3 * s.blaze} />
        </lineSegments>
      </group>
      {/* soft dust near the lens */}
      <points geometry={web.gd} rotation={[0, drift * 3, 0]}>
        <pointsMaterial map={dot} size={0.05} color="#d8b890" transparent opacity={0.35} depthWrite={false} blending={THREE.AdditiveBlending} />
      </points>
      {/* moon for the sleep beat */}
      {s.night > 0.01 && (
        <mesh position={[5.5, 3.8, 3.0]}>
          <sphereGeometry args={[0.7, 32, 16]} />
          <meshBasicMaterial color={new THREE.Color('#cfd8ff').multiplyScalar(1.4)} transparent opacity={s.night} toneMapped={false} fog={false} />
        </mesh>
      )}
    </>
  );
};
export {T};
