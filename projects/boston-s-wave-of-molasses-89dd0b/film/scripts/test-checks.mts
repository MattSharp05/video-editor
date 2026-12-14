// `npm run test:checks`: the template's own checks checked (planted errors must be caught, measured tables must
// match the code they describe). Each block names the rule it guards.
//   lint            scripts/lint.mts fires on every planted error in scripts/fixtures/lint/
//   shapes          layout.ts SHAPE_RADIUS / SHAPE_TRIANGLES match the real geometry (camera clearance, budget)
//   projection      kit/move.ts screenOf() equals three's PerspectiveCamera (the validator and the film agree)
//   clearance       assertCameraClear throws when the camera enters a prop's bounding sphere + near plane
//   glb             scripts/glb.mts counts triangles per node use, strips and fans included
//   panes           kit/panes.ts: gap > thickness + ½ width × sin(tilt)
//   sink            kit/joints.ts and check_joints.py share the default sink (½ radius + 15 %)
import {readFileSync, mkdtempSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import * as THREE from 'three';
import {runLint} from './lint.mts';
import {glbTriangles} from './glb.mts';
import {root} from './io.mts';
import {shapeGeometry} from '../src/families/shapes.ts';
import {SHAPE_RADIUS, SHAPE_TRIANGLES} from '../src/spec/layout.ts';
import {STAGE_CAM, NEAR, FAR, move3d, screenOf, assertCameraClear, type Move} from '../src/kit/move.ts';
import {paneProblems, paneGapNeeded} from '../src/kit/panes.ts';

const fails: string[] = [];
const ok = (cond: boolean, msg: string) => { if (!cond) fails.push(msg); };

// lint
{
  const r = runLint(join(root, 'scripts/fixtures/lint'));
  const all = r.problems.join('\n');
  for (const [what, rx] of [['nested component', /no-unstable-nested-components/], ['Math.random', /Math\.random/], ['Date.now', /Date\.now/],
    ['performance.now', /performance\.now/], ['crypto random', /randomUUID/], ['new Date()', /new Date\(\)/]] as const)
    ok(rx.test(all), `lint: planted ${what} not caught`);
}
// shapes
for (const name of Object.keys(SHAPE_RADIUS)) {
  const g = shapeGeometry(name);
  const p = g.attributes.position, v = new THREE.Vector3();
  let r = 0; for (let i = 0; i < p.count; i++) r = Math.max(r, v.fromBufferAttribute(p, i).length());
  const tris = (g.index ? g.index.count : p.count) / 3;
  ok(r <= SHAPE_RADIUS[name] + 1e-3 && r >= SHAPE_RADIUS[name] * 0.97, `shapes: ${name} bounding radius ${r.toFixed(3)}, table ${SHAPE_RADIUS[name]}`);
  ok(tris === SHAPE_TRIANGLES[name], `shapes: ${name} has ${tris} triangles, table ${SHAPE_TRIANGLES[name]}`);
}
// projection
for (const move of ['push', 'pan-left', 'pan-up', 'still'] as Move[]) for (const p of [0, 0.37, 1]) {
  const m = move3d(move, p, STAGE_CAM);
  const cam = new THREE.PerspectiveCamera(m.fov, 1080 / 1920, NEAR, FAR);
  cam.position.set(...m.pos); cam.lookAt(...m.look); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  for (const pt of [[0, 1.2, 0], [1.1, 0.4, -0.3], [-2, 3, 1]] as [number, number, number][]) {
    const t = new THREE.Vector3(...pt).project(cam), s = screenOf(m, pt);
    const tx = (t.x * 0.5 + 0.5) * 1080, ty = (-t.y * 0.5 + 0.5) * 1920;
    ok(Math.abs(tx - s.x) < 0.01 && Math.abs(ty - s.y) < 0.01, `projection: ${move} p${p} ${pt} three (${tx.toFixed(2)}, ${ty.toFixed(2)}) vs screenOf (${s.x.toFixed(2)}, ${s.y.toFixed(2)})`);
  }
}
// clearance
{
  let threw = false;
  try { assertCameraClear('push', STAGE_CAM, [{name: 'huge', center: [0, 1.2, 0], radius: 9.7}]); } catch { threw = true; }
  ok(threw, 'clearance: a prop swallowing the camera at the end of the push was not caught');
  let fine = true;
  try { assertCameraClear('push', STAGE_CAM, [{name: 'gear', center: [0, 1.2, 0], radius: 1.3}]); } catch { fine = false; }
  ok(fine, 'clearance: the template gear was refused');
}
// glb: one mesh with 2 triangle primitives (indexed 6 indices + non-indexed 9 verts) and a strip of 5 verts, used by
// two nodes (one a child), so 2 x (2 + 3 + 3) = 16 triangles
{
  const json = {asset: {version: '2.0'}, scene: 0, scenes: [{nodes: [0, 1]}], nodes: [{mesh: 0}, {children: [2]}, {mesh: 0}],
    meshes: [{primitives: [{attributes: {POSITION: 0}, indices: 1}, {attributes: {POSITION: 2}}, {attributes: {POSITION: 3}, mode: 5}]}],
    accessors: [{count: 4}, {count: 6}, {count: 9}, {count: 5}]};
  let s = JSON.stringify(json); while (s.length % 4) s += ' ';
  const head = Buffer.alloc(20); head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(20 + s.length, 8);
  head.writeUInt32LE(s.length, 12); head.writeUInt32LE(0x4e4f534a, 16);
  const f = join(mkdtempSync(join(tmpdir(), 'glb-')), 't.glb'); writeFileSync(f, Buffer.concat([head, Buffer.from(s)]));
  ok(glbTriangles(f) === 16, `glb: counted ${glbTriangles(f)} triangles, expected 16`);
}
// panes
ok(Math.abs(paneGapNeeded({thickness: 0.02, width: 1, tilt: Math.PI / 6}) - 0.27) < 1e-9, 'panes: gap needed for 0.02 thick, 1 wide, 30° should be 0.27');
ok(paneProblems([{name: 'a', gap: 0.25, thickness: 0.02, width: 1, tilt: Math.PI / 6}]).length === 1, 'panes: an intersecting pane was not caught');
ok(paneProblems([{name: 'a', gap: 0.3, thickness: 0.02, width: 1, tilt: Math.PI / 6}]).length === 0, 'panes: a clear pane was refused');
// sink
{
  const ts = readFileSync(join(root, 'src/kit/joints.ts'), 'utf8'), py = readFileSync(join(root, 'check_joints.py'), 'utf8');
  ok(/SINK = 0\.5 \* 1\.15/.test(ts) && /SINK = 0\.5 \* 1\.15/.test(py), 'sink: joints.ts and check_joints.py must share SINK = 0.5 * 1.15');
}

if (fails.length) { console.log(`✗ ${fails.length} check test(s) failed:\n  ${fails.join('\n  ')}`); process.exit(1); }
console.log('✓ checks: lint catches every planted error; shape radii and triangles match the geometry; screenOf = three; camera clearance, glb triangles, pane gaps and the sink default behave');
