// The film's objects, built in code in stage units (1 = about 9 cm: the canister is 2 wide). Each returns a group
// plus the handles the Scene animates. Everything is deterministic (seeded noise, no Math.random).
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {rng} from './kit/realism/noise';

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
};
// fine noise for a cloth / paper bump
const noiseTex = (seed: number, n = 256, streak = 0) => {
  const r = rng(seed);
  return canvasTex(n, n, (g) => {
    const d = g.createImageData(n, n);
    for (let i = 0; i < n * n; i++) { const y = Math.floor(i / n); const v = 128 + (r() - 0.5) * 90 + (streak ? Math.sin(y * streak) * 30 : 0); d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = 255; }
    g.putImageData(d, 0, 0);
  });
};

// --- gray tape: a roll (cloth-backed silver), cardboard core, a loose tail ---------------------------
export const makeTape = () => {
  const g = new THREE.Group();
  const bump = noiseTex(3, 256, 0.9); bump.wrapS = bump.wrapT = THREE.RepeatWrapping; bump.repeat.set(4, 1);
  const silver = new THREE.MeshStandardMaterial({color: '#a3a8ac', roughness: 0.5, metalness: 0.3, bumpMap: bump, bumpScale: 0.6});
  const R = 1, r = 0.66, W = 0.78;
  const outer = new THREE.Mesh(new THREE.CylinderGeometry(R, R, W, 96, 1, true), silver);
  const side = new THREE.MeshStandardMaterial({color: '#8d9194', roughness: 0.5, metalness: 0.45, side: THREE.DoubleSide});
  const ringG = new THREE.RingGeometry(r, R, 96, 1); ringG.rotateX(-Math.PI / 2);
  const top = new THREE.Mesh(ringG, side); top.position.y = W / 2;
  const bot = new THREE.Mesh(ringG.clone().rotateX(Math.PI), side); bot.position.y = -W / 2;
  // faint concentric lines on the faces: the wound layers
  const layers = canvasTex(256, 256, (c) => { c.fillStyle = '#8d9194'; c.fillRect(0, 0, 256, 256); for (let i = 0; i < 40; i++) { c.strokeStyle = i % 2 ? 'rgba(60,62,64,0.35)' : 'rgba(200,204,208,0.2)'; c.beginPath(); c.arc(128, 128, 85 + i * 1.08, 0, 7); c.stroke(); } });
  (top.material as THREE.MeshStandardMaterial) = side.clone(); (top.material as THREE.MeshStandardMaterial).map = layers;
  const coreM = new THREE.MeshStandardMaterial({color: '#a07a4e', roughness: 0.85, side: THREE.DoubleSide});
  const core = new THREE.Mesh(new THREE.CylinderGeometry(r, r, W + 0.02, 64, 1, true), coreM);
  const coreIn = new THREE.Mesh(new THREE.CylinderGeometry(r - 0.06, r - 0.06, W + 0.02, 64, 1, true), new THREE.MeshStandardMaterial({color: '#6e5233', roughness: 0.9, side: THREE.BackSide}));
  // tail: a strip peeling off the roll and curling down
  const tailPts: THREE.Vector3[] = [];
  for (let i = 0; i <= 24; i++) { const a = -0.3 + i * 0.05; tailPts.push(V(Math.cos(a) * (R + 0.004 + i * 0.012), 0, Math.sin(a) * (R + 0.004 + i * 0.012))); }
  for (let i = 1; i <= 10; i++) tailPts.push(tailPts[tailPts.length - 1].clone().add(V(-0.02 * i, 0, 0.12)));
  const curve = new THREE.CatmullRomCurve3(tailPts);
  const tailG = new THREE.BufferGeometry();
  const N = 60, pos: number[] = [], idx: number[] = [];
  for (let i = 0; i <= N; i++) { const p = curve.getPoint(i / N); pos.push(p.x, -W / 2 + 0.01, p.z, p.x, W / 2 - 0.01, p.z); if (i) { const a = (i - 1) * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
  tailG.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); tailG.setIndex(idx); tailG.computeVertexNormals();
  const tail = new THREE.Mesh(tailG, new THREE.MeshStandardMaterial({color: '#a9adb0', roughness: 0.45, metalness: 0.5, side: THREE.DoubleSide}));
  g.add(outer, top, bot, core, coreIn); void tail;
  g.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
};

// --- a clear plastic bag, puffed with air: a wrinkled translucent pillow with a seam -------------------
export const makePuffBag = (seed = 8) => {
  const geo = new THREE.SphereGeometry(1, 64, 40);
  const p = geo.attributes.position as THREE.BufferAttribute, r = rng(seed), ph = [r() * 6, r() * 6, r() * 6, r() * 6];
  for (let i = 0; i < p.count; i++) {
    const v = new THREE.Vector3().fromBufferAttribute(p, i);
    const w = 1 + 0.06 * Math.sin(v.x * 7 + ph[0]) * Math.cos(v.y * 6 + ph[1]) + 0.035 * Math.sin(v.z * 13 + v.x * 9 + ph[2]) + 0.02 * Math.sin(v.y * 21 + ph[3]);
    v.multiplyScalar(w); v.x *= 1.55; v.y *= 0.62; v.z *= 1.15;
    if (Math.abs(v.x) > 1.35) v.y *= 0.55;   // pinched seams at the ends
    p.setXYZ(i, v.x, v.y, v.z);
  }
  geo.computeVertexNormals();
  const m = new THREE.MeshPhysicalMaterial({color: '#e8eef2', roughness: 0.08, metalness: 0, transparent: true, opacity: 0.34, side: THREE.DoubleSide, clearcoat: 1, clearcoatRoughness: 0.05, depthWrite: false, specularIntensity: 1});
  const mesh = new THREE.Mesh(geo, m); mesh.renderOrder = 5;
  const g = new THREE.Group(); g.add(mesh); return g;
};

// --- the command module's lithium hydroxide canister: a square aluminium box with a grille on top ----
export const makeCanister = () => {
  const g = new THREE.Group();
  const bump = noiseTex(21, 256); bump.wrapS = bump.wrapT = THREE.RepeatWrapping;
  const al = new THREE.MeshStandardMaterial({color: '#b9bcc0', roughness: 0.3, metalness: 0.85, bumpMap: bump, bumpScale: 0.25});
  const body = new THREE.Mesh(new RoundedBoxGeometry(2, 2, 2, 4, 0.1), al);
  const grille = canvasTex(256, 256, (c) => {
    c.fillStyle = '#2b2d30'; c.fillRect(0, 0, 256, 256);
    for (let y = 0; y < 13; y++) for (let x = 0; x < 13; x++) { c.fillStyle = '#0b0c0d'; c.beginPath(); c.arc(16 + x * 18.7, 16 + y * 18.7, 6.5, 0, 7); c.fill(); }
  });
  const topP = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.7), new THREE.MeshStandardMaterial({map: grille, roughness: 0.5, metalness: 0.6}));
  topP.rotation.x = -Math.PI / 2; topP.position.y = 1.004;
  const botP = topP.clone(); botP.rotation.x = Math.PI / 2; botP.position.y = -1.004;
  const label = canvasTex(256, 256, (c) => {
    c.fillStyle = 'rgba(0,0,0,0)'; c.clearRect(0, 0, 256, 256);
    c.fillStyle = '#1a1c1e'; c.font = 'bold 54px sans-serif'; c.textAlign = 'center'; c.fillText('LiOH', 128, 120); c.font = 'bold 24px sans-serif'; c.fillText('CM  CANISTER', 128, 160);
  });
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshStandardMaterial({map: label, transparent: true, roughness: 0.6}));
  lab.position.z = 1.005;
  // a strap handle on top
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.045, 8, 24, Math.PI), new THREE.MeshStandardMaterial({color: '#2a2b2d', roughness: 0.6}));
  handle.position.y = 1.0;
  g.add(body, topP, botP, lab, handle);
  g.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
};

// --- the lunar module's round socket: a panel with a round port (radius 1.2: the cube's 2.83 diagonal won't pass) ---
export const SOCKET_R = 1.2;
export const makeSocket = () => {
  const g = new THREE.Group();
  const s = new THREE.Shape(); s.moveTo(-3.4, -3.4); s.lineTo(3.4, -3.4); s.lineTo(3.4, 3.4); s.lineTo(-3.4, 3.4); s.lineTo(-3.4, -3.4);
  const hole = new THREE.Path(); hole.absarc(0, 0, SOCKET_R, 0, Math.PI * 2, true); s.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(s, {depth: 0.35, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 2, curveSegments: 96});
  geo.rotateX(-Math.PI / 2); geo.translate(0, -0.35, 0);
  const bump = noiseTex(33, 256); bump.wrapS = bump.wrapT = THREE.RepeatWrapping; bump.repeat.set(3, 3);
  const panel = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({color: '#3a3d40', roughness: 0.55, metalness: 0.6, bumpMap: bump, bumpScale: 0.3}));
  // the port: a polished rim and a dark bore with the round cartridge's grille at the bottom
  const rim = new THREE.Mesh(new THREE.TorusGeometry(SOCKET_R + 0.06, 0.09, 16, 96), new THREE.MeshStandardMaterial({color: '#c9ccd0', roughness: 0.22, metalness: 0.95}));
  rim.rotation.x = Math.PI / 2; rim.position.y = 0.04;
  const bore = new THREE.Mesh(new THREE.CylinderGeometry(SOCKET_R, SOCKET_R, 2.2, 96, 1, true), new THREE.MeshStandardMaterial({color: '#202224', roughness: 0.5, metalness: 0.7, side: THREE.BackSide}));
  bore.position.y = -1.1;
  const grille = canvasTex(256, 256, (c) => { c.fillStyle = '#1b1c1e'; c.fillRect(0, 0, 256, 256); c.strokeStyle = '#4a4d50'; c.lineWidth = 5; for (let i = 0; i < 8; i++) { c.beginPath(); c.arc(128, 128, 14 + i * 15, 0, 7); c.stroke(); } });
  const floor = new THREE.Mesh(new THREE.CircleGeometry(SOCKET_R, 64), new THREE.MeshStandardMaterial({map: grille, roughness: 0.6, metalness: 0.5}));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -2.0;
  g.add(panel, rim, bore, floor);
  panel.receiveShadow = true; rim.castShadow = rim.receiveShadow = true;
  return g;
};

// --- a clear plastic bag (a wrinkled translucent sheet) ----------------------------------------------
export const makeBag = (seed = 5) => {
  const geo = new THREE.PlaneGeometry(3.2, 3.6, 40, 44);
  const p = geo.attributes.position as THREE.BufferAttribute, r = rng(seed);
  const ph = [r() * 6, r() * 6, r() * 6];
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, 0.09 * Math.sin(x * 3.1 + ph[0]) * Math.cos(y * 2.3 + ph[1]) + 0.05 * Math.sin(x * 7.3 + y * 5.1 + ph[2])); }
  geo.computeVertexNormals();
  const m = new THREE.MeshPhysicalMaterial({color: '#dfe6ea', roughness: 0.12, metalness: 0, transparent: true, opacity: 0.32, side: THREE.DoubleSide, clearcoat: 1, clearcoatRoughness: 0.1, depthWrite: false});
  const mesh = new THREE.Mesh(geo, m); mesh.renderOrder = 5;
  return {mesh, mat: m};
};

// --- cardboard: a flight-plan cover ------------------------------------------------------------------
export const makeCard = (w = 2.6, h = 3.3, text = 'FLIGHT PLAN') => {
  const tex = canvasTex(256, 320, (c) => {
    c.fillStyle = '#b88f5c'; c.fillRect(0, 0, 256, 320);
    const r = rng(41); for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(${90 + r() * 60},${60 + r() * 40},${30 + r() * 20},0.18)`; c.fillRect(r() * 256, r() * 320, 2, 1 + r() * 3); }
    c.fillStyle = '#3a2a18'; c.font = 'bold 28px sans-serif'; c.textAlign = 'center'; c.fillText(text, 128, 80); c.font = '18px sans-serif'; c.fillText('APOLLO 13', 128, 112);
    c.strokeStyle = 'rgba(58,42,24,0.6)'; c.lineWidth = 3; c.strokeRect(18, 18, 220, 284);
  });
  const m = new THREE.MeshStandardMaterial({map: tex, roughness: 0.92});
  const edge = new THREE.MeshStandardMaterial({color: '#8c6a40', roughness: 0.95});
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, 0.06, h), [edge, edge, m, edge, edge, edge]);
  mesh.castShadow = mesh.receiveShadow = true; return mesh;
};

// --- a suit hose (ribbed, blue-grey) along a curve ---------------------------------------------------
export const makeHose = (pts: THREE.Vector3[], rad = 0.2) => {
  const curve = new THREE.CatmullRomCurve3(pts);
  const geo = new THREE.TubeGeometry(curve, 140, rad, 16, false);
  const bump = canvasTex(64, 256, (c) => { for (let y = 0; y < 256; y++) { const v = 128 + 110 * Math.sin(y * 0.8); c.fillStyle = `rgb(${v},${v},${v})`; c.fillRect(0, y, 64, 1); } });
  bump.wrapS = bump.wrapT = THREE.RepeatWrapping; bump.repeat.set(1, 3);
  const m = new THREE.MeshStandardMaterial({color: '#7f93a6', roughness: 0.45, metalness: 0.2, bumpMap: bump, bumpScale: 1.2});
  const mesh = new THREE.Mesh(geo, m); mesh.castShadow = true; return {mesh, curve};
};

// --- one CO2 bubble kind for the whole film: dull grey-green, glossy ---------------------------------
export const CO2_COL = '#9bb0a0';
export const makeBubbles = (n: number) => {
  const m = new THREE.MeshStandardMaterial({color: '#6f9a80', roughness: 0.25, metalness: 0.0, transparent: true, opacity: 0.6, emissive: new THREE.Color('#3d6a50'), emissiveIntensity: 0.55});
  const mesh = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 16, 12), m, n);
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.frustumCulled = false;
  return {mesh, mat: m};
};

// --- a seated figure in silhouette (no face): body, head, shoulders --------------------------------
export const makeFigure = (tone = '#2a2d31') => {
  const m = new THREE.MeshStandardMaterial({color: tone, roughness: 0.7, metalness: 0.1});
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.42, 1.0, 6, 16), m); body.position.y = 0.9; body.scale.set(1.15, 1, 0.8);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.3, 20, 14), m); head.position.y = 1.95;
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.15, 0.25, 12), m); neck.position.y = 1.65;
  g.add(body, head, neck); g.traverse((o) => { if ((o as THREE.Mesh).isMesh) o.castShadow = true; });
  return {g, mat: m};
};

// --- the command module capsule under three main chutes (orange and white gores) -------------------
export const makeChutes = () => {
  const g = new THREE.Group();
  const prof = [V(0, 0, 0), V(1.95, 0.0, 0), V(1.98, 0.12, 0), V(1.7, 0.6, 0), V(0.35, 2.9, 0), V(0, 3.0, 0)].map((p) => new THREE.Vector2(p.x, p.y));
  const cap = new THREE.Mesh(new THREE.LatheGeometry(prof, 48), new THREE.MeshStandardMaterial({color: '#c9c3b6', roughness: 0.35, metalness: 0.6}));
  const shield = new THREE.Mesh(new THREE.SphereGeometry(2.6, 40, 12, 0, Math.PI * 2, Math.PI - 0.85, 0.85), new THREE.MeshStandardMaterial({color: '#5a4630', roughness: 0.8}));
  shield.position.y = 2.15; shield.scale.y = 0.45;
  g.add(cap, shield);
  const chutes: THREE.Group[] = [];
  for (let k = 0; k < 3; k++) {
    const geo = new THREE.SphereGeometry(6, 36, 10, 0, Math.PI * 2, 0, 1.15);
    const pos = geo.attributes.position as THREE.BufferAttribute, col: number[] = [];
    for (let i = 0; i < pos.count; i++) { const a = Math.atan2(pos.getZ(i), pos.getX(i)); const gore = Math.floor(((a + Math.PI) / (Math.PI * 2)) * 18) % 2; const ring = pos.getY(i) > 4.4 ? 1 : 0; const w = gore || ring; col.push(w ? 0.92 : 0.95, w ? 0.9 : 0.42, w ? 0.86 : 0.12); }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    const dome = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.8, side: THREE.DoubleSide}));
    dome.scale.y = 0.75;
    const cg = new THREE.Group(); cg.add(dome);
    // risers: lines from the skirt down to the capsule top
    const lp: number[] = []; const rimY = 6 * Math.cos(1.15) * 0.75, rimR = 6 * Math.sin(1.15);
    for (let i = 0; i < 18; i++) { const a = (i / 18) * Math.PI * 2; lp.push(rimR * Math.cos(a), rimY, rimR * Math.sin(a), 0, -13, 0); }
    const lg = new THREE.BufferGeometry(); lg.setAttribute('position', new THREE.Float32BufferAttribute(lp, 3));
    cg.add(new THREE.LineSegments(lg, new THREE.LineBasicMaterial({color: '#d8d2c4', transparent: true, opacity: 0.6})));
    const ang = (k / 3) * Math.PI * 2 + 0.4;
    cg.position.set(Math.cos(ang) * 6.2, 17, Math.sin(ang) * 6.2); cg.rotation.set(Math.sin(ang) * 0.35, 0, -Math.cos(ang) * 0.35);
    chutes.push(cg); g.add(cg);
  }
  return {g, chutes};
};
