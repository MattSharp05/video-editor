// The video as data (Explainer Playbook ch 8): src/spec.json is checked against this schema by `npm run validate`,
// by the build, and again in Root's calculateMetadata, so an invalid spec never renders. Shapes live here;
// cross-checks that need the whole spec or the voice (ids, windows, text length, claim ids, words) live in
// check.ts. Never loosen this file to make a spec pass: fix the spec (or propose a studio change).
// Imported by webpack and by node (type stripping): keep it free of JSX and keep the `.ts` suffixes.
import {z} from 'zod';

/** Every scene family the studio knows (references/families.md). `built: false` = specified, not built yet:
 *  the validator refuses it until the component exists (a new family is a reviewed studio change). */
export const FAMILIES = {
  hook: {built: true, about: 'frame 0: the subject already moving, the claim in one line'},
  mechanism: {built: true, about: 'the cause acting on the thing, one link of the chain (a film-registered picture)'},
  number: {built: true, about: 'one number the narration stresses, optional comparison bars on a zero baseline'},
  comparison: {built: true, about: 'myth vs fact or before vs after, the answer takes the accent'},
  steps: {built: true, about: 'a process in 2-5 steps, each on its word'},
  place: {built: false, about: 'a real place on a map or globe (globe / terrain parts)'},
  object: {built: true, about: 'a three.js object showcase with labels on its parts'},
  signoff: {built: true, about: 'the brand wordmark with its signature and one closing line'},
} as const;
export type Family = keyof typeof FAMILIES;
export const FAMILY_IDS = Object.keys(FAMILIES) as Family[];

export const STYLE_PACKS = ['motion-graphics', 'editorial-collage', 'handmade-2d', 'luminous-3d', 'realistic-3d'] as const;
/** The only camera moves (Matthew, 2026-12-13, ch 4): a slow 1.05 -> 1.10 push, a pan, or none. */
export const CAMERA_MOVES = ['push', 'pan-left', 'pan-right', 'pan-up', 'pan-down', 'still'] as const;
export const COLOR_ROLES = ['ink', 'paper', 'muted', 'signal', 'second', 'problem'] as const;

export const MAX_SCENE_TEXT = 60; // characters of on-screen text per scene (house cap)
export const MIN_SCENE_S = 1.0;   // seconds
export const MAX_CARD_WORDS = 6;  // words per on-screen card (video-script check_script.py CARD_WORDS)

// ---- building blocks
const txt = z.string().min(1).max(MAX_SCENE_TEXT);
/** Anchored to a spoken word inside its scene; `at` (seconds, absolute) is written by `npm run retime`. */
const anchor = {
  word: z.string().min(1),
  nth: z.number().int().min(1).optional(),     // the nth time the phrase is said inside this scene
  offset: z.number().min(-0.5).max(0.5).optional(), // seconds from the word's start (keep within ±0.1 to pass sync)
  at: z.number().min(0).optional(),
};
export const Anchor = z.strictObject(anchor);
const claimId = z.string().regex(/^[A-Za-z0-9][A-Za-z0-9_.-]{0,31}$/, 'a claim id from research.json, e.g. "F03"');
/** An on-screen number: carries the claim id it comes from (ch 5) and lands on its word. */
export const Num = z.strictObject({
  text: z.string().min(1).max(24),          // as shown: "26 minutes", "1 in 4", "99%"
  value: z.number().optional(),             // for count-ups and bars
  claim: claimId,
  key: z.boolean().optional(),              // the hook's or payoff's number (held 1.5 s)
  ...anchor,
});
const label = z.strictObject({text: txt, x: z.number().min(0).max(1).optional(), y: z.number().min(0).max(1).optional(), ...anchor});
const role = z.enum(COLOR_ROLES);
const Obj = z.discriminatedUnion('kind', [
  z.strictObject({kind: z.literal('shape'), shape: z.enum(['gear', 'sphere', 'box', 'torus', 'capsule', 'cylinder', 'cone']), role: role.optional()}),
  // triangles: the model's triangle count (`node scripts/glb.mts public/models/x.glb` prints it; the validator reads the
  // real count when the file is there); at most 300k per object (layout.ts TRIANGLE_BUDGET, Matthew 2026-12-14)
  z.strictObject({kind: z.literal('glb'), src: z.string().regex(/^models\/.+\.glb$/, 'a file under public/models/'), scale: z.number().positive().optional(),
    triangles: z.number().int().positive(), role: role.optional()}),
]);

// ---- family props
const Props = {
  hook: z.strictObject({headline: txt, highlight: z.string().optional(), kicker: txt.optional(), num: Num.optional(),
    picture: z.string().optional(), object: Obj.optional()}),
  mechanism: z.strictObject({headline: txt.optional(), picture: z.string().min(1), labels: z.array(label).max(4).optional(), source: txt.optional()}),
  number: z.strictObject({headline: txt.optional(), picture: z.string().optional(), num: Num, label: txt.optional(), compare: z.strictObject({label: txt, num: Num}).optional(),
    source: txt.optional()}),
  comparison: z.strictObject({headline: txt.optional(),
    left: z.strictObject({label: txt, num: Num.optional(), ...anchor}),
    right: z.strictObject({label: txt, num: Num.optional(), ...anchor}),
    verdict: Anchor.optional()}),
  steps: z.strictObject({headline: txt, items: z.array(z.strictObject({text: txt, ...anchor})).min(2).max(5)}),
  place: z.strictObject({headline: txt, lat: z.number().min(-90).max(90), lon: z.number().min(-180).max(180), label: txt}),
  object: z.strictObject({headline: txt.optional(), object: Obj,
    labels: z.array(z.strictObject({text: txt, point: z.tuple([z.number(), z.number(), z.number()]), ...anchor})).max(3).optional(),
    spin: z.number().min(-45).max(45).optional()}),
  signoff: z.strictObject({line: txt, word: z.string().optional()}),
} satisfies Record<Family, z.ZodType>;

const sceneBase = {
  id: z.string().regex(/^[a-z0-9][a-z0-9-]*$/, 'lower-case letters, digits and dashes'),
  from: z.strictObject({word: z.string().min(1), nth: z.number().int().min(1).optional()}).optional(), // scene 2+ start on this word
  window: z.tuple([z.number().min(0), z.number().min(0)]).optional(), // seconds, written by `npm run retime`
  camera: z.enum(CAMERA_MOVES).default('push'),
  sensitive: z.boolean().optional(), // injury, grief, a medical moment: no sound effects
  whoosh: z.boolean().optional(),    // false: no wipe whoosh into this scene (its lead would fall in a sensitive scene or on a key word)
  hold: z.boolean().optional(),      // the picture is meant to stand still here (qa-facts `holds`: render.dead skips it)
  // cut: the picture hard-cuts to another shot on this cue (the-horse-that-did-math redo): qa-facts lists it as a cut
  cues: z.array(z.strictObject({id: z.string().min(1), what: z.string().min(1), cut: z.boolean().optional(), ...anchor})).optional(),
  sfx: z.array(z.strictObject({id: z.string().min(1), src: z.string().min(1), note: z.string().optional(),
    gain: z.number().optional(), ...anchor})).optional(),
};
const sc = <F extends Family>(f: F) => z.strictObject({...sceneBase, family: z.literal(f), props: Props[f]});
export const Scene = z.discriminatedUnion('family', [sc('hook'), sc('mechanism'), sc('number'), sc('comparison'), sc('steps'),
  sc('place'), sc('object'), sc('signoff')]);

export const SpecSchema = z.strictObject({
  version: z.literal(1),
  title: z.string().min(1),
  fps: z.literal(30),
  width: z.literal(1080),
  height: z.literal(1920),
  style: z.enum(STYLE_PACKS),
  brand: z.strictObject({name: z.string().optional(), kit_version: z.number().int().optional()}).nullable().optional(),
  target_s: z.number().positive().optional(),
  tail_s: z.number().min(0.3).max(3).default(1.0), // after the last word (qa timing.lastWord needs >= 0.3)
  captions: z.array(z.string().min(1)).min(1),     // hand-written sense units, [key] words, {shown=spoken} digits, checked against words.json
  // beds: whole-film sound under the voice; `music: true` marks the music bed (mix.py ducks it and writes it as
  // sound/work/stem_music.wav for qa.py mix.musicGap); `hold` spans below are still pictures on purpose
  beds: z.array(z.strictObject({id: z.string(), src: z.string(), note: z.string().optional(), gain: z.number().optional(), music: z.boolean().optional()})).optional(),
  kind: z.enum(['explainer', 'app-reel']).default('explainer'), // qa.py sfx density row
  draft: z.boolean().default(true),                              // false only for the render that is published (sfx-01..28 then fail)
  scenes: z.array(Scene).min(1),
});

export type Spec = z.infer<typeof SpecSchema>;
export type SceneSpec = Spec['scenes'][number];
export type NumSpec = z.infer<typeof Num>;
export type AnchorSpec = z.infer<typeof Anchor>;
export type PropsOf<F extends Family> = z.infer<(typeof Props)[F]>;
export type ObjSpec = z.infer<typeof Obj>;
