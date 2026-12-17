"""The film's three collapses, baked once in Physika (normal Blender profile, add-on enabled) and saved as plain arrays the
render scenes can read with --factory-startup.
  Blender -b --python-exit-code 1 -P bake.py -- side|top|thin|slide|stand [floor friction]
The arch stands on two end blocks that are free to slide on slippery ground; only their weight holds them. `slide` = same blocks, 40 times lighter.
(bake_on_piers.py: fixed blocks; bake_gully.py: blocks beside the feet, dropped because the side pull then depends on which stone.)
Writes ../out/sim/<case>.npz: verts/faces of every piece, its 4x4 pose per frame (60 fps), and the same for every chip. 1 unit = 1 m. No bonds between stones: each stone is 8 pieces bonded only to each other (strength 5)."""
import json, math, os, random, sys, time
import bpy, numpy as np, physika
case, *rest_ = sys.argv[sys.argv.index("--") + 1:]
MU = float(rest_[0]) if rest_ else .12                                     # ground friction, a setting
T, PULLED = {"side": (.6, 9), "top": (.6, 6), "thin": (.3, 6), "slide": (.6, None), "stand": (.6, None)}.get(case) or (float(case.split("-")[0]), int(case.split("-")[1]))        # or RING-STONE, e.g. .6-11      # stone 0 = right foot, 12 = left foot
N, RI, DEPTH, FPS, PULL, END = 13, 2.0, 1.0, 60, 60, 60 + 60 * 6
RO, SPEED, FR = RI + T, 40, .7
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "out", "sim"); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_homefile(use_empty=True)
s = bpy.context.scene
s.render.fps, s.frame_start, s.frame_end = FPS, 1, END


def body(name, verts, faces, kind, loc):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); o.location = loc
    s.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    bpy.ops.rigidbody.object_add(type=kind)
    r = o.rigid_body
    r.collision_shape, r.friction, r.restitution, r.use_margin, r.collision_margin = "CONVEX_HULL", FR, 0.0, True, 0.0
    return o


def box(name, size, loc):
    x, y, z = (v / 2 for v in size)
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    return body(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], "PASSIVE", loc)


BW, BD, BZ = 1.6, 1.6, 1.5                                             # end blocks: free to slide, held only by their weight
floor = box("Floor", (40, 40, 1), (0, 0, -.5)); floor.rigid_body.friction = MU
piers = []
for sx in (-1, 1):
    b = box(f"Pier{sx}", (BW, BD, BZ), (sx * (RI - .2 + BW / 2), 0, BZ / 2))
    b.rigid_body.type = "ACTIVE"; b.rigid_body.mass = (60 if case == "slide" else 2400) * BW * BD * BZ
    piers.append(b)
stones = []
for i in range(N):
    a, b = math.pi * i / N, math.pi * (i + 1) / N
    q = [(RI * math.cos(a), RI * math.sin(a)), (RO * math.cos(a), RO * math.sin(a)), (RO * math.cos(b), RO * math.sin(b)), (RI * math.cos(b), RI * math.sin(b))]
    cx, cz = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
    o = body(f"V{i:02}", [(x - cx, y, z - cz) for y in (-DEPTH / 2, DEPTH / 2) for x, z in q],
             [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], "ACTIVE", (cx, 0, cz + BZ))
    o.rigid_body.mass = 2400 * DEPTH * math.pi / N * (RO**2 - RI**2) / 2
    stones.append(o)
k = None
if PULLED is not None:
    k = stones[PULLED]; r = k.rigid_body
    r.kinematic = False; r.keyframe_insert("kinematic", frame=PULL)
    r.kinematic = True; r.keyframe_insert("kinematic", frame=PULL + 1)
    y0 = k.location.y
    for f in range(PULL + 1, PULL + 1 + SPEED + 1):                             # eased out towards the camera (-y)
        u = (f - PULL - 1) / SPEED
        k.location.y = y0 - 3.2 * u * u * (3 - 2 * u); k.keyframe_insert("location", frame=f)
    k.location.y = y0
others = [o for o in stones if o is not k]
owner = {}
for i, o in enumerate(others):
    nm = int(o.name[1:3]); was = set(bpy.data.objects)
    physika.fracture(o, material="stone", count=8, seed=40 + nm, strength=5, detail=0)
    for p in [x for x in bpy.data.objects if x.rigid_body and (x not in was or x is o)]: owner[p.name] = nm
if k: owner[k.name] = PULLED
physika.debris(others, material="concrete", amount=1.5)
w = s.rigidbody_world
w.substeps_per_frame, w.solver_iterations, w.point_cache.frame_end = 12, 60, END
s.frame_set(1)
path = os.path.abspath(os.path.join(OUT, f"film-{case}.blend"))
bpy.ops.wm.save_as_mainfile(filepath=path)
t = time.perf_counter(); rep = physika.bake(); bake = time.perf_counter() - t
bpy.ops.wm.save_as_mainfile(filepath=path)
for n, b in enumerate(piers): owner[b.name] = 100 + n                        # 100 = left block, 101 = right
P = [o for o in s.objects if o.rigid_body and o.rigid_body.type == "ACTIVE" and o.name in owner]
CH = {}                                             # chip id -> {frame: 4x4}; Physika instances them on "Physika Aggregate"
M = np.zeros((END, len(P), 4, 4), np.float32)
for f in range(1, END + 1):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    M[f - 1] = [np.array(o.matrix_world) for o in P]
    for it in dg.object_instances:
        if it.is_instance and it.parent and it.parent.original.name.startswith("Physika Aggregate"):
            CH.setdefault(tuple(it.persistent_id)[:2], {})[f - 1] = np.array(it.matrix_world, np.float32)
ids = sorted(CH); C = np.zeros((END, len(ids), 4, 4), np.float32)                 # all zeros = not born yet
for n, key in enumerate(ids):
    for f, m in CH[key].items(): C[f, n] = m
d = dict(poses=M, stone=np.array([owner[o.name] for o in P]), pulled=-1 if PULLED is None else PULLED, pull=PULL, ring=T, mu=MU, fps=FPS,
         vn=np.array([len(o.data.vertices) for o in P]), verts=np.concatenate([np.array([v.co[:] for v in o.data.vertices], np.float32) for o in P]),
         faces=json.dumps([[list(p.vertices) for p in o.data.polygons] for o in P]))
d["chips"] = C
np.savez_compressed(os.path.join(OUT, f"{case}.npz"), **d)
mv = np.linalg.norm(M[:, :, :3, 3] - M[0, :, :3, 3], axis=2)
free = (d["stone"] != (-1 if PULLED is None else PULLED)) & (d["stone"] < 100)
land = M[0, free, 2, 3] - M[-1, free, 2, 3]
top_end = float((M[-1, free][:, 2, 3]).max())
blk = d['stone'] >= 100
row = dict(setup="free-blocks", case=case, mu=MU, highest_end_m=round(top_end, 2), blocks_slid_m=round(float(mv[-1, blk].max()), 3), max_move_m=round(float(mv[-1, free].max()), 3), foot_out_m=round(float(M[-1][d['stone'] == 0][:, 0, 3].mean() - M[0][d['stone'] == 0][:, 0, 3].mean()), 2), bake_s=round(bake, 2), pieces=len(P), breaks=rep["breaks"], chips=rep["modules"].get("debris"), moved_before_pull_mm=round(float(mv[PULL - 1].max() * 1000), 3),
           fell_over_1m=int((land > 1).sum()), largest_drop_m=round(float(land.max()), 2), chips_exported=len(ids), last_second_mm=round(float(np.linalg.norm(M[-1, :, :3, 3] - M[-60, :, :3, 3], axis=1).max() * 1000), 1))
print("RESULT", json.dumps(row)); open(os.path.join(OUT, "bakes.jsonl"), "a").write(json.dumps(row) + "\n")
