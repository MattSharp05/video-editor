// The hook frame (style step): the home straight of a 400 m track at golden hour, seen from the
// start line at lane level. The thing to follow is the green pace light (a Wavelight-style LED
// strip along the inside kerb, as in record attempts): the lit stretch runs at marathon-record pace,
// 100 m every 17 s. Units: 1 = 1 m. The straight runs from z = 0 (start) to z = -100 (finish).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import {skyLight} from './kit/realism/sky';
import {makeSun} from './kit/realism/sun';
import {patch, air} from './kit/realism/shade';
import {grassTex, seatTex, trackTex} from './textures';

export const ACCENT = '#38ff7e'; // the pace: marathon-record pace, green for the whole film
export const LANE = 1.22, LANES = 8;
const LEN = 260; // track drawn from z = +20 to z = -240

const SKY = {elevation: 9, azimuth: 300, turbidity: 3.2, rayleigh: 1.4, ground: '#6a5040', visibility: 6000, hazeHeight: 60};

const std = (o: THREE.MeshPhysicalMaterialParameters) => patch(new THREE.MeshPhysicalMaterial(o), air());

const Sky: React.FC = () => {
  const gl = useThree((s) => s.gl), scene = useThree((s) => s.scene);
  const s = useMemo(() => {
    const s = skyLight(gl, SKY);
    scene.environment = s.envMap;
    scene.environmentIntensity = 1;
    const sun = makeSun({direction: s.sunDir, color: s.sunColor, intensity: s.sunIntensity, center: new THREE.Vector3(4, 0, -30), radius: 60});
    return {...s, sun};
  }, [gl, scene]);
  return (
    <>
      <primitive object={s.sky} />
      <primitive object={s.sun} />
      <primitive object={s.sun.target} />
    </>
  );
};

// A tiered stand: `rows` steps of 0.8 m depth x 0.42 m rise, from (x0, z0) to z1, facing -x or +x.
const stand = (seats: THREE.Texture, rows: number) => {
  const g = new THREE.BoxGeometry(1, 1, 1);
  return {g, rows, seats};
};

// Options for the film's scenes: `road` continues the straight as a marathon road to the horizon (and
// drops the far bend's stand), `lane` lights one lane white ("your lane"), `strips` paint distance
// covered in a lane ({lane, to, color}), `marks` are white lines across the track at a z.
export type Strip = {lane: number; to: number; color: string; from?: number};
export type SetOpts = {road?: boolean; lane?: {i: number; a: number}; strips?: Strip[]; marks?: number[]};
export const laneX = (i: number) => (i - 0.5) * LANE; // centre of lane i (1 = inside lane)

export const Set: React.FC<{lit: [number, number]} & SetOpts> = ({lit, road, lane, strips = [], marks = []}) => {
  const m = useMemo(() => {
    const t = trackTex();
    for (const x of [t.color, t.bump, t.rough]) x.repeat.set(LANES * LANE + 2.4, LEN);
    const track = std({map: t.color, bumpMap: t.bump, bumpScale: 1.2, roughnessMap: t.rough, roughness: 1, specularIntensity: 0.35, sheen: 0.25, sheenColor: new THREE.Color('#ffb090'), sheenRoughness: 0.8});
    const g = grassTex();
    g.color.repeat.set(12, 60);
    const grass = std({map: g.color, roughness: 0.95, specularIntensity: 0.2, sheen: 0.2, sheenColor: new THREE.Color('#a8c070'), sheenRoughness: 0.6});
    const paint = std({color: '#f2efe8', roughness: 0.6, specularIntensity: 0.4});
    const kerb = std({color: '#e9e9ec', roughness: 0.35, metalness: 0.6});
    const ledOff = new THREE.MeshStandardMaterial({color: '#1c2420', roughness: 0.3});
    const ledOn = new THREE.MeshBasicMaterial({color: new THREE.Color(ACCENT).multiplyScalar(2.2), toneMapped: false});
    const glow = new THREE.MeshBasicMaterial({map: glowTex(), color: ACCENT, transparent: true, opacity: 1, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false});
    const st = seatTex();
    st.repeat.set(16, 1);
    const seats = std({map: st, roughness: 0.7, specularIntensity: 0.3});
    const concrete = std({color: '#6e6b66', roughness: 0.9});
    const roof = std({color: '#2a2c31', roughness: 0.7, metalness: 0.2});
    const lamp = new THREE.MeshBasicMaterial({color: new THREE.Color('#fff3dc').multiplyScalar(3), toneMapped: false, fog: false});
    const led = new THREE.BoxGeometry(0.008, 0.012, 0.022);
    return {track, grass, paint, kerb, ledOff, ledOn, glow, seats, concrete, roof, lamp, led, stand: stand(st, 22)};
  }, []);

  // LED strip on the track side of the kerb, one pixel every 5 cm along the first 140 m.
  const leds = useMemo(() => {
    const on: number[] = [], off: number[] = [];
    for (let z = 20; z > -240; z -= 0.05) (z <= lit[0] && z >= lit[1] ? on : off).push(z);
    const inst = (zs: number[], mat: THREE.Material) => {
      const im = new THREE.InstancedMesh(m.led, mat, zs.length);
      const o = new THREE.Object3D();
      zs.forEach((z, i) => { o.position.set(0.002, 0.03, z); o.updateMatrix(); im.setMatrixAt(i, o.matrix); });
      return im;
    };
    return {on: inst(on, m.ledOn), off: inst(off, m.ledOff)};
  }, [lit, m]);

  const W = LANES * LANE;
  const mid = (lit[0] + lit[1]) / 2, span = lit[0] - lit[1];
  return (
    <>
      <Sky />
      {/* track surface (with 1.2 m aprons), infield grass, outer apron */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[W / 2, 0, 20 - LEN / 2]} receiveShadow material={m.track}>
        <planeGeometry args={[W + 2.4, LEN]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-60.05, 0.005, 20 - LEN / 2]} receiveShadow material={m.grass}>
        <planeGeometry args={[120, LEN]} />
      </mesh>
      {/* lane lines (5 cm), start line at z = 0, finish line at z = -100 */}
      {Array.from({length: LANES + 1}, (_, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[i * LANE + 0.025, 0.002, 20 - LEN / 2]} receiveShadow material={m.paint}>
          <planeGeometry args={[0.05, LEN]} />
        </mesh>
      ))}
      {[-1.5, -100].map((z) => (
        <mesh key={z} rotation={[-Math.PI / 2, 0, 0]} position={[W / 2, 0.003, z]} receiveShadow material={m.paint}>
          <planeGeometry args={[W, 0.05]} />
        </mesh>
      ))}
      {/* inside kerb: 5 cm aluminium, with the LED strip on its track face */}
      <mesh position={[-0.025, 0.025, 20 - LEN / 2]} castShadow receiveShadow material={m.kerb}>
        <boxGeometry args={[0.05, 0.05, LEN]} />
      </mesh>
      <primitive object={leds.on} />
      <primitive object={leds.off} />
      {/* light the lit stretch throws on the track */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.25, 0.006, mid]} material={m.glow}>
        <planeGeometry args={[0.5, span]} />
      </mesh>

      {/* floodlight masts: 45 m poles with a bank of lamps, lit warm against the dusk */}
      {[[W + 30, -150], [-60, -150], [W + 30, 30], [-60, 30]].map(([x, z]) => (
        <group key={`${x},${z}`} position={[x, 0, z]}>
          <mesh position={[0, 22.5, 0]} material={m.roof} castShadow><cylinderGeometry args={[0.35, 0.6, 45, 10]} /></mesh>
          <mesh position={[0, 46, 0]} rotation={[0, Math.atan2(W / 2 - x, -50 - z), 0]} material={m.roof}><boxGeometry args={[7, 3.6, 0.6]} /></mesh>
          {Array.from({length: 12}, (_, i) => (
            <mesh key={i} position={[(i % 6 - 2.5) * 1.1 * Math.cos(Math.atan2(W / 2 - x, -50 - z)), 45.2 + Math.floor(i / 6) * 1.6, -(i % 6 - 2.5) * 1.1 * Math.sin(Math.atan2(W / 2 - x, -50 - z))]} material={m.lamp}>
              <sphereGeometry args={[0.45, 10, 8]} />
            </mesh>
          ))}
        </group>
      ))}
      {/* main stand along the outside of the straight, and the far bend's stand */}
      <Stand x0={W + 4} z0={10} z1={-150} rows={24} dir={1} m={m} />
      <Stand x0={-78} z0={10} z1={-150} rows={24} dir={-1} m={m} />
      {!road && (
        <group position={[0, 0, -175]} rotation={[0, Math.PI / 2, 0]}>
          <Stand x0={0} z0={-60} z1={90} rows={24} dir={1} m={m} />
        </group>
      )}
      {road && <Road m={m} />}
      {lane && lane.a > 0 && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[laneX(lane.i), 0.007, -50]}>
          <planeGeometry args={[LANE - 0.08, 100]} />
          <meshBasicMaterial color={new THREE.Color('#ffffff').multiplyScalar(0.55 * lane.a)} transparent opacity={0.55} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
        </mesh>
      )}
      {strips.map((st, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[laneX(st.lane), 0.008, -((st.from ?? 0) + st.to) / 2]}>
          <planeGeometry args={[LANE - 0.16, Math.max(0.01, st.to - (st.from ?? 0))]} />
          <meshBasicMaterial color={new THREE.Color(st.color).multiplyScalar(1.6)} transparent opacity={0.8} depthWrite={false} toneMapped={false} />
        </mesh>
      ))}
      {marks.map((z) => (
        <mesh key={z} rotation={[-Math.PI / 2, 0, 0]} position={[W / 2, 0.009, z]}>
          <planeGeometry args={[W, 0.12]} />
          <meshBasicMaterial color={new THREE.Color('#ffffff').multiplyScalar(1.4)} toneMapped={false} />
        </mesh>
      ))}
    </>
  );
};

// The marathon road: asphalt from the end of the straight to the horizon, a green pace line along
// it, open fields either side, a finish gantry at ROAD_FINISH.
export const ROAD_FINISH = -900;
const Road: React.FC<{m: any}> = ({m}) => {
  const mats = useMemo(() => {
    const asphalt = std({color: '#3a3936', roughness: 0.85, specularIntensity: 0.3});
    const field = std({color: '#2f4a24', roughness: 0.95, specularIntensity: 0.2});
    const line = new THREE.MeshBasicMaterial({color: new THREE.Color(ACCENT).multiplyScalar(1.6), toneMapped: false});
    return {asphalt, field, line};
  }, []);
  const W = LANES * LANE, c = W / 2;
  return (
    <>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[c, -0.02, -9000]} material={mats.field}><planeGeometry args={[24000, 18000]} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[c, -0.004, -2620]} material={mats.asphalt} receiveShadow><planeGeometry args={[12, 4800]} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.3, -0.002, -2620]} material={mats.line}><planeGeometry args={[0.18, 4800]} /></mesh>
      {/* finish gantry: two posts and a beam with a clock panel facing the runners (+z) */}
      <group position={[c, 0, ROAD_FINISH]}>
        {[-6.4, 6.4].map((x) => <mesh key={x} position={[x, 3.2, 0]} material={m.roof} castShadow><boxGeometry args={[0.5, 6.4, 0.5]} /></mesh>)}
        <mesh position={[0, 6.1, 0]} material={m.roof} castShadow><boxGeometry args={[13.3, 1.6, 0.6]} /></mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 0]}><planeGeometry args={[12, 0.4]} /><meshBasicMaterial color={new THREE.Color('#ffffff').multiplyScalar(1.2)} toneMapped={false} /></mesh>
      </group>
    </>
  );
};

type M = ReturnType<typeof useMemo> extends infer _ ? any : never;

// Tiered seating: each row a step 0.8 m deep and 0.42 m high, seat texture on the risers and treads.
const Stand: React.FC<{x0: number; z0: number; z1: number; rows: number; dir: 1 | -1; m: M}> = ({x0, z0, z1, rows, dir, m}) => {
  const L = z0 - z1, zc = (z0 + z1) / 2;
  return (
    <group>
      <mesh position={[x0 + dir * (rows * 0.8) / 2, 0.6, zc]} castShadow receiveShadow material={m.concrete}>
        <boxGeometry args={[rows * 0.8, 1.2, L]} />
      </mesh>
      {Array.from({length: rows}, (_, i) => (
        <mesh key={i} position={[x0 + dir * (i * 0.8 + 0.4 + 2), 1.2 + i * 0.42 + 0.21, zc]} receiveShadow castShadow material={m.seats}>
          <boxGeometry args={[0.8, 0.42, L]} />
        </mesh>
      ))}
      <mesh position={[x0 + dir * (2 + rows * 0.8 * 0.62), 1.2 + rows * 0.42 + 4.5, zc]} castShadow material={m.roof}>
        <boxGeometry args={[rows * 0.8 * 0.65, 0.35, L]} />
      </mesh>
    </group>
  );
};

// Soft falloff for the glow the LEDs throw onto the track (bright at the kerb edge).
const glowTex = () => {
  const c = document.createElement('canvas');
  c.width = 64; c.height = 256;
  const g = c.getContext('2d')!;
  const d = g.createImageData(64, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 64; x++) {
    const u = x / 63, v = Math.abs(y / 255 - 0.5) * 2;
    const a = 0.2 * Math.exp(-u * 6) * (1 - u) * Math.pow(Math.max(0, 1 - v), 0.8);
    const i = (y * 64 + x) * 4;
    d.data[i] = d.data[i + 1] = d.data[i + 2] = 255 * a; d.data[i + 3] = 255;
  }
  g.putImageData(d, 0, 0);
  const t = new THREE.CanvasTexture(c);
  return t;
};
