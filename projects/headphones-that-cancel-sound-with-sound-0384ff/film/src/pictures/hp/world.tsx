// The film's world (luminous-3d): a dark airplane cabin at night receding into fog, a giant noise-cancelling
// headphone floating in the aisle (cut away to show its microphones and speaker), and sound as glowing waves that
// light the seats, the floor and the headphone with their own colour.
// One meaning per colour for the whole film (script.md):
//   NOISE  (problem, red-coral)  the plane's hum and everything it carries
//   COPY   (second, cyan)        the flipped copy the speaker plays
//   QUIET  (signal, amber)       the flat line: what is left after cancelling, the thing to follow
//   VOICE  (violet, own colour)  a person's voice
//   paper white                  a part of the headphone being shown (mic, speaker)
// Everything is drawn from the scene clock (props), never from a clock or Math.random.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {random} from 'remotion';
import {color} from '../../brand/tokens';

export type V3 = [number, number, number];
export const NOISE = color.problem, COPY = color.second, QUIET = color.signal, PART = color.paper;
export const VOICE = '#B48CFF'; // lint-ok: the voice's own colour (script.md: violet = a voice); no token role is free for it

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
/** 0 -> 1 over `d` seconds once `s` seconds have passed since a cue (s may be negative). */
export const after = (s: number, d = 0.5) => smooth(s / d);
const mixHex = (a: string, b: string, k: number) => new THREE.Color(a).lerp(new THREE.Color(b), k);
/** An additive glow that is brightest where the tube faces the camera and fades to nothing at its edge (no hard
 *  band), and fades with distance like the stage fog. */
const haloMat = (c: string, falloff: number) => new THREE.ShaderMaterial({
  uniforms: {uC: {value: new THREE.Color(c)}, uO: {value: 1}, uF: {value: falloff}},
  vertexShader: `varying vec3 vN; varying vec3 vV; varying float vD;
    void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `uniform vec3 uC; uniform float uO; uniform float uF; varying vec3 vN; varying vec3 vV; varying float vD;
    void main(){ float f = abs(dot(normalize(vN), normalize(vV))); float a = pow(f, uF) * uO * (1.0 - smoothstep(10.0, 40.0, vD)); gl_FragColor = vec4(uC, a); }`,
  transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false,
});

// ───────── sound as functions of position x (world units) and time t (s)
export const HUM = {A: 0.26, k: (2 * Math.PI) / 0.95, w: 2 * Math.PI * 0.75};
/** The plane's hum: a steady sine rolling to the right. */
export const hum = (x: number, t: number, A = HUM.A) => A * Math.sin(HUM.k * x - HUM.w * t);
/** A voice: fast, jagged and always changing; syllables of random loudness travel to the right. */
export const voice = (x: number, t: number, A = 0.3) => {
  const u = x - 1.1 * t;
  const syl = Math.floor(u / 0.42), f = u / 0.42 - syl;
  const env = (0.35 + 0.65 * random(`syl${syl}`)) * Math.sin(Math.PI * f) ** 0.6;
  const g = (0.6 + 0.8 * random(`sylk${syl}`));
  return A * env * (0.55 * Math.sin(u * 31 * g) + 0.3 * Math.sin(u * 57 * g + 1.3) + 0.25 * Math.sin(u * 13 + t * 9));
};

// ───────── a glowing tube whose path changes every frame
const RAD = 10;
const useTubeGeo = (n: number) => useMemo(() => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * RAD * 3), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * RAD * 3), 3));
  const idx: number[] = [];
  for (let i = 0; i < n - 1; i++) for (let j = 0; j < RAD; j++) {
    const a = i * RAD + j, b = i * RAD + ((j + 1) % RAD), c = (i + 1) * RAD + j, d = (i + 1) * RAD + ((j + 1) % RAD);
    idx.push(a, c, b, b, c, d);
  }
  g.setIndex(idx);
  return g;
}, [n]);
const T = new THREE.Vector3(), N = new THREE.Vector3(), B = new THREE.Vector3(), P = new THREE.Vector3();
/** Fill a tube geometry along pts (parallel-transported frames), radius r(i) tapering at both ends. */
const fillTube = (g: THREE.BufferGeometry, pts: V3[], r: (i: number) => number) => {
  const pos = g.getAttribute('position') as THREE.BufferAttribute, nor = g.getAttribute('normal') as THREE.BufferAttribute;
  const n = pts.length;
  N.set(0, 0, 1);
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    T.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize();
    if (T.lengthSq() < 1e-9) T.set(1, 0, 0);
    N.addScaledVector(T, -N.dot(T));
    if (N.lengthSq() < 1e-6) N.set(0, 1, 0).addScaledVector(T, -T.y);
    N.normalize(); B.crossVectors(T, N);
    const rr = r(i);
    for (let j = 0; j < RAD; j++) {
      const th = (j / RAD) * Math.PI * 2, c = Math.cos(th), s = Math.sin(th);
      P.set(N.x * c + B.x * s, N.y * c + B.y * s, N.z * c + B.z * s);
      const k = (i * RAD + j) * 3;
      pos.array[k] = pts[i][0] + P.x * rr; pos.array[k + 1] = pts[i][1] + P.y * rr; pos.array[k + 2] = pts[i][2] + P.z * rr;
      nor.array[k] = P.x; nor.array[k + 1] = P.y; nor.array[k + 2] = P.z;
    }
  }
  pos.needsUpdate = true; nor.needsUpdate = true;
};

/** Points along x from x0 to x1 at height y(x) and depth z (n samples). */
export const along = (x0: number, x1: number, n: number, f: (x: number) => [number, number]): V3[] =>
  Array.from({length: n}, (_, i) => { const x = x0 + ((x1 - x0) * i) / (n - 1); const [y, z] = f(x); return [x, y, z]; });

/** A wave of light: a white-hot core, two soft halos in its colour, and real point lights in its colour that light
 *  whatever is near (the seats, the floor, the headphone). `o` fades it; `lights` is fixed per scene. */
export const Wave: React.FC<{pts: V3[]; c: string; r?: number; o?: number; lights?: number; li?: number; hot?: number}> =
  ({pts, c, r = 0.035, o = 1, lights = 3, li = 3, hot = 0.45}) => {
    const n = pts.length;
    const core = useTubeGeo(n), halo = useTubeGeo(n), halo2 = useTubeGeo(n);
    const mats = useMemo(() => ({
      core: new THREE.MeshBasicMaterial({color: mixHex(c, '#ffffff', hot), toneMapped: false, transparent: true}), // lint-ok: white-hot core of a light
      halo: haloMat(c, 2.2),
      halo2: haloMat(c, 3.0),
    }), [c, hot]);
    const taper = (i: number) => Math.min(1, i / 6, (n - 1 - i) / 6);
    fillTube(core, pts, (i) => r * taper(i));
    fillTube(halo, pts, (i) => r * 3 * taper(i));
    fillTube(halo2, pts, (i) => r * 8 * taper(i));
    mats.core.opacity = o; mats.halo.uniforms.uO.value = 0.55 * o; mats.halo2.uniforms.uO.value = 0.16 * o;
    if (o <= 0.002) return null;
    return (
      <group>
        <mesh geometry={halo2} material={mats.halo2} frustumCulled={false} renderOrder={2} />
        <mesh geometry={halo} material={mats.halo} frustumCulled={false} renderOrder={3} />
        <mesh geometry={core} material={mats.core} frustumCulled={false} renderOrder={4} />
        {Array.from({length: lights}, (_, k) => {
          const p = pts[Math.round(((k + 0.5) / lights) * (n - 1))];
          return <pointLight key={k} position={[p[0], p[1], p[2] + 0.15]} color={c} intensity={li * o} distance={4.5} decay={1.6} />;
        })}
      </group>
    );
  };

/** A small bright point (a spark where a peak meets a dip). */
export const Spark: React.FC<{p: V3; c: string; s: number}> = ({p, c, s}) => s <= 0.01 ? null : (
  <group position={p}>
    <mesh scale={0.05 * s}><sphereGeometry args={[1, 12, 8]} /><meshBasicMaterial color={mixHex(c, '#ffffff', 0.6)} toneMapped={false} /></mesh>{/* lint-ok: white-hot core of a spark */}
    <mesh scale={0.16 * s}><sphereGeometry args={[1, 12, 8]} /><meshBasicMaterial color={c} toneMapped={false} transparent opacity={0.35} blending={THREE.AdditiveBlending} depthWrite={false} /></mesh>
  </group>
);

// ───────── the cabin: a dark single-aisle airliner at night, seats receding into the fog
const windowTex = () => {
  const cv = document.createElement('canvas'); cv.width = 64; cv.height = 96;
  const g = cv.getContext('2d')!;
  const gr = g.createRadialGradient(32, 40, 2, 32, 48, 34);
  gr.addColorStop(0, color.paper); gr.addColorStop(0.55, color.muted); gr.addColorStop(1, color.ink);
  g.fillStyle = color.ink; g.fillRect(0, 0, 64, 96);
  g.save(); g.beginPath(); g.ellipse(32, 48, 24, 38, 0, 0, Math.PI * 2); g.clip(); g.fillStyle = gr; g.fillRect(0, 0, 64, 96); g.restore();
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const carpetTex = () => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 256;
  const g = cv.getContext('2d')!;
  g.fillStyle = color.shade; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1800; i++) { g.fillStyle = random(`cp${i}`) > 0.5 ? color.surface : color.ink; g.globalAlpha = 0.5;
    g.fillRect(random(`cx${i}`) * 256, random(`cy${i}`) * 256, 2, 2); }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 40); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const ROWS = 26, PITCH = 1.55, ROW0 = -1.6;
const SEAT_X = [0.95, 1.72, 2.49];
const rowZ = (i: number) => ROW0 - i * PITCH;
/** A seat back: a rounded slab (extruded rounded rectangle), its back facing the camera. */
const seatBackGeo = () => {
  const w = 0.68, h = 1.25, r = 0.14, sh = new THREE.Shape();
  sh.moveTo(-w / 2 + r, 0); sh.lineTo(w / 2 - r, 0); sh.quadraticCurveTo(w / 2, 0, w / 2, r); sh.lineTo(w / 2, h - r);
  sh.quadraticCurveTo(w / 2, h, w / 2 - r, h); sh.lineTo(-w / 2 + r, h); sh.quadraticCurveTo(-w / 2, h, -w / 2, h - r);
  sh.lineTo(-w / 2, r); sh.quadraticCurveTo(-w / 2, 0, -w / 2 + r, 0);
  const g = new THREE.ExtrudeGeometry(sh, {depth: 0.12, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.03, bevelSegments: 3, curveSegments: 6});
  g.translate(0, -h / 2, -0.06); return g;
};

export const Cabin: React.FC<{t: number}> = ({t}) => {
  const tex = useMemo(() => ({win: windowTex(), carpet: carpetTex()}), []);
  const mats = useMemo(() => ({
    seat: new THREE.MeshStandardMaterial({color: color.surface, roughness: 0.55, metalness: 0.08}),
    head: new THREE.MeshStandardMaterial({color: color.edge, roughness: 0.85}),
    screen: new THREE.MeshBasicMaterial({color: color.muted, toneMapped: false, transparent: true, opacity: 0.32}),
    wall: new THREE.MeshStandardMaterial({color: color.shade, roughness: 0.7, metalness: 0.1}),
    bin: new THREE.MeshStandardMaterial({color: color.surface, roughness: 0.5, metalness: 0.15}),
    floor: new THREE.MeshStandardMaterial({color: color.surface, map: tex.carpet, roughness: 0.9}),
    aisle: new THREE.MeshStandardMaterial({color: color.edge, roughness: 0.32, metalness: 0.25}),
    win: new THREE.MeshBasicMaterial({map: tex.win, color: color.muted, toneMapped: false}),
    strip: new THREE.MeshBasicMaterial({color: color.muted, toneMapped: false, transparent: true, opacity: 0.45}),
    guide: new THREE.MeshBasicMaterial({color: color.paper, toneMapped: false, transparent: true, opacity: 0.55}),
  }), [tex]);
  const seats = useMemo(() => {
    const back = seatBackGeo(), cush = new THREE.BoxGeometry(0.66, 0.2, 0.6), head = new THREE.BoxGeometry(0.52, 0.3, 0.05);
    const screen = new THREE.PlaneGeometry(0.3, 0.2), arm = new THREE.BoxGeometry(0.07, 0.09, 0.6);
    const list: {geo: THREE.BufferGeometry; mat: 'seat' | 'head' | 'screen'; ms: THREE.Matrix4[]}[] = [
      {geo: back, mat: 'seat', ms: []}, {geo: cush, mat: 'seat', ms: []}, {geo: head, mat: 'head', ms: []}, {geo: arm, mat: 'seat', ms: []},
      {geo: screen, mat: 'screen', ms: []}];
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-0.12, 0, 0)), one = new THREE.Vector3(1, 1, 1), q0 = new THREE.Quaternion();
    for (let r = 0; r < ROWS; r++) for (const side of [-1, 1]) for (const sx of SEAT_X) {
      const x = side * sx, z = rowZ(r);
      list[0].ms.push(new THREE.Matrix4().compose(new THREE.Vector3(x, 1.38, z + 0.32), q, one));
      list[1].ms.push(new THREE.Matrix4().compose(new THREE.Vector3(x, 0.72, z - 0.02), q0, one));
      list[2].ms.push(new THREE.Matrix4().compose(new THREE.Vector3(x, 1.84, z + 0.13), q, one));
      list[3].ms.push(new THREE.Matrix4().compose(new THREE.Vector3(x - side * 0.36, 0.98, z - 0.02), q0, one));
      list[4].ms.push(new THREE.Matrix4().compose(new THREE.Vector3(x, 1.5, z + 0.425), q, one));
    }
    return list;
  }, []);
  const wins = useMemo(() => Array.from({length: ROWS}, (_, r) => rowZ(r) + 0.2), []);
  return (
    <group>
      <hemisphereLight args={[color.muted, color.shade, 0.45]} />
      {/* carpet under the seats, a satin aisle runner that catches the waves' light, guide-light strips into the fog */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, -16]} material={mats.floor}><planeGeometry args={[7, 52]} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.025, -16]} material={mats.aisle}><planeGeometry args={[1.0, 52]} /></mesh>
      {[-1, 1].map((side) => <mesh key={side} position={[side * 0.52, 0.035, -16]} material={mats.guide}><boxGeometry args={[0.025, 0.01, 52]} /></mesh>)}
      {seats.map((s, k) => (
        <instancedMesh key={k} args={[s.geo, mats[s.mat], s.ms.length]} ref={(m) => { if (m) { s.ms.forEach((x, i) => m.setMatrixAt(i, x)); m.instanceMatrix.needsUpdate = true; } }} />
      ))}
      {[-1, 1].map((side) => (
        <group key={side}>
          <mesh position={[side * 3.3, 2.2, -18]} rotation={[0, -side * Math.PI / 2, 0]} material={mats.wall}><planeGeometry args={[48, 4.6]} /></mesh>
          <mesh position={[side * 2.55, 3.62, -19]} material={mats.bin}><boxGeometry args={[1.35, 0.72, 44]} /></mesh>
          <mesh position={[side * 1.9, 3.24, -19]} material={mats.strip}><boxGeometry args={[0.02, 0.02, 44]} /></mesh>
          {wins.map((z, i) => (
            <mesh key={i} position={[side * 3.27, 2.25, z]} rotation={[0, -side * Math.PI / 2, 0]} material={mats.win}><planeGeometry args={[0.42, 0.62]} /></mesh>
          ))}
          {wins.map((z, i) => (
            <mesh key={`d${i}`} position={[side * 0.52, 0.05, z - 0.4]} material={mats.guide} scale={0.03 * (0.8 + 0.4 * Math.sin(t * 2 + i))}><sphereGeometry args={[1, 6, 4]} /></mesh>
          ))}
        </group>
      ))}
      <mesh position={[0, 4.5, -18]} rotation={[Math.PI / 2, 0, 0]} material={mats.wall}><planeGeometry args={[7, 48]} /></mesh>
    </group>
  );
};

// ───────── the headphone: one ear cup cut in half (its far half kept), cushion, speaker, two microphones, headband
// Cup frame (before the group's turn): the back of the cup at x 0, its open side (the ear) at x +0.82, axis = +x.
const BASIS = new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 0, -1), new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, -1, 0));
const OUTER: [number, number][] = [[0.001, 0], [0.3, 0], [0.48, 0.05], [0.63, 0.16], [0.74, 0.34], [0.8, 0.55], [0.81, 0.75]];
const INNER: [number, number][] = [[0.75, 0.75], [0.745, 0.56], [0.69, 0.38], [0.59, 0.22], [0.45, 0.12], [0.28, 0.065], [0.001, 0.065]];
const cupGeos = () => {
  const prof = [...OUTER, ...INNER].map(([r, y]) => new THREE.Vector2(r, y));
  const shell = new THREE.LatheGeometry(prof, 48, 0, Math.PI).applyMatrix4(BASIS);
  shell.computeVertexNormals();
  const shape = new THREE.Shape(prof.map((v) => new THREE.Vector2(v.x, v.y)));
  const c1 = new THREE.ShapeGeometry(shape).applyMatrix4(new THREE.Matrix4().makeRotationY(-Math.PI / 2)).applyMatrix4(BASIS);
  const c2 = new THREE.ShapeGeometry(shape).applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI / 2)).applyMatrix4(BASIS);
  // the cut's bright edge: the profile as a thin line on the section face
  const edge = new THREE.BufferGeometry().setFromPoints([...prof, prof[0]].map((v) => new THREE.Vector3(v.x, v.y, 0).applyMatrix4(new THREE.Matrix4().makeRotationY(-Math.PI / 2)).applyMatrix4(BASIS)));
  const edge2 = new THREE.BufferGeometry().setFromPoints([...prof, prof[0]].map((v) => new THREE.Vector3(v.x, v.y, 0).applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI / 2)).applyMatrix4(BASIS)));
  const cushion = new THREE.TorusGeometry(0.72, 0.13, 14, 40, Math.PI)
    .applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, -1, 0), new THREE.Vector3(0, 0, -1), new THREE.Vector3(1, 0, 0)));
  // speaker: a cone (surround ring, cone, dust cap) facing +x, and its magnet behind
  const cone = new THREE.LatheGeometry([[0.06, 0.0], [0.2, 0.05], [0.38, 0.11], [0.44, 0.13]].map(([r, y]) => new THREE.Vector2(r, y)), 40)
    .applyMatrix4(new THREE.Matrix4().makeRotationZ(-Math.PI / 2));
  return {shell, c1, c2, edge, edge2, cushion, cone};
};

export type CupState = {micOut?: number; micIn?: number; micColor?: string; speaker?: number; speakerColor?: string; cone?: number; edge?: number};

/** One ear cup. `s` = state: the outside and inside microphones and the speaker glow by 0..1 in their colour. */
export const EarCup: React.FC<{s?: CupState; t: number}> = ({s = {}, t}) => {
  const g = useMemo(cupGeos, []);
  const mats = useMemo(() => ({
    shell: new THREE.MeshPhysicalMaterial({color: color.surface, roughness: 0.32, metalness: 0.35, clearcoat: 0.8, clearcoatRoughness: 0.25, side: THREE.DoubleSide}),
    cap: new THREE.MeshStandardMaterial({color: color.edge, roughness: 0.55, metalness: 0.2, side: THREE.DoubleSide}),
    cushion: new THREE.MeshStandardMaterial({color: color.shade, roughness: 0.75, metalness: 0.0}),
    cone: new THREE.MeshStandardMaterial({color: color.edge, roughness: 0.45, metalness: 0.4, side: THREE.DoubleSide}),
    metal: new THREE.MeshStandardMaterial({color: color.muted, roughness: 0.3, metalness: 0.8}),
    line: new THREE.LineBasicMaterial({color: color.muted, transparent: true, opacity: 0.55, toneMapped: false}),
  }), []);
  const micC = s.micColor ?? PART, spkC = s.speakerColor ?? PART;
  const coneX = 0.36 + 0.012 * (s.cone ?? 0) * Math.sin(t * 40);
  return (
    <group>
      <mesh geometry={g.shell} material={mats.shell} />
      <mesh geometry={g.c1} material={mats.cap} />
      <mesh geometry={g.c2} material={mats.cap} />
      <lineLoop geometry={g.edge} material={mats.line} />
      <lineLoop geometry={g.edge2} material={mats.line} />
      <mesh geometry={g.cushion} material={mats.cushion} position={[0.84, 0, 0]} />
      {[1, -1].map((k) => <mesh key={k} position={[0.84, k * 0.72, 0.001]} material={mats.cushion}><circleGeometry args={[0.13, 16]} /></mesh>)}
      {/* speaker: magnet + basket + cone, facing the ear */}
      <mesh position={[0.24, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={mats.metal}><cylinderGeometry args={[0.16, 0.16, 0.14, 28]} /></mesh>
      <group position={[coneX, 0, 0]}>
        <mesh geometry={g.cone} material={mats.cone} />
        <mesh position={[0.13, 0, 0]} rotation={[0, Math.PI / 2, 0]}><torusGeometry args={[0.45, 0.02, 8, 40]} /><meshStandardMaterial color={color.edge} roughness={0.6} /></mesh>
        <mesh position={[0.02, 0, 0]} scale={[0.5, 1, 1]}><sphereGeometry args={[0.08, 20, 12]} />
          <meshStandardMaterial color={color.edge} emissive={spkC} emissiveIntensity={2.2 * (s.speaker ?? 0)} toneMapped={false} /></mesh>
        <mesh position={[0.13, 0, 0]} rotation={[0, Math.PI / 2, 0]}><ringGeometry args={[0.43, 0.47, 40]} />
          <meshBasicMaterial color={spkC} transparent opacity={0.9 * (s.speaker ?? 0)} toneMapped={false} side={THREE.DoubleSide} /></mesh>
      </group>
      {(s.speaker ?? 0) > 0.01 && <pointLight position={[0.6, 0, 0.3]} color={spkC} intensity={2.5 * (s.speaker ?? 0)} distance={2.5} decay={1.5} />}
      {/* outside microphone on the back of the shell, facing the noise; inside microphone beside the speaker */}
      <Mic p={[0.08, 0.5, -0.05]} rot={[0, 0, 0.75]} glow={s.micOut ?? 0} c={micC} metal={mats.metal} />
      <Mic p={[0.62, 0.52, -0.05]} rot={[0, 0, -0.9]} glow={s.micIn ?? 0} c={micC} metal={mats.metal} />
    </group>
  );
};
const Mic: React.FC<{p: V3; rot: V3; glow: number; c: string; metal: THREE.Material}> = ({p, rot, glow, c, metal}) => (
  <group position={p} rotation={rot}>
    <mesh material={metal}><cylinderGeometry args={[0.055, 0.055, 0.09, 20]} /></mesh>
    <mesh position={[0, 0.05, 0]}><cylinderGeometry args={[0.048, 0.048, 0.015, 20]} />
      <meshStandardMaterial color={color.shade} emissive={c} emissiveIntensity={4 * glow} toneMapped={false} /></mesh>
    {glow > 0.01 && <>
      <mesh position={[0, 0.06, 0]} scale={0.085 * glow}><sphereGeometry args={[1, 12, 8]} />
        <meshBasicMaterial color={c} transparent opacity={0.35} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} /></mesh>
      <pointLight position={[0, 0.2, 0]} color={c} intensity={1.6 * glow} distance={1.6} decay={1.5} />
    </>}
  </group>
);

/** The whole headphone: the near cup (state s), the headband arcing over to the far cup in the fog.
 *  Placed by its near cup's back (pos), turned so the viewer sees into the cup, scaled by `scale`. */
export const Headphone: React.FC<{pos: V3; scale?: number; s?: CupState; t: number; turn?: number; band?: boolean}> = ({pos, scale = 1, s, t, turn = -0.55, band = true}) => {
  const bandGeo = useMemo(() => new THREE.TubeGeometry(new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.4, 0.86, -0.02), new THREE.Vector3(0.55, 1.5, -0.2), new THREE.Vector3(1.2, 2.05, -0.9),
    new THREE.Vector3(2.2, 2.1, -1.9), new THREE.Vector3(2.85, 1.5, -2.6), new THREE.Vector3(3.0, 0.86, -2.8)]), 64, 0.07, 10), []);
  const bandMat = useMemo(() => new THREE.MeshPhysicalMaterial({color: color.surface, roughness: 0.35, metalness: 0.4, clearcoat: 0.6}), []);
  return (
    <group position={pos} scale={scale} rotation={[0.1, turn, 0]}>
      <group scale={[1, 1.2, 1]}><EarCup s={s} t={t} /></group>
      {band && <>
        <mesh geometry={bandGeo} material={bandMat} />
        <group position={[3.3, 0, -2.6]} rotation={[0, Math.PI, 0]} scale={[1, 1.2, 1]}><EarCup t={t} /></group>
      </>}
    </group>
  );
};
/** Where a point of the near cup (cup frame) lands in the world for a Headphone placed with these props. */
export const cupPoint = (pt: V3, pos: V3, scale = 1, turn = -0.55): V3 => {
  const v = new THREE.Vector3(pt[0], pt[1] * 1.2, pt[2]).applyEuler(new THREE.Euler(0.1, turn, 0)).multiplyScalar(scale);
  return [v.x + pos[0], v.y + pos[1], v.z + pos[2]];
};

// ───────── a passenger in profile, seated, facing the aisle (the voice)
export const Passenger: React.FC<{pos: V3; talk: number; t: number}> = ({pos, talk, t}) => {
  const m = useMemo(() => new THREE.MeshStandardMaterial({color: color.surface, roughness: 0.55, metalness: 0.05}), []);
  const jaw = 0.02 * talk * (0.5 + 0.5 * Math.sin(t * 23));
  return (
    <group position={pos}>
      <mesh position={[0, 0.0, 0]} rotation={[0, 0, Math.PI / 2]} material={m}><capsuleGeometry args={[0.22, 0.55, 6, 16]} /></mesh>
      <mesh position={[0, -0.45, 0]} material={m}><boxGeometry args={[0.5, 0.75, 0.45]} /></mesh>
      <mesh position={[0.02, 0.28, 0]} material={m}><cylinderGeometry args={[0.09, 0.1, 0.22, 14]} /></mesh>
      <mesh position={[0.04, 0.55, 0]} scale={[1.05, 1.18, 1]} material={m}><sphereGeometry args={[0.21, 28, 20]} /></mesh>
      <mesh position={[0.25, 0.55, 0]} material={m}><sphereGeometry args={[0.045, 10, 8]} /></mesh>
      <mesh position={[0.2, 0.42 - jaw, 0]} scale={[1, 0.7, 1]} material={m}><sphereGeometry args={[0.07, 12, 8]} /></mesh>
      {/* his reading light above: a dim white rim on head and shoulders */}
      <pointLight position={[0.35, 1.3, 0.6]} color={color.paper} intensity={3.2} distance={3} decay={1.4} />
    </group>
  );
};
