// The world: a payment terminal on a dark café counter at night, a contactless card above it. Amber = energy (the
// reader's field, the current in the card's coil, the awake chip); ice blue = the one-time code; coral = rejected / out
// of range. Units: centimetres. All timing from timeline.ts.
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {
  camAt, P0, RANGE, CHIP_LOCAL, cardPos, cardTilt, cardSpin, fieldOn, readerGlow, xray, current, chipOn, rangeShow,
  screenState, L, ramp, FOV, chipPos,
} from './timeline';

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const rnd = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })();

const glowTex = () => canvasTex(128, 128, (g) => {
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,0.45)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
});

const contactless = (g: CanvasRenderingContext2D, x: number, y: number, s: number, col: string, lw: number) => {
  g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round';
  for (let k = 0; k < 4; k++) { g.beginPath(); g.arc(x - s * 0.6, y, s * (0.35 + k * 0.28), -0.75, 0.75); g.stroke(); }
};

const screenTex = (state: string) => canvasTex(620, 860, (g) => {
  const bg = g.createLinearGradient(0, 0, 0, 860); bg.addColorStop(0, '#0d0c10'); bg.addColorStop(1, '#060508');
  g.fillStyle = bg; g.fillRect(0, 0, 620, 860);
  g.textAlign = 'center'; g.font = '700 54px sans-serif';
  if (state === 'idle') {
    g.fillStyle = '#e9e2d6'; g.font = '800 92px sans-serif'; g.fillText('$4.50', 310, 170);
    contactless(g, 330, 470, 150, '#FFB347', 16);
    g.fillStyle = '#b9ad9c'; g.font = '700 48px sans-serif'; g.fillText('TAP HERE', 310, 760);
  } else if (state === 'no') {
    g.strokeStyle = '#FF6A4A'; g.lineWidth = 26; g.lineCap = 'round';
    g.beginPath(); g.moveTo(200, 300); g.lineTo(420, 520); g.moveTo(420, 300); g.lineTo(200, 520); g.stroke();
    g.fillStyle = '#FF6A4A'; g.font = '800 70px sans-serif'; g.fillText('REJECTED', 310, 700);
  } else {
    g.strokeStyle = '#FFC45E'; g.lineWidth = 26; g.lineCap = 'round'; g.lineJoin = 'round';
    g.beginPath(); g.moveTo(180, 420); g.lineTo(280, 520); g.lineTo(450, 300); g.stroke();
    g.fillStyle = '#FFD27A'; g.font = '800 70px sans-serif'; g.fillText('APPROVED', 310, 700);
    g.fillStyle = '#b9ad9c'; g.font = '700 46px sans-serif'; g.fillText(state === 'ok2' ? 'NEXT PAYMENT' : '$4.50', 310, 170);
  }
});

// card face: deep navy with a soft sheen, contactless mark, embossed-look number (fake), no bank name
const cardTex = () => canvasTex(1712, 1080, (g) => {
  const bg = g.createLinearGradient(0, 0, 1712, 1080); bg.addColorStop(0, '#1b2233'); bg.addColorStop(0.55, '#10141f'); bg.addColorStop(1, '#0b0d14');
  g.fillStyle = bg; g.fillRect(0, 0, 1712, 1080);
  for (let i = 0; i < 9; i++) { g.strokeStyle = `rgba(255,200,120,${0.025 + 0.01 * i})`; g.lineWidth = 3; g.beginPath(); g.arc(1500, -200, 700 + i * 60, 0, Math.PI * 2); g.stroke(); }
  contactless(g, 760, 470, 90, 'rgba(235,225,210,0.75)', 12);
  g.fillStyle = 'rgba(225,215,200,0.8)'; g.font = '600 92px monospace'; g.textAlign = 'left';
  g.fillText('4000 1234 5678 9010', 150, 820);
  g.font = '600 52px sans-serif'; g.fillStyle = 'rgba(225,215,200,0.55)'; g.fillText('12/29', 150, 930);
});

const chipTex = () => canvasTex(240, 180, (g) => {
  const gr = g.createLinearGradient(0, 0, 240, 180); gr.addColorStop(0, '#f4d08a'); gr.addColorStop(0.5, '#c9973f'); gr.addColorStop(1, '#f0c674');
  g.fillStyle = gr; g.fillRect(0, 0, 240, 180);
  g.strokeStyle = 'rgba(70,45,10,0.75)'; g.lineWidth = 5;
  g.beginPath(); g.moveTo(0, 60); g.lineTo(85, 60); g.moveTo(0, 120); g.lineTo(85, 120); g.moveTo(155, 60); g.lineTo(240, 60); g.moveTo(155, 120); g.lineTo(240, 120);
  g.moveTo(120, 0); g.lineTo(120, 35); g.moveTo(120, 145); g.lineTo(120, 180); g.stroke();
  g.strokeRect(85, 35, 70, 110);
});

const counterTex = () => canvasTex(1024, 1024, (g) => {
  g.fillStyle = '#17120e'; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 9000; i++) { const v = 20 + rnd() * 40; g.fillStyle = `rgba(${v + 18},${v + 8},${v},${0.12 + rnd() * 0.2})`; g.fillRect(rnd() * 1024, rnd() * 1024, 1 + rnd() * 3, 1 + rnd() * 3); }
  for (let i = 0; i < 40; i++) { g.strokeStyle = `rgba(90,70,50,${0.05 + rnd() * 0.07})`; g.lineWidth = 1 + rnd() * 3; g.beginPath(); const y = rnd() * 1024; g.moveTo(0, y); g.bezierCurveTo(300, y + rnd() * 60 - 30, 700, y + rnd() * 60 - 30, 1024, y + rnd() * 40 - 20); g.stroke(); }
});

// the card's antenna: a rectangular spiral of 4 turns just inside the edge (card frame: x long, z short, y up)
const COIL = (() => {
  const pts: THREE.Vector3[] = []; const turns = 4, d0 = 0.32, step = 0.13, per = 4;
  for (let k = 0; k < turns * per; k++) {
    const d = d0 + step * (k / per), hx = 4.28 - d, hz = 2.7 - d, c = k % per;
    const corner = [[hx, hz], [-hx, hz], [-hx, -hz], [hx, -hz]][c];
    pts.push(new THREE.Vector3(corner[0], 0, corner[1]));
  }
  // dense straight runs with small rounded corners
  const dense: THREE.Vector3[] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    for (let s = 0; s < 12; s++) dense.push(a.clone().lerp(b, 0.04 + 0.92 * (s / 11)));
  }
  return new THREE.CatmullRomCurve3(dense, false, 'centripetal');
})();

// dipole field lines from just under the glass: r = Lk sin^2(theta), cut where they meet the counter
const DIP = P0.clone().add(new THREE.Vector3(0, -0.7, 0));
const FIELD = (() => {
  const lines: {curve: THREE.CatmullRomCurve3; L: number}[] = [];
  for (const Lk of [3.4, 5.6, 8.5, 12.5]) for (let j = 0; j < 8; j++) {
    const phi = (j / 8) * Math.PI * 2 + (Lk * 0.37);
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 80; i++) {
      const th = 0.06 * Math.PI + (i / 80) * 0.88 * Math.PI, r = Lk * Math.sin(th) ** 2;
      const p = DIP.clone().add(new THREE.Vector3(r * Math.sin(th) * Math.cos(phi), r * Math.cos(th), r * Math.sin(th) * Math.sin(phi)));
      if (p.y < 0.08) break;
      pts.push(p);
    }
    if (pts.length > 4) lines.push({curve: new THREE.CatmullRomCurve3(pts), L: Lk});
  }
  return lines;
})();
const fieldFade = (y: number) => 1 / (1 + Math.pow(Math.max(0, y - P0.y) / 4.2, 3));

const tubeWithFade = (curve: THREE.Curve<THREE.Vector3>, r: number, seg: number) => {
  const geo = new THREE.TubeGeometry(curve, seg, r, 6, false);
  const pos = geo.attributes.position, col = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) { const f = fieldFade(pos.getY(i)); col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = f; }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return geo;
};

const N_COIL_DOTS = 70, N_FIELD_DOTS = 6;

export const Scene: React.FC<{t: number; fr: number}> = ({t}) => {
  const {scene, camera, gl} = useThree();
  const R = useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    const glow = glowTex();
    const screens = Object.fromEntries(['idle', 'ok', 'no', 'ok2'].map((s) => [s, screenTex(s)]));
    const ctex = counterTex(); ctex.wrapS = ctex.wrapT = THREE.RepeatWrapping; ctex.repeat.set(6, 6);
    const bokeh = Array.from({length: 46}, () => ({
      p: new THREE.Vector3((rnd() - 0.5) * 260, 6 + rnd() * 90, -90 - rnd() * 120),
      s: 6 + rnd() * 16, c: new THREE.Color().setHSL(0.06 + rnd() * 0.08, 0.7, 0.55), a: 0.08 + rnd() * 0.16,
    }));
    return {
      env, glow, screens, ctex, bokeh,
      card: cardTex(), chip: chipTex(),
      bodyGeo: new RoundedBoxGeometry(7.8, 2.1, 16.4, 4, 0.7),
      cardGeo: new RoundedBoxGeometry(8.56, 0.08, 5.4, 2, 0.04),
      coilGeo: new THREE.TubeGeometry(COIL, 900, 0.035, 6, false),
      fieldGeo: FIELD.map((f) => tubeWithFade(f.curve, 0.028 + 0.004 * f.L, 120)),
      keys: Array.from({length: 12}, (_, i) => [(i % 3 - 1) * 1.9, 2.25, 4.0 + Math.floor(i / 3) * 1.05]),
    };
  }, [gl]);

  // scene-wide state, every frame (three.md)
  scene.background = new THREE.Color('#050407');
  scene.fog = new THREE.Fog('#050407', 60, 260);
  gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.05;
  const c = camAt(t);
  const cam = camera as THREE.PerspectiveCamera;
  cam.fov = FOV; cam.near = 0.1; cam.far = 2000; cam.position.copy(c.pos); cam.lookAt(c.look); cam.updateProjectionMatrix();

  const fo = fieldOn(t), rg = readerGlow(t), xr = xray(t), cur = current(t), ch = chipOn(t), rs = rangeShow(t);
  const cp = cardPos(t), tilt = cardTilt(t), spin = cardSpin(t);
  const flip = Math.sin(t * Math.PI * 2 * 0.9);                 // the field flips back and forth (slowed way down)
  const st = screenState(t);
  const outOfRange = ramp(t, L[6] + 0.2, L[6] + 0.6) * (1 - ch) * (t < L[8] ? 1 : 0);

  return (
    <>
      <hemisphereLight args={['#4a4458', '#120d0a', 0.5]} />
      <directionalLight position={[-20, 40, 18]} intensity={1.4} color="#ffe2c0" />
      <directionalLight position={[25, 12, -30]} intensity={0.9} color="#9fb6ff" />
      <pointLight position={[P0.x, P0.y + 0.8, P0.z]} intensity={(rg * 0.6 + fo * 0.5) * 40} distance={30} decay={2} color="#ffa940" />
      <pointLight position={chipPos(t).add(new THREE.Vector3(0, 0.6, 0))} intensity={ch * 14} distance={12} decay={2} color="#ffd27a" />

      {/* the counter, continuing to the edges */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -40]}>
        <planeGeometry args={[600, 600]} />
        <meshStandardMaterial map={R.ctex} roughness={0.62} metalness={0.05} color="#8a7866" />
      </mesh>
      {/* café lights far behind, out of focus */}
      {R.bokeh.map((b, i) => (
        <sprite key={i} position={b.p} scale={[b.s, b.s, 1]}>
          <spriteMaterial map={R.glow} color={b.c} transparent opacity={b.a} depthWrite={false} blending={THREE.AdditiveBlending} fog={false} />
        </sprite>
      ))}

      {/* the terminal */}
      <mesh geometry={R.bodyGeo} position={[0, 1.05, 0]}>
        <meshPhysicalMaterial color="#141317" roughness={0.42} metalness={0.2} clearcoat={0.6} clearcoatRoughness={0.25} envMap={R.env} envMapIntensity={0.5} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 2.13, -1.5]}>
        <planeGeometry args={[6.4, 8.9]} />
        <meshStandardMaterial map={R.screens[st]} emissiveMap={R.screens[st]} emissive="#ffffff" emissiveIntensity={0.85} roughness={0.15} metalness={0} envMap={R.env} envMapIntensity={0.7} />
      </mesh>
      {R.keys.map((k, i) => (
        <mesh key={i} position={[k[0], 2.12, k[2] + 0.4]}>
          <boxGeometry args={[1.5, 0.22, 0.75]} />
          <meshStandardMaterial color="#26242a" roughness={0.5} metalness={0.1} envMap={R.env} envMapIntensity={0.4} />
        </mesh>
      ))}
      {/* the reader's own antenna under the glass: a ring that lights when it powers up */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[P0.x, P0.y - 0.04, P0.z]}>
        <torusGeometry args={[2.5, 0.07 + 0.04 * fo, 8, 96]} />
        <meshBasicMaterial color="#ffb347" transparent opacity={0.15 + 0.85 * Math.max(rg, fo)} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
      </mesh>
      <sprite position={[P0.x, P0.y + 0.1, P0.z]} scale={[9 * (0.6 + 0.4 * fo), 9 * (0.6 + 0.4 * fo), 1]}>
        <spriteMaterial map={R.glow} color="#ff9a30" transparent opacity={0.22 * Math.max(rg, fo)} depthWrite={false} blending={THREE.AdditiveBlending} />
      </sprite>

      {/* the field: lines that fade fast with height, dots that flow one way, then the other */}
      {FIELD.map((f, i) => (
        <mesh key={i} geometry={R.fieldGeo[i]}>
          <meshBasicMaterial vertexColors color="#ffae45" transparent opacity={fo * 0.32} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
        </mesh>
      ))}
      {fo > 0.01 && FIELD.map((f, i) => Array.from({length: N_FIELD_DOTS}, (_, k) => {
        const u = (((k / N_FIELD_DOTS) + flip * 0.09 + i * 0.013) % 1 + 1) % 1;
        const p = f.curve.getPointAt(u); const a = fieldFade(p.y);
        return (
          <sprite key={`${i}-${k}`} position={p} scale={[0.6, 0.6, 1]}>
            <spriteMaterial map={R.glow} color="#ffd27a" transparent opacity={fo * a * 0.55} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
          </sprite>
        );
      }))}

      {/* the card */}
      <group position={cp} rotation={[0, spin, 0]}>
        <group rotation={[tilt * 1.2, 0, 0]}>
          <mesh geometry={R.cardGeo} renderOrder={3}>
            <meshPhysicalMaterial color="#1a2030" roughness={0.3} metalness={0.3} clearcoat={1} clearcoatRoughness={0.12} envMap={R.env} envMapIntensity={0.9}
              transparent opacity={1 - 0.8 * xr} depthWrite={xr < 0.02} />
          </mesh>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.042, 0]} renderOrder={4}>
            <planeGeometry args={[8.5, 5.34]} />
            <meshStandardMaterial map={R.card} roughness={0.25} metalness={0.2} transparent opacity={1 - 0.82 * xr} depthWrite={false} envMap={R.env} envMapIntensity={0.6} />
          </mesh>
          {/* the coil inside: copper, glowing with the current */}
          <mesh geometry={R.coilGeo} renderOrder={1}>
            <meshStandardMaterial color="#b8733a" metalness={0.8} roughness={0.35} emissive="#ff9a30" emissiveIntensity={0.15 + 1.6 * cur} envMap={R.env} envMapIntensity={0.8}
              transparent opacity={xr} />
          </mesh>
          {xr > 0.01 && cur > 0.01 && Array.from({length: N_COIL_DOTS}, (_, k) => {
            const u = (((k / N_COIL_DOTS) + flip * 0.05) % 1 + 1) % 1;
            return (
              <sprite key={k} position={COIL.getPointAt(u)} scale={[0.5, 0.5, 1]} renderOrder={5}>
                <spriteMaterial map={R.glow} color="#ffd27a" transparent opacity={cur * xr * 0.8} depthWrite={false} depthTest={false} blending={THREE.AdditiveBlending} toneMapped={false} />
              </sprite>
            );
          })}
          {/* the chip: gold contacts on top, its die lights when it wakes */}
          <mesh position={[CHIP_LOCAL.x, 0.05, CHIP_LOCAL.z]} renderOrder={6}>
            <boxGeometry args={[1.2, 0.03, 0.9]} />
            <meshStandardMaterial map={R.chip} metalness={0.9} roughness={0.25} envMap={R.env} envMapIntensity={1.2} emissive="#ffc45e" emissiveIntensity={ch * 0.45} emissiveMap={R.chip} />
          </mesh>
          <sprite position={[CHIP_LOCAL.x, 0.15, CHIP_LOCAL.z]} scale={[2.6 * ch + 0.01, 2.6 * ch + 0.01, 1]} renderOrder={7}>
            <spriteMaterial map={R.glow} color="#ffd27a" transparent opacity={ch * 0.6} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
          </sprite>
          {/* a dead chip turns coral-dim when the card leaves the field */}
          <sprite position={[CHIP_LOCAL.x, 0.15, CHIP_LOCAL.z]} scale={[2.2, 2.2, 1]} renderOrder={7}>
            <spriteMaterial map={R.glow} color="#ff6a4a" transparent opacity={outOfRange * 0.5} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} />
          </sprite>
        </group>
      </group>

      {/* the range: a ceiling of light 4 cm above the glass and a ruler */}
      {rs > 0.01 && (
        <>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[P0.x, P0.y + RANGE, P0.z]}>
            <ringGeometry args={[0.2, 7.5, 64]} />
            <meshBasicMaterial color="#ffb347" transparent opacity={rs * 0.1} side={THREE.DoubleSide} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
          </mesh>
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[P0.x, P0.y + RANGE, P0.z]}>
            <torusGeometry args={[7.5, 0.06, 6, 128]} />
            <meshBasicMaterial color="#ffc45e" transparent opacity={rs * 0.9} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
          </mesh>
          <group position={[-6.2, P0.y, 3.0]}>
            <mesh position={[0, 4.5, 0]}>
              <boxGeometry args={[0.12, 9, 0.12]} />
              <meshBasicMaterial color="#d8cfc2" transparent opacity={rs * 0.8} toneMapped={false} />
            </mesh>
            {Array.from({length: 9}, (_, k) => (
              <mesh key={k} position={[0.25, k + 0.0, 0]}>
                <boxGeometry args={[k === RANGE ? 1.1 : 0.5, 0.07, 0.07]} />
                <meshBasicMaterial color={k === RANGE ? '#ffc45e' : '#d8cfc2'} transparent opacity={rs * 0.9} toneMapped={false} />
              </mesh>
            ))}
          </group>
        </>
      )}
    </>
  );
};
