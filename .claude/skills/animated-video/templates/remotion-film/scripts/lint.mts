// Code lint over src/ (rule audit; remotion-pipeline.md "Structural conventions" and "Gotchas"), first step of
// `npm run build` (so `npm run render` refuses too); also `npm run lint`. Fails on:
//   - Math.random, Date.now, performance.now, crypto random, `new Date()` with no argument: every frame is drawn from
//     useCurrentFrame() and remotion's random(seed), so a render matches its stills (and renders twice the same);
//   - react/no-unstable-nested-components: a component defined inside another's body is a new type every render,
//     remounts each frame (one-frame pops, geometry rebuilt, state reset).
// Linter: oxlint (pinned in package.json / versions.json; ESLint-compatible rules, one binary). ESLint itself was not
// used: typescript-eslint supports TypeScript < 6.1 and eslint-plugin-react ESLint <= 9.7, while the template pins
// TypeScript 7. `new Date()` has no oxlint rule, so a line scan adds it.
// A line that must break a rule carries `// eslint-disable-next-line <rule> -- <reason>` (oxlint reads it); for the
// `new Date()` scan, `lint-ok: <reason>` on the line.
import {execFileSync} from 'node:child_process';
import {existsSync, readdirSync, readFileSync, statSync} from 'node:fs';
import {join, relative} from 'node:path';
import {root, isMain} from './io.mts';

export const runLint = (dir = join(root, 'src')) => {
  const problems: string[] = [];
  const bin = join(root, 'node_modules/.bin/oxlint');
  if (!existsSync(bin)) return {ok: false, problems: ['oxlint is not installed: npm ci']};
  try {
    execFileSync(bin, ['-c', join(root, '.oxlintrc.json'), '--format', 'unix', '--quiet', dir], {cwd: root, stdio: ['ignore', 'pipe', 'pipe']});
  } catch (e) {
    const out = String((e as {stdout?: Buffer}).stdout ?? '') + String((e as {stderr?: Buffer}).stderr ?? '');
    const lines = out.split('\n').filter((l) => /:\d+:\d+:/.test(l)).map((l) => l.replace(root + '/', ''));
    problems.push(...(lines.length ? lines : [out.trim() || 'oxlint failed']));
  }
  const walk = (d: string): string[] => readdirSync(d).flatMap((n) => {
    const p = join(d, n);
    return statSync(p).isDirectory() ? walk(p) : /\.(tsx?|mts|jsx?)$/.test(n) ? [p] : [];
  });
  for (const f of walk(dir)) readFileSync(f, 'utf8').split('\n').forEach((line, i) => {
    if (/\bnew\s+Date\s*\(\s*\)/.test(line.replace(/\/\/.*$/, '')) && !line.includes('lint-ok'))
      problems.push(`${relative(root, f)}:${i + 1}: new Date() reads the clock; time comes from useCurrentFrame()`);
  });
  return {ok: problems.length === 0, problems};
};

if (isMain(import.meta.url)) {
  const dir = process.argv[2] ? join(process.cwd(), process.argv[2]) : undefined;
  const r = runLint(dir);
  if (!r.ok) { console.error(`✗ lint: ${r.problems.length} problem(s)\n  ${r.problems.join('\n  ')}`); process.exit(1); }
  console.log('✓ lint: no clock or unseeded random in src/, no component defined inside another');
}
