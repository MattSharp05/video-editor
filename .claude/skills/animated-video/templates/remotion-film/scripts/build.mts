// The data build, run before every still or render (`npm run build`; `npm run render` runs it first):
//   0. lint    no clock or unseeded random in src/, no component defined inside another (scripts/lint.mts)
//   1. tokens  brand kit over style pack -> src/brand/tokens.ts + public/fonts
//   2. retime  scene windows and anchor times from words.json
//   3. validate the spec against the schema, the voice and research.json
//   4. facts   qa-facts.json + sound/cues.json for qa.py --stage render
import {execFileSync} from 'node:child_process';
import {join} from 'node:path';
import {root} from './io.mts';

const step = (name: string, file: string, ...args: string[]) => {
  try { execFileSync(process.execPath, [join(root, 'scripts', file), ...args], {stdio: 'inherit', cwd: root}); }
  catch { console.error(`build stopped at ${name}`); process.exit(1); }
};
step('lint', 'lint.mts');
step('tokens', 'tokens.mts');
step('retime', 'retime.mts');
step('validate', 'validate.mts');
step('facts', 'facts.mts');
