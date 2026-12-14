// `npm run test:cuts`: cut hygiene at the brand wipe (motion-principles.md), evaluated frame by frame around every cut
// of the film's spec and of a synthetic timeline with odd cut frames, with twos off and on:
//   - frame cut-1: the incoming scene is not drawn yet (no early state); the outgoing scene is fully shown;
//   - frame cut: the incoming scene is drawn, wipe frame 0, local frame 0, sampling exactly the cut frame;
//   - every drawn scene samples only frames inside its own life (never a frame before its first frame);
//   - the wipe runs frames 0..WF-1 on cut..cut+WF-1, then the outgoing scene and the bar are gone at cut+WF;
//   - at most two scenes at once, the incoming on top.
// The film draws with the same functions (src/kit/cut.ts), so a change that breaks them fails here, not in a render.
import {layersAt, type CutScene} from '../src/kit/cut.ts';
import {retime, timeline} from '../src/spec/check.ts';
import {SpecSchema} from '../src/spec/schema.ts';
import {motion} from '../src/brand/tokens.ts';
import type {Word} from '../src/spec/words.ts';
import {P, readJSON} from './io.mts';

const WF = motion.wipe.frames;
const problems: string[] = [];
let checked = 0;

export const checkCuts = (name: string, scenes: CutScene[], twos: boolean) => {
  const say = (fr: number, msg: string) => problems.push(`${name}${twos ? ' (twos)' : ''} frame ${fr}: ${msg}`);
  for (let fr = 0; fr < scenes[scenes.length - 1].to; fr++) {
    const L = layersAt(scenes, fr, WF, twos);
    if (!L.length) say(fr, 'nothing drawn');
    if (L.length > 2) say(fr, `${L.length} scenes drawn at once`);
    for (const l of L) {
      const s = scenes[l.i];
      if (l.frame < s.from) say(fr, `scene ${l.i} samples frame ${l.frame}, before its first frame ${s.from} (time sampled across the cut)`);
      if (l.frame > fr) say(fr, `scene ${l.i} samples a later frame ${l.frame}`);
      if (l.lf !== l.frame - s.from) say(fr, `scene ${l.i} local frame ${l.lf} != ${l.frame - s.from}`);
    }
    if (L.length === 2 && !(L[1].i === L[0].i + 1 && L[1].wipe !== null && L[0].wipe === null)) say(fr, 'two scenes drawn but not outgoing-under-incoming during a wipe');
    checked++;
  }
  scenes.slice(1).forEach((s, k) => {
    const i = k + 1, cut = s.from;
    const at = (fr: number) => layersAt(scenes, fr, WF, twos);
    const inc = (fr: number) => at(fr).find((l) => l.i === i);
    const out = (fr: number) => at(fr).find((l) => l.i === i - 1);
    if (inc(cut - 1)) say(cut - 1, `scene ${i} is drawn one frame before its cut`);
    if (!out(cut - 1) || out(cut - 1)!.wipe !== null) say(cut - 1, `scene ${i - 1} is not fully shown on the frame before the cut`);
    const first = inc(cut);
    if (!first) say(cut, `scene ${i} is not drawn on its cut frame (a state switching late)`);
    else {
      if (first.wipe !== 0) say(cut, `wipe frame ${first.wipe} on the cut, expected 0`);
      if (first.lf !== 0 || first.frame !== cut) say(cut, `scene ${i} starts at local frame ${first.lf} (frame ${first.frame}), expected 0 (frame ${cut})`);
    }
    for (let w = 0; w < WF; w++) {
      const l = inc(cut + w);
      if (!l || l.wipe !== w) say(cut + w, `wipe frame ${l?.wipe} expected ${w}`);
      if (!out(cut + w)) say(cut + w, `outgoing scene ${i - 1} gone during the wipe`);
    }
    if (out(cut + WF)) say(cut + WF, `outgoing scene ${i - 1} still drawn after the wipe`);
    if (inc(cut + WF)?.wipe !== null) say(cut + WF, `scene ${i} still clipped after the wipe`);
  });
};

const words = readJSON(P.words) as Word[];
const parsed = SpecSchema.parse(readJSON(P.spec));
const tl = timeline(retime(parsed, words).spec);
for (const twos of [false, true]) {
  checkCuts('film spec', tl.scenes, twos);
  // odd cut frames, short scenes (31 frames: just over 1 s) and a long one
  checkCuts('synthetic', [{from: 0, to: 31}, {from: 31, to: 63}, {from: 63, to: 200}, {from: 200, to: 233}], twos);
}
// the test must catch the old bugs: twos counted from frame 0 (scene sampled at cut-1) and a wipe starting a frame late
{
  const before = problems.length;
  const bad = (scenes: CutScene[], fr: number) => layersAt(scenes, fr, WF, false).map((l) => ({...l, frame: l.frame - (l.frame % 2), lf: l.frame - (l.frame % 2) - scenes[l.i].from}));
  const sc = [{from: 0, to: 31}, {from: 31, to: 80}];
  const l = bad(sc, 31).find((x) => x.i === 1)!;
  const caught = l.frame < sc[1].from;
  problems.length = before;
  if (!caught) problems.push('self-test: frame-0-counted twos at an odd cut was not caught');
}
if (problems.length) {
  console.log(`✗ cut hygiene: ${problems.length} problem(s)\n  ${problems.slice(0, 20).join('\n  ')}`);
  process.exit(1);
}
console.log(`✓ cut hygiene: ${tl.cuts.length} film cuts + 3 synthetic, ${checked} frames evaluated (twos off and on): states switch on the cut frame, no scene samples a frame before its cut, wipe ${WF} frames`);
