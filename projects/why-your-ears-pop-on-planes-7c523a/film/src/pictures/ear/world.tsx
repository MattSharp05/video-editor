// Why your ears pop on planes: the world (luminous-3d pack, built procedurally; hero assets off).
// Two places, each a full frame seen by the fixed stage camera (the film only pushes 1.05 -> 1.10):
//   SKY  an airliner climbing above a dusk cloud sea (hook, cabin pressure).
//   EAR  a stylised section through the side of the head, carved like a relief: the ear canal from the outside air,
//        the eardrum, the middle-ear air pocket with its three little bones, the inner ear in the bone, and the
//        Eustachian tube running down to the back of the throat (swell, pop, descent, tip).
// Colour meanings (whole film): signal (amber) = the air trapped behind the eardrum, the thing to follow;
// second (blue) = the outside / cabin air; problem (red) = strain on the eardrum on the way down. Anatomy stays quiet
// (dark tissue, pale bone). The ear set is authored in canvas pixels (px -> slab-local units through the stage
// camera at the middle of the push), so the layout reads like the board and stays inside the bands.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {random} from 'remotion';
import {color} from '../../brand/tokens';
import {FAR, NEAR, STAGE_CAM, move3d} from '../../kit/move';

export type V3 = [number, number, number];
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const k = clamp01(x); return k * k * (3 - 2 * k); };
/** 0 -> 1 over d seconds starting at t0 */
export const after = (t0: number, d: number, t: number) => smooth((t - t0) / d);
const C = (hex: string) => new THREE.Color(hex);
const mix = (a: string, b: string, k: number) => C(a).lerp(C(b), k);

// ───────── the stage camera at the middle of the push (layout maths only; the film moves the real one)
const CAM = (() => {
  const m = move3d('still', 0.5, STAGE_CAM);
  const c = new THREE.PerspectiveCamera(m.fov, 1080 / 1920, NEAR, FAR);
  c.position.set(...m.pos); c.lookAt(...m.look); c.updateProjectionMatrix(); c.updateMatrixWorld();
  return c;
})();
/** where the ray through canvas pixel (x, y) meets the plane (origin o, normal n), in world units */
const hitPlane = (x: number, y: number, o: THREE.Vector3, n: THREE.Vector3) => {
  const v = new THREE.Vector3((x / 1080) * 2 - 1, -((y / 1920) * 2 - 1), 0.5).unproject(CAM);
  const dir = v.sub(CAM.position).normalize();
  const t = n.dot(o.clone().sub(CAM.position)) / n.dot(dir);
  return CAM.position.clone().add(dir.multiplyScalar(t));
};
/** world point on the vertical plane z = z0 under canvas pixel (x, y) */
export const pxAtZ = (x: number, y: number, z0: number): V3 => hitPlane(x, y, new THREE.Vector3(0, 0, z0), new THREE.Vector3(0, 0, 1)).toArray() as V3;

// ───────── shared textures
const halo = (() => {
  let t: THREE.CanvasTexture | null = null;
  return () => {
    if (t) return t;
    const c = document.createElement('canvas'); c.width = c.height = 64;
    const g = c.getContext('2d')!, gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); // lint-ok: alpha ramp of a glow sprite
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    t = new THREE.CanvasTexture(c); return t;
  };
})();
/** seeded value noise on a canvas (tileable by wrapping the lattice), for tissue grain and clouds */
const noiseCanvas = (seed: string, size: number, cells: number[], weights: number[]) => {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const g = c.getContext('2d')!, img = g.createImageData(size, size);
  const lat = cells.map((n, o) => Array.from({length: n * n}, (_, i) => random(`${seed}${o}-${i}`)));
  const val = (o: number, x: number, y: number) => {
    const n = cells[o], fx = (x / size) * n, fy = (y / size) * n, x0 = Math.floor(fx), y0 = Math.floor(fy);
    const sx = fx - x0, sy = fy - y0, u = sx * sx * (3 - 2 * sx), v = sy * sy * (3 - 2 * sy);
    const at = (i: number, j: number) => lat[o][((j % n) * n + (i % n))];
    return (at(x0, y0) * (1 - u) + at(x0 + 1, y0) * u) * (1 - v) + (at(x0, y0 + 1) * (1 - u) + at(x0 + 1, y0 + 1) * u) * v;
  };
  const wsum = weights.reduce((a, b) => a + b, 0);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    let s = 0; for (let o = 0; o < cells.length; o++) s += val(o, x, y) * weights[o];
    const k = Math.round((s / wsum) * 255), i = (y * size + x) * 4;
    img.data[i] = img.data[i + 1] = img.data[i + 2] = k; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  return c;
};

// ═════════ SKY: an airliner climbing above a dusk cloud sea
// lint-ok: dusk sky sampled toward the luminous pack (ink overhead, a low violet-rose band at the horizon)
const SKY = {top: '#03060f', mid: '#0b1631', hor: '#3a3150', glow: '#7a4a4a'};
const SKY_V = `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const SKY_F = `varying vec3 vD; uniform vec3 top; uniform vec3 mid; uniform vec3 hor; uniform vec3 glow;
void main(){ float y = vD.y;
 vec3 c = mix(hor, mid, smoothstep(0.0, 0.12, y)); c = mix(c, top, smoothstep(0.12, 0.6, y));
 float sun = pow(max(0.0, dot(normalize(vec3(vD.x, 0.0, vD.z)), normalize(vec3(-0.6, 0.0, -1.0)))), 6.0);
 c += glow * sun * (1.0 - smoothstep(0.0, 0.25, abs(y))) * 0.8;
 gl_FragColor = vec4(c, 1.0);
 #include <colorspace_fragment>
}`;
export const Sky: React.FC = () => {
  const m = useMemo(() => new THREE.ShaderMaterial({vertexShader: SKY_V, fragmentShader: SKY_F, side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {top: {value: C(SKY.top)}, mid: {value: C(SKY.mid)}, hor: {value: C(SKY.hor)}, glow: {value: C(SKY.glow)}}}), []);
  return <mesh material={m} renderOrder={-10}><sphereGeometry args={[220, 32, 16]} /></mesh>;
};
// the cloud sea: procedural noise in the shader, lit from the sunset side, fading into the horizon band
const SEA_V = `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const SEA_F = `varying vec3 vW; uniform float uT; uniform vec3 lo; uniform vec3 hi; uniform vec3 hor; uniform vec3 rim; uniform vec3 cam;
float h(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
 return mix(mix(h(i), h(i + vec2(1, 0)), u.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), u.x), u.y); }
float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ s += a * n(p); p = p * 2.03 + 7.1; a *= 0.5; } return s; }
void main(){
 vec2 p = vW.xz * 0.32 + vec2(uT * 0.06, uT * 0.3);
 float b = fbm(p), b2 = fbm(p + vec2(0.35, 0.2));
 float lit = clamp((b - b2) * 3.0 + 0.5, 0.0, 1.0);          // fake relief: bright on the sunset side of each billow
 vec3 c = mix(lo, hi, smoothstep(0.35, 0.75, b)) + rim * pow(lit, 3.0) * smoothstep(0.45, 0.7, b);
 float d = length(vW.xz - cam.xz);
 c = mix(c, hor, smoothstep(20.0, 110.0, d));
 gl_FragColor = vec4(c, 1.0);
 #include <colorspace_fragment>
}`;
export const CloudSea: React.FC<{t: number; y: number}> = ({t, y}) => {
  const m = useMemo(() => new THREE.ShaderMaterial({vertexShader: SEA_V, fragmentShader: SEA_F, fog: false,
    // lint-ok: cloud tops in dusk light (shadowed blue-grey, lit lilac-grey, rose rim from the sunset)
    uniforms: {uT: {value: 0}, lo: {value: C('#1a2242')}, hi: {value: C('#454a6e')}, hor: {value: C(SKY.hor)}, rim: {value: C('#9a6466')}, cam: {value: CAM.position.clone()}}}), []);
  m.uniforms.uT.value = t;
  return <mesh material={m} rotation={[-Math.PI / 2, 0, 0]} position={[0, y, -60]}><planeGeometry args={[400, 400]} /></mesh>;
};
/** soft cumulus billboards drifting down past the plane (it climbs through them) */
const puffTexture = (seed: string) => {
  const n = noiseCanvas(seed, 128, [4, 8, 16], [1, 0.5, 0.25]);
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d')!, d = n.getContext('2d')!.getImageData(0, 0, 128, 128), img = g.createImageData(128, 128);
  for (let y = 0; y < 128; y++) for (let x = 0; x < 128; x++) {
    const i = (y * 128 + x) * 4, r = Math.hypot(x - 64, (y - 70) * 1.5) / 64, k = d.data[i] / 255;
    const a = clamp01((1 - r) * 1.6 + (k - 0.5) * 1.2);
    img.data[i] = 200 + k * 55; img.data[i + 1] = 200 + k * 55; img.data[i + 2] = 230; img.data[i + 3] = Math.round(a * a * 255);
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
export const Puffs: React.FC<{t: number; n?: number; o?: number; dir?: number}> = ({t, n = 10, o = 1, dir = 1}) => {
  const tex = useMemo(() => [0, 1, 2].map((i) => puffTexture(`puff${i}`)), []);
  const list = useMemo(() => Array.from({length: n}, (_, i) => ({
    x: (random(`px${i}`) - 0.5) * 9, z: 5 - random(`pz${i}`) * 20, y0: random(`py${i}`) * 7, s: 1.4 + random(`ps${i}`) * 2.6, k: i % 3,
  })), [n]);
  return (
    <group>
      {list.map((q, i) => {
        const y = ((q.y0 - dir * t * 0.55) % 7 + 7) % 7 - 0.8; // falls ~0.55 units/s: the plane climbs past
        const fade = smooth(y / 1.2) * smooth((6.2 - y) / 1.2);
        return (
          <sprite key={i} position={[q.x - t * 0.12, y, q.z]} scale={[q.s * 1.6, q.s, 1]}>
            {/* lint-ok: dusk tint of the puffs (lilac-grey) */}
            <spriteMaterial map={tex[q.k]} color="#7a7fa4" transparent opacity={0.65 * fade * o} depthWrite={false} fog />
          </sprite>
        );
      })}
    </group>
  );
};

// ───────── the airliner (twin-engine narrow body, modelled from its parts; fuselage along +x, up +y, length ~2.4)
const fuselageGeo = () => {
  const pts: THREE.Vector2[] = [];
  const prof = (x: number) => { // radius along the body: rounded nose, straight barrel, tapering tail cone
    if (x > 0.95) return 0.13 * Math.sqrt(clamp01((1.2 - x) / 0.25)) + 0.001;
    if (x < -0.75) return 0.13 * (1 - Math.pow((-0.75 - x) / 0.45, 1.4) * 0.8);
    return 0.13;
  };
  for (let i = 0; i <= 60; i++) { const x = -1.2 + (i / 60) * 2.4; pts.push(new THREE.Vector2(prof(x), x)); }
  const g = new THREE.LatheGeometry(pts, 32); g.rotateZ(-Math.PI / 2); // lathe axis y -> body axis x (nose +x)
  return g;
};
const wingGeo = (span: number, root: number, tip: number, sweep: number, thick: number) => {
  const s = new THREE.Shape(); // in x (chord, + forward) / y (span); extruded thin and laid flat
  s.moveTo(root / 2, 0); s.lineTo(root / 2 - sweep + tip * 0.5 - tip / 2, span); s.lineTo(-sweep - tip / 2, span); s.lineTo(-root / 2, 0); s.lineTo(root / 2, 0);
  const g = new THREE.ExtrudeGeometry(s, {depth: thick, bevelEnabled: true, bevelThickness: thick * 0.45, bevelSize: thick * 0.45, bevelSegments: 2});
  g.translate(0, 0, -thick / 2); g.rotateX(Math.PI / 2); // span along -z... flip below per side
  return g;
};
export const Airliner: React.FC<{t: number; windows?: number}> = ({t, windows = 1}) => {
  const body = useMemo(() => new THREE.MeshStandardMaterial({color: mix(color.paper, color.muted, 0.55), roughness: 0.38, metalness: 0.35}), []);
  const belly = useMemo(() => new THREE.MeshStandardMaterial({color: mix(color.muted, color.ink, 0.5), roughness: 0.5, metalness: 0.3}), []);
  const dark = useMemo(() => new THREE.MeshStandardMaterial({color: color.ink, roughness: 0.15, metalness: 0.6}), []);
  const fus = useMemo(fuselageGeo, []);
  const wing = useMemo(() => wingGeo(1.15, 0.46, 0.12, 0.42, 0.022), []);
  const stab = useMemo(() => wingGeo(0.42, 0.22, 0.08, 0.16, 0.014), []);
  const fin = useMemo(() => {
    const s = new THREE.Shape(); s.moveTo(0.12, 0); s.lineTo(-0.12, 0.46); s.lineTo(-0.28, 0.46); s.lineTo(-0.3, 0); s.lineTo(0.12, 0);
    return new THREE.ExtrudeGeometry(s, {depth: 0.018, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.01, bevelSegments: 2});
  }, []);
  // cabin windows: a row of small warm lights on each side (they light nothing big; their glow is the halo sprites)
  const win = useMemo(() => {
    const n = 26, m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.028, 0.034, 0.01), new THREE.MeshBasicMaterial({color: mix(color.paper, color.signal, 0.25), toneMapped: false}), n * 2);
    const o = new THREE.Object3D();
    for (let i = 0; i < n * 2; i++) { const side = i < n ? 1 : -1, k = i % n; o.position.set(0.78 - k * 0.062, 0.035, side * 0.128); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }
    return m;
  }, []);
  const strobe = (Math.floor(t * 30) % 36) < 2 ? 1 : 0; // a white strobe twice per 1.2 s (under the 3 flashes/s limit)
  const beacon = 0.35 + 0.65 * Math.max(0, Math.sin(t * 5.2));
  return (
    <group>
      <mesh geometry={fus} material={body} />
      {/* belly fairing and cockpit glass */}
      <mesh material={belly} position={[0.05, -0.08, 0]} scale={[0.7, 0.07, 0.11]}><sphereGeometry args={[1, 24, 12]} /></mesh>
      <mesh material={dark} position={[1.04, 0.075, 0]} rotation={[0, 0, -0.42]} scale={[0.06, 0.02, 0.112]}><sphereGeometry args={[1, 16, 10]} /></mesh>
      <primitive object={win} />
      {[1, -1].map((side) => (
        <group key={side} scale={[1, 1, side]}>
          <mesh geometry={wing} material={body} position={[0.12, -0.07, 0.11]} rotation={[0, 0, 0.04]} />
          {/* winglet */}
          <mesh material={body} position={[-0.27, -0.02, 1.265]} rotation={[0.2, 0, 0]}><boxGeometry args={[0.11, 0.13, 0.012]} /></mesh>
          {/* engine: nacelle, intake, fan face, pylon */}
          <group position={[0.18, -0.17, 0.42]}>
            <mesh material={body} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.072, 0.06, 0.32, 24]} /></mesh>
            <mesh material={dark} position={[0.161, 0, 0]} rotation={[0, Math.PI / 2, 0]}><circleGeometry args={[0.062, 24]} /></mesh>
            <mesh position={[0.165, 0, 0]} rotation={[0, Math.PI / 2, 0]}><torusGeometry args={[0.068, 0.008, 8, 24]} /><meshStandardMaterial color={color.paper} metalness={0.8} roughness={0.25} /></mesh>
            <mesh material={dark} position={[-0.17, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.04, 0.05, 0.04, 16]} /></mesh>
            <mesh material={body} position={[0.0, 0.08, 0]}><boxGeometry args={[0.2, 0.06, 0.02]} /></mesh>
          </group>
          <mesh geometry={stab} material={body} position={[-1.02, 0.05, 0.04]} />
          {/* nav light on the wing tip: red left, green right (quiet roles: no meaning in the film) */}
          <mesh position={[-0.3, -0.06, 1.25]}><sphereGeometry args={[0.014, 8, 6]} /><meshBasicMaterial color={side > 0 ? color.problem : '#5cff9a'} toneMapped={false} /></mesh>{/* lint-ok: green nav light */}
          <sprite position={[-0.3, -0.06, 1.25]} scale={[0.16, 0.16, 1]}><spriteMaterial map={halo()} color={side > 0 ? color.problem : '#5cff9a'} transparent opacity={0.8} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></sprite>{/* lint-ok: green nav light */}
        </group>
      ))}
      <mesh geometry={fin} material={body} position={[-0.95, 0.1, -0.009]} />
      <sprite position={[-1.22, 0.06, 0]} scale={[0.5 * strobe + 0.001, 0.5 * strobe + 0.001, 1]}><spriteMaterial map={halo()} color={color.paper} transparent opacity={strobe} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></sprite>
      <sprite position={[0.1, 0.14, 0]} scale={[0.22, 0.22, 1]}><spriteMaterial map={halo()} color={color.problem} transparent opacity={beacon} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></sprite>
      {windows > 0 && <pointLight position={[0.2, 0.05, 0.4]} intensity={0.25 * windows} distance={1.2} color={mix(color.paper, color.signal, 0.3)} />}
    </group>
  );
};

/** outside (cabin) air: blue motes in a box around a point; `thin` 0..1 spreads them out and drops most of them */
export const AirMotes: React.FC<{center: V3; size: V3; n: number; t: number; thin?: number; role?: 'second' | 'signal'; px?: number; o?: number; seed?: string}> = ({center, size, n, t, thin = 0, role = 'second', px = 0.05, o = 1, seed = 'air'}) => {
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  const base = useMemo(() => Array.from({length: n}, (_, i) => ({
    x: random(`${seed}x${i}`) - 0.5, y: random(`${seed}y${i}`) - 0.5, z: random(`${seed}z${i}`) - 0.5, k: random(`${seed}k${i}`), f: 0.6 + random(`${seed}f${i}`),
  })), [n, seed]);
  const spread = 1 + 0.6 * thin, keep = 1 - 0.75 * thin;
  const pos: number[] = [], col: number[] = [];
  const c = C(color[role]);
  for (let i = 0; i < n; i++) {
    const q = base[i]; const a = clamp01((keep - q.k) / 0.08);
    if (a <= 0) continue;
    const j = 0.03 * Math.sin(t * q.f * 2 + i), jy = 0.03 * Math.cos(t * q.f * 1.7 + i * 1.3);
    pos.push(center[0] + (q.x * size[0] + j) * spread, center[1] + (q.y * size[1] + jy) * spread, center[2] + q.z * size[2] * spread);
    col.push(c.r * a, c.g * a, c.b * a);
  }
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  return (
    <points geometry={geo}>
      <pointsMaterial map={halo()} vertexColors size={px} transparent opacity={o} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
    </points>
  );
};

// ═════════ EAR: a section through the side of the head
// The slab: tilted slightly toward the camera so the walls of every cavity show; front face = the cut, at local z 0.
const SLAB_O = new THREE.Vector3(0, 1.85, 4.8);
const SLAB_E = new THREE.Euler(-0.12, 0.16, 0);
const SLAB_Q = new THREE.Quaternion().setFromEuler(SLAB_E), SLAB_QI = SLAB_Q.clone().invert();
const SLAB_N = new THREE.Vector3(0, 0, 1).applyQuaternion(SLAB_Q);
export const SLAB_POS = SLAB_O.toArray() as V3;
export const D = 0.34; // depth of the cut (cavities are this deep)
/** canvas pixel -> slab-local (x, y) on the cut face */
export const L = (x: number, y: number) => { const h = hitPlane(x, y, SLAB_O, SLAB_N).sub(SLAB_O).applyQuaternion(SLAB_QI); return new THREE.Vector2(h.x, h.y); };
export const L3 = (x: number, y: number, z = 0): V3 => { const v = L(x, y); return [v.x, v.y, z]; };
/** slab-local units per canvas pixel (about) */
export const UPX = L(540, 1000).distanceTo(L(640, 1000)) / 100;

type P2 = [number, number];
// Layout in canvas px (1080 x 1920). The cavity system splits the cut into an upper and a lower piece.
export const ANAT = {
  drum: {x: 436, top: 760, bottom: 886},           // the eardrum, seen in section
  canalY: 823,                                      // ear canal centre line
  cavity: {cx: 560, cy: 840},                       // middle-ear air pocket centre
  window: [676, 836] as P2,                         // where the stirrup bone meets the inner ear
  tube: [[640, 965], [700, 1060], [760, 1160], [812, 1255], [842, 1318]] as P2[], // Eustachian tube centre line
  throat: [900, 1420] as P2,                        // back of the throat (nasopharynx)
};
const UPPER: P2[] = [[150, 760], [205, 764], [300, 766], [400, 768], [430, 762],
  [452, 742], [480, 716], [545, 700], [625, 716], [676, 775], [690, 850], [684, 915], [672, 950],
  [708, 1020], [760, 1112], [812, 1205], [862, 1290], [905, 1300], [990, 1290], [1100, 1300], [1240, 1290]];
const LOWER: P2[] = [[1240, 1660], [1100, 1640], [960, 1610], [840, 1560], [790, 1470], [790, 1380], [798, 1330],
  [760, 1262], [705, 1165], [648, 1070], [608, 1000], [560, 982], [500, 960], [460, 925], [440, 892],
  [420, 884], [320, 882], [210, 884], [150, 890], [140, 980], [128, 1100], [110, 1240], [60, 1380], [-120, 1480]];
const pieceShape = (pts: P2[], corners: P2[]) => {
  const s = new THREE.Shape(); const v = pts.map(([x, y]) => L(x, y));
  s.moveTo(v[0].x, v[0].y); s.splineThru(v.slice(1));
  for (const [x, y] of corners) { const c = L(x, y); s.lineTo(c.x, c.y); }
  s.lineTo(v[0].x, v[0].y);
  return s;
};
const tissueTex = (seed: string) => {
  const c = noiseCanvas(seed, 256, [6, 14, 34, 70], [1, 0.6, 0.45, 0.35]);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1.6, 1.6); return t;
};
/** The cut face, painted in canvas px (half resolution) so the zones line up with the layout: brain above, the
 *  temporal bone around the ear (porous, with mastoid air cells and a pale cortical rim), the jaw joint under the
 *  canal, muscle fibres below, a skin and fat layer along the outside; darker away from the middle ear. */
const faceTexture = () => {
  const S = 0.5, c = document.createElement('canvas'); c.width = 540; c.height = 960;
  const g = c.getContext('2d')!; g.scale(S, S);
  const hex = (k: THREE.Color) => `#${k.getHexString()}`;
  const tissue = hex(mix(color.surface, color.problem, 0.14).multiplyScalar(0.62));
  const brain = hex(mix(color.surface, color.muted, 0.18).lerp(C(color.problem), 0.08));
  const bone = hex(mix(color.surface, color.muted, 0.4));
  const boneHi = hex(mix(color.muted, color.paper, 0.1));
  const pore = hex(mix(color.surface, color.ink, 0.5));
  const skin = hex(mix(color.muted, color.problem, 0.35));
  const fat = hex(mix(color.surface, color.signal, 0.12));
  g.fillStyle = tissue; g.fillRect(0, 0, 1080, 1920);
  // brain under its membrane (top)
  g.fillStyle = brain; g.beginPath(); g.moveTo(140, -10); g.lineTo(1090, -10); g.lineTo(1090, 560);
  g.bezierCurveTo(900, 640, 640, 560, 470, 600); g.bezierCurveTo(330, 630, 220, 560, 150, 520); g.closePath(); g.fill();
  g.strokeStyle = boneHi; g.globalAlpha = 0.35; g.lineWidth = 6; g.stroke(); g.globalAlpha = 1;
  g.strokeStyle = hex(mix(color.surface, color.ink, 0.3)); g.lineWidth = 5; g.globalAlpha = 0.5;
  for (let i = 0; i < 9; i++) { g.beginPath(); const x = 220 + i * 100, y = 140 + (i % 3) * 120; g.moveTo(x, y);
    g.bezierCurveTo(x + 60, y - 70, x + 120, y + 80, x + 40, y + 190); g.stroke(); }
  g.globalAlpha = 1;
  // the temporal bone around the ear, down to the skull base
  const boneBlob: P2[] = [[160, 560], [300, 600], [470, 620], [640, 590], [860, 640], [1090, 690], [1090, 1240], [960, 1240],
    [880, 1180], [800, 1080], [700, 1050], [560, 1040], [430, 990], [300, 950], [160, 930]];
  g.fillStyle = bone; g.beginPath(); boneBlob.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fill();
  g.strokeStyle = boneHi; g.lineWidth = 10; g.globalAlpha = 0.5; g.stroke(); g.globalAlpha = 1;
  for (let i = 0; i < 900; i++) { // spongy bone: small dark pores
    const x = 160 + random(`bp${i}`) * 930, y = 560 + random(`bq${i}`) * 680, r = 1.5 + random(`br${i}`) * 4;
    g.fillStyle = pore; g.globalAlpha = 0.45; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  }
  g.globalAlpha = 1;
  for (let i = 0; i < 26; i++) { // mastoid air cells above the canal (dark, rimmed)
    const x = 190 + random(`mx${i}`) * 220, y = 620 + random(`my${i}`) * 110, r = 9 + random(`mr${i}`) * 14;
    g.fillStyle = pore; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    g.strokeStyle = boneHi; g.globalAlpha = 0.55; g.lineWidth = 3; g.stroke(); g.globalAlpha = 1;
  }
  // the jaw joint (mandible head) under the canal
  g.globalAlpha = 0.55; g.fillStyle = bone; g.beginPath(); g.ellipse(300, 1000, 80, 52, -0.15, 0, Math.PI * 2); g.fill();
  g.strokeStyle = boneHi; g.lineWidth = 6; g.stroke(); g.globalAlpha = 1;
  // muscle fibres below
  g.strokeStyle = hex(mix(color.surface, color.problem, 0.3).multiplyScalar(0.8)); g.lineWidth = 3;
  for (let i = 0; i < 140; i++) { const x = 380 + random(`fx${i}`) * 700, y = 1100 + random(`fy${i}`) * 820;
    g.globalAlpha = 0.15 + random(`fa${i}`) * 0.2; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 90, y + 180); g.stroke(); }
  g.globalAlpha = 1;
  // skin and fat along the outside
  g.lineCap = 'round';
  const skinLine: P2[] = [[150, 400], [150, 760], [150, 890], [140, 980], [128, 1100], [110, 1240], [60, 1380], [-120, 1480]];
  for (const [w, col] of [[70, fat], [26, skin]] as [number, string][]) {
    g.strokeStyle = col; g.lineWidth = w; g.beginPath(); skinLine.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
  }
  // value: darker away from the middle ear
  const vg = g.createRadialGradient(600, 900, 120, 600, 900, 1100);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.8)'); // lint-ok: vignette alpha ramp
  g.fillStyle = vg; g.fillRect(0, 0, 1080, 1920);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  // map slab-local (x, y) to the canvas: affine from three corners (the slab is nearly square to the camera)
  const a = L(0, 0), b = L(1080, 0), d = L(0, 1920);
  t.repeat.set(1 / (b.x - a.x), 1 / (a.y - d.y)); t.offset.set(-a.x / (b.x - a.x), -d.y / (a.y - d.y));
  return t;
};
const extrude = (s: THREE.Shape, depth: number, bevel: number) => {
  const g = new THREE.ExtrudeGeometry(s, {depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * 0.8, bevelSegments: 3, curveSegments: 20});
  g.translate(0, 0, -depth); return g;
};
// lint-ok-free colours: anatomy from the palette (bone = muted over surface, soft tissue = a little problem-red)
const SOFT = () => mix(color.surface, color.problem, 0.22).lerp(C(color.muted), 0.18);
const LINING = () => mix(color.ink, color.problem, 0.16).lerp(C(color.muted), 0.12);


/** The fixed anatomy: both pieces of the cut, the cavity lining behind, the outer ear, inner ear and the backdrop. */
export const EarSet: React.FC = () => {
  const geo = useMemo(() => {
    const up = pieceShape(UPPER, [[1240, -200], [150, -200]]);
    const lo = pieceShape(LOWER, [[-120, 2150], [1240, 2150]]);
    return {up: extrude(up, D, 0.03), lo: extrude(lo, D, 0.03)};
  }, []);
  const mats = useMemo(() => {
    const tx = tissueTex('cut');
    return {
      face: new THREE.MeshStandardMaterial({map: faceTexture(), bumpMap: tx, bumpScale: 0.8, roughness: 0.7, metalness: 0.05}),
      wall: new THREE.MeshStandardMaterial({color: mix(color.muted, color.problem, 0.25), map: tx, roughness: 0.6, metalness: 0}),
      lining: new THREE.MeshStandardMaterial({color: LINING(), map: tissueTex('lin'), roughness: 0.55, metalness: 0}),
      skin: new THREE.MeshStandardMaterial({color: SOFT(), map: tx, bumpMap: tx, bumpScale: 0.6, roughness: 0.6}),
      inner: new THREE.MeshStandardMaterial({color: mix(color.muted, color.surface, 0.35), roughness: 0.45, metalness: 0.1}),
      back: new THREE.MeshBasicMaterial({color: mix(color.ink, color.second, 0.1)}),
    };
  }, []);
  const lining = useMemo(() => {
    const q = ([[150, -200], [1240, -200], [1240, 2150], [-120, 2150], [-120, 1480], [60, 1380], [110, 1240], [128, 1100], [140, 980], [150, 890]] as P2[]).map(([x, y]) => L(x, y));
    const sh = new THREE.Shape(); sh.moveTo(q[0].x, q[0].y); q.slice(1).forEach((v) => sh.lineTo(v.x, v.y)); sh.lineTo(q[0].x, q[0].y);
    return new THREE.ShapeGeometry(sh);
  }, []);
  const pinna = useMemo(() => {
    const s = new THREE.Shape(); const p = ([[150, 620], [95, 640], [42, 720], [26, 830], [44, 960], [92, 1060], [150, 1095], [150, 1010],
      [112, 960], [96, 870], [104, 760], [150, 700]] as P2[]).map(([x, y]) => L(x, y));
    s.moveTo(p[0].x, p[0].y); s.splineThru(p.slice(1)); s.lineTo(p[0].x, p[0].y);
    return extrude(s, D * 0.9, 0.05);
  }, []);
  const cochlea = useMemo(() => {
    const [cx, cy] = [800, 846], pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 120; i++) { const a = (i / 120) * Math.PI * 5, r = 74 * (1 - (i / 120) * 0.72);
      pts.push(new THREE.Vector3(...L3(cx + r * Math.cos(a), cy + r * Math.sin(a) * 0.86, 0.03 - (i / 120) * 0.02))); }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 220, 15 * UPX, 10, false);
  }, []);
  const canals = useMemo(() => ([[748, 728, 34, 0], [790, 742, 30, 1.1], [770, 700, 26, 2.2]] as [number, number, number, number][]).map(([x, y, r, a]) => {
    const pts: THREE.Vector3[] = []; for (let i = 0; i <= 40; i++) { const u = (i / 40) * Math.PI * 1.7 + a;
      pts.push(new THREE.Vector3(...L3(x + r * Math.cos(u), y + r * Math.sin(u), 0.025))); }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 60, 7 * UPX, 8, false);
  }), []);
  // the backdrop: the cabin beyond the head (dark, a little blue), far enough to hide the stage floor
  const back = useMemo(() => { const a = pxAtZ(-200, -300, 1.0), b = pxAtZ(1300, 2200, 1.0); return {c: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1.0] as V3, w: b[0] - a[0], h: a[1] - b[1]}; }, []);
  return (
    <group>
      <mesh position={back.c} material={mats.back}><planeGeometry args={[back.w, back.h]} /></mesh>
      <group position={SLAB_POS} quaternion={SLAB_Q}>
        <mesh geometry={geo.up} material={[mats.face, mats.wall]} />
        <mesh geometry={geo.lo} material={[mats.face, mats.wall]} />
        {/* the cavities' far wall, lined with soft tissue (inside the head only: the outside stays open air) */}
        <mesh geometry={lining} position={[0, 0, -D + 0.004]} material={mats.lining} />
        <mesh geometry={pinna} material={mats.skin} position={[0, 0, 0.02]} />
        <mesh geometry={cochlea} material={mats.inner} />
        {canals.map((g, i) => <mesh key={i} geometry={g} material={mats.inner} />)}
        {/* a cool rim from the upper left catches every bevel */}
        <directionalLight position={[-2, 2, 2.5]} intensity={0.7} color={mix(color.paper, color.second, 0.4)} />
      </group>
    </group>
  );
};

// ───────── the moving parts
/** The eardrum: a half-disc membrane in the cavity (its cut edge drawn as a bright line), bulging by `bulge`
 *  (-1 = bowed fully out into the canal, +1 = pushed fully in). `strain` 0..1 tints it toward problem red. */
/** full eardrum bow in canvas px: 38 read as flat at phone size (visual review v3, 20-24 s), so 66 */
export const DRUM_PX = 66;
export const Eardrum: React.FC<{bulge: number; strain?: number; flash?: number}> = ({bulge, strain = 0, flash = 0}) => {
  const a = L(ANAT.drum.x, ANAT.drum.top), b = L(ANAT.drum.x, ANAT.drum.bottom);
  const R = a.distanceTo(b) / 2, my = (a.y + b.y) / 2, mx = (a.x + b.x) / 2;
  const B = bulge * DRUM_PX * UPX; // full bulge DRUM_PX px
  const q = Math.round(bulge * 200) / 200;
  const mem = useMemo(() => {
    const rings = 10, segs = 24, pos: number[] = [], idx: number[] = [];
    for (let i = 0; i <= rings; i++) for (let j = 0; j <= segs; j++) {
      const r = (i / rings) * R, ph = (j / segs) * Math.PI;
      const dy = r * Math.cos(ph), dz = -r * Math.sin(ph);
      pos.push(mx + q * DRUM_PX * UPX * (1 - (r / R) ** 2), my + dy, dz);
    }
    for (let i = 0; i < rings; i++) for (let j = 0; j < segs; j++) { const k = i * (segs + 1) + j; idx.push(k, k + segs + 1, k + 1, k + 1, k + segs + 1, k + segs + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    return g;
  }, [q, R, mx, my]);
  const edge = useMemo(() => {
    const pts: THREE.Vector3[] = []; for (let i = 0; i <= 24; i++) { const u = -1 + (i / 24) * 2; pts.push(new THREE.Vector3(mx + q * DRUM_PX * UPX * (1 - u * u), my + u * R, 0.012)); }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 4.5 * UPX, 8, false);
  }, [q, R, mx, my]);
  const pearl = C(color.paper).lerp(C(color.problem), strain * 0.8);
  void B;
  return (
    <group>
      <mesh geometry={mem}><meshStandardMaterial color={mix(color.paper, color.muted, 0.35).lerp(C(color.problem), strain * 0.5)} transparent opacity={0.55} side={THREE.DoubleSide} roughness={0.3} emissive={pearl} emissiveIntensity={0.08 + 0.5 * flash + 0.25 * strain} depthWrite={false} /></mesh>
      <mesh geometry={edge}><meshBasicMaterial color={pearl.clone().multiplyScalar(1 + flash * 1.5)} toneMapped={false} /></mesh>
    </group>
  );
};
/** the three little bones from the eardrum's centre to the inner ear; the hammer follows the drum */
export const Ossicles: React.FC<{bulge: number}> = ({bulge}) => {
  const m = useMemo(() => new THREE.MeshStandardMaterial({color: mix(color.paper, color.muted, 0.45), roughness: 0.5, metalness: 0.05}), []);
  const z = -0.1, dx = bulge * DRUM_PX * 0.7;
  const bone = (a: P2, b: P2, r: number, k: string) => {
    const A = new THREE.Vector3(...L3(a[0], a[1], z)), Bv = new THREE.Vector3(...L3(b[0], b[1], z));
    const mid = A.clone().add(Bv).multiplyScalar(0.5), len = A.distanceTo(Bv);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), Bv.clone().sub(A).normalize());
    return <mesh key={k} material={m} position={mid} quaternion={q}><capsuleGeometry args={[r * UPX, Math.max(0.001, len - 2 * r * UPX), 6, 10]} /></mesh>;
  };
  const tip: P2 = [ANAT.drum.x + dx + 6, 826];
  return (
    <group>
      {bone(tip, [478 + dx * 0.4, 752], 7, 'handle')}
      {bone([478 + dx * 0.4, 752], [500 + dx * 0.3, 736], 13, 'head')}
      {bone([506 + dx * 0.3, 740], [560, 760], 11, 'incus')}
      {bone([556, 762], [566, 800], 6, 'incus-leg')}
      {bone([568, 804], [ANAT.window[0] - 6, ANAT.window[1]], 5, 'stapes')}
      <mesh material={m} position={L3(ANAT.window[0] - 6, ANAT.window[1], z)} rotation={[0, Math.PI / 2, 0]} scale={[1, 1.4, 1]}><cylinderGeometry args={[10 * UPX, 10 * UPX, 4 * UPX, 16]} /></mesh>
    </group>
  );
};
/** Tube centre line (slab-local) at u 0 (middle ear) .. 1 (throat) */
const TUBE = new THREE.CatmullRomCurve3(ANAT.tube.map(([x, y]) => new THREE.Vector3(...L3(x, y, -0.07))));
const tubeNormal = (u: number) => { const t = TUBE.getTangentAt(u); return new THREE.Vector3(-t.y, t.x, 0).normalize(); };
/** The Eustachian tube's soft walls: two lips that meet (closed, `open` 0) or part (open 1) to show a lumen. */
export const TubeWalls: React.FC<{open: number; strain?: number; glow?: number; swollen?: number}> = ({open, strain = 0, glow = 0, swollen = 0}) => {
  const hw = 34 * UPX, sw = Math.round(swollen * 30) / 30, r = 0.55 * hw * (1 + 0.9 * sw); // swollen walls close the tube, readable at phone size
  const q = Math.round(open * 60) / 60; // open > 1 parts the walls wider than the drawn lumen (open scenes, review v3)
  const geos = useMemo(() => [1, -1].map((side) => {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 30; i++) {
      const u = i / 30, c = TUBE.getPointAt(u), n = tubeNormal(u);
      const pinch = Math.sin(Math.PI * Math.min(1, u * 1.15)); // the far ends stay a little open: the valve is the middle
      const off = r * 0.92 + (hw - r * 0.92) * q * (0.5 + 0.5 * pinch);
      pts.push(c.clone().add(n.multiplyScalar(side * off)));
    }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, r, 12, false);
  }), [q, hw, r]);
  const m = useMemo(() => new THREE.MeshStandardMaterial({color: mix(color.muted, color.problem, 0.35), roughness: 0.4, metalness: 0, emissive: C(color.problem), emissiveIntensity: 0}), []);
  // the tube as the lead: a warm-white glow along its walls (a light, not the amber air)
  const lit = C(color.problem).lerp(C(color.paper), clamp01(glow / Math.max(1e-3, glow + strain + swollen)));
  m.color.copy(mix(color.muted, color.problem, 0.35 + 0.55 * swollen));
  m.emissive.copy(lit); m.emissiveIntensity = 0.25 * strain + 0.8 * swollen + 0.55 * glow;
  return (
    <group>
      {geos.map((g, i) => <mesh key={i} geometry={g} material={m} />)}
      {glow > 0.01 && <pointLight position={tubePoint(0.5)} intensity={1.2 * glow} distance={0.8} decay={1.5} color={color.paper} />}
    </group>
  );
};
export const tubePoint = (u: number, jitter = 0): V3 => {
  const c = TUBE.getPointAt(clamp01(u)), n = tubeNormal(clamp01(u)).multiplyScalar(jitter);
  return [c.x + n.x, c.y + n.y, c.z];
};

/** points inside a px polygon, seeded */
const inside = (poly: P2[], x: number, y: number) => {
  let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
};
const CAVITY: P2[] = [[452, 750], [482, 724], [545, 712], [620, 728], [664, 780], [674, 850], [664, 930], [610, 972], [540, 962], [470, 920], [452, 890]];
const CANAL: P2[] = [[0, 782], [425, 782], [425, 872], [0, 872]];
const OUTSIDE: P2[] = [[-20, 480], [140, 480], [140, 1300], [-20, 1300]];
const sample = (poly: P2[], n: number, seed: string) => {
  const xs = poly.map((p) => p[0]), ys = poly.map((p) => p[1]);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const out: P2[] = []; let i = 0;
  while (out.length < n && i < n * 40) { const x = x0 + random(`${seed}x${i}`) * (x1 - x0), y = y0 + random(`${seed}y${i}`) * (y1 - y0); i++; if (inside(poly, x, y)) out.push([x, y]); }
  return out;
};
const PTS = {cavity: sample(CAVITY, 70, 'cav'), canal: sample(CANAL, 34, 'can'), outside: sample(OUTSIDE, 40, 'out')};

/**
 * The air, as light. Amber = the middle-ear air; blue = the outside air (canal and beyond).
 *  swell 0..1: the trapped air expands (brighter, bigger halos, faster jiggle, crowding the drum)
 *  ear 0..1: how much of the middle-ear air is there (0.5 = after some has slipped out)
 *  out 0..1: how dense the outside air is (cabin pressure); push 0..1: it crowds toward the drum
 *  flow -1..1: air streaming through the tube (+ down to the throat, - up into the ear), its phase from t
 */
export const Air: React.FC<{t: number; swell?: number; ear?: number; out?: number; push?: number; flow?: number; flowO?: number; drift?: number; knock?: number; lit?: number; reach?: number}> = ({t, swell = 0, ear = 1, out = 0.6, push = 0, flow = 0, flowO = 0, drift = 0, knock = 0, lit = 0, reach = 1}) => {
  const geoA = useMemo(() => new THREE.BufferGeometry(), []), geoB = useMemo(() => new THREE.BufferGeometry(), []);
  const amber = C(color.signal), blue = C(color.second);
  const pa: number[] = [], ca: number[] = [], pb: number[] = [], cb: number[] = [];
  const add = (p: number[], c: number[], col: THREE.Color, v: V3, a: number) => { if (a <= 0.01) return; p.push(...v); c.push(col.r * a, col.g * a, col.b * a); };
  const {cx, cy} = ANAT.cavity;
  PTS.cavity.forEach(([x, y], i) => {
    const k = random(`ak${i}`), a = clamp01((ear - k) / 0.1);
    const sp = 1 + 1.6 * swell, j = (6 + 10 * swell) * sp;
    let X = x + j * Math.sin(t * (2 + 3 * k) * sp + i), Y = y + j * Math.cos(t * (1.6 + 2.5 * k) * sp + i * 2.1);
    X -= swell * 14 * clamp01((600 - x) / 150); // crowd toward the drum as it swells
    X = Math.max(ANAT.drum.x + 10 - swell * 30, X);
    if (drift > 0) { // drift toward the tube's mouth (each particle its own share; none enters the tube)
      const [mx, my] = ANAT.tube[0], f = drift * (0.25 + 0.45 * k);
      X += (mx - 14 - X) * f; Y += (my - 20 - Y) * f;
    }
    add(pa, ca, amber, L3(X, Y, -0.04 - k * (D - 0.1)), a * (0.75 + 0.25 * swell));
    void cx; void cy;
  });
  const outPts = [...PTS.canal.map((p) => ({p, canal: true})), ...PTS.outside.map((p) => ({p, canal: false}))];
  outPts.forEach(({p: [x, y], canal}, i) => {
    const k = random(`bk${i}`), a = clamp01((out - k) / 0.1);
    const sp = 0.8 + out;
    let X = x + 8 * Math.sin(t * 1.8 * sp + i * 1.7), Y = y + 8 * Math.cos(t * 1.4 * sp + i);
    if (canal) X = Math.min(ANAT.drum.x - 8 + push * 30, X + push * 60 * clamp01(x / 430));
    add(pb, cb, blue, L3(X, Y, canal ? -0.05 - k * (D - 0.12) : 0.1 + k * 0.3), a * 0.8);
  });
  // air from the throat bumping against the shut tube (it can't get back up)
  if (knock > 0.01) for (let i = 0; i < 10; i++) {
    const u = 1 - 0.16 * Math.abs(Math.sin(t * (1.6 + 0.2 * i) + i * 1.9));
    const v = tubePoint(u, Math.sin(i * 2.1) * 10 * UPX);
    add(pa, ca, amber, [v[0], v[1], -0.08 - (i % 3) * 0.05], knock * 0.9);
  }
  // the stream through the tube
  if (flowO > 0.01 && flow !== 0) for (let i = 0; i < 22; i++) {
    const ph = ((t * 0.9 * Math.abs(flow) + i / 22) % 1);
    const u = (flow > 0 ? ph : 1 - ph) * reach; // reach < 1: only the tube's upper part (the mouth)
    const v = tubePoint(u, Math.sin(i * 2.3 + t * 4) * 8 * UPX);
    add(pa, ca, amber, [v[0], v[1], -0.08 - (i % 3) * 0.06], flowO * smooth(Math.min(ph, 1 - ph) * 8));
  }
  geoA.setAttribute('position', new THREE.Float32BufferAttribute(pa, 3)); geoA.setAttribute('color', new THREE.Float32BufferAttribute(ca, 3));
  geoB.setAttribute('position', new THREE.Float32BufferAttribute(pb, 3)); geoB.setAttribute('color', new THREE.Float32BufferAttribute(cb, 3));
  const glow = 0.6 + 1.6 * swell + 1.2 * lit;
  return (
    <group>
      <points geometry={geoA}><pointsMaterial map={halo()} vertexColors size={(0.05 + 0.03 * swell)} transparent blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></points>
      <points geometry={geoA}><pointsMaterial map={halo()} vertexColors size={0.16 + 0.08 * swell} transparent opacity={0.22} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></points>
      <points geometry={geoB}><pointsMaterial map={halo()} vertexColors size={0.045} transparent blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></points>
      {/* the air pocket lights its own walls (light is physical); the outside air faintly lights the canal */}
      <pointLight position={L3(560, 840, -0.12)} intensity={glow * ear} distance={0.9} decay={1.5} color={color.signal} />
      <pointLight position={L3(250, 826, -0.1)} intensity={0.5 * out} distance={0.9} decay={1.5} color={color.second} />
      {flowO > 0 && <pointLight position={tubePoint(0.5)} intensity={0.8 * flowO} distance={0.7} decay={1.5} color={color.signal} />}
    </group>
  );
};

/** the pop: a ring of light leaving the eardrum (one pulse) */
export const PopRing: React.FC<{k: number}> = ({k}) => {
  if (k <= 0 || k >= 1) return null;
  const s = 0.2 + 2.2 * k;
  return (
    <mesh position={L3(ANAT.drum.x, ANAT.canalY, 0.03)} scale={[s, s, 1]}>
      <ringGeometry args={[0.07, 0.085, 48]} />
      <meshBasicMaterial color={color.signal} transparent opacity={(1 - k) * 0.9} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
    </mesh>
  );
};
/** everything that sits on the slab (the moving anatomy and the air) goes in here */
export const OnSlab: React.FC<{children: React.ReactNode}> = ({children}) => <group position={SLAB_POS} quaternion={SLAB_Q}>{children}</group>;
