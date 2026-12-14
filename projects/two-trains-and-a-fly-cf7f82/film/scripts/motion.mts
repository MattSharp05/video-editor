// The motion readout a full render needs (review.md#motion; rule audit: "motion_check readout required before a full
// render"). Three commands:
//   node scripts/motion.mts preview [--bar BAR.mp4|BAR.json]   (npm run motion)
//       builds, renders a quarter-scale muted preview (out/motion-preview.mp4), runs motion_check.py on it (camera-
//       compensated: only world motion counts) and writes motion-readout.json: the source hash, the per-second rows,
//       the flagged holds / sparse seconds and the verdict. Frame strips of flagged seconds go to out/motion-strips/.
//   node scripts/motion.mts check                          (run by npm run render, render.sh, render_chunks.sh)
//       exit 1 unless motion-readout.json exists, was made from exactly the current source (src/, public/, the
//       configs: a hash, not a date), and passed or carries an accepted reason.
//   node scripts/motion.mts accept "why the flagged seconds stay"
//       records a reason on a fresh readout that failed (a deliberate still beat); the reason goes with the version.
// Redesign flagged seconds with better pictures first (motion-principles.md); accept only what is still on purpose.
import {createHash} from 'node:crypto';
import {existsSync, readdirSync, readFileSync, statSync, mkdirSync} from 'node:fs';
import {join, relative} from 'node:path';
import {execFileSync} from 'node:child_process';
import {root, readJSON, writeJSON, arg, isMain} from './io.mts';

export const READOUT = join(root, 'motion-readout.json');
const SKIP = new Set(['node_modules', 'out', '.git']);

/** sha256 over every file that changes the picture: src/, public/, remotion.config.ts, package-lock.json. */
export const sourceHash = () => {
  const files: string[] = [];
  const walk = (d: string) => {
    if (!existsSync(d)) return;
    for (const n of readdirSync(d).sort()) {
      if (SKIP.has(n)) continue;
      const p = join(d, n);
      if (statSync(p).isDirectory()) walk(p); else files.push(p);
    }
  };
  walk(join(root, 'src')); walk(join(root, 'public'));
  for (const f of ['remotion.config.ts', 'package-lock.json']) if (existsSync(join(root, f))) files.push(join(root, f));
  const h = createHash('sha256');
  for (const f of files) { h.update(relative(root, f)); h.update('\0'); h.update(readFileSync(f)); h.update('\0'); }
  return {hash: h.digest('hex').slice(0, 16), files: files.length};
};

export const checkReadout = () => {
  if (!existsSync(READOUT)) return {ok: false, why: 'no motion-readout.json: run `npm run motion` (quarter-scale preview + motion_check) before a full render'};
  const r = readJSON(READOUT);
  const now = sourceHash().hash;
  if (r.hash !== now) return {ok: false, why: `motion-readout.json was made from other source (${r.hash}, now ${now}): run \`npm run motion\` again`};
  if (r.fails?.length && !r.accepted) return {ok: false, why: `the motion check flagged:\n  - ${r.fails.join('\n  - ')}\nRedesign those seconds (motion-principles.md) and run \`npm run motion\`, or, if they are still on purpose, \`node scripts/motion.mts accept "why"\``};
  return {ok: true, why: r.fails?.length ? `fresh readout, flags accepted: ${r.accepted.reason}` : 'fresh readout, passed'};
};

const python = () => {
  try { execFileSync('uv', ['--version'], {stdio: 'ignore'}); return ['uv', ['run', '-q', '--with', 'numpy', '--with', 'scipy', 'python']] as const; }
  catch { return ['python3', []] as const; }
};

const preview = () => {
  execFileSync(process.execPath, [join(root, 'scripts/build.mts')], {stdio: 'inherit', cwd: root});
  mkdirSync(join(root, 'out'), {recursive: true});
  const mp4 = join(root, 'out/motion-preview.mp4'), tmp = join(root, 'out/motion-readout.tmp.json');
  console.log('rendering the quarter-scale preview (muted) -> out/motion-preview.mp4');
  execFileSync('npx', ['remotion', 'render', 'src/index.ts', 'Film', mp4, '--scale=0.25', '--muted', '--log=error'], {stdio: 'inherit', cwd: root});
  const [py, pre] = python();
  const bar = arg('--bar');
  const args = [...pre, join(root, 'motion_check.py'), 'film', mp4, '--json', tmp, '--strips', join(root, 'out/motion-strips'), ...(bar ? ['--bar', bar] : [])];
  try { execFileSync(py, args, {stdio: 'inherit', cwd: root}); } catch { /* exit 1 = flagged; the JSON says what */ }
  const m = readJSON(tmp);
  const {hash, files} = sourceHash();
  writeJSON(READOUT, {_doc: 'Written by `npm run motion`; npm run render refuses without a fresh one (scripts/motion.mts).',
    hash, files, made: new Date().toISOString(), preview: 'out/motion-preview.mp4 at scale 0.25', bar: bar ?? null, ...m, accepted: null});
  console.log(m.fails.length ? `✗ motion: ${m.fails.length} flag(s) written to motion-readout.json (frame strips in out/motion-strips)` : '✓ motion: passed; motion-readout.json written');
};

if (isMain(import.meta.url)) {
  const cmd = process.argv[2];
  if (cmd === 'preview') preview();
  else if (cmd === 'check') {
    const r = checkReadout();
    (r.ok ? console.log : console.error)(`${r.ok ? '✓' : '✗'} motion: ${r.why}`);
    process.exit(r.ok ? 0 : 1);
  } else if (cmd === 'accept') {
    const why = process.argv.slice(3).join(' ').trim();
    if (!why) { console.error('give the reason: node scripts/motion.mts accept "why these seconds stay still"'); process.exit(1); }
    if (!existsSync(READOUT)) { console.error('no motion-readout.json: run npm run motion first'); process.exit(1); }
    const r = readJSON(READOUT);
    if (r.hash !== sourceHash().hash) { console.error('the readout is stale: run npm run motion first'); process.exit(1); }
    r.accepted = {reason: why, at: new Date().toISOString()};
    writeJSON(READOUT, r);
    console.log(`✓ accepted: ${why}`);
  } else { console.error('usage: node scripts/motion.mts preview [--bar BAR] | check | accept "why"'); process.exit(1); }
}
