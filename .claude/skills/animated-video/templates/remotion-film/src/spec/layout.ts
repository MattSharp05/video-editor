// Where things sit on the canvas, checked against the bands (tokens `bands`: captions y 250-470; the lead and every
// card, label and number inside x 60-1020, y 520-1500) and, for 3D objects, the camera's clearance and the triangle
// budget. Pure (no I/O, no JSX, no three): imported by check.ts (node + the film's calculateMetadata) and by the
// families, so the film draws with the same numbers the validator checks.
import {bands, canvas, layout, safe, space, type} from '../brand/tokens.ts';
import {NEAR, STAGE_CAM, clearance, move3d, screenOf, type Move} from '../kit/move.ts';
import type {SceneSpec, Spec} from './schema.ts';

type V3 = [number, number, number];
export type Box = {name: string; left: number; right: number; top: number; bottom: number};

/** Triangles per 3D object (Matthew, 2026-12-14: one budget, the same as HeroModel.tsx and sourcing.md). */
export const TRIANGLE_BUDGET = 300_000;

/** Bounding-sphere radius (about the object's origin) of each procedural shape, in object units, from
 *  src/families/objects.tsx shapeGeometry(); scripts/test-3d.mts measures the real geometry against this table. */
export const SHAPE_RADIUS: Record<string, number> = {gear: 0.95, sphere: 0.9, box: 1.13, torus: 0.96, capsule: 0.9, cylinder: 0.99, cone: 1.1};
/** Triangles of each procedural shape (measured by test-3d.mts; all far under the budget). */
export const SHAPE_TRIANGLES: Record<string, number> = {gear: 1152, sphere: 6016, box: 972, torus: 6144, capsule: 1600, cylinder: 256, cone: 128};
/** useGlb() centres a model and scales its largest side to 2 units: its bounding sphere is at most sqrt(3). */
export const GLB_RADIUS = Math.sqrt(3);

/** Where each family puts its object (objects.tsx Object3D): height, scale, and the fixed forward tilt (rad). */
export const OBJECT_PLACE = {hook: {y: 1.2, scale: 1, tilt: 0.25}, object: {y: 1.2, scale: 1.3, tilt: 0.25}} as const;
/** The object's turn (radians) at scene progress p: hook 25 degrees over the scene, object `spin` (default 20). */
export const objectTurn = (family: 'hook' | 'object', p: number, spin?: number) =>
  family === 'hook' ? ((25 * p - 12) * Math.PI) / 180 : (((spin ?? 20) * (p - 0.5)) * Math.PI) / 180;
/** A point given in object units, turned, tilted, scaled and placed as Object3D draws it (three's Euler XYZ:
 *  the Y turn first, then the X tilt). */
export const objectPoint = (pt: V3, turn: number, place: {y: number; scale: number; tilt: number}): V3 => {
  const [x, y, z] = pt, c = Math.cos(turn), s = Math.sin(turn);
  const x1 = x * c + z * s, z1 = -x * s + z * c;                       // about Y
  const ct = Math.cos(place.tilt), st = Math.sin(place.tilt);
  const y2 = y * ct - z1 * st, z2 = y * st + z1 * ct;                  // about X
  return [x1 * place.scale, y2 * place.scale + place.y, z2 * place.scale];
};

/** The hook's kicker sits at the top of the lead band; the headline moves down under it. */
export const KICKER_TOP = layout.headlineY;
export const headlineTop = (kicker: boolean) => (kicker ? layout.headlineY + Math.round(type.label * 1.3) + space(1) : layout.headlineY);
/** Label text box beside an object's label dot (object.tsx): the connector runs space(10), the box starts space(2) on. */
export const LABEL_GAP = space(10);
const textW = (text: string, size: number) => text.length * size * 0.55 + space(4);

/** The template's fixed anchors as boxes (the families draw at exactly these). */
export const fixedBoxes = (): Box[] => {
  const left = safe.left, right = canvas.width - safe.right;
  return [
    {name: 'captions', left: space(9), right: canvas.width - space(9), top: layout.captionTop, bottom: layout.captionTop + layout.captionHeight},
    {name: 'kicker', left, right, top: KICKER_TOP, bottom: KICKER_TOP + type.label * 1.1},
    {name: 'headline', left, right, top: layout.headlineY, bottom: layout.headlineY + type.h1 * 1.08},
    {name: 'headline under a kicker', left, right, top: headlineTop(true), bottom: headlineTop(true) + type.h1 * 1.08},
    {name: 'stage', left, right, top: layout.stageTop, bottom: layout.stageBottom},
    {name: 'source line', left, right, top: layout.sourceY, bottom: layout.sourceY + type.small * 1.1},
  ];
};

const inLead = (b: Box) => b.left >= bands.lead.left - 0.5 && b.right <= bands.lead.right + 0.5 && b.top >= bands.lead.top - 0.5 && b.bottom <= bands.lead.bottom + 0.5;
const inCaption = (b: Box) => b.top >= bands.caption.top - 0.5 && b.bottom <= bands.caption.bottom + 0.5;
const px = (b: Box) => `x ${Math.round(b.left)}-${Math.round(b.right)}, y ${Math.round(b.top)}-${Math.round(b.bottom)}`;
const LEAD = `the lead band (x ${bands.lead.left}-${bands.lead.right}, y ${bands.lead.top}-${bands.lead.bottom})`;

/** Problems with the fixed anchors (a template or token change that moved something out of its band). */
export const fixedProblems = (): string[] => fixedBoxes().flatMap((b) =>
  b.name === 'captions'
    ? inCaption(b) ? [] : [`layout: captions at ${px(b)} are outside the caption band (y ${bands.caption.top}-${bands.caption.bottom})`]
    : inLead(b) ? [] : [`layout: ${b.name} at ${px(b)} is outside ${LEAD}`]);

type ObjLike = {kind: 'shape'; shape: string} | {kind: 'glb'; src: string; scale?: number; triangles?: number};
/** Bounding radius of an object in world units as a family places it. */
export const objectRadius = (o: ObjLike, place: {scale: number}) =>
  (o.kind === 'shape' ? SHAPE_RADIUS[o.shape] ?? GLB_RADIUS : GLB_RADIUS * (o.scale ?? 1)) * place.scale;

const SAMPLES = 21;
/** Per scene: the object's bounding sphere clear of the camera (+ near plane) and inside the lead band at every
 *  sampled point of the scene's move; object labels inside the lead band from the moment they land; mechanism
 *  labels inside the lead band; on-screen positions never in the caption band. */
export const sceneLayoutProblems = (scene: SceneSpec, i: number): string[] => {
  const out: string[] = [];
  const P = `scenes.${i}`;
  const props = scene.props as Record<string, unknown>;
  const fam = scene.family;
  const win = scene.window;
  if (fam === 'mechanism') {
    const st = {left: safe.left, top: layout.stageTop, width: canvas.width - safe.left - safe.right, height: layout.stageBottom - layout.stageTop};
    ((props.labels as {text: string; x?: number; y?: number}[] | undefined) ?? []).forEach((l, j) => {
      const cx = st.left + st.width * (l.x ?? 0.5), cy = st.top + st.height * (l.y ?? 0.85), w = textW(l.text, type.label);
      const b = {name: '', left: cx - w / 2, right: cx + w / 2, top: cy - type.label * 0.6, bottom: cy + type.label * 0.6};
      if (!inLead(b)) out.push(`${P}.props.labels.${j}: "${l.text}" sits at ${px(b)}, outside ${LEAD}`);
    });
  }
  const obj = (fam === 'hook' || fam === 'object') ? (props.object as ObjLike | undefined) : undefined;
  if (!obj) return out;
  const place = OBJECT_PLACE[fam as 'hook' | 'object'];
  const R = objectRadius(obj, place);
  const center: V3 = [0, place.y, 0];
  let camBad = '', leadBad = '';
  for (let k = 0; k < SAMPLES; k++) {
    const p = k / (SAMPLES - 1);
    const cam = move3d(scene.camera as Move, p, STAGE_CAM);
    const c = clearance(cam, center, R);
    if (c <= 0 && !camBad) camBad = `${P}: the camera is ${c < -NEAR ? 'inside' : 'within the near plane of'} the ${obj.kind === 'shape' ? obj.shape : obj.src} (bounding radius ${R.toFixed(2)}) at ${Math.round(p * 100)}% of the ${scene.camera}; clearance ${c.toFixed(2)} (needs > 0: distance > radius + near plane)`;
    const s = screenOf(cam, center);
    const r = R * s.scale;
    const b = {name: '', left: s.x - r, right: s.x + r, top: s.y - r, bottom: s.y + r};
    // the lead must stay readable: its centre in the band, and at least ~half of it vertically inside (a sphere bound is generous)
    const visible = Math.min(b.bottom, bands.lead.bottom) - Math.max(b.top, bands.lead.top);
    if ((s.behind || s.y < bands.lead.top || s.y > bands.lead.bottom || visible < r) && !leadBad)
      leadBad = `${P}: the ${fam} object leaves ${LEAD} at ${Math.round(p * 100)}% of the ${scene.camera} (centre y ${Math.round(s.y)}, radius ${Math.round(r)} px)`;
  }
  if (camBad) out.push(camBad);
  if (leadBad) out.push(leadBad);
  if (fam === 'object') {
    const spin = props.spin as number | undefined;
    ((props.labels as {text: string; point: V3; at?: number}[] | undefined) ?? []).forEach((l, j) => {
      const p0 = win && l.at !== undefined ? Math.min(1, Math.max(0, (l.at - win[0]) / Math.max(1e-6, win[1] - win[0]))) : 0;
      for (let k = 0; k <= 10; k++) {
        const p = p0 + ((1 - p0) * k) / 10;
        const cam = move3d(scene.camera as Move, p, STAGE_CAM);
        const s = screenOf(cam, objectPoint(l.point, objectTurn('object', p, spin), place));
        const w = textW(l.text, type.label), right = s.x < canvas.width / 2;
        const lx = right ? s.x + LABEL_GAP : s.x - LABEL_GAP;
        const b = {name: '', left: Math.min(s.x, right ? lx : lx - space(2) - w), right: Math.max(s.x, right ? lx + space(2) + w : lx),
          top: s.y - type.label * 0.7, bottom: s.y + type.label * 0.7};
        if (s.behind || !inLead(b)) {
          out.push(`${P}.props.labels.${j}: "${l.text}" at ${px(b)} (${Math.round(p * 100)}% of the scene) is outside ${LEAD}${b.top < bands.caption.bottom ? ', in the caption band' : ''}`);
          break;
        }
      }
    });
  }
  return out;
};

/** Every 3D object declares its triangles (glb) or has a known count (shapes); each <= TRIANGLE_BUDGET. `real`
 *  holds counts read from the .glb files (node only: scripts/glb.mts), which must match the declared count. */
export const triangleProblems = (spec: Spec, real: Record<string, number> = {}): string[] => {
  const out: string[] = [];
  spec.scenes.forEach((s, i) => {
    const o = (s.props as Record<string, unknown>).object as ObjLike | undefined;
    if (!o) return;
    const p = `scenes.${i}.props.object`;
    const n = o.kind === 'shape' ? SHAPE_TRIANGLES[o.shape] : o.triangles;
    if (n !== undefined && n > TRIANGLE_BUDGET) out.push(`${p}.triangles: ${n} triangles, over the ${TRIANGLE_BUDGET} budget per object (decimate; HeroModel.tsx and sourcing.md use the same number)`);
    if (o.kind === 'glb' && real[o.src] !== undefined) {
      const r = real[o.src];
      if (r > TRIANGLE_BUDGET && !(n !== undefined && n > TRIANGLE_BUDGET)) out.push(`${p}: public/${o.src} has ${r} triangles, over the ${TRIANGLE_BUDGET} budget per object`);
      if (n !== undefined && Math.abs(r - n) > Math.max(1, n * 0.01)) out.push(`${p}.triangles: declares ${n}, public/${o.src} has ${r}; write the real count`);
    }
  });
  return out;
};

/** All layout problems of a spec (fixed anchors + every scene). */
export const layoutProblems = (spec: Spec): string[] => [...fixedProblems(), ...spec.scenes.flatMap((s, i) => sceneLayoutProblems(s, i))];
