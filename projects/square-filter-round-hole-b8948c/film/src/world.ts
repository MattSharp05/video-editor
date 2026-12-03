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


// --- space: a star shell, Earth (Blue Marble, NASA), a grey Moon, the oxygen plume -------------------
export const makeStars = (n = 5000) => {
  const r = rng(101), pos: number[] = [], col: number[] = [];
  for (let i = 0; i < n; i++) {
    const u = r() * 2 - 1, a = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
    pos.push(1800 * s * Math.cos(a), 1800 * u, 1800 * s * Math.sin(a));
    const b = 0.25 + 0.75 * r() ** 3, w = r();
    col.push(b * (w > 0.8 ? 1 : 0.85), b * 0.9, b * (w < 0.2 ? 0.75 : 1));
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  const m = new THREE.PointsMaterial({size: 2.2, sizeAttenuation: false, vertexColors: true, fog: false, depthWrite: false});
  return new THREE.Points(g, m);
};
export const makeEarth = (tex: THREE.Texture, R: number) => {
  const g = new THREE.Group();
  const m = new THREE.MeshStandardMaterial({map: tex, roughness: 0.75, metalness: 0});
  const e = new THREE.Mesh(new THREE.SphereGeometry(R, 96, 64), m); g.add(e);
  // thin blue air on the limb (additive back-face shell)
  const air = new THREE.Mesh(new THREE.SphereGeometry(R * 1.035, 64, 48), new THREE.ShaderMaterial({
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.BackSide, fog: false,
    uniforms: {uSun: {value: new THREE.Vector3(1, 0, 0)}},
    vertexShader: `varying vec3 vN; varying vec3 vW; void main(){ vN = normalize(mat3(modelMatrix) * normal); vW = (modelMatrix * vec4(position,1.)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vW,1.); }`,
    fragmentShader: `uniform vec3 uSun; varying vec3 vN; varying vec3 vW; void main(){ vec3 v = normalize(cameraPosition - vW); float rim = pow(1.0 - abs(dot(v, vN)), 3.0); float lit = smoothstep(-0.3, 0.4, dot(-vN, uSun)); gl_FragColor = vec4(vec3(0.35, 0.6, 1.0) * rim * lit * 1.4, 1.0); }`,
  }));
  g.add(air);
  return {g, earth: e, air};
};
export const makeMoon = (R: number) => {
  const r = rng(55);
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d')!;
  x.fillStyle = '#8c8a86'; x.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 26; i++) { x.fillStyle = `rgba(60,60,62,${0.15 + r() * 0.25})`; x.beginPath(); x.ellipse(r() * 512, 40 + r() * 170, 20 + r() * 60, 12 + r() * 40, r() * 3, 0, 7); x.fill(); }
  for (let i = 0; i < 500; i++) { const rr = 1 + r() ** 3 * 9; x.strokeStyle = `rgba(200,198,192,${0.2 + r() * 0.3})`; x.beginPath(); x.arc(r() * 512, r() * 256, rr, 0, 7); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(new THREE.SphereGeometry(R, 64, 48), new THREE.MeshStandardMaterial({map: t, roughness: 0.95}));
};
// the oxygen plume: crystals streaming out of the service module's side and spreading (positions are a pure function of age)
export const makePlume = (n = 2500) => {
  const r = rng(202), seeds = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { seeds[i * 4] = r(); seeds[i * 4 + 1] = r(); seeds[i * 4 + 2] = r(); seeds[i * 4 + 3] = r(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
  const gr = x.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(230,240,250,0.6)'); gr.addColorStop(1, 'rgba(230,240,250,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  const m = new THREE.PointsMaterial({size: 0.5, map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: '#dfeaf2', opacity: 0.9, fog: false});
  const pts = new THREE.Points(g, m); pts.frustumCulled = false;
  // age: seconds since the blast; dir: the vent's outward normal (unit, world); along: the stack axis
  const update = (age: number, origin: THREE.Vector3, dir: THREE.Vector3, along: THREE.Vector3) => {
    const p = g.attributes.position as THREE.BufferAttribute; const side = new THREE.Vector3().crossVectors(dir, along).normalize();
    for (let i = 0; i < n; i++) {
      const born = seeds[i * 4] * 3.2, a = age - born;
      if (a < 0 || age < 0) { p.setXYZ(i, 0, -9999, 0); continue; }
      const sp = (3 + 9 * seeds[i * 4 + 1]) * (born < 0.15 ? 2.2 : 1), ang = (seeds[i * 4 + 2] - 0.5) * 1.5, ang2 = (seeds[i * 4 + 3] - 0.5) * 1.2;
      const d = dir.clone().addScaledVector(side, ang).addScaledVector(along, ang2).normalize();
      const q = origin.clone().addScaledVector(d, sp * a);
      p.setXYZ(i, q.x, q.y, q.z);
    }
    p.needsUpdate = true;
    m.opacity = 0.9 * Math.min(1, age * 6) * (age < 0 ? 0 : 1);
  };
  return {pts, mat: m, update};
};

// drifting motes in a light beam (stage shots) or weightless floaters (cabin): positions are a pure function of t
export const makeDust = (n: number, size: number, color: string, box: THREE.Box3, seed = 303, opacity = 0.8) => {
  const r = rng(seed), base = new Float32Array(n * 6);
  for (let i = 0; i < n; i++) { base[i * 6] = r(); base[i * 6 + 1] = r(); base[i * 6 + 2] = r(); base[i * 6 + 3] = r() * 6.28; base[i * 6 + 4] = 0.4 + r(); base[i * 6 + 5] = r(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
  const c = document.createElement('canvas'); c.width = c.height = 32; const x = c.getContext('2d')!;
  const gr = x.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 32, 32);
  const m = new THREE.PointsMaterial({size, map: new THREE.CanvasTexture(c), color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, fog: false});
  const pts = new THREE.Points(g, m); pts.frustumCulled = false;
  const s = box.getSize(new THREE.Vector3());
  const update = (t: number, rise = 0.12) => {
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < n; i++) {
      const ph = base[i * 6 + 3], sp = base[i * 6 + 4];
      const fx = (base[i * 6] + 0.03 * Math.sin(t * 0.5 * sp + ph)) % 1, fz = base[i * 6 + 2];
      const fy = (((base[i * 6 + 1] + t * rise * sp * 0.2) % 1) + 1) % 1;
      p.setXYZ(i, box.min.x + s.x * fx + 0.15 * Math.sin(t * 0.9 * sp + ph), box.min.y + s.y * fy, box.min.z + s.z * fz + 0.15 * Math.cos(t * 0.7 * sp + ph));
    }
    p.needsUpdate = true;
  };
  return {pts, mat: m, update};
};
