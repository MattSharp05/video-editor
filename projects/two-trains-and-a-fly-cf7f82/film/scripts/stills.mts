// Review stills at fixed points + a contact sheet, ready to upload with a version (contracts.md `stills`,
// `contact_sheet`): frame 0, every scene's midpoint, each text change (a scene's text after its wipe, each anchored
// element once landed) and 30 frames before the end (stillsPlan in src/spec/check.ts). One bundle, one browser.
//   node scripts/stills.mts [--out out/review] [--scale 0.5] [--frames 0,45,120] [--masks] [--props '{"captions":false}']
// Writes OUT/sNN.jpg, OUT/sheet.jpg and OUT/stills.json [{file, frame, t_s, caption}]. --masks also renders each frame
// with text hidden and with key graphics hidden (OUT/masks/), the inputs of visual_check.py's contrast and safe-area checks.
import {mkdirSync, writeFileSync, existsSync} from 'node:fs';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import {stillsPlan, type Still} from '../src/spec/check.ts';
import {runValidate} from './validate.mts';
import {root, arg, isMain} from './io.mts';

const PRE = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
export const browserExecutable = process.env.REMOTION_BROWSER || (existsSync(PRE) ? PRE : null);

export const renderFrames = async (frames: {frame: number; file: string; props?: Record<string, unknown>}[], scale: number, baseProps: Record<string, unknown> = {}) => {
  const serveUrl = await bundle({entryPoint: join(root, 'src/index.ts'), onProgress: () => undefined});
  const browser = await openBrowser('chrome', {browserExecutable, chromiumOptions: {gl: 'swangle'}});
  try {
    const composition = await selectComposition({serveUrl, id: 'Film', inputProps: baseProps, puppeteerInstance: browser, browserExecutable});
    for (const f of frames) {
      const inputProps = {...baseProps, ...(f.props ?? {})};
      await renderStill({serveUrl, composition: {...composition, props: {...composition.props, ...inputProps}}, output: f.file, frame: f.frame,
        imageFormat: 'jpeg', jpegQuality: 88, scale, inputProps, puppeteerInstance: browser, browserExecutable, overwrite: true,
        timeoutInMilliseconds: 120000, chromiumOptions: {gl: 'swangle'}});
      process.stdout.write('.');
    }
  } finally { await browser.close({silent: true}); }
  process.stdout.write('\n');
};

const main = async () => {
  const v = runValidate();
  if (!v.ok) { console.error(v.text); process.exit(1); }
  const out = join(root, arg('--out') ?? 'out/review'); mkdirSync(out, {recursive: true});
  const scale = Number(arg('--scale') ?? 0.5);
  const props = arg('--props') ? JSON.parse(arg('--props')!) : {};
  const fps = v.result!.spec!.fps;
  let plan: Still[] = stillsPlan(v.result!.spec!);
  if (arg('--frames')) plan = arg('--frames')!.split(',').map((x) => ({frame: Number(x), t_s: Math.round((Number(x) / fps) * 100) / 100, caption: `frame ${x}`}));
  const list = plan.map((s, i) => ({...s, file: `s${String(i + 1).padStart(2, '0')}.jpg`}));
  const jobs = list.map((s) => ({frame: s.frame, file: join(out, s.file)}));
  if (process.argv.includes('--masks')) {
    mkdirSync(join(out, 'masks'), {recursive: true});
    for (const s of list) for (const h of ['text', 'graphic']) jobs.push({frame: s.frame, file: join(out, 'masks', s.file.replace('.jpg', `.no-${h}.jpg`)), props: {qaHide: h}} as never);
  }
  console.log(`rendering ${jobs.length} stills at scale ${scale} -> ${out}`);
  await renderFrames(jobs, scale, props);
  writeFileSync(join(out, 'stills.json'), JSON.stringify(list, null, 1) + '\n');
  execFileSync('python3', [join(root, 'contact_sheet.py'), join(out, 'sheet.jpg'), join(out, 'stills.json')], {stdio: 'inherit'});
  console.log(`✓ ${list.length} review stills, ${join(out, 'sheet.jpg')}, ${join(out, 'stills.json')}`);
};

if (isMain(import.meta.url)) main().catch((e) => { console.error(e); process.exit(1); });
