// Throwaway test scene for the world (phase 1): six framings rendered as stills through the real Stage3D (the
// realistic-3d stage, its push camera, fog and key light). Composition "WorldTest", props {shot}, t = frame / 30.
// Not part of the film: delete with Root.tsx's WorldTest entry once the pictures exist.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {STAGE_CAM} from '../../kit/move';
import {Stage3D} from '../../families/stage3d';
import {Finish} from '../../kit/finish';
import {DayLight, Elevated, LOOKS, MolassesWave, Person, Seam, Set, Sky, Street, SyrupPool, Thermometer, WaveDebris, WaveSpray, Wagon, Breath, TANK, runPhase, smooth, clamp01, type V3} from './world';
import {Shot, frame} from './shots';

// The wave's origin on the street (z where the sheet starts) and its front at time t (35 mph ~ 15.6 m/s, eased in).
const W0 = -48;
const frontAt = (t: number, t0 = 0, v = 15.6) => Math.max(2, (t - t0) * v);

const Hook: React.FC<{t: number}> = ({t}) => {
  // low in the street, the wave coming at the lens under the el; a man runs toward camera, a wagon horse bolts
  const F = W0 + 32 + frontAt(t, 0, 6);
  const sh = frame({P: [-1.5, 4.5, F - 3], D: 18, s: 0.4, v: 0.47});
  const run = 4.2 * t;
  return (
    <>
      <DayLight />
      <Shot {...sh}>
        <Set t={t} buckle={{z: F - 6, k: 0.5}} flatten={0.4} />
        <MolassesWave t={t} p={[0, 0, W0]} front={F - W0} height={7.5} depth={1.6} width={20} bow={3} />
        <WaveSpray t={t} p={[0, 0, W0]} front={F - W0} height={7.5} width={18} n={200} />
        <WaveDebris t={t} p={[0, 0, W0]} front={F - W0} height={7.5} width={16} />
        <Person p={[-1.6, 0.03, F + 14 + run]} ry={-Math.PI / 2} look={LOOKS.worker} pose={{run: runPhase(run + t * 2), runK: 1, look: 0.6}} t={t} seed={3} breath={0.6} />
        <Person p={[-0.2, 0.03, F + 10 + run * 0.9]} ry={-Math.PI / 2} look={LOOKS.woman} pose={{run: runPhase(run * 0.9 + t), runK: 0.8}} t={t} seed={5} />
        <Wagon p={[-4.6, 0.03, F + 5 + 2 * t]} ry={-Math.PI / 2} t={t} dist={2 * t} trot={1} caught={0.2} />
      </Shot>
    </>
  );
};

const Wide: React.FC<{t: number}> = ({t}) => {
  // high over the wharf: the tank split open, the wave pouring out and down the street toward the el
  const b = clamp01(0.35 + t / 3);
  const sh = frame({P: [-24, 8, -44], D: 17, s: 0.3, v: 0.42, yaw: -0.64, pitch: 0.2, floor: 0.3});
  return (
    <>
      <DayLight />
      <Sky />
      <Shot {...sh}>
        <Set t={t} burst={b} lite sky={false} rowN={6} />
        <MolassesWave t={t} p={[TANK.p[0] + 9, 0, TANK.p[2] + 9]} ry={Math.PI / 3} front={6 + 22 * b} height={9 * (1.1 - b * 0.5)} depth={2.2} width={30} bow={6} seed={4} />
        <MolassesWave t={t} p={[0, 0, W0 + 6]} front={4 + 10 * b} height={6} depth={1.4} width={18} bow={2} seed={9} />
        <WaveSpray t={t} p={[TANK.p[0] + 9, 0, TANK.p[2] + 9]} ry={Math.PI / 3} front={6 + 22 * b} height={8} width={26} n={80} />
      </Shot>
    </>
  );
};

const Rivets: React.FC<{t: number}> = ({t}) => {
  const sh = frame({P: [0, 0.2, 0], D: 2.4, v: 0.55, yaw: -0.3});
  return (
    <>
      <DayLight />
      <Shot {...sh}>
        <Sky />
        <Seam t={t} pop={clamp01(t / 3)} drip={1} />
      </Shot>
    </>
  );
};

const ElHit: React.FC<{t: number}> = ({t}) => {
  // medium under the el as the wave front reaches a bent and bends it
  const F = -22 + 3 * t;
  const sh = frame({P: [3.7, 3.8, -22], D: 14, s: 0.42, u: 0.5, v: 0.5, yaw: 0.18});
  return (
    <>
      <DayLight />
      <Shot {...sh}>
        <Set t={t} buckle={{z: -22, k: smooth(0.4 + t / 2)}} flatten={0.3} />
        <MolassesWave t={t} p={[0, 0, W0]} front={F - W0} height={6.5} depth={1.8} width={20} bow={2} seed={2} />
        <WaveSpray t={t} p={[0, 0, W0]} front={F - W0} height={6.5} width={18} n={100} />
        <WaveDebris t={t} p={[0, 0, W0]} front={F - W0} height={6.5} width={16} />
      </Shot>
    </>
  );
};

const Stuck: React.FC<{t: number}> = ({t}) => {
  // late afternoon, cold: a worker sunk to the knees, a sailor wading in, reaching; breath on the air
  const sh = frame({P: [0.6, 0.8, 0], D: 11, v: 0.6, yaw: -0.2, pitch: 0.12});
  const wade = 0.8 + 0.25 * Math.sin(t * 0.4);
  return (
    <>
      <DayLight k={0.75} cold={1} />
      <Sky cold={0.8} />
      <Shot {...sh}>
        <Street len={[-30, 20]} />
        <group position={[-8, 0, 0]}><Elevated z0={-27} z1={18} buckle={{z: -5, k: 0.6}} /></group>
        <SyrupPool t={t} w={16} d={14} level={0.45} thick={1} holes={[{x: -0.6, z: 0.1, r: 0.12}, {x: -0.6, z: -0.12, r: 0.12}, {x: wade + 0.1, z: 0.3, r: 0.1, pull: 0.4 + 0.4 * Math.sin(t * 1.2) ** 2, top: 0.7}]} />
        <Person p={[-0.6, 0, 0]} ry={0.3} look={LOOKS.teamster} pose={{sink: 0.4, struggle: 0.8, lean: 0.15}} t={t} seed={7} breath={1} />
        <Person p={[wade + 0.8, 0, 0.2]} ry={Math.PI} look={LOOKS.sailor} pose={{wade: t * 1.6, reach: 0.9, sink: 0.25, lean: 0.3}} t={t} seed={8} breath={1} />
        <Person p={[3.5, 0, -1.2]} ry={Math.PI + 0.3} look={LOOKS.sailor} pose={{wade: t * 1.5 + 1, reach: 0.3, sink: 0.25}} t={t} seed={9} breath={1} />
        <Breath t={t} p={[1.4, 1.6, 0.6]} seed={11} />
      </Shot>
    </>
  );
};

const Cold: React.FC<{t: number}> = ({t}) => {
  // the thermometer on a doorpost, the red column sinking; behind it the stiffened, wrinkled syrup
  const sh = frame({P: [0, 1.5, 0], D: 1.35, v: 0.55, u: 0.5});
  const temp = 40 - 14 * smooth(t / 4);
  return (
    <>
      <DayLight k={0.8} cold={1} />
      <Shot {...sh}>
        <Sky cold={1} />
        <Street len={[-20, 6]} />
        <mesh position={[0, 1.6, -0.06]} castShadow><boxGeometry args={[0.3, 3.2, 0.1]} /><meshStandardMaterial color="#5a4a3a" roughness={0.9} /* lint-ok: doorpost wood */ /></mesh>
        <Thermometer p={[0, 1.5, 0.02]} temp={temp} frost={0.6} mark={40} />
        <SyrupPool t={t} p={[0, 0, -3]} w={14} d={8} level={0.4} thick={1} />
      </Shot>
    </>
  );
};

const Tele: React.FC<{t: number}> = ({t}) => {
  // the wide: a telephoto from high above the far end of the street: the burst tank on the wharf (left), the wave
  // pouring out of it and down Commercial Street under the el, the harbour and the ship beyond
  const b = clamp01(0.45 + t / 4);
  const sh = frame({P: [-14, 4, -40], D: 8.5, s: 0.05, v: 0.52, yaw: -0.22, pitch: 0.22, floor: 0.02});
  const F = -30 + 4 * t;
  return (
    <>
      <DayLight />
      <Sky />
      <Shot {...sh}>
        <Set t={t} burst={b} sky={false} flatten={0.6} shove={0.5} buckle={{z: F - 4, k: 0.7}} />
        <MolassesWave t={t} p={[TANK.p[0] + 8, 0, TANK.p[2] + 8]} ry={Math.PI / 4} front={8 + 18 * b} height={8 * (1.1 - b * 0.4)} depth={2.2} width={30} bow={6} seed={4} />
        <MolassesWave t={t} p={[0, 0, W0]} front={F - W0} height={6.5} depth={1.6} width={20} bow={3} seed={9} />
        <WaveSpray t={t} p={[0, 0, W0]} front={F - W0} height={6.5} width={18} n={140} />
        <WaveSpray t={t} p={[TANK.p[0] + 8, 0, TANK.p[2] + 8]} ry={Math.PI / 4} front={8 + 18 * b} height={8} width={26} n={100} seed="wt" />
        <WaveDebris t={t} p={[0, 0, W0]} front={F - W0} height={6.5} width={16} />
      </Shot>
    </>
  );
};

const SHOTS: Record<string, React.FC<{t: number}>> = {tele: Tele, hook: Hook, wide: Wide, rivets: Rivets, el: ElHit, stuck: Stuck, cold: Cold};
export const WorldTest: React.FC<{shot: string}> = ({shot}) => {
  const f = useCurrentFrame(), t = f / 30;
  const S = SHOTS[shot] ?? Hook;
  return (
    <AbsoluteFill>
      <Finish fr={f} bloom={0}><Stage3D cam={STAGE_CAM} move="push" p={clamp01(f / 120)} t={t}><S t={t} /></Stage3D></Finish>
    </AbsoluteFill>
  );
};
export type {V3};
