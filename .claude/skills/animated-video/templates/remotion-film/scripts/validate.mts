// Checks a spec in under a second, with readable errors and exit 1 (Explainer Playbook ch 8). Must pass before any
// still or render; Root's calculateMetadata runs the same check, so an invalid spec never renders.
//   node scripts/validate.mts [spec.json] [--words words.json] [--research research.json]
// Fix the spec, never the schema (a new family or field is a studio change: references/families.md).
import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {glbTriangles} from './glb.mts';
import {checkSpec, report} from '../src/spec/check.ts';
import {P, arg, maybeJSON, readJSON, isMain, root} from './io.mts';

/** Triangle counts read from every .glb the spec names that exists under public/ (the declared count must match). */
export const realTriangles = (json: unknown) => {
  const out: Record<string, number> = {};
  const scenes = (json as {scenes?: {props?: {object?: {kind?: string; src?: string}}}[]})?.scenes ?? [];
  for (const s of scenes) {
    const o = s?.props?.object;
    if (o?.kind !== 'glb' || typeof o.src !== 'string') continue;
    const f = join(root, 'public', o.src);
    if (existsSync(f)) try { out[o.src] = glbTriangles(f); } catch { /* an unreadable file fails at load in the film */ }
  }
  return out;
};

export const runValidate = (file = P.spec, wordsFile = P.words, researchFile = P.research) => {
  let json: unknown;
  try { json = readJSON(file); } catch (e) { return {ok: false, text: `✗ ${(e as Error).message}`}; }
  const words = existsSync(wordsFile) ? readJSON(wordsFile) : undefined;
  const r = checkSpec(json, {words, research: maybeJSON(researchFile), glbTriangles: realTriangles(json)});
  return {ok: r.ok, text: report(file, r), result: r};
};

if (isMain(import.meta.url)) {
  const file = process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2] : P.spec;
  const r = runValidate(file, arg('--words') ?? P.words, arg('--research') ?? P.research);
  (r.ok ? console.log : console.error)(r.text);
  process.exit(r.ok ? 0 : 1);
}
