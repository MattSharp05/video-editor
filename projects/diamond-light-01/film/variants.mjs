// Render named lighting variants from one bundle and time each:
//   node variants.mjs variants.json [outdir] [scale]
// variants.json: [{"name": "hook_old", "beat": "hook", "preset": "old", "set": {...}, "label": "..."}]
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
const list = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = process.argv[3] || '../stills/lab', scale = Number(process.argv[4] || 1);
fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const chromiumOptions = {gl: 'swangle'};
const only = process.env.ONLY ? process.env.ONLY.split(',') : null;
for (const v of list) {
  if (only && !only.includes(v.name)) continue;
  const inputProps = {preset: v.preset, set: v.set ?? {}, beat: v.beat, label: v.label};
  const comp = await selectComposition({serveUrl, id: 'Lab', inputProps, chromiumOptions});
  const t0 = Date.now();
  await renderStill({composition: comp, serveUrl, inputProps, frame: v.frame ?? 45, output: `${out}/${v.name}.png`, scale, chromiumOptions, timeoutInMilliseconds: 180000});
  console.log(`${v.name}\t${((Date.now() - t0) / 1000).toFixed(1)} s`);
}
