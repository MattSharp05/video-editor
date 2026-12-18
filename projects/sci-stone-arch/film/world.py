"""The stone arch world. 1 unit = 1 m. The arch stands in the XZ plane, seen from -y; its feet rest on two end blocks (top at z = 1.5).
Stone 0 is the right foot, 6 the top, 12 the left foot, as in sim/bake.py.

Colour language: gold = the squeeze and nothing else. Stones are cool cream, end blocks dark granite, cardboard = a block with no weight,
the plunger is red. Outdoors explains; the dark grid room is the computer test.
Helpers marked (thunder) come from projects/sci-thunder-boom/film/world.py."""
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../lab/blender-science-run"))
import bsci as B  # noqa: E402

sin, cos, pi = math.sin, math.cos, math.pi
N, RI, DEPTH, Z0 = 13, 2.0, 1.0, 1.5
GOLD, CHALK, RED = (1.0, .34, .006), (.92, .96, 1.0), (.62, .035, .03)
UP = -.035


# ---------------------------------------------------------------- node helpers (thunder)
def nodes(m):
    return m.node_tree.nodes.new, m.node_tree.links.new


def math_(m, op, a, b=None, clamp=False):
    NN, L = nodes(m)
    n = NN("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L(v, n.inputs[i])
    return n.outputs[0]


def step_(m, v, lo, hi, a=0.0, b=1.0):
    NN, L = nodes(m)
    n = NN("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHSTEP"
    L(v, n.inputs["Value"])
    for k, q in (("From Min", lo), ("From Max", hi), ("To Min", a), ("To Max", b)):
        if isinstance(q, (int, float)):
            n.inputs[k].default_value = q
        else:
            L(q, n.inputs[k])
    return n.outputs[0]


def mix_(m, f, a, b):
    NN, L = nodes(m)
    n = NN("ShaderNodeMix")
    n.data_type = "RGBA"
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, (int, float)):
            n.inputs[k].default_value = v
        elif isinstance(v, tuple):
            n.inputs[k].default_value = (*v[:3], 1)
        else:
            L(v, n.inputs[k])
    return n.outputs[2]


def value(m, S=None, fn=None, v=0.0):
    n = m.node_tree.nodes.new("ShaderNodeValue")
    n.outputs[0].default_value = v
    if fn:
        B.track(n.outputs[0], "default_value", fn, S)
    return n.outputs[0]


def attr(m, name, kind="GEOMETRY", out="Fac"):
    n = m.node_tree.nodes.new("ShaderNodeAttribute")
    n.attribute_type, n.attribute_name = kind, name
    return n.outputs[out]


def prop(ob, name, fn, S):
    """A per-object number the shared materials read; only changes are keyed."""
    last = None
    for f in range(-1, S.n + 2):
        v = float(fn(f / B.FPS))
        if last is None or abs(v - last) > 1e-4:
            if last is not None and f > 0:
                ob.keyframe_insert(f'["{name}"]', frame=f - 1)
            ob[name] = v
            ob.keyframe_insert(f'["{name}"]', frame=f)
            last = v


def bloom(S, size=.5, strength=.45, threshold=1.6):
    """(thunder) Lens glow from the real light values."""
    s = bpy.context.scene
    ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
    s.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    NN, L = ng.nodes.new, ng.links.new
    rl, gl, go = NN("CompositorNodeRLayers"), NN("CompositorNodeGlare"), NN("NodeGroupOutput")
    gl.inputs["Type"].default_value = "Bloom"
    for k, v in (("Threshold", threshold), ("Strength", strength), ("Size", size), ("Smoothness", .6)):
        gl.inputs[k].default_value = v
    L(rl.outputs["Image"], gl.inputs["Image"])
    L(gl.outputs["Image"], go.inputs[0])
    s.render.use_compositing = True


def cam(S, fn, lens=35, fstop=None, focus=None, shift=UP, jolts=()):
    """fn(t) -> (loc, target[, lens]). jolts: [(time, size)] small knocks that die away."""
    def f(t):
        r = fn(t)
        j = sum(a * math.exp(-(t - at) * 9) * sin((t - at) * 62) for at, a in jolts if t >= at)
        return (Vector(r[0]) + Vector((j * .5, 0, j)), Vector(r[1]) + Vector((0, 0, j * .6))) + tuple(r[2:])
    c = B.camera(f, S, lens, fstop, focus)
    c.data.shift_y = shift
    return c


def orbit(c, r, a, el):
    a, el = math.radians(a), math.radians(el)
    return Vector((c[0] + r * sin(a) * cos(el), c[1] - r * cos(a) * cos(el), c[2] + r * sin(el)))


# ---------------------------------------------------------------- stone
def stone_mat(name="Stone", kind="stone"):
    """One material for every stone. Reads per object: gL / gR = gold on its two joint faces, ghost = 0..1 gone, tint.
    kind: stone | glass | jelly."""
    if name in B.CACHE:
        return B.CACHE[name]
    m = B.mat(name, (.5, .5, .5), .86, spec=.25)
    NN, L = nodes(m)
    b = B.bsdf(m)
    rest = attr(m, "rest", out="Vector")
    u = attr(m, "u")
    tint = attr(m, "tint", "OBJECT")
    # gold: hugging each joint face, plus a faint wash through the stone
    gl, gr = attr(m, "gL", "OBJECT"), attr(m, "gR", "OBJECT")
    w = .10 if kind == "stone" else .16
    near = lambda s: math_(m, "POWER", step_(m, math_(m, "MULTIPLY", u, s), 1 - 4 * w, 1.0), 2.2)
    g = math_(m, "ADD", math_(m, "MULTIPLY", near(-1.0), gl), math_(m, "MULTIPLY", near(1.0), gr))
    n1 = NN("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 2.2, 7
    n2 = NN("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 17, 6
    for n in (n1, n2):
        L(rest, n.inputs["Vector"])
    if kind == "stone":
        c = mix_(m, tint, (.40, .365, .315), (.205, .215, .235))
        c = mix_(m, step_(m, n1.outputs[0], .35, .68, 0, .55), c, (.47, .43, .37))
        c = mix_(m, step_(m, n2.outputs[0], .56, .72, 0, .55), c, (.20, .20, .21))
        ge = NN("ShaderNodeNewGeometry")                                  # worn, paler edges
        c = mix_(m, step_(m, ge.outputs["Pointiness"], .52, .60, 0, .65), c, (.62, .57, .50))
        L(c, b.inputs["Base Color"])
        bp = NN("ShaderNodeBump"); bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .55, .03
        L(math_(m, "ADD", n2.outputs[0], math_(m, "MULTIPLY", n1.outputs[0], .8)), bp.inputs["Height"])
        L(bp.outputs["Normal"], b.inputs["Normal"])
    elif kind == "jelly":
        c = mix_(m, tint, (.80, .10, .16), (.90, .20, .22))
        L(c, b.inputs["Base Color"])
        for k, v in (("Roughness", .16), ("Coat Weight", .7), ("Subsurface Weight", .75), ("Subsurface Scale", .35), ("Specular IOR Level", .5)):
            b.inputs[k].default_value = v
        b.inputs["Subsurface Radius"].default_value = (1, .35, .3)
        b.subsurface_method = "BURLEY"
    b.inputs["Emission Color"].default_value = (*GOLD, 1)
    L(math_(m, "MULTIPLY", g, 1.45 if kind != "jelly" else 1.5), b.inputs["Emission Strength"])
    out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    if kind == "glass":
        lw = NN("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .35
        tr, em, gs, a1, a2, mx = NN("ShaderNodeBsdfTransparent"), NN("ShaderNodeEmission"), NN("ShaderNodeBsdfGlossy"), NN("ShaderNodeAddShader"), NN("ShaderNodeAddShader"), NN("ShaderNodeMixShader")
        tr.inputs["Color"].default_value = (.80, .86, .95, 1)
        rim = math_(m, "ADD", math_(m, "MULTIPLY", math_(m, "POWER", lw.outputs["Facing"], 2.2), .34), math_(m, "MULTIPLY", step_(m, n1.outputs[0], .45, .75), .035))
        L(mix_(m, math_(m, "MULTIPLY", g, 1.6, True), (.34, .55, .95), GOLD), em.inputs["Color"])
        L(math_(m, "ADD", rim, math_(m, "MULTIPLY", g, 1.3)), em.inputs["Strength"])
        gs.inputs["Roughness"].default_value = .08
        L(math_(m, "MULTIPLY", lw.outputs["Fresnel"], .35), mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(gs.outputs[0], mx.inputs[2])
        L(mx.outputs[0], a1.inputs[0]); L(em.outputs[0], a1.inputs[1])
        last = a1.outputs[0]
    else:
        last = b.outputs[0]
    gh = NN("ShaderNodeMixShader"); t2 = NN("ShaderNodeBsdfTransparent")
    L(attr(m, "ghost", "OBJECT"), gh.inputs[0]); L(last, gh.inputs[1]); L(t2.outputs[0], gh.inputs[2])
    L(gh.outputs[0], out.inputs["Surface"])
    B.CACHE[name] = m
    return m


def ang(i, u):
    """Angle of stone i at u in -1..1."""
    return pi * (i + (u + 1) / 2) / N


def tag(me, P, i):
    """Vertex attributes: rest position and u (-1 at the stone's right-hand joint, +1 at the next)."""
    a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", [c for p in P for c in p])
    a = me.attributes.new("u", "FLOAT", "POINT")
    a.data.foreach_set("value", [0.0 if i >= 100 else (math.atan2(p[2] - Z0, p[0]) * N / pi - i) * 2 - 1 for p in P])


def centre(i, T):
    q = [(r * cos(a), r * sin(a)) for a in (ang(i, -1), ang(i, 1)) for r in (RI, RI + T)]
    return Vector((sum(p[0] for p in q) / 4, 0, sum(p[1] for p in q) / 4 + Z0))


def setup(ob, i, seed=0):
    ob["gL"] = ob["gR"] = ob["ghost"] = 0.0
    ob["tint"] = random.Random(i * 7 + 3 + seed).random()


def stone(i, T=.6, mat=None, bev=.028, straight=False):
    """Whole stone i, origin at its centre, already in place."""
    c = centre(i, T)
    bm = bmesh.new()
    V = {}
    for k, u in enumerate((-1, 1)):
        for j, r in enumerate((RI, RI + T)):
            for y in (0, 1):
                a = ang(i, u)
                p = Vector((r * cos(a), (y - .5) * DEPTH, r * sin(a) + Z0)) - c
                V[k, j, y] = bm.verts.new(p)
    for f in (((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)),
              ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))):
        bm.faces.new([V[q] for q in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=5, use_grid_fill=True)
    hard = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6]
    bmesh.ops.bevel(bm, geom=hard, offset=bev, segments=3, profile=.6, affect="EDGES")
    rnd = Vector((i * 3.1, 7.7, 1.3))
    for v in bm.verts:                                                  # hand-cut: edges wander a little, always inwards
        k = noise.noise(v.co * 5 + rnd) * .5 + .5
        v.co *= 1 - .012 * k
    me = bpy.data.meshes.new(f"Stone{i:02}")
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    tag(me, [v.co + c for v in me.vertices], i)
    me.materials.append(mat or stone_mat())
    ob = B.link(bpy.data.objects.new(f"Stone{i:02}", me))
    ob.location = c
    setup(ob, i)
    return ob


def arch(S=None, T=.6, mat=None, skip=(), at=(0, 0, 0)):
    out = {}
    for i in range(N):
        if i in skip:
            continue
        o = stone(i, T, mat)
        o.location = Vector(o.location) + Vector(at)
        out[i] = o
    return out


def gold(S, st, fn):
    """fn(j, t): brightness of joint j. Joint 0 is under stone 0 (right foot), j between stones j-1 and j, 13 under stone 12."""
    for i, obs in st.items():
        for o in (obs if isinstance(obs, list) else [obs]):
            if o.get("fallen"):
                continue
            prop(o, "gL", lambda t, i=i: fn(i, t), S)
            prop(o, "gR", lambda t, i=i: fn(i + 1, t), S)


def granite():
    if "Granite" not in B.CACHE:
        B.CACHE["Granite"] = B.mat("Granite", (.105, .125, .165), .5, noise=(13, (.26, .28, .32), .8), bump=(22, .35), spec=.5)
    return B.CACHE["Granite"]


def cardboard():
    if "Card" not in B.CACHE:
        B.CACHE["Card"] = B.mat("Card", (.56, .36, .19), .9, noise=(3, (.48, .30, .15), .6), bump=(40, .15), spec=.2)
    return B.CACHE["Card"]


def block(side, mat=None, at=(0, 0, 0), box=False):
    """End block, 1.6 x 1.6 x 1.5 m, top at z = 1.5. side -1 left, 1 right. box: a taped cardboard box of the same size."""
    root = B.empty(f"Block{side}", (side * 2.6 + at[0], at[1], at[2] + Z0 / 2))
    o = B.prim("cube", "Bl", mat or (cardboard() if box else granite()), (0, 0, 0), size=1, smooth_shade=False)
    o.scale = (1.6, 1.6, Z0)
    bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
    B.bevel(o, .012 if box else .06, 3)
    o.parent = root
    if box:
        tape = B.mat("Tape", (.74, .58, .36), .35, spec=.6)
        for loc, sz in (((0, 0, Z0 / 2 + .002), (1.606, .22, .006)), ((0, -.803, .52), (.22, .006, .48)), ((side * .803, 0, .45), (.006, .22, .62)), ((-side * .803, 0, .45), (.006, .22, .62))):
            p = B.prim("cube", "Tape", tape, loc, size=1, smooth_shade=False)
            p.scale = sz
            p.parent = root
        ln = B.mat("Line", (.30, .18, .09), .9)
        p = B.prim("cube", "Flap", ln, (0, 0, Z0 / 2 + .001), size=1, smooth_shade=False)
        p.scale = (1.60, .012, .004)
        p.parent = root
    return root


def kids(o):
    return [o] + [k for c in o.children for k in kids(c)]


def show(o, fn, S):
    for k in kids(o):
        B.visible(k, fn, S)


# ---------------------------------------------------------------- the simulation player
class Sim:
    """Plays a bake. fr(t): seconds since the pull (or since the start for `slide`) at shot second t; any speed, forwards or back.
    Whole bevelled stones are drawn until a stone really splits in the bake, then its pieces."""

    def __init__(self, S, case, fr, T=.6, at=(0, 0, 0), mat=None, chips=True, blocks=True, pulled=None, box=False, chip_k=1.5, vis=None, whole=()):
        d = np.load(os.path.join(HERE, "out/sim", f"{case}.npz"))
        P, own, vn = d["poses"], d["stone"], d["vn"]
        self.S, self.off, self.pull = S, Vector(at), (0 if case == "slide" else int(d["pull"]))
        self.pulled = int(d["pulled"])
        self.vis = vis or (lambda t: True)
        self.st = {}
        faces, vs = json.loads(str(d["faces"])), np.split(d["verts"], np.cumsum(vn)[:-1])
        src = lambda t: B.clamp(self.pull + fr(t) * 60, 0, len(P) - 1)
        self.src = src
        mt = mat or stone_mat()
        inv0 = np.linalg.inv(P[0].astype(np.float64))
        rel = P @ inv0                                                   # motion since rest, world space
        for i in range(N):
            ids = np.where(own == i)[0]
            c = centre(i, T)
            # when do this stone's pieces part? compare where each says the stone's centre is
            cs = rel[:, ids] @ np.array([c.x, c.y, c.z, 1.0])
            gap = np.linalg.norm(cs[:, :, :3] - cs[:, :1, :3], axis=2).max(1)
            br = int(np.argmax(gap > .004)) if (gap > .004).any() else 10**6
            big = ids[int(np.argmax([len(vs[k]) and np.ptp(vs[k], axis=0).prod() for k in ids]))]
            o = stone(i, T, mt)
            if i == self.pulled and pulled:
                self.follow(o, pulled(self, c), None)
            else:
                self.follow(o, rel[:, big], c)
            obs = [o]
            used = [src(f / B.FPS) for f in range(-1, S.n + 2)]
            if max(used) >= br and i != self.pulled and i not in whole:
                B.visible(o, lambda t, br=br: self.vis(t) and src(t) < br, S)
                for k in ids:
                    p0 = P[0, k]
                    W = (vs[k] @ p0[:3, :3].T) + p0[:3, 3]
                    cc = Vector(W.mean(0).tolist())
                    q = B.mesh(f"P{i}_{k}", [Vector(w.tolist()) - cc for w in W], faces[k], mt, False)
                    tag(q.data, [Vector(w.tolist()) for w in W], i)
                    B.bevel(q, .008, 2)
                    setup(q, i)
                    if np.linalg.norm(rel[-1, k] @ np.array([*cc, 1.0]) - rel[-1, big] @ np.array([*cc, 1.0])) > .3:
                        q["fallen"] = 1
                    self.follow(q, rel[:, k], cc)
                    B.visible(q, lambda t, br=br: self.vis(t) and src(t) >= br, S)
                    obs.append(q)
            elif vis:
                B.visible(o, self.vis, S)
            self.st[i] = obs
        self.blocks = []
        if blocks:
            for sd, code in ((-1, 100), (1, 101)):
                k = int(np.where(own == code)[0][0])
                b = block(sd, box=box)
                self.follow(b, rel[:, k], Vector((sd * 2.6, 0, Z0 / 2)))
                self.blocks.append(b)
                if vis:
                    show(b, self.vis, S)
        if chips and "chips" in d:
            self.chips(d["chips"], chip_k)

    def follow(self, ob, rel, c):
        """Key an object's pose from the bake, blending between baked frames."""
        ob.rotation_mode = "QUATERNION"
        prev, last = None, None
        for f in range(-1, self.S.n + 2):
            if c is None:
                loc, q = rel(f / B.FPS)
            else:
                x = self.src(f / B.FPS)
                if x == last:
                    continue
                a = int(x)
                k = x - a
                M0, M1 = Matrix(rel[a].tolist()), Matrix(rel[min(a + 1, len(rel) - 1)].tolist())
                loc = (M0 @ c).lerp(M1 @ c, k)
                q = M0.to_quaternion().slerp(M1.to_quaternion(), k)
                if last is not None and f > 0 and prev_f < f - 1:
                    ob.keyframe_insert("location", frame=f - 1); ob.keyframe_insert("rotation_quaternion", frame=f - 1)
                last, prev_f = x, f
            if prev and prev.dot(q) < 0:
                q.negate()
            prev = q.copy()
            ob.location, ob.rotation_quaternion = Vector(loc) + self.off, q
            ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_quaternion", frame=f)

    def chips(self, C, k):
        me = B.prim("ico_sphere", "Chip", stone_mat(), (0, 0, -50), subdivisions=1, radius=1, smooth_shade=False).data
        r = random.Random(4)
        for v in me.vertices:
            v.co *= r.uniform(.6, 1.15)
        tag(me, [v.co for v in me.vertices], 100)
        S = self.S
        fr = [self.src(f / B.FPS) for f in range(-1, S.n + 2)]
        for n in range(C.shape[1]):
            live = np.abs(C[:, n]).sum((1, 2)) > 0
            if not any(live[int(x)] for x in fr):
                continue
            o = B.link(bpy.data.objects.new("Chip", me))
            setup(o, n)
            o["tint"] = .2
            for f, x in enumerate(fr, -1):
                a = int(x)
                on = live[a] and self.vis(f / B.FPS)
                o.hide_render = not on
                o.keyframe_insert("hide_render", frame=f)
                if not on:
                    continue
                b = min(a + 1, len(C) - 1)
                M, M1 = C[a, n], C[b, n]
                p = Vector(M[:3, 3].tolist()).lerp(Vector(M1[:3, 3].tolist()), x - a)
                o.location = p + self.off
                s = float(np.linalg.norm(M[:3, 0])) * k
                o.scale = (s, s * .8, s * .65)
                o.rotation_euler = Matrix(M[:3, :3].tolist()).normalized().to_euler()
                for pth in ("location", "scale", "rotation_euler"):
                    o.keyframe_insert(pth, frame=f)


def landings(case, v0=3.0, lo=0, hi=3.2):
    """[(seconds after the pull, (x, y, z), speed)]: where fast pieces stop in the bake."""
    d = np.load(os.path.join(HERE, "out/sim", f"{case}.npz"))
    P, own = d["poses"], d["stone"]
    pull = 0 if case == "slide" else int(d["pull"])
    z = P[:, :, 2, 3]
    v = np.diff(z, axis=0) * 60
    out, seen = [], {}
    for f in range(max(1, pull), min(len(v), pull + int(hi * 60))):
        for k in np.where((v[f - 1] < -v0) & (v[f] > v[f - 1] * .4))[0]:
            s = int(own[k])
            if s == int(d["pulled"]) or s >= 100 or f - seen.get(s, -99) < 12:
                continue
            seen[s] = f
            out.append(((f - pull) / 60, tuple(float(q) for q in P[f, k, :3, 3]), float(-v[f - 1, k])))
    return out


# ---------------------------------------------------------------- dust, rope, plunger
def dust_mat(color=(.62, .60, .57)):
    key = f"Dust{color}"
    if key in B.CACHE:
        return B.CACHE[key]
    m = B.mat(key, color, 1.0, spec=0)
    NN, L = nodes(m)
    b = B.bsdf(m)
    lw = NN("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5
    nz = NN("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.7, 5
    tc = NN("ShaderNodeTexCoord"); L(tc.outputs["Object"], nz.inputs["Vector"])
    soft = math_(m, "POWER", math_(m, "SUBTRACT", 1, lw.outputs["Facing"]), 2.4)
    a = math_(m, "MULTIPLY", math_(m, "MULTIPLY", soft, step_(m, nz.outputs[0], .25, .85)), attr(m, "a", "OBJECT"))
    L(a, b.inputs["Alpha"])
    B.CACHE[key] = m
    return m


def puff(S, at, t0, n=8, size=.5, dur=1.4, spread=.8, rise=.35, a=.5, seed=1, rate=1.0, flat=.6, color=(.62, .60, .57)):
    """Dust thrown out low from a knock at shot second t0. rate < 1 = slow motion."""
    r = random.Random(seed)
    me = B.CACHE.get("puff")
    if not me:
        ob = B.prim("uv_sphere", "PuffSrc", dust_mat(color), (0, 0, -60), segments=24, ring_count=16, radius=1)
        me = B.CACHE["puff"] = ob.data
    for k in range(n):
        o = B.link(bpy.data.objects.new("Puff", me))
        o.visible_shadow = False
        o["a"] = 0.0
        th = 2 * pi * (k + r.random()) / n
        d = Vector((cos(th), sin(th) * .8, 0)) * spread * r.uniform(.6, 1.2)
        up, sz, rot = rise * r.uniform(.5, 1.3), size * r.uniform(.6, 1.15), r.uniform(0, 6)
        u = lambda t: max(0, (t - t0) * rate) / dur
        B.visible(o, lambda t: 0 < u(t) < 1, S)
        for f in range(-1, S.n + 2):
            q = u(f / B.FPS)
            if not -.1 < q < 1.1:
                continue
            e = 1 - (1 - min(1, q)) ** 3
            o.location = Vector(at) + d * (.15 + e) + Vector((0, 0, up * e + sz * .25))
            s = sz * (.3 + .9 * e)
            o.scale, o.rotation_euler = (s, s, s * flat), (0, 0, rot + q)
            for p in ("location", "scale", "rotation_euler"):
                o.keyframe_insert(p, frame=f)
        prop(o, "a", lambda t: a * B.smooth(u(t), 0, .06) * (1 - B.smooth(u(t), .25, 1)), S)


def rod(S, a, b, r, mat, name="Rod"):
    """A straight bar between two moving points."""
    o = B.prim("cylinder", name, mat, radius=1, depth=1, vertices=16)
    o.rotation_mode = "QUATERNION"
    for f in range(-1, S.n + 2):
        p, q = Vector(a(f / B.FPS)), Vector(b(f / B.FPS))
        d = q - p
        o.location, o.scale = (p + q) / 2, (r, r, max(.001, d.length))
        o.rotation_quaternion = d.to_track_quat("Z", "Y")
        for k in ("location", "scale", "rotation_quaternion"):
            o.keyframe_insert(k, frame=f)
    return o


def lathe(prof, m, name, n=48):
    vs, fs = [], []
    for r, z in prof:
        vs += [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for k in range(n)]
    for i in range(len(prof) - 1):
        for k in range(n):
            a, c = i * n + k, i * n + (k + 1) % n
            fs.append((a, c, c + n, a + n))
    return B.mesh(name, vs, fs, m)


def plunger(S, grip, rope, squash=lambda t: 1.0):
    """A red sink plunger on a rope. grip(t) -> (point on the stone's face, direction it points away from the stone); rope(t) -> far end."""
    rub = B.CACHE.get("Rub") or B.mat("Rub", RED, .32, coat=.4)
    wood = B.CACHE.get("Wood") or B.mat("Wood", (.72, .52, .28), .5, noise=(6, (.38, .21, .09), .7))
    cord = B.CACHE.get("Cord") or B.mat("Cord", (.80, .77, .70), .9)
    B.CACHE.update(Rub=rub, Wood=wood, Cord=cord)
    e = B.empty("Plunger")
    e.rotation_mode = "QUATERNION"
    cup = lathe([(0, .24), (.06, .27), (.085, .26), (.12, .21), (.21, .14), (.25, .05), (.26, 0), (.22, .0), (.17, .08), (0, .14)], rub, "Cup")
    stick = B.prim("cylinder", "Stick", wood, (0, 0, .58), radius=.05, depth=.84, vertices=24)
    knob = B.prim("uv_sphere", "Knob", wood, (0, 0, 1.0), radius=.075)
    for o in (cup, stick, knob):
        o.parent = e
    for f in range(-1, S.n + 2):
        p, d = grip(f / B.FPS)
        s = squash(f / B.FPS)
        e.location, e.rotation_quaternion = p, Vector(d).to_track_quat("Z", "Y")
        cup.scale = (1.06 - .06 * s, 1.06 - .06 * s, s)
        e.keyframe_insert("location", frame=f); e.keyframe_insert("rotation_quaternion", frame=f); cup.keyframe_insert("scale", frame=f)
    tip = lambda t: Vector(grip(t)[0]) + Vector(grip(t)[1]).normalized() * 1.05
    cd = rod(S, tip, rope, .016, cord, "Rope")
    return [cup, stick, knob, cd]


def yank(go=(0, -1, 0), away=(2.2, -5.5, 5.0)):
    """How a pulled stone leaves in pictures: exactly the bake's path while it slides out, then on and up out of frame."""
    def make(sim, c):
        def pose(t):
            s = sim.src(t) / 60 - sim.pull / 60                         # seconds since the pull
            x = min(1, max(0, s) * 60 / 40)
            y = -3.2 * x * x * (3 - 2 * x)
            p = Vector(c) + Vector((0, y, 0))
            k = B.smooth(s, .36, 1.25)
            if k > 0:
                p += Vector(away) * k
            q = Quaternion((1, .2, 0), -.6 * k)
            return p, q
        return pose
    return make


# ---------------------------------------------------------------- gold line, dashed outline, chalk
def ribbon(S, level, r=RI + .3, w=.03, glow=2.1, a0=0.0, a1=pi, name="Band", at=(0, 0, 0)):
    """The squeeze as a line through the stones. level(theta 0..pi, t) -> 0..1, sampled along 120 steps (vertex groups of 3 degrees)."""
    n, sides = 120, 10
    segs = []
    m = B.emission(name + "M", GOLD, 1)
    e = next(x for x in m.node_tree.nodes if x.type == "EMISSION")
    m.node_tree.links.new(math_(m, "MULTIPLY", attr(m, "lv", "OBJECT"), glow), e.inputs["Strength"])
    tr, mx = m.node_tree.nodes.new("ShaderNodeBsdfTransparent"), m.node_tree.nodes.new("ShaderNodeMixShader")
    o_ = next(x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL")
    L = m.node_tree.links.new
    L(step_(m, attr(m, "lv", "OBJECT"), 0, .15), mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o_.inputs["Surface"])
    seg = 60
    for s in range(seg):
        b0, b1 = a0 + (a1 - a0) * s / seg, a0 + (a1 - a0) * (s + 1) / seg
        vs, fs = [], []
        for j in range(3):
            th = b0 + (b1 - b0) * j / 2
            for k in range(sides):
                q = 2 * pi * k / sides
                rr = r + w * cos(q)
                vs.append((rr * cos(th) + at[0], w * sin(q) + at[1], rr * sin(th) + Z0 + at[2]))
        for j in range(2):
            for k in range(sides):
                fs.append((j * sides + k, j * sides + (k + 1) % sides, (j + 1) * sides + (k + 1) % sides, (j + 1) * sides + k))
        ob = B.mesh(f"{name}{s}", vs, fs, m)
        ob.visible_shadow = False
        ob["lv"] = 0.0
        prop(ob, "lv", lambda t, th=(b0 + b1) / 2: level(th, t), S)
        segs.append(ob)
    return segs


def edges_of(i, T=.6, pad=.012):
    """The 12 edges of stone i as point pairs, a little proud of the stone."""
    c = centre(i, T)
    p = {}
    for k, u in enumerate((-1, 1)):
        for j, r in enumerate((RI, RI + T)):
            for y in (0, 1):
                a = ang(i, u)
                q = Vector((r * cos(a), (y - .5) * DEPTH, r * sin(a) + Z0))
                p[k, j, y] = q + (q - c).normalized() * pad
    return [(p[a], p[b]) for a in p for b in p if a < b and sum(x != y for x, y in zip(a, b)) == 1]


def bar(a, b, r, mat, name="Bar"):
    o = B.prim("cylinder", name, mat, (Vector(a) + Vector(b)) / 2, radius=r, depth=(Vector(b) - Vector(a)).length, vertices=10)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (Vector(b) - Vector(a)).to_track_quat("Z", "Y")
    o.visible_shadow = False
    return o


def dashes(S, i, on, T=.6, r=.012, strength=3.0, n=5, at=(0, 0, 0)):
    """The outline of a missing stone in white dashes."""
    m = B.CACHE.get("Dash") or B.emission("Dash", CHALK, strength)
    B.CACHE["Dash"] = m
    for a, b in edges_of(i, T):
        k = max(2, round((b - a).length / .16))
        for j in range(k):
            p, q = a.lerp(b, (j + .12) / k), a.lerp(b, (j + .68) / k)
            o = bar(p + Vector(at), q + Vector(at), r, m, "Dash")
            B.visible(o, on, S)


def chalk(S, a, b, t0, t1, r=.022, strength=3.2):
    """A white line drawn from a to b between two times."""
    m = B.CACHE.get("Chalk") or B.emission("Chalk", CHALK, strength)
    B.CACHE["Chalk"] = m
    a, b = Vector(a), Vector(b)
    o = rod(S, lambda t: a, lambda t: a.lerp(b, max(.002, B.smooth(t, t0, t1))), r, m, "Chalk")
    o.visible_shadow = False
    B.visible(o, lambda t: t >= t0, S)
    return o


# ---------------------------------------------------------------- jelly
def jelly(S, i, kL, kR, sag=None, T=.6, n=12, mat=None, amp=.16):
    """Stone i as jelly. kL(t), kR(t): how far its right-hand (u = -1) and left-hand (u = +1) faces bulge outwards (negative = dented),
    measured so that a neighbour's matching face uses the opposite sign and the two always touch."""
    c = centre(i, T)
    key, P, fs = {}, [], []

    def vid(u, v, w):
        k = (round(u, 4), round(v, 4), round(w, 4))
        if k not in key:
            key[k] = len(P); P.append(k)
        return key[k]
    g = [j / n for j in range(n + 1)]
    for a in range(n):
        for b in range(n):
            x0, x1, y0, y1 = g[a], g[a + 1], g[b], g[b + 1]
            for f, flip in ((lambda p, q: (p * 2 - 1, q, -1.0), 0), (lambda p, q: (p * 2 - 1, q, 1.0), 1), (lambda p, q: (p * 2 - 1, 0.0, q * 2 - 1), 1),
                            (lambda p, q: (p * 2 - 1, 1.0, q * 2 - 1), 0), (lambda p, q: (-1.0, p, q * 2 - 1), 0), (lambda p, q: (1.0, p, q * 2 - 1), 1)):
                q = [vid(*f(*s)) for s in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
                fs.append(q[::-1] if flip else q)

    def pos(u, v, w, a=0.0, b=0.0):
        bell = (1 - (2 * v - 1) ** 2) * (1 - w * w * .85)
        s = u + (-a * ((1 - u) / 2) ** 2 + b * ((1 + u) / 2) ** 2) * bell * amp * 7
        th = pi * (i + (s + 1) / 2) / N
        fat = -(a + b) * .5 * (1 - u * u) * amp * .55                    # squeezed stones swell at the front and top
        r = RI + T * (v + (v - .5) * 2 * fat)
        p = Vector((r * cos(th), w * DEPTH / 2 * (1 + fat * 1.3), r * sin(th) + Z0))
        return p - c
    ob = B.mesh(f"Jelly{i}", [pos(*p) for p in P], fs, mat or stone_mat("JellyM", "jelly"))
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    tag(ob.data, [pos(*p) + c for p in P], i)
    ob.shape_key_add(name="Basis")
    for nm, fn, (a, b) in (("A", kL, (1, 0)), ("B", kR, (0, 1))):
        k = ob.shape_key_add(name=nm)
        for v, p in zip(k.data, P):
            v.co = pos(*p, a, b)
        k.slider_min, k.slider_max = -3, 3
        B.track(k, "value", fn, S)
    for p in ob.data.polygons:
        p.use_smooth = True
    B.bevel(ob, .035, 4)
    ob.location = c
    setup(ob, i)
    return ob


# ---------------------------------------------------------------- places
def hill(x, y):
    far = B.smooth(y, 6, 30)
    return far * (1.2 + 3.2 * noise.noise(Vector((x * .05 + 3, y * .05, 2.2)))) + .25 * B.smooth(abs(x) + abs(y) * .5, 6, 12) * noise.noise(Vector((x * .2, y * .2, 5)))


def blades(n, area, seed=1, h=(.05, .15), w=.012, mat=None, clear=None, zf=hill):
    """(thunder) One mesh of grass blades."""
    r = random.Random(seed)
    vs, fs = [], []
    while len(fs) < n * 2:
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3])
        if clear and clear(x, y):
            continue
        z, a, hh = zf(x, y), r.uniform(0, 2 * pi), r.uniform(*h) * (.7 + .6 * (noise.noise(Vector((x * .8, y * .8, 0))) + .5))
        d = Vector((cos(a), sin(a), 0)) * w
        ln = Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), 0)) * hh
        p = Vector((x, y, z - .01))
        b = len(vs)
        vs += [p - d, p + d, p + ln * .35 + Vector((0, 0, hh * .6)) - d * .7, p + ln * .35 + Vector((0, 0, hh * .6)) + d * .7, p + ln + Vector((0, 0, hh))]
        fs += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 4)]
    return B.mesh("Grass", vs, fs, mat)


def ball_tree(x, y, s, m, trunk, seed=0):
    r = random.Random(seed)
    z = hill(x, y)
    t = B.prim("cylinder", "Tr", trunk, (x, y, z + .5 * s), radius=.09 * s, depth=1.2 * s, vertices=12)
    for k in range(4):
        B.prim("ico_sphere", "Lf", m, (x + r.uniform(-.35, .35) * s, y + r.uniform(-.3, .3) * s, z + (1.3 + .38 * k) * s), subdivisions=3, radius=(.75 - .11 * k) * s * r.uniform(.9, 1.1))


def meadow(S, dusk=False, grass=44000, trees=True, power=1.0, sunfn=None):
    """Outdoors: a toy lawn with round trees and hills. dusk: deep blue with a warm strip low down, so gold glows."""
    if dusk:
        B.world((.36, .19, .19), .55 * power, (.016, .032, .085))
        k = B.sun("Moon", (.55, .72, -.75), 1.0 * power, 8, (.60, .74, 1.0))
        r = B.area("Rim", (-7, 12, 8), (0, 0, 2), 900 * power, 2.5, (.75, .72, 1.0), 8)
        r.visible_glossy = False
    else:
        bg = B.world((.62, .78, .95), .75 * power, (.16, .38, .80))
        k = B.sun("Sun", (.55, .62, -.80), 3.4 * power, 3, (1.0, .95, .87))
        f = B.area("Fill", (9, -9, 6), (0, 0, 2), 420 * power, 8, (.80, .88, 1))
        f.visible_glossy = False
        if sunfn:
            for ld, e0 in ((k.data, 3.4), (f.data, 420)):
                B.track(ld, "energy", lambda t, e0=e0: e0 * power * sunfn(t), S)
            B.track(bg.inputs["Strength"], "default_value", lambda t: .75 * power * (.04 + .96 * sunfn(t)), S)
    g = B.mat("Lawn", (.075, .19, .035), .95, noise=(.6, (.12, .25, .045), .9), bump=(14, .5), spec=.15)
    n, vs, fs = 120, [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n * 2 - 1) * (14 + 40 * j / n), -16 + 72 * (j / n) ** 1.5
            vs.append((x, y, hill(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append((a, a + 1, a + n + 2, a + n + 1))
    B.mesh("Land", vs, fs, g)
    if grass:
        bm = B.mat("Blade", (.085, .22, .035), .7, noise=(.7, (.17, .31, .05), .9), spec=.25)
        pad = lambda x, y: abs(abs(x) - 2.6) < .82 and abs(y) < .82
        blades(grass, (-7.5, 7.5, -13.5, 5), mat=bm, clear=pad)
    if trees:
        lf, tk = B.mat("Leaf", (.055, .17, .05), .85, noise=(3, (.11, .26, .06), .8), bump=(9, .9)), B.mat("TrunkM", (.16, .09, .05), .9)
        for q, (x, y, s) in enumerate(((-6.8, 9, 1.35), (-9.5, 13, 1.7), (7.6, 10, 1.5), (10.5, 15, 1.8), (-4.6, 19, 1.6), (4.8, 21, 1.8), (1.0, 27, 1.9), (-13, 22, 2.0), (14, 25, 2.1), (-8, 29, 2.0), (8.5, 31, 2.1))):
            ball_tree(x, y, s, lf, tk, q)
        if not dusk:
            cl = B.mat("Cloud", (.95, .96, .98), 1, emit=(.8, .88, 1), emit_strength=.35)
            r = random.Random(5)
            for cx, cy, cz, s in ((-14, 60, 25, 2.6), (12, 66, 33, 3.2), (3, 70, 20, 2.2)):
                for j in range(8):
                    B.prim("ico_sphere", "Cl", cl, (cx + (j - 3.5) * s * .8, cy, cz + r.uniform(-.2, .5) * s), subdivisions=3, radius=s * (1.15 - abs(j - 3.5) * .2) * r.uniform(.8, 1.1))
    return k


def lab(S, power=1.0, gridfn=None, grid=1.0, wide=60, at=(0, 0, 0), far=17):
    """The computer test: a dark room whose floor is a cool white grid."""
    B.world((.010, .016, .034), 1.0, (.004, .007, .018))
    m = B.mat("Floor", (.016, .024, .045), .34, spec=.4)
    NN, L = nodes(m)
    g = NN("ShaderNodeNewGeometry"); sx = NN("ShaderNodeSeparateXYZ"); L(g.outputs["Position"], sx.inputs[0])
    ln = []
    for ax in (0, 1):
        f = math_(m, "ABSOLUTE", math_(m, "SUBTRACT", math_(m, "FLOORED_MODULO", sx.outputs[ax], 1.0), .5))
        ln.append(step_(m, f, .484, .496))
    both = math_(m, "MAXIMUM", *ln)
    d = NN("ShaderNodeVectorMath"); d.operation = "DISTANCE"; L(g.outputs["Position"], d.inputs[0]); d.inputs[1].default_value = at
    fade = step_(m, d.outputs["Value"], 4, far, 1, 0)
    e = math_(m, "MULTIPLY", math_(m, "MULTIPLY", both, fade), value(m, S, gridfn, .9 * grid) if gridfn else .9 * grid)
    B.bsdf(m).inputs["Emission Color"].default_value = (.36, .62, 1.0, 1)
    L(e, B.bsdf(m).inputs["Emission Strength"])
    p = B.prim("plane", "FloorO", m, size=wide)
    w = bpy.data.materials.new("Back"); w.use_nodes = True; w.node_tree.nodes.clear()
    N2, L2 = nodes(w)
    e2, o2, tc2, ln2 = N2("ShaderNodeEmission"), N2("ShaderNodeOutputMaterial"), N2("ShaderNodeTexCoord"), N2("ShaderNodeVectorMath")
    ln2.operation = "LENGTH"; L2(tc2.outputs["Object"], ln2.inputs[0])
    L2(step_(w, ln2.outputs["Value"], 1.0, 0, .0, 1), e2.inputs["Strength"]); e2.inputs["Color"].default_value = (.030, .075, .19, 1)
    t3, a3 = N2("ShaderNodeBsdfTransparent"), N2("ShaderNodeAddShader")
    L2(e2.outputs[0], a3.inputs[0]); L2(t3.outputs[0], a3.inputs[1]); L2(a3.outputs[0], o2.inputs["Surface"])
    bk = B.mesh("BackO", [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)], w, False)
    bk.location, bk.scale = (at[0], at[1] + 26, 3.0), (26, 1, 22)
    bk.visible_shadow = bk.visible_diffuse = bk.visible_glossy = False
    X = Vector(at)
    ls = (B.area("Key", X + Vector((-5.5, -7.5, 8.5)), X + Vector((0, 0, 2)), 1500 * power, 2.6, (1.0, .97, .93)), B.area("Fill", X + Vector((8, -6, 3)), X + Vector((0, 0, 2)), 330 * power, 5, (.55, .72, 1.0)),
          B.area("Rim", X + Vector((4.5, 8, 7)), X + Vector((0, 0, 2.2)), 2100 * power, 1.4, (.62, .78, 1.0), 6))
    for l in ls:
        l.visible_glossy = False
    return ls


# ---------------------------------------------------------------- moving parts of the arch
def explode(S, st, e, at=(0, 0, 0), T=.6):
    """Pull the stones apart along the radius: e(i, t) in metres."""
    for i, o in st.items():
        c = centre(i, T)
        d = Vector((c.x, 0, c.z - Z0)).normalized()
        B.track(o, "location", lambda t, c=c, d=d, i=i: tuple(c + Vector(at) + d * e(i, t) + Vector((0, 0, .45 * e(i, t)))), S)


def closing(t0, t1, size=.75):
    """Gaps shut from the feet up, the top stone last; small and even at the start."""
    def e(i, t):
        h = 1 - abs(i - 6) / 6
        a, b = t0 + (t1 - t0) * .30 * h, t1 - (t1 - t0) * .42 * (1 - h)
        return size * (1 - B.smooth(t, a, b))
    return e


def hoops(S, level, T=.6, at=(0, 0, 0), joints=range(14), w=.028, glow=2.1, pad=.015, idle=0.0):
    """A glowing frame round each joint. level(j, t) 0..1."""
    m = bpy.data.materials.new("Hoop")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    NN, L = nodes(m)
    e, tr, mx, o_ = NN("ShaderNodeEmission"), NN("ShaderNodeBsdfTransparent"), NN("ShaderNodeMixShader"), NN("ShaderNodeOutputMaterial")
    e.inputs["Color"].default_value = (*GOLD, 1)
    lv = attr(m, "lv", "OBJECT")
    L(math_(m, "MULTIPLY", lv, glow), e.inputs["Strength"])
    L(step_(m, lv, 0, .12), mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o_.inputs["Surface"])
    out = {}
    for j in joints:
        a = pi * j / N
        q = [Vector((r * cos(a), y, r * sin(a) + Z0)) + Vector(at) for r, y in ((RI - pad, -DEPTH / 2 - pad), (RI + T + pad, -DEPTH / 2 - pad), (RI + T + pad, DEPTH / 2 + pad), (RI - pad, DEPTH / 2 + pad))]
        out[j] = []
        for k in range(4):
            o = bar(q[k], q[(k + 1) % 4], w / 2, m, "Hoop")
            o["lv"] = idle
            prop(o, "lv", lambda t, j=j: level(j, t), S)
            out[j].append(o)
    return out


def beam(S, gap, top=(0, 0, 7.5), bottom=(0, 0, -.5), depth=.42, strength=.55):
    """A soft white shaft whose width follows gap(t), with glittering motes inside it."""
    m = bpy.data.materials.new("Beam")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    NN, L = nodes(m)
    e, tr, ad, o_ = NN("ShaderNodeEmission"), NN("ShaderNodeBsdfTransparent"), NN("ShaderNodeAddShader"), NN("ShaderNodeOutputMaterial")
    e.inputs["Color"].default_value = (.80, .90, 1, 1)
    tcb, sz = NN("ShaderNodeTexCoord"), NN("ShaderNodeSeparateXYZ")
    L(tcb.outputs["Generated"], sz.inputs[0])
    across = math_(m, "ABSOLUTE", math_(m, "SUBTRACT", sz.outputs[0], .5))
    soft = math_(m, "POWER", step_(m, across, .5, 0), 1.3)
    ends = math_(m, "MULTIPLY", step_(m, sz.outputs[2], .22, .60), step_(m, sz.outputs[2], 1.0, .70))
    g0 = max(.05, gap(0))
    lit = lambda t: strength * (1 + 3.2 * (1 - B.clamp(gap(t) / g0)) ** 2)                 # the last thread of light is the brightest
    L(math_(m, "MULTIPLY", math_(m, "MULTIPLY", soft, ends), value(m, S, lit)), e.inputs["Strength"])
    L(tr.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); L(ad.outputs[0], o_.inputs["Surface"])
    z0, z1 = bottom[2], top[2]
    o = B.mesh("Beam", [(-.5, 0, z0), (.5, 0, z0), (.5, 0, z1), (-.5, 0, z1)], [(0, 1, 2, 3)], m, False)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    B.track(o, "scale", lambda t: (max(.002, gap(t) * .85), 1, 1), S)          # judge: kept inside the gap
    B.visible(o, lambda t: gap(t) > .012, S)
    mm = B.emission("Mote", (.9, .95, 1), 5)
    r = random.Random(8)
    me = B.prim("ico_sphere", "MoteSrc", mm, (0, 0, -70), subdivisions=1, radius=.008).data
    for k in range(150):
        q = B.link(bpy.data.objects.new("Mote", me))
        q.visible_shadow = False
        x, y, z, v, ph = r.uniform(-.34, .34), r.uniform(-.22, .22), r.uniform(2.9, 6.2), r.uniform(.05, .13), r.uniform(0, 6)
        B.track(q, "location", lambda t, x=x, y=y, z=z, v=v, ph=ph: (x + .03 * sin(t * 1.3 + ph), y + .03 * cos(t * 1.1 + ph), z - v * t), S, step=3)
        B.visible(q, lambda t, x=x: abs(x) < gap(t) / 2 - .01, S)
    return o


def opening(case, T=.6):
    """f(j, bake seconds since the pull) -> how far joint j has opened (m, mean of its inner and outer edge), from the bake."""
    d = np.load(os.path.join(HERE, "out/sim", f"{case}.npz"))
    P, own = d["poses"], d["stone"]
    rel = P @ np.linalg.inv(P[0].astype(np.float64))
    pull = 0 if case == "slide" else int(d["pull"])
    tab = {}
    for j in range(1, N):
        a, b = (int(np.where(own == i)[0][0]) for i in (j - 1, j))
        q = [np.array([r * cos(pi * j / N), 0, r * sin(pi * j / N) + Z0, 1]) for r in (RI, RI + T)]
        tab[j] = np.mean([np.linalg.norm((rel[:, a] @ c - rel[:, b] @ c)[:, :3], axis=1) for c in q], axis=0)
    return lambda j, s: float(np.interp(pull + s * 60, np.arange(len(P)), tab[j])) if j in tab else 0.0
