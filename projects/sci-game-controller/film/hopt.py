"""Search a right-hand grip on the controller's handle: Blender -b --factory-startup -P hopt.py -- OUT.json [iterations]
Scores each pose by the controller's shape function (sdf.outer): no skin inside the plastic, fingertips and palm resting on it,
the wrist behind and outside the handle, the thumb over the top. Prints the best grip as JSON for hands.GRIP."""
import os, sys, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
import hands
import numpy as np
from mathutils import Euler
argv = sys.argv[sys.argv.index("--") + 1:]
out, iters = argv[0], int(argv[1]) if len(argv) > 1 else 400
S = B.Shot({"id": "x", "frames": 3, "words": []})
B.reset()
root = B.empty("PadRoot")
H = hands.Hand(S, "R", root, None, (9, -7, -4), hands.hand_frame((-.2, .95, .2), (-.85, 0, .5)), None)
for _m in [m for m in H.mesh.modifiers if m.type != "ARMATURE"]:     # keep the armature: without it the search scored an uncurled hand
    H.mesh.modifiers.remove(_m)
G = H.rig.parent
G.scale = (.88,) * 3
pb = H.rig.pose.bones
me = H.mesh
sc = bpy.context.scene


def set_pose(k, ki, spread):
    for f, js in hands.HOLD.items():
        m = ki if f == "index" else k
        for i, (fl, sp) in enumerate(js):
            n = f"{f}{i + 1}"
            rest = pb[n].bone.matrix_local.to_3x3()
            r = hands.R_("X", fl * m) @ hands.R_("Y", sp * spread)
            pb[n].rotation_mode = "QUATERNION"
            pb[n].rotation_quaternion = (rest.inverted() @ r @ rest).to_quaternion()


def thumb_pose(a0, a1, a2):
    for i, (fl, sp) in enumerate(((a0, 10), (a1, 0), (a2, 0))):
        n = f"thumb{i}"
        rest = pb[n].bone.matrix_local.to_3x3()
        r = hands.R_("Z", fl) @ hands.R_("X", sp)
        pb[n].rotation_mode = "QUATERNION"
        pb[n].rotation_quaternion = (rest.inverted() @ r @ rest).to_quaternion()


def evaluate(p):
    G.location = p["loc"]
    G.rotation_mode = "XYZ"
    G.rotation_euler = p["rot"]
    set_pose(p["k"], p["ki"], p["spread"])
    thumb_pose(*p["thumb"])
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    e = me.evaluated_get(dg)
    m = e.to_mesh()
    n = len(m.vertices)
    co = np.empty(n * 3); m.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    e.to_mesh_clear()
    W = np.array(me.matrix_world)
    v = co @ W[:3, :3].T + W[:3, 3]
    d = sdf.outer(v[:, 0], v[:, 1], v[:, 2])
    RW = H.rig.matrix_world
    pt = lambda b, tail=True: np.array(RW @ (pb[b].tail if tail else pb[b].head), dtype=float)
    tips = [pt(f"{f}3") for f in ("index", "middle", "ring", "pinky")]
    dt = [float(sdf.outer(*[np.array([q]) for q in t])[0]) for t in tips]
    th = pt("thumb2")
    palm = (pt("hand") + pt("middle1", False)) / 2
    wrist = pt("wrist", False)
    dpalm = float(sdf.outer(*[np.array([q]) for q in palm])[0])
    dth = float(sdf.outer(*[np.array([q]) for q in th])[0])
    pen = float(np.clip(-d, 0, None).mean()) * 60 + float((d < -.15).mean()) * 30
    touch = float(((d > -.08) & (d < .25)).mean())
    c = pen
    c += sum(abs(x - .55) for x in dt[1:]) * 1.2 + abs(dt[0] - .55) * .6
    c += abs(dpalm - 1.6) * 1.5
    c += max(0, wrist[1] + 9) * .5 + max(0, 4.5 - wrist[0]) * .5 + max(0, wrist[2] + 1) * .4 + max(0, -7 - wrist[2]) * .6    # wrist behind, outside, low
    c += float(np.linalg.norm(th - np.array([4.35, 1.6, 2.75]))) * float(os.environ.get("THUMB_W", 1.5))                          # thumb pad resting on the stick top (mirrored: left stick)
    c -= touch * 4
    rr = np.hypot(v[:, 0] - 4.35, v[:, 1] - 1.75)                                       # the stick cap (mirrored: the left stick)
    inside_cap = (rr < 1.12) & (v[:, 2] > 1.3) & (v[:, 2] < 2.34)
    c += float(inside_cap.mean()) * 400
    c += float(np.linalg.norm(tips[0] - np.array([4.75, 3.7, 1.2]))) * .5                # index finger resting on the trigger
    c += max(0, palm[2] + 1.2) * 1.5                                                     # palm under the handle
    c += sum(max(0, t[2] + .6) for t in tips[1:]) * 1.0                                  # fingers wrap underneath
    c += float((v[:, 2] > 2.3).mean()) * 40 + float(((v[:, 2] > 1.2) & (np.abs(v[:, 0]) < 5.2) & (v[:, 1] > -1.5)).mean()) * 30   # don't cover the face
    return c, dict(capfrac=round(float(inside_cap.mean()), 4), idx=[round(float(x), 1) for x in tips[0]], pen=round(pen, 3), touch=round(touch, 3), tips=[round(x, 2) for x in dt], palm=round(dpalm, 2), thumb=[round(float(x), 2) for x in th], thd=round(dth, 2), wrist=[round(float(x), 1) for x in wrist])


rng = random.Random(int(os.environ.get("SEED", 1)))
best = {k: v for k, v in hands.GRIP.items() if k != "scale"} if os.environ.get("FROM_GRIP") else dict(loc=[8.6, -6.6, -3.6], rot=[float(x) for x in hands.hand_frame((-.2, .95, .2), (-.85, 0, .5)).to_euler()], k=1.0, ki=.8, spread=1.0, thumb=[10, 10, 10])
if os.environ.get("START"):                                                          # continue from an earlier search result
    best = {k: v for k, v in json.load(open(os.environ["START"]))["best"].items() if k != "scale"}
bc, info = evaluate(best)
print("start", round(bc, 3), info, flush=True)
step = .5 if (os.environ.get("FROM_GRIP") or os.environ.get("START")) else 1.0
for it in range(iters):
    p = json.loads(json.dumps(best))
    s = step * (1 - .8 * it / iters)
    p["loc"] = [x + rng.gauss(0, 1.0 * s) for x in p["loc"]]
    p["rot"] = [x + rng.gauss(0, .18 * s) for x in p["rot"]]
    p["k"] = min(1.6, max(.3, p["k"] + rng.gauss(0, .15 * s)))
    p["ki"] = min(1.6, max(.2, p["ki"] + rng.gauss(0, .15 * s)))
    p["spread"] = min(2, max(-1, p["spread"] + rng.gauss(0, .2 * s)))
    p["thumb"] = [min(90, max(-90, x + rng.gauss(0, 14 * s))) for x in p["thumb"]]
    c, inf = evaluate(p)
    if c < bc:
        best, bc, info = p, c, inf
        print(it, round(bc, 3), info, flush=True)
evaluate(best)
best["scale"] = .88
info["cap"] = int(evaluate(best)[1] is None)
json.dump(dict(best=best, cost=bc, info=info), open(out, "w"), indent=1)
print("BEST", json.dumps(best))
