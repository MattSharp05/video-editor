"""Contact check without rendering: Blender -b --factory-startup -P contact.py -- SHOT F0 F1 A B [OUT.json]
Builds one shot as scenes.py would, then for every frame F0..F1 measures, between the meshes whose names
start with A and those starting with B: the gap (smallest vertex-to-surface distance, 0 when touching) and
whether the surfaces cross (BVH overlap pairs). A and B may be comma lists of prefixes."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import scenes   # noqa: F401  (registers the shots)
from scenes import B

a = sys.argv[sys.argv.index("--") + 1:]
sid, f0, f1, pa, pb = a[0], int(a[1]), int(a[2]), tuple(a[3].split(",")), tuple(a[4].split(","))
out = a[5] if len(a) > 5 else None
rows = {r["id"]: r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots.json")))["shots"]}
fn = B.SHOTS[sid][0]
S = B.Shot(rows[sid])
s = B.reset()
s.frame_start, s.frame_end = 0, S.n - 1
fn(S)


def grab(prefixes):
    ok = lambda n: any(n == x[1:] if x.startswith("=") else n.startswith(x) for x in prefixes)     # "=Name" matches one object exactly
    obs = [o for o in s.objects if o.type == "MESH" and ok(o.name) and not o.hide_render]
    return obs


A, Bo = grab(pa), grab(pb)
print("[contact] A:", [o.name for o in A][:8], len(A), " B:", [o.name for o in Bo][:8], len(Bo))


def tree(obs, dg):
    verts, polys, pts = [], [], []
    for o in obs:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        mw = o.matrix_world
        n = len(verts)
        vs = [mw @ v.co for v in me.vertices]
        verts += vs
        pts += vs
        polys += [[n + i for i in p.vertices] for p in me.polygons]
        e.to_mesh_clear()
    return (BVHTree.FromPolygons(verts, polys) if polys else None), pts


RAY = Vector((.31, .17, .935)).normalized()


def parity(t, v):
    n, p = 0, v.copy()
    for _ in range(64):
        hit = t.ray_cast(p, RAY)
        if hit[0] is None:
            break
        n += 1
        p = hit[0] + RAY * 1e-4
    return n % 2 == 1


rep = []
for f in range(f0, f1 + 1):
    s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ta, va = tree(A, dg)
    tb, vb = tree(Bo, dg)
    cross = len(ta.overlap(tb)) if ta and tb else 0
    gap, depth, inside = None, 0.0, 0
    for v in va:                      # inside B when a ray from the vertex crosses B's surface an odd number of times
        loc, nrm, _, d = tb.find_nearest(v)
        if loc is None:
            continue
        if not os.environ.get("UNSIGNED") and parity(tb, v):     # UNSIGNED=1 for open surfaces (a flat strip has no inside)
            inside += 1
            depth = max(depth, d)
        else:
            gap = d if gap is None else min(gap, d)
    if inside:
        gap = 0.0
    rep.append({"frame": f, "t": round(f / 30, 3), "gap": round(gap, 4) if gap is not None else None,
                "inside_vertices": inside, "depth": round(depth, 4), "crossing_faces": cross})
    print(f"[contact] {sid} f{f:04d} gap {gap:.4f} inside {inside} depth {depth:.4f} crossing {cross}", flush=True)
if out:
    json.dump(rep, open(out, "w"), indent=1)
