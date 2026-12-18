"""Models for the watch film. 1 unit = 1 mm. The movement is seen from the BACK: z up = towards the back of the watch, the dial
is below z = 0. y up = 12 o'clock; the crown (3 o'clock) is at -x.

Colours, one per part, all film: orange = the main spring and its push (also the seconds hand); gold = the gears; violet = the last
gear; lime green with red jewels = the fork; blue = the swinging wheel and its hair-thin spring; teal = the plate and dial behind it all.
Every angle in the train follows from the last gear's, with the real tooth counts (80:10, 80:10, 75:10, 80:8, 15 teeth).
"""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../../lab/blender-science-run")]
import bsci as B                       # noqa: E402
import escapement as X                 # noqa: E402

sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
FONT = os.path.join(HERE, "../../../.venv/fonts/Montserrat-ExtraBold.ttf")

ORANGE, GOLD, VIOLET = (1.0, .20, .015), (1.0, .58, .13), (.30, .06, .80)
LIME, RUBY, BLUE = (.42, .80, .02), (.80, .002, .02), (.008, .09, .80)
TEAL, TEALD, STEEL = (.015, .34, .36), (.012, .20, .22), (.72, .74, .77)
PEACH, CREAM, SUN = (1.0, .56, .34), (1.0, .88, .70), (1.0, .62, .10)

# ---------- where everything sits ----------
v2 = lambda r, a: Vector((r * cos(rad(a)), r * sin(rad(a))))
O = Vector((0, 0))                      # centre wheel (once an hour)
F = Vector((0, -7.0))                   # fourth wheel (once a minute: the seconds hand)
T = Vector((-4.03, -4.24))              # third wheel
BAR = v2(6.75, 115)                     # spring barrel
LINE = 62                               # direction last gear -> fork -> swinging wheel
E = F + v2(4.4, 10)                     # last gear (escape wheel)
P = E + v2(X.C, LINE)                   # fork arbor
BAL = P + v2(X.D, LINE)                 # swinging wheel
CW = Vector((-6.24, 0))                 # crown wheel (winding)
ZE = 2.38                               # middle height of last gear and fork
PLATE_R = 15.2


# ---------- shader helpers ----------
def N(nt, kind, **kw):
    n = nt.nodes.new("ShaderNode" + kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def math_(nt, op, a, b=None, c=None, clamp=False):
    n = N(nt, "Math", operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def shared_value(name, v=0.0):
    g = bpy.data.node_groups.new(name, "ShaderNodeTree")
    g.interface.new_socket("V", in_out="OUTPUT", socket_type="NodeSocketFloat")
    val, out = g.nodes.new("ShaderNodeValue"), g.nodes.new("NodeGroupOutput")
    val.outputs[0].default_value = v
    g.links.new(val.outputs[0], out.inputs[0])
    return g, val.outputs[0]


def use_value(nt, g):
    n = nt.nodes.new("ShaderNodeGroup")
    n.node_tree = g
    return n.outputs[0]


def grain(m, kind, scale=26.0, k=.12, rough=None):
    """Fine machining marks in object space: 'ring' (turned), 'ray' (sunburst), 'line' (brushed along x)."""
    nt = m.node_tree
    b = B.bsdf(m)
    tc, sep, nz, cb = N(nt, "TexCoord"), N(nt, "SeparateXYZ"), N(nt, "TexNoise"), N(nt, "CombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    x, y = sep.outputs["X"], sep.outputs["Y"]
    if kind == "ring":
        q = math_(nt, "SQRT", math_(nt, "ADD", math_(nt, "MULTIPLY", x, x), math_(nt, "MULTIPLY", y, y)))
        nt.links.new(q, cb.inputs[0])
    elif kind == "ray":
        a = math_(nt, "ARCTAN2", y, x)
        nt.links.new(math_(nt, "MULTIPLY", math_(nt, "COSINE", a), 3), cb.inputs[0])
        nt.links.new(math_(nt, "MULTIPLY", math_(nt, "SINE", a), 3), cb.inputs[1])
    else:
        nt.links.new(y, cb.inputs[0])
        nt.links.new(math_(nt, "MULTIPLY", x, .03), cb.inputs[1])
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 4
    nt.links.new(cb.outputs[0], nz.inputs["Vector"])
    bp = N(nt, "Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = k, .02
    nt.links.new(nz.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if rough:
        mr = N(nt, "MapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .3, .7
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough
        nt.links.new(nz.outputs[0], mr.inputs["Value"])
        nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    return m


class State:
    push = {}              # wheel name -> (centre point, front value group): the orange push running over that wheel


def ripple(m, who, k=2.4, width=2.6, base=0.0):
    """The push as light: an orange band spreading from a wheel's middle to its teeth, leaving a faint glow behind."""
    if who not in State.push:
        return m
    pt, g = State.push[who]
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    geo, sep, cb, d = N(nt, "NewGeometry"), N(nt, "SeparateXYZ"), N(nt, "CombineXYZ"), N(nt, "VectorMath", operation="DISTANCE")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], cb.inputs[0]); nt.links.new(sep.outputs["Y"], cb.inputs[1])
    nt.links.new(cb.outputs[0], d.inputs[0])
    d.inputs[1].default_value = (pt[0], pt[1], 0)
    back = math_(nt, "SUBTRACT", use_value(nt, g), d.outputs["Value"])
    on = math_(nt, "MULTIPLY", back, 4.0, clamp=True)
    fade = math_(nt, "POWER", math_(nt, "SUBTRACT", 1, math_(nt, "DIVIDE", back, width), clamp=True), 1.6)
    v = math_(nt, "MULTIPLY", on, math_(nt, "ADD", fade, base))
    # mix toward a glowing saturated orange (adding bright emission on top washed violet and blue parts out to pale pink)
    e, mx = N(nt, "Emission"), N(nt, "MixShader")
    e.inputs["Color"].default_value = (1.0, .20, .01, 1)
    e.inputs["Strength"].default_value = k
    nt.links.new(math_(nt, "MULTIPLY", v, .9, clamp=True), mx.inputs[0])
    nt.links.new(src, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def cached(name, make):
    key = "M:" + name
    if key not in B.CACHE:
        B.CACHE[key] = make()
    return B.CACHE[key]


def M(full):
    """The film's materials by name; "gold:third" is the third wheel's own copy, so the push can run over it alone."""
    name, _, who = full.partition(":")
    if who and who not in State.push:
        full, who = name, ""

    def make():
        if name == "gold":
            return ripple(grain(B.mat("Gold", GOLD, .22, metal=1.0), "ring", 22, .10, (.16, .30)), who)
        if name == "goldp":
            return B.mat("GoldPol", GOLD, .12, metal=1.0)
        if name == "violet":
            return ripple(grain(B.mat("Violet", VIOLET, .24, metal=.75, coat=.5, spec=.7), "ring", 22, .08, (.16, .28)), who)
        if name == "white":
            return ripple(B.mat("Fork", LIME, .22, metal=.35, coat=.7, spec=.7), who)
        if name == "steel":
            return B.mat("Steel", STEEL, .16, metal=1.0)
        if name == "brushed":
            return grain(B.mat("Brushed", (.80, .82, .84), .26, metal=1.0), "line", 30, .10, (.18, .32))
        if name == "pinion":
            return ripple(B.mat("Pinion", (.62, .65, .70), .18, metal=1.0), who)
        if name == "blue":
            return ripple(B.mat("Blue", BLUE, .20, metal=.65, coat=.6, spec=.7), who)
        if name == "hair":
            return B.mat("Hair", (.02, .30, 1.0), .22, metal=.6, coat=.4, emit=(.02, .25, 1.0), emit_strength=.25)
        if name == "bscrew":
            return B.mat("BlueScrew", (.03, .10, .55), .14, metal=1.0, coat=.4)
        if name == "orange":
            return ripple(B.mat("Orange", ORANGE, .26, metal=.35, coat=.6, spec=.6, emit=ORANGE, emit_strength=.12), who, 2.6)
        if name == "orangeh":                                  # the seconds hand: same orange, less shine, so bright light can't pale it
            return B.mat("OrangeHand", (1.0, .09, .0), .38, coat=.1, spec=.2, emit=(1.0, .10, .0), emit_strength=.08)
        if name == "ruby":
            return B.mat("Ruby", RUBY, .05, trans=.35, ior=1.6, coat=1.0, emit=(1.0, .0, .04), emit_strength=.22)
        if name == "teal":
            return perlage()
        if name == "tealp":
            return B.mat("TealPlain", TEAL, .30, metal=.45, coat=.4)
        if name == "pearl":
            return stripes()
        raise KeyError(name)
    return cached(full, make)


def perlage():
    """Teal plate with the overlapping polished spots watchmakers put on it."""
    m = B.mat("TealPlate", TEAL, .32, metal=.55, coat=.25, spec=.6)
    nt = m.node_tree
    b = B.bsdf(m)
    tc, vo = N(nt, "TexCoord"), N(nt, "TexVoronoi")
    vo.inputs["Scale"].default_value, vo.inputs["Randomness"].default_value = .95, 0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    d = vo.outputs["Distance"]
    rings = math_(nt, "SINE", math_(nt, "MULTIPLY", d, 46))
    h = math_(nt, "ADD", math_(nt, "MULTIPLY", rings, .10), math_(nt, "MULTIPLY", d, -.9))
    bp = N(nt, "Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .28, .06
    nt.links.new(h, bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    mx = N(nt, "Mix", data_type="RGBA")
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*[min(1, c * 1.35) for c in TEAL], 1), (*[c * .72 for c in TEAL], 1)
    nt.links.new(math_(nt, "MULTIPLY", d, 1.5, clamp=True), mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    return m


def stripes():
    """Pale bridge metal with broad polished stripes."""
    m = B.mat("Pearl", (.80, .84, .84), .24, metal=.85, spec=.6)
    nt = m.node_tree
    b = B.bsdf(m)
    tc, sep = N(nt, "TexCoord"), N(nt, "SeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    u = math_(nt, "FRACT", math_(nt, "MULTIPLY", math_(nt, "ADD", sep.outputs["X"], math_(nt, "MULTIPLY", sep.outputs["Y"], .35)), .9))
    bp = N(nt, "Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .35, .08
    nt.links.new(math_(nt, "SQRT", u), bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    mr = N(nt, "MapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .14, .34
    nt.links.new(u, mr.inputs["Value"]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    return m


# ---------- shapes ----------
def flat(name, loops, z0, z1, mat, bevel=.03, seg=3, loc=(0, 0, 0), parent=None):
    """Extruded flat part from closed 2D loops (the first is the outline, the rest are holes), with softened edges."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    h = (z1 - z0) / 2
    bevel = min(bevel, h * .95)
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = h - bevel, bevel, seg, -bevel
    for lp in loops:
        sp = cu.splines.new("POLY")
        sp.points.add(len(lp) - 1)
        for q, p in zip(sp.points, lp):
            q.co = (p[0], p[1], 0, 1)
        sp.use_cyclic_u = True
    tmp = B.link(bpy.data.objects.new(name + "C", cu))
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.transform(Matrix.Translation((0, 0, (z0 + z1) / 2)))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=rad(32))
    me.materials.clear(); me.materials.append(mat)
    ob = B.link(bpy.data.objects.new(name, me))
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


def lathe(name, prof, mat, n=96, loc=(0, 0, 0), parent=None, closed=True, sharp=35):
    """Turned part: (r, z) profile spun round z. closed: the profile is a loop; else its ends close on the axis."""
    vs, fs, k = [], [], len(prof)
    for i in range(n):
        a = 2 * pi * i / n
        vs += [(r * cos(a), r * sin(a), z) for r, z in prof]
    for i in range(n):
        j = (i + 1) % n
        for q in range(k if closed else k - 1):
            w = (q + 1) % k
            fs.append((i * k + q, j * k + q, j * k + w, i * k + w))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=rad(sharp))
    me.materials.append(mat)
    ob = B.link(bpy.data.objects.new(name, me))
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


def rim(r0, r1, z0, z1, b=.05):
    """Profile of a flat ring with softened corners."""
    return [(r0 + b, z0), (r1 - b, z0), (r1 - b * .3, z0 + b * .3), (r1, z0 + b), (r1, z1 - b), (r1 - b * .3, z1 - b * .3), (r1 - b, z1),
            (r0 + b, z1), (r0 + b * .3, z1 - b * .3), (r0, z1 - b), (r0, z0 + b), (r0 + b * .3, z0 + b * .3)]


def rod(name, r, z0, z1, mat, loc=(0, 0, 0), parent=None, b=.03, n=32):
    return lathe(name, [(0, z0), (r - b, z0), (r, z0 + b), (r, z1 - b), (r - b, z1), (0, z1)], mat, n, loc, parent, closed=False)


circle = lambda r, n=64, c=(0, 0), a0=0: [(c[0] + r * cos(2 * pi * i / n + a0), c[1] + r * sin(2 * pi * i / n + a0)) for i in range(n)]


def gear_loop(n, rp, leaf=False):
    """Watch-gear outline: straight sides to the pitch circle, then a round-nosed tip (wheels) or a rounder leaf (pinions)."""
    m = 2 * rp / n
    add, ded = (.70, 1.55) if leaf else (1.28, 1.15)
    half = (.21 if leaf else .235) * 2 * pi / n             # half tooth angle at the pitch circle
    pts = []
    for i in range(n):
        a = 2 * pi * i / n
        side = [(rp - ded * m, half * (1.0 if leaf else 1.02)), (rp - .5 * m, half * 1.0), (rp, half)]
        tip = []
        for k in range(1, 6):
            u = k / 6
            tip.append((rp + add * m * sin(u * pi / 2), half * (cos(u * pi / 2) ** (.9 if leaf else .72))))
        half_pts = side + tip
        pts += [(r, a - w) for r, w in half_pts] + [(rp + add * m, a)] + [(r, a + w) for r, w in reversed(half_pts)]
        b0, b1 = a + half, a + 2 * pi / n - half              # bottom of the gap
        rr = rp - ded * m
        pts += [(rr - .10 * m, b0 + (b1 - b0) * q) for q in (.3, .7)]
    return [(r * cos(a), r * sin(a)) for r, a in pts]


def spokes(r0, r1, n, w0, w1, a0=0.0, corner=.35, m=7):
    """The n windows between spokes: rounded, from radius r0 to r1; w0/w1 = spoke width at the hub and the rim."""
    out = []
    for i in range(n):
        a, b = 2 * pi * i / n + a0, 2 * pi * (i + 1) / n + a0
        lo = lambda r, w: (a + math.asin(min(.99, w / 2 / r)), b - math.asin(min(.99, w / 2 / r)))
        (a0i, b0i), (a1, b1) = lo(r0, w0), lo(r1, w1)
        raw = [(r0, a0i + (b0i - a0i) * k / m) for k in range(m + 1)][::-1] + [(r1, a1 + (b1 - a1) * k / (m * 3)) for k in range(m * 3 + 1)]
        pts = [Vector((r * cos(t), r * sin(t))) for r, t in raw]
        out.append(fillet(pts, corner))
    return out


def fillet(pts, r, n=5, ang=25):
    """Rounds the sharp corners of a closed loop."""
    P_, res = [Vector(p) for p in pts], []
    k = len(P_)
    for i, b in enumerate(P_):
        a, c = P_[i - 1], P_[(i + 1) % k]
        u, v = a - b, c - b
        if u.length < 1e-6 or v.length < 1e-6:
            continue
        turn = 180 - math.degrees(u.angle(v))
        if turn < ang:
            res.append(tuple(b))
            continue
        q = min(r, u.length * .48, v.length * .48)
        p0, p1 = b + u.normalized() * q, b + v.normalized() * q
        for j in range(n + 1):
            t = j / n
            res.append(tuple(p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p1 * t * t))
    return res


def capsule(pts, widths, n=14):
    """Outline of a smooth arm through pts with round ends and the given half-widths."""
    P_ = [Vector(p) for p in pts]
    L, R = [], []
    for i, p in enumerate(P_):
        t = ((P_[min(i + 1, len(P_) - 1)] - p).normalized() if i < len(P_) - 1 else Vector((0, 0))) + ((p - P_[i - 1]).normalized() if i else Vector((0, 0)))
        t = t.normalized()
        nn = Vector((-t.y, t.x))
        L.append(p + nn * widths[i]); R.append(p - nn * widths[i])
    d0, d1 = (P_[1] - P_[0]).normalized(), (P_[-1] - P_[-2]).normalized()
    cap = lambda c, d, w, s: [c + Matrix.Rotation(s + pi * k / n, 2) @ (d * w) for k in range(1, n)]
    return [tuple(q) for q in R + cap(P_[-1], d1, widths[-1], -pi / 2) + L[::-1] + cap(P_[0], d0, widths[0], pi / 2)]


def curve_pts(ctrl, n=10):
    """Catmull-Rom through control points (x, y, width)."""
    C = [Vector(c) for c in ctrl]
    C = [C[0] * 2 - C[1]] + C + [C[-1] * 2 - C[-2]]
    out = []
    for i in range(1, len(C) - 2):
        a, b, c, d = C[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(C[-2])
    return [(q.x, q.y) for q in out], [q.z for q in out]


def ribbon(name, path, h, th, mat, z=0.0, parent=None):
    """A flat metal strip standing on edge along a list of 2D points. Returns the object and a vertex function for morphs."""
    def verts(pts):
        Q = [Vector(p) for p in pts]
        vs = []
        for i, p in enumerate(Q):
            t = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized()
            nn = Vector((-t.y, t.x)) * th / 2
            e = h * .10
            for s, zz in ((-1, z - h / 2 + e), (-.5, z - h / 2), (.5, z - h / 2), (1, z - h / 2 + e), (1, z + h / 2 - e), (.5, z + h / 2), (-.5, z + h / 2), (-1, z + h / 2 - e)):
                vs.append((p.x + nn.x * s, p.y + nn.y * s, zz))
        return vs
    n = len(path)
    fs = [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(n - 1) for j in range(8)]
    fs += [tuple(range(8))[::-1], tuple(range((n - 1) * 8, n * 8))]
    ob = B.mesh(name, verts(path), fs, mat)
    ob.data.set_sharp_from_angle(angle=rad(50))
    if parent:
        ob.parent = parent
    return ob, verts


def morph(ob, fn, S, step=1):
    """Reshape a mesh over the shot: fn(t) -> vertex list, stored as absolute shape keys so motion blur sees it."""
    fr = list(range(-1, S.n + 2, step))
    if fr[-1] < S.n + 1:
        fr.append(S.n + 1)
    for f in fr:
        kb = ob.shape_key_add(name=f"f{f}", from_mix=False)
        kb.data.foreach_set("co", [c for v in fn(f / B.FPS) for c in v])
        kb.interpolation = "KEY_LINEAR"
    sk = ob.data.shape_keys
    sk.use_relative = False
    fs = [k.frame for k in sk.key_blocks]
    for f, x in zip(fr, fs):
        sk.eval_time = x
        sk.keyframe_insert("eval_time", frame=f)
    act = sk.animation_data.action
    for c in fcurves(act):
        for k in c.keyframe_points:
            k.interpolation = "LINEAR"


def fcurves(act):
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    return [c for l in act.layers for s in l.strips for b in s.channelbags for c in b.fcurves]


def spin(ob, fn, S, axis=2, off=0.0):
    """fn(t) -> degrees (counter-clockwise from the back); keyed in radians."""
    B.track(ob, "rotation_euler", lambda t: rad(fn(t)) + off, S, index=axis)


def text(name, s, mat, size, loc, rot=(0, 0, 0), depth=.02, parent=None, mirror=False):
    f = B.CACHE.get("font") or bpy.data.fonts.load(FONT)
    B.CACHE["font"] = f
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.font, cu.size, cu.align_x, cu.align_y, cu.resolution_u = s, f, size, "CENTER", "CENTER", 6
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = depth, size * .012, 2
    tmp = B.link(bpy.data.objects.new(name + "T", cu))
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.materials.clear(); me.materials.append(mat)
    ob = B.link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler = loc, rot
    if parent:
        ob.parent = parent
    return ob


# ---------- small parts ----------
def jewel(loc, z, r=.42, parent=None, chaton=True):
    """A red bearing jewel with its oil cup, in a gold ring."""
    o = lathe("Jewel", [(r * .16, z - .16), (r, z - .16), (r, z + .02), (r * .86, z + .07), (r * .62, z + .06), (r * .34, z - .035), (r * .16, z - .05)], M("ruby"), 48, (*loc, 0), parent)
    if chaton:
        lathe("Chaton", rim(r * .98, r * 1.36, z - .14, z + .055, .03), M("goldp"), 48, (*loc, 0), parent)
    return o


def screw(loc, z, r=.42, parent=None, a=0.0, mat=None):
    """A blued, slotted screw head."""
    w = r * .13
    n = 40
    al = math.asin(w / r)
    arc = lambda s: [(r * cos(t + s), r * sin(t + s)) for t in [al + (pi - 2 * al) * k / n for k in range(n + 1)]]
    for s in (0, pi):
        o = flat("Screw", [arc(s)], z, z + .20, mat or M("bscrew"), .045, 3, (*loc, 0), parent)
        o.rotation_euler = (0, 0, a)
    o = rod("ScrewB", r * .97, z - .05, z + .10, mat or M("bscrew"), (*loc, 0), parent)


def wheel(name, n, rp, z, loc, mat, hub=.55, arms=4, th=.2, width=None, parent=None, a0=0.0):
    """A spoked gear wheel with its hub. Returns an empty to turn."""
    R_ = B.empty(name, (*loc, 0))
    if parent:
        R_.parent = parent
    m = 2 * rp / n
    inner = rp - 1.15 * m - (width or rp * .13)
    holes = spokes(hub + .22, inner, arms, rp * .15, rp * .10, a0, rp * .07)
    flat(name + "W", [gear_loop(n, rp)] + holes, z - th / 2, z + th / 2, mat, .022, 2, parent=R_)
    lathe(name + "H", rim(.05, hub, z - th * .9, z + th * .9, .05), mat, 48, parent=R_)
    return R_


def pinion(name, n, rp, z0, z1, parent, a0=0.0, arbor=None):
    o = flat(name, [gear_loop(n, rp, True)], z0, z1, M("pinion"), .02, 2, parent=parent)
    o.rotation_euler = (0, 0, a0)
    if arbor:
        z2, z3 = arbor
        rr = rp * .42
        lathe(name + "Ar", [(0, z2), (.09, z2), (.09, z2 + .25), (rr, z2 + .32), (rr, z3 - .32), (.09, z3 - .25), (.09, z3), (0, z3)], M("steel"), 32, parent=parent, closed=False)
    return o


# ---------- the escapement ----------
def loc2world(p):
    """Escapement drawing (last gear at the origin, line of centres up) -> movement coordinates."""
    a = rad(LINE - 90)
    return Vector((E.x + p[0] * cos(a) - p[1] * sin(a), E.y + p[0] * sin(a) + p[1] * cos(a)))


def escape_wheel(parent=None):
    """The last gear: fifteen hooked teeth. Front tips at angle 0 point along the line of centres when th = 0."""
    R_ = B.empty("EscW", (*E, 0))
    R_.parent = parent
    r = X.R
    loop = []
    for k in range(X.N):
        a = -24 * k                                           # going counter-clockwise = negative clockwise angle
        tooth = [(r * .74, -12.4), (r * .84, -8.6), (r * .955, -6.5), (r * X.HEEL, -4.7), (r, 0), (r * .935, -1.9), (r * .84, -5.0), (r * .74, -7.4)]
        pts = [X.pol(q, a + w) for q, w in tooth][::-1]
        gap = [X.pol(r * .715, a - 12.4 - 24 * 0 - w) for w in (3.6, 7.2)]
        loop += pts + gap
    inner = spokes(.80, r * .60, 4, .42, .34, 0, .16)
    o = flat("EscT", [[tuple(p) for p in loop]] + inner, ZE - .11, ZE + .11, M("violet:esc"), .02, 3, parent=R_)
    o.rotation_euler = (0, 0, rad(LINE - 90))
    lathe("EscH", rim(.05, .55, ZE - .2, ZE + .2, .05), M("violet"), 48, parent=R_)
    pinion("EscP", 8, .40, .65, 1.75, R_, 0, (.1, 3.6))
    return R_


def prism(name, loop, z0, z1):
    o = flat(name, [loop], z0, z1, M("white:fork"), .0001, 1)
    return o


def fork(parent=None):
    """The fork: one body, two red jewels set in its arms, a slot for the swinging wheel's pin. Turn the empty by phi."""
    R_ = B.empty("Fork", (*P, 0))
    R_.parent = parent
    G = B.empty("ForkG")
    G.parent = R_
    G.rotation_euler = (0, 0, rad(LINE - 90))
    c = Vector(X.P)
    z0, z1 = ZE - .13, ZE + .13
    bits = []
    for J in (X.ENTRY, X.EXIT):
        q = [Vector(p) - c for p in J]                        # front tip, let-off tip, back, front back
        ax = (q[3] - q[0]).normalized()
        side = (q[2] - q[3]).normalized()
        base = [q[3] - ax * .50 - side * .15, q[2] - ax * .50 + side * .15, q[2] + ax * .10 + side * .15, q[3] + ax * .10 - side * .15]
        mid = (base[0] + base[1] + base[2] + base[3]) / 4
        pts, w = curve_pts([(mid.x, mid.y, .24), (mid.x * .52, mid.y * .75 + .17, .21), (0, .02, .34)], 8)
        bits += [[tuple(p) for p in base], capsule(pts, w)]
        o = flat("Pallet", [[tuple(p) for p in (q if area2(q) > 0 else q[::-1])]], ZE - .26, ZE + .26, M("ruby"), .018, 2, parent=G)
    yn = X.D - X.RHO                                           # where the pin sits in the middle of the slot
    pts, w = curve_pts([(0, 0, .42), (0, .9, .20), (0, yn - 1.1, .14), (0, yn - .52, .24)], 8)
    bits += [circle(.46, 40), capsule(pts, w)]
    s, g = .42, .155                                           # horns and slot
    horn = [(-.22, yn - .75), (.22, yn - .75), (.46, yn - .40), (.50, yn - .02), (.40, yn + .30), (.235, yn + .12), (g, yn - .10), (g, yn - .42), (-g, yn - .42),
            (-g, yn - .10), (-.235, yn + .12), (-.40, yn + .30), (-.50, yn - .02), (-.46, yn - .40)]
    bits.append(fillet([Vector(p) for p in horn], .05, 3))
    base = None
    for i, lp in enumerate(bits):
        lp = lp if area2([Vector(p) for p in lp]) > 0 else lp[::-1]
        o = prism(f"Fb{i}", lp, z0 + .0007 * i, z1 - .0007 * i)
        if base is None:
            base = o
            continue
        md = base.modifiers.new("U", "BOOLEAN")
        md.operation, md.solver, md.object = "UNION", "EXACT", o
        bpy.context.view_layer.objects.active = base
        bpy.ops.object.modifier_apply({"object": base}, modifier=md.name) if False else apply_mod(base, md)
        bpy.data.objects.remove(o)
    base.name = "ForkBody"
    base.parent = G
    bv = B.bevel(base, .035, 3, 40)
    bv.harden_normals = False
    base.data.polygons.foreach_set("use_smooth", [True] * len(base.data.polygons))
    base.data.set_sharp_from_angle(angle=rad(40))
    lathe("ForkAr", [(0, .5), (.08, .5), (.08, .8), (.17, .9), (.17, 3.2), (.08, 3.3), (.08, 3.6), (0, 3.6)], M("steel"), 32, parent=G, closed=False)
    lathe("ForkHub", rim(.05, .36, ZE + .10, ZE + .30, .04), M("goldp"), 40, parent=G)
    return R_


def apply_mod(ob, md):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.remove(md)
    old = ob.data
    ob.data = me
    return old


def area2(q):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, list(q[1:]) + [q[0]]))


# ---------- the swinging wheel and its spring ----------
HAIR_Z, HAIR_N = 5.15, 11.0


def hair_pts(beta, ri=.62, ro=3.15, turns=HAIR_N, per=44):
    """Flat spiral. Its inner end turns with the wheel (beta, degrees), its outer end is held still; the coils breathe."""
    n = int(turns * per)
    b = rad(beta)
    a_end = rad(LINE + 70)
    out = []
    for i in range(n + 1):
        u = i / n
        a = a_end - 2 * pi * turns * (1 - u) + b * (1 - u)
        r = ri + (ro - ri) * u + .055 * b * sin(pi * u) ** 1.2
        out.append((r * cos(a), r * sin(a)))
    return out


def balance(parent=None, hair=True, S=None, beta=None, spring=True):
    """The swinging wheel. Returns (empty to turn, hairspring object)."""
    R_ = B.empty("Bal", (*BAL, 0))
    R_.parent = parent
    ro, ri, z0, z1 = 5.0, 4.32, 4.0, 4.62
    lathe("BalRim", rim(ri, ro, z0, z1, .09), M("blue:bal"), 160, parent=R_)
    lathe("BalRimG", rim(ri + .16, ro - .16, z1 - .02, z1 + .035, .02), M("goldp"), 160, parent=R_)
    for k in range(3):
        a = rad(LINE + 90 + 120 * k)
        pts, w = curve_pts([(0, 0, .42), (1.4, 0, .26), (3.2, 0, .24), (4.45, 0, .42)], 8)
        o = flat("BalArm", [capsule(pts, w)], 4.12, 4.42, M("blue:bal"), .05, 3, parent=R_)
        o.rotation_euler = (0, 0, a)
    for k in range(18):
        a = rad(LINE + 10 + 20 * k)
        o = rod("BalScrew", .19, 0, .40, M("goldp"), b=.05, n=24, parent=R_)
        o.matrix_local = Matrix.Translation((ro * .992 * cos(a), ro * .992 * sin(a), (z0 + z1) / 2)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(pi / 2, 4, "Y")
        o = rod("BalScrN", .10, -.1, .05, M("goldp"), b=.01, n=16, parent=R_)
        o.matrix_local = Matrix.Translation((ro * .99 * cos(a), ro * .99 * sin(a), (z0 + z1) / 2)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(pi / 2, 4, "Y")
    lathe("Staff", [(0, .6), (.07, .6), (.07, 1.0), (.16, 1.1), (.22, 2.7), (.30, 3.9), (.52, 3.95), (.52, 4.5), (.34, 4.55), (.34, 4.9), (.20, 5.0), (.20, 5.75), (.07, 5.85), (.07, 6.3), (0, 6.3)], M("steel"), 40, parent=R_, closed=False)
    lathe("Collet", rim(.20, .60, HAIR_Z - .17, HAIR_Z + .17, .04), M("goldp"), 40, parent=R_)
    # the roller: a small disc under the wheel that carries the red pin
    lathe("Roller", rim(.2, 1.22, 2.85, 3.10, .05), M("blue"), 64, parent=R_)
    a = rad(LINE + 180)
    n_ = 24                                                    # the pin is a D in section
    d = [(.135 * cos(2 * pi * k / n_), max(-.095, .135 * sin(2 * pi * k / n_))) for k in range(n_)]
    o = flat("Pin", [d], ZE - .24, 2.92, M("ruby"), .02, 2, (X.RHO * cos(a), X.RHO * sin(a), 0), R_)
    o.rotation_euler = (0, 0, a - pi / 2)
    h = None
    if spring:
        h, vf = ribbon("Hair", hair_pts(0), .26, .045, M("hair"), HAIR_Z, parent)
        h.location = (*BAL, 0)
        if S and beta:
            morph(h, lambda t: vf(hair_pts(beta(t))), S)
        e = hair_pts(0)[-1]
        o = flat("Stud", [capsule([(e[0] * .97, e[1] * .97), (e[0] * 1.16, e[1] * 1.16)], [.17, .24])], HAIR_Z - .2, HAIR_Z + .55, M("steel"), .04, 3, (*BAL, 0), parent)
    return R_, h


# ---------- the main spring ----------
BR = 5.35                              # inside radius of the barrel
ARB = 1.05


def main_pts(k, turns0=6.2, turns1=9.6, th=.15, per=56):
    """The long orange spring in its barrel. k = 0: run down, lying against the wall; k = 1: wound tight round the middle.
    The strip has one length; only where its coils lie changes."""
    n = 760
    tn = turns0 + (turns1 - turns0) * k
    out = []
    gap0, gap1 = th * 1.45, th * 1.5
    for i in range(n + 1):
        u = i / n
        # loose: a quick sweep from the middle to the wall, then coils packed outwards; tight: coils packed inwards, then a sweep out
        a = 2 * pi * tn * u
        loose = ARB + (BR - .12 - gap0 * (1 - u) * turns0 - ARB) * B.smooth(u, 0, .16)
        tight_r = ARB + .05 + gap1 * 1.55 * u * turns1
        tight = tight_r + (BR - .12 - tight_r) * B.smooth(u, .86, 1.0)
        r = loose + (tight - loose) * B.smooth(k, 0, 1)
        out.append((r, a - 2 * pi * tn))                      # the outer end stays at angle 0 on the wall
    return [(r * cos(a), r * sin(a)) for r, a in out]


def barrel(parent=None, k=.85, S=None, kfn=None, ratchet=True, cup="gold"):
    """The spring's drum (open on top), its gear, the spring, and the winding gear above it."""
    R_ = B.empty("Barrel", (*BAR, 0))
    R_.parent = parent
    flat("BarT", [gear_loop(80, 6.0), circle(5.2, 96)], .45, .85, M("gold:barrel"), .025, 2, parent=R_)
    lathe("BarD", [(0, .5), (5.60, .5), (5.66, .56), (5.66, 2.55), (5.60, 2.62), (5.44, 2.62), (5.38, 2.55), (5.38, .80), (5.30, .72), (0, .72)], M("gold:barrel"), 128, parent=R_, closed=False)
    A = B.empty("BarArb", (*BAR, 0))
    A.parent = parent
    lathe("BarA", [(0, .3), (ARB - .06, .3), (ARB, .75), (ARB, 2.5), (ARB - .08, 2.6), (.6, 2.62), (.6, 3.9), (.52, 4.0), (0, 4.0)], M("steel"), 64, parent=A, closed=False)
    sp, vf = ribbon("MainSpring", main_pts(k), 1.62, .15, M("orange:barrel"), 1.62, None)
    sp.parent = A if not S else R_
    if S and kfn:
        morph(sp, lambda t: vf(main_pts(kfn(t))), S)
    if ratchet:
        o = flat("Ratchet", [gear_loop(42, 4.2)] + spokes(1.0, 3.35, 5, .62, .46, .3, .2), 3.42, 3.68, M("brushed"), .03, 2, parent=A)
        screw((0, 0), 3.72, .72, A, .5)
    return R_, A, sp
