// Fails a film whose Remotion, @remotion/*, zod (or other pinned) packages don't match the studio's pins
// (Explainer Playbook ch 8: pin every version; a mismatch makes renders drift). Checks, in order:
//   1. package.json declares every pinned package at the exact version (no ^ or ~);
//   2. node_modules holds those versions (run `npm ci` / `npm install` after a change);
//   3. every remotion and @remotion/* package is one version, and zod is the one @remotion/zod-types wants.
// Pins: the template's versions.json in the skill when found (the studio's source of truth), else the film's copy.
//   node scripts/versions.mts [--remotion]   (--remotion also runs `npx remotion versions`)
import {existsSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {dirname, join} from 'node:path';
import {root, readJSON, isMain} from './io.mts';

const findPins = () => {
  let d = root;
  for (let i = 0; i < 10; i++) {
    const c = join(d, '.claude/skills/animated-video/templates/remotion-film/versions.json');
    if (existsSync(c)) return c;
    const up = dirname(d); if (up === d) break; d = up;
  }
  return join(root, 'versions.json');
};

export const checkVersions = (dir = root) => {
  const pinsFile = findPins();
  const pins = readJSON(pinsFile).packages as Record<string, string>;
  const pkg = readJSON(join(dir, 'package.json'));
  const declared = {...pkg.dependencies, ...pkg.devDependencies} as Record<string, string>;
  const problems: string[] = [];
  for (const [name, want] of Object.entries(pins)) {
    const got = declared[name];
    if (got === undefined) { if (name.startsWith('@remotion/') || name === 'remotion' || name === 'zod') problems.push(`${name}: not in package.json (pinned ${want})`); continue; }
    if (got !== want) problems.push(`${name}: package.json says "${got}", pinned "${want}"`);
    const inst = join(dir, 'node_modules', name, 'package.json');
    if (existsSync(inst)) { const v = readJSON(inst).version; if (v !== want) problems.push(`${name}: node_modules has ${v}, pinned ${want}`); }
    else problems.push(`${name}: not installed (npm install)`);
  }
  const rem = Object.entries(declared).filter(([n]) => n === 'remotion' || n.startsWith('@remotion/'));
  const vs = new Set(rem.map(([, v]) => v));
  if (vs.size > 1) problems.push(`remotion packages differ: ${rem.map(([n, v]) => `${n}@${v}`).join(', ')}`);
  const zt = join(dir, 'node_modules/@remotion/zod-types/package.json');
  if (existsSync(zt)) {
    const wantZod = readJSON(zt).peerDependencies?.zod ?? readJSON(zt).dependencies?.zod;
    if (wantZod && declared.zod && !wantZod.includes(declared.zod)) problems.push(`zod ${declared.zod} but @remotion/zod-types wants ${wantZod}`);
  }
  return {ok: problems.length === 0, problems, pinsFile};
};

if (isMain(import.meta.url)) {
  const r = checkVersions();
  if (process.argv.includes('--remotion')) execFileSync('npx', ['remotion', 'versions'], {stdio: 'inherit', cwd: root});
  if (!r.ok) { console.error(`✗ versions do not match ${r.pinsFile}:\n${r.problems.map((p) => `  - ${p}`).join('\n')}\nFix package.json (exact versions) and npm install; to change a pin, follow VERSIONS.md.`); process.exit(1); }
  console.log(`✓ versions match ${r.pinsFile}`);
}
