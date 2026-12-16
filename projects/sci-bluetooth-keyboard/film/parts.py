"""Models for the keyboard film. 1 unit = 1 cm. x right, y away from the typist, z up; the top of the switch plate is z = 0.

Colour language: berry keys; amber = the backlight (nothing else); green = the signal, from the first contact to the
computer; pink, gold and violet = other gadgets' waves. Cuts are done in the materials: every solid is closed, so where
the cutting plane removes its front, the back faces seen inside it are painted as a flat cut face (see `clip`).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../lab/blender-science-run"))
import bsci as B   # noqa: E402

sin, cos, pi = math.sin, math.cos, math.pi
U = 1.905                                   # key spacing
GREEN = (.02, 1.0, .22)
AMBER = (1.0, .40, .06)
BERRY, CORAL, CREAM = (.170, .006, .050), (.80, .085, .055), (.80, .62, .47)
GOLD = (1.0, .62, .20)
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../.venv/fonts/Montserrat-ExtraBold.ttf")


# ---------- shader helpers ----------
def N(nt, kind, **kw):
    n = nt.nodes.new("ShaderNode" + kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def math_(nt, op, a, b=None, clamp=False):
    n = N(nt, "Math", operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


class State:
    """Per-scene switches read while materials are made."""
    cut = None          # value node socket of the cutting plane (y), or None
    wash = None         # dict of the wave wash, or None


def shared_value(name, v=0.0):
    """A node group with one keyable value, usable in every material. Returns (group, socket to key)."""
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


def finish(m, color=(.5, .5, .5), clip=True, wash=True):
    """Adds the cutting plane and the wave wash of this scene to a finished material."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    geo = None
    if State.wash and wash:
        src = State.wash["add"](nt, src)
    if State.cut and clip:
        geo = N(nt, "NewGeometry")
        sep = N(nt, "SeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        gone = math_(nt, "LESS_THAN", sep.outputs["Y"], use_value(nt, State.cut))
        e = N(nt, "Emission")
        c = [min(1, x * 1.25 + .035) for x in color]
        e.inputs["Color"].default_value = (*c, 1)
        iy = N(nt, "SeparateXYZ")
        nt.links.new(geo.outputs["Incoming"], iy.inputs[0])
        k = math_(nt, "DIVIDE", math_(nt, "SUBTRACT", use_value(nt, State.cut), sep.outputs["Y"]), iy.outputs["Y"])
        sc, ad = N(nt, "VectorMath", operation="SCALE"), N(nt, "VectorMath", operation="ADD")
        nt.links.new(geo.outputs["Incoming"], sc.inputs[0]); nt.links.new(k, sc.inputs["Scale"])
        nt.links.new(geo.outputs["Position"], ad.inputs[0]); nt.links.new(sc.outputs[0], ad.inputs[1])
        fine, wide, pz = N(nt, "TexNoise"), N(nt, "TexNoise"), N(nt, "SeparateXYZ")
        fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 42, 8
        wide.inputs["Scale"].default_value = 2.2
        for q in (fine, wide, pz):
            nt.links.new(ad.outputs[0], q.inputs["Vector"])
        grain = math_(nt, "ADD", math_(nt, "MULTIPLY", fine.outputs[0], .22), math_(nt, "ADD", math_(nt, "MULTIPLY", wide.outputs[0], .34), .38))
        lamp = math_(nt, "EXPONENT", math_(nt, "MULTIPLY", math_(nt, "ABSOLUTE", math_(nt, "ADD", pz.outputs["Z"], -.10)), -1.6))     # brightest at the lit plate
        nt.links.new(math_(nt, "MULTIPLY", grain, math_(nt, "ADD", math_(nt, "MULTIPLY", lamp, .62), .50)), e.inputs["Strength"])
        back, hole, tr = N(nt, "MixShader"), N(nt, "MixShader"), N(nt, "BsdfTransparent")
        nt.links.new(geo.outputs["Backfacing"], back.inputs[0])
        nt.links.new(src, back.inputs[1])
        nt.links.new(e.outputs[0], back.inputs[2])
        nt.links.new(gone, hole.inputs[0])
        nt.links.new(back.outputs[0], hole.inputs[1])
        nt.links.new(tr.outputs[0], hole.inputs[2])
        src = hole.outputs[0]
    nt.links.new(src, out.inputs["Surface"])
    return m


def M(name, color, rough=.45, clip=True, wash=True, **kw):
    key = "M:" + name
    if key not in B.CACHE:
        B.CACHE[key] = finish(B.mat(name, color, rough, **kw), color, clip, wash)
    return B.CACHE[key]


def glow(name, color, strength, clip=True, wash=False):
    key = "M:" + name
    if key not in B.CACHE:
        B.CACHE[key] = finish(B.emission(name, color, strength), color, clip, wash)
    return B.CACHE[key]


def strength_of(m):
    return next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]


# ---------- shapes ----------
def rrect(w, d, r, n=7, side=1):
    """Rounded rectangle, counter-clockwise from +x side."""
    r = min(r, w / 2 - 1e-4, d / 2 - 1e-4)
    pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * cos(a), cy + r * sin(a)))
    if side > 1:                                                      # extra points along the straight runs
        out = []
        for i, p in enumerate(pts):
            out.append(p)
            if i % (n + 1) == n:
                q = pts[(i + 1) % len(pts)]
                out += [(p[0] + (q[0] - p[0]) * k / side, p[1] + (q[1] - p[1]) * k / side) for k in range(1, side)]
        pts = out
    return pts


def loft(name, loops, mat, smooth=True, close=True):
    """Loops of equal length, bottom to top (outward normals for counter-clockwise loops going up)."""
    n, vs, fs = len(loops[0]), [p for l in loops for p in l], []
    for i in range(len(loops) - 1):
        for j in range(n):
            k = (j + 1) % n
            fs.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    if close:
        fs.append(tuple(range(n))[::-1])
        fs.append(tuple(range((len(loops) - 1) * n, len(loops) * n)))
    return B.mesh(name, vs, fs, mat, smooth)


def slab(name, w, d, z0, z1, mat, r=.1, b=.03, loc=(0, 0, 0), seg=3):
    """Closed rounded box with softened top and bottom edges."""
    L = []
    for i in range(seg + 1):
        a = pi / 2 * i / seg
        q = b * (1 - sin(a))
        L.append([(x, y, z0 + b * (1 - cos(a))) for x, y in rrect(w - 2 * q, d - 2 * q, max(.004, r - q))])
    for i in range(seg + 1):
        a = pi / 2 * i / seg
        q = b * (1 - cos(a))
        L.append([(x, y, z1 - b * (1 - sin(a))) for x, y in rrect(w - 2 * q, d - 2 * q, max(.004, r - q))])
    ob = loft(name, L, mat)
    ob.location = loc
    return ob


def tube(name, pts, r, mat, n=10, caps=True):
    """Round wire along points; stores the distance along it (0..1) as the attribute `u`."""
    P = [Vector(p) for p in pts]
    vs, fs, us = [], [], []
    up, L = Vector((0, 0, 1)), [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    t0 = (P[1] - P[0]).normalized()
    nrm = t0.cross(up if abs(t0.z) < .9 else Vector((1, 0, 0))).normalized()
    for i, p in enumerate(P):
        t = ((P[min(i + 1, len(P) - 1)] - p).normalized() + (p - P[max(i - 1, 0)]).normalized()).normalized()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bn = t.cross(nrm)
        for j in range(n):
            a = 2 * pi * j / n
            vs.append(p + (nrm * cos(a) + bn * sin(a)) * (r[i] if isinstance(r, list) else r))
            us.append(L[i] / L[-1])
    for i in range(len(P) - 1):
        for j in range(n):
            k = (j + 1) % n
            fs.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    if caps:
        fs += [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]
    ob = B.mesh(name, vs, fs, mat)
    at = ob.data.attributes.new("u", "FLOAT", "POINT")
    at.data.foreach_set("value", us)
    return ob


def rounded(pts, r=.12, n=5):
    """Polyline with its corners cut round."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b), (c - b)
        k = min(r, u.length / 2.01, v.length / 2.01)
        p, q = b + u.normalized() * k, b + v.normalized() * k
        for i in range(n + 1):
            t = i / n
            out.append(p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t)
    return out + [P[-1]]


def dense(pts, step):
    P, out = [Vector(p) for p in pts], []
    for a, b in zip(P, P[1:]):
        k = max(1, int((b - a).length / step))
        out += [a.lerp(b, i / k) for i in range(k)]
    return out + [P[-1]]


def pulse_mat(name, color=GREEN, strength=14, tail=.35, base=0.0, rest=(.75, .40, .16), rough=.3):
    """Metal wire carrying light: bright from `head - tail` to `head` along the tube's `u`. Returns (material, head socket)."""
    m = B.mat(name, rest, rough, metal=1.0)
    nt = m.node_tree
    b = B.bsdf(m)
    at, hv = N(nt, "Attribute"), N(nt, "Value")
    at.attribute_name = "u"
    hv.outputs[0].default_value = -1
    d = math_(nt, "SUBTRACT", hv.outputs[0], at.outputs["Fac"])          # distance behind the head
    on = math_(nt, "GREATER_THAN", d, 0)
    fade = math_(nt, "SUBTRACT", 1, math_(nt, "DIVIDE", d, tail), clamp=True)
    k = math_(nt, "ADD", math_(nt, "MULTIPLY", on, math_(nt, "POWER", fade, 1.5)), math_(nt, "MULTIPLY", on, base))
    b.inputs["Emission Color"].default_value = (*color, 1)
    nt.links.new(math_(nt, "MULTIPLY", k, strength), b.inputs["Emission Strength"])
    finish(m, rest)
    return m, hv.outputs[0]


def text(name, s, mat, size=.5, loc=(0, 0, 0), rot=(0, 0, 0), depth=.01, dish=None, align="CENTER"):
    """Text as a mesh, lying in its own xy plane. dish(x, y) -> z lays it on a curved surface (subdivided first)."""
    f = B.CACHE.get("font") or bpy.data.fonts.load(FONT)
    B.CACHE["font"] = f
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.font, cu.size, cu.align_x, cu.align_y = s, f, size, align, "CENTER"
    cu.resolution_u = 6
    cu.extrude = 0 if dish else depth
    tmp = B.link(bpy.data.objects.new(name + "T", cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    if dish:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        for _ in range(2):
            bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > size * .16], cuts=1)
            bmesh.ops.triangulate(bm, faces=bm.faces)
        for v in bm.verts:
            v.co.z = dish(v.co.x, v.co.y) + depth
        bm.to_mesh(me)
        bm.free()
    me.materials.clear()
    me.materials.append(mat)
    ob = B.link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler = loc, rot
    return ob


# ---------- keys ----------
ROW = {0: (.94, 9), 1: (.94, 9), 2: (.82, 5), 3: (.80, -2), 4: (.86, -8), 5: (.86, -8)}        # height, tilt in degrees
CAP_Z = .62                                 # bottom edge of a key at rest
TRAVEL = .40


def cap_dims(w):
    return w * U - .085, U - .085, w * U - .60, 1.40


def dish_z(x, y, tw, td, dip=.075):
    """Shallow cylinder running front to back, plus a touch of bowl."""
    return -dip * (1 - min(1, (x / (tw / 2)) ** 2)) - .02 * (1 - min(1, (y / (td / 2)) ** 2))


def cap_mesh(w, row, mat):
    """A closed, hollow, sculpted keycap: outside, rounded shoulder, dished top, thick wall, inner roof, cross post."""
    key = ("cap", w, row, mat.name)
    if key in B.CACHE:
        return B.CACHE[key]
    bw, bd, tw, td = cap_dims(w)
    h, tilt = ROW[row]
    sl = math.tan(math.radians(tilt))
    n = 9
    L = []

    def ring(ww, dd, r, z, yo=0.0, f=None):
        return [(x, y + yo, f(x, y) if f else z) for x, y in rrect(ww, dd, r, n, 12)]
    top = lambda x, y: h + y * sl
    yo = .05                                                        # the top sits a little to the back
    L.append(ring(bw - .03, bd - .03, .12, 0))
    L.append(ring(bw, bd, .14, .02))
    for i in range(1, 9):                                           # side walls, slightly full
        k = i / 8
        q = k + .10 * sin(pi * k)
        a, b_ = bw + (tw + .13 - bw) * q, bd + (td + .13 - bd) * q
        L.append([(x, y + yo * k, .02 + (top(x, y) - .12 - .02) * k) for x, y in rrect(a, b_, .14 + .16 * k, n, 12)])
    for i in range(1, 8):                                           # rounded shoulder
        a = pi / 2 * i / 7
        ww, dd = tw + .13 - .20 * (1 - cos(a)), td + .13 - .20 * (1 - cos(a))
        hx = lambda v, lim: max(-lim, min(lim, v))
        L.append([(x, y + yo, top(x, y) - .12 + .115 * sin(a) + sin(a) * dish_z(hx(x, (tw - .07) / 2), hx(y, (td - .07) / 2), tw - .07, td - .07))
                  for x, y in rrect(ww, dd, .30 - .06 * (1 - cos(a)), n, 12)])
    iw, id_ = tw - .07, td - .07
    for i in range(1, 11):                                          # dished top
        s = 1 - i / 10.5
        L.append([(x * s, y * s + yo, top(x * s, y * s) - .005 + dish_z(x * s, y * s, iw, id_))
                  for x, y in rrect(iw, id_, .24, n, 12)])
    outer = [[Vector(p) for p in l] for l in L]
    inner = [[Vector(p) for p in ring(bw - .24, bd - .24, .08, 0)], [Vector(p) for p in ring(bw - .26, bd - .26, .10, .05)]]
    for k in (.5, 1.0):
        a, b_ = bw - .26 + (tw - .10 - bw + .26) * k, bd - .26 + (td - .10 - bd + .26) * k
        inner.append([Vector((x, y + yo * k, .05 + (top(x, y) - .30 - .05) * k)) for x, y in rrect(a, b_, .12, n, 12)])
    inner.append([Vector((x * .1, y * .1 + yo, h - .30)) for x, y in rrect(tw - .10, td - .10, .12, n, 12)])
    m = len(outer[0])
    vs = [p for l in outer + inner for p in l]
    fs = []
    no = len(outer)
    for i in range(no - 1):
        fs += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    fs.append(tuple(range((no - 1) * m, no * m)))
    for i in range(no, no + len(inner) - 1):
        fs += [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for j in range(m)]
    e = no + len(inner) - 1
    fs.append(tuple(range(e * m, (e + 1) * m))[::-1])
    fs += [(j, no * m + j, no * m + (j + 1) % m, (j + 1) % m) for j in range(m)]           # bottom rim
    me = bpy.data.meshes.new(f"Cap{w}_{row}")
    me.from_pydata(vs, [], fs)
    me.update()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    B.CACHE[key] = me
    return me


def cap_plastic(name, color, rough=.40):
    """Dyed plastic with the fine grain real keycaps have."""
    return M(name, color, rough, noise=(1.1, tuple(c * .82 for c in color), .55), bump=(95, .10), spec=.42)


def legend_mat(name="Legend", k=2.6):
    return glow(name, (1.0, .50, .15), k)


class Key:
    """One keycap with its glowing letters. .root moves the whole key (its origin: centre of the bottom edge)."""

    def __init__(self, label, w, row, x, y, color=None, lm=None, size=None, root=None):
        self.label, self.w, self.row, self.x, self.y = label, w, row, x, y
        pm = cap_plastic("CapBerry", BERRY) if color is None else cap_plastic(*color)
        self.root = B.empty("K_" + label, (x, y, CAP_Z))
        if root:
            self.root.parent = root
        ob = B.link(bpy.data.objects.new("C_" + label, cap_mesh(w, row, pm)))
        ob.parent = self.root
        if State.cut:                                                # the round post that grips the stem (only seen cut open)
            po = []
            for rr, zz in ((.205, .06), (.30, .06), (.30, ROW[row][0] - .29), (.205, ROW[row][0] - .29)):
                po.append([(rr * cos(2 * pi * j / 40), rr * sin(2 * pi * j / 40), zz) for j in range(40)])
            ps = loft("Post", po + [po[0]], pm, close=False)
            ps.parent = self.root
        self.cap, self.legends = ob, []
        lm = lm or legend_mat()
        h, tilt = ROW[row]
        sl = math.tan(math.radians(tilt))
        _, _, tw, td = cap_dims(w)
        iw, id_ = tw - .07, td - .07
        d0 = dish_z(iw / 2, id_ / 2, iw, id_)
        z = lambda X, Y: h + (Y - .05) * sl - .005 + dish_z(X, Y - .05, iw, id_) - d0
        parts = label.split("|")
        if len(parts) == 2:                                           # shifted sign above, plain below
            items = [(parts[0], 0, .33, .43), (parts[1], 0, -.24, .46)]
        else:
            s = size or (.74 if len(label) == 1 else .36)
            items = [(label, 0, .07, s)] if label else []
        for t, cx, cy, s in items:
            self.legends.append(self.put(t, lm, s, cx, cy, z))

    def put(self, t, lm, s, cx, cy, z):
        o = text("L_" + t, t, lm, s, dish=lambda a, b: z(a + cx, b + cy), depth=.004)
        o.parent, o.location = self.root, (cx, cy, 0)
        o.visible_shadow = False
        return o

    def press(self, fn, S):
        """fn(t) 0..1 of the travel."""
        B.track(self.root, "location", lambda t: (self.x, self.y, CAP_Z - TRAVEL * fn(t)), S)


ROWS = [
    (0, [("ESC", 1), ("F1", 1), ("F2", 1), ("F3", 1), ("F4", 1), ("F5", 1), ("F6", 1), ("F7", 1), ("F8", 1), ("F9", 1), ("F10", 1), ("F11", 1), ("F12", 1)]),
    (1, [("~|`", 1), ("!|1", 1), ("@|2", 1), ("#|3", 1), ("$|4", 1), ("%|5", 1), ("^|6", 1), ("&|7", 1), ("*|8", 1), ("(|9", 1), (")|0", 1), ("_|-", 1), ("+|=", 1), ("BACK", 2), ("HOME", 1)]),
    (2, [("TAB", 1.5)] + [(c, 1) for c in "QWERTYUIOP"] + [("{|[", 1), ("}|]", 1), ("||\\", 1.5), ("UP", 1)]),
    (3, [("CAPS", 1.75)] + [(c, 1) for c in "ASDFGHJKL"] + [(":|;", 1), ("\"|'", 1), ("ENTER", 2.25), ("DOWN", 1)]),
    (4, [("SHIFT", 2.25)] + [(c, 1) for c in "ZXCVBNM"] + [("<|,", 1), (">|.", 1), ("?|/", 1), ("SHIFT", 1.75), ("^", 1), ("END", 1)]),
    (5, [("CTRL", 1.25), ("OPT", 1.25), ("CMD", 1.25), ("", 6.25), ("ALT", 1), ("FN", 1), ("CTRL", 1), ("<", 1), ("v", 1), (">", 1)]),
]
ACCENT = {"ESC", "ENTER", "SHIFT", "BACK", ""}
KW, KD = 16 * U, 6 * U


def key_pos():
    """label -> (x, y, w, row), with the keyboard centred on x = 0 and the A row at y = 0."""
    res = []
    for row, keys in ROWS:
        x = -KW / 2
        for lab, w in keys:
            res.append((lab, x + w * U / 2, (3 - row) * U, w, row))
            x += w * U
    return res


AX, AY = next((x, y) for l, x, y, w, r in key_pos() if l == "A")


def keyboard(S, near=None, legends=True, plate_glow=1.0, case=True, pcb=False, switches=False, root=None, stab=True):
    """The whole keyboard. near=(x, radius): only keys within that distance of x get made (the rest is off camera)."""
    keys = {}
    for lab, x, y, w, row in key_pos():
        if near and abs(x - near[0]) > near[1] + w * U / 2:
            continue
        c = ("CapCoral", CORAL) if lab in ACCENT else None
        k = Key(lab if legends else "", w, row, x, y, c, root=root)
        keys.setdefault(lab, k)
    z0, z1 = -.16, 0
    cy = U * .5
    pm = M("PlateM", (.06, .045, .055), .42, metal=.7)
    extra = []
    if State.cut:                                                     # row A gets real holes round its switches
        hh = .72
        for a, b in ((cy - KD / 2 - .15, -hh), (hh, cy + KD / 2 + .15)):
            extra.append(slab("PlateS", KW + .3, b - a, z0, z1, pm, .02, .01, (0, (a + b) / 2, 0)))
        xs = sorted(x for l, x, y, w, row in key_pos() if row == 3)
        edges = [-KW / 2 - .15] + [v for x in xs for v in (x - .76, x + .76)] + [KW / 2 + .15]
        for a, b in zip(edges[::2], edges[1::2]):
            extra.append(slab("PlateS", b - a, 2 * hh, z0, z1, pm, .01, .008, ((a + b) / 2, 0, 0)))
        pl = extra.pop()
    else:
        pl = slab("Plate", KW + .3, KD + .3, z0, z1, pm, .25, .02, (0, cy, 0))
    gl = backlight(S, plate_glow)
    obs = [pl, gl] + extra
    if case:
        obs += make_case(cy)
        obs += knob()
    if root:
        for o in obs:
            o.parent = root
    return keys


def backlight(S, k=1.0):
    """Amber light on the plate: a pool around each key's LED (at the far side of every switch)."""
    m = bpy.data.materials.new("Backlight")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    geo, sep = N(nt, "TexCoord"), N(nt, "SeparateXYZ")
    nt.links.new(geo.outputs["Object"], sep.inputs[0])
    wv = lambda s, off: math_(nt, "ADD", math_(nt, "MULTIPLY", math_(nt, "COSINE", math_(nt, "MULTIPLY", math_(nt, "ADD", s, off), 2 * pi / U)), .5), .5)
    v = math_(nt, "MULTIPLY", math_(nt, "ADD", wv(sep.outputs["X"], 0), .45), math_(nt, "ADD", wv(sep.outputs["Y"], -.45), .45))
    e, o = N(nt, "Emission"), N(nt, "OutputMaterial")
    e.inputs["Color"].default_value = (*AMBER, 1)
    g, sock = shared_value("BackPower", k)
    nt.links.new(math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", v, 3.4), use_value(nt, g)), e.inputs["Strength"])
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    finish(m, AMBER, wash=False)
    ob = B.prim("plane", "BackGlow", m, (0, U * .5, .015), size=1)
    ob.scale = (KW, KD, 1)
    ob.data.transform(Matrix.Diagonal((KW, KD, 1, 1)))
    ob.scale = (1, 1, 1)
    B.CACHE["backpower"] = sock
    return ob


def make_case(cy):
    """A frame: bottom tray plus a rim that stands a little above the plate."""
    m = M("CaseM", (.165, .030, .075), .30, metal=.85, bump=(140, .05))
    w, d, t = KW + .34, KD + .34, .95
    o, i = lambda q: rrect(w + 2 * t - 2 * q, d + 2 * t - 2 * q, .95 - q, 10), lambda q: rrect(w + 2 * q, d + 2 * q, .22 + q, 10)
    z = .98
    b = .16
    L = [[(x, y, -1.75) for x, y in o(.25)], [(x, y, -1.62) for x, y in o(.06)], [(x, y, -1.45) for x, y in o(0)]]
    for k in range(7):
        a = pi / 2 * k / 6
        L.append([(x, y, z - b + b * sin(a)) for x, y in o(b * (1 - cos(a)))])
    for k in range(5):
        a = pi / 2 * k / 4
        L.append([(x, y, z - .07 + .07 * cos(a)) for x, y in i(.07 * (1 - sin(a)))])
    L += [[(x, y, -.95) for x, y in i(0)], [(x, y, -1.70) for x, y in i(0)]]
    ob = loft("Case", L + [L[0]], m, close=False)
    fl = slab("CaseFloor", w + .4, d + .4, -1.72, -1.45, M("CaseFloorM", (.05, .02, .035), .5, metal=.5), .2, .02, (0, cy, 0))
    ob.location = (0, cy, 0)
    feet = [slab("Foot", 3.2, .9, -1.95, -1.7, M("Rubber", (.02, .02, .022), .8), .4, .05, (sx * 11, cy + sy * 4.6, 0)) for sx in (-1, 1) for sy in (-1, 1)]
    # a thin light line under the front edge of the rim
    return [ob, fl] + feet


def knob():
    """A ridged brass dial in the corner the function row leaves free."""
    x, y, r, n = KW / 2 - 1.45 * U, 3 * U, 1.10, 90
    m = M("Brass", (.82, .47, .20), .24, metal=1.0)
    L = []
    prof = [(1.0, .10), (1.0, .16), (1.06, .2), (1.06, 1.45), (1.02, 1.54), (.94, 1.58), (.90, 1.55), (.2, 1.53), (.02, 1.53)]
    for k, (q, z) in enumerate(prof):
        ridge = .035 if k in (2, 3) else 0
        L.append([(r * (q - ridge * (j % 2)) * cos(2 * pi * j / n), r * (q - ridge * (j % 2)) * sin(2 * pi * j / n), z) for j in range(n)])
    ob = loft("Knob", L, m, smooth=False)
    ob.location = (x, y, 0)
    mk = slab("KnobMark", .07, .42, 1.50, 1.56, glow("KnobGlow", (1, .62, .3), 3), .03, .01, (x, y + .62, 0))
    return [ob, mk]


# ---------- switch ----------
def coil(name, r, z0, z1, turns, wire, mat, loc=(0, 0, 0)):
    n = int(turns * 60)
    pts = []
    for i in range(n + 1):
        k = i / n
        a = 2 * pi * turns * k
        q = .5 - .5 * cos(pi * min(1, max(0, (k * turns - .6) / (turns - 1.2)))) if False else min(1, max(0, (k * turns - .7) / (turns - 1.4)))
        pts.append((r * cos(a), r * sin(a), z0 + (z1 - z0) * q))
    o = tube(name, pts, wire, mat, 18)
    o.location = loc
    return o


class Switch:
    """Cut-open key switch. press(t): 0 up .. 1 down. Its contacts close at about half travel.

    At rest an arm on the stem holds the springy strip to the right. Going down, the arm slides past the strip's bump
    and the strip springs left onto the fixed contact (patent US4467160A: the stem lets go, it doesn't bridge)."""

    def __init__(self, S, x=0.0, y=0.0, press=None, root=None, spark=True, lite=False, stem=(.92, .30, .42)):
        self.root = B.empty("Sw", (x, y, 0))
        if root:
            self.root.parent = root
        R = self.root
        press = press or (lambda t: 0)
        shell = M("Housing", (.17, .135, .165), .32, spec=.5)
        top = M("HousingTop", (.40, .33, .36), .25, spec=.5)

        def box(nm, x0, x1, y0, y1, z0, z1, m, r=.03, b=.018):
            o = slab(nm, x1 - x0, y1 - y0, z0, z1, m, r, b, ((x0 + x1) / 2, (y0 + y1) / 2, 0))
            o.parent = R
            return o
        # housing: a tray below, a tapered hood above (closed solids, so they can be cut)
        rr = lambda w, d, q, z: [(x, y, z) for x, y in rrect(w, d, q, 6)]
        tray = [rr(1.50, 1.40, .07, -.40), rr(1.50, 1.40, .07, .05), rr(1.35, 1.26, .05, .05), rr(1.35, 1.26, .05, -.40)]
        hood = [rr(1.50, 1.40, .07, .065), rr(1.48, 1.38, .08, .20), rr(1.20, 1.14, .12, .60), rr(1.14, 1.08, .12, .64), rr(.74, .66, .05, .64),
                rr(.74, .66, .05, .56), rr(1.08, 1.02, .08, .54), rr(1.34, 1.25, .05, .18), rr(1.35, 1.26, .05, .065)]
        for nm, L, m in (("Tray", tray, shell), ("Hood", hood, top)):
            o = loft(nm, L + [L[0]], m, smooth=False, close=False)
            o.parent = R
        box("SwFloor", -.75, .75, -.70, .70, -.50, -.395, shell)
        # stem: block, cross on top, centre pole, the arm
        sm = M("Stem", stem, .30, spec=.5, coat=.2)
        self.stem = B.empty("Stem")
        self.stem.parent = R

        def sbox(*a, **k):
            o = box(*a, **k)
            o.parent = self.stem
            return o
        sbox("StBlock", -.33, .33, -.29, .29, .10, .60, sm, r=.05)
        sbox("StCrossX", -.205, .205, -.060, .060, .58, 1.12, sm, r=.015, b=.01)
        sbox("StCrossY", -.065, .065, -.205, .205, .58, 1.12, sm, r=.015, b=.01)
        sbox("StPole", -.085, .085, -.085, .085, .0, .12, sm, r=.08)
        # arm (a wedge): widest at the bottom third, behind the fixed contact
        ay0, ay1 = .075, .23
        pr = [(.30, .30), (.30, -.02), (.44, -.02), (.517, .06), (.517, .13), (.36, .25)]
        vs = [(px, ay0, pz) for px, pz in pr] + [(px, ay1, pz) for px, pz in pr]
        n = len(pr)
        arm = B.mesh("StArm", vs, [tuple(range(n))[::-1] if False else tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], sm, False)
        bm = bmesh.new()
        bm.from_mesh(arm.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(arm.data)
        bm.free()
        B.bevel(arm, .014, 3)
        arm.parent = self.stem
        B.track(self.stem, "location", lambda t: (0, 0, -TRAVEL * press(t)), S)
        # spring
        steel = M("SpringM", (.80, .80, .84), .22, clip=False, metal=1.0)
        sp = coil("Spring", .185, -.39, .10, 6.5, .026, steel)
        sp.parent = R
        k0 = .49
        B.track(sp, "scale", lambda t: (1, 1, (k0 - TRAVEL * press(t) * .92) / k0), S)
        B.track(sp, "location", lambda t: (0, 0, -.39 + .39 * (k0 - TRAVEL * press(t) * .92) / k0), S)
        # contacts
        gold = M("ContactGold", (1.0, .64, .24), .30, clip=False, metal=1.0, noise=(18, (1.0, .52, .16), .6), bump=(90, .05))
        self.close = lambda t: B.smooth(press(t), .18, .52)
        y0, y1 = -.085, .05
        self.fixed = self.strip("Fixed", [(.46, -.62), (.46, -.06), (.455, .0)], y0, y1, .024, gold)
        self.fixed.parent = R
        self.knub(R, (.46 + .030, (y0 + y1) / 2, -.07), gold, 1)
        bump = lambda k: [(.640, -.62), (.640, -.42), (.625 - .038 * k, -.24), (.610 - .075 * k, -.07), (.555 - .085 * k, .07), (.530 - .085 * k, .13), (.567 - .085 * k, .20), (.590 - .10 * k, .31)]
        self.leaf = self.strip("Leaf", bump(0), y0, .22, .020, gold, bump(1))
        self.leaf.parent = R
        kk = self.leaf.data.shape_keys.key_blocks["Shut"]
        ring = lambda t: self.close(t)
        B.track(kk, "value", ring, S)
        nb = self.knub(R, (0, (y0 + y1) / 2, -.07), gold, -1)
        B.track(nb, "location", lambda t: (.610 - .032 - .075 * ring(t), (y0 + y1) / 2, -.07), S)
        self.contact = (x + .508, y - .02, -.07)

    @staticmethod
    def strip(name, prof, y0, y1, th, mat, prof2=None):
        def mk(pr):
            P = rounded([(p[0], 0, p[1]) for p in pr], .085, 16)
            vs = []
            for i, p in enumerate(P):
                t = (P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]).normalized()
                q = Vector((t.z, 0, -t.x)) * th / 2
                vs += [(p.x - q.x, y0, p.z - q.z), (p.x + q.x, y0, p.z + q.z), (p.x + q.x, y1, p.z + q.z), (p.x - q.x, y1, p.z - q.z)]
            return vs, len(P)
        vs, n = mk(prof)
        fs = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(n - 1) for j in range(4)]
        fs += [(3, 2, 1, 0), tuple((n - 1) * 4 + j for j in range(4))]
        ob = B.mesh(name, vs, fs, mat, False)
        B.bevel(ob, .0035, 3, 50)
        if prof2:
            ob.shape_key_add(name="Basis")
            k = ob.shape_key_add(name="Shut")
            k.data.foreach_set("co", [c for v in mk(prof2)[0] for c in v])
        return ob

    @staticmethod
    def knub(R, loc, mat, sgn):
        """Little gold contact point."""
        o = B.prim("uv_sphere", "Knub", mat, loc, radius=1, segments=64, ring_count=40)
        o.scale = (.026, .050, .050)
        o.parent = R
        return o


def simple_switches(root=None, near=None, skip=("A",), stem=(.92, .30, .42), z=0.0):
    """Closed switches for views where keys are lifted: one shared mesh each."""
    body, st = M("HousingS", (.17, .135, .165), .3), M("StemS", stem, .3, coat=.2)
    top = M("HousingTopS", (.40, .33, .36), .25)
    res = []
    protos = []
    for nm, w, d, z0, z1, m in (("sb", 1.40, 1.40, -.50, .06, body), ("st", 1.36, 1.36, .05, .60, top), ("ss", .72, .62, .30, .66, st), ("sx", .41, .12, .6, .98, st), ("sy", .13, .41, .6, .98, st)):
        o = slab(nm, w, d, z0, z1, m, .08 if w > 1 else .03, .04 if w > 1 else .01)
        protos.append(o.data)
        bpy.data.objects.remove(o)
    for lab, x, y, w, row in key_pos():
        if lab in skip or (near and abs(x - near[0]) > near[1]):
            continue
        for me in protos:
            o = B.link(bpy.data.objects.new("s", me))
            o.location = (x, y, z)
            if root:
                o.parent = root
            res.append(o)
    return res


# ---------- finger ----------
def finger(S, tip, lean=52, yaw=8, length=8.5, r=.80):
    """A finger whose soft pad touches the origin of the returned empty. tip(t) -> world position of the pad."""
    root = B.empty("Finger")
    skin = M("Skin", (.50, .215, .125), .48, clip=False, sss=.55, sss_radius=(1, .32, .16), sss_scale=.22, fast_sss=True, noise=(2.2, (.56, .17, .11), .55), bump=(26, .12))
    secs = []
    n = 40
    for i in range(61):                                                # along the finger
        u = i / 60
        s = u * length
        if s < .9:
            q = math.sqrt(max(0.0004, 1 - (1 - s / .9) ** 2))
        else:
            q = 1
        knuckle = .065 * math.exp(-((s - 2.75) / .55) ** 2) + .09 * math.exp(-((s - 5.6) / .8) ** 2)
        rr = r * q * (.90 + .10 * min(1, s / 2.5) + .035 * max(0, s - 3) + knuckle)
        secs.append((s, rr, knuckle))
    vs, fs = [], []
    ang = math.radians(lean)

    def spine(s):
        bend = max(0, s - 2.6) * .10 + max(0, s - 5.4) * .12
        a = ang - bend
        return a
    P, p = [], Vector((0, 0, 0))
    for i, (s, rr, kn) in enumerate(secs):
        a = spine(s)
        if i:
            p = p + Vector((0, -cos(a), sin(a))) * (s - secs[i - 1][0])
        P.append((p.copy(), a))
    for (s, rr, kn), (p, a) in zip(secs, P):
        t = Vector((0, -cos(a), sin(a)))
        up = Vector((0, sin(a), cos(a)))                                # nail side
        for j in range(n):
            b = 2 * pi * j / n
            hz, vt = cos(b), sin(b)
            f = .93 if vt > 0 else 1.0 + .10 * math.exp(-((s - 1.1) / .9) ** 2)
            crease = 0
            if vt > .3:
                crease = -.018 * sum(math.exp(-((s - c) / .05) ** 2) for c in (2.55, 2.75, 2.95))
            vs.append(p + Vector((1, 0, 0)) * hz * rr * 1.0 + up * vt * (rr * f + crease))
    for i in range(len(secs) - 1):
        for j in range(n):
            k = (j + 1) % n
            fs.append((i * n + j, (i + 1) * n + j, (i + 1) * n + k, i * n + k))
    fs.append(tuple(range(n)))
    f = B.mesh("FingerM", vs, fs, skin)
    bm = bmesh.new(); bm.from_mesh(f.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(f.data); bm.free()
    B.subsurf(f, 1)
    # nail: a curved plate on the upper side near the tip
    nm = M("Nail", (.66, .33, .25), .25, clip=False, coat=.5, sss=.3, sss_scale=.1, fast_sss=True)
    nv, nf, a0, b0 = [], [], 14, 14
    for i in range(a0 + 1):
        s = .22 + 1.15 * i / a0
        idx = min(60, max(0, s / length * 60))
        i0 = int(idx); fr = idx - i0
        p = P[i0][0].lerp(P[min(60, i0 + 1)][0], fr); a = P[i0][1]
        rr = secs[i0][1] * (1 - fr) + secs[min(60, i0 + 1)][1] * fr
        up = Vector((0, sin(a), cos(a)))
        edge = math.sqrt(max(.02, 1 - (2 * i / a0 - 1) ** 6))
        for j in range(b0 + 1):
            b = pi / 2 + (j / b0 - .5) * 1.75 * edge
            nv.append(p + Vector((1, 0, 0)) * cos(b) * rr * 1.005 + up * (sin(b) * rr * .93 + .025))
    nf = [(i * (b0 + 1) + j, i * (b0 + 1) + j + 1, (i + 1) * (b0 + 1) + j + 1, (i + 1) * (b0 + 1) + j) for i in range(a0) for j in range(b0)]
    nl = B.mesh("NailM", nv, nf, nm)
    sol = nl.modifiers.new("S", "SOLIDIFY"); sol.thickness = .035; sol.offset = 0
    B.subsurf(nl, 1)
    # lowest point of the pad near the tip goes to the origin
    low = min((v for v in vs[: 14 * n]), key=lambda v: v[2])
    for o in (f, nl):
        o.parent = root
        o.location = (0, -low[1], -low[2])
    root.rotation_euler = (0, 0, math.radians(yaw))
    B.track(root, "location", tip, S)
    return root
