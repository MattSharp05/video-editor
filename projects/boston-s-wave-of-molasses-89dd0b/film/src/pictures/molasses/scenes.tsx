// The ten pictures of "Boston's wave of molasses", one per script line (script.md). Each is a d3 picture in the
// realistic-3d stage. The stage camera is fixed (STAGE_CAM; the film only pushes), so every shot frames by moving the
// world (`frame()` in shots.tsx): close-ups at s 1, street shots at s ~0.35-0.4, the wides at s ~0.05.
// In-picture cuts land on spec cues flagged `cut: true` (qa-facts lists them). Colour meanings: world.tsx header.
// The thread: the molasses, glossy and fast in daylight (1-4), still, dull and wrinkled in the cold (7-10).
import React from 'react';
import type {Picture, PictureProps} from '../index';
import {Beaker, Bench, DayLight, Elevated, Gulls, LOOKS, Lantern, MolassesWave, Person, Seam, Set, Sky, Street, SyrupPool, TANK, Thermometer,
  WaveDebris, WaveSpray, Wagon, WoodHouse, Breath, STREET, M, after, clamp01, lerp, runPhase, smooth} from './world';
import {Shot, frame, mixShot} from './shots';

const useCue = ({since, anchors, fps}: PictureProps) => (id: string) => since(anchors[id]) / fps;
const W0 = -48; // where the street wave's sheet starts (z)
const GUSH: {p: [number, number, number]; ry: number} = {p: [TANK.p[0] + 8, 0, TANK.p[2] + 8], ry: Math.PI / 4};
const FIRE_Z = -11; // the Engine 31 firehouse (Set's third house on the left)

// 1 · hook: street level under the el, the wave already surging at the lens; two people run toward us, a wagon bolts.
//     The frame travels back with the front, so the street slides past while the wave holds its place.
const Hook: React.FC<PictureProps> = ({t}) => {
  const F = W0 + 30 + 6 * t;
  const sh = frame({P: [-1.5, 4.2, F - 3], D: 18, s: 0.4, v: 0.5});
  const run = 4.6 * t;
  return (
    <group>
      <DayLight />
      <Shot {...sh}>
        <Set t={t} buckle={{z: F - 6, k: 0.45}} flatten={0.35} />
        <MolassesWave t={t} p={[0, 0, W0]} front={F - W0} height={7.5} depth={1.6} width={20} bow={3} />
        <WaveSpray t={t} p={[0, 0, W0]} front={F - W0} height={7.5} width={18} n={200} />
        <WaveDebris t={t} p={[0, 0, W0]} front={F - W0} height={7.5} width={16} />
        <Person p={[-1.6, 0.03, F + 13 + run]} ry={-Math.PI / 2} look={LOOKS.worker} pose={{run: runPhase(run), runK: 1, look: 0.6}} t={t} seed={3} />
        <Person p={[-0.2, 0.03, F + 9.5 + run * 0.92]} ry={-Math.PI / 2} look={LOOKS.woman} pose={{run: runPhase(run * 0.92) + 1, runK: 0.85}} t={t} seed={5} />
        <Wagon p={[-4.6, 0.03, F + 5 + 3.5 * t]} ry={-Math.PI / 2} t={t} dist={3.5 * t} trot={1} caught={0.15} />
      </Shot>
    </group>
  );
};

// the tank on the wharf by the el, seen from the street side; drips crawl down the seams, a teamster's wagon passes
const tankShot = (k = 0) => frame({P: [-24, 8, -40], D: 5.4 - 0.4 * k, s: 0.07, v: 0.52, yaw: -0.55, pitch: 0.12, floor: 0.02});
// 2 · the tank: medium on the tank and the el (gulls, a passing wagon, smoke); on "walls" cut close on a seam
//     weeping molasses down the brown paint, the lens creeping in.
const Tank: React.FC<PictureProps> = (pp) => {
  const {t, p} = pp; const c = useCue(pp);
  const close = c('thin') >= 0;
  if (close) {
    const k = smooth(c('thin') / 2.4);
    const sh = frame({P: [0, 0.2, 0], D: 2.6 - 0.5 * k, v: 0.56, yaw: -0.3});
    return (
      <group>
        <DayLight />
        <Sky />
        <Shot {...sh}><Seam t={t} pop={0} drip={1} /></Shot>
      </group>
    );
  }
  return (
    <group>
      <DayLight />
      <Sky />
      {/* render v2: a slow arc round the tank (parallax: the houses slide across it) and a gull flock in front of the brown
          plates; v1's push alone read as a still frame (motion 0-2 movers/s, 4-10 s) */}
      <Shot {...mixShot(tankShot(0), frame({P: [-24, 8, -40], D: 5.0, s: 0.07, v: 0.52, yaw: -0.4, pitch: 0.12, floor: 0.02}), smooth(p))}>
        <Set t={t} ooze={1} sky={false} />
        <group position={[-18, 9, -34]} scale={1.7}><Gulls t={t * 1.6} n={14} p={[0, 0, 0]} r={5} seed="tk" /></group>
        <Wagon p={[2.5, 0.03, -28 + 3.4 * t]} ry={-Math.PI / 2} t={t} dist={3.4 * t} trot={0.9} load />
        <Wagon p={[-2.5, 0.03, -14 - 3 * t]} ry={Math.PI / 2} t={t} dist={3 * t} trot={0.8} />
        {/* render v2: the wharf street is busy (v1's tank shot read nearly still: motion under the bar 4-10 s) */}
        {Array.from({length: 9}, (_, i) => {
          const back = i % 2 === 1, x = (i % 3 === 2 ? 5.6 : -5.6) + 0.3 * (i % 4), v = 1.3 + 0.25 * (i % 3);
          return <Person key={i} p={[x, 0.15, -44 + 4 * i + v * t * (back ? -1 : 1)]} ry={back ? Math.PI / 2 : -Math.PI / 2}
            look={[LOOKS.clerk, LOOKS.woman, LOOKS.boy, LOOKS.worker, LOOKS.teamster][i % 5]} pose={{run: runPhase(v * t) + i, runK: 0.35}} t={t} seed={i} />;
        })}
      </Shot>
    </group>
  );
};

// 3 · the burst: a mild noon in the street (people walking in light coats, a wagon); on "burst" cut close: the rivets
//     shear out of the seam one after another; on "open" cut to the tank: plates peel and fly, the molasses pours out.
const Burst: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  if (c('open') >= 0) {
    const k = c('open');
    const b = 0.25 + 0.75 * smooth(k / 1.4);
    return (
      <group>
        <DayLight />
        <Sky />
        <Shot {...tankShot(smooth(k / 2))}>
          <Set t={t} burst={b} sky={false} />
          <MolassesWave t={t} p={GUSH.p} ry={GUSH.ry} front={3 + 20 * smooth(k / 1.6)} height={10 * (1.1 - 0.3 * b)} depth={2.4} width={30} bow={6} seed={4} />
          <WaveSpray t={t} p={GUSH.p} ry={GUSH.ry} front={3 + 20 * smooth(k / 1.6)} height={10} width={26} n={120} seed="gb" />
        </Shot>
      </group>
    );
  }
  if (c('burst') >= 0) {
    const sh = frame({P: [0, 0.1, 0], D: 2.5, v: 0.56, yaw: -0.3});
    return (
      <group>
        <DayLight />
        <Sky />
        <Shot {...sh}><Seam t={t} pop={clamp01(c('burst') / 0.75)} drip={1} /></Shot>
      </group>
    );
  }
  const sh = frame({P: [-1, 2.2, -30], D: 11, s: 0.35, v: 0.55, yaw: 0.05});
  return (
    <group>
      <DayLight />
      <Shot {...sh}>
        <Set t={t} />
        {[0, 1, 2, 3].map((i) => <Person key={i} p={[-5.5 + 2.6 * i, 0.03, -34 + 2 * i + (i % 2 ? -1.3 : 1.3) * t]} ry={i % 2 ? Math.PI / 2 : -Math.PI / 2}
          look={[LOOKS.clerk, LOOKS.woman, LOOKS.worker, LOOKS.boy][i]} pose={{run: runPhase(1.3 * t) + i * 1.7, runK: 0.35, look: i === 2 ? 0.5 : 0}} t={t} seed={i + 10} />)}
        <Wagon p={[-2.8, 0.03, -40 + 3 * t]} ry={-Math.PI / 2} t={t} dist={3 * t} trot={0.8} />
      </Shot>
    </group>
  );
};

// 4 · the wave hits: under the el the front reaches a bent, which bends; the wooden houses fold; on "people" cut to the
//     wagon and two people as the front takes them (small, mid-distance, no faces).
const Wave: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  if (c('people') >= 0) {
    const k = c('people');
    const F = -4 + 7 * k;
    const sh = frame({P: [-1.5, 2.2, 4], D: 12, s: 0.4, v: 0.55, yaw: 0.12});
    const hit = (z: number) => clamp01((F - z + 1) / 2.5);
    return (
      <group>
        <DayLight />
        <Shot {...sh}>
          <Set t={t} buckle={{z: -22, k: 1}} flatten={1} shove={0.6} />
          <MolassesWave t={t} p={[0, 0, W0]} front={F - W0} height={5.5} depth={1.6} width={20} bow={2} seed={6} />
          <WaveSpray t={t} p={[0, 0, W0]} front={F - W0} height={5.5} width={18} n={160} />
          <WaveDebris t={t} p={[0, 0, W0]} front={F - W0} height={5.5} width={16} />
          <Wagon p={[-3.5, 0.03 + 0.8 * hit(4), 4 + 3 * hit(4)]} ry={-Math.PI / 2 + 0.8 * hit(4)} t={t} dist={2 * t} trot={1 - hit(4)} caught={hit(4)} />
          <Person p={[0.5, 0.03, 6 + 3.5 * k + 2 * hit(6)]} ry={-Math.PI / 2} look={LOOKS.teamster} pose={{run: runPhase(5 * k), runK: 1, fall: hit(6)}} t={t} seed={21} />
          <Person p={[2.2, 0.03, 7.5 + 3.2 * k + 2 * hit(7.5)]} ry={-Math.PI / 2 - 0.3} look={LOOKS.clerk} pose={{run: runPhase(4.6 * k) + 2, runK: 1, fall: hit(7.5)}} t={t} seed={22} />
        </Shot>
      </group>
    );
  }
  const F = -26 + 4.5 * t;
  const sh = frame({P: [3.7, 3.8, -22], D: 14, s: 0.42, v: 0.5, yaw: 0.18});
  return (
    <group>
      <DayLight />
      <Shot {...sh}>
        <Set t={t} buckle={{z: -22, k: smooth((F + 24) / 4)}} flatten={smooth((F + 30) / 6)} />
        <MolassesWave t={t} p={[0, 0, W0]} front={F - W0} height={6.5} depth={1.8} width={20} bow={2} seed={2} />
        <WaveSpray t={t} p={[0, 0, W0]} front={F - W0} height={6.5} width={18} n={160} />
        <WaveDebris t={t} p={[0, 0, W0]} front={F - W0} height={6.5} width={16} />
        {/* render v2: people and a horse wagon flee ahead of the front (v1: no people on "people and horses", 15.5 s) */}
        <Wagon p={[-3.2, 0.03, F + 7 + 4 * t]} ry={-Math.PI / 2} t={t} dist={4 * t} trot={1} caught={0.1} />
        {[0, 1, 2, 3].map((i) => <Person key={i} p={[-0.8 + 1.5 * i, 0.03, F + 5 + 2.2 * i + 4.4 * t]} ry={-Math.PI / 2} look={[LOOKS.worker, LOOKS.woman, LOOKS.clerk, LOOKS.boy][i]}
          pose={{run: runPhase(4.4 * t) + i * 1.3, runK: 1, look: i === 1 ? 0.6 : 0}} t={t} seed={80 + i} />)}
      </Shot>
    </group>
  );
};

// 5 · the toll: the wave has passed. A quiet street under a still sheet of molasses, the el bent, the wagon on its side,
//     no people. The lens drifts in; only slow ripples, the gulls and the smoke move. (sensitive: no sound effects)
const Toll: React.FC<PictureProps> = ({t, p}) => {
  const sh = frame({P: [-2, 1.5, -14], D: 14 - 1.2 * smooth(p), s: 0.38, v: 0.64});
  return (
    <group>
      <DayLight k={0.85} />
      <Shot {...sh}>
        <Set t={t} burst={2} buckle={{z: -22, k: 1}} flatten={1} shove={1} />
        <MolassesWave t={t} p={[0, 0, W0]} front={80} height={0.9} depth={0.8} width={22} slump={1} thick={0.3} speed={1.5} seed={3} />
        <Wagon p={[-3.2, 0.25, -8]} ry={-Math.PI / 2 + 0.9} t={0} caught={1} load={false} />
      </Shot>
    </group>
  );
};

// 6 · rescuers: sailors and firemen wade in from the edge of frame toward the Engine 31 firehouse, knocked off its
//     base; on "Why" cut low and close: a sailor's legs drag through the molasses, strands pulling up.
const Rescue: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  if (c('why') >= 0) {
    const k = c('why');
    const sh = frame({P: [0.3, 0.9, 0], D: 5.6 - 0.5 * smooth(k / 2), v: 0.6, yaw: -0.25, pitch: 0.06});
    const step = Math.sin(t * 1.4);
    return (
      <group>
        <DayLight k={0.9} />
        <Sky />
        <Shot {...sh}>
          <Street len={[-30, 20]} />
          <SyrupPool t={t} w={14} d={12} level={0.42} thick={0.45} holes={[{x: 0.1 + 0.25 * t, z: 0.1, r: 0.1, pull: 0.5 + 0.5 * Math.max(0, step), top: 0.7}, {x: -0.2 + 0.25 * t, z: -0.12, r: 0.1, pull: 0.5 * Math.max(0, -step), top: 0.7}]} />
          <Person p={[0.25 * t, 0, 0]} look={LOOKS.sailor} pose={{wade: t * 1.4, sink: 0.3, lean: 0.25}} t={t} seed={31} />
          <Person p={[-1.6 + 0.2 * t, 0, -1.4]} look={LOOKS.fireman} pose={{wade: t * 1.3 + 1, sink: 0.3, lean: 0.2, reach: 0.3}} t={t} seed={32} />
        </Shot>
      </group>
    );
  }
  const sh = frame({P: [-7, 2, FIRE_Z + 1], D: 12, s: 1, v: 0.58, yaw: -0.52});
  return (
    <group>
      <DayLight k={0.9} />
      <Shot {...sh}>
        <Set t={t} burst={2} buckle={{z: -22, k: 1}} flatten={1} shove={1} />
        <MolassesWave t={t} p={[0, 0, W0]} front={80} height={0.8} depth={0.7} width={22} slump={1} thick={0.4} speed={1.2} seed={3} />
        {[LOOKS.sailor, LOOKS.sailor, LOOKS.fireman, LOOKS.sailor].map((lk, i) => (
          <Person key={i} p={[-1.6 - 1.5 * i - 0.5 * t, 0, -6.2 + 0.5 * i]} ry={Math.PI + 0.5} look={lk} pose={{wade: t * 1.5 + i * 1.3, sink: 0.35, lean: 0.25, reach: i === 0 ? 0.6 : 0.15}} t={t} seed={40 + i} />
        ))}
      </Shot>
    </group>
  );
};

// 7 · the cold: the street toward dusk, the light draining; rescuers' breath shows; on "freezing" cut to the thermometer
//     on a doorpost, the red column sinking past the amber freezing mark; on "thicker" cut low over the surface: the
//     ripples slow and stop, it dulls and wrinkles.
const Cold: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  if (c('thicker') >= 0) {
    const k = c('thicker');
    const sh = frame({P: [-0.4, 0.4, -0.4], D: 3.6 - 0.4 * smooth(k / 1.5), v: 0.62, pitch: 0.12});
    return (
      <group>
        <DayLight k={0.55} cold={1} />
        <Sky cold={1} />
        <Shot {...sh}>
          <Street len={[-20, 10]} snow />
          <SyrupPool t={t} w={14} d={12} level={0.42} thick={0.4 + 0.6 * smooth(k / 1.2)} holes={[{x: -0.6, z: -0.8, r: 0.12}, {x: -0.35, z: -0.85, r: 0.12}]} />
          <Person p={[-0.5, 0, -0.85]} ry={0.4} look={LOOKS.teamster} pose={{sink: 0.4, struggle: 0.5 * (1 - smooth(k / 1.2)) + 0.1}} t={t} seed={51} breath={1} />
        </Shot>
      </group>
    );
  }
  if (c('freezing') >= 0) {
    const k = c('freezing');
    const sh = frame({P: [0, 1.5, 0], D: 1.35 - 0.12 * smooth(k / 2), v: 0.55});
    return (
      <group>
        <DayLight k={0.6} cold={1} />
        <Sky cold={1} />
        <Shot {...sh}>
          <Street len={[-20, 6]} snow />
          <mesh position={[0, 1.6, -0.06]} castShadow><boxGeometry args={[0.3, 3.2, 0.1]} /><meshStandardMaterial color={M.clap2} roughness={0.9} /></mesh>
          <Thermometer p={[0, 1.5, 0.02]} temp={40 - 14 * smooth(k / 1.8)} frost={0.3 + 0.5 * smooth(k / 1.8)} mark={32} />
          <SyrupPool t={t} p={[0, 0, -3]} w={14} d={8} level={0.4} thick={0.8} />
          {/* render v2: a mover in the close-up (v1 low motion 26-28 s): a rescuer's lantern crosses behind (breath clouds here
              popped in at full size this close: render.flicker 26.77 s) */}
          <Lantern p={[-1.6 + 1.1 * t, 1.0 + 0.08 * Math.sin(t * 3), -1.6]} t={t} seed={7} />
        </Shot>
      </group>
    );
  }
  const dusk = smooth(t / 1.8);
  const sh = frame({P: [0, 1.4, 0], D: 9, s: 0.6, v: 0.6, yaw: -0.2, pitch: 0.06});
  return (
    <group>
      <DayLight k={1 - 0.4 * dusk} cold={dusk} />
      <Sky cold={dusk} />
      <Shot {...sh}>
        <Street len={[-30, 20]} />
        <group position={[-8, 0, 0]}><Elevated z0={-27} z1={18} buckle={{z: -5, k: 0.8}} /></group>
        <SyrupPool t={t} w={16} d={14} level={0.45} thick={0.4 + 0.4 * dusk} />
        {[0, 1, 2].map((i) => <Person key={i} p={[-1.5 + 1.6 * i, 0, -0.5 * i]} ry={Math.PI + 0.3 * (i - 1)} look={[LOOKS.sailor, LOOKS.fireman, LOOKS.sailor][i]}
          pose={{wade: t * 1.2 + i * 2, sink: 0.35, lean: 0.2, reach: 0.4 * (i % 2)}} t={t} seed={60 + i} breath={dusk} />)}
        <Lantern p={[1.2, 1.1, 0.5]} t={t} k={dusk} />
      </Shot>
    </group>
  );
};

// 8 · Harvard: two beakers of molasses on a bench, the left warm, the right chilled and frosted; spoons lift out: the
//     warm one runs in a thin quick stream, the chilled one hangs in a thick rope (on "chilled"). The 3x card sits above.
const Lab: React.FC<PictureProps> = (pp) => {
  const {t, p} = pp; const c = useCue(pp);
  const sh = frame({P: [0, 0.62, 0], D: 2.0 - 0.15 * smooth(p), v: 0.68});
  const liftW = 0.6 + 0.4 * Math.sin(t * 1.3) ** 2, liftC = after(c('chilled'), 1.2);
  return (
    <group>
      <DayLight k={0.9} />
      <Shot {...sh}>
        <Bench />
        <Beaker p={[-0.17, 0.48, 0]} t={t} cold={0} lift={liftW} />
        <Beaker p={[0.17, 0.48, 0]} t={t} cold={1} lift={0.15 + 0.85 * liftC} />
        <Breath t={t} p={[0.2, 0.86, 0.02]} k={0.5} rate={1.6} seed={5} />
      </Shot>
    </group>
  );
};

// 9 · held fast: night by the firehouse wreck, lantern light; a man held to the waist (from behind, no face), a rescuer
//     hauling at his arms; the syrup stretches and won't let go; the lantern gutters on "hours".
const Held: React.FC<PictureProps> = (pp) => {
  const {t, p} = pp; const c = useCue(pp);
  const haul = 0.5 + 0.5 * Math.sin(t * 1.6);
  const sh = frame({P: [-0.5, 1.0, 0], D: 6.2 - 0.6 * smooth(p), v: 0.58, yaw: -0.35, pitch: 0.08});
  return (
    <group>
      <DayLight k={0.35} cold={1} />
      <Sky cold={1} />
      <Shot {...sh}>
        <Street len={[-30, 20]} snow />
        <WoodHouse p={[-STREET.halfW - STREET.walk + 6, 0, -5]} w={10} h={9} tone={M.clap2} seed="fh" sign="ENGINE 31" shove={1} flatten={0.25} />
        <SyrupPool t={t} w={16} d={14} level={0.48} thick={1} holes={[{x: 0, z: 0, r: 0.22, pull: 0.25 * haul, top: 0.9}]} />
        <Person p={[0, 0, 0]} ry={Math.PI} look={LOOKS.teamster} pose={{sink: 0.55, struggle: 0.25, reach: 0.7 * haul, lean: -0.1}} t={t} seed={71} breath={1} />
        <Person p={[-1.0, 0, 0.05]} look={LOOKS.sailor} pose={{sink: 0.3, reach: 0.85, lean: -0.25 + 0.2 * haul}} t={t} seed={72} breath={1} />
        <Lantern p={[-1.2, 0.75, 0.9]} t={t} k={1 - 0.35 * after(c('hours'), 1)} seed={2} />
      </Shot>
    </group>
  );
};

// 10 · the payoff: the whole street from high above at night: the split tank, the flooded blocks under a still, dull
//      sheet, lanterns of the rescue moving; the lens holds on the broken tank. Frost spreads on "cold".
const Payoff: React.FC<PictureProps> = (pp) => {
  const {t, p} = pp; const c = useCue(pp);
  const frost = after(c('cold'), 1.2);
  const sh = mixShot(frame({P: [-14, 4, -38], D: 8.6, s: 0.05, v: 0.5, yaw: -0.22, pitch: 0.22, floor: 0.02}),
    frame({P: [-26, 6, -46], D: 7.6, s: 0.05, v: 0.5, yaw: -0.22, pitch: 0.22, floor: 0.02}), smooth(p));
  return (
    <group>
      <DayLight k={0.4} cold={1} />
      <Sky cold={1} />
      <Shot {...sh}>
        <Set t={t} burst={2} buckle={{z: -22, k: 1}} flatten={1} shove={1} cold={1} sky={false} />
        <MolassesWave t={t} p={[0, 0, W0]} front={80} height={0.9} depth={0.8} width={22} slump={1} thick={0.7 + 0.3 * frost} speed={1} seed={3} />
        <MolassesWave t={t} p={GUSH.p} ry={GUSH.ry} front={34} height={1.4} depth={1.1} width={40} slump={1} thick={0.7 + 0.3 * frost} seed={8} />
        {Array.from({length: 10}, (_, i) => <Lantern key={i} p={[-5 + 1.2 * i + 1.6 * Math.sin(t * 0.9 + i), 1.2, -40 + 5 * i + lerp(-3, 3, 0.5 + 0.5 * Math.sin(t * 0.8 + i * 1.7))]} t={t} seed={i} />)}
      </Shot>
    </group>
  );
};

export const MOLASSES_PICTURES: Record<string, Picture> = {
  'mol-hook': {d3: Hook}, 'mol-tank': {d3: Tank}, 'mol-burst': {d3: Burst}, 'mol-wave': {d3: Wave}, 'mol-toll': {d3: Toll},
  'mol-rescue': {d3: Rescue}, 'mol-cold': {d3: Cold}, 'mol-lab': {d3: Lab}, 'mol-held': {d3: Held}, 'mol-payoff': {d3: Payoff},
};
