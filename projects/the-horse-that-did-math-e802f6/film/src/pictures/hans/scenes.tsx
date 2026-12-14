// The eleven pictures of "The horse that did math", one per line (script.md). Each is a d3 picture in the
// realistic-3d stage. The stage camera is fixed (STAGE_CAM; the film only pushes or pans), so each shot frames by
// placing the world: a group at (x, 0, z) and scale s, floors kept on y = 0 (never coplanar with the stage ground).
// Colour meanings: world.tsx header. The thread: the hoof and the questioner's head.
import React from 'react';
import {color} from '../../brand/tokens';
import {STAGE_CAM, assertCameraClear} from '../../kit/move';
import type {Picture, PictureProps} from '../index';
import {Birds, Chalkboard, Courtyard, Crowd, DayLight, Dots, Dust, Envelope, Horse, LAB_LOOKS, LOOKS, Lab, Person, after, clamp01, eyeOf, smooth, tapping, type V3} from './world';

const useCue = ({since, anchors, fps}: PictureProps) => (id: string) => since(anchors[id]) / fps;
const Shot: React.FC<{at: V3; s?: number; children: React.ReactNode}> = ({at, s = 1, children}) => <group position={at} scale={s}>{children}</group>;
const clear = (name: string, at: V3, s: number, r: number) => assertCameraClear('push', STAGE_CAM, [{name, center: [at[0], at[1] + 1.2 * s, at[2]], radius: r * s}]);
// Render redo (2026-12-14, review: "nearly every scene is the same wide courtyard shot"): shots are now framed by
// distance. The stage camera never changes (push only), so a close-up moves the world to the lens: `frameOn` puts a
// local point P at screen spot (u, v) (0..1, v from the top; the picture sits below the text at v ~0.62), D units in
// front of the camera at the middle of its push. Raising the world (y > 0) is how the lens gets down to the hoof;
// floors stay above the stage ground. The world may travel during a shot (a dolly in, or following a walker).
const CP = {y: 1.75 + 0.85 / 1.075, z: 10.5 / 1.075};
const DIR = {y: -0.85 / Math.hypot(0.85, 10.5), z: -10.5 / Math.hypot(0.85, 10.5)};
const TAN = Math.tan(((STAGE_CAM.fov * Math.PI) / 180) / 2);
const frameOn = (P: V3, D: number, v = 0.62, u = 0.5): V3 => {
  const cy = CP.y + DIR.y * D, cz = CP.z + DIR.z * D;
  return [(u - 0.5) * 2 * D * TAN * (9 / 16) - P[0], Math.max(0, cy - (v - 0.5) * 2 * D * TAN - P[1]), cz - P[2]];
};
const lerp3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const add3 = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
/** the camera may not enter the subject (a sphere around a local point) at any point of the push */
const near = (name: string, at: V3, P: V3, r: number) => assertCameraClear('push', STAGE_CAM, [{name, center: add3(at, P), radius: r}]);
const R = Math.PI; // a person turned to face -x (toward the horse on the left)
const HOOF: V3 = [0.95, 0.03, 0.2]; // the tapping hoof's strike point, horse-local (facing +x)
const FOOT = 0.72; // horse-local x of the planted forefoot (the close-ups centre on it; the strike ring sits ahead at HOOF)

// 1 · hook: low and close on the cobbles, Hans's forefoot mid-tap under a chalkboard reading 3 + 2; pigeons peck in
//     front; the lens creeps in on the hoof. Frame 0 lands mid-lift.
const Hook: React.FC<PictureProps> = (pp) => {
  const {t, p} = pp;
  const tp = tapping(t, 0.62, 0.22);
  const at = frameOn([0.3, 0.95, 0.1], 5.7 - 0.6 * smooth(p), 0.6, 0.47);
  near('hoof', at, [0, 0.3, 0.2], 0.5);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7.5} />
        <Crowd t={t} z={-3.0} n={9} spread={6} />
        <Chalkboard p={[1.05, 0, -1.25]} ry={-0.3} text="3 + 2" s={1.0} />
        <Horse p={[-0.95, 0, 0]} tap={tp.lift} glow={tp.glow} t={t} nod={0.4 * tp.lift} />
        <Dust p={[-0.95 + HOOF[0], 0.02, HOOF[2]]} g={tp.glow} seed={`d1-${tp.n}`} />
        <Birds t={t} n={4} x={0.55} z={1.0} spread={1.1} seed="p1" />
      </Shot>
    </group>
  );
};

// 2 · Berlin: the one wide shot: the whole courtyard crowd around him; on "hoof" the pigeons take off across frame.
const Berlin: React.FC<PictureProps> = (pp) => {
  const {t, p} = pp;
  const at = frameOn([0.3, 1.2, -0.6], 9.0 - 1.8 * smooth(p), 0.58);
  clear('hans', at, 1, 1.6);
  const tp = tapping(t, 0.62);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-6} />
        <Crowd t={t} z={-2.6} n={11} spread={6.5} seed="cb" shift={4} />
        <Crowd t={t} z={1.0} n={2} spread={6.2} seed="cf" />
        {/* render 2026-12-14: no board here: on either side of Hans it was cut off by his head, body or the crowd ("2/5 + 1/"); the hook's 3 + 2 board carries the sums */}
        <Horse p={[-0.55, 0, 0]} tap={tp.lift} glow={tp.glow} t={t} />
        <Dust p={[-0.55 + HOOF[0], 0.02, HOOF[2]]} g={tp.glow} seed={`d2-${tp.n}`} />
        <Birds t={t} n={10} x={0.6} z={1.4} spread={2.8} fly={1.1} seed="p2" />
      </Shot>
    </group>
  );
};

// 3 · the owner: medium on him and Hans's head; on "panel" the commission files in from the right; on "cheating"
//     they lower notebooks. The lens drifts in on the owner.
const Owner: React.FC<PictureProps> = (pp) => {
  const {t, p} = pp; const c = useCue(pp);
  const tp = tapping(t, 0.7, 0.3);
  const walk = after(c('panel') + 0.1, 1.1), done = after(c('cheating'), 0.6);
  const panel = [LOOKS.officer, LOOKS.prof, LOOKS.circus, LOOKS.prof];
  const at = frameOn([0.45, 1.45, 0.25], 6.6 - 1.4 * smooth(p), 0.6);
  near('owner', at, [0.75, 1.2, 0.35], 0.6);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-6} />
        <Crowd t={t} z={-2.8} n={8} spread={6} seed="co" />
        <Horse p={[-0.8, 0, 0]} tap={tp.lift * (1 - walk)} t={t} />
        <Person p={[0.75, 0, 0.35]} ry={R} look={LOOKS.owner} t={t} lean={0.05 + 0.06 * Math.sin(t * 1.4)} arm={0.25 + 0.2 * Math.max(0, Math.sin(t * 2.2))} seed={1} idle={0.5} />
        {panel.map((lk, i) => (
          <Person key={i} p={[0.4 + i * 0.55 + 3.5 * (1 - walk), 0, 1.0 + 0.15 * i]} ry={R - 0.5} look={lk} t={t} seed={i + 3} idle={0.4}
            lean={0.1 * (1 - done) - 0.04 * done} lift={-0.15 * (1 - done)} arm={0.15 * (1 - done)} />
        ))}
      </Shot>
    </group>
  );
};

// 4 · Pfungst walks in from the right with notebook and spectacles; the frame travels with him and settles on him
//     facing Hans, who turns his head.
const Pfungst: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  const walk = after(c('scientist') + 0.3, 1.6);
  const x = 1.15 + 2.6 * (1 - walk);
  const at = frameOn([0.6 + 0.75 * (x - 1.15), 1.55, 0.2], 4.9, 0.6);
  near('pfungst', at, [x, 1.2, 0.25], 0.6);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Crowd t={t} z={-3.2} n={9} spread={6} seed="cp" />
        <Horse p={[-0.7, 0, -0.1]} tap={0} t={t} nod={0.3 * walk + 0.4 * walk * Math.sin(t * 2.3)} turn={0.12 * walk} />
        <Person p={[x, 0, 0.25]} ry={R} look={LOOKS.pfungst} t={t} lean={0.03 + 0.05 * Math.sin(t * 6) * (1 - walk)} lift={0.08 * walk * Math.sin(t * 1.3)} arm={0.1 + 0.15 * walk + 0.12 * walk * Math.sin(t * 9)} seed={2} idle={0.4} />
        <Birds t={t} n={3} x={2.6} z={0.9} spread={1.0} fly={c('scientist') + 0.2} seed="p4" />
      </Shot>
    </group>
  );
};

// 5 · the turned card: Pfungst holds up a card only the horse can see (blue); on "failed" cut close on the hoof:
//     it taps on and on, every strike past the answer red; on "So" back out to the people, who shift on "person".
const Nobody: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  const tp = tapping(t, 0.5);
  const close = c('failed') >= 0 && c('so') < 0, people = c('so') >= 0;
  const wrong = close || tp.n >= 4;
  const shift = after(c('person'), 0.8);
  const at = close ? frameOn([-0.75 + FOOT + 0.1, 0.35, HOOF[2]], 2.5, 0.6)
    : people ? frameOn([0.2, 1.5, -1.6], 6.2 - 0.8 * after(c('so'), 2), 0.55)
    : frameOn([0.15, 1.35, 0.1], 5.4 - 0.5 * smooth(t / 2.3), 0.6);
  near('hoof', at, [-0.75 + HOOF[0], 0.3, HOOF[2]], 0.4);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Crowd t={t} z={-3} n={9} spread={6} seed="cn" shift={1 + 4 * shift} />
        <Horse p={[-0.75, 0, -0.1]} tap={tp.lift} glow={tp.glow} glowColor={wrong ? color.problem : color.signal} t={t} />
        <Dust p={[-0.75 + HOOF[0], 0.02, HOOF[2] - 0.1]} g={tp.glow} seed={`d5-${tp.n}`} />
        <Person p={[0.95, 0, 0.3]} ry={R} look={{...LOOKS.pfungst, card: true, cardColor: color.second}} arm={0.9} t={t} seed={2} lean={0.04} idle={0.3} />
      </Shot>
    </group>
  );
};

// The two-shot every mechanism beat shares: Hans left facing right, the questioner right facing left, side-on.
const Q_LOOK = LOOKS.owner;
const QP: V3 = [1.5, 0, 0.35];
const TwoShot: React.FC<{t: number; tap: number; glow: number; glowColor?: string; lean: number; lift: number; trace?: number; line?: number; level?: number; at: V3; s?: number; n: number; seed: string; crowd?: boolean}> =
  ({t, tap, glow, glowColor, lean, lift, trace = 0, line = 0, level = 0, at, s = 1, n, seed, crowd = true}) => {
  const eye = eyeOf(QP, R, lean, lift);
  const hoof: V3 = [-0.95 + HOOF[0] + 0.12 * tap, HOOF[1] + 0.35 * tap, HOOF[2]];
  return (
    <Shot at={at} s={s}>
      <Courtyard depth={-7} />
      {crowd && <Crowd t={t} z={-3.4} n={8} spread={6} seed="c2" shift={4} />}
      <Horse p={[-0.95, 0, 0]} tap={tap} glow={glow} glowColor={glowColor} t={t} />
      <Dust p={[-0.95 + HOOF[0], 0.02, HOOF[2]]} g={glow} seed={`${seed}${n}`} />
      <Person p={QP} ry={R} look={Q_LOOK} lean={lean} lift={lift} trace={trace} t={t} seed={1} arm={0.05 + 0.3 * Math.max(0, Math.sin(t * 2.4)) * (lean < 0.05 ? 1 : 0)} />
      {line > 0 && <Dots a={eye} b={hoof} k={line} />}
      {level > 0 && <Dots a={[eye[0] + 0.04, eye[1], eye[2]]} b={[eye[0] - 0.9, eye[1], eye[2]]} k={1} n={12} r={0.014} c={color.paper} />}
    </Shot>
  );
};

// 6 · the lean: as he finishes asking, the questioner tips forward, a dotted gaze line runs from his eye to the hoof,
//     and the hoof starts tapping. The lens moves in from the pair to the questioner.
const Lean: React.FC<PictureProps> = (pp) => {
  const {t, p} = pp; const c = useCue(pp);
  const lean = 0.2 * after(c('leaned'), 0.5);
  const go = c('tapped') + 0.05, tp = go > 0 ? tapping(go, 0.55) : {lift: 0, glow: 0, n: 0};
  const k = smooth(p);
  const at = frameOn(lerp3([0.55, 1.0, 0.2], [0.75, 1.15, 0.25], k), 6.2 - 1.0 * k, 0.6);
  near('questioner', at, [1.5, 1.2, 0.35], 0.6);
  return (
    <group>
      <DayLight />
      <TwoShot at={at} t={t} tap={tp.lift} glow={tp.glow} lean={lean} lift={0} line={after(c('watch'), 0.6)} n={tp.n} seed="d6-" trace={0} />
    </group>
  );
};

// 7 · the lift: close on the questioner's head with a faint eye-level line; on "lifted" his head lifts a hair (the
//     amber trace above it); on "Hans" cut close to the hoof: on "stopped" it swings back and stays planted.
const Lift: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  const stopAt = c('stopped');
  const tp = stopAt < -0.1 ? tapping(t, 0.55) : {lift: Math.max(0, tapping(t + stopAt, 0.55).lift * (1 - after(stopAt + 0.1, 0.3))), glow: tapping(t + stopAt, 0.55).glow * (1 - after(stopAt + 0.1, 0.3)), n: 0};
  const up = after(c('lifted'), 0.35);
  const trace = up * (1 - after(c('lifted') - 1.4, 1.2));
  const hoofShot = c('hans') >= 0;
  const eye = eyeOf(QP, R, 0.2, 0);
  const at = hoofShot ? frameOn([-0.95 + FOOT + 0.1, 0.45, HOOF[2]], 3.6, 0.6)
    : frameOn([eye[0] - 0.12, eye[1] + 0.02, eye[2]], 2.0 - 0.35 * smooth(t / 3), 0.6);
  near('head', at, hoofShot ? [-0.95 + HOOF[0], 0.3, HOOF[2]] : eye, 0.3);
  return (
    <group>
      <DayLight />
      <TwoShot at={at} t={t} tap={tp.lift} glow={tp.glow} lean={0.2 * (1 - 0.5 * up)} lift={0.22 * up} trace={trace} level={hoofShot ? 0 : 1} n={tp.n} seed="d7-" />
    </group>
  );
};

// 8 · everyone does it: three questioners in turn (the owner, a woman, a soldier) lean in and lift their heads the same
//     tiny way; the frame travels from one to the next; an amber trace glows on each head and fades.
const Cues: React.FC<PictureProps> = (pp) => {
  const {t, dur} = pp;
  const who = [LOOKS.owner, LOOKS.woman, LOOKS.officer];
  const tp = tapping(t, 0.6);
  const pos = (i: number): V3 => [0.4 + i * 0.6, 0, 0.1 + i * 0.45];
  const f = clamp01((t - 0.3) / (dur - 0.6)) * 2;
  const a = pos(Math.floor(Math.min(f, 1.999))), b = pos(Math.min(2, Math.floor(Math.min(f, 1.999)) + 1));
  const cur = lerp3(a, b, smooth(f - Math.floor(Math.min(f, 1.999))));
  const at = frameOn([cur[0] - 0.35, 1.45, cur[2]], 4.4, 0.6);
  near('questioners', at, [cur[0], 1.2, cur[2]], 0.5);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Crowd t={t} z={-3.4} n={7} spread={6} seed="c8" />
        <Horse p={[-1.1, 0, -0.2]} tap={tp.lift} glow={tp.glow} t={t} />
        {who.map((lk, i) => {
          const t0 = (i * dur) / 3.2 + 0.2, l = after(t - t0, 0.4) * (1 - after(t - t0 - 0.9, 0.4)), lf = after(t - t0 - 0.6, 0.25) * (1 - after(t - t0 - 1.3, 0.4));
          return <Person key={i} p={pos(i)} ry={R - 0.15 * i} look={lk} t={t} seed={i + 1} lean={0.22 * l} lift={0.2 * lf} trace={lf} idle={0.3} />;
        })}
      </Shot>
    </group>
  );
};

// 9 · blinders: close on Hans's head in big leather blinders; the questioner stands behind him, out of view; on
//     "hid" Hans strains his head round to find him; on "failed" cut to the hoof tapping on, every strike red.
const HEAD: V3 = [1.45, 2.0, 0.05]; // horse-local centre of the head (neck rotation as built)
const Blinders: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  const tp = tapping(t, 0.55);
  const strain = after(c('hid'), 0.5) * (0.3 + 0.22 * Math.sin(t * 2.6));
  const hoofShot = c('failed') >= 0;
  const hp: V3 = [-0.3, 0, 0];
  const at = hoofShot ? frameOn([hp[0] + FOOT + 0.1, 0.45, HOOF[2]], 3.6, 0.6)
    : frameOn(add3(hp, HEAD), 3.8 - 0.5 * smooth(t / 2.6), 0.6, 0.45);
  near('head', at, hoofShot ? [hp[0] + HOOF[0], 0.3, HOOF[2]] : add3(hp, HEAD), 0.45);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Crowd t={t} z={-3.2} n={6} spread={5} seed="c9" />
        <Horse p={hp} tap={tp.lift} glow={tp.glow} glowColor={hoofShot || tp.n >= 3 ? color.problem : color.signal} t={t} blinders turn={strain} />
        <Dust p={[hp[0] + HOOF[0], 0.02, HOOF[2]]} g={tp.glow} seed={`d9-${tp.n}`} />
        <Person p={[-0.15, 0, -0.85]} ry={0.1} look={LOOKS.pfungst} t={t} seed={2} lean={0.1} />
      </Shot>
    </group>
  );
};

// 10 · reading people: "Hans wasn't doing math": close on the questioner's head as it lifts and settles; on "reading"
//      cut to an extreme close-up of Hans's eye: the amber dotted line arrives from the man and lights in the eye.
const Reading: React.FC<PictureProps> = (pp) => {
  const {t} = pp; const c = useCue(pp);
  const lift = 0.14 * (0.5 + 0.5 * Math.sin(t * 2.6));
  const k = after(c('reading') - 0.1, 0.7);
  const eyeShot = c('reading') >= 0;
  const hp: V3 = [-0.95, 0, 0];
  const qp: V3 = [1.45, 0, 0.35], eye = eyeOf(qp, R, 0.12, lift);
  const horseEye: V3 = [hp[0] + 1.5, 2.06, 0.14];
  const at = eyeShot ? frameOn([horseEye[0] + 0.02, horseEye[1] - 0.02, horseEye[2]], 1.6 - 0.25 * smooth(c('reading') / 1.4), 0.55, 0.42)
    : frameOn([eye[0] - 0.3, eye[1] - 0.1, eye[2] - 0.1], 3.3 - 0.4 * smooth(t / 1.8), 0.6);
  near('eye', at, eyeShot ? horseEye : eye, 0.3);
  return (
    <group>
      <DayLight />
      <Shot at={at}>
        <Courtyard depth={-7} />
        <Crowd t={t} z={-3.4} n={8} spread={6} seed="c10" />
        <Horse p={hp} tap={0} t={t} nod={0.5} eyeGlow={eyeShot ? after(c('reading') - 0.5, 0.4) * (0.75 + 0.25 * Math.sin(t * 7)) : 0} />
        <Person p={qp} ry={R} look={Q_LOOK} lean={0.12} lift={lift} trace={eyeShot ? 0 : 0.6 + 0.4 * Math.sin(t * 2.6)} t={t} seed={1} />
        <Dots a={eye} b={horseEye} k={eyeShot ? k : 0} n={22} r={0.012} />
      </Shot>
    </group>
  );
};

// 11 · run blind: a modern lab; the tester takes notes across from the subject, a sealed envelope (the answer)
//      between them, closed the whole time and lit in the answer's blue; the lens moves in on the envelope.
const LabShot: React.FC<PictureProps> = (pp) => {
  const {t, p} = pp; const c = useCue(pp);
  const glow = after(c('know'), 0.5);
  const at = frameOn([0.05, 0.95, 0.05], 6.4 - 2.6 * smooth(p), 0.6);
  near('desk', at, [0, 0.9, 0], 1.2);
  return (
    <group>
      <DayLight k={0.9} />
      <Shot at={at}>
        <Lab t={t} />
        <Person p={[-1.0, 0, -0.1]} look={LAB_LOOKS.researcher} t={t} seed={4} lean={0.12 + 0.06 * Math.sin(t * 2)} arm={0.35 + 0.15 * Math.sin(t * 11)} lift={-0.12 + 0.1 * Math.max(0, Math.sin(t * 1.3))} idle={0.4} />
        <Person p={[1.0, 0, 0.1]} ry={R} look={LAB_LOOKS.subject} t={t} seed={5} lean={0.05 + 0.04 * Math.sin(t * 0.9)} lift={0.06 * Math.sin(t * 1.5)} arm={0.45 * Math.max(0, Math.sin(t * 1.7 + 1))} idle={0.8} />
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
