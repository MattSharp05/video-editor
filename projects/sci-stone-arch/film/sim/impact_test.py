"""Can the stones stand whole and then chip and break as they land? Adds impact fracture, chips and dust to arch_test.
  Blender -b --python-exit-code 1 -P impact_test.py -- strength min_size"""
import os, sys
strength, size = (float(x) for x in sys.argv[sys.argv.index("--") + 1:][:2])
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, "arch_test.py")).read()
src = src.replace("    physika.bake()", f'''    for o in stones:
        if o is not stones[pulled]:
            physika.fracture(o, mode="impact", material="stone", strength={strength}, min_size={size})
    rest_ = [o for o in stones if o is not stones[pulled]]
    physika.debris(rest_, material="concrete"); physika.smoke(rest_, voxel=0.08)
    rep = physika.bake()
    print("RESULT report", {{k: rep[k] for k in rep if not isinstance(rep[k], (list, dict)) or len(str(rep[k])) < 300}})''')
src = src.replace('f"test-{mode}-{pulled}.blend"', f'"impact-{strength}-{size}.blend"')
sys.argv = ["x", "--", "physika", "pull", "i=3"]
exec(compile(src, "arch_test.py", "exec"), {"__file__": os.path.join(here, "arch_test.py"), "__name__": "__main__"})
n = [o for o in bpy.data.objects if o.rigid_body] if "bpy" in globals() else []
