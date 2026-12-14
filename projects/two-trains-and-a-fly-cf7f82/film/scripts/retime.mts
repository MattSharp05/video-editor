// Scene windows and anchor times from the voice (words.json): writes them into src/spec.json.
// Scene boundaries sit in the pause before each scene's `from` word, never inside a word; the film ends tail_s after
// the last word, so the voice is never cut. A re-recorded voice: re-align, `npm run retime` (part of `npm run build`).
//   node scripts/retime.mts [spec.json] [--words words.json]
import {parseSpec, retime} from '../src/spec/check.ts';
import {P, arg, readJSON, writeJSON, isMain} from './io.mts';

export const runRetime = (file = P.spec, wordsFile = P.words) => {
  const json = readJSON(file);
  const {spec, problems} = parseSpec(json);
  if (!spec) return {ok: false, problems};
  const r = retime(spec, readJSON(wordsFile));
  if (r.problems.length) return {ok: false, problems: r.problems};
  // keep the author's file shape: copy only windows and `at`s back into the raw json
  r.spec.scenes.forEach((s, i) => {
    json.scenes[i].window = s.window;
    const put = (src: unknown, dst: unknown) => {
      if (Array.isArray(src)) return src.forEach((x, j) => put(x, (dst as unknown[])[j]));
      if (src && typeof src === 'object') {
        const S = src as Record<string, unknown>, D = dst as Record<string, unknown>;
        if (typeof S.word === 'string' && typeof S.at === 'number' && D) D.at = S.at;
        for (const k of Object.keys(S)) if (k !== 'from' && D && typeof S[k] === 'object') put(S[k], D[k]);
      }
    };
    put(s.props, json.scenes[i].props); put(s.cues, json.scenes[i].cues); put(s.sfx, json.scenes[i].sfx);
  });
  writeJSON(file, json);
  return {ok: true, problems: [], spec: r.spec};
};

if (isMain(import.meta.url)) {
  const file = process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2] : P.spec;
  const r = runRetime(file, arg('--words') ?? P.words);
  if (!r.ok) { console.error(`✗ retime ${file}:\n${r.problems.map((p) => `  - ${p}`).join('\n')}`); process.exit(1); }
  console.log(`✓ retimed ${file}: ${r.spec!.scenes.map((s) => `${s.id} ${s.window![0].toFixed(2)}-${s.window![1].toFixed(2)}`).join(' · ')}`);
}
