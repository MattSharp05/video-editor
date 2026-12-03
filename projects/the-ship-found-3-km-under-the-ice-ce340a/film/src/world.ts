// Sky, sea, pack ice, seabed and marine snow. Wave height is one function in JS and GLSL so boats ride it.
import * as THREE from 'three';
import {rng} from './kit/realism/noise';

export const SUN_DIR = new THREE.Vector3(0.62, 0.12, -0.78).normalize(); // low amber sun behind the ship, ahead-left

// --- waves: a few sines plus one travelling storm crest -------------------------------------------
export type Sea = {amp: number; crest: number; crestX: number; t: number};
export const waveH = (x: number, z: number, s: Sea) =>
  s.amp * (0.5 * Math.sin(0.16 * x + 1.1 * s.t) + 0.35 * Math.sin(0.11 * (0.6 * x + 0.8 * z) + 0.8 * s.t) + 0.22 * Math.sin(0.31 * (0.8 * x - 0.6 * z) + 1.7 * s.t))
  + s.crest * Math.exp(-(((x - s.crestX) / 9) ** 2)) * (1 + 0.15 * Math.sin(0.05 * z));
const WAVE_GLSL = /* glsl */ `
uniform float uAmp, uCrest, uCrestX, uT;
float waveH(vec2 p) {
  return uAmp * (0.5 * sin(0.16 * p.x + 1.1 * uT) + 0.35 * sin(0.11 * (0.6 * p.x + 0.8 * p.y) + 0.8 * uT) + 0.22 * sin(0.31 * (0.8 * p.x - 0.6 * p.y) + 1.7 * uT))
    + uCrest * exp(-pow((p.x - uCrestX) / 9.0, 2.0)) * (1.0 + 0.15 * sin(0.05 * p.y));
}`;
const NOISE_GLSL = /* glsl */ `
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1,0)), u.x), mix(h21(i + vec2(0,1)), h21(i + vec2(1,1)), u.x), u.y); }
float fbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++){ s += a * vnoise(p); p *= 2.03; a *= 0.5; } return s; }
// distance to the nearest plate edge (F2 - F1 of a jittered grid)
vec2 cells(vec2 p){ vec2 i = floor(p), f = fract(p); float d1 = 9.0, d2 = 9.0; float id = 0.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++){ vec2 g = vec2(x, y); vec2 o = vec2(h21(i + g), h21(i + g + 17.0));
    float d = length(g + o - f); if (d < d1){ d2 = d1; d1 = d; id = h21(i + g + 3.1); } else if (d < d2) d2 = d; }
  return vec2(d2 - d1, id); }`;

// --- sky dome: dark navy above, a low amber glow toward the sun; storm greys it ---------------------
export const makeSky = () => {
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {uSun: {value: SUN_DIR}, uStorm: {value: 0}, uDim: {value: 1}},
    vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `uniform vec3 uSun; uniform float uStorm, uDim; varying vec3 vD;
      void main(){ float e = clamp(vD.y, -0.2, 1.0); float s = max(dot(normalize(vD), uSun), 0.0);
        vec3 zen = vec3(0.025, 0.04, 0.075), hor = vec3(0.16, 0.15, 0.17), glow = vec3(1.0, 0.55, 0.2);
        vec3 c = mix(hor, zen, pow(max(e, 0.0), 0.45));
        c += glow * (0.55 * pow(s, 8.0) + 0.25 * pow(s, 2.0)) * exp(-max(e, 0.0) * 5.0) * (1.0 - uStorm);
        c += vec3(1.0, 0.75, 0.45) * smoothstep(0.9993, 0.9997, s) * 2.5 * (1.0 - uStorm);
        c = mix(c, mix(vec3(0.11, 0.12, 0.13), vec3(0.05, 0.06, 0.07), max(e, 0.0)), uStorm);
        gl_FragColor = vec4(c * uDim, 1.0); }`,
  });
  return new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), m);
};
export const HORIZON = new THREE.Color(0.16, 0.15, 0.17);

// --- the sea: displaced grid that follows the camera, fresnel toward the horizon colour ------------
export const makeSea = () => {
  const geo = new THREE.PlaneGeometry(700, 700, 280, 280); geo.rotateX(-Math.PI / 2);
  const m = new THREE.MeshStandardMaterial({color: '#0b1820', roughness: 0.16, metalness: 0});
  const u = {uAmp: {value: 1}, uCrest: {value: 0}, uCrestX: {value: 0}, uT: {value: 0}, uHor: {value: HORIZON.clone()}};
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${WAVE_GLSL}\nvarying vec3 vWP;`)
      .replace('#include <beginnormal_vertex>', `vec3 wp0 = (modelMatrix * vec4(position, 1.0)).xyz;
        float e = 0.6; float h0 = waveH(wp0.xz), hx = waveH(wp0.xz + vec2(e, 0.0)), hz = waveH(wp0.xz + vec2(0.0, e));
        vec3 objectNormal = normalize(vec3(-(hx - h0) / e, 1.0, -(hz - h0) / e));`)
      .replace('#include <begin_vertex>', `vec3 transformed = position; transformed.y += h0; vWP = wp0 + vec3(0.0, h0, 0.0);`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nuniform vec3 uHor; varying vec3 vWP;`)
      .replace('#include <dithering_fragment>', `float fr = pow(1.0 - max(dot(normalize(cameraPosition - vWP), vec3(0,1,0)), 0.0), 4.0);
        gl_FragColor.rgb = mix(gl_FragColor.rgb, uHor * 1.1, fr * 0.85);
        float foam = smoothstep(7.0, 12.5, vWP.y) * 0.7;
        gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(0.62, 0.68, 0.7), clamp(foam, 0.0, 1.0));\n#include <dithering_fragment>`);
  };
  const mesh = new THREE.Mesh(geo, m); mesh.receiveShadow = true;
  return {mesh, u};
};

// --- pack ice: plates from a cell pattern, coverage grows; a hole around the ship that shrinks ------
export const makeIce = () => {
  const geo = new THREE.PlaneGeometry(1800, 1800, 1, 1); geo.rotateX(-Math.PI / 2);
  const m = new THREE.MeshStandardMaterial({color: '#e6f0f7', roughness: 0.6, metalness: 0});
  const u = {uCov: {value: 0}, uHole: {value: new THREE.Vector4(0, 0, 26, 6)}, uHoleOn: {value: 1}};
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nuniform float uCov, uHoleOn; uniform vec4 uHole; varying vec3 vWP;\n${NOISE_GLSL}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 p = vWP.xz; vec2 w = p + 6.0 * vec2(fbm(p * 0.05), fbm(p * 0.05 + 7.3));
        vec2 c = cells(w / 16.0); vec2 c2 = cells(w / 5.0); float n = fbm(p * 0.012) * 0.7 + c.y * 0.3;
        float edge = smoothstep(0.0, 0.05, c.x) * mix(1.0, smoothstep(0.0, 0.05, c2.x), 0.35);
        vec2 q = (p - uHole.xy) / uHole.zw; float inside = 1.0 - smoothstep(0.85, 1.0, length(q));
        if (uHoleOn > 0.0 && inside > 0.5) discard;
        bool forced = uHoleOn < 0.0 && inside > 0.5;
        if (!forced && (n > uCov || edge < 0.3)) discard;
        float snow = fbm(p * 0.35);
        diffuseColor.rgb *= (0.85 + 0.22 * snow);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.5, 0.68, 0.8), smoothstep(0.7, 0.3, edge) * 0.7);`);
  };
  const mesh = new THREE.Mesh(geo, m); mesh.position.y = 0.12; mesh.receiveShadow = true;
  return {mesh, u};
};

// --- pressure-ridge blocks along both sides of the hull --------------------------------------------
export const makeRidges = (n = 240) => {
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const m = new THREE.MeshStandardMaterial({color: '#cfe0ea', roughness: 0.4});
  const mesh = new THREE.InstancedMesh(geo, m, n); mesh.castShadow = true; mesh.receiveShadow = true;
  const r = rng(21);
  const blocks = Array.from({length: n}, (_, i) => {
    const side = i % 2 ? 1 : -1, x = -24 + r() * 46;
    return {x, side, dist: 4.6 + r() * 9, w: 1.2 + r() * 2.6, h: 0.5 + r() * 0.9, d: 1 + r() * 2.2, tilt: 0.4 + r() * 0.9, yaw: (r() - 0.5) * 0.8, delay: r() * 0.5, lift: r() * 2.5};
  });
  const o = new THREE.Object3D();
  const update = (sq: number, shipX: number) => {
    blocks.forEach((b, i) => {
      const k = Math.min(1, Math.max(0, (sq - b.delay * 0.6) / (1 - b.delay * 0.6)));
      const reach = b.dist - (b.dist - 4.3) * k * (b.dist < 8 ? 1 : 0.5);
      o.position.set(shipX + b.x, -0.6 + (0.7 + b.lift * (b.dist < 8 ? 1 : 0.4)) * k + (k > 0 ? 0 : -2), b.side * reach);
      o.rotation.set(b.side * b.tilt * k, b.yaw, (b.yaw * 0.6) * k);
      o.scale.set(b.w, b.h, b.d); o.updateMatrix(); mesh.setMatrixAt(i, o.matrix);
    });
    mesh.instanceMatrix.needsUpdate = true;
  };
  return {mesh, update};
};

// --- underwater: seabed, the surface seen from below, marine snow, light cone ----------------------
export const makeSeabed = (y: number) => {
  const geo = new THREE.PlaneGeometry(240, 240, 160, 160); geo.rotateX(-Math.PI / 2);
  const p = geo.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, 0.6 * Math.sin(x * 0.21) * Math.sin(z * 0.17) + 0.3 * Math.sin(x * 0.9 + z * 0.7) + 0.0006 * (x * x + z * z) * 0.2); }
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({color: '#4a4842', roughness: 1})); mesh.position.y = y; mesh.receiveShadow = true;
  return mesh;
};
export const makeUnderside = () => {
  const geo = new THREE.PlaneGeometry(600, 600, 1, 1); geo.rotateX(Math.PI / 2);
  const m = new THREE.ShaderMaterial({
    fog: false, depthWrite: false, side: THREE.DoubleSide,
    uniforms: {uCov: {value: 0.6}, uT: {value: 0}},
    vertexShader: `varying vec3 vWP; void main(){ vWP = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vWP, 1.0); }`,
    fragmentShader: `uniform float uCov, uT; varying vec3 vWP;\n${NOISE_GLSL}
      void main(){ vec2 p = vWP.xz + vec2(uT * 3.0, 0.0); vec2 c = cells(p / 9.0); float n = fbm(p * 0.02) * 0.7 + c.y * 0.3;
        float ice = step(n, uCov) * smoothstep(0.05, 0.15, c.x);
        float d = length(vWP.xz - cameraPosition.xz); float fade = exp(-d * 0.012);
        vec3 water = vec3(0.10, 0.30, 0.36) * (0.8 + 0.4 * fbm(p * 0.08 + uT));
        vec3 c3 = mix(water, vec3(0.012, 0.03, 0.04), ice * 0.9);
        gl_FragColor = vec4(mix(vec3(0.0, 0.02, 0.03), c3, fade), 1.0); }`,
  });
  return {mesh: new THREE.Mesh(geo, m), u: m.uniforms};
};
export const makeSnow = (n = 2600, box = 40) => {
  const r = rng(33); const base = new Float32Array(n * 3);
  for (let i = 0; i < n * 3; i++) base[i] = (r() - 0.5) * box;
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  const c = document.createElement('canvas'); c.width = c.height = 32; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 32, 32);
  const mat = new THREE.PointsMaterial({size: 0.09, map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, color: '#9fb8c0', opacity: 0.7, blending: THREE.AdditiveBlending});
  const pts = new THREE.Points(geo, mat);
  // particles fill a box around the camera and drift up past it as the camera sinks (wrap = endless)
  const update = (cam: THREE.Vector3, rise: number) => {
    const a = geo.attributes.position as THREE.BufferAttribute;
    const wrap = (v: number) => ((v % box) + box * 1.5) % box - box / 2;
    for (let i = 0; i < n; i++) a.setXYZ(i, cam.x + wrap(base[i * 3] - cam.x), cam.y + wrap(base[i * 3 + 1] + rise - cam.y), cam.z + wrap(base[i * 3 + 2] - cam.z));
    a.needsUpdate = true;
  };
  return {pts, update, mat};
};
// soft additive cone for a beam of light in murky water (apex at the origin, pointing down -y before rotation)
export const makeBeam = (len = 26, radius = 6) => {
  const geo = new THREE.ConeGeometry(radius, len, 32, 1, true); geo.translate(0, -len / 2, 0);
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
    uniforms: {uO: {value: 1}, uLen: {value: len}},
    vertexShader: `varying float vA; varying vec3 vN, vV; void main(){ vA = -position.y; vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform float uO, uLen; varying float vA; varying vec3 vN, vV;
      void main(){ float k = 1.0 - vA / uLen; float edge = pow(abs(dot(vN, vV)), 1.5);
        gl_FragColor = vec4(vec3(1.0, 0.93, 0.78) * 0.16 * k * k * edge * uO, 1.0); }`,
  });
  return {mesh: new THREE.Mesh(geo, m), u: m.uniforms};
};
