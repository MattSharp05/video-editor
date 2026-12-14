// `npm run test:spec`: the validator's own tests. The film's spec (retimed in memory) must pass, and every
// fixture in scripts/fixtures/ must fail with its expected message. A fixture is a small edit of the film's spec:
//   {"why": "...", "expect": "substring of a problem", "after_retime": false,
//    "edit": [{"set": "scenes.0.props.headline", "to": "..."}, {"del": "path"}, {"add": "scenes.2.window.0", "by": 0.5}],
//    "research": {...}}            // optional research.json to check claim ids against
// "to": "LAST_WORD_END" is replaced by the end of the last word. Edits apply before retime unless after_retime.
import {readdirSync} from 'node:fs';
import {join} from 'node:path';
import {checkSpec, retime} from '../src/spec/check.ts';
import {SpecSchema} from '../src/spec/schema.ts';
import type {Word} from '../src/spec/words.ts';
import {P, readJSON, root} from './io.mts';

type Edit = {set?: string; to?: unknown; del?: string; add?: string; by?: number};
type Fixture = {why: string; expect: string; after_retime?: boolean; edit?: Edit[]; research?: unknown};

const words = readJSON(P.words) as Word[];
const base = readJSON(P.spec);
const lastEnd = words[words.length - 1].e;

const retimed = (json: unknown) => {
  const parsed = SpecSchema.safeParse(json);
  if (!parsed.success) return json; // the parse problem is what the fixture tests
  const r = retime(parsed.data, words);
  return r.problems.length ? json : JSON.parse(JSON.stringify(r.spec));
};

const apply = (json: unknown, edits: Edit[] = []) => {
  for (const e of edits) {
    const path = (e.set ?? e.del ?? e.add)!.split('.');
    const last = path.pop()!;
    const parent = path.reduce<any>((v, k) => v?.[k], json);
    if (parent === undefined) throw new Error(`fixture edit path not found: ${path.join('.')}`);
    if (e.del) delete parent[last];
    else if (e.add) parent[last] = +(parent[last] + e.by!).toFixed(3);
    else parent[last] = e.to === 'LAST_WORD_END' ? lastEnd : e.to;
  }
  return json;
};

let failed = 0;
const good = checkSpec(retimed(structuredClone(base)), {words, research: {claims: [{id: 'C01'}]}});
if (good.ok) console.log('✓ the film spec passes');
else { failed++; console.log(`✗ the film spec should pass:\n  ${good.problems.join('\n  ')}`); }

const dir = join(root, 'scripts', 'fixtures');
for (const f of readdirSync(dir).filter((n) => n.endsWith('.json')).sort()) {
  const fx = readJSON(join(dir, f)) as Fixture;
  let json: unknown = structuredClone(base);
  json = fx.after_retime ? apply(retimed(json), fx.edit) : retimed(apply(json, fx.edit));
  const r = checkSpec(json, {words, research: (fx.research as never) ?? {claims: [{id: 'C01'}]}});
  const hit = r.problems.find((p) => p.includes(fx.expect));
  if (!r.ok && hit) console.log(`✓ ${f}: refused (${hit.length > 110 ? hit.slice(0, 110) + '…' : hit})`);
  else { failed++; console.log(`✗ ${f}: ${fx.why}; expected a problem containing "${fx.expect}", got: ${r.ok ? 'valid' : r.problems.join(' | ')}`); }
}
console.log(failed ? `${failed} failure(s)` : 'all spec tests pass');
process.exit(failed ? 1 : 0);
