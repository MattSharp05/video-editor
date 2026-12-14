// The pictures of "Why your ears pop on planes", one per beat. Two sets from world.tsx: the SKY (an airliner
// climbing above a dusk cloud sea) and the EAR (a section through the side of the head). Each picture runs from its
// own scene clock and its spec cues (words), so a new voice re-times it; a cue the spec doesn't give falls back to a
// fraction of the scene. Colour meanings: amber = the air behind the eardrum; blue = outside / cabin air; red = strain;
// warm white on the tube = the tube as the lead (hook, parts).
import React from 'react';
import {STAGE_CAM, assertCameraClear} from '../../kit/move';
import type {Picture, PictureProps} from '../index';
import {
  Air, Airliner, AirMotes, CloudSea, EarSet, Eardrum, OnSlab, Ossicles, PopRing, Puffs, SLAB_POS, Sky, TubeWalls,
  after, clamp01, pxAtZ, smooth, type V3,
} from './world';

/** seconds since cue `id`, or since `frac` of the scene when the spec has no such cue */
const since = (pp: PictureProps, id: string, frac: number) => {
  const at = pp.anchors[id];
  return at !== undefined ? pp.since(at) / pp.fps : pp.t - frac * durS(pp);
};
/** the scene's length in seconds (PictureProps.dur is in frames, t in seconds) */
const durS = (pp: PictureProps) => pp.dur / pp.fps;
const clearSky = () => assertCameraClear('push', STAGE_CAM, [{name: 'airliner', center: pxAtZ(540, 980, 3.6), radius: 1.3}]);
const clearEar = () => assertCameraClear('push', STAGE_CAM, [{name: 'head section', center: SLAB_POS, radius: 1.2}]);

// ───────── SKY
const Plane: React.FC<{t: number; at: V3; s: number; windows?: number; pitch?: number}> = ({t, at, s, windows, pitch = 0.27}) => (
  <group position={[at[0], at[1] + 0.04 * Math.sin(t * 1.3), at[2]]} rotation={[0, -0.3, 0]} scale={s}>
    <group rotation={[0, 0, pitch + 0.015 * Math.sin(t * 0.9)]}>{/* climbing nose-up (descending: negative) */}
      <group rotation={[0.42 + 0.03 * Math.sin(t * 0.7), 0, 0]}>{/* a slight bank */}
        <Airliner t={t} windows={windows} />
      </group>
    </group>
  </group>
);
const SkySet: React.FC<{t: number; sea: number; puffs?: number; dir?: number}> = ({t, sea, puffs = 1, dir = 1}) => (
  <group>
    <Sky />
    <CloudSea t={t} y={sea} />
    <Puffs t={t} o={puffs} dir={dir} />
    <hemisphereLight args={['#6a6f9a', '#1a1426', 0.6]} />{/* lint-ok: dusk sky above, cloud bounce below */}
    <directionalLight position={[-6, 1.5, -8]} intensity={1.4} color="#c98a7a" />{/* lint-ok: low sunset key from behind-left: a rim on the plane */}
  </group>
);
// sign-off · on the way down: the airliner descends nose-down, clouds rise past, the blue cabin air thickens again.
const Land: React.FC<PictureProps> = (pp) => {
  clearSky();
  const t = pp.t + 3, k = smooth(pp.p * 1.4);
  const at = pxAtZ(600 - 30 * pp.t, 760 + 95 * pp.t, 3.6); // visibly descending (v3 read as level at 45 px/s)
  return (
    <group>
      <SkySet t={t} sea={0.12 + 0.1 * smooth(pp.p)} dir={-1} />
      <AirMotes center={[at[0], at[1] + 0.1, at[2] - 0.4]} size={[3.4, 4.6, 2.4]} n={220} t={t} thin={1 - k} px={0.11} />
      <Plane t={t} at={at} s={0.66} pitch={-0.5} />
    </group>
  );
};
// climb · cabin pressure falls: the plane keeps climbing, the blue air around it thins out and spreads (on cue `thin`).
const Cabin: React.FC<PictureProps> = (pp) => {
  clearSky();
  const t = pp.t + 6, k = smooth(clamp01((since(pp, 'thin', 0.15) + 0.2) / Math.max(1, durS(pp) * 0.7)));
  const at = pxAtZ(540, 1000 - 14 * pp.t, 3.6);
  return (
    <group>
      <SkySet t={t} sea={0.2 - 0.12 * smooth(pp.p)} puffs={1 - 0.6 * k} />
      <AirMotes center={[at[0], at[1] + 0.1, at[2] - 0.4]} size={[3.4, 4.6, 2.4]} n={220} t={t} thin={k} px={0.11} />
      <Plane t={t} at={at} s={0.62} />
    </group>
  );
};

// ───────── EAR
type EarState = {swell?: number; ear?: number; out?: number; push?: number; flow?: number; flowO?: number; bulge: number; strain?: number;
  open?: number; flash?: number; ring?: number; drift?: number; knock?: number; lit?: number; glow?: number; swollen?: number; reach?: number};
// Framing (visual review v3: the bottom ~35% of every ear scene was empty dark tissue, the luminous-3d typical
// failure): the whole ear set is scaled up about a point just under the card, so the section fills the frame down to
// the throat. FRAME_PIVOT stays put on screen; everything else moves away from it by FRAME_S.
const FRAME_S = 1.26, FRAME_PIVOT = pxAtZ(470, 600, 4.8);
const Framed: React.FC<{children: React.ReactNode}> = ({children}) => (
  <group position={FRAME_PIVOT} scale={FRAME_S}><group position={[-FRAME_PIVOT[0], -FRAME_PIVOT[1], -FRAME_PIVOT[2]]}>{children}</group></group>
);
const Ear: React.FC<{t: number; s: EarState}> = ({t, s}) => (
  <Framed>
    <EarSet />
    <OnSlab>
      <TubeWalls open={s.open ?? 0} strain={s.strain} glow={s.glow} swollen={s.swollen} />
      <Ossicles bulge={s.bulge} />
      <Air t={t} swell={s.swell} ear={s.ear} out={s.out} push={s.push} flow={s.flow} flowO={s.flowO} drift={s.drift} knock={s.knock} lit={s.lit} reach={s.reach} />
      <Eardrum bulge={s.bulge} strain={s.strain} flash={s.flash} />
      <PopRing k={s.ring ?? 0} />
    </OnSlab>
  </Framed>
);
/** 0 -> 1 from a cue: starts `lead` s before it, takes `d` s */
const on = (pp: PictureProps, id: string, frac: number, d: number, lead = 0.1) => after(-lead, d, since(pp, id, frac));

// hook (hook-judge conditions): already moving at frame 0, the amber air drifting toward the tube's mouth; the tube,
//     drawn shut, glows along its length on "tiny tube". No flow through it, no pulse, the eardrum never moves.
const Hook: React.FC<PictureProps> = (pp) => {
  clearEar();
  // frame0.alive (qa, v1 measured Δ 0.56 at frame 6): the drift eases OUT (fastest at frame 0) and the whole ear set
  // glides toward the lens from frame 0 (the camera push eases in, so alone it barely moves in the first frames).
  const x = Math.min(1, pp.t / 2.2), drift = 1 - (1 - x) * (1 - x); // visibly drifting toward the tube mouth from 0 s
  return (
    <group position={[0, 0, GLIDE * pp.t]}>
      {/* frame 0 (visual review v3: no point of change until the glow at 2 s): amber air is already streaming in and out
          of the tube's mouth from frame 0, the mouth a little parted; the glow along the whole tube lands on "tiny tube". */}
      <Ear t={pp.t + 1.5} s={{bulge: 0, ear: 1, out: 0.6, drift, glow: on(pp, 'glow', 0.3, 0.45), open: 0.3, flow: 1.4, flowO: 1, reach: 0.38}} />
    </group>
  );
};
const GLIDE = 0.1; // scene units per second toward the camera, hook only
// parts: the air pocket lights on "pocket", the tube on "tube" (it leads down to the back of the nose).
const Parts: React.FC<PictureProps> = (pp) => {
  clearEar();
  const lit = on(pp, 'pocket', 0.3, 0.4) * (1 - 0.6 * on(pp, 'tube', 0.65, 0.6)), glow = on(pp, 'tube', 0.65, 0.4);
  return <Ear t={pp.t + 4} s={{bulge: 0, ear: 1, out: 0.6, lit, glow, open: 0.1}} />;
};
// swell: on "swells," the amber pocket swells and bows the eardrum out while the cabin air in the canal thins;
//     on "slips" the tube parts, the air streams down it, and the drum eases back (the pop itself is the payoff's).
const Swell: React.FC<PictureProps> = (pp) => {
  clearEar();
  const k = on(pp, 'swell', 0.2, 1.0, 0.3), o = since(pp, 'open', 0.6);
  const open = after(-0.1, 0.35, o), rel = after(0.2, 1.2, o);
  return <Ear t={pp.t} s={{swell: k * (1 - rel), ear: 1 - 0.4 * rel, out: 0.6 - 0.3 * k, bulge: -0.95 * k * (1 - rel),
    open, flow: 1, flowO: open * (1 - after(1.6, 0.6, o))}} />;
};
// descent: the blue outside air thickens and crowds the canal, the eardrum is pushed in (red strain), the tube shut.
const Descent: React.FC<PictureProps> = (pp) => {
  clearEar();
  const k = on(pp, 'push', 0.5, Math.max(1.2, durS(pp) * 0.5), 0.8);
  return <Ear t={pp.t} s={{ear: 0.6, out: 0.3 + 0.7 * k, push: k, bulge: k, strain: k, open: 0}} />;
};
// stuck: air from the back of the nose bumps against the shut tube and can't get back up; the strain throbs on "hurt."
const Stuck: React.FC<PictureProps> = (pp) => {
  clearEar();
  const h = since(pp, 'hurt', 0.8), throb = h >= 0 ? 0.35 * Math.exp(-h * 2.2) * (0.5 + 0.5 * Math.cos(h * 9)) : 0;
  return <Ear t={pp.t + 5} s={{ear: 0.6, out: 1, push: 1, bulge: 0.9 + 0.04 * Math.sin(pp.t * 3), strain: Math.min(1, 0.85 + throb),
    open: 0, knock: after(0, 0.6, pp.t)}} />;
};
// open (visual review v3: the tube stayed shut and pink until 32.2 s): on "swallow" the tube gulps open and shut
//     once (a swallow); on "pull" it is pulled wide open, its red strain drains, and amber air streams UP it at once;
//     the drum eases flat as the air arrives ("letting air in").
const Open: React.FC<PictureProps> = (pp) => {
  clearEar();
  const g = since(pp, 'gulp', 0.15), o = since(pp, 'swallow', 0.5);
  const gulp = g < 0 ? 0 : Math.sin(Math.PI * clamp01(g / 0.55)) * 0.9;
  const wide = after(-0.1, 0.4, o), open = Math.max(1.6 * gulp, 2.4 * wide), k = after(0.2, 1.6, o);
  return <Ear t={pp.t + 5} s={{ear: 0.6 + 0.4 * k, out: 1 - 0.3 * k, push: 1 - k, bulge: 0.9 * (1 - k), strain: 0.85 * (1 - k) * (1 - 0.8 * wide),
    open, flow: -1.3, flowO: Math.max(gulp * 0.7, after(0, 0.3, o)), knock: 1 - Math.min(1, open)}} />;
};
// cold: on "block" the tube's walls swell shut (red) and the air from below can't get through.
const Cold: React.FC<PictureProps> = (pp) => {
  clearEar();
  const k = on(pp, 'block', 0.6, 0.6, 0.3);
  return <Ear t={pp.t + 2} s={{ear: 0.9, out: 0.8, bulge: 0.25 * k, strain: 0.3 * k, open: 0, swollen: k, knock: 0.3 + 0.5 * k}} />;
};
// payoff: the pop is air moving through the tube (research: the eardrum does not "snap back"). On "pop" the tube parts
//     and the amber air streams down through it; the swollen pocket shrinks and the drum eases flat over ~1 s as a
//     consequence. No ring or flash at the eardrum: the event is the air in the tube.
const Pop: React.FC<PictureProps> = (pp) => {
  clearEar();
  const pk = since(pp, 'pop', 0.1), o = since(pp, 'open', 0.45);
  const open = Math.max(after(-0.25, 0.3, pk), after(-0.1, 0.3, o)) * (1 - after(2.2, 0.5, o));
  const ease = pk < 0 ? 0 : after(0.15, 1.1, pk);
  return <Ear t={pp.t} s={{swell: 0.8 * (1 - ease), ear: 1 - 0.35 * after(0, 1.2, pk), out: 0.4, bulge: -0.8 * (1 - ease), open,
    flow: 1, flowO: open * (1 - after(1.8, 0.5, o))}} />;
};

// gulp · "swallow or yawn often": the tube opens on "swallow" and again on "yawn", and each time amber air streams up
//     into the ear (visual review v3: nothing showed a swallow or yawn).
const Gulp: React.FC<PictureProps> = (pp) => {
  clearEar();
  const pulse = (id: string, frac: number) => { const x = since(pp, id, frac); return x < -0.1 ? 0 : Math.sin(Math.PI * clamp01((x + 0.1) / 0.8)); };
  const open = Math.max(pulse('swallow', 0.05), pulse('yawn', 0.3));
  return <Ear t={pp.t + 2} s={{ear: 0.85, out: 0.8, bulge: 0.15 * (1 - open), open: 2.4 * open, flow: -1.3, flowO: open}} />;
};

export const EAR_PICTURES: Record<string, Picture> = {
  'ear-hook': {d3: Hook},
  'ear-parts': {d3: Parts},
  'ear-cabin': {d3: Cabin},
  'ear-swell': {d3: Swell},
  'ear-descent': {d3: Descent},
  'ear-stuck': {d3: Stuck},
  'ear-tip': {d3: Open},
  'ear-cold': {d3: Cold},
  'ear-pop': {d3: Pop},
  'ear-land': {d3: Land},
  'ear-gulp': {d3: Gulp},
};
