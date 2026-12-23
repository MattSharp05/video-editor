// Triangle count of a .glb (binary glTF 2.0), as the film draws it: every triangle primitive (mode 4, or 5/6 strips
// and fans) of every mesh, once per node that uses the mesh, in the default scene. Reads only the JSON chunk.
//   node scripts/glb.mts public/models/x.glb [...]   -> prints each file's triangles; exit 1 over the 300k budget
// The validator (validate.mts) reads every glb the spec names through this, so a declared `triangles` can't drift.
import {readFileSync} from 'node:fs';
import {isMain} from './io.mts';

const TRIANGLE_BUDGET = 300_000; // = src/spec/layout.ts (Matthew, 2026-12-14)

type Gltf = {scene?: number; scenes?: {nodes?: number[]}[]; nodes?: {mesh?: number; children?: number[]}[];
  meshes?: {primitives: {mode?: number; indices?: number; attributes: Record<string, number>}[]}[]; accessors?: {count: number}[]};

export const glbJson = (buf: Buffer): Gltf => {
  if (buf.readUInt32LE(0) !== 0x46546c67) throw new Error('not a binary glTF (.glb): bad magic');
  const len = buf.readUInt32LE(12), type = buf.readUInt32LE(16);
  if (type !== 0x4e4f534a) throw new Error('first glb chunk is not JSON');
  return JSON.parse(buf.subarray(20, 20 + len).toString('utf8'));
};

export const meshTriangles = (g: Gltf, m: number) => (g.meshes?.[m]?.primitives ?? []).reduce((n, p) => {
  const mode = p.mode ?? 4;
  const count = p.indices !== undefined ? g.accessors![p.indices].count : g.accessors![p.attributes.POSITION].count;
  return n + (mode === 4 ? Math.floor(count / 3) : mode === 5 || mode === 6 ? Math.max(0, count - 2) : 0);
}, 0);

export const glbTriangles = (file: string): number => {
  const g = glbJson(readFileSync(file));
  const roots = g.scenes?.[g.scene ?? 0]?.nodes ?? (g.nodes ?? []).map((_, i) => i);
  let n = 0;
  const seen = new Set<number>();
  const walk = (i: number) => {
    if (seen.has(i)) return; // a malformed cycle
    seen.add(i);
    const node = g.nodes?.[i];
    if (!node) return;
    if (node.mesh !== undefined) n += meshTriangles(g, node.mesh);
    for (const c of node.children ?? []) walk(c);
    seen.delete(i); // the same node may be reached again through another parent: count each use
  };
  roots.forEach(walk);
  return n;
};

if (isMain(import.meta.url)) {
  let bad = 0;
  for (const f of process.argv.slice(2)) {
    const n = glbTriangles(f);
    const over = n > TRIANGLE_BUDGET;
    bad += over ? 1 : 0;
    console.log(`${over ? '✗' : '✓'} ${f}: ${n} triangles${over ? `, over the ${TRIANGLE_BUDGET} budget per object` : ''}`);
  }
  process.exit(bad ? 1 : 0);
}
