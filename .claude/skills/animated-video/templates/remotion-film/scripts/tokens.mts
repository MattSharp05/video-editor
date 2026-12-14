// Generates src/brand/tokens.ts (and the font files in public/fonts) from the video's brand kit over the style
// pack's defaults (Explainer Playbook ch 4: brand over style). The pack sets the technique; the brand's colours,
// typefaces, signature and never-list win. With no brand kit (src/brand.json missing or empty), the pack's own
// palette and typefaces are used.
//   node scripts/tokens.mts            (part of `npm run build`)
// Inputs: src/spec.json (`style`), src/brand.json (Broadcast's `video.brand`: {name, promise, kit, kit_version}; a
// bare kit also works), the pack's tokens.json (STYLE_DIR, else found by walking up to .claude/skills/animated-video).
import {existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync, copyFileSync, readdirSync} from 'node:fs';
import {dirname, join, resolve} from 'node:path';
import {execFileSync} from 'node:child_process';
import {tmpdir} from 'node:os';

const root = resolve(dirname(new URL(import.meta.url).pathname), '..');
const read = (p: string) => JSON.parse(readFileSync(p, 'utf8'));
const ROLES = ['ink', 'paper', 'muted', 'signal', 'second', 'problem'] as const;
const TEXT = ['paper', 'muted', 'signal'], GRAPHIC = ['second', 'problem'];
// Broadcast's open-licence list (src/lib/domain/brand-kit.ts TYPEFACES); files come from Fontsource (OFL).
const TYPEFACES = ['Space Grotesk', 'Inter', 'Inter Tight', 'Manrope', 'DM Sans', 'IBM Plex Sans', 'Archivo', 'Sora', 'Outfit',
  'Plus Jakarta Sans', 'Work Sans', 'Lexend', 'Fraunces', 'Playfair Display', 'Source Serif 4', 'JetBrains Mono'];
const HEX = /^#[0-9a-f]{6}$/i;

export const findStyles = (from: string): string | null => {
  if (process.env.STYLE_DIR) return process.env.STYLE_DIR;
  let d = from;
  for (let i = 0; i < 10; i++) {
    const c = join(d, '.claude/skills/animated-video/styles');
    if (existsSync(c)) return c;
    const up = dirname(d); if (up === d) break; d = up;
  }
  return null;
};
const lum = (h: string) => {
  const n = parseInt(h.slice(1), 16), f = (c: number) => { const s = c / 255; return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4; };
  return 0.2126 * f((n >> 16) & 255) + 0.7152 * f((n >> 8) & 255) + 0.0722 * f(n & 255);
};
export const contrast = (a: string, b: string) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
const mix = (a: string, b: string, k: number) => {
  const p = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const A = p(a), B = p(b);
  return '#' + A.map((x, i) => Math.round(x + (B[i] - x) * k).toString(16).padStart(2, '0')).join('');
};
const slug = (f: string) => f.toLowerCase().replace(/\s+/g, '-');

const main = () => {
  const spec = read(join(root, 'src/spec.json'));
  const styles = findStyles(root);
  if (!styles) throw new Error('style packs not found: set STYLE_DIR to .claude/skills/animated-video/styles');
  const packFile = join(styles, spec.style, 'tokens.json');
  if (!existsSync(packFile)) throw new Error(`no tokens.json for style "${spec.style}" in ${styles}`);
  const pack = read(packFile);
  const brandFile = join(root, 'src/brand.json');
  const raw = existsSync(brandFile) ? read(brandFile) : null;
  const b = raw?.kit !== undefined || raw?.name !== undefined ? raw : raw ? {kit: raw} : null;
  const kit = b?.kit ?? {};
  const notes: string[] = [];
  const color: Record<string, string> = {}, from: Record<string, string> = {};
  for (const r of ROLES) {
    const v = kit.palette?.[r];
    if (typeof v === 'string' && HEX.test(v)) { color[r] = v.toLowerCase(); from[r] = 'brand'; }
    else { color[r] = pack.palette[r].toLowerCase(); from[r] = 'pack'; if (v) notes.push(`palette.${r} "${v}" is not a hex colour; pack value used`); }
  }
  const ratios: Record<string, number> = {};
  for (const r of [...TEXT, ...GRAPHIC]) {
    ratios[r] = Math.floor(contrast(color[r], color.ink) * 10) / 10;
    const min = TEXT.includes(r) ? 4.5 : 3;
    if (ratios[r] < min) notes.push(`${r} ${ratios[r]}:1 on ink is under ${min}:1 (visual check will fail text in it)`);
  }
  const type: Record<string, string> = {};
  for (const slot of ['headline', 'body'] as const) {
    const v = kit.typefaces?.[slot];
    if (typeof v === 'string' && TYPEFACES.includes(v)) type[slot] = v;
    else { type[slot] = pack.typefaces[slot]; if (v) notes.push(`typefaces.${slot} "${v}" is not on the open-licence list; pack face used`); }
  }
  // derived surfaces (panels, scrims) so scene code never mixes colours itself
  const light = lum(color.ink) > 0.4;
  const derived = {
    surface: pack.surface === 'paper' ? (light ? mix(color.ink, '#ffffff', 0.62) : mix(color.ink, color.paper, 0.14)) : mix(color.ink, color.paper, light ? 0.05 : 0.08),
    edge: mix(color.ink, color.paper, 0.28),
    shade: mix(color.ink, '#000000', light ? 0.55 : 0.7),
    glow: color.signal,
  };
  // fonts: public/fonts/<slug>-<weight>.woff2 from Fontsource (npm pack, no node_modules change)
  const fontsDir = join(root, 'public/fonts'); mkdirSync(fontsDir, {recursive: true});
  const faces: {family: string; weight: string; file: string}[] = [];
  const want: [string, string][] = [[type.headline, '700'], [type.body, '500'], [type.body, '700']];
  for (const [fam, w] of want) {
    const file = `${slug(fam)}-${w}.woff2`;
    if (!faces.some((f) => f.file === file)) faces.push({family: fam, weight: w, file});
    if (existsSync(join(fontsDir, file))) continue;
    const tmp = mkdtempSync(join(tmpdir(), 'font-'));
    console.log(`fetching ${fam} ${w} (Fontsource)`);
    execFileSync('npm', ['pack', `@fontsource/${slug(fam)}`, '--pack-destination', tmp, '--silent'], {stdio: ['ignore', 'ignore', 'inherit']});
    const tgz = readdirSync(tmp).find((f) => f.endsWith('.tgz'))!;
    execFileSync('tar', ['-xzf', join(tmp, tgz), '-C', tmp]);
    const src = join(tmp, 'package/files', `${slug(fam)}-latin-${w}-normal.woff2`);
    if (!existsSync(src)) throw new Error(`Fontsource has no ${src}`);
    copyFileSync(src, join(fontsDir, file));
  }
  const brand = {
    name: b?.name ?? null, promise: b?.promise ?? null, kitVersion: b?.kit_version ?? null,
    signature: kit.signature ?? null, never: kit.never ?? [], treatments: kit.treatments ?? {},
  };
  const q = (v: unknown) => JSON.stringify(v);
  const out = `// GENERATED by scripts/tokens.mts on \`npm run build\`: do not edit by hand (token lint exempts only src/brand/).
// Source: ${b ? `brand ${q(brand.name)} kit v${brand.kitVersion ?? '?'}` : 'no brand kit'} over style pack "${pack.id}".
// Brand over style: the pack sets the technique; the brand's colours, typefaces, signature and never-list win.
${notes.map((n) => `// NOTE: ${n}`).join('\n')}
export const brand = ${q(brand)} as const;

// Colours: one job each (Broadcast COLOR_ROLE_JOBS). Contrast against ink in comments (text >= 4.5, graphics >= 3).
export const color = {
  ink: ${q(color.ink)},       // background (${from.ink})
  paper: ${q(color.paper)},     // objects and main text ${ratios.paper}:1 (${from.paper})
  muted: ${q(color.muted)},     // context: gridlines, axes, labels, source lines ${ratios.muted}:1 (${from.muted})
  signal: ${q(color.signal)},    // the one thing to notice right now ${ratios.signal}:1 (${from.signal})
  second: ${q(color.second)},    // a second series or category, always labelled ${ratios.second}:1 (${from.second})
  problem: ${q(color.problem)},   // cost or problem, large text and shapes only ${ratios.problem}:1 (${from.problem})
  // derived from the palette by the generator (panels, edges, shadows)
  surface: ${q(derived.surface)}, edge: ${q(derived.edge)}, shade: ${q(derived.shade)},
} as const;
export type ColorRole = 'ink' | 'paper' | 'muted' | 'signal' | 'second' | 'problem';
/** A token colour with alpha, for scrims and shadows. */
export const alpha = (hex: string, a: number) => {
  const n = parseInt(hex.slice(1), 16);
  return \`rgba(\${(n >> 16) & 255},\${(n >> 8) & 255},\${n & 255},\${a})\`;
};

export const font = {headline: ${q(`"${type.headline}", sans-serif`)}, body: ${q(`"${type.body}", sans-serif`)}} as const;
export const fontFaces = ${q(faces)} as const;
// Six sizes, one job each, px on the 1080-wide canvas (nothing read below 28), plus one display size for the number.
export const type = {display: 200, hero: 128, h1: 96, h2: 64, body: 48, label: 36, small: 28} as const;
export const weight = {headline: 700, body: 500, strong: 700} as const;
export const space = (n: number) => n * 8;
// Line widths (px): hairline borders, rules and connectors (graphics stay >= 4 px to read on a phone: ch 4).
export const line = {hair: 2, rule: 4, connector: 6} as const;
export const canvas = {width: 1080, height: 1920, fps: 30} as const;
// Instagram Reels UI (remotion-pipeline.md, platform facts): top ~220 and bottom ~420 covered, right rail x > 930.
export const safe = {top: 224, bottom: 424, left: 64, right: 150} as const;
// Bands (Matthew's safe areas, every film since s1): captions only in y 250-470; the lead and every other card, label
// and number inside x 60-1020, y 520-1500. src/spec/layout.ts validates the fixed anchors and the spec's positions
// against them (npm run validate).
export const bands = {caption: {top: 250, bottom: 470}, lead: {left: 60, right: 1020, top: 520, bottom: 1500}} as const;
// Fixed anchors: captions in the caption band, the headline at the top of the lead band, the stage, the source line.
export const layout = {captionTop: bands.caption.top, captionHeight: bands.caption.bottom - bands.caption.top, headlineY: bands.lead.top,
  stageTop: 680, stageBottom: 1400, sourceY: 1440} as const;
export const motion = {
  fast: 8, base: 15, slow: 24, stagger: 4,
  ease: [0.2, 0, 0, 1] as const,                      // "standard" ease-out
  spring: {damping: 200},                            // smooth, no overshoot
  springPop: {damping: 12, stiffness: 160, mass: 0.6}, // small bounce, for things that land
  wipe: {frames: 15, bar: 24, whooshLead: 4},        // the one brand wipe
  push: [1.05, 1.1] as const,                        // the only camera: slow push, or a pan at the middle scale
} as const;
export type StyleTokens = {id: string; dimension: '2d' | '3d'; ground: 'flat' | 'board' | 'grain' | 'fog' | 'sky'; surface: 'flat' | 'paper' | 'drawn' | 'glass';
  twos: boolean; finish: {bloom: number; vignette: number; grain: number};
  stage: null | {fov: number; exposure: number; fog: [number, number]; floor: boolean; particles: number}};
export const style: StyleTokens = ${q({id: pack.id, dimension: pack.dimension, ground: pack.ground, surface: pack.surface, twos: pack.twos, finish: pack.finish, stage: pack.stage ?? null})};
export const audio = {whoosh: "whoosh-fast.flac", whooshGain: -6} as const; // CC0, library/sfx/cstack-cc0
`;
  mkdirSync(join(root, 'src/brand'), {recursive: true});
  writeFileSync(join(root, 'src/brand/tokens.ts'), out);
  console.log(`tokens: ${b ? `brand "${brand.name}"` : 'no brand kit'} over ${pack.id} (${Object.values(from).filter((x) => x === 'brand').length}/6 brand colours, ${type.headline} + ${type.body})`);
  for (const n of notes) console.log(`  ! ${n}`);
};

if (import.meta.url === `file://${process.argv[1]}`) main();
