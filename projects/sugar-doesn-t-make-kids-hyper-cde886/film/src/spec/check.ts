// Everything computed from spec.json + words.json, shared by the film (Root, Film) and the node scripts
// (validate, retime, facts, stills): readable checks, the retime step, the timeline, the QA facts and sound cues,
// and the review-stills plan. Pure: no I/O, no JSX.
import {FAMILIES, FAMILY_IDS, MAX_CARD_WORDS, MAX_SCENE_TEXT, MIN_SCENE_S, SpecSchema, type SceneSpec, type Spec} from './schema.ts';
import {layoutProblems, triangleProblems} from './layout.ts';
import {captionSpans, findPhrase, type Word} from './words.ts';

export const WIPE_FRAMES = 15;  // the one brand wipe (ch 4)
export const WHOOSH_LEAD = 4;   // frames the wipe's whoosh starts before the cut
export const LEAD_S = 0.08;     // a scene starts this long before its first word (inside the pause)
export const CAPTION_LEAD = 0.12;

type Obj = Record<string, unknown>;
const isObj = (v: unknown): v is Obj => typeof v === 'object' && v !== null && !Array.isArray(v);

// ───────────────────────── anchors (anything with `word`)

export type AnchorRef = {obj: Obj & {word: string; nth?: number; offset?: number; at?: number}; path: string; kind: string; what: string};

/** Every anchored item of a scene: numbers, labels, items, sides, verdicts (props), cues and sfx. */
export const anchorsOf = (scene: SceneSpec, i: number): AnchorRef[] => {
  const out: AnchorRef[] = [];
  const walk = (v: unknown, path: string, key: string) => {
    if (Array.isArray(v)) return v.forEach((x, j) => walk(x, `${path}.${j}`, key));
    if (!isObj(v)) return;
    if (typeof v.word === 'string' && path !== `scenes.${i}.from`) {
      const kind = 'claim' in v ? 'number' : key;
      const what = (v.text as string) ?? (v.label as string) ?? (v.what as string) ?? (v.line as string) ?? key;
      out.push({obj: v as AnchorRef['obj'], path, kind, what: `${scene.id}: ${what}`});
    }
    for (const [k, x] of Object.entries(v)) if (k !== 'from') walk(x, `${path}.${k}`, k);
  };
  walk(scene.props, `scenes.${i}.props`, 'props');
  (scene.cues ?? []).forEach((c, j) => out.push({obj: c as AnchorRef['obj'], path: `scenes.${i}.cues.${j}`, kind: 'cue', what: `${scene.id}: ${c.what}`}));
  (scene.sfx ?? []).forEach((c, j) => out.push({obj: c as AnchorRef['obj'], path: `scenes.${i}.sfx.${j}`, kind: 'sfx', what: `${scene.id}: ${c.note ?? c.src}`}));
  return out;
};

const NOT_TEXT = new Set(['picture', 'src', 'word', 'claim', 'highlight', 'shape', 'kind', 'role', 'nth', 'offset', 'at', 'value', 'key', 'point', 'x', 'y', 'spin', 'scale']);
/** On-screen text of a scene: every string prop a viewer reads (numbers included), joined. */
export const sceneTexts = (scene: SceneSpec): {text: string; isNum: boolean; path: string}[] => {
  const out: {text: string; isNum: boolean; path: string}[] = [];
  const walk = (v: unknown, path: string, key: string, inNum: boolean) => {
    if (typeof v === 'string') { if (!NOT_TEXT.has(key)) out.push({text: v, isNum: inNum && key === 'text', path}); return; }
    if (Array.isArray(v)) return v.forEach((x, j) => walk(x, `${path}.${j}`, key, inNum));
    if (isObj(v)) for (const [k, x] of Object.entries(v)) walk(x, `${path}.${k}`, k, 'claim' in v);
  };
  walk(scene.props, 'props', 'props', false);
  return out;
};

// ───────────────────────── parse with readable messages

const at = (json: unknown, path: PropertyKey[]) => path.reduce<unknown>((v, k) => (v as Obj)?.[k as string], json);

export const parseSpec = (json: unknown): {spec?: Spec; problems: string[]} => {
  const problems: string[] = [];
  if (isObj(json) && Array.isArray(json.scenes)) {
    json.scenes.forEach((s, i) => {
      const f = isObj(s) ? s.family : undefined;
      if (typeof f !== 'string' || !(FAMILY_IDS as string[]).includes(f))
        problems.push(`scenes.${i}.family: unknown family "${String(f)}" (known: ${FAMILY_IDS.join(', ')}; a new family is a studio change, references/families.md)`);
      else if (!FAMILIES[f as keyof typeof FAMILIES].built)
        problems.push(`scenes.${i}.family: "${f}" is specified but not built yet (references/families.md); use a built family`);
    });
  }
  const r = SpecSchema.safeParse(json);
  if (!r.success) {
    for (const iss of r.error.issues) {
      const p = iss.path.join('.') || '(root)';
      if (/^scenes\.\d+(\.family)?$/.test(p) && problems.some((x) => x.startsWith(p))) continue; // already said it better
      if (problems.some((x) => x.startsWith(`${iss.path.slice(0, 2).join('.')}.family`))) continue;
      const v = at(json, iss.path);
      let msg = iss.message;
      if (iss.code === 'too_big' && typeof v === 'string') msg = `${v.length} characters, max ${String((iss as {maximum?: unknown}).maximum)} ("${v.slice(0, 40)}…")`;
      else if (iss.code === 'invalid_type' && v === undefined) msg = 'missing';
      else if (iss.code === 'unrecognized_keys') msg = `unknown field(s) ${(iss as {keys?: string[]}).keys?.join(', ')}`;
      problems.push(`${p}: ${msg}`);
    }
    return {problems};
  }
  return {spec: r.data, problems};
};

// ───────────────────────── retime: scene windows and anchor times from the voice

/** Writes every scene's window and every anchor's `at` from words.json. Scene boundaries sit in the pause before
 *  the scene's first word, never inside a word; the last scene ends tail_s after the last word. */
export const retime = (spec: Spec, words: Word[]): {spec: Spec; problems: string[]} => {
  const problems: string[] = [];
  const out = JSON.parse(JSON.stringify(spec)) as Spec;
  if (!words.length) return {spec: out, problems: ['words.json is empty']};
  const startIdx: number[] = [];
  out.scenes.forEach((s, i) => {
    if (i === 0) { startIdx.push(0); return; }
    if (!s.from) { problems.push(`scenes.${i}.from: missing (the word scene "${s.id}" starts on)`); startIdx.push(startIdx[i - 1]); return; }
    const hits = findPhrase(words, s.from.word, startIdx[i - 1] + 1);
    const k = s.from.nth ? hits[s.from.nth - 1] : hits[0];
    if (k === undefined) problems.push(`scenes.${i}.from: "${s.from.word}" is not said after scene "${out.scenes[i - 1].id}" starts`);
    startIdx.push(k ?? startIdx[i - 1]);
  });
  const bound = (k: number) => {
    if (k === 0) return 0;
    const prevEnd = words[k - 1].e, s = words[k].s;
    const b = s - LEAD_S;
    return Math.round((b >= prevEnd ? b : (prevEnd + s) / 2) * 1000) / 1000;
  };
  const end = Math.round((words[words.length - 1].e + (out.tail_s ?? 1)) * 1000) / 1000;
  out.scenes.forEach((s, i) => {
    s.window = [bound(startIdx[i]), i + 1 < out.scenes.length ? bound(startIdx[i + 1]) : end];
    const lo = startIdx[i], hi = i + 1 < out.scenes.length ? startIdx[i + 1] : words.length;
    for (const a of anchorsOf(s, i)) {
      const hits = findPhrase(words, a.obj.word, lo, hi);
      const k = a.obj.nth ? hits[a.obj.nth - 1] : hits[0];
      if (k === undefined) { problems.push(`${a.path}: "${a.obj.word}" is not said inside scene "${s.id}"`); continue; }
      if (!a.obj.nth && hits.length > 1) problems.push(`${a.path}: "${a.obj.word}" is said ${hits.length} times in scene "${s.id}"; add "nth"`);
      a.obj.at = Math.round((words[k].s + (a.obj.offset ?? 0)) * 1000) / 1000;
    }
  });
  return {spec: out, problems};
};

// ───────────────────────── timeline

export type SceneTime = {id: string; family: string; i: number; s: number; e: number; from: number; to: number};
export type Timeline = {fps: number; scenes: SceneTime[]; cuts: number[]; total: number; total_s: number};

export const timeline = (spec: Spec): Timeline => {
  const fps = spec.fps;
  const scenes = spec.scenes.map((s, i) => {
    const [a, b] = s.window ?? [0, 0];
    return {id: s.id, family: s.family, i, s: a, e: b, from: Math.round(a * fps), to: Math.round(b * fps)};
  });
  const total = scenes.length ? scenes[scenes.length - 1].to : 0;
  return {fps, scenes, cuts: scenes.slice(1).map((s) => s.s), total, total_s: total / fps};
};

// ───────────────────────── the whole check

export type Research = {claims?: {id: string}[]; excluded?: ({id?: string} | string)[]} | {id: string}[];
export type CheckResult = {ok: boolean; problems: string[]; warnings: string[]; spec?: Spec; tl?: Timeline};

/** Words on a card, counted like video-script's check_script.py (tokens with a letter or digit). */
export const cardWords = (text: string) => text.split(/\s+/).filter((w) => /[A-Za-z0-9]/.test(w)).length;

/** opts.glbTriangles: real triangle counts by spec `src`, read from the .glb files by the node scripts (glb.mts). */
export const checkSpec = (json: unknown, opts: {words?: Word[]; research?: Research | null; glbTriangles?: Record<string, number>} = {}): CheckResult => {
  const {spec, problems} = parseSpec(json);
  const warnings: string[] = [];
  if (!spec) return {ok: false, problems, warnings};
  const ids = new Set<string>();
  spec.scenes.forEach((s, i) => {
    const p = `scenes.${i}`;
    if (ids.has(s.id)) problems.push(`${p}.id: scene ids must be unique ("${s.id}" twice)`);
    ids.add(s.id);
    if (i > 0 && !s.from) problems.push(`${p}.from: missing (the word scene "${s.id}" starts on)`);
    // text: <= 60 characters per scene; digits only inside numbers (which carry claim ids)
    const texts = sceneTexts(s);
    const len = texts.reduce((n, t) => n + t.text.length, 0);
    if (len > MAX_SCENE_TEXT) problems.push(`${p}: ${len} characters of on-screen text, max ${MAX_SCENE_TEXT} (${texts.map((t) => `"${t.text}"`).join(' + ')})`);
    for (const t of texts) if (!t.isNum && /\d/.test(t.text))
      problems.push(`${p}.${t.path}: "${t.text}" has a digit outside a number; put the number in a {text, claim, word} entry`);
    // cards: every on-screen text is read in a glance (video-script: six words or fewer)
    for (const t of texts) if (cardWords(t.text) > MAX_CARD_WORDS)
      problems.push(`${p}.${t.path}: card "${t.text}" is ${cardWords(t.text)} words, max ${MAX_CARD_WORDS}`);
    const props = s.props as Obj;
    if (typeof props.highlight === 'string' && typeof props.headline === 'string' && !props.headline.includes(props.highlight))
      problems.push(`${p}.props.highlight: "${props.highlight}" is not part of the headline`);
    const aIds = new Set<string>();
    for (const a of anchorsOf(s, i)) {
      const id = (a.obj as {id?: string}).id;
      if (id && (a.kind === 'cue' || a.kind === 'sfx')) {
        if (aIds.has(id)) problems.push(`${a.path}.id: "${id}" twice in scene "${s.id}"`);
        aIds.add(id);
      }
    }
  });
  // frame 0: the film opens on a hook scene, whose headline (the hook card) is arriving at t = 0 (hook-types frame-0 rules)
  if (spec.scenes[0].family !== 'hook')
    problems.push(`scenes.0: the film opens on a "${spec.scenes[0].family}" scene; scene 1 must be a hook, whose headline is the hook card on screen at t = 0`);
  // positions against the bands, the camera against the objects, triangles against the budget (layout.ts)
  problems.push(...triangleProblems(spec, opts.glbTriangles));
  // windows: present, contiguous from 0, each >= 1 s; anchors inside their scene
  const missing = spec.scenes.filter((s) => !s.window).map((s) => s.id);
  if (missing.length) problems.push(`scenes ${missing.join(', ')}: no window; run \`npm run retime\` (windows come from words.json)`);
  else {
    spec.scenes.forEach((s, i) => {
      const [a, b] = s.window!;
      if (i === 0 && a !== 0) problems.push(`scenes.0.window: starts at ${a}s; the first scene starts at 0`);
      if (i > 0 && Math.abs(a - spec.scenes[i - 1].window![1]) > 1e-6) problems.push(`scenes.${i}.window: starts at ${a}s but "${spec.scenes[i - 1].id}" ends at ${spec.scenes[i - 1].window![1]}s (windows must touch)`);
      if (b - a < MIN_SCENE_S - 1e-6) problems.push(`scenes.${i}.window: "${s.id}" lasts ${(b - a).toFixed(2)}s, min ${MIN_SCENE_S}s`);
      for (const r of anchorsOf(s, i)) {
        if (r.obj.at === undefined) problems.push(`${r.path}: no time yet; run \`npm run retime\``);
        else if (r.obj.at < a - 0.5 || r.obj.at > b) problems.push(`${r.path}: at ${r.obj.at}s is outside scene "${s.id}" (${a}-${b}s)`);
      }
    });
  }
  // the voice: windows and anchor times must be what retime gives; captions must be what was said
  if (opts.words) {
    const W = opts.words;
    const rt = retime(spec, W);
    problems.push(...rt.problems);
    if (!rt.problems.length && !missing.length) {
      const stale: string[] = [];
      rt.spec.scenes.forEach((s, i) => {
        const o = spec.scenes[i];
        if (Math.abs(s.window![0] - o.window![0]) > 0.002 || Math.abs(s.window![1] - o.window![1]) > 0.002) stale.push(`window of "${s.id}"`);
        const A = anchorsOf(s, i), B = anchorsOf(o, i);
        A.forEach((x, j) => { if (Math.abs((x.obj.at ?? 0) - (B[j].obj.at ?? -9)) > 0.002) stale.push(B[j].path); });
      });
      if (stale.length) problems.push(`stale times (${stale.slice(0, 4).join(', ')}${stale.length > 4 ? ', …' : ''}); run \`npm run retime\``);
    }
    const cap = captionSpans(W, spec.captions);
    if (cap.error) problems.push(`captions: ${cap.error}`);
    // a "~" caption (not drawn: the hook card carries it) must be spoken inside scene 1 (local change, sugar film)
    else cap.spans.forEach(([, b], j) => {
      if (spec.captions[j].startsWith('~') && W[b].e > (spec.scenes[0].window?.[1] ?? 0) + 1e-6)
        problems.push(`captions.${j}: "~" (hidden under the hook card) only for lines spoken inside scene 1`);
    });
    const end = spec.scenes[spec.scenes.length - 1].window?.[1];
    if (end !== undefined && W.length && end - W[W.length - 1].e < 0.3) problems.push(`the film ends ${(end - W[W.length - 1].e).toFixed(2)}s after the last word; needs >= 0.3s (never cut the voice)`);
  } else warnings.push('no words.json: windows and captions not checked against the voice');
  // claim ids: every on-screen number cites a claim in research.json (ch 5)
  const nums = spec.scenes.flatMap((s, i) => anchorsOf(s, i).filter((a) => a.kind === 'number'));
  if (opts.research) {
    const r = opts.research;
    const list = Array.isArray(r) ? r : r.claims ?? [];
    const known = new Set(list.map((c) => c.id));
    const excl = new Set((Array.isArray(r) ? [] : r.excluded ?? []).map((x) => (typeof x === 'string' ? x : x.id)));
    for (const n of nums) {
      const id = (n.obj as {claim?: string}).claim!;
      if (excl.has(id)) problems.push(`${n.path}.claim: "${id}" is on research.json's excluded list`);
      else if (!known.has(id)) problems.push(`${n.path}.claim: "${id}" is not a claim in research.json`);
    }
  } else if (nums.length) warnings.push(`no research.json: ${nums.length} claim id(s) not checked against research`);
  if (spec.target_s && !missing.length) {
    const tot = spec.scenes[spec.scenes.length - 1].window![1];
    if (Math.abs(tot - spec.target_s) / spec.target_s > 0.15) warnings.push(`length ${tot.toFixed(1)}s is more than 15% off the target ${spec.target_s}s`);
  }
  if (!missing.length) problems.push(...layoutProblems(spec));
  const ok = problems.length === 0;
  return {ok, problems, warnings, spec, tl: ok ? timeline(spec) : undefined};
};

export const report = (file: string, r: CheckResult) => {
  if (!r.ok) return `✗ ${file} has ${r.problems.length} problem(s):\n${r.problems.map((p) => `  - ${p}`).join('\n')}`;
  const tl = r.tl!;
  return `✓ ${file} is valid: ${tl.scenes.length} scenes, ${tl.total} frames (${tl.total_s.toFixed(1)}s), ${tl.cuts.length} wipe(s)` +
    (r.warnings.length ? `\n${r.warnings.map((w) => `  ! ${w}`).join('\n')}` : '');
};

// ───────────────────────── QA facts and sound cues (qa.py --stage render reads both)

export const buildFacts = (spec: Spec, words: Word[], opts: {whoosh: string; whooshGain?: number}) => {
  const tl = timeline(spec);
  const fps = spec.fps;
  const all = spec.scenes.flatMap((s, i) => anchorsOf(s, i).map((a) => ({...a, i})));
  const visible = all.filter((a) => a.kind !== 'sfx' && a.obj.at !== undefined);
  const times = [...visible.map((a) => a.obj.at!), ...tl.cuts].sort((a, b) => a - b);
  const r3 = (x: number) => Math.round(x * 1000) / 1000;
  const numbers = visible.filter((a) => a.kind === 'number').map((a) => {
    const t = a.obj.at!;
    const next = times.find((x) => x > t + 1e-6) ?? tl.total_s;
    return {text: (a.obj as {text?: string}).text, in: r3(t), next: r3(next), key: Boolean((a.obj as {key?: boolean}).key), scene: spec.scenes[a.i].id};
  });
  const keyed = visible.map((a) => ({at: r3(a.obj.at!), word: a.obj.word, after: r3(Math.max(0, a.obj.at! - (a.obj.offset ?? 0) - 0.05)), what: a.what}));
  // labels: every other anchored text (labels, steps, sides) with when it lands and when the next element arrives
  const labels = visible.filter((a) => a.kind !== 'number' && a.kind !== 'cue').flatMap((a) => {
    const o = a.obj as {text?: string; label?: string};
    const text = o.text ?? o.label;
    if (!text) return [];
    const t = a.obj.at!;
    return [{text, in: r3(t), next: r3(times.find((x) => x > t + 1e-6) ?? tl.total_s), scene: spec.scenes[a.i].id}];
  });
  // key spoken words: the word every number, label and keyed cue lands on (qa.py sound.keyWords keeps one-shots off them)
  const key_words = visible.map((a) => ({word: a.obj.word, after: r3(Math.max(0, a.obj.at! - (a.obj.offset ?? 0) - 0.05)), what: a.what}));
  const holds = tl.scenes.filter((s) => spec.scenes[s.i].hold).map((s) => [s.s, s.e]);
  const cap = captionSpans(words, spec.captions);
  const captions = cap.spans.flatMap(([a, b], j) => {
    if (spec.captions[j].startsWith('~')) return [];   // not drawn (hook card carries it)
    const next = cap.spans[j + 1];
    return [{in: r3(Math.max(0, words[a].s - CAPTION_LEAD)), out: r3(next ? words[next[0]].s - CAPTION_LEAD : Math.min(tl.total_s, words[b].e + 0.9)),
      text: spec.captions[j].replace(/\|[a-z]+\]/g, ']').replace(/[[\]]/g, '')}];
  });
  const sensitive = tl.scenes.filter((s) => spec.scenes[s.i].sensitive).map((s) => [s.s, s.e]);
  const qaFacts = {
    _doc: 'Written by scripts/facts.mts from src/spec.json + src/words.json on every build; do not edit (qa.py --stage render reads it).',
    fps, total_s: r3(tl.total_s), cuts: tl.cuts.map(r3), numbers, labels, keyed, key_words, captions, sensitive, holds,
    kind: spec.kind ?? 'explainer', draft: spec.draft ?? true,
    scenes: tl.scenes.map((s) => ({id: s.id, family: s.family, window: [s.s, s.e]})),
    wipes: tl.cuts.map((c) => ({at: r3(c), frames: WIPE_FRAMES})),
    text: spec.scenes.map((s) => ({scene: s.id, chars: sceneTexts(s).reduce((n, x) => n + x.text.length, 0), max: MAX_SCENE_TEXT})),
  };
  type Cue = {t: number; src: string; note: string; word?: string; after?: number; bed?: boolean; music?: boolean; gain?: number; gen?: string; scene?: string};
  const cues: Cue[] = [];
  for (const b of spec.beds ?? []) cues.push({t: 0, src: b.src, note: b.note ?? `${b.id} bed (whole film)`, bed: true, gain: b.gain, ...(b.music ? {music: true} : {})});
  tl.scenes.slice(1).forEach((s) => cues.push({t: r3(s.s - WHOOSH_LEAD / fps), src: opts.whoosh, note: `brand wipe whoosh into ${s.id}`, gain: opts.whooshGain, gen: 'wipe', scene: s.id}));
  for (const a of all.filter((x) => x.kind === 'sfx' && x.obj.at !== undefined)) {
    const o = a.obj as unknown as {src: string; note?: string; gain?: number; id: string};
    cues.push({t: r3(a.obj.at!), src: o.src, note: o.note ?? o.id, word: a.obj.word, after: r3(Math.max(0, a.obj.at! - (a.obj.offset ?? 0) - 0.05)), gain: o.gain, scene: spec.scenes[a.i].id});
  }
  cues.sort((a, b) => a.t - b.t);
  return {qaFacts, cues: cues.map((c) => Object.fromEntries(Object.entries(c).filter(([, v]) => v !== undefined)))};
};

// ───────────────────────── review stills at fixed points (ch 7 §7.11 layer 6, ch 9)

export type Still = {frame: number; t_s: number; caption: string};
/** Frame 0, every scene's midpoint, each text change (a scene's text in after its wipe, each anchored element once it
 *  has landed), and 30 frames before the end; deduplicated within 5 frames, at most 40 (contracts.md). */
export const stillsPlan = (spec: Spec): Still[] => {
  const tl = timeline(spec), fps = spec.fps;
  const raw: Still[] = [{frame: 0, t_s: 0, caption: 'frame 0'}];
  tl.scenes.forEach((s) => {
    raw.push({frame: s.from + 45, t_s: 0, caption: `${s.id}: text settled after the wipe`}); // staggered words land in ~1.5 s
    raw.push({frame: Math.round((s.from + s.to) / 2), t_s: 0, caption: `${s.id}: midpoint`});
    const vis = anchorsOf(spec.scenes[s.i], s.i).filter((a) => a.kind !== 'sfx' && a.kind !== 'cue' && a.obj.at !== undefined);
    const starts = vis.map((a) => Math.round(a.obj.at! * fps));
    for (const a of vis) {
      // after a slow (24-frame) build; if another element starts arriving just before that frame, wait for it to land
      let f = Math.round(a.obj.at! * fps) + 24;
      for (let n = 0; n < 3; n++) { const o = starts.find((x) => x > f - 24 && x <= f && x > Math.round(a.obj.at! * fps)); if (o === undefined) break; f = o + 24; }
      raw.push({frame: Math.min(f, s.to - 2), t_s: 0, caption: `${a.what} landed`});
    }
  });
  raw.push({frame: tl.total - 30, t_s: 0, caption: '30 frames before the end'});
  const out: Still[] = [];
  for (const r of raw.filter((x) => x.frame >= 0 && x.frame < tl.total).sort((a, b) => a.frame - b.frame)) {
    const prev = out[out.length - 1];
    if (prev && r.frame - prev.frame < 5) { if (r.caption === '30 frames before the end') prev.caption += ' · 30 frames before the end'; continue; }
    out.push({...r, t_s: Math.round((r.frame / fps) * 100) / 100});
  }
  if (out.length > 40) { const keep = out.filter((x, j) => j === 0 || j === out.length - 1 || x.caption.includes('midpoint')); return keep.slice(0, 40); }
  return out;
};
