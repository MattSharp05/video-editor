"""Measure, frame by frame, whether the last gear's teeth cut into the fork's jewels in a saved shot (no render).

  scenes.py -- --shot s09 --frames 0 --resume --save --out out/measure   (writes out/measure/s09/scene.blend)
  Blender -b out/measure/s09/scene.blend -P measure_contact.py -- [step]

Per frame: face pairs touching or crossing (BVH overlap), the smallest gap from a tooth vertex to each jewel's surface,
and how deep the deepest tooth vertex sits inside the jewel (each jewel is convex; negative = outside).
"""
import sys
import bpy
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
step = int(argv[0]) if argv else 1
s = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
tooth = next(o for o in s.objects if o.name.startswith("EscT"))
jewels = [o for o in s.objects if o.name.startswith("Pallet")]


def world(o):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in m.vertices]
    fs = [tuple(p.vertices) for p in m.polygons]
    e.to_mesh_clear()
    return vs, fs


worst = []
for f in range(s.frame_start, s.frame_end + 1, step):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    tv, tf = world(tooth)
    bt = BVHTree.FromPolygons(tv, tf)
    row = []
    for j in jewels:
        jv, jf = world(j)
        bj = BVHTree.FromPolygons(jv, jf)
        cut = len(bt.overlap(bj))
        gap = min((bj.find_nearest(v)[3] for v in tv if (v - jv[0]).length < 3.0), default=99.0)
        # each jewel is a convex prism: a tooth vertex is inside it when it lies behind every face plane
        m = j.evaluated_get(dg).to_mesh(); mw = j.evaluated_get(dg).matrix_world; nm = mw.to_3x3().inverted().transposed()
        planes = [((mw @ p.center), (nm @ p.normal).normalized()) for p in m.polygons]
        j.evaluated_get(dg).to_mesh_clear()
        depth = max((min(-(v - c).dot(n) for c, n in planes) for v in tv), default=-99.0)
        row.append((j.name, cut, round(gap, 4), round(depth, 4)))
    worst.append((f, row))
    print(f, row, flush=True)
deep = max(d for _, r in worst for _, _, _, d in r)
print("deepest tooth vertex inside a jewel (negative = none inside; units, a tooth is 0.22 thick):", round(deep, 4))
print("smallest tooth-to-jewel gap over the shot:", min(g for _, r in worst for _, _, g, _ in r))
