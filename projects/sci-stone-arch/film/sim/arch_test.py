"""Feasibility: does a ring of loose wedge stones stand with no bonds, and fall when one is pulled?
  Blender -b --python-exit-code 1 -P arch_test.py -- physika|blender stand|pull [n=13 t=0.6 f=0.7 i=6 speed=24]
1 unit = 1 m. Needs the normal Blender profile (Physika add-on). Prints RESULT lines; scratch .blend in ../out/sim."""
import math, sys, time
import bpy, numpy as np
engine, mode, *rest = sys.argv[sys.argv.index("--") + 1:]
opt = dict(a.split("=") for a in rest)   # n= stones, t= ring thickness, f= friction, i= pulled stone, speed= frames to pull 3 m
N, RI, DEPTH, FPS, END, PULL = int(opt.get("n", 13)), 2.0, 1.0, 30, 300, 120
RO, FRICTION, SPEED = RI + float(opt.get("t", 0.6)), float(opt.get("f", 0.7)), int(opt.get("speed", 24))
pulled = int(opt.get("i", N // 2))
bpy.ops.wm.read_homefile(use_empty=True)
s = bpy.context.scene
s.render.fps, s.frame_start, s.frame_end = FPS, 1, END


def body(name, verts, faces, kind, loc):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); o.location = loc
    s.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.rigidbody.object_add(type=kind)
    r = o.rigid_body
    r.collision_shape, r.friction, r.restitution = "CONVEX_HULL", FRICTION, 0.0
    r.use_margin, r.collision_margin = True, 0.0
    return o


def box(name, size, loc):
    x, y, z = (v / 2 for v in size)
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    return body(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], "PASSIVE", loc)


box("Floor", (30, 30, 1), (0, 0, -0.5))
for sx in (-1, 1):   # piers: the arch rests on them and they cannot move
    box(f"Pier{sx}", (1.2, 1.4, 1.5), (sx * (RI + 0.4), 0, 0.75))
stones = []
for i in range(N):
    a, b = math.pi * i / N, math.pi * (i + 1) / N
    quad = [(RI * math.cos(a), RI * math.sin(a)), (RO * math.cos(a), RO * math.sin(a)),
            (RO * math.cos(b), RO * math.sin(b)), (RI * math.cos(b), RI * math.sin(b))]
    cx, cz = sum(p[0] for p in quad) / 4, sum(p[1] for p in quad) / 4
    v = [(x - cx, y, z - cz) for y in (-DEPTH / 2, DEPTH / 2) for x, z in quad]
    o = body(f"V{i:02}", v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], "ACTIVE", (cx, 0, cz + 1.5))
    o.rigid_body.mass = 2400 * DEPTH * math.pi / N * (RO**2 - RI**2) / 2
    stones.append(o)
if mode == "pull":   # free until PULL, then drawn straight out along the opening
    k = stones[pulled]
    k.rigid_body.kinematic = False; k.rigid_body.keyframe_insert("kinematic", frame=PULL)
    k.rigid_body.kinematic = True; k.rigid_body.keyframe_insert("kinematic", frame=PULL + 1)
    y0 = k.location.y
    k.keyframe_insert("location", frame=PULL + 1)
    k.location.y = y0 - 3; k.keyframe_insert("location", frame=PULL + 1 + SPEED)
    k.location.y = y0
w = s.rigidbody_world
w.substeps_per_frame, w.solver_iterations, w.point_cache.frame_end = 20, 60, END
s.frame_set(1)
t = time.perf_counter()
if engine == "physika":
    import os, physika
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "out", "sim", f"test-{mode}-{pulled}.blend")))
    physika.bake()
else:
    bpy.ops.ptcache.bake_all(bake=True)
bake = time.perf_counter() - t
P = []
for f in range(1, END + 1):
    s.frame_set(f)
    P.append([o.matrix_world.translation[:] for o in stones])
P = np.array(P)
m = np.linalg.norm(P - P[0], axis=2) * 1000
print(f"RESULT {engine} {mode} n={N} t={RO-RI:.2f} f={FRICTION} speed={SPEED} pulled={pulled if mode == 'pull' else None} bake {bake:.2f}s  max move mm: f30 {m[29].max():.2f} f{PULL} {m[PULL-1].max():.2f} f150 {m[149].max():.1f} f{END} {m[-1].max():.1f}")
if mode == "pull":
    drop = np.delete(P[0, :, 2] - P[-1, :, 2], pulled)
    print(f"RESULT   {'FELL' if (drop > 1).sum() >= N / 3 else 'HELD'}: {(drop > 1).sum()} of {N-1} stones dropped over 1 m; largest drop {drop.max():.2f} m")
