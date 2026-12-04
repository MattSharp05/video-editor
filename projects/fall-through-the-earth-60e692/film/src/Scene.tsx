// The world: a cut-away Earth floating in space, the cut face showing crust, mantle, outer and inner core. Tunnels
// are dark channels carved into the cut face with lit rims. Amber = you (the capsule and its speed trail); ice blue =
// gravity; gold = the clock and the answer. Units: Earth radius 10. All timing from timeline.ts.
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {
  camAt, FOV, R, L, DEEP, CHORD, FAN, Tunnel, along, tau, deepPos, drill, air, chordDraw, chordShow, fanTau, fanDraw,
  speedFrac, ramp,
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

// the cut face: concentric layers with grain and convection swirls; values stay low so only the capsule blooms
const LAYERS = [
  {r: 1.0, c: '#5b5048'},   // crust (thin)
  {r: 0.985, c: '#3a1d12'}, // upper mantle
  {r: 0.86, c: '#2c140c'},  // lower mantle
  {r: 0.55, c: '#6a2a0c'},  // outer core (liquid)
  {r: 0.19, c: '#b8661c'},  // inner core
];
const faceTex = () => canvasTex(2048, 2048, (g) => {
  const C = 1024, rnd = mkRnd(11);
  g.fillStyle = '#000'; g.fillRect(0, 0, 2048, 2048);
  LAYERS.forEach((l, i) => {
    const rr = l.r * C;
    const grd = g.createRadialGradient(C, C, (LAYERS[i + 1]?.r ?? 0) * C, C, C, rr);
    const base = new THREE.Color(l.c);
    const lo = base.clone().multiplyScalar(i === 4 ? 1.25 : 1.1), hi = base.clone().multiplyScalar(0.78);
    grd.addColorStop(0, `#${lo.getHexString()}`); grd.addColorStop(1, `#${hi.getHexString()}`);
    g.fillStyle = grd; g.beginPath(); g.arc(C, C, rr, 0, Math.PI * 2); g.fill();
  });
  // convection swirls in the mantle and the liquid core
  for (let i = 0; i < 1400; i++) {
    const rr = (0.2 + rnd() * 0.77) * C, a0 = rnd() * Math.PI * 2, len = 0.05 + rnd() * 0.25;
    const inCore = rr < 0.55 * C;
    g.strokeStyle = inCore ? `rgba(255,150,60,${0.03 + rnd() * 0.05})` : `rgba(140,70,40,${0.03 + rnd() * 0.05})`;
    g.lineWidth = 2 + rnd() * 6; g.beginPath(); g.arc(C, C, rr, a0, a0 + len); g.stroke();
  }
  for (let i = 0; i < 40000; i++) {
    const a = rnd() * Math.PI * 2, rr = Math.sqrt(rnd()) * C * 0.995, v = rnd();
    g.fillStyle = v > 0.5 ? `rgba(255,220,180,${0.03 * rnd()})` : `rgba(0,0,0,${0.12 * rnd()})`;
    g.fillRect(C + Math.cos(a) * rr, C + Math.sin(a) * rr, 2, 2);
  }
  // thin boundary lines between layers
  [0.985, 0.86, 0.55, 0.19].forEach((r) => { g.strokeStyle = 'rgba(255,190,130,0.16)'; g.lineWidth = 3; g.beginPath(); g.arc(C, C, r * C, 0, Math.PI * 2); g.stroke(); });
});
// emissive map of the face: only the cores glow, softly
const faceGlow = () => canvasTex(1024, 1024, (g) => {
  const C = 512;
  g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 1024);
  const grd = g.createRadialGradient(C, C, 0, C, C, 0.58 * C);
  grd.addColorStop(0, 'rgba(255,170,80,1)'); grd.addColorStop(0.3, 'rgba(230,110,40,0.75)'); grd.addColorStop(0.92, 'rgba(150,50,15,0.35)'); grd.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = grd; g.beginPath(); g.arc(C, C, 0.58 * C, 0, Math.PI * 2); g.fill();
});
// the planet's surface: dark oceans, muted land, city lights on the night side
const surfTex = () => canvasTex(2048, 1024, (g) => {
  const rnd = mkRnd(5);
  const oc = g.createLinearGradient(0, 0, 0, 1024); oc.addColorStop(0, '#0d1c2e'); oc.addColorStop(0.5, '#0a2238'); oc.addColorStop(1, '#0d1c2e');
  g.fillStyle = oc; g.fillRect(0, 0, 2048, 1024);
  for (let k = 0; k < 9; k++) {
    const cx = rnd() * 2048, cy = 250 + rnd() * 520, n = 260;
    for (let i = 0; i < n; i++) {
      const a = rnd() * Math.PI * 2, d = Math.pow(rnd(), 0.6) * (80 + rnd() * 160);
      const v = 0.75 + rnd() * 0.5;
      g.fillStyle = `rgba(${Math.round(58 * v)},${Math.round(64 * v)},${Math.round(40 * v)},0.5)`;
      g.beginPath(); g.ellipse(cx + Math.cos(a) * d * 1.6, cy + Math.sin(a) * d, 20 + rnd() * 40, 14 + rnd() * 30, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
  }
  g.fillStyle = 'rgba(230,235,240,0.55)'; g.fillRect(0, 0, 2048, 50); g.fillRect(0, 980, 2048, 44);
});
const cityTex = () => canvasTex(2048, 1024, (g) => {
  const rnd = mkRnd(23);
  g.fillStyle = '#000'; g.fillRect(0, 0, 2048, 1024);
  for (let i = 0; i < 1800; i++) {
    const x = rnd() * 2048, y = 200 + rnd() * 620;
    g.fillStyle = `rgba(255,${190 + Math.round(rnd() * 40)},120,${0.25 + rnd() * 0.5})`; g.fillRect(x, y, 2, 2);
  }
});

type Res = ReturnType<typeof build>;
const build = () => {
  const stars: {p: [number, number, number]; s: number; a: number; c: string}[] = [];
  const rnd = mkRnd(97);
  for (let i = 0; i < 420; i++) {
    const th = rnd() * Math.PI * 2, ph = Math.acos(2 * rnd() - 1), d = 260 + rnd() * 200;
    const p: [number, number, number] = [d * Math.sin(ph) * Math.cos(th), d * Math.cos(ph), -Math.abs(d * Math.sin(ph) * Math.sin(th)) - 40];
    stars.push({p, s: 0.6 + rnd() * 1.8, a: 0.25 + rnd() * 0.7, c: rnd() > 0.8 ? '#ffd7a8' : rnd() > 0.5 ? '#cfe2ff' : '#ffffff'});
  }
  const dust: {p: [number, number, number]; s: number; a: number}[] = [];
  for (let i = 0; i < 40; i++) dust.push({p: [(rnd() - 0.5) * 60, (rnd() - 0.5) * 70, -30 - rnd() * 60], s: 4 + rnd() * 10, a: 0.03 + rnd() * 0.05});
  return {face: faceTex(), faceGlow: faceGlow(), surf: surfTex(), city: cityTex(), glow: glowTex(), stars, dust};
};

// a tunnel channel carved into the cut face: a dark strip with two lit rims, drawn from a to a + (b - a) * k
const Channel: React.FC<{tn: Tunnel; k: number; o?: number; w?: number}> = ({tn, k, o = 1, w = 0.42}) => {
  if (k <= 0.001 || o <= 0.01) return null;
  const d = tn.b.clone().sub(tn.a), len = d.length() * k;
  const ang = Math.atan2(d.y, d.x);
  const mid = tn.a.clone().add(d.clone().normalize().multiplyScalar(len / 2));
  return (
    <group position={[mid.x, mid.y, 0.02]} rotation={[0, 0, ang]}>
      <mesh renderOrder={2}>
        <planeGeometry args={[len, w]} />
        <meshBasicMaterial color="#030203" transparent opacity={0.94 * o} depthWrite={false} />
      </mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[0, (s * w) / 2, 0.005]} renderOrder={3}>
          <planeGeometry args={[len, 0.05]} />
          <meshBasicMaterial color="#ffe4c2" transparent opacity={0.55 * o} depthWrite={false} toneMapped={false} />
        </mesh>
      ))}
    </group>
  );
};

// the capsule: a small glossy pod with an amber band and a glow; its trail stretches with speed
const Capsule: React.FC<{R: Res; env: THREE.Texture; p: THREE.Vector3; dir: THREE.Vector3; spd: number; trailBack: THREE.Vector3; scale?: number; o?: number; light?: boolean}> = ({R: res, env, p, dir, spd, trailBack, scale = 1, o = 1, light = true}) => {
  const ang = Math.atan2(dir.y, dir.x) - Math.PI / 2;
  const N = 18;
  return (
    <>
      <group position={p} rotation={[0, 0, ang]} scale={scale}>
        <mesh>
          <capsuleGeometry args={[0.26, 0.5, 8, 24]} />
          <meshPhysicalMaterial color="#d9d2c8" metalness={0.85} roughness={0.22} clearcoat={1} clearcoatRoughness={0.1} envMap={env} envMapIntensity={1.1} transparent={o < 1} opacity={o} />
        </mesh>
        <mesh>
          <torusGeometry args={[0.27, 0.05, 8, 32]} />
          <meshBasicMaterial color="#ffc070" toneMapped={false} transparent opacity={o} />
        </mesh>
        <sprite scale={[2.4, 2.4, 1]} renderOrder={6}>
          <spriteMaterial map={res.glow} color="#ffb347" transparent opacity={0.85 * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </sprite>
      </group>
      {light && <pointLight position={[p.x, p.y, p.z + 0.6]} intensity={30 * o} distance={9} decay={2} color="#ffa940" />}
      {spd > 0.02 && Array.from({length: N}, (_, i) => {
        const k = (i + 1) / N;
        const q = p.clone().add(trailBack.clone().multiplyScalar(k * spd * 4.2 * scale));
        return (
          <sprite key={i} position={q} scale={[0.75 * (1 - k * 0.6) * scale, 0.75 * (1 - k * 0.6) * scale, 1]} renderOrder={5}>
            <spriteMaterial map={res.glow} color="#ffb347" transparent opacity={0.55 * (1 - k) * Math.min(1, spd * 2) * o} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
          </sprite>
        );
      })}
    </>
  );
};

// a capsule riding a tunnel at trip fraction tt
const Rider: React.FC<{R: Res; env: THREE.Texture; tn: Tunnel; tt: number; scale?: number; light?: boolean}> = ({R: res, env, tn, tt, scale = 1, light}) => {
  const p = along(tn, tt).setZ(0.35);
  const dir = tn.b.clone().sub(tn.a).normalize();
  const fwd = Math.sin(Math.PI * tt) >= 0 ? dir : dir.clone().negate();
  const top = tn.b.clone().sub(tn.a).length() / (2 * R);           // chord top speed relative to the deep tunnel
  return <Capsule R={res} env={env} p={p} dir={fwd} spd={speedFrac(tt) * top} trailBack={fwd.clone().negate()} scale={scale} light={light} />;
};

// an arrow (shaft + head) from p along v, for gravity
const Arrow: React.FC<{p: THREE.Vector3; v: THREE.Vector3; color: string; o: number; w?: number}> = ({p, v, color, o, w = 0.09}) => {
  const len = v.length(); if (len < 0.05 || o <= 0.01) return null;
  const ang = Math.atan2(v.y, v.x) - Math.PI / 2, head = Math.min(0.7, len * 0.45);
  return (
    <group position={[p.x, p.y, 0.5]} rotation={[0, 0, ang]}>
      <mesh position={[0, (len - head) / 2, 0]} renderOrder={8}>
        <cylinderGeometry args={[w, w, len - head, 10]} />
        <meshBasicMaterial color={color} transparent opacity={o} toneMapped={false} depthTest={false} />
      </mesh>
      <mesh position={[0, len - head / 2, 0]} renderOrder={8}>
        <coneGeometry args={[w * 3, head, 16]} />
        <meshBasicMaterial color={color} transparent opacity={o} toneMapped={false} depthTest={false} />
      </mesh>
    </group>
  );
};

export const Scene: React.FC<{t: number; fr: number}> = ({t}) => {
  const {camera, gl, scene} = useThree();
  const res = useMemo(build, []);
  const env = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const e = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose(); return e;
  }, [gl]);
  scene.background = new THREE.Color('#040306');
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;
  const c = camAt(t);
  const cam = camera as THREE.PerspectiveCamera;
  cam.fov = FOV; cam.near = 0.1; cam.far = 3000; cam.position.copy(c.pos); cam.lookAt(c.look); cam.updateProjectionMatrix();

  const name = c.shot.name;
  const tt = tau(t);
  const dp = deepPos(t);
  const spd = t < L[3] ? 0 : speedFrac(tt);
  const downward = t < L[8] ? new THREE.Vector3(0, -1, 0) : new THREE.Vector3(0, -1, 0);
  const cd = chordDraw(t), cs = chordShow(t), ft = fanTau(t), fd = fanDraw(t);
  const fanOn = t >= L[10] - 0.1;
  // gravity arrows: pointing at the centre, strength proportional to distance from it
  const gArrow = (p: THREE.Vector3, s = 0.55) => p.clone().setZ(0).multiplyScalar(-s);
  const gOn4 = ramp(t, L[3] + 0.6, L[3] + 1.0) * (1 - ramp(t, L[4] - 0.3, L[4] - 0.1));
  const gOn6 = ramp(t, L[5] + 0.3, L[5] + 0.7) * (1 - ramp(t, L[6] - 0.5, L[6] - 0.2));
  const cmp = t >= L[9] - 0.1 && t < L[10] - 0.1 ? ramp(t, L[9] + 0.2, L[9] + 0.7) : 0;
  const airO = air(t) * (t < L[2] - 0.1 ? 1 : 0);

  return (
    <>
      <hemisphereLight args={['#3a4660', '#120a08', 0.35]} />
      <directionalLight position={[-30, 26, 40]} intensity={1.6} color="#ffe6c8" />
      <directionalLight position={[40, -10, -30]} intensity={1.1} color="#8fb4ff" />
      <pointLight position={[0, 0, 4]} intensity={7} distance={16} decay={2} color="#ff8a3a" />

      {/* stars and far dust */}
      {res.stars.map((s, i) => (
        <sprite key={i} position={s.p} scale={[s.s, s.s, 1]}>
          <spriteMaterial map={res.glow} color={s.c} transparent opacity={s.a} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </sprite>
      ))}
      {res.dust.map((d, i) => (
        <sprite key={`d${i}`} position={d.p} scale={[d.s, d.s, 1]}>
          <spriteMaterial map={res.glow} color="#7a5a8a" transparent opacity={d.a} depthWrite={false} blending={THREE.AdditiveBlending} />
        </sprite>
      ))}
      {/* the sun's glow far behind, upper left */}
      <sprite position={[-140, 120, -320]} scale={[120, 120, 1]}>
        <spriteMaterial map={res.glow} color="#ffcf90" transparent opacity={0.35} depthWrite={false} blending={THREE.AdditiveBlending} />
      </sprite>

      {/* the planet: back hemisphere (surface) and the cut face */}
      <group>
        <mesh rotation={[0, Math.PI, 0]}>
          <sphereGeometry args={[R, 128, 64, 0, Math.PI]} />
          <meshPhysicalMaterial map={res.surf} emissiveMap={res.city} emissive="#ffffff" emissiveIntensity={0.9} roughness={0.55} metalness={0} clearcoat={0.6} clearcoatRoughness={0.25} envMap={env} envMapIntensity={0.25} side={THREE.FrontSide} />
        </mesh>
        {/* atmosphere: a thin blue limb */}
        <mesh rotation={[0, Math.PI, 0]} scale={1.025}>
          <sphereGeometry args={[R, 96, 48, 0, Math.PI]} />
          <meshBasicMaterial color="#5f9bff" transparent opacity={0.08} side={THREE.BackSide} depthWrite={false} blending={THREE.AdditiveBlending} />
        </mesh>
        <mesh position={[0, 0, 0.001]}>
          <circleGeometry args={[R, 192]} />
          <meshPhysicalMaterial map={res.face} emissiveMap={res.faceGlow} emissive="#ff9a4a" emissiveIntensity={0.32} roughness={0.62} metalness={0.05} clearcoat={0.5} clearcoatRoughness={0.35} envMap={env} envMapIntensity={0.25} />
        </mesh>
        {/* a glossy rim on the cut edge */}
        <mesh position={[0, 0, 0.01]}>
          <torusGeometry args={[R, 0.06, 8, 256]} />
          <meshStandardMaterial color="#8a7e72" metalness={0.6} roughness={0.3} envMap={env} envMapIntensity={0.8} />
        </mesh>
      </group>

      {/* the deep tunnel, drilled down in the hook */}
      {!fanOn && <Channel tn={DEEP} k={drill(t)} />}
      {drill(t) > 0.001 && drill(t) < 0.999 && (
        <sprite position={along(DEEP, 0).lerp(DEEP.b, drill(t)).setZ(0.4)} scale={[3, 3, 1]} renderOrder={7}>
          <spriteMaterial map={res.glow} color="#ffe2b0" transparent opacity={0.9} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
        </sprite>
      )}
      {/* air in the tube: motes that fade out (no air to slow you down) */}
      {airO > 0.01 && Array.from({length: 46}, (_, i) => {
        const rr = mkRnd(300 + i); const y = R - rr() * 2 * R; const x = (rr() - 0.5) * 0.3;
        const drift = Math.sin(t * 1.3 + i) * 0.15;
        return (
          <sprite key={`a${i}`} position={[x, y + drift, 0.3]} scale={[0.22, 0.22, 1]} renderOrder={6}>
            <spriteMaterial map={res.glow} color="#cfe2ff" transparent opacity={airO * 0.8 * (y < R * (1 - 2 * drill(t)) ? 0 : 1)} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
          </sprite>
        );
      })}

      {/* the city-to-city tunnel and its two cities */}
      {cs > 0 && (
        <>
          <Channel tn={CHORD} k={cd} />
          {[CHORD.a, CHORD.b].map((p, i) => (
            <sprite key={`c${i}`} position={p.clone().multiplyScalar(1.004).setZ(0.4)} scale={[1.6 * ramp(t, L[7] + 0.4 + i * 0.25, L[7] + 0.8 + i * 0.25), 1.6 * ramp(t, L[7] + 0.4 + i * 0.25, L[7] + 0.8 + i * 0.25), 1]} renderOrder={7}>
              <spriteMaterial map={res.glow} color="#ffd27a" transparent opacity={0.95} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
            </sprite>
          ))}
        </>
      )}

      {/* the main capsule */}
      {!fanOn && t < L[8] && (
        <Capsule R={res} env={env} p={dp} dir={downward} spd={spd} trailBack={new THREE.Vector3(0, tt <= 1 ? 1 : -1, 0)} scale={name === 'centre' || name === 'jump' || name === 'noair' ? 0.8 : 1.15} />
      )}
      {/* the race and the comparison: one capsule in each tunnel, same clock */}
      {!fanOn && t >= L[8] && (
        <>
          <Rider R={res} env={env} tn={DEEP} tt={tt} scale={name === 'steep' ? 0.9 : 1.15} />
          <Rider R={res} env={env} tn={CHORD} tt={tt} scale={name === 'steep' ? 0.9 : 1.15} light={false} />
        </>
      )}

      {/* gravity: pulls toward the centre on the way down, against you on the way up */}
      {t < L[8] && <Arrow p={dp} v={gArrow(dp)} color="#9FD4FF" o={Math.max(gOn4, gOn6) * 0.95} />}
      {cmp > 0 && (() => {
        const pd = along(DEEP, tt), pc = along(CHORD, tt);
        const dirC = CHORD.b.clone().sub(CHORD.a).normalize();
        const gc = gArrow(pc, 0.62), gd = gArrow(pd, 0.62);
        const alongC = dirC.clone().multiplyScalar(gc.dot(dirC));
        return (
          <>
            <Arrow p={pd} v={gd} color="#9FD4FF" o={cmp} w={0.11} />
            <Arrow p={pc} v={gc} color="#9FD4FF" o={cmp * 0.35} w={0.07} />
            <Arrow p={pc} v={alongC} color="#9FD4FF" o={cmp * ramp(t, L[9] + 0.8, L[9] + 1.2)} w={0.11} />
          </>
        );
      })()}

      {/* the end: many tunnels, every capsule arrives together */}
      {fanOn && (
        <>
          <Channel tn={DEEP} k={1} />
          <Rider R={res} env={env} tn={DEEP} tt={ft} scale={1.1} />
          {FAN.map((tn, i) => (
            <React.Fragment key={i}>
              <Channel tn={tn} k={ramp(t, L[10] - 0.1 + i * 0.08, L[10] + 0.5 + i * 0.08)} />
              {fd > 0.99 && <Rider R={res} env={env} tn={tn} tt={ft} scale={1.1} light={false} />}
            </React.Fragment>
          ))}
          {ft > 0.98 && [DEEP, ...FAN].map((tn, i) => (
            <sprite key={`f${i}`} position={tn.b.clone().setZ(0.5)} scale={[3.2 * ramp(ft, 0.98, 1), 3.2 * ramp(ft, 0.98, 1), 1]} renderOrder={9}>
              <spriteMaterial map={res.glow} color="#ffd27a" transparent opacity={0.9} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
            </sprite>
          ))}
        </>
      )}

    </>
  );
};
