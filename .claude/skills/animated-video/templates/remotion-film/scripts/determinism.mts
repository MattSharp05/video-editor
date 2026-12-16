// `npm run determinism`: three frames rendered twice, in two separate browser sessions from one bundle, must match by
// ffmpeg framemd5 (review.md "Temporal checks: determinism"; realistic-3d's kit was checked the same way). A
// difference points at an unseeded random value, a clock, a late texture or state carried between frames (the lint
// catches the first two in code; this catches them in the picture). Default frames: frame 0 (the cover), the middle
// of the first wipe, and the midpoint of the longest scene; `--frames 0,120,300` to choose; `--scale 0.5` (default).
// Exit 1 on any difference; the two PNGs of a differing frame stay in out/determinism/ to look at.
import {mkdirSync, rmSync} from 'node:fs';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import {runValidate} from './validate.mts';
import {browserExecutable} from './stills.mts';
import {root, arg, isMain} from './io.mts';
import {motion} from '../src/brand/tokens.ts';

export const defaultFrames = (tl: {scenes: {from: number; to: number}[]; cuts: number[]; fps: number}) => {
  const longest = [...tl.scenes].sort((a, b) => (b.to - b.from) - (a.to - a.from))[0];
  const wipe = tl.cuts.length ? Math.round(tl.cuts[0] * tl.fps) + Math.floor(motion.wipe.frames / 2) : 1;
  return [...new Set([0, wipe, Math.round((longest.from + longest.to) / 2)])];
};

const md5 = (png: string) => execFileSync('ffmpeg', ['-v', 'error', '-i', png, '-f', 'framemd5', '-'], {encoding: 'utf8'})
  .split('\n').filter((l) => l && !l.startsWith('#')).map((l) => l.split(',').pop()!.trim()).join(' ');

const main = async () => {
  const v = runValidate();
  if (!v.ok) { console.error(v.text); process.exit(1); }
  const frames = arg('--frames') ? arg('--frames')!.split(',').map(Number) : defaultFrames(v.result!.tl!);
  const scale = Number(arg('--scale') ?? 0.5);
  const out = join(root, 'out/determinism'); rmSync(out, {recursive: true, force: true}); mkdirSync(out, {recursive: true});
  const serveUrl = await bundle({entryPoint: join(root, 'src/index.ts'), onProgress: () => undefined});
  const sums: string[][] = [];
  for (const pass of [0, 1]) {
    const browser = await openBrowser('chrome', {browserExecutable, chromiumOptions: {gl: 'swangle'}});
    try {
      const composition = await selectComposition({serveUrl, id: 'Film', puppeteerInstance: browser, browserExecutable});
      const row: string[] = [];
      for (const f of frames) {
        const file = join(out, `f${f}-${pass}.png`);
        await renderStill({serveUrl, composition, output: file, frame: f, imageFormat: 'png', scale, puppeteerInstance: browser,
          browserExecutable, overwrite: true, timeoutInMilliseconds: 120000, chromiumOptions: {gl: 'swangle'}});
        row.push(md5(file));
      }
      sums.push(row);
    } finally { await browser.close({silent: true}); }
  }
  const bad = frames.filter((_, i) => sums[0][i] !== sums[1][i]);
  for (const [i, f] of frames.entries()) console.log(`${bad.includes(f) ? '✗' : '✓'} frame ${f}: ${sums[0][i]}${bad.includes(f) ? ` vs ${sums[1][i]}` : ''}`);
  if (bad.length) { console.error(`✗ determinism: frame(s) ${bad.join(', ')} differ between two renders (out/determinism/f<N>-0.png vs -1.png)`); process.exit(1); }
  for (const f of frames) for (const p of [0, 1]) rmSync(join(out, `f${f}-${p}.png`), {force: true});
  console.log(`✓ determinism: ${frames.length} frames identical across two renders (framemd5, scale ${scale})`);
};

if (isMain(import.meta.url)) main().catch((e) => { console.error(e); process.exit(1); });
