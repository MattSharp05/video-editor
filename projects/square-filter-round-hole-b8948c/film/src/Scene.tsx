// One world per shot, each in its own group far from the others; everything is a pure function of t, built once.
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {T, shotOf, ramp, lin, STEPS, co2Level, DUR_S} from './timeline';
import {camAt, setCam, SPACE, CABIN, HOME} from './cam';
import {makeTape, makePuffBag, makeCanister, makeSocket, makeCard, makeHose, makeBubbles, makeFigure, makeChutes, SOCKET_R} from './props';
import {makeSky, makeSea, makeStars, makeEarth, makeMoon, makePlume, makeDust} from './world';
import {rng} from './kit/realism/noise';
import type {Assets} from './assets';

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const shadowed = (o: THREE.Object3D) => o.traverse((c) => { if ((c as THREE.Mesh).isMesh) { c.castShadow = true; c.receiveShadow = true; } });
const glowTex = (() => {
  let t: THREE.Texture | null = null;
  return () => {
    if (t) return t;
    const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128); t = new THREE.CanvasTexture(c); return t;
  };
})();
const glow = (color: string, size: number) => {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: glowTex(), color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0, fog: false}));
  s.scale.setScalar(size); return s;
};
// a dark, faintly glossy stage floor with a warm key, a cool rim and black falloff
const makeStage = (seed: number) => {
  const g = new THREE.Group();
  const floor = new THREE.Mesh(new THREE.CircleGeometry(40, 96), new THREE.MeshStandardMaterial({color: '#141210', roughness: 0.32, metalness: 0.3}));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; g.add(floor);
  const key = new THREE.SpotLight('#ffc27a', 260, 40, 0.42, 0.65, 1.6); key.position.set(-5, 11, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.04; g.add(key, key.target);
  const rim = new THREE.SpotLight('#9fc4ff', 140, 40, 0.5, 0.7, 1.6); rim.position.set(5, 6, -8); g.add(rim, rim.target);
  const fill = new THREE.HemisphereLight('#3a3026', '#050403', 0.45); g.add(fill);
  void seed;
  return {g, floor, key, rim, fill};
};

// the mailbox: the square canister plus the four steps (0..1 each): card arch, bag, tape belts, hose
const makeMailbox = () => {
  const g = new THREE.Group();
  const can = makeCanister(); can.position.y = 1; g.add(can);
  // 1: the cue card bent into an arch over the vented top
  const archTex = makeCard(2.0, 2.4, 'LM CUE CARD').material as THREE.Material[];
  const arch = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 2.0, 32, 1, true, -Math.PI / 2, Math.PI), new THREE.MeshStandardMaterial({color: '#b88f5c', roughness: 0.9, side: THREE.DoubleSide, map: (archTex[2] as THREE.MeshStandardMaterial).map}));
  arch.rotation.z = Math.PI / 2; arch.scale.set(0.55, 1, 1); const archG = new THREE.Group(); archG.add(arch); g.add(archG);
  // 2: the clear bag pulled down over canister and arch
  const bagM = new THREE.MeshPhysicalMaterial({color: '#e8eef2', roughness: 0.1, transparent: true, opacity: 0.3, side: THREE.DoubleSide, clearcoat: 1, depthWrite: false});
  const bagGeo = new THREE.CylinderGeometry(1.62, 1.5, 3.4, 4, 24, true, Math.PI / 4); bagGeo.translate(0, -1.7, 0);
  const bp = bagGeo.attributes.position as THREE.BufferAttribute; const r = rng(4);
  for (let i = 0; i < bp.count; i++) { const y = bp.getY(i); const k = 1 + 0.04 * Math.sin(y * 9 + r() * 0.5) + 0.03 * Math.sin(Math.atan2(bp.getZ(i), bp.getX(i)) * 9 + y * 3); bp.setX(i, bp.getX(i) * k); bp.setZ(i, bp.getZ(i) * k); }
  bagGeo.computeVertexNormals();
  const bag = new THREE.Mesh(bagGeo, bagM); bag.renderOrder = 6;
  const bagTop = new THREE.Mesh(new THREE.SphereGeometry(1.5, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), bagM); bagTop.scale.set(1.08, 0.35, 1.08); bagTop.rotation.y = Math.PI / 4; bagTop.renderOrder = 6;
  const bagG = new THREE.Group(); bagG.position.y = 3.25; bagG.add(bag, bagTop); g.add(bagG);
  // 3: gray tape belts around the bag
  const tapeM = new THREE.MeshStandardMaterial({color: '#c4c9cd', roughness: 0.38, metalness: 0.7});
  const belts = [0.55, 1.55].map((y) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 0.34, 4, 1, true, Math.PI / 4), tapeM); b.material = tapeM.clone(); (b.material as THREE.MeshStandardMaterial).side = THREE.DoubleSide; b.position.y = y; g.add(b); return b; });
  // 4: the suit hose pushed through a slit near the top
  const hose = makeHose([V(9, 4.6, 1.5), V(6, 4.2, 1.2), V(3.4, 3.2, 0.6), V(1.9, 2.5, 0.2), V(1.15, 2.4, 0)], 0.24);
  (hose.mesh.material as THREE.MeshStandardMaterial).color.set('#8796a5');
  const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.4, 20), new THREE.MeshStandardMaterial({color: '#c8382a', roughness: 0.4, metalness: 0.4}));
  cuff.position.set(1.4, 2.42, 0.05); cuff.rotation.z = Math.PI / 2 - 0.25;
  g.add(hose.mesh, cuff);
  shadowed(can); shadowed(archG); belts.forEach((b) => (b.castShadow = true));
  const idx = hose.mesh.geometry.index!.count;
  const set = (s: number[], gold = 0) => {
    const [a, b2, c, d] = s;
    archG.visible = a > 0; archG.position.y = 2.05 + 3 * (1 - a) ** 2; archG.rotation.y = 0.6 * (1 - a);
    bagG.visible = b2 > 0.001; bagG.scale.set(1, Math.max(0.001, b2), 1); bagM.opacity = 0.3 * Math.min(1, b2 * 3);
    belts.forEach((bt, i) => { const k = ramp(c, i * 0.35, i * 0.35 + 0.65); bt.visible = k > 0.001; bt.scale.set(1, k, 1); bt.rotation.y = (1 - k) * 2.5; });
    hose.mesh.visible = cuff.visible = d > 0.001; hose.mesh.geometry.setDrawRange(Math.floor(idx * (1 - (1 - d) * 1.0) / 6) * 0, Math.floor(idx * d / 3) * 3); cuff.visible = d > 0.97;
    [tapeM, ...belts.map((b) => b.material as THREE.MeshStandardMaterial)].forEach((m) => { m.emissive.set('#ffb347'); m.emissiveIntensity = gold * 0.06; });
  };
  return {g, set, can};
};

// LM cabin: a cramped grey room, two triangular windows, instrument panels lit amber and green
const makeCabin = () => {
  const g = new THREE.Group();
  const pan = (() => {
    const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d')!; const r = rng(66);
    x.fillStyle = '#4a4d50'; x.fillRect(0, 0, 512, 256);
    for (let i = 0; i < 18; i++) { x.fillStyle = `rgba(30,32,34,${0.5 + r() * 0.4})`; x.fillRect(r() * 470, r() * 220, 30 + r() * 80, 20 + r() * 50); }
    for (let i = 0; i < 60; i++) { x.fillStyle = '#c9ccd0'; const px = r() * 500, py = r() * 245; x.fillRect(px, py, 4, 9); }
    for (let i = 0; i < 26; i++) { x.fillStyle = '#16181a'; x.beginPath(); x.arc(r() * 500, r() * 245, 7 + r() * 9, 0, 7); x.fill(); x.strokeStyle = '#9aa0a5'; x.stroke(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  })();
  const wallM = new THREE.MeshStandardMaterial({map: pan, roughness: 0.6, metalness: 0.35});
  const bare = new THREE.MeshStandardMaterial({color: '#3e4144', roughness: 0.7, metalness: 0.3});
  const W = 8, D = 6, H = 5;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D), bare); floor.rotation.x = -Math.PI / 2; g.add(floor);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(W, D), bare); ceil.rotation.x = Math.PI / 2; ceil.position.y = H; g.add(ceil);
  const left = new THREE.Mesh(new THREE.PlaneGeometry(D, H), wallM); left.rotation.y = Math.PI / 2; left.position.set(-W / 2, H / 2, 0); g.add(left);
  const right = new THREE.Mesh(new THREE.PlaneGeometry(D, H), wallM); right.rotation.y = -Math.PI / 2; right.position.set(W / 2, H / 2, 0); g.add(right);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(W, H), bare); back.rotation.y = Math.PI; back.position.set(0, H / 2, D / 2); g.add(back);
  // front wall with two triangular windows (holes) and a black-blue space behind them
  const fs = new THREE.Shape(); fs.moveTo(-W / 2, 0); fs.lineTo(W / 2, 0); fs.lineTo(W / 2, H); fs.lineTo(-W / 2, H); fs.lineTo(-W / 2, 0);
  const win = (sx: number) => { const p = new THREE.Path(); p.moveTo(sx * 0.6, 2.7); p.lineTo(sx * 3.2, 2.7); p.lineTo(sx * 0.9, 4.5); p.lineTo(sx * 0.6, 2.7); return p; };
  const wl = win(-1), wr = win(1); fs.holes.push(wl, wr);
  const front = new THREE.Mesh(new THREE.ShapeGeometry(fs), wallM); front.position.z = -D / 2; g.add(front);
  const spaceTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d')!; const r = rng(7); x.fillStyle = '#02040a'; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 160; i++) { x.fillStyle = `rgba(255,255,255,${0.2 + r() * 0.8})`; x.fillRect(r() * 256, r() * 256, 1.4, 1.4); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.6, H * 1.6), new THREE.MeshBasicMaterial({map: spaceTex})); sky.position.set(0, H / 2, -D / 2 - 1.5); g.add(sky);
  // a sill under each window with a soft blue spill
  const lightA = new THREE.PointLight('#8fb4ff', 9, 9, 1.6); lightA.position.set(0, 3.6, -2.2); g.add(lightA);
  // panel lamps: small emissive dots
  const lamps = new THREE.InstancedMesh(new THREE.SphereGeometry(0.045, 6, 4), new THREE.MeshBasicMaterial({color: '#ffffff'}), 60);
  const r = rng(12), m4 = new THREE.Matrix4();
  for (let i = 0; i < 60; i++) {
    const side = i % 2 ? 1 : -1; m4.makeTranslation(side * (W / 2 - 0.02), 0.8 + r() * 3.6, -2.6 + r() * 5.2); lamps.setMatrixAt(i, m4);
    lamps.setColorAt(i, new THREE.Color(r() < 0.6 ? '#ffb347' : r() < 0.5 ? '#7dff9a' : '#ff5a3c'));
  }
  g.add(lamps);
  const warm = new THREE.PointLight('#ffb070', 26, 12, 1.4); warm.position.set(-2.5, 3.8, 1.5); g.add(warm);
  const warm2 = new THREE.PointLight('#ffb070', 16, 12, 1.4); warm2.position.set(3, 2.5, 0.5); g.add(warm2);
  const amb = new THREE.HemisphereLight('#4a5a70', '#1a1510', 0.6); g.add(amb);
  // the CO2 warning lamp on the front panel (goes red as the level climbs)
  const warn = new THREE.Mesh(new THREE.CircleGeometry(0.16, 20), new THREE.MeshBasicMaterial({color: '#ff3b2a'})); warn.position.set(2.4, 1.7, -D / 2 + 0.02); g.add(warn);
  const warnGlow = glow('#ff4a30', 1.3); warnGlow.position.copy(warn.position).add(V(0, 0, 0.05)); g.add(warnGlow);
  floor.receiveShadow = true;
  return {g, warn, warnGlow};
};

const BUB = 300;
const bubbleTarget = (i: number) => V(-3.5 + (i % 15) * 0.5 + ((Math.floor(i / 15) % 2) * 0.25), 4.7 - Math.floor(i / 75) * 0.34, -2.6 + (Math.floor(i / 15) % 5) * 0.55);

const build = (A: Assets) => {
  const root = new THREE.Group();
  // ---------------- stage (l01) ----------------
  const stage = new THREE.Group(); root.add(stage);
  const st = makeStage(1); stage.add(st.g); st.key.color.set('#ffe2bf'); st.rim.intensity = 50; (st.floor.material as THREE.MeshStandardMaterial).roughness = 0.55;
  const tape = makeTape(); tape.rotation.set(0, 0.5, Math.PI / 2); tape.position.set(-0.95, 1.0, 0); stage.add(tape);
  const puff = makePuffBag(); puff.position.set(1.15, 0.62, 0.35); puff.rotation.y = -0.4; stage.add(puff);
  const tapeGlow = glow('#ffb347', 3.2); tapeGlow.position.set(-1.05, 1.0, 0.2); stage.add(tapeGlow);
  const bagGlow = glow('#ffd27a', 3.6); bagGlow.position.set(1.25, 0.7, 0.3); stage.add(bagGlow);
  // three small gold motes rise above the pair on "three astronauts"
  const motes = [0, 1, 2].map((i) => { const s = glow('#ffd27a', 0.5); s.position.set(-0.6 + i * 0.6, 2.4, 0.2); stage.add(s); return s; });
  // ---------------- space (l02-l03) ----------------
  const space = new THREE.Group(); space.position.copy(SPACE); root.add(space);
  const stars = makeStars(); space.add(stars);
  const earth = makeEarth(A.earth, 70); earth.g.position.set(-150, -260, -820); earth.g.rotation.set(0.3, 2.2, 0.1); space.add(earth.g);
  const moon = makeMoon(16); moon.position.set(150, 210, -900); space.add(moon);
  const sun = new THREE.DirectionalLight('#fff4e2', 4.2); sun.position.set(300, 140, 160); sun.target.position.set(0, 0, 0); space.add(sun, sun.target);
  (earth.air.material as THREE.ShaderMaterial).uniforms.uSun.value = V(-0.85, -0.4, -0.35).normalize();
  const spaceFill = new THREE.HemisphereLight('#3a4a66', '#0a0806', 0.35); space.add(spaceFill);
  // the stack: CSM along +x (CM apex at +x), LM docked on the apex with its legs pointing on along +x
  const stack = new THREE.Group(); space.add(stack);
  const csm = A.csm.clone(true), lm = A.lm.clone(true);
  stack.add(csm, lm);
  csm.position.x = -A.csmLen / 2 - 0.2; lm.position.x = A.lmH / 2 + 0.2;
  stack.rotation.set(0.2, -0.45, 1.05);
  const blast = glow('#fff6e8', 26); space.add(blast);
  const plume = makePlume(); space.add(plume.pts);
  const cmGlow = glow('#9fc4ff', 2.4), lmGlows = [0, 1].map(() => glow('#ffb347', 1.8)); space.add(cmGlow, ...lmGlows);
  const crewDots = [0, 1, 2].map(() => glow('#ffd27a', 1.4)); crewDots.forEach((d) => space.add(d));
  // ---------------- cabin (l04, l08a) ----------------
  const cabin = new THREE.Group(); cabin.position.copy(CABIN); root.add(cabin);
  const cab = makeCabin(); cabin.add(cab.g);
  const figs = [0, 1, 2].map((i) => { const f = makeFigure(i === 2 ? '#191b1f' : '#15171a'); f.g.position.set(-1.9 + i * 1.9, 0, -0.6 + (i === 1 ? -0.3 : 0)); f.g.scale.setScalar(1.25); cabin.add(f.g); return f; });
  const bub = makeBubbles(BUB); cabin.add(bub.mesh);
  const box2 = makeMailbox(); box2.g.scale.setScalar(0.7); box2.g.position.set(-3.55, 1.3, 0.6); box2.g.rotation.y = Math.PI / 2 + 0.35; cabin.add(box2.g); box2.set([1, 1, 1, 1], 0.6);
  const boxGlow = glow('#ffb347', 2.4); boxGlow.position.set(-3.4, 2.3, 0.6); cabin.add(boxGlow);
  // ---------------- socket (l05) ----------------
  const sock = new THREE.Group(); root.add(sock);
  const st2 = makeStage(2); sock.add(st2.g);
  st2.key.position.set(6, 11, 8); st2.rim.position.set(-6, 6, -8);
  const port = makeSocket(); port.position.y = 0.5; sock.add(port);
  const base = new THREE.Mesh(new THREE.BoxGeometry(7, 0.5, 7), new THREE.MeshStandardMaterial({color: '#222427', roughness: 0.6, metalness: 0.5})); base.position.y = -0.1; base.receiveShadow = true; sock.add(base);
  const can = makeCanister(); sock.add(can);
  const clankGlow = glow('#ffd27a', 2.0); sock.add(clankGlow);
  // ---------------- table (l06) ----------------
  const table = new THREE.Group(); root.add(table);
  const st3 = makeStage(3); table.add(st3.g); st3.floor.visible = false; st3.key.position.set(0, 14, 2); st3.key.angle = 0.55; st3.key.intensity = 320;
  const top = new THREE.Mesh(new RoundedBoxGeom(14, 0.5, 9), new THREE.MeshStandardMaterial({color: '#2e3134', roughness: 0.55, metalness: 0.35})); top.position.y = -0.25; top.receiveShadow = true; table.add(top);
  const items: {o: THREE.Object3D; at: number; rest: THREE.Vector3; rot: THREE.Euler; glow: THREE.Sprite}[] = [];
  const addItem = (o: THREE.Object3D, at: number, rest: THREE.Vector3, rot: THREE.Euler, gs = 3) => { shadowed(o); table.add(o); const gl = glow('#ffb347', gs); table.add(gl); items.push({o, at, rest, rot, glow: gl}); };
  const fbG = new THREE.Group(); const pb = makePuffBag(12); pb.position.y = 0.55; fbG.add(pb);
  const tcan = makeCanister(); const tcG = new THREE.Group(); tcan.position.y = 1; tcG.add(tcan);
  addItem(tcG, T.table + 0.45, V(0, 0, 0.1), new THREE.Euler(0, 0.35, 0), 3.5);
  addItem(fbG, T.bags, V(-3.1, 0.06, -1.9), new THREE.Euler(0, 0.3, 0));
  addItem(makeCard(), T.cardboard, V(2.7, 0.04, -2.3), new THREE.Euler(0, -0.25, 0));
  const coil = makeHose(Array.from({length: 40}, (_, i) => { const a = i * 0.42; const rr = 1.5 - i * 0.012; return V(Math.cos(a) * rr, 0.2 + i * 0.004, Math.sin(a) * rr * 0.8); }), 0.2);
  const coilG = new THREE.Group(); coilG.add(coil.mesh); addItem(coilG, T.hose, V(3.0, 0.02, 1.6), new THREE.Euler(0, 0.4, 0));
  const tape2 = makeTape(); const t2G = new THREE.Group(); t2G.add(tape2); tape2.position.y = 0.39;
  addItem(t2G, T.tapeW, V(-2.9, 0, 1.7), new THREE.Euler(0, 0, 0));
  // ---------------- build (l07) ----------------
  const bld = new THREE.Group(); root.add(bld);
  const st4 = makeStage(4); bld.add(st4.g);
  const box = makeMailbox(); bld.add(box.g);
  const rings = [0, 1, 2, 3].map(() => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.035, 8, 96), new THREE.MeshBasicMaterial({color: '#ffb347', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false})); m.rotation.x = Math.PI / 2; bld.add(m); return m; });
  // ---------------- home (l08b) ----------------
  const home = new THREE.Group(); home.position.copy(HOME); root.add(home);
  const sky = makeSky(); home.add(sky);
  const sea = makeSea(); home.add(sea.mesh);
  const ch = makeChutes(); home.add(ch.g);
  const hsun = new THREE.DirectionalLight('#ffd6a8', 4.5); hsun.position.set(50, 70, 110); hsun.target.position.set(0, 10, 0); home.add(hsun, hsun.target);
  const hfill = new THREE.HemisphereLight('#6a7ea0', '#1b1612', 1.0); home.add(hfill);
  const B3 = (a: number[], b: number[]) => new THREE.Box3(V(a[0], a[1], a[2]), V(b[0], b[1], b[2]));
  const dusts = [stage, sock, table, bld].map((grp, i) => { const d = makeDust(420, 0.055, '#ffcf8a', B3([-5, 0, -4], [5, 7, 4]), 300 + i, 0.75); grp.add(d.pts); return d; });
  const float = makeDust(260, 0.05, '#e8eef2', B3([-3.8, 0.4, -2.8], [3.8, 4.8, 2.8]), 404, 0.6); cabin.add(float.pts);
  return {dusts, float, root, stage, tape, puff, tapeGlow, bagGlow, motes, space, stack, csm, lm, blast, plume, earth, cmGlow, lmGlows, crewDots, cabin, cab, figs, bub, box2, boxGlow,
    sock, port, can, clankGlow, table, items, bld, box, rings, home, sky, sea, ch};
};
// rounded box for the table top
import {RoundedBoxGeometry as RoundedBoxGeom} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
export const Scene: React.FC<{t: number; A: Assets}> = ({t, A}) => {
  const {camera, scene, gl} = useThree();
  const w = useMemo(() => build(A), [A]);
  const shot = shotOf(t);
  const p = camAt(t);
  // shake on the blast
  const sh = t > T.blew ? Math.max(0, 1 - (t - T.blew) / 0.5) : 0;
  if (sh > 0) p.pos.add(V(Math.sin(t * 83) * 0.6 * sh, Math.sin(t * 67) * 0.45 * sh, 0));
  setCam(camera as THREE.PerspectiveCamera, p);
  w.stage.visible = shot === 'stage'; w.space.visible = shot === 'space'; w.cabin.visible = shot === 'cabin' || shot === 'drain';
  w.sock.visible = shot === 'socket'; w.table.visible = shot === 'table'; w.bld.visible = shot === 'build'; w.home.visible = shot === 'home';
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.shadowMap.enabled = true; gl.shadowMap.type = THREE.PCFSoftShadowMap;
  gl.toneMappingExposure = shot === 'space' ? 1.0 : shot === 'home' ? 1.5 : shot === 'cabin' || shot === 'drain' ? 1.15 : 1.1;
  scene.background = new THREE.Color(shot === 'home' ? '#000' : '#020203');
  scene.fog = shot === 'stage' || shot === 'socket' || shot === 'table' || shot === 'build' ? new THREE.Fog('#020203', 12, 30) : shot === 'home' ? new THREE.Fog('#3a3434', 120, 900) : null;

  w.dusts.forEach((d) => d.update(t)); w.float.update(t, 0.05);
  if (shot === 'stage') {
    w.tape.rotation.y = 0.5 + 0.22 * t; w.puff.rotation.y = -0.4 - 0.15 * t;
    const tg = ramp(t, T.tape - 0.1, T.tape + 0.3) * (1 - 0.6 * ramp(t, T.bag, T.bag + 0.3));
    (w.tapeGlow.material as THREE.SpriteMaterial).opacity = 0.35 * tg;
    (w.bagGlow.material as THREE.SpriteMaterial).opacity = 0.35 * ramp(t, T.bag - 0.1, T.bag + 0.3);
    w.motes.forEach((m, i) => { const k = ramp(t, T.three0 + i * 0.12, T.three0 + i * 0.12 + 0.35); (m.material as THREE.SpriteMaterial).opacity = 0.9 * k; m.position.y = 2.2 + 0.4 * k; });
  }
  if (shot === 'space') {
    const k = t - T.space;
    w.stack.position.set(-0.15 * k, 0.05 * k, 0);
    // the vent on the service module: its outer side facing the camera
    const along = V(1, 0, 0).applyEuler(w.stack.rotation).normalize();
    const vent = V(-A.csmLen * 0.62, 0, A.csmR * 0.95).applyEuler(w.stack.rotation).add(w.stack.position);
    const out = V(0, 0.25, 1).applyEuler(w.stack.rotation).normalize();
    const age = t - T.blew - 0.08;
    w.plume.update(age, vent, out, along);
    const b = age < 0 ? 0 : Math.exp(-age * 5) * 1.0;
    w.blast.position.copy(vent).addScaledVector(out, 0.8); (w.blast.material as THREE.SpriteMaterial).opacity = b; w.blast.scale.setScalar(10 + 30 * Math.min(1, age * 4));
    // the crew moves: CM light goes out, three gold dots travel into the lander, its windows light amber
    const cmPos = V(-A.csmLen * 0.12, 0, 0).applyEuler(w.stack.rotation).add(w.stack.position);
    const lmPos = V(A.lmH * 0.32, 0, 0).applyEuler(w.stack.rotation).add(w.stack.position);
    w.cmGlow.position.copy(cmPos).addScaledVector(out, 1.6); (w.cmGlow.material as THREE.SpriteMaterial).opacity = 0.55 * (1 - ramp(t, T.crew, T.lander));
    w.lmGlows.forEach((g, i) => { g.position.copy(lmPos).addScaledVector(out, 2.0).add(V(0, i * 0.8 - 0.4, 0).applyEuler(w.stack.rotation)); (g.material as THREE.SpriteMaterial).opacity = 0.75 * ramp(t, T.lander - 0.1 + i * 0.1, T.lander + 0.5); });
    w.crewDots.forEach((d, i) => { const s = ramp(t, T.crew + 0.1 + i * 0.22, T.lander + 0.3 + i * 0.22); d.position.copy(cmPos).lerp(lmPos, s).addScaledVector(out, 1.8); (d.material as THREE.SpriteMaterial).opacity = s > 0 && s < 1 ? 0.95 : s >= 1 ? 0.95 * (1 - ramp(t, T.lander + 0.6 + i * 0.2, T.lander + 1.0 + i * 0.2)) : 0; });
    w.earth.earth.rotation.y = 0.02 * k;
  }
  if (shot === 'cabin' || shot === 'drain') {
    // the third figure squeezes in from the right on "three people"
    const sq = ramp(t, T.threeP - 0.2, T.threeP + 0.5);
    w.figs[2].g.position.x = shot === 'cabin' ? 1.9 + 2.6 * (1 - sq) : 1.9;
    w.figs.forEach((f, i) => { f.g.position.y = 0.03 * Math.sin(t * 1.6 + i * 2); f.g.rotation.y = 0.08 * Math.sin(t * 0.7 + i); });
    const lvl = co2Level(t);
    (w.cab.warnGlow.material as THREE.SpriteMaterial).opacity = Math.max(0, (lvl - 0.45) * 2) * (0.6 + 0.4 * Math.sin(t * 9));
    w.box2.g.visible = w.boxGlow.visible = shot === 'drain';
    (w.boxGlow.material as THREE.SpriteMaterial).opacity = shot === 'drain' ? 0.35 : 0;
    const box = V(-3.3, 2.55, 0.6);
    for (let i = 0; i < BUB; i++) {
      const head = V(-1.9 + (i % 3) * 1.9, 2.6, -0.6);
      const born = T.cabin + 0.25 + ((i / BUB) ** 1.6) * (T.socket - T.cabin - 0.2);
      const tgt = bubbleTarget(i), r = 0.15 + 0.05 * Math.sin(i * 12.9);
      let pos: THREE.Vector3, s: number;
      if (shot === 'cabin') {
        const a = (t - born) / 0.9;
        if (a <= 0) { s = 0; pos = head; }
        else { const e = Math.min(1, a); const ee = 1 - (1 - e) ** 3; pos = head.clone().lerp(tgt, ee); pos.y += Math.sin(e * Math.PI) * 0.4; pos.x += 0.12 * Math.sin(t * 2 + i); s = r * Math.min(1, a * 3); }
      } else {
        const d0 = T.drain + 0.15 + (i / BUB) * (T.home - T.drain - 0.55), a = (t - d0) / 0.7;
        const wob = V(0.06 * Math.sin(t * 2 + i), 0.05 * Math.cos(t * 1.7 + i), 0);
        if (a <= 0) { pos = tgt.clone().add(wob); s = r; }
        else { const e = Math.min(1, a), ee = e * e; pos = tgt.clone().lerp(box, ee); s = r * (1 - ee); }
      }
      q.identity(); sc.setScalar(Math.max(0.0001, s)); m4.compose(pos, q, sc); w.bub.mesh.setMatrixAt(i, m4);
    }
    w.bub.mesh.instanceMatrix.needsUpdate = true;
  }
  if (shot === 'socket') {
    // descend, clank on the rim, lift and turn 45 degrees, clank again
    const restY = 0.5 + 0.13 + 1.0;
    const d1 = ramp(t, T.socket + 0.05, T.square - 0.05);
    const lift = ramp(t, T.square + 0.25, T.square + 0.75) * (1 - ramp(t, T.roundW - 0.45, T.roundW - 0.05));
    const turn = ramp(t, T.square + 0.4, T.roundW - 0.2);
    const bounce = (at: number) => { const a = t - at; return a > 0 && a < 0.4 ? Math.abs(Math.sin(a * 22)) * 0.18 * (1 - a / 0.4) : 0; };
    w.can.position.set(0, restY + 6 * (1 - d1) + 1.6 * lift + bounce(T.square - 0.05) + bounce(T.roundW - 0.05), 0);
    w.can.rotation.set(0.04 * (1 - d1), Math.PI / 4 * turn + 0.2 * (1 - d1), 0);
    const ck = (at: number) => { const a = t - at; return a > 0 ? Math.exp(-a * 6) : 0; };
    w.clankGlow.position.set(0.85, 0.75, 1.0); (w.clankGlow.material as THREE.SpriteMaterial).opacity = 0.7 * (ck(T.square - 0.05) + ck(T.roundW - 0.05));
  }
  if (shot === 'table') {
    w.items.forEach((it) => {
      const a = t - (it.at - 0.35);
      const fall = Math.min(1, Math.max(0, a / 0.35));
      const bounceY = a > 0.35 && a < 0.7 ? Math.abs(Math.sin((a - 0.35) * 18)) * 0.25 * (1 - (a - 0.35) / 0.35) : 0;
      it.o.visible = a > 0; it.o.traverse((c) => { if ((c as THREE.Mesh).isMesh && ((c as THREE.Mesh).material as THREE.Material).transparent) c.castShadow = false; });
      it.o.position.copy(it.rest).add(V(0, 3.2 * (1 - fall) ** 2 + bounceY, 0));
      it.o.rotation.set(it.rot.x + (1 - fall) * 0.6, it.rot.y + (1 - fall) * 1.2, it.rot.z);
      const gk = a > 0.35 ? Math.exp(-(a - 0.35) * 2.2) : 0;
      it.glow.position.copy(it.rest).add(V(0, 0.4, 0)); (it.glow.material as THREE.SpriteMaterial).opacity = 0.45 * gk;
    });
  }
  if (shot === 'build') {
    const S = STEPS();
    const step = S.map((s) => ramp(t, s - 0.05, s + 0.55));
    w.box.set(step, ramp(t, T.builtIt, T.builtIt + 0.5));
    w.rings.forEach((r, i) => {
      const a = (t - (S[i] - 0.65)) / 0.65;
      r.visible = a > 0 && a < 1.3;
      const y = 9 - 6.5 * Math.min(1, a); r.position.set(0, y, 0); r.scale.setScalar(1.2 + 1.4 * Math.max(0, a - 1) * 3 + 0.6 * Math.min(1, a));
      (r.material as THREE.MeshBasicMaterial).opacity = a < 1 ? 0.9 : Math.max(0, 0.9 - (a - 1) * 3);
    });
  }
  if (shot === 'home') {
    const k = t - T.home;
    w.sky.position.copy(camAt(t).pos).sub(HOME);
    w.sea.mesh.position.set(0, 0, 0); w.sea.u.uT.value = t; w.sea.u.uAmp.value = 0.35; w.sea.u.uCrest.value = 0;
    w.ch.g.position.set(0, 20 - 2.2 * k, 0); w.ch.g.rotation.y = 0.15 * k;
    w.ch.chutes.forEach((c, i) => { c.scale.set(1 + 0.03 * Math.sin(t * 2.2 + i * 2), 1 - 0.03 * Math.sin(t * 2.2 + i * 2), 1 + 0.03 * Math.sin(t * 2.2 + i * 2)); });
    void DUR_S;
  }
  void lin; void SOCKET_R;
  return <primitive object={w.root} />;
};
