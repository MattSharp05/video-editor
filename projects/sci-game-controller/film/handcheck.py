"""Hand pose check without rendering: Blender -b --factory-startup -P handcheck.py -- OUT.npz [t]
Builds the controller and both hands, evaluates the posed meshes and saves world-space points for plotting (handplot.py)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
import hands, json as _j
from hands import both
if os.environ.get("GRIP"):
    g = _j.loads(os.environ["GRIP"]); hands.GRIP.clear(); hands.GRIP.update(g.get("best", g))
import numpy as np
out = sys.argv[sys.argv.index("--") + 1]
t = float(sys.argv[sys.argv.index("--") + 2]) if len(sys.argv) > sys.argv.index("--") + 2 else 0
S = B.Shot({"id": "x", "frames": 30, "words": []})
B.reset()
P = Pad(S, stick=lambda t: (0, 0))
H = both(S, P, thumbL=(lambda t: (STICK_L[0] + .2, STICK_L[1] - .2, CAP + .45)) if os.environ.get("IK") else None, thumbR=(lambda t: (FACE[0] - .1, FACE[1] - .3, 2.25)) if os.environ.get("IK") else None)
bpy.context.scene.frame_set(int(t * 30))
dg = bpy.context.evaluated_depsgraph_get()
D = {}
for o in bpy.context.scene.objects:
    if o.type != "MESH" or o.hide_render:
        continue
    k = "hand" + o.parent.parent.parent.name[-1] if o.name.startswith("Hand") else ("pad" if o.name.startswith(("shell", "stick_cap", "trigger")) else None)
    if not k:
        continue
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    mw = o.matrix_world
    v = np.array([list(mw @ x.co) + list((mw.to_3x3() @ x.normal).normalized()) for x in me.vertices])
    e.to_mesh_clear()
    D[k] = np.concatenate([D[k], v]) if k in D else v
for side, h in H.items():
    pb = h.rig.pose.bones
    for b in pb:
        D[f"bone_{side}_{b.name}"] = np.array([h.rig.matrix_world @ b.tail])
np.savez(out, **D)
print("saved", {k: v.shape for k, v in D.items() if not k.startswith("bone")})
