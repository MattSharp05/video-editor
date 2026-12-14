// The eleven pictures of "The horse that did math", one per line (script.md). Each is a d3 picture in the
// realistic-3d stage. The stage camera is fixed (STAGE_CAM; the film only pushes or pans), so each shot frames by
// placing the world: a group at (x, 0, z) and scale s, floors kept on y = 0 (never coplanar with the stage ground).
// Colour meanings: world.tsx header. The thread: the hoof and the questioner's head.
import React from 'react';
import {color} from '../../brand/tokens';
import {STAGE_CAM, assertCameraClear} from '../../kit/move';
import type {Picture, PictureProps} from '../index';
import {Chalkboard, Courtyard, Crowd, DayLight, Dots, Dust, Envelope, Horse, LAB_LOOKS, LOOKS, Lab, Person, after, clamp01, eyeOf, tapping, type V3} from './world';

const useCue = ({since, anchors, fps}: PictureProps) => (id: string) => since(anchors[id]) / fps;
const Shot: React.FC<{at: V3; s?: number; children: React.ReactNode}> = ({at, s = 1, children}) => <group position={at} scale={s}>{children}</group>;
const clear = (name: string, at: V3, s: number, r: number) => assertCameraClear('push', STAGE_CAM, [{name, center: [at[0], at[1] + 1.2 * s, at[2]], radius: r * s}]);
const R = Math.PI; // a person turned to face -x (toward the horse on the left)
const HOOF: V3 = [0.95, 0.03, 0.2]; // the tapping hoof's strike point, horse-local (facing +x)

// 1 · hook: low on the cobbles, Hans mid-tap under a chalkboard reading 3 + 2; the crowd behind holds still.
const Hook: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const at: V3 = [0.1, 0, -1.9];
  clear('hans', at, 1, 1.6);
  const tp = tapping(t, 0.62, 0.22); // t = 0 lands mid-lift
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7.5} />
        <Crowd t={t} z={-3.0} n={9} spread={6} />
        <Chalkboard p={[1.65, 0, -1.3]} ry={-0.4} text="3 + 2" s={1.25} />
        <Horse p={[-0.95, 0, 0]} tap={tp.lift} glow={tp.glow} t={t} nod={0.4 * tp.lift} />
        <Dust p={[-0.95 + HOOF[0], 0.02, HOOF[2]]} g={tp.glow} seed={`d1-${tp.n}`} />
      </Shot>
    </group>
  );
};

// 2 · Berlin: wider, the courtyard crowd around him; the hoof the only fast thing.
const Berlin: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const at: V3 = [0.2, 0, -2.2];
  clear('hans', at, 1, 1.6);
  const tp = tapping(t, 0.62);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-6} />
        <Crowd t={t} z={-2.6} n={11} spread={6.5} seed="cb" />
        <Crowd t={t} z={1.0} n={2} spread={6.2} seed="cf" />
        {/* render 2026-12-14: no board here: on either side of Hans it was cut off by his head, body or the crowd ("2/5 + 1/"); the hook's 3 + 2 board carries the sums */}
        <Horse p={[-0.55, 0, 0]} tap={tp.lift} glow={tp.glow} t={t} />
        <Dust p={[-0.55 + HOOF[0], 0.02, HOOF[2]]} g={tp.glow} seed={`d2-${tp.n}`} />
      </Shot>
    </group>
  );
};

// 3 · the owner beside Hans; on "panel" the commission files in from the right; on "cheating" they lower notebooks.
const Owner: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp); const at: V3 = [0, 0, -1.6];
  clear('hans', at, 1, 1.7);
  const tp = tapping(t, 0.7, 0.3);
  const walk = after(c('panel') + 0.1, 1.1), done = after(c('cheating'), 0.6);
  const panel = [LOOKS.officer, LOOKS.prof, LOOKS.circus, LOOKS.prof];
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-6} />
        <Crowd t={t} z={-2.8} n={8} spread={6} seed="co" />
        <Horse p={[-0.8, 0, 0]} tap={tp.lift * (1 - walk)} t={t} />
        <Person p={[0.75, 0, 0.35]} ry={R} look={LOOKS.owner} t={t} lean={0.05} arm={0.25} seed={1} />
        {panel.map((lk, i) => (
          <Person key={i} p={[0.4 + i * 0.55 + 3.5 * (1 - walk), 0, 1.0 + 0.15 * i]} ry={R - 0.5} look={lk} t={t} seed={i + 3}
            lean={0.1 * (1 - done) - 0.04 * done} lift={-0.15 * (1 - done)} arm={0.15 * (1 - done)} />
        ))}
      </Shot>
    </group>
  );
};

// 4 · Pfungst walks in from the right with notebook and spectacles, stops facing the horse; Hans turns his head.
const Pfungst: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp); const at: V3 = [0, 0, -1.2];
  clear('hans', at, 1, 1.7);
  const walk = after(c('scientist') + 0.3 - t * 0, 1.4);
  const x = 0.85 + 2.6 * (1 - walk);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Crowd t={t} z={-3.2} n={9} spread={6} seed="cp" />
        <Horse p={[-0.7, 0, -0.1]} tap={0} t={t} nod={0.3 * walk} turn={0.1 * walk} />
        <Person p={[x, 0, 0.25]} ry={R} look={LOOKS.pfungst} t={t} lean={0.03 + 0.04 * Math.sin(t * 6) * (1 - walk)} arm={0.1} seed={2} />
      </Shot>
    </group>
  );
};

// 5 · the turned card: Pfungst holds up a number card that faces only the horse (blue: nobody sees it); the hoof taps
//     on and on; past the right number each strike glows red. On "person" the people in front shift.
const Nobody: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp); const at: V3 = [0, 0, -1.2];
  clear('hans', at, 1, 1.7);
  const tp = tapping(t, 0.5);
  const wrong = tp.n >= 4; // after the fourth tap every strike is past any sensible answer
  const shift = after(c('person'), 0.8);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Crowd t={t} z={-3} n={9} spread={6} seed="cn" shift={1 + 3 * shift} />
        <Horse p={[-0.75, 0, -0.1]} tap={tp.lift} glow={tp.glow} glowColor={wrong ? color.problem : color.signal} t={t} />
        <Dust p={[-0.75 + HOOF[0], 0.02, HOOF[2] - 0.1]} g={tp.glow} seed={`d5-${tp.n}`} />
        <Person p={[0.95, 0, 0.3]} ry={R} look={{...LOOKS.pfungst, card: true, cardColor: color.second}} arm={0.9} t={t} seed={2} lean={0.04} />
      </Shot>
    </group>
  );
};

// The two-shot every mechanism beat shares: Hans left facing right, the questioner right facing left, side-on.
const Q_LOOK = LOOKS.owner;
const TwoShot: React.FC<{t: number; tap: number; glow: number; glowColor?: string; lean: number; lift: number; trace?: number; line?: number; level?: number; at: V3; s?: number; n: number; seed: string; crowd?: boolean}> =
  ({t, tap, glow, glowColor, lean, lift, trace = 0, line = 0, level = 0, at, s = 1, n, seed, crowd = true}) => {
  const qp: V3 = [1.5, 0, 0.35];
  const eye = eyeOf(qp, R, lean, lift);
  const hoof: V3 = [-0.95 + HOOF[0] + 0.12 * tap, HOOF[1] + 0.35 * tap, HOOF[2]];
  return (
    <Shot at={at} s={s}>
      <Courtyard depth={-7} />
      {crowd && <Crowd t={t} z={-3.4} n={8} spread={6} seed="c2" />}
      <Horse p={[-0.95, 0, 0]} tap={tap} glow={glow} glowColor={glowColor} t={t} />
      <Dust p={[-0.95 + HOOF[0], 0.02, HOOF[2]]} g={glow} seed={`${seed}${n}`} />
      <Person p={qp} ry={R} look={Q_LOOK} lean={lean} lift={lift} trace={trace} t={t} seed={1} arm={0.05} />
      {line > 0 && <Dots a={eye} b={hoof} k={line} />}
      {level > 0 && <Dots a={[eye[0] + 0.04, eye[1], eye[2]]} b={[eye[0] - 0.9, eye[1], eye[2]]} k={1} n={12} r={0.014} c={color.paper} />}
    </Shot>
  );
};

// 6 · the lean: as he finishes asking, the questioner tips forward a few degrees, a dotted gaze line runs from his eye
//     to the hoof, and the hoof lifts and starts tapping.
const Lean: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp); const at: V3 = [0, 0, -0.6];
  clear('two-shot', at, 1, 1.5);
  const lean = 0.2 * after(c('leaned'), 0.5);
  const go = c('tapped') + 0.05, tp = go > 0 ? tapping(go, 0.55) : {lift: 0, glow: 0, n: 0};
  return (
    <group>
      <DayLight />
      <TwoShot at={at} t={t} tap={tp.lift} glow={tp.glow} lean={lean} lift={0} line={after(c('watch'), 0.6)} n={tp.n} seed="d6-" trace={0} />
    </group>
  );
};

// 7 · the lift: closer on the questioner's head with a faint eye-level line; the hoof taps; on "lifted" his head lifts a
//     hair (the amber trace above it), the line nudges up; on "stopped" the hoof swings back and stays planted.
const Lift: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp); const at: V3 = [-0.45, 0, 0.1];
  clear('two-shot', at, 1, 1.2);
  const stopAt = c('stopped');
  const tp = stopAt < -0.1 ? tapping(t, 0.55) : {lift: Math.max(0, tapping(t + stopAt, 0.55).lift * (1 - after(stopAt + 0.1, 0.3))), glow: 0, n: 0};
  const up = after(c('lifted'), 0.35);
  const trace = up * (1 - after(c('lifted') - 1.4, 1.2));
  return (
    <group>
      <DayLight />
      <TwoShot at={at} t={t} tap={tp.lift} glow={tp.glow} lean={0.2 * (1 - 0.5 * up)} lift={0.22 * up} trace={trace} level={1} n={tp.n} seed="d7-" />
    </group>
  );
};

// 8 · everyone does it: three questioners in turn (the owner, a woman, a soldier) lean in and lift their heads the same
//     tiny way; an amber trace glows on each head and fades.
const Cues: React.FC<PictureProps> = (pp) => {
  const {t, dur} = pp; const at: V3 = [0.2, 0, -1.6];
  clear('hans', at, 1, 1.8);
  const who = [LOOKS.owner, LOOKS.woman, LOOKS.officer];
  const tp = tapping(t, 0.6);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Crowd t={t} z={-3.4} n={7} spread={6} seed="c8" />
        <Horse p={[-1.1, 0, -0.2]} tap={tp.lift} glow={tp.glow} t={t} />
        {who.map((lk, i) => {
          const t0 = (i * dur) / 3.2 + 0.2, l = after(t - t0, 0.4) * (1 - after(t - t0 - 0.9, 0.4)), lf = after(t - t0 - 0.6, 0.25) * (1 - after(t - t0 - 1.3, 0.4));
          return <Person key={i} p={[0.4 + i * 0.6, 0, 0.1 + i * 0.45]} ry={R - 0.15 * i} look={lk} t={t} seed={i + 1} lean={0.18 * l} lift={0.16 * lf} trace={lf} />;
        })}
      </Shot>
    </group>
  );
};

// 9 · blinders: big leather blinders; the questioner stands at his flank, out of view; Hans strains to turn his head;
//     the hoof taps on with no stop, every strike red.
const Blinders: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp); const at: V3 = [0, 0, -0.9];
  clear('hans', at, 1, 1.6);
  const tp = tapping(t, 0.55);
  const strain = after(c('hid'), 0.6) * (0.25 + 0.12 * Math.sin(t * 2.4));
  const red = after(c('failed'), 0.2) > 0.5 || tp.n >= 3;
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Horse p={[-0.3, 0, 0]} tap={tp.lift} glow={tp.glow} glowColor={red ? color.problem : color.signal} t={t} blinders turn={strain} />
        <Dust p={[-0.3 + HOOF[0], 0.02, HOOF[2]]} g={tp.glow} seed={`d9-${tp.n}`} />
        <Person p={[-0.15, 0, -0.85]} ry={0.1} look={LOOKS.pfungst} t={t} seed={2} lean={0.1} />
      </Shot>
    </group>
  );
};

// 10 · reading people: Hans and the questioner face to face; the amber line now runs from the man's head to the
//      horse's eye, and the head lift pulses along it: what Hans was really reading.
const Reading: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp); const at: V3 = [-0.3, 0, -0.2];
  clear('two-shot', at, 1, 1.4);
  const lift = 0.12 * (0.5 + 0.5 * Math.sin(t * 2.2)) * after(c('reading'), 0.4);
  const k = after(c('reading') - 0.1, 0.6);
  const qp: V3 = [1.45, 0, 0.35], eye = eyeOf(qp, R, 0.12, lift);
  const horseEye: V3 = [-0.95 + 1.5, 2.06, 0.14];
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Crowd t={t} z={-3.4} n={8} spread={6} seed="c10" />
        <Horse p={[-0.95, 0, 0]} tap={0} t={t} nod={0.5} />
        <Person p={qp} ry={R} look={Q_LOOK} lean={0.12} lift={lift} trace={clamp01(k)} t={t} seed={1} />
        <Dots a={eye} b={horseEye} k={k} n={14} />
      </Shot>
    </group>
  );
};

// 11 · run blind: a modern lab; the tester sits across from the subject, a sealed envelope (the answer) between them,
//      closed the whole time and lit in the answer's blue.
const LabShot: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp); const at: V3 = [0, 0, 1.6];
  clear('desk', at, 1, 1.4);
  const glow = after(c('know'), 0.5);
  return (
    <group>
      <DayLight k={0.9} />
      <Shot at={at}>
        <Lab t={t} />
        <Person p={[-1.0, 0, -0.1]} look={LAB_LOOKS.researcher} t={t} seed={4} lean={0.08} />
        <Person p={[1.0, 0, 0.1]} ry={R} look={LAB_LOOKS.subject} t={t} seed={5} lean={0.05} lift={0.04 * Math.sin(t * 1.5)} />
        <Envelope p={[0.05, 0.775, 0.05]} glow={0.4 + 0.6 * glow} />
      </Shot>
    </group>
  );
};

export const HANS_PICTURES: Record<string, Picture> = {
  'hans-hook': {d3: Hook}, 'hans-berlin': {d3: Berlin}, 'hans-owner': {d3: Owner}, 'hans-pfungst': {d3: Pfungst},
  'hans-nobody': {d3: Nobody}, 'hans-lean': {d3: Lean}, 'hans-lift': {d3: Lift}, 'hans-cues': {d3: Cues},
  'hans-blinders': {d3: Blinders}, 'hans-reading': {d3: Reading}, 'hans-lab': {d3: LabShot},
};
