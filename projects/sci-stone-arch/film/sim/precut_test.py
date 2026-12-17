"""Stones cut beforehand into bonded pieces: bonds only INSIDE a stone, none between stones. Do they stand whole, then chip on landing?
  Blender -b --python-exit-code 1 -P precut_test.py -- strength count"""
import os, sys
strength, count = sys.argv[sys.argv.index("--") + 1:][:2]
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "arch_test.py")).read()
src = src.replace("    physika.bake()", f'''    import mathutils
    others = [o for i, o in enumerate(stones) if i != pulled]
    before = set(bpy.data.objects)
    for k, o in enumerate(others):
        physika.fracture(o, material="stone", count={count}, seed=k + 1, strength={strength}, detail=0)
    physika.debris(others, material="concrete"); physika.smoke(others, voxel=0.08)
    rep = physika.bake()
    pieces = [o for o in bpy.data.objects if o.rigid_body and o.rigid_body.type == "ACTIVE" and o is not stones[pulled]]
    s.frame_set(1); p0 = {{o: o.matrix_world.translation.copy() for o in pieces}}
    for f in (60, {{0}}, 150, 200, 300):
        s.frame_set(f or PULL)
        mv = [(o.matrix_world.translation - p0[o]).length * 1000 for o in pieces]
        print("RESULT pieces", len(pieces), "frame", f or PULL, "max move mm", round(max(mv), 2), "fallen >1 m", sum(o.matrix_world.translation.z < p0[o].z - 1 for o in pieces))
    print("RESULT breaks", rep["breaks"], rep["modules"], rep["timings"]); sys.exit(0)''').replace("{{0}}", "0").replace("{0}, 150", "0, 150")
src = src.replace('f"test-{mode}-{pulled}.blend"', f'"precut-{strength}-{count}.blend"')
sys.argv = ["x", "--", "physika", "pull", "i=3"]
exec(compile(src, "arch_test.py", "exec"), {"__file__": os.path.join(here, "arch_test.py"), "__name__": "__main__"})
