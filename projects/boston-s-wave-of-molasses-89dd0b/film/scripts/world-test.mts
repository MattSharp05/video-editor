// Phase-1 world test stills: node scripts/world-test.mts [shot:frame,...] [outDir] [scale] -> ../stills/world-test-<shot>.jpg (composition WorldTest)
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import {join, resolve} from 'node:path';
import {existsSync} from 'node:fs';
const root = resolve(import.meta.dirname, '..');
const PRE = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const browserExecutable = existsSync(PRE) ? PRE : null;
const shots = (process.argv[2] ?? 'hook:45,wide:30,rivets:45,el:30,stuck:60,cold:90').split(',').map((s) => s.split(':'));
const outDir = process.argv[3] ?? join(root, '../stills');
const scale = Number(process.argv[4] ?? 1);
const t0 = Date.now();
const serveUrl = await bundle({entryPoint: join(root, 'src/index.ts'), onProgress: () => undefined});
console.log('bundle', ((Date.now() - t0) / 1000).toFixed(1), 's');
const browser = await openBrowser('chrome', {browserExecutable, chromiumOptions: {gl: 'swangle'}});
for (const [shot, fr] of shots) {
  const inputProps = {shot};
  const composition = await selectComposition({serveUrl, id: 'WorldTest', inputProps, puppeteerInstance: browser, browserExecutable});
  const t1 = Date.now();
  await renderStill({serveUrl, composition, output: join(outDir, `world-test-${shot}.jpg`), frame: Number(fr), imageFormat: 'jpeg', jpegQuality: 88, scale,
    inputProps, puppeteerInstance: browser, browserExecutable, overwrite: true, timeoutInMilliseconds: 180000, chromiumOptions: {gl: 'swangle'}});
  console.log(shot, fr, ((Date.now() - t1) / 1000).toFixed(1), 's');
}
await browser.close({silent: true});
