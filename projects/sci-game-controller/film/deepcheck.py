"""Skin through the plastic, no render: Blender -b --factory-startup -P deepcheck.py -- SHOT FRAME
Builds the shot, takes both posed hands into the controller's own space and counts vertices inside the controller's outer
surface (sdf.outer < 0) and those deeper than the shell wall (< -WALL), which show inside the hollow when the shell is clear.
contact.py cannot see these: a vertex in the hollow is 'outside' the shell's solid."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import scenes   # noqa: F401
from scenes import B
import sdf

sid, f = sys.argv[sys.argv.index("--") + 1], int(sys.argv[sys.argv.index("--") + 2])
rows = {r["id"]: r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots.json")))["shots"]}
S = B.Shot(rows[sid])
s = B.reset()
B.SHOTS[sid][0](S)
s.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get()
pad = next(o for o in s.objects if o.name.startswith("Pad") and o.type == "EMPTY")
inv = np.array(pad.matrix_world.inverted())
for o in s.objects:
    if o.type != "MESH" or not o.name.startswith("Hand"):
        continue
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    e.to_mesh_clear()
    W = inv @ np.array(o.matrix_world)
    v = co @ W[:3, :3].T + W[:3, 3]
    d = sdf.outer(v[:, 0], v[:, 1], v[:, 2])
    print(f"[deep] {sid} f{f} {o.name}: inside {int((d < 0).sum())}, deeper than the wall {int((d < -sdf.WALL).sum())}, deepest {float(-d.min()):.3f}", flush=True)
