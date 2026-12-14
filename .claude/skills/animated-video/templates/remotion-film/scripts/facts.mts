// Writes the check inputs qa.py --stage render reads, from the spec and the voice (ch 9: fixed at the source):
//   qa-facts.json   fps, total_s, cuts (wipe starts), numbers {text, in, next, key}, labels {text, in, next},
//                   keyed {at, word, after, what}, key_words {word, after}, captions {in, out, text},
//                   sensitive [[from, to]], holds [[from, to]], kind, draft, scenes, wipes
//   sound/cues.json one row per sound {t, src, note, word?, after?, bed?, music?, gain?}: beds, the wipe whoosh 4 frames
//                   before every cut, and every sfx anchored in the spec (the mixer reads the same file)
// Part of `npm run build`; never edit either file by hand: change the spec.
import {buildFacts} from '../src/spec/check.ts';
import {runValidate} from './validate.mts';
import {P, readJSON, writeJSON, isMain} from './io.mts';
import {audio} from '../src/brand/tokens.ts';

export const runFacts = () => {
  const v = runValidate();
  if (!v.ok) return {ok: false, text: v.text};
  const {qaFacts, cues} = buildFacts(v.result!.spec!, readJSON(P.words), {whoosh: audio.whoosh, whooshGain: audio.whooshGain});
  writeJSON(P.facts, qaFacts);
  writeJSON(P.cues, cues);
  return {ok: true, text: `✓ wrote qa-facts.json (${qaFacts.cuts.length} cuts, ${qaFacts.numbers.length} numbers, ${qaFacts.keyed.length} keyed, ${qaFacts.captions.length} captions) and sound/cues.json (${cues.length} cues)`};
};

if (isMain(import.meta.url)) {
  const r = runFacts();
  (r.ok ? console.log : console.error)(r.text);
  process.exit(r.ok ? 0 : 1);
}
