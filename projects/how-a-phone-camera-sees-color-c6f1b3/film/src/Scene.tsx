// The world: a camera sensor in close-up. A dark silicon die with a grid of walls; in every cell a light well whose
// floor glows with what it measured; colour filter tiles (glass) and clear microlenses on top. White = light counted,
// R/G/B = the filters, gold = guessed. Built once as instanced meshes and re-coloured every frame from timeline.ts.
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {
  camAt, FOV, L, NX, NY, cellX, cellZ, bayer, image, lum, PI_, PJ, hookColour, fillWhite, tileDrop, filtered, greenLift,
  focus, beams, pFull, spread, guessShimmer, ripple, goldSweep, PHOTONS_A, PHOTONS_B, FALL, Photon, ramp,
} from './timeline';

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const mkRnd = (seed: number) => { let s = seed; return () => ((s = (s * 16807) % 2147483647) / 2147483647); };
const glowTex = () => canvasTex(128, 128, (g) => {
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.22, 'rgba(255,255,255,0.45)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
});
// one cell of the die beyond the active grid: a dark well with a lighter wall; repeated
const dieTex = (bayerTint: boolean) => {
  const t = canvasTex(128, 128, (g) => {
    g.fillStyle = '#2a2a30'; g.fillRect(0, 0, 128, 128);
    const cols = bayerTint ? ['#5a1812', '#164a26', '#164a26', '#14265a'] : ['#08080b', '#08080b', '#08080b', '#08080b'];
    [[0, 0], [64, 0], [0, 64], [64, 64]].forEach(([x, y], k) => { g.fillStyle = cols[k]; g.fillRect(x + 5, y + 5, 54, 54); });
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter;
  return t;
};

const E = 200, HX = NX / 2, HZ = NY / 2;
const STRIPS = [[-E, -HX, -E, E], [HX, E, -E, E], [-HX, HX, -E, -HZ], [-HX, HX, HZ, E]];
const FILTER = [new THREE.Color('#e3271c'), new THREE.Color('#1fbf4c'), new THREE.Color('#1f55e6')];
const CH = [new THREE.Color('#ff3a2a'), new THREE.Color('#2bff6a'), new THREE.Color('#3d7dff')];

const build = (env: THREE.Texture) => {
  const N = NX * NY;
  const img = Array.from({length: N}, (_, k) => image(k % NX, Math.floor(k / NX)));
  // well floors: emissive squares
  const floorG = new THREE.PlaneGeometry(0.84, 0.84); floorG.rotateX(-Math.PI / 2);
  const floor = new THREE.InstancedMesh(floorG, new THREE.MeshBasicMaterial({toneMapped: false}), N);
  // walls: a slab with square holes is many meshes; instead long thin bars along x and z
  const wallMat = new THREE.MeshPhysicalMaterial({color: '#3a3a44', metalness: 0.75, roughness: 0.32, clearcoat: 0.6, clearcoatRoughness: 0.2, envMap: env, envMapIntensity: 1.0});
  const barX = new THREE.InstancedMesh(new THREE.BoxGeometry(NX + 0.16, 0.36, 0.16), wallMat, NY + 1);
  const barZ = new THREE.InstancedMesh(new THREE.BoxGeometry(0.16, 0.36, NY + 0.16), wallMat, NX + 1);
  const m = new THREE.Matrix4();
  for (let j = 0; j <= NY; j++) { m.makeTranslation(0, -0.16, j - NY / 2); barX.setMatrixAt(j, m); }
  for (let i = 0; i <= NX; i++) { m.makeTranslation(i - NX / 2, -0.16, 0); barZ.setMatrixAt(i, m); }
  // filter tiles: glossy coloured glass
  const tile = new THREE.InstancedMesh(new THREE.BoxGeometry(0.86, 0.12, 0.86),
    new THREE.MeshPhysicalMaterial({color: '#ffffff', metalness: 0.0, roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.05, envMap: env, envMapIntensity: 1.4, transparent: true, opacity: 0.78}), N);
  // microlenses: clear domes that catch the light
  const lensG = new THREE.SphereGeometry(0.44, 14, 6, 0, Math.PI * 2, 0, Math.PI / 2); lensG.scale(1, 0.55, 1);
  const lens = new THREE.InstancedMesh(lensG,
    new THREE.MeshPhysicalMaterial({color: '#fff4e0', metalness: 0, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.03, envMap: env, envMapIntensity: 1.8, transparent: true, opacity: 0.22, depthWrite: false}), N);
  const c = new THREE.Color();
  for (let k = 0; k < N; k++) {
    floor.setColorAt(k, c.setRGB(0, 0, 0)); tile.setColorAt(k, FILTER[bayer(k % NX, Math.floor(k / NX))]); lens.setColorAt(k, c.setRGB(1, 1, 1));
  }
  [floor, tile, lens, barX, barZ].forEach((x) => { x.frustumCulled = false; });
  const strip = (base: THREE.Texture, st: number[]) => { const x = base.clone(); x.repeat.set((st[1] - st[0]) / 2, (st[3] - st[2]) / 2); x.needsUpdate = true; return x; };
  const d0 = dieTex(false), d1 = dieTex(true);
  return {N, img, floor, barX, barZ, tile, lens, glow: glowTex(), dies: STRIPS.map((st) => strip(d0, st)), diesB: STRIPS.map((st) => strip(d1, st))};
};

// an environment with warm gold panels and one cool strip: glossy things catch amber highlights
const makeEnv = (gl: THREE.WebGLRenderer) => {
  const s = new THREE.Scene(); s.background = new THREE.Color('#050406');
  const panel = (w: number, h: number, col: string, p: [number, number, number], r: [number, number, number]) => {
    const mm = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: col, side: THREE.DoubleSide}));
    mm.position.set(...p); mm.rotation.set(...r); s.add(mm);
  };
  panel(6, 3, '#ffb347', [-4, 5, 3], [Math.PI / 2.4, 0, 0.3]);
  panel(3, 8, '#ffd27a', [6, 3, -2], [0, -Math.PI / 2, 0]);
  panel(8, 1, '#7fa8ff', [0, 4, -7], [0, 0, 0]);
  const pm = new THREE.PMREMGenerator(gl);
  const e = pm.fromScene(s, 0.02).texture; pm.dispose(); return e;
};

const PhotonSprite: React.FC<{p: Photon; t: number; tex: THREE.Texture; filters: boolean}> = ({p, t, tex, filters}) => {
  const k = (t - p.t0) / FALL;
  if (k < 0 || k > 1.6) return null;
  const pass = !filters || bayer(p.i, p.j) === p.col;
  const x = cellX(p.i), z = cellZ(p.j);
  let y = 9 * (1 - Math.min(1, k)), o = 1;
  if (k > 1) {
    if (pass) { y = -0.2; o = 1 - (k - 1) / 0.6; }            // sinks into the well and is counted
    else { const b = (k - 1) / 0.6; y = 0.2 + b * 1.8 - b * b * 1.6; o = 1 - b; }   // bounces off the wrong filter
  }
  const col = CH[p.col];
  const s = k > 1 && pass ? 0.9 * o + 0.4 : 0.55;
  return (
    <>
      <sprite position={[x + (k > 1 && !pass ? (k - 1) * 0.8 : 0), y, z]} scale={[s, s, 1]} renderOrder={8}>
        <spriteMaterial map={tex} color={col} transparent opacity={Math.max(0, o)} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
      </sprite>
      {k < 1 && (
        <sprite position={[x, y + 0.7, z]} scale={[0.32, 1.4, 1]} renderOrder={8}>
          <spriteMaterial map={tex} color={col} transparent opacity={0.45} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </sprite>
      )}
    </>
  );
};

export const Scene: React.FC<{t: number; fr: number}> = ({t}) => {
  const {camera, gl, scene} = useThree();
  const env = useMemo(() => makeEnv(gl), [gl]);
  const res = useMemo(() => build(env), [env]);
  scene.background = new THREE.Color('#060508');
  scene.fog = new THREE.Fog('#060508', 40, 170);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;
  const cm = camAt(t);
  const cam = camera as THREE.PerspectiveCamera;
  cam.fov = FOV; cam.near = 0.1; cam.far = 3000; cam.position.copy(cm.pos); cam.lookAt(cm.look); cam.updateProjectionMatrix();
  const name = cm.shot.name;

  // ---- per-cell state ----
  const c = new THREE.Color(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), pos = new THREE.Vector3();
  const gl6 = greenLift(t), fo = focus(t), pf = pFull(t), gs = guessShimmer(t);
  const wide = name === 'hook' || name === 'photo';
  const shimmerOn = gs > 0;
  for (let k = 0; k < res.N; k++) {
    const i = k % NX, j = Math.floor(k / NX), b = bayer(i, j);
    const im = res.img[k], y = lum(im);
    // well floor colour
    let r = 0, g = 0, bl = 0;
    const hc = hookColour(t, i, j);
    if (t < L[1] - 0.1) { r = im[0] * hc + y * (1 - hc); g = im[1] * hc + y * (1 - hc); bl = im[2] * hc + y * (1 - hc); }
    else {
      const w = 0.035 + fillWhite(t, i, j) * Math.min(1, 0.02 + 1.4 * Math.pow(y, 2.2));
      r = g = bl = w;
      const fl = filtered(t, i, j);
      if (fl > 0) {
        const v = im[b] * fl * 1.2;
        r = r * (1 - fl) + CH[b].r * v; g = g * (1 - fl) + CH[b].g * v; bl = bl * (1 - fl) + CH[b].b * v;
      }
      // the guess fills the other two: the pixel becomes its full colour
      const sp = i === PI_ && j === PJ ? pf : spread(t, i, j);
      if (sp > 0) { r = r * (1 - sp) + im[0] * sp; g = g * (1 - sp) + im[1] * sp; bl = bl * (1 - sp) + im[2] * sp; }
      if (b === 1 && gl6 > 0) { r *= 1 + 0.6 * gl6; g *= 1 + 0.6 * gl6; bl *= 1 + 0.6 * gl6; }
      if (b !== 1 && gl6 > 0) { r *= 1 - 0.5 * gl6; g *= 1 - 0.5 * gl6; bl *= 1 - 0.5 * gl6; }
      if (fo > 0 && !(i === PI_ && j === PJ)) {
        const near = Math.max(Math.abs(i - PI_), Math.abs(j - PJ)) === 1 ? 0.6 : 0.28;
        const dim = 1 - fo * (1 - near); r *= dim; g *= dim; bl *= dim;
      }
      const rp = ripple(t, j);
      if (rp > 0.001) { r += rp * 0.45; g += rp * 0.45; bl += rp * 0.45; }
      if (shimmerOn) {
        const gw = goldSweep(t, i, j) * (1 - 0.5 * ramp(t, 36.0, 36.8));
        r += gw * 0.38; g += gw * 0.27; bl += gw * 0.06;
      }
    }
    const gain = 1.0;
    res.floor.setColorAt(k, c.setRGB(r * gain, g * gain, bl * gain));
    pos.set(cellX(i), -0.3, cellZ(j)); m.makeTranslation(pos.x, pos.y, pos.z); res.floor.setMatrixAt(k, m);
    // tile: drops from above; fades to clear glass once the guess has filled the pixel
    const td = tileDrop(t, i, j);
    const lift = b === 1 ? gl6 * 0.35 : 0;
    const sp2 = i === PI_ && j === PJ ? pf : spread(t, i, j);
    const ty = 0.07 + (1 - td) * 6 + lift;
    const s = td > 0 ? 1 - 0.8 * (i === PI_ && j === PJ ? 0 : sp2) : 0;
    q.identity(); sc.set(s, s > 0 ? 1 : 0, s);
    m.compose(pos.set(cellX(i), ty, cellZ(j)), q, sc); res.tile.setMatrixAt(k, m);
    const tc = FILTER[b];
    const dimT = b !== 1 ? 1 - 0.55 * gl6 : 1 + 0.4 * gl6;
    const foT = fo > 0 && !(i === PI_ && j === PJ) ? 1 - 0.5 * fo : 1;
    res.tile.setColorAt(k, c.setRGB(tc.r * dimT * foT, tc.g * dimT * foT, tc.b * dimT * foT));
    // lens rides on the tile
    const ls = td > 0.98 ? 1 : 0;
    sc.set(ls, ls, ls); m.compose(pos.set(cellX(i), ty + 0.06, cellZ(j)), q, sc); res.lens.setMatrixAt(k, m);
  }
  res.floor.instanceMatrix.needsUpdate = true; res.floor.instanceColor!.needsUpdate = true;
  res.tile.instanceMatrix.needsUpdate = true; res.tile.instanceColor!.needsUpdate = true;
  res.lens.instanceMatrix.needsUpdate = true;
  res.barX.instanceMatrix.needsUpdate = true; res.barZ.instanceMatrix.needsUpdate = true;

  const filters = t >= L[4] - 0.1;
  const photons = t >= L[2] - 0.4 && t < L[3] - 0.1 ? PHOTONS_A : t >= L[4] - 0.4 && t < L[5] - 0.1 ? PHOTONS_B : [];
  const outerB = ramp(t, cmT(t), cmT(t) + 0.8);
  const P = new THREE.Vector3(cellX(PI_), 0.15, cellZ(PJ));
  const bm = beams(t);

  return (
    <>
      <hemisphereLight args={['#4a4660', '#0a0806', 0.4]} />
      <directionalLight position={[-20, 30, 10]} intensity={2.0} color="#ffcf8a" />
      <directionalLight position={[25, 8, -20]} intensity={1.0} color="#8fb0ff" />
      {/* the die around the active grid: more wells, running to the horizon (four strips around the hole) */}
      {STRIPS.map((st, k) => (
        <React.Fragment key={k}>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[(st[0] + st[1]) / 2, -0.02, (st[2] + st[3]) / 2]}>
            <planeGeometry args={[st[1] - st[0], st[3] - st[2]]} />
            <meshStandardMaterial map={res.dies[k]} metalness={0.5} roughness={0.45} envMap={env} envMapIntensity={0.6} />
          </mesh>
          {outerB > 0 && (
            <mesh rotation={[-Math.PI / 2, 0, 0]} position={[(st[0] + st[1]) / 2, 0.0, (st[2] + st[3]) / 2]}>
              <planeGeometry args={[st[1] - st[0], st[3] - st[2]]} />
              <meshStandardMaterial map={res.diesB[k]} metalness={0.3} roughness={0.3} envMap={env} envMapIntensity={0.8} transparent opacity={outerB * 0.9} />
            </mesh>
          )}
        </React.Fragment>
      ))}
      {/* the active grid: a dark pad under it, the walls, the wells, the tiles and lenses */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.005, 0]}>
        <planeGeometry args={[NX + 0.2, NY + 0.2]} />
        <meshBasicMaterial color="#000000" transparent opacity={0} depthWrite={false} />
      </mesh>
      <primitive object={res.floor} />
      <primitive object={res.barX} />
      <primitive object={res.barZ} />
      <primitive object={res.tile} />
      <primitive object={res.lens} />

      {photons.map((p, k) => <PhotonSprite key={k} p={p} t={t} tex={res.glow} filters={filters} />)}

      {/* the followed pixel: a light of its own colour under it */}
      {(name === 'pixel' || name === 'peek') && (
        <pointLight position={[P.x, 1.2, P.z]} intensity={6} distance={5} decay={2} color={pf > 0.5 ? '#ff6a4a' : '#ff3a2a'} />
      )}
      {/* l08: beams from the green and blue neighbours arc into the pixel */}
      {name === 'peek' && bm > 0 && bm < 1 && [[-1, 0, 1], [1, 0, 1], [0, -1, 1], [0, 1, 1], [-1, -1, 2], [1, -1, 2], [-1, 1, 2], [1, 1, 2]].map(([di, dj, ch], k) => {
        const from = new THREE.Vector3(cellX(PI_ + di), 0.2, cellZ(PJ + dj));
        return Array.from({length: 6}, (_, n) => {
          const u = Math.min(1, Math.max(0, bm * 1.4 - n * 0.06 - (ch === 2 ? 0.12 : 0)));
          if (u <= 0 || u >= 1) return null;
          const p = from.clone().lerp(P, u); p.y += Math.sin(Math.PI * u) * 0.9;
          return (
            <sprite key={`${k}-${n}`} position={p} scale={[0.5 - n * 0.05, 0.5 - n * 0.05, 1]} renderOrder={9}>
              <spriteMaterial map={res.glow} color={CH[ch]} transparent opacity={1 - n * 0.12} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
            </sprite>
          );
        });
      })}
      {name === 'peek' && pf > 0 && pf < 1 && (
        <sprite position={[P.x, 0.4, P.z]} scale={[1.4 + 0.6 * pf, 1.4 + 0.6 * pf, 1]} renderOrder={9}>
          <spriteMaterial map={res.glow} color="#ffd27a" transparent opacity={0.7 * Math.sin(Math.PI * pf)} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </sprite>
      )}
      {/* motes near the lens for depth */}
      {!wide && Array.from({length: 14}, (_, k) => {
        const rr = mkRnd(500 + k);
        const p = cm.pos.clone().lerp(cm.look, 0.25 + rr() * 0.3).add(new THREE.Vector3((rr() - 0.5) * 8, (rr() - 0.5) * 3 + 1, (rr() - 0.5) * 4));
        p.x += Math.sin(t * 0.4 + k) * 0.3; p.y += Math.cos(t * 0.3 + k) * 0.2;
        return (
          <sprite key={`m${k}`} position={p} scale={[0.6 + rr() * 0.8, 0.6 + rr() * 0.8, 1]}>
            <spriteMaterial map={res.glow} color="#ffcf90" transparent opacity={0.06 + rr() * 0.06} depthWrite={false} blending={THREE.AdditiveBlending} />
          </sprite>
        );
      })}
    </>
  );
};

// the outer die shows its own filters once the active grid has them
const cmT = (_t: number) => L[3] + 0.4;
