"""Measure contact in a shot, frame by frame, without rendering.
Blender -b --factory-startup -P measure.py -- --shot s10,s11 --out out/contact.json

Per frame and pin, from the evaluated meshes in world space:
  key_gap   signed gap between bottom pin i and the key blade (min over both meshes' vertices; < 0 = the parts overlap)
  stack_gap bottom of top pin i minus top of bottom pin i (0 = touching; only while the plug hasn't turned)
  shear     top of bottom pin i minus the plug's edge R (0 = the gap sits exactly on the line)
"""
import json
import os
import sys

import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes  # noqa: E402  (registers the shots)
from scenes import B, R  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
shots = argv[argv.index("--shot") + 1].split(",")
out = argv[argv.index("--out") + 1]
here = os.path.dirname(os.path.abspath(__file__))
rows = {r["id"]: r for r in json.load(open(os.path.join(here, "shots.json")))["shots"]}
res = json.load(open(out)) if os.path.exists(out) else {}


def world(ob, dg):
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in me.vertices]
    fs = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear()
    return vs, fs


def inside(v, tree):
    """Ray parity along a slightly skewed direction: odd hits = inside the closed mesh."""
    from mathutils import Vector
    d, o, n = Vector((.013, .007, 1)).normalized(), v.copy(), 0
    for _ in range(40):
        hit = tree.ray_cast(o, d)
        if hit[0] is None:
            break
        n += 1
        o = hit[0] + d * 1e-5
    return n % 2 == 1


def signed(vs, tree):
    """Smallest signed distance from points to a closed mesh (negative inside, by ray parity)."""
    best = 1e9
    for v in vs:
        loc, nrm, _, d = tree.find_nearest(v)
        if loc is None:
            continue
        best = min(best, -d if inside(v, tree) else d)
    return best


for sid in shots:
    fn, _, _ = B.SHOTS[sid]
    S = B.Shot(rows[sid])
    s = B.reset()
    s.frame_start, s.frame_end = 0, S.n - 1
    fn(S)
    obs = bpy.data.objects
    blade = next((o for o in obs if o.name.endswith("Blade") and o.visible_get() and not o.name.startswith("WK")), None)
    reds = sorted([o for o in obs if o.name.startswith("Red") and o.type == "MESH"], key=lambda o: o.name)
    blues = sorted([o for o in obs if o.name.startswith("Blue") and o.type == "MESH"], key=lambda o: o.name)
    frames = []
    for f in range(0, S.n, 2):
        s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        row = {"f": f}
        if blade:
            bv, bf = world(blade, dg)
            bt = BVHTree.FromPolygons(bv, bf)
            near = [v for v in bv]
        for i, (r_, b_) in enumerate(zip(reds, blues)):
            rv, rf = world(r_, dg)
            rz = [v.z for v in rv]
            bz = [v.z for v in world(b_, dg)[0]]
            p = {"stack_gap": round(min(bz) - max(rz), 4), "shear": round(max(rz) - R, 4)}
            if blade:
                rt = BVHTree.FromPolygons(rv, rf)
                low = [v for v in rv if v.z < min(rz) + .35]
                cand = [v for v in near if abs(v.x - rv[0].x) < .6 or True]
                g = min(signed(low, bt), signed([v for v in bv if min(abs(v.x - q.x) for q in low[:1]) < .5], rt))
                p["key_gap"] = round(g, 4)
                p["overlap_faces"] = len(bt.overlap(rt))
            row[f"pin{i}"] = p
        frames.append(row)
    res[sid] = frames
    print("[measure]", sid, len(frames), "frames", flush=True)
json.dump(res, open(out, "w"), indent=0)
