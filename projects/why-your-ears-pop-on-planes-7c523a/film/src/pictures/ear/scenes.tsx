// The pictures of "Why your ears pop on planes", one per beat. Two sets from world.tsx: the SKY (an airliner
// climbing above a dusk cloud sea) and the EAR (a section through the side of the head). Each picture runs from its
// own scene clock and its spec cues (words), so a new voice re-times it; a cue the spec doesn't give falls back to a
// fraction of the scene. Colour meanings: amber = the air behind the eardrum; blue = outside / cabin air; red = strain.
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
const Plane: React.FC<{t: number; at: V3; s: number; windows?: number}> = ({t, at, s, windows}) => (
  <group position={[at[0], at[1] + 0.04 * Math.sin(t * 1.3), at[2]]} rotation={[0, -0.3, 0]} scale={s}>
    <group rotation={[0, 0, 0.27 + 0.015 * Math.sin(t * 0.9)]}>{/* climbing nose-up */}
      <group rotation={[0.42 + 0.03 * Math.sin(t * 0.7), 0, 0]}>{/* a slight bank */}
        <Airliner t={t} windows={windows} />
      </group>
    </group>
  </group>
);
const SkySet: React.FC<{t: number; sea: number; puffs?: number}> = ({t, sea, puffs = 1}) => (
  <group>
    <Sky />
    <CloudSea t={t} y={sea} />
    <Puffs t={t} o={puffs} />
    <hemisphereLight args={['#6a6f9a', '#1a1426', 0.6]} />{/* lint-ok: dusk sky above, cloud bounce below */}
    <directionalLight position={[-6, 1.5, -8]} intensity={1.4} color="#c98a7a" />{/* lint-ok: low sunset key from behind-left: a rim on the plane */}
  </group>
);
// a · hook: the airliner already climbing through the dusk at frame 0; clouds fall past, its lights blink.
const Hook: React.FC<PictureProps> = (pp) => {
  clearSky();
  const t = pp.t + 2; // the strobe and puffs are mid-cycle at frame 0
  return (
    <group>
      <SkySet t={t} sea={0.32 - 0.04 * pp.t} />
      <Plane t={t} at={pxAtZ(540, 1040 - 18 * pp.t, 3.6)} s={0.8} />
    </group>
  );
};
// b · cabin pressure falls: the plane keeps climbing, the blue air around it thins out and spreads (on cue `thin`).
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
type EarState = {swell?: number; ear?: number; out?: number; push?: number; flow?: number; flowO?: number; bulge: number; strain?: number; open?: number; flash?: number; ring?: number};
const Ear: React.FC<{t: number; s: EarState}> = ({t, s}) => (
  <group>
    <EarSet />
    <OnSlab>
      <TubeWalls open={s.open ?? 0} strain={s.strain} />
      <Ossicles bulge={s.bulge} />
      <Air t={t} swell={s.swell} ear={s.ear} out={s.out} push={s.push} flow={s.flow} flowO={s.flowO} />
      <Eardrum bulge={s.bulge} strain={s.strain} flash={s.flash} />
      <PopRing k={s.ring ?? 0} />
    </OnSlab>
  </group>
);
// c · trapped air swells: the amber air pocket grows brighter and busier and bows the eardrum out into the canal,
//     while the blue cabin air in the canal thins (on cue `swell`).
const Swell: React.FC<PictureProps> = (pp) => {
  clearEar();
  const k = smooth(clamp01((since(pp, 'swell', 0.2) + 0.3) / Math.max(1.2, durS(pp) * 0.6)));
  return <Ear t={pp.t} s={{swell: k, ear: 1, out: 0.65 - 0.35 * k, bulge: -0.95 * k}} />;
};
// d · the pop: swollen at the start; on `open` the tube parts and amber air streams down it to the throat; on `pop`
//     the eardrum snaps back flat with one ring of light.
const Pop: React.FC<PictureProps> = (pp) => {
  clearEar();
  const o = since(pp, 'open', 0.3), pk = since(pp, 'pop', 0.5);
  const open = after(0, 0.3, o) * (1 - after(1.6, 0.5, pk));
  const flowO = after(0.1, 0.3, o) * (1 - after(0.9, 0.5, pk));
  const snap = pk < 0 ? 0 : 1 - Math.exp(-pk * 14) * Math.cos(pk * 22); // fast, one small overshoot
  const bulge = -0.95 * (1 - clamp01(snap)) + (snap > 1 ? (snap - 1) * 0.95 : 0);
  return <Ear t={pp.t} s={{swell: 1 - after(0.1, 0.9, o), ear: 1 - 0.45 * after(0.1, 1.0, o), out: 0.3, bulge,
    open, flow: 1, flowO, flash: pk >= 0 ? Math.exp(-pk * 5) : 0, ring: pk >= 0 ? pk / 0.7 : 0}} />;
};
// e · descent: the blue outside air thickens and crowds the canal, the eardrum is pushed in (red strain), and the
//     tube stays pinched shut (on cue `push`).
const Descent: React.FC<PictureProps> = (pp) => {
  clearEar();
  const k = smooth(clamp01((since(pp, 'push', 0.15) + 0.2) / Math.max(1.2, durS(pp) * 0.6)));
  return <Ear t={pp.t} s={{ear: 0.55, out: 0.3 + 0.7 * k, push: k, bulge: 0.9 * k, strain: k, open: 0}} />;
};
// f · the tip: swallow or yawn (cue `swallow`) and the tube opens; amber air flows up into the ear, the eardrum
//     settles flat and the strain fades. Calm to the end.
const Tip: React.FC<PictureProps> = (pp) => {
  clearEar();
  const o = since(pp, 'swallow', 0.25);
  const open = after(0, 0.35, o) * (1 - after(2.2, 0.6, o));
  const k = after(0.2, 1.2, o);
  return <Ear t={pp.t} s={{ear: 0.55 + 0.45 * k, out: 1 - 0.1 * k, push: 1 - k, bulge: 0.9 * (1 - k), strain: 1 - k,
    open, flow: -1, flowO: after(0.1, 0.3, o) * (1 - after(1.6, 0.5, o))}} />;
};

export const EAR_PICTURES: Record<string, Picture> = {
  'ear-hook': {d3: Hook},
  'ear-cabin': {d3: Cabin},
  'ear-swell': {d3: Swell},
  'ear-pop': {d3: Pop},
  'ear-descent': {d3: Descent},
  'ear-tip': {d3: Tip},
};
