// Paths and readers shared by the node scripts (run with plain `node`: Node 22 strips the types).
import {existsSync, readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {dirname, join, resolve} from 'node:path';

export const root = resolve(dirname(new URL(import.meta.url).pathname), '..');
export const P = {
  spec: join(root, 'src/spec.json'),
  words: join(root, 'src/words.json'),
  research: join(root, '../research.json'), // projects/<slug>/research.json (ch 5)
  facts: join(root, 'qa-facts.json'),
  cues: join(root, 'sound/cues.json'),
};
export const readJSON = (p: string) => {
  const s = readFileSync(p, 'utf8');
  try { return JSON.parse(s); } catch (e) { throw new Error(`${p} is not valid JSON: ${(e as Error).message}`); }
};
export const maybeJSON = (p: string) => (existsSync(p) ? readJSON(p) : null);
export const writeJSON = (p: string, v: unknown) => { mkdirSync(dirname(p), {recursive: true}); writeFileSync(p, JSON.stringify(v, null, 1) + '\n'); };
export const arg = (name: string) => { const i = process.argv.indexOf(name); return i > 0 ? process.argv[i + 1] : undefined; };
export const isMain = (url: string) => url === `file://${process.argv[1]}`;
