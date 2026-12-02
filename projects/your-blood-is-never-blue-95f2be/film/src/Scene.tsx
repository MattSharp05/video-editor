import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {random} from 'remotion';
import {camAt, FOV, ARM, VEIN} from './cam';
import {stateAt} from './state';
import {RED_PATHS, BLUE_PATHS, Path} from './photons';

const NOISE = /* glsl */ `
float h3(vec3 p){ p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vn(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p){ return 0.55 * vn(p) + 0.3 * vn(p * 2.03) + 0.15 * vn(p * 4.1); }
`;
const taper = (x: number) => 1 - 0.05 * (x - ARM.x0) / (ARM.x1 - ARM.x0);

// the forearm's skin: an elliptical tube along x, slightly tapered toward the cut end
const armGeo = () => {
  const g = new THREE.CylinderGeometry(1, 1, ARM.x1 - ARM.x0, 128, 64, true);
  g.rotateZ(-Math.PI / 2); // axis y -> x (top of cylinder at +x)
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), k = taper(x);
    p.setY(i, p.getY(i) * ARM.ry * k); p.setZ(i, p.getZ(i) * ARM.rz * k);
  }
  g.computeVertexNormals();
  return g;
};
// the vein line on the skin: a thin band over the top, slightly proud of the surface, soft at its edges
const ribbonGeo = (half: number, lift: number) => {
  const g = new THREE.CylinderGeometry(1, 1, ARM.x1 - ARM.x0 - 0.02, 24, 64, true, 1.5 * Math.PI - half, half * 2);
  g.rotateZ(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), k = taper(x) * lift;
    p.setY(i, p.getY(i) * ARM.ry * k); p.setZ(i, p.getZ(i) * ARM.rz * k); }
  g.computeVertexNormals(); return g;
};
const edgeTex = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 4; const x = c.getContext('2d')!;
  const g = x.createLinearGradient(0, 0, 128, 0); g.addColorStop(0, '#000'); g.addColorStop(0.3, '#bbb'); g.addColorStop(0.5, '#fff'); g.addColorStop(0.7, '#bbb'); g.addColorStop(1, '#000');
  x.fillStyle = g; x.fillRect(0, 0, 128, 4); return new THREE.CanvasTexture(c); })();
const skinMaterial = (env: THREE.Texture) => {
  const m = new THREE.MeshPhysicalMaterial({color: '#c88e74', roughness: 0.5, clearcoat: 0.35, clearcoatRoughness: 0.35, sheen: 0.25,
    sheenColor: new THREE.Color('#ffb08a'), sheenRoughness: 0.5, envMap: env, envMapIntensity: 0.35, transparent: true});
  const u = {uTint: {value: 1}, uReveal: {value: 0}, uScanZ: {value: 9}, uScan: {value: 0}};
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvP = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vP; uniform float uTint, uReveal, uScanZ, uScan;
${NOISE}`)
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );', `vec4 diffuseColor = vec4( diffuse, opacity );
  float topm = smoothstep(0.35, 0.62, vP.y);
  float vm = (1.0 - smoothstep(0.09, 0.2, abs(vP.z))) * topm;
  float side = smoothstep(0.13, 0.05, abs(vP.z + 0.42 + 0.12 * sin(vP.x * 0.9))) * topm * 0.55 * smoothstep(0.5, -1.5, vP.x);
  // skin: mottled warm tone, a little redder underneath
  diffuseColor.rgb *= 0.9 + 0.2 * fbm(vP * 9.0);
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.05, 0.9, 0.88), smoothstep(0.2, -0.6, vP.y));
  // over a vein: less red comes back, so it reads blue-grey next to the skin
  vec3 veinTone = vec3(0.30, 0.36, 0.50);
  diffuseColor.rgb = mix(diffuseColor.rgb, veinTone * (0.95 + 0.1 * vn(vP * 14.0)), clamp((vm + side) * 0.78 * uTint, 0.0, 0.95));
  // the scan bar crossing the top
  diffuseColor.rgb += vec3(1.0, 0.7, 0.3) * uScan * exp(-pow((vP.z - uScanZ) / 0.035, 2.0)) * topm * 2.5;
  diffuseColor.a = 1.0 - uReveal * vm * 0.78;`);
  };
  m.customProgramCacheKey = () => 'skin-v1';
  return {m, u};
};

// the cut face: skin, dermis, fat, muscle, two bones, and the vein full of blood
const faceGeo = () => {
  const s = new THREE.Shape(); const n = 160;
  for (let i = 0; i <= n; i++) { const a = (i / n) * Math.PI * 2; const k = taper(ARM.x1);
    const pt: [number, number] = [Math.cos(a) * ARM.rz * k, Math.sin(a) * ARM.ry * k]; i ? s.lineTo(...pt) : s.moveTo(...pt); }
  return new THREE.ShapeGeometry(s, 64);
};
const faceMaterial = (env: THREE.Texture) => {
  const m = new THREE.MeshPhysicalMaterial({color: '#ffffff', roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.1, envMap: env, envMapIntensity: 0.5});
  const u = {uBlood: {value: new THREE.Color('#8a0f18')}, uSoak: {value: 0}, uT: {value: 0}};
  const k = taper(ARM.x1);
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vQ;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvQ = position.xy;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec2 vQ; uniform vec3 uBlood; uniform float uSoak, uT;
${NOISE}`)
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );', `vec4 diffuseColor = vec4( diffuse, opacity );
  float e = length(vec2(vQ.x / ${(ARM.rz * k).toFixed(4)}, vQ.y / ${(ARM.ry * k).toFixed(4)}));
  vec3 c = vec3(0.55, 0.14, 0.13) * (0.75 + 0.35 * vn(vec3(vQ.x * 60.0, vQ.y * 6.0, 1.0)));      // muscle, fibrous
  vec3 fat = vec3(0.93, 0.76, 0.40) * (0.8 + 0.3 * vn(vec3(vQ * 22.0, 2.0)));                    // fat lobules
  c = mix(c, fat, smoothstep(0.6, 0.63, e));
  c = mix(c, vec3(0.84, 0.50, 0.44), smoothstep(0.88, 0.9, e));                                   // dermis
  c = mix(c, vec3(0.86, 0.62, 0.50), smoothstep(0.965, 0.975, e));                                // skin
  float b1 = length(vQ - vec2(-0.34, -0.08)), b2 = length(vQ - vec2(0.36, -0.14));
  c = mix(c, vec3(0.93, 0.89, 0.80), smoothstep(0.17, 0.16, b1)); c = mix(c, vec3(0.78, 0.52, 0.32), smoothstep(0.07, 0.06, b1));
  c = mix(c, vec3(0.93, 0.89, 0.80), smoothstep(0.14, 0.13, b2)); c = mix(c, vec3(0.78, 0.52, 0.32), smoothstep(0.055, 0.045, b2));
  float v = length(vQ - vec2(0.0, ${VEIN.y.toFixed(3)}));
  c = mix(c, vec3(0.80, 0.72, 0.76), smoothstep(${(VEIN.r + 0.022).toFixed(3)}, ${(VEIN.r + 0.014).toFixed(3)}, v));        // vein wall
  vec3 blood = uBlood * (0.85 + 0.3 * vn(vec3(vQ * 40.0, uT * 0.8)));
  c = mix(c, blood, smoothstep(${(VEIN.r + 0.004).toFixed(3)}, ${(VEIN.r - 0.004).toFixed(3)}, v));
  diffuseColor.rgb = c;`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  { float v = length(vQ - vec2(0.0, ${VEIN.y.toFixed(3)})); totalEmissiveRadiance += vec3(0.9, 0.06, 0.04) * uSoak * 0.45 * smoothstep(${(VEIN.r + 0.01).toFixed(3)}, ${(VEIN.r - 0.02).toFixed(3)}, v) * 0.5; }`);
  };
  m.customProgramCacheKey = () => 'face-v1';
  return {m, u};
};

// a red blood cell: a biconcave disc (lathe profile), radius 1
const cellGeo = () => {
  const pts: THREE.Vector2[] = [];
  for (let i = 0; i <= 24; i++) { const a = (i / 24) * Math.PI; const r = Math.sin(a) * 1.0; const x = Math.max(0.001, r);
    const th = 0.18 + 0.32 * x * x - 0.12 * (1 - x); pts.push(new THREE.Vector2(x, Math.cos(a) * th)); }
  const g = new THREE.LatheGeometry(pts, 32); g.computeVertexNormals(); return g;
};
const NC = 1100;
const cells = Array.from({length: NC}, (_, i) => {
  const r = (k: string) => random(`c${i}${k}`);
  const rr = 0.035 + Math.sqrt(r('r')) * (VEIN.r - 0.052), a = r('a') * Math.PI * 2;
  return {x: r('x'), y: Math.sin(a) * rr, z: Math.cos(a) * rr, sp: 0.16 + 0.08 * r('s'), rx: r('rx') * 6, ry: r('ry') * 6, w: (r('w') - 0.5) * 1.6, sc: 0.011 + 0.003 * r('k')};
});
const CELL_X0 = 0.2, CELL_X1 = ARM.x1 - 0.01;
const SOCK = [[0.62, 0.0, 0.62], [-0.62, 0.0, 0.62], [0.62, 0.0, -0.62], [-0.62, 0.0, -0.62]].map((v) => new THREE.Vector3(v[0], 0.38, v[2]).normalize().multiplyScalar(1.18));

const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.6)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const shadowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(0,0,0,0.85)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const beamTex = (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 256; const x = c.getContext('2d')!;
  const g = x.createLinearGradient(0, 0, 64, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 256); const h = x.createLinearGradient(0, 0, 0, 256); h.addColorStop(0, 'rgba(0,0,0,1)'); h.addColorStop(0.3, 'rgba(0,0,0,0)');
  x.globalCompositeOperation = 'destination-out'; x.fillStyle = h; x.fillRect(0, 0, 64, 256); return new THREE.CanvasTexture(c); })();

// photons: a head and a short fading tail per path, in the plane just in front of the cut face
const TAIL = 10;
const usePhotons = (paths: Path[]) => useMemo(() => {
  const n = paths.length * TAIL, P = new Float32Array(n * 3), C = new Float32Array(n * 3);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3));
  return {g, P, C, n};
}, [paths]);
const placePhotons = (ph: ReturnType<typeof usePhotons>, paths: Path[], t: number, level: number, col: THREE.Color, t0: number) => {
  for (let i = 0; i < paths.length; i++) {
    const p = paths[i], len = p.pts.length, period = 2.4;
    const local = t - t0 - p.t0 * period;           // each photon launches at its own time, then repeats
    const cyc = local < 0 ? -1 : (local % period) / period;
    const head = cyc < 0 ? -1 : cyc * (len + TAIL * 2);
    for (let k = 0; k < TAIL; k++) {
      const j = Math.floor(head - k * 1.2), o = (i * TAIL + k) * 3;
      const vis = j >= 0 && j < len ? level * (1 - k / TAIL) * (p.absorbed && j > len - 4 ? (len - j) / 4 : 1) : 0;
      const [z, y] = p.pts[Math.max(0, Math.min(len - 1, j))];
      ph.P[o] = ARM.x1 + 0.012 + (y > 0.8 ? (y - 0.8) * 0.4 : 0); ph.P[o + 1] = y; ph.P[o + 2] = z;
      ph.C[o] = col.r * vis; ph.C[o + 1] = col.g * vis; ph.C[o + 2] = col.b * vis;
    }
  }
  ph.g.attributes.position.needsUpdate = true; ph.g.attributes.color.needsUpdate = true;
};

export const Scene: React.FC<{t: number}> = ({t}) => {
  const {camera, scene, gl} = useThree();
  const env = useMemo(() => { const pm = new THREE.PMREMGenerator(gl); const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e; }, [gl]);
  const arm = useMemo(armGeo, []);
  const ribbon = useMemo(() => ribbonGeo(0.2, 1.004), []);
  const skin = useMemo(() => skinMaterial(env), [env]);
  const face = useMemo(() => faceMaterial(env), [env]);
  const fgeo = useMemo(faceGeo, []);
  const cg = useMemo(cellGeo, []);
  const cellMat = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#a5141f', roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.15, sheen: 0.5, sheenColor: new THREE.Color('#ff6a5a'), envMap: env, envMapIntensity: 0.6}), [env]);
  const cellMesh = useMemo(() => new THREE.InstancedMesh(cg, cellMat, NC), [cg, cellMat]);
  const o2Mat = useMemo(() => new THREE.MeshStandardMaterial({color: '#ffcf6a', emissive: '#c07a10', emissiveIntensity: 0.9, roughness: 0.2, metalness: 0.3}), []);
  const o2Mesh = useMemo(() => new THREE.InstancedMesh(new THREE.SphereGeometry(1, 12, 8), o2Mat, NC * 4), [o2Mat]);
  const redPh = usePhotons(RED_PATHS), bluePh = usePhotons(BLUE_PATHS);
  const bg = useMemo(() => {
    const N = 340, P: number[] = [];
    for (let i = 0; i < N; i++) { const a = random(`ba${i}`) * Math.PI * 2, r = 8 + random(`br${i}`) * 16;
      P.push(Math.cos(a) * r - 2, (random(`by${i}`) - 0.3) * 14, Math.sin(a) * r - 4); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return g;
  }, []);
  const s = stateAt(t);
  const {pos, target} = camAt(t);
  camera.position.copy(pos); camera.lookAt(target);
  const pc = camera as THREE.PerspectiveCamera; pc.fov = FOV; pc.near = 0.003; pc.far = 80; pc.updateProjectionMatrix();
  scene.background = new THREE.Color('#0a0605'); scene.fog = new THREE.Fog('#0a0605', 10, 30);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.0;
  // uniforms
  skin.u.uTint.value = s.tint; skin.u.uReveal.value = s.reveal; skin.u.uScan.value = s.scan; skin.u.uScanZ.value = s.scanZ;
  const blood = new THREE.Color('#9a1019').lerp(new THREE.Color('#d61c27'), s.bright).lerp(new THREE.Color('#5c0810'), s.dark);
  face.u.uBlood.value.copy(blood); face.u.uSoak.value = 0; face.u.uT.value = t;
  cellMat.color.copy(blood);
  // cells flow toward the cut end (toward the heart in this story), tumbling
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  for (let i = 0; i < NC; i++) {
    const c = cells[i], span = CELL_X1 - CELL_X0;
    const x = CELL_X0 + ((c.x * span + t * c.sp) % span);
    e.set(c.rx + t * c.w, c.ry + t * c.w * 0.7, 0); q.setFromEuler(e);
    v.set(x, VEIN.y + c.y, c.z); sc.setScalar(c.sc);
    m4.compose(v, q, sc); cellMesh.setMatrixAt(i, m4);
    for (let k = 0; k < 4; k++) {
      // dock: fly in from a scattered spot; the 4th leaves on the way back
      const away = k === 3 ? ramp01((s.unload * 1.4 - random(`u${i}`) * 0.4)) : 0;
      const arrive = ramp01(s.load * 1.5 - random(`l${i}${k}`) * 0.5);
      const sk = SOCK[k].clone().applyQuaternion(q).multiplyScalar(c.sc);
      const scat = new THREE.Vector3(random(`sx${i}${k}`) - 0.5, random(`sy${i}${k}`) - 0.5, random(`sz${i}${k}`) - 0.5).multiplyScalar(0.06);
      const p = v.clone().add(sk).add(scat.clone().multiplyScalar((1 - arrive) + away * 1.5));
      const size = c.sc * 0.17 * arrive * (1 - away);
      m4.compose(p, new THREE.Quaternion(), sc.setScalar(Math.max(0.00001, size))); o2Mesh.setMatrixAt(i * 4 + k, m4);
    }
  }
  cellMesh.instanceMatrix.needsUpdate = true; o2Mesh.instanceMatrix.needsUpdate = true;
  placePhotons(redPh, RED_PATHS, t, s.redL, new THREE.Color('#ff3020').multiplyScalar(1.7), 0);
  placePhotons(bluePh, BLUE_PATHS, t, s.blueL, new THREE.Color('#2f80ff').multiplyScalar(1.7), 0.3);
  const dropY = 0.74 + 0.62 * s.drop, dropC = new THREE.Color('#2f62d8').lerp(new THREE.Color('#c8141f'), s.dropRed);
  return (
    <>
      <hemisphereLight args={['#6a5a52', '#0a0605', 0.5]} />
      <directionalLight position={[-5, 2.2, -3]} intensity={2.4} color="#ffb860" />
      <directionalLight position={[-2, 1.5, 5]} intensity={1.3} color="#ffa040" />
      <directionalLight position={[6, 2.5, 4]} intensity={1.1} color="#dfe6ff" />
      <pointLight position={[4.6, 1.2, 0.8]} intensity={inside(pos) ? 0.6 : 0} distance={2} color="#ffd0b0" />
      {/* the forearm */}
      <mesh geometry={arm} material={skin.m} renderOrder={2} />
      <mesh geometry={ribbon} renderOrder={3}>
        <meshStandardMaterial color={new THREE.Color('#6f7f9c').lerp(new THREE.Color('#9a1019'), s.reveal)} roughness={0.5} alphaMap={edgeTex} transparent
          opacity={Math.min(1, 0.62 * s.tint + 0.3 * s.reveal)} depthWrite={false} polygonOffset polygonOffsetFactor={-2} envMap={env} envMapIntensity={0.2} />
      </mesh>
      <mesh geometry={fgeo} material={face.m} position={[ARM.x1, 0, 0]} rotation={[0, Math.PI / 2, 0]} />
      <mesh geometry={fgeo} material={skin.m} position={[ARM.x0, 0, 0]} rotation={[0, -Math.PI / 2, 0]} />
      {/* the vein: its blood (seen through the skin at the end) and its inside (the river) */}
      <mesh position={[0, VEIN.y, 0]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[VEIN.r, VEIN.r, ARM.x1 - ARM.x0 - 0.01, 48, 1, true]} />
        <meshPhysicalMaterial color={blood} roughness={0.35} clearcoat={0.6} side={THREE.DoubleSide} envMap={env} envMapIntensity={0.3} emissive={new THREE.Color('#3a0306')} emissiveIntensity={0.6} />
      </mesh>
      <mesh position={[CELL_X0 - 0.05, VEIN.y, 0]} rotation={[0, Math.PI / 2, 0]}>
        <circleGeometry args={[VEIN.r, 48]} />
        <meshBasicMaterial color={new THREE.Color('#ff5a3c').lerp(new THREE.Color('#8a1a14'), s.dark).multiplyScalar(1.1)} toneMapped={false} />
      </mesh>
      <primitive object={cellMesh} />
      <primitive object={o2Mesh} />
      {/* the myth's drop */}
      {s.drop > 0.01 && (
        <mesh position={[2.0, dropY, 0]} scale={[0.17 * s.drop, 0.19 * s.drop, 0.17 * s.drop]}>
          <sphereGeometry args={[1, 48, 32]} />
          <meshPhysicalMaterial color={dropC} roughness={0.06} clearcoat={1} clearcoatRoughness={0.03} envMap={env} envMapIntensity={1.0} />
        </mesh>
      )}
      {false && (
        <mesh position={[2.0, dropY, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.2 + 0.5 * s.puff, 0.01, 8, 64]} />
          <meshBasicMaterial color="#e8eef5" transparent opacity={0.7 * (1 - s.puff)} depthWrite={false} />
        </mesh>
      )}
      {/* light: a white beam from above onto the skin near the cut end */}
      {s.beam > 0.01 && (
        <mesh position={[ARM.x1 - 0.25, ARM.ry + 1.6, 0]} rotation={[0, Math.PI / 2, 0]}>
          <planeGeometry args={[0.9, 3.2]} />
          <meshBasicMaterial map={beamTex} color={new THREE.Color('#fff4e0').multiplyScalar(1.6)} transparent opacity={0.65 * s.beam} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} side={THREE.DoubleSide} />
        </mesh>
      )}
      {s.redL > 0.01 && (
        <points geometry={redPh.g}><pointsMaterial map={dot} size={0.075} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>
      )}
      {s.blueL > 0.01 && (
        <points geometry={bluePh.g}><pointsMaterial map={dot} size={0.075} vertexColors transparent depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>
      )}
      {/* stage */}
      <mesh position={[0, -1.15, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[30, 64]} />
        <meshStandardMaterial color="#120c09" roughness={0.3} envMap={env} envMapIntensity={0.15} />
      </mesh>
      <mesh position={[0, -1.14, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[9, 3.2]} />
        <meshBasicMaterial map={shadowTex} transparent depthWrite={false} />
      </mesh>
      {/* the world behind: dim red cells drifting far away */}
      <points geometry={bg} rotation={[0, t * 0.015, 0]}>
        <pointsMaterial map={dot} size={0.5} color="#7a1a14" transparent opacity={0.55} depthWrite={false} blending={THREE.AdditiveBlending} />
      </points>
    </>
  );
};
const ramp01 = (x: number) => { const y = Math.min(1, Math.max(0, x)); return y * y * (3 - 2 * y); };
const inside = (p: THREE.Vector3) => p.x < ARM.x1 - 0.02;
