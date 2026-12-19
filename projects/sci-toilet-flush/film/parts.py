"""Models for the toilet film. 1 unit = 1 cm. x right, y away from the viewer (toward the wall), z up; the floor is z = 0.

Colour language, kept all film: white porcelain with a peach cut face; clear blue water; red = the flapper; gold = the chain;
chrome = the handle and its arm; yellow = the float; purple = the fill valve; teal = the refill tube and the overflow pipe;
the bent pipe's walls glow orange only when it is named. The bathroom (mint floor, lemon wall) carries no meaning.
Cuts are done in the materials (shader helpers copied from the keyboard and microwave films): every solid is closed, so where
the cutting plane removes its front, the back faces seen inside it are painted as a flat cut face (see `finish`).
The porcelain is one closed solid made with booleans (outer body minus bowl, bent pipe, rim channel and tank passage).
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
    cut = None          # value node socket of the cutting plane, or None
    axis = "Y"          # the plane is axis = cut; everything with coordinate < cut is removed
    wash = None         # dict of the wave wash, or None
    cut_gain = 4.2      # this film: brighter cut faces (peach porcelain, light blue water)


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
        gone = math_(nt, "LESS_THAN", sep.outputs[State.axis], use_value(nt, State.cut))
        e = N(nt, "Emission")
        c = [min(1, x * .9 + .01) for x in color]                       # the cut face keeps the part's own colour
        e.inputs["Color"].default_value = (*c, 1)
        iy = N(nt, "SeparateXYZ")
        nt.links.new(geo.outputs["Incoming"], iy.inputs[0])
        k = math_(nt, "DIVIDE", math_(nt, "SUBTRACT", use_value(nt, State.cut), sep.outputs[State.axis]), iy.outputs[State.axis])
        sc, ad = N(nt, "VectorMath", operation="SCALE"), N(nt, "VectorMath", operation="ADD")
        nt.links.new(geo.outputs["Incoming"], sc.inputs[0]); nt.links.new(k, sc.inputs["Scale"])
        nt.links.new(geo.outputs["Position"], ad.inputs[0]); nt.links.new(sc.outputs[0], ad.inputs[1])
        fine, wide, pz = N(nt, "TexNoise"), N(nt, "TexNoise"), N(nt, "SeparateXYZ")
        fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 42, 8
        wide.inputs["Scale"].default_value = 2.2
        for q in (fine, wide, pz):
            nt.links.new(ad.outputs[0], q.inputs["Vector"])
        grain = math_(nt, "ADD", math_(nt, "MULTIPLY", fine.outputs[0], .05), math_(nt, "ADD", math_(nt, "MULTIPLY", wide.outputs[0], .10), .62))      # this film: smooth (grain read as sand and clay)
        lamp = math_(nt, "EXPONENT", math_(nt, "MULTIPLY", math_(nt, "ABSOLUTE", math_(nt, "ADD", pz.outputs["Z"], -.10)), -.02))     # nearly even over the cut face
        nt.links.new(math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", grain, math_(nt, "ADD", math_(nt, "MULTIPLY", lamp, .30), .30)), State.cut_gain), e.inputs["Strength"])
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


def M(name, color, rough=.45, clip=True, wash=True, cut_color=None, **kw):
    key = "M:" + name
    if key not in B.CACHE:
        B.CACHE[key] = finish(B.mat(name, color, rough, **kw), cut_color or color, clip, wash)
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


def pulse_mat(name, color=(1, .08, .55), strength=14, tail=.35, base=0.0, rest=(.75, .40, .16), rough=.3):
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

# ---------- more shapes ----------
def box(name, x0, x1, y0, y1, z0, z1, mat, r=.25, b=.15, seg=3):
    return slab(name, x1 - x0, y1 - y0, z0, z1, mat, r, b, ((x0 + x1) / 2, (y0 + y1) / 2, 0), seg)


def lathe(name, prof, mat, n=72, smooth=True, loc=(0, 0, 0)):
    """Revolve (r, z) points about z. A point with r = 0 becomes a pole. The profile runs so that it closes a solid."""
    vs, fs, rings = [], [], []
    for r, z in prof:
        if r < 1e-6:
            rings.append([len(vs)])
            vs.append((0, 0, z))
        else:
            rings.append(list(range(len(vs), len(vs) + n)))
            vs += [(r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), z) for j in range(n)]
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        for j in range(n):
            k = (j + 1) % n
            if len(a) == 1:
                fs.append((a[0], b[k], b[j]))
            elif len(b) == 1:
                fs.append((a[j], a[k], b[0]))
            else:
                fs.append((a[j], a[k], b[k], b[j]))
    ob = B.mesh(name, vs, fs, mat, smooth)
    ob.location = loc
    return ob


def ring_plate(name, ow, oh, ocx, ocz, iw, ih, icx, icz, y0, y1, mat, ro=1.2, ri=.8, n=8):
    """A flat plate in the xz plane with a rounded-rectangle hole, from y0 to y1 (a door with its window opening)."""
    O = [(x + ocx, z + ocz) for x, z in rrect(ow, oh, ro, n)]
    I = [(x + icx, z + icz) for x, z in rrect(iw, ih, ri, n)]
    m = len(O)
    vs = [(x, y0, z) for x, z in O] + [(x, y0, z) for x, z in I] + [(x, y1, z) for x, z in O] + [(x, y1, z) for x, z in I]
    fs = []
    for j in range(m):
        k = (j + 1) % m
        fs.append((j, k, m + k, m + j))                          # front face ring (y0), normal -y
        fs.append((2 * m + j, 2 * m + k, 3 * m + k, 3 * m + j)[::-1])  # back face ring (y1)
        fs.append((j, k, 2 * m + k, 2 * m + j)[::-1])            # outer side
        fs.append((m + j, m + k, 3 * m + k, 3 * m + j))          # window side
    ob = B.mesh(name, vs, fs, mat, False)
    bv = B.bevel(ob, .25, 3, 40)
    bv.harden_normals = False
    ob.modifiers.new("WN", "WEIGHTED_NORMAL")
    return ob


def quad_xz(name, x0, x1, z0, z1, y, mat, nx=1, nz=1):
    """Flat sheet facing -y, vertices in real units about its centre (object space = cm, for patterns)."""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    vs = [(x0 - cx + (x1 - x0) * i / nx, 0, z0 - cz + (z1 - z0) * j / nz) for j in range(nz + 1) for i in range(nx + 1)]
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]
    ob = B.mesh(name, vs, fs, mat, False)
    ob.location = (cx, y, cz)
    return ob


def disc(name, r, z0, z1, mat, loc=(0, 0, 0), n=72, b=.1):
    return lathe(name, [(0, z0), (r - b, z0), (r, z0 + b), (r, z1 - b), (r - b, z1), (0, z1)], mat, n, loc=loc)


def torus(name, R, r, mat, loc=(0, 0, 0), rot=(0, 0, 0), major=64, minor=16):
    ob = B.prim("torus", name, mat, loc, major_radius=R, minor_radius=r, major_segments=major, minor_segments=minor)
    ob.rotation_euler = rot
    return ob


# ---------- materials ----------
def body_mat():
    return M("BodyM", MINT, .32, coat=.5, noise=(30, (.05, .56, .43), .25))


def liner_mat():
    return M("LinerM", (.86, .87, .89), .30, metal=.55, bump=(60, .08))


def steel_mat():
    return M("SteelM", SILVER, .22, metal=1.0, bump=(90, .05))


def mesh_mat(pitch=.24, hole=.095, name="MeshM", tint=1.0):
    """Perforated metal sheet: round holes on staggered rows (holes see-through). Object space x, z."""
    key = f"M:{name}"
    if key in B.CACHE:
        return B.CACHE[key]
    m = B.mat(name, (.55 * tint, .56 * tint, .58 * tint), .30, metal=1.0)
    nt = m.node_tree
    b = B.bsdf(m)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tc, sp = N(nt, "TexCoord"), N(nt, "SeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    zs = math_(nt, "DIVIDE", sp.outputs["Z"], pitch * .866)
    row = math_(nt, "FLOOR", zs)
    off = math_(nt, "MULTIPLY", math_(nt, "FLOORED_MODULO", row, 2), .5)
    xs = math_(nt, "ADD", math_(nt, "DIVIDE", sp.outputs["X"], pitch), off)
    fx = math_(nt, "SUBTRACT", math_(nt, "FRACT", xs), .5)
    fz = math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", math_(nt, "FRACT", zs), .5), .866)
    d = math_(nt, "SQRT", math_(nt, "ADD", math_(nt, "MULTIPLY", fx, fx), math_(nt, "MULTIPLY", fz, fz)))
    holef = math_(nt, "LESS_THAN", d, hole / pitch)
    mix, tr = N(nt, "MixShader"), N(nt, "BsdfTransparent")
    nt.links.new(holef, mix.inputs[0])
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    B.CACHE[key] = finish(m, (.55, .56, .58), True, False)
    return B.CACHE[key]


def glass_mat(name="GlassM", tint=(.80, .92, .95), alpha=.18):
    """Thin pane: a clear coat of reflection over see-through (no refraction, so no black edges)."""
    key = "M:" + name
    if key not in B.CACHE:
        m = B.mat(name, tint, .04, alpha=alpha, spec=.9)
        B.CACHE[key] = finish(m, tint, True, False)
    return B.CACHE[key]


def lights(target, r, key=1.0, fill=1.0, rim=1.0, warm=(1.0, .84, .66)):
    k, f, m = B.three_point(target, r, 1.0, warm)
    k.data.energy *= key
    f.data.energy *= fill
    m.data.energy *= rim
    for o in (k, f, m):
        o.visible_glossy = o is not f
    return k, f, m


def cam(S, fn, lens=40, fstop=None, focus=None):
    c = B.camera(fn, S, lens, fstop, focus)
    c.data.clip_start = .05
    return c


def orbit(target, dist, yaw, pitch):
    """Camera position looking at target: yaw 0 = from the front (-y), positive turns to the right; pitch up in degrees."""
    a, e = math.radians(yaw), math.radians(pitch)
    t = Vector(target)
    return tuple(t + Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e))) * dist)




# ====================================================================================================================
# The toilet film's own parts
# ====================================================================================================================
PORCELAIN = (.94, .945, .95)
PEACH_CUT = (1.0, .36, .32)          # the porcelain's cut face
WATER = (.03, .45, 1.0)
WATER_CUT = (.10, .52, 1.0)
RED = (.85, .01, .03)
ARM_DEG = 22                         # the handle arm's lift; more and its tip leaves the tank (s05 used 40 before this was set)
GOLD = (1.0, .62, .08)
CHROME = (.86, .88, .92)
YELLOW = (1.0, .80, .02)
PURPLE = (.42, .12, .95)
TEAL = (.0, .72, .62)
ORANGE = (1.0, .36, .04)
MINT = (.22, .80, .60)
LEMON = (1.0, .78, .22)
CORAL = (1.0, .48, .42)

W_LEVEL = 26.0                       # bowl water at rest: the height of the bent pipe's hump (the weir)
TANK_FULL = 70.0                     # tank water at rest
TANK_LOW = 47.2                      # tank water when the flapper drops shut
RIM_Z = 40.8
FLOOR = 0.0
TRAP_R = 2.6                         # bent pipe: about 5 cm across
TRAP_PATH = [(-7, 13), (-3, 12.4), (0.8, 13.2), (3.6, 15.8), (5.6, 20), (7.2, 24.6), (9, 27.6), (11, 28.6), (13, 27.8),
             (14.6, 25), (15.4, 19), (15.5, 9), (15.5, -3)]          # (y, z) of its centre line, x = 0
VALVE = (0.0, 27.0)                  # the flush valve's hole in the tank floor (x, y)
FILL = (-14.5, 27.5)                 # the fill valve (x, y)
OVER = (0.0, 33.0)                   # the overflow pipe (x, y)
HANDLE = (-16.5, 17.5, 72.0)         # the handle's pivot on the tank's front face
TANK = (-23, 23, 17.5, 37.5, 41.0, 79.0)
TANK_IN = (-21.6, 21.6, 18.9, 36.1, 42.4, 80.5)


def lerpv(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def interp_rows(rows, z):
    """rows: [(z, c, ax, ay)] by rising z; the loop's centre and half-sizes at height z."""
    if z <= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if z <= b[0]:
            k = (z - a[0]) / (b[0] - a[0])
            k = k * k * (3 - 2 * k)
            return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return rows[-1][1:]


def sloop(c, ax, ay, z, n=72, p=2.25, x0=0.0):
    """Superellipse loop, counter-clockwise from +x."""
    out = []
    for j in range(n):
        a = 2 * pi * j / n
        ca, sa = cos(a), sin(a)
        out.append((x0 + ax * math.copysign(abs(ca) ** (2 / p), ca), c + ay * math.copysign(abs(sa) ** (2 / p), sa), z))
    return out


def loft_rows(name, rows, mat, zs, n=72, p=2.25, inset=0.0):
    L = []
    for z in zs:
        c, ax, ay = interp_rows(rows, z)
        L.append(sloop(c, max(.05, ax - inset), max(.05, ay - inset), z, n, p))
    return loft(name, L, mat)


# outer bowl skin (z, centre y, half width, half length) and the bowl's hollow
BOWL_OUT = [(0, -8, 13, 15), (12, -9, 13.6, 17), (22, -10.5, 15, 19.5), (31, -12, 16.6, 22), (37.5, -13, 17.8, 23.4),
            (39.8, -13, 18.0, 23.6), (RIM_Z, -13, 17.5, 23.1)]
BOWL_IN = [(10.6, -7.5, .6, .6), (11.4, -7.5, 2.8, 2.9), (13, -7.5, 4.3, 4.6), (16, -7.7, 5.6, 6.2), (20, -8.4, 7.6, 8.8),
           (26, -9.8, 10.1, 12.6), (32, -11.4, 12.2, 16.0), (38, -12.7, 13.5, 18.3), (40.2, -13, 14.0, 19.0), (43, -13, 14.2, 19.2)]


def cavity_at(z):
    return interp_rows(BOWL_IN, z)


def trap_pts(step=.5):
    P = rounded([(0, y, z) for y, z in TRAP_PATH], 2.5, 8)
    return dense(P, step)


def solidify_sharp(ob, angle=38):
    """Smooth shading with sharp edges past `angle` degrees (booleans leave hard rims)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0) < math.radians(angle)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(ob.data)
    bm.free()


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)
    return ob


def boolean(ob, cutter, op="DIFFERENCE", solver="EXACT"):
    m = ob.modifiers.new("Bool" + cutter.name, "BOOLEAN")
    m.object, m.operation, m.solver = cutter, op, solver
    cutter.hide_render = cutter.hide_viewport = True
    return m


def porcelain_mat():
    return M("PorcM", PORCELAIN, .12, coat=.8, spec=.6, cut_color=PEACH_CUT)


def toilet_body(jet=False):
    """The one-piece porcelain: skirted bowl, deck for the tank, bowl hollow, bent pipe, rim channel with holes, tank passage."""
    pm = porcelain_mat()
    tmp = []
    body = loft_rows("Body", BOWL_OUT, pm, [0, .9, 2, 6, 12, 18, 22, 26, 31, 35, 37.5, 39.0, 39.8, 40.4, RIM_Z], 96)
    back = box("Deck", -12.6, 12.6, -8, 37.0, 0, RIM_Z, pm, 4.5, 1.2)
    tmp.append(back)
    boolean(body, back, "UNION")
    foot = loft("Foot", [sloop(4.5, 13.4, 31.5, 0, 96, 3.2), sloop(4.5, 13.2, 31.3, .5, 96, 3.2), sloop(4.5, 12.6, 30.8, 1.2, 96, 3.2),
                         sloop(4.5, 12.3, 30.5, 2.0, 96, 3.2)], pm)
    tmp.append(foot)
    boolean(body, foot, "UNION")
    cav = loft_rows("Cavity", BOWL_IN, pm, [10.6, 11.0, 11.4, 12, 13, 14.5, 16, 18, 20, 23, 26, 29, 32, 35, 38, 39.4, 40.2, 41.5, 43], 96)
    tmp.append(cav)
    boolean(body, cav)
    trap = tube("TrapCut", [Vector((0, -9.5, 12.6))] + trap_pts(.6)[1:], TRAP_R, pm, 24)
    tmp.append(trap)
    boolean(body, trap)
    # rim channel and its holes
    rim = []
    c, ax, ay = -13.0, 15.9, 21.1
    for j in range(73):
        a = 2 * pi * j / 72
        rim.append(Vector((ax * cos(a), c + ay * sin(a), 38.0)))
    rc = tube("RimCut", rim, 1.25, pm, 14)
    tmp.append(rc)
    boolean(body, rc)
    holes = []
    for j in range(28):
        a = 2 * pi * (j + .5) / 28
        cc, cax, cay = cavity_at(36.6)
        p0 = Vector((ax * cos(a), c + ay * sin(a), 38.0))
        p1 = Vector(((cax - .8) * cos(a), cc + (cay - .8) * sin(a), 36.2))
        holes.append(tube(f"Hole{j}", [p0, p1], .42, pm, 8))
    hj = join(holes, "Holes")
    tmp.append(hj)
    boolean(body, hj)
    pas = tube("PassCut", rounded([(0, VALVE[1], 44), (0, VALVE[1], 37.2), (0, 17, 36.6), (0, 6.5, 37.6)], 3, 8), 2.3, pm, 18)
    tmp.append(pas)
    boolean(body, pas)
    if jet:
        jt = tube("JetCut", rounded([(0, -33.5, 38), (0, -30, 33), (0, -22, 18), (0, -16, 12.6), (0, -10.5, 12.6)], 3, 8), 1.1, pm, 12)
        tmp.append(jt)
        boolean(body, jt)
    apply_mods(body)
    solidify_sharp(body)
    for o in tmp:
        bpy.data.objects.remove(o)
    return body


def join(obs, name):
    bm = bmesh.new()
    for o in obs:
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = B.link(bpy.data.objects.new(name, me))
    if obs[0].data.materials:
        me.materials.append(obs[0].data.materials[0])
    for o in obs:
        bpy.data.objects.remove(o)
    return ob


def tank_body():
    pm = porcelain_mat()
    x0, x1, y0, y1, z0, z1 = TANK
    t = box("Tank", x0, x1, y0, y1, z0, z1, pm, 3.2, 1.0)
    a0, a1, b0, b1, c0, c1 = TANK_IN
    inner = box("TankIn", a0, a1, b0, b1, c0, c1, pm, 2.0, .5)
    boolean(t, inner)
    hole = B.prim("cylinder", "TankHole", pm, (VALVE[0], VALVE[1], 41.7), radius=3.3, depth=3, vertices=48)
    boolean(t, hole)
    fh = B.prim("cylinder", "FillHole", pm, (FILL[0], FILL[1], 41.7), radius=1.4, depth=3, vertices=24)
    boolean(t, fh)
    apply_mods(t)
    solidify_sharp(t)
    for o in (inner, hole, fh):
        bpy.data.objects.remove(o)
    lid = box("Lid", x0 - .6, x1 + .6, y0 - .6, y1 + .6, z1, z1 + 3.0, pm, 3.6, 1.2)
    return t, lid


def seat():
    """Seat ring on the rim and the lid standing up against the tank (both white plastic)."""
    sm = M("SeatM", (.97, .97, .975), .25, coat=.5)
    L = []
    for z, k in ((RIM_Z + .3, 0), (RIM_Z + .9, .6), (RIM_Z + 2.4, .8), (RIM_Z + 2.9, .2)):
        o = sloop(-14, 18.2 - k * .3, 23.6 - k * .3, z, 96, 2.3)
        L.append(o)
    outer = loft("SeatO", L, sm)
    hole = loft("SeatH", [sloop(-14.5, 12.2, 16.6, RIM_Z - 1, 96, 2.3), sloop(-14.5, 12.2, 16.6, RIM_Z + 4, 96, 2.3)], sm)
    boolean(outer, hole)
    apply_mods(outer)
    solidify_sharp(outer, 50)
    bpy.data.objects.remove(hole)
    lid = loft("SeatLid", [sloop(0, 17.8, 23.0, 0, 96, 2.3), sloop(0, 17.4, 22.6, 1.6, 96, 2.3)], sm)
    lid.rotation_euler = (math.radians(-78), 0, 0)
    lid.location = (0, 13.8, RIM_Z + 24.5)
    for sx in (-1, 1):
        pass                                    # no hinge blocks: cut in section shots they read as grey placeholders
    return outer, lid


def water_mat(name="WaterM", alpha=.5, swirl=None):
    """Clear blue water: a little see-through, glossy, no refraction (no black edges). Cut face: lighter blue."""
    key = "M:" + name
    if key in B.CACHE:
        return B.CACHE[key]
    m = B.mat(name, WATER, .04, alpha=alpha, spec=.8, coat=.6, emit=(.10, .45, 1.0), emit_strength=.12)
    B.CACHE[key] = finish(m, WATER_CUT, True, False)
    return B.CACHE[key]


def bathroom(wall_y=40.0, w=260):
    """Mint floor tiles, lemon wall with white tiles to waist height, a coral bath mat. Quiet: carries no meaning."""
    B.world((1.0, .90, .74), .32, (.85, .95, 1.0))
    fm = tiles_mat("FloorM", MINT, (.93, .97, .95), 15, .35)
    f = quad_xy("Floor", -w / 2, w / 2, -w / 2, wall_y + 2, -0.01, fm)
    wm = M("WallM", LEMON, .7, clip=False, noise=(2, (1.0, .70, .18), .4))
    wall = box("Wall", -w / 2, w / 2, wall_y, wall_y + 4, -1, 260, wm, .2, .1)
    tm = tiles_mat("WallTileM", (.98, .97, .93), (.80, .82, .80), 12, .3, axis="xz")
    t = quad_xz("WallTiles", -w / 2, w / 2, 0, 96, wall_y - .05, tm, 1, 1)
    side = box("SideWall", 118, 122, -w / 2, wall_y + 4, -1, 260, wm, .2, .1)
    st = quad_yz("SideTiles", -w / 2, wall_y, 0, 96, 117.95, tiles_mat("SideTileM", (.98, .97, .93), (.80, .82, .80), 12, .3, axis="yz"))
    box("SideTrim", 116.6, 118, -w / 2, wall_y, 95.5, 98.5, M("TrimM", CORAL, .4, clip=False, coat=.4), .5, .4)
    trim = box("Trim", -w / 2, w / 2, wall_y - 1.4, wall_y, 95.5, 98.5, M("TrimM", CORAL, .4, clip=False, coat=.4), .5, .4)
    mat_ = box("BathMat", -26, 26, -82, -42, 0, .9, M("MatM", (.98, .55, .52), .95, clip=False, noise=(4, (1.0, .70, .62), .6), bump=(40, .3)), 6, .5)
    # supply line from the wall valve to the fill valve's tail
    chrome = chrome_mat()
    B.prim("cylinder", "WallValve", chrome, (FILL[0], wall_y - 2.2, 16), radius=1.6, depth=4.6, vertices=32).rotation_euler = (pi / 2, 0, 0)
    B.prim("cylinder", "ValveKnob", M("KnobM", (.96, .96, .97), .3, clip=False), (FILL[0], wall_y - 5.5, 18.5), radius=2.4, depth=1.4, vertices=32).rotation_euler = (pi / 2, 0, 0)
    tube("Supply", rounded([(FILL[0], wall_y - 4.5, 16), (FILL[0], 34, 16), (FILL[0], FILL[1], 24), (FILL[0], FILL[1], 40.6)], 5, 8), .65,
         M("HoseM", (.80, .82, .86), .35, clip=False, metal=1.0, bump=(9, .4)), 12)
    return f


def quad_yz(name, y0, y1, z0, z1, x, mat):
    cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
    ob = B.mesh(name, [(0, y0 - cy, z0 - cz), (0, y0 - cy, z1 - cz), (0, y1 - cy, z1 - cz), (0, y1 - cy, z0 - cz)], [(0, 1, 2, 3)], mat, False)
    ob.location = (x, cy, cz)
    return ob


def quad_xy(name, x0, x1, y0, y1, z, mat):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ob = B.mesh(name, [(x0 - cx, y0 - cy, 0), (x1 - cx, y0 - cy, 0), (x1 - cx, y1 - cy, 0), (x0 - cx, y1 - cy, 0)], [(0, 1, 2, 3)], mat, False)
    ob.location = (cx, cy, z)
    return ob


def tiles_mat(name, color, grout, size, rough, axis="xy"):
    key = "M:" + name
    if key in B.CACHE:
        return B.CACHE[key]
    m = B.mat(name, color, rough, coat=.3)
    nt = m.node_tree
    b = B.bsdf(m)
    tc, br = N(nt, "TexCoord"), N(nt, "TexBrick")
    mp = N(nt, "Mapping")
    if axis == "xz":
        mp.inputs["Rotation"].default_value = (pi / 2, 0, 0)
    if axis == "yz":
        mp.inputs["Rotation"].default_value = (pi / 2, 0, pi / 2)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], br.inputs["Vector"])
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = .35
    br.inputs["Brick Width"].default_value = size
    br.inputs["Row Height"].default_value = size
    br.inputs["Color1"].default_value = (*color, 1)
    br.inputs["Color2"].default_value = (*[min(1, x * 1.04) for x in color], 1)
    br.inputs["Mortar"].default_value = (*grout, 1)
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bp = N(nt, "Bump")
    bp.inputs["Strength"].default_value = .5
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    B.CACHE[key] = finish(m, color, False, False)
    return B.CACHE[key]


def chrome_mat(clip=False):
    return M("ChromeM", CHROME, .08, clip=clip, metal=1.0)


# ---------- inside the tank ----------
class TankParts:
    """Flush valve with its overflow pipe, red flapper, gold chain, chrome handle and arm, purple fill valve, yellow float, teal refill tube.
    Drive them with set(t-functions): handle(t) in 0..1 (pressed), flap(t) angle in degrees, float_z(t), fill_on(t)."""

    def __init__(self, S, handle=lambda t: 0.0, flap=lambda t: 0.0, level=lambda t: TANK_FULL, clip_parts=False):
        self.S = S
        cp = clip_parts
        x, y = VALVE
        # flush valve: seat ring and its flange, overflow pipe
        sm = M("ValveM", (.20, .78, .70), .35, clip=cp)
        ring = lathe("Seat", [(3.05, 40.8), (3.4, 40.8), (3.4, 43.0), (5.6, 43.1), (5.9, 43.7), (5.0, 44.8), (3.4, 44.8), (3.05, 44.6)], sm, 64, loc=(x, y, 0))
        tm = M("TealM", TEAL, .3, coat=.3, clip=cp)
        self.over = lathe("Overflow", [(1.05, 43.2), (1.35, 43.2), (1.35, 70.6), (1.55, 71.0), (1.55, 71.6), (1.05, 71.6)], tm, 40, loc=(OVER[0], OVER[1], 0))
        tube("OverNeck", rounded([(0, OVER[1], 44.0), (0, OVER[1], 43.8), (0, y + 3.0, 43.8)], .8, 6), .9, tm, 14)
        for sx in (-1, 1):
            box(f"Ear{sx}", sx * 2.6 - .5, sx * 2.6 + .5, 30.0, 32.3, 44.0, 46.6, tm, .3, .15)
        # flapper: red rubber cap with a dome under it, hinged at the ears
        rm = M("FlapM", RED, .45, coat=.2, clip=cp, emit=RED, emit_strength=1.1)      # a little glow keeps it red under the tank water
        self.flap_root = B.empty("FlapHinge", (0, 31.0, 45.6))
        cap = lathe("FlapCap", [(0, -.55), (3.75, -.55), (4.0, -.2), (3.85, .45), (3.1, .8), (0, .9)], rm, 64)        # back edge stays in front of the overflow pipe
        dome = lathe("FlapDome", [(0, -2.6), (1.8, -2.4), (2.85, -1.6), (3.1, -.5), (3.0, -.3), (0, -.3)], rm, 48)
        tab = box("FlapTab", -.8, .8, -5.8, -3.8, 0, .5, rm, .3, .15)
        arm = join([box(f"FlapArm{sx}", sx * 2.0 - .45, sx * 2.0 + .45, -3.2, 1.0, -.1, .7, rm, .3, .15) for sx in (-1, 1)], "FlapArm")     # two arms, either side of the pipe
        for o in (cap, dome):
            o.location = (0, y - 31.0, 0)
            o.parent = self.flap_root
        tab.parent = arm.parent = self.flap_root
        B.track(self.flap_root, "rotation_euler", lambda t: (-math.radians(flap(t)), 0, 0), S)      # negative about x: the front lifts
        # handle and arm: they turn about the handle's axis (along y)
        cm = chrome_mat(clip=cp)
        hx, hy, hz = HANDLE
        self.h_root = B.empty("HandleAxis", (hx, hy, hz))
        esc = B.prim("cylinder", "Escutcheon", cm, (hx, hy - .35, hz), radius=2.1, depth=.7, vertices=40)
        esc.rotation_euler = (pi / 2, 0, 0)
        lv = []
        for i in range(17):
            k = i / 16
            lv.append(Vector((-k * 7.2, -1.9 - .3 * sin(k * pi), -k * 1.6)))
        lever = tube("Lever", [Vector((0, -.4, 0))] + lv, [.62 - .12 * abs(sin(i / 17 * pi)) for i in range(18)], cm, 16)
        knob = B.prim("uv_sphere", "LeverEnd", cm, (-7.2, -1.9, -1.6), radius=.78, segments=24, ring_count=12)
        arm_pts = rounded([(0, 0, 0), (0, 2.6, 0), (6, 3.1, -.2), (hx * -1 - .6, 3.6, -.4), (-hx, 4.8, -.4)], 1.5, 6)
        rod = tube("Arm", arm_pts, .42, cm, 12)
        for o in (esc, lever, knob, rod):
            o.parent = self.h_root
            o.location = Vector(o.location) - Vector((hx, hy, hz)) if o in (esc, knob) else o.location
        esc.parent = None
        esc.location = (hx, hy - .35, hz)
        self.handle = handle
        B.track(self.h_root, "rotation_euler", lambda t: (0, -math.radians(ARM_DEG) * handle(t), 0), S)
        # chain: arm tip to flapper tab
        self.chain(S, handle, flap)
        # fill valve with float cup
        pm = M("FillM", PURPLE, .35, coat=.3, clip=cp)
        fx, fy = FILL
        lathe("FillBase", [(0, 40.6), (2.4, 40.6), (2.6, 41.3), (2.6, 46.0), (1.6, 46.6), (0, 46.6)], pm, 48, loc=(fx, fy, 0))
        lathe("FillShaft", [(0, 46), (1.25, 46), (1.25, 72.6), (0, 72.6)], pm, 32, loc=(fx, fy, 0))
        self.cap = lathe("FillCap", [(0, 72.4), (2.9, 72.4), (3.1, 73.0), (3.1, 76.2), (2.6, 76.9), (0, 76.9)], pm, 48, loc=(fx, fy, 0))
        nub = tube("RefillNub", [(fx + 2.8, fy, 75.4), (fx + 4.0, fy, 75.4)], .55, pm, 12)
        ym = M("FloatM", YELLOW, .3, coat=.4, clip=cp)
        self.fl = B.empty("Float", (fx, fy, 0))
        cup = lathe("FloatCup", [(1.45, -3.0), (3.4, -3.0), (3.7, -2.6), (3.7, 2.6), (3.4, 3.0), (1.45, 3.0)], ym, 48)
        cup.parent = self.fl
        rodm = M("RodM", (.75, .77, .8), .25, metal=1.0, clip=cp)
        frod = tube("FloatRod", [(3.0, 0, 2.0), (3.0, 0, 10.5)], .22, rodm, 8)
        frod.parent = self.fl
        clipb = box("RodClip", 2.3, 3.7, -.7, .7, 1.4, 3.0, ym, .2, .1)
        clipb.parent = self.fl
        self.float_z = lambda t: min(level(t) - 1.2, 66.0)
        B.track(self.fl, "location", lambda t: (fx, fy, self.float_z(t)), S)
        # the cap's lever: tilts down when the float drops (valve open)
        self.lev = B.empty("CapLever", (fx + 3.0, fy, 76.4))
        lb = box("CapLeverBar", -4.4, .6, -.5, .5, -.4, .4, pm, .3, .15)
        lb.parent = self.lev
        B.track(self.lev, "rotation_euler", lambda t: (0, -math.radians(14) * B.clamp((66.0 - self.float_z(t)) / 6.0), 0), S)
        # refill tube: from the cap's nub over to the overflow pipe, clipped on
        tm2 = M("RefillM", (.05, .62, .55), .4, clip=cp)
        rt = rounded([(fx + 4.0, fy, 75.4), (fx + 6.5, fy + .4, 76.3), (-3.6, OVER[1] - .2, 76.0), (-.2, OVER[1], 76.0), (0, OVER[1], 74.8)], 1.8, 8)
        self.refill = tube("Refill", rt, .45, tm2, 12)
        self.refill_pts = rt
        box("RefillClip", -.5, .5, OVER[1] - 1.9, OVER[1] - 1.45, 70.4, 72.4, tm2, .2, .1)

    def chain(self, S, handle, flap, n=34):
        gm = M("ChainM", GOLD, .25, metal=1.0, coat=.2, clip=False)
        hx, hy, hz = HANDLE
        tip0 = Vector((0.0, hy + 4.8, hz - .4))
        links = []
        for i in range(n):
            o = torus(f"Link{i}", .34, .085, gm, major=16, minor=6)
            o.rotation_mode = "QUATERNION"
            links.append(o)
        L = 26.6                                               # chain length, a little slack

        def ends(t):
            a = -math.radians(ARM_DEG) * handle(t)
            r = Vector((tip0.x - hx, 0, tip0.z - hz))
            rot = Matrix.Rotation(a, 3, "Y")
            top = Vector((hx, tip0.y, hz)) + rot @ r
            ang = -math.radians(flap(t))
            v = Vector((0, -4.8, .25))
            v = Matrix.Rotation(ang, 3, "X") @ v
            bot = Vector((0, 31.0, 45.6)) + v
            return top, bot

        def pos(t, i):
            top, bot = ends(t)
            k = i / (n - 1)
            d = (top - bot).length
            sag = max(0.0, (L - d)) * .55
            p = bot.lerp(top, k)
            p.y -= sag * 4 * k * (1 - k) * .9            # slack bows forward, away from the overflow pipe
            p.x += sag * 4 * k * (1 - k) * .25
            return p

        for i, o in enumerate(links):
            B.track(o, "location", lambda t, i=i: tuple(pos(t, i)), S)

            def rq(t, i=i):
                a, b = pos(t, max(0, i - 1)), pos(t, min(n - 1, i + 1))
                q = (b - a).to_track_quat("Z", "Y")
                if i % 2:
                    q = q @ Matrix.Rotation(pi / 2, 4, "Z").to_quaternion()
                q = q @ Matrix.Rotation(pi / 2, 4, "X").to_quaternion()
                return q
            B.track(o, "rotation_quaternion", rq, S)
        self.links = links


def tank_water(S, level, mat=None, y0=None):
    """Water in the tank: a box from the tank floor to level(t). y0: start it there (front cut away), not clipped."""
    a0, a1, b0, b1, c0, c1 = TANK_IN
    if y0 is not None:
        m = mat or M("TankWaterNC", WATER, .04, clip=False, alpha=.30, spec=.3, coat=0.0, emit=(.05, .40, 1.0), emit_strength=.22)
        b0 = y0
    else:
        m = mat or water_mat("TankWaterM", .42)
    ob = box("TankWater", a0 + .08, a1 - .08, b0 + .08, b1 - .08, 0, 1, m, 1.9, .02, 1)
    ob.location.z = c0 + .02
    B.track(ob, "scale", lambda t: (1, 1, max(.01, level(t) - c0 - .02)), S)
    return ob


def bowl_water(S, level, mat=None):
    """Water in the bowl: the bowl's hollow (a little inside it) cut off at level(t), live boolean every frame."""
    m = mat or water_mat()
    w = loft_rows("BowlWater", BOWL_IN, m, [10.65, 11.0, 11.4, 12, 13, 14.5, 16, 18, 20, 23, 26, 29, 32, 35, 38, 40.0], 96, inset=.12)
    cutter = B.prim("cube", "LevelBox", m, (0, -10, 0))
    cutter.scale = (40, 40, 30)
    B.track(cutter, "location", lambda t: (0, -10, level(t) - 30.0), S)
    boolean(w, cutter, "INTERSECT", "EXACT")
    return w


def label(name, s, loc, size=2.2, color=(1, 1, 1), face=(pi / 2, 0, 0)):
    return text(name, s, glow(name + "M", color, 2.0, clip=False), size, loc, face, .15)


def shot(name, samples=24):
    """Register a shot: Cycles, per-scene switches cleared, more transparent bounces (cut-away layers, water)."""
    def deco(fn):
        def run(S):
            State.cut, State.axis, State.wash = None, "X", None
            S.after_engine = [lambda s, e: setattr(s.cycles, "transparent_max_bounces", 160),
                              lambda s, e: setattr(s.view_settings, "exposure", -.35),
                              lambda s, e: setattr(s.view_settings, "look", "AgX - Punchy")]
            fn(S)
        B.SHOTS[name] = (run, "cycles", samples)
        return fn
    return deco


# ====================================================================================================================
# The flush, as functions of event seconds e (0 = the handle starts down). Real order and roughly real timing for the
# flush itself (about five seconds); the refill is real order, shown sped up in the film.
# ====================================================================================================================
SUMP = 13.4                                # bowl water when the pull ends (air reaches the pipe's mouth)


def ss(e, a, b):
    return B.smooth(e, a, b)


class Flush:
    E_HANDLE = (0.0, .28, 1.1, 1.5)        # press down, hold, let go
    E_FLAP_UP = (.05, .30, .75)            # chain lift to 28 degrees, then floats to 72
    E_DRAIN = (.40, 3.0)                   # tank empties
    E_SHUT = (3.0, 3.35)                   # flap drops shut
    E_RISE = (.7, 1.5)                     # bowl rises to the crest
    E_CREST = (1.25, 1.85)                 # water runs over the hump and down the far side
    E_PULL = (1.85, 4.45)                  # the pull empties the bowl
    E_AIR = (4.35, 5.6)                    # air in, gurgle, the down leg empties
    E_REFILL = (3.4, 33.0)                 # tank refill (real: about half a minute)
    E_BOWL_REFILL = (5.6, 22.0)            # bowl back up to the hump through the refill tube

    def handle(self, e):
        a, b, c, d = self.E_HANDLE
        return B.out(e, a, b, 2) * (1 - ss(e, c, d))

    def flap(self, e):
        a, b, c = self.E_FLAP_UP
        up = 28 * B.out(e, a, b, 2) + 44 * ss(e, b, c)
        return up * (1 - B.smooth(e, *self.E_SHUT) ** 1.6)

    def tank(self, e):
        a, b = self.E_DRAIN
        k = 1 - math.exp(-3.2 * B.clamp((e - a) / (b - a))) if e > a else 0.0
        k = k / (1 - math.exp(-3.2))
        low = TANK_FULL + (TANK_LOW - TANK_FULL) * k
        r0, r1 = self.E_REFILL
        f = B.clamp((e - r0) / (r1 - r0))
        f = 1 - (1 - f) ** 1.15
        return low + (TANK_FULL - TANK_LOW) * f if e > r0 else low

    def valve_open(self, e):
        return B.clamp((66.0 - (self.tank(e) - 1.2)) / 1.2) * (1 - ss(e, self.E_REFILL[1] - .8, self.E_REFILL[1]))

    def rim_flow(self, e):
        return ss(e, .55, .85) * (1 - ss(e, 3.0, 3.5))

    def bowl(self, e):
        a, b = self.E_RISE
        lv = W_LEVEL + 3.6 * ss(e, a, b)
        p0, p1 = self.E_PULL
        k = B.clamp((e - p0) / (p1 - p0))
        lv = lv - (W_LEVEL + 3.6 - SUMP) * (k ** 1.35) if e > p0 else lv
        r0, r1 = self.E_BOWL_REFILL
        if e > r0:
            lv = SUMP + (W_LEVEL - SUMP) * ss(e, r0, r1)
        return lv

    def pipe(self, e, uc):
        """(lz, ub, uf): up-leg water below lz (for u < uc); down-leg water between ub and uf."""
        c0, c1 = self.E_CREST
        a0, a1 = self.E_AIR
        if e < c0:
            return self.bowl(e), uc, uc
        if e < a0:
            return 99.0, uc, uc + (1 - uc) * B.clamp((e - c0) / (c1 - c0)) ** .8
        if e < a1:
            k = B.clamp((e - a0) / (a1 - a0))
            return max(self.bowl(e), 99.0 * (k < .02)), uc + (1 - uc) * k ** 1.3, 1.0
        return self.bowl(e), uc, uc

    def flowing(self, e):
        return ss(e, self.E_CREST[0], self.E_CREST[1]) * (1 - ss(e, self.E_AIR[0], self.E_AIR[1] - .3))


FL = Flush()


def flow_water_mat(name, S, efn, uc=None, kind="pipe", alpha=.62, streak=.7):
    """Water in a tube (u along it): shown where the flush says, with streaks running along u while it flows.
    kind: 'pipe' (the bent pipe, masked by Flush.pipe), 'stream' (head/tail along u from efn -> (tail, head, flow))."""
    m = B.mat(name, WATER, .05, alpha=alpha, spec=.8, coat=.5, emit=(.10, .45, 1.0), emit_strength=.12)
    nt = m.node_tree
    b = B.bsdf(m)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    at, geo = N(nt, "Attribute"), N(nt, "NewGeometry")
    at.attribute_name = "u"
    sep = N(nt, "SeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    vals = {}
    for k in ("lz", "ub", "uf", "flow", "phase"):
        v = N(nt, "Value")
        v.outputs[0].default_value = 0
        vals[k] = v.outputs[0]
    u = at.outputs["Fac"]
    if kind == "pipe":
        upleg = math_(nt, "MULTIPLY", math_(nt, "LESS_THAN", u, uc), math_(nt, "LESS_THAN", sep.outputs["Z"], vals["lz"]))
        down = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", u, uc - .0005), math_(nt, "LESS_THAN", u, vals["uf"])),
                     math_(nt, "GREATER_THAN", u, vals["ub"]))
        show = math_(nt, "MAXIMUM", upleg, down)
    else:
        show = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", u, vals["ub"]), math_(nt, "LESS_THAN", u, vals["uf"]))
    # streaks: bright bands moving along u
    st = math_(nt, "SINE", math_(nt, "SUBTRACT", math_(nt, "MULTIPLY", u, 90.0), vals["phase"]))
    nz = N(nt, "TexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    band = math_(nt, "MULTIPLY", math_(nt, "MAXIMUM", math_(nt, "ADD", st, math_(nt, "SUBTRACT", nz.outputs[0], .5)), 0), vals["flow"])
    mix = N(nt, "Mix", data_type="RGBA")
    mix.inputs["A"].default_value = (*WATER, 1)
    mix.inputs["B"].default_value = (.80, .95, 1.0, 1)
    nt.links.new(math_(nt, "MULTIPLY", band, streak), mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    tr, mx = N(nt, "BsdfTransparent"), N(nt, "MixShader")
    nt.links.new(show, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    # the cut face must also respect the mask: finish() mixes in the cut, then we re-mask
    finish(m, WATER_CUT, True, False)
    src = out.inputs["Surface"].links[0].from_socket
    tr2, mx2 = N(nt, "BsdfTransparent"), N(nt, "MixShader")
    nt.links.new(show, mx2.inputs[0])
    nt.links.new(tr2.outputs[0], mx2.inputs[1])
    nt.links.new(src, mx2.inputs[2])
    nt.links.new(mx2.outputs[0], out.inputs["Surface"])

    def drive(t):
        return efn(t)
    if kind == "pipe":
        B.track(vals["lz"], "default_value", lambda t: FL.pipe(drive(t), uc)[0], S)
        B.track(vals["ub"], "default_value", lambda t: FL.pipe(drive(t), uc)[1], S)
        B.track(vals["uf"], "default_value", lambda t: FL.pipe(drive(t), uc)[2], S)
        B.track(vals["flow"], "default_value", lambda t: FL.flowing(drive(t)), S)
    else:
        B.track(vals["ub"], "default_value", lambda t: efn(t)[0], S)
        B.track(vals["uf"], "default_value", lambda t: efn(t)[1], S)
        B.track(vals["flow"], "default_value", lambda t: efn(t)[2], S)
    B.track(vals["phase"], "default_value", lambda t: 26.0 * t, S)
    return m


def trap_water(S, efn):
    """Water inside the bent pipe, a little inside its wall."""
    P = [Vector((0, -9.5, 12.6))] + trap_pts(.6)[1:]
    zs = [p.z for p in P]
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    i = max(range(len(P)), key=lambda k: zs[k] if P[k].y > 0 else -1)
    uc = L[i] / L[-1]
    m = flow_water_mat("TrapWaterM", S, efn, uc)
    ob = tube("TrapWater", P, TRAP_R - .12, m, 24)
    return ob, uc


def rim_paths(n=20, swirl=.035):
    """Paths of the water from each rim hole down the bowl's wall (angled holes: it runs round as it falls)."""
    out = []
    c, ax, ay = -13.0, 15.9, 21.1
    for j in range(n):
        a = 2 * pi * (j + .5) / n
        pts = [Vector((ax * cos(a), c + ay * sin(a), 38.0))]
        z = 36.2
        while z > 10.8:
            cc, cax, cay = cavity_at(z)
            aa = a + swirl * (36.2 - z)
            g = .28 + .02 * (36.2 - z) / 25
            pts.append(Vector(((cax - g) * cos(aa), cc + (cay - g) * sin(aa), z)))
            z -= .8
        out.append(pts)
    return out


def rim_streams(S, efn):
    """Thin streams from the rim holes down the bowl wall, on while the tank empties."""
    m = flow_water_mat("RimWaterM", S, lambda t: (0.0, FL.rim_flow(efn(t)) * 1.02, FL.rim_flow(efn(t))), kind="stream", alpha=.7)
    obs = [tube(f"Rim{j}", p, .32, m, 8) for j, p in enumerate(rim_paths())]
    return join(obs, "RimStreams")


# ---------- props: the cup and the bucket ----------
LIME = (.45, .88, .10)


def cup(name="Cup"):
    """A coral cup, its rim at the origin's z = 0 (bottom at -9), axis z."""
    cm = M(name + "M", CORAL, .3, coat=.6, clip=False)
    root = B.empty(name)
    c = lathe(name + "Body", [(0, -9), (3.0, -9), (3.3, -8.6), (4.0, 0), (3.6, 0), (2.8, -8.3), (0, -8.3)], cm, 48)
    c.parent = root
    h = tube(name + "Handle", rounded([(3.6, 0, -2), (6.2, 0, -2.6), (6.2, 0, -6), (3.3, 0, -6.6)], 1.4, 6), .45, cm, 10)
    h.parent = root
    return root


def bucket(name="Bucket"):
    """A lime bucket (about 10 litres), rim at z = 0, bottom at -24, axis z."""
    bm_ = M(name + "M", LIME, .35, coat=.5, clip=False)
    root = B.empty(name)
    b = lathe(name + "Body", [(0, -24), (10.5, -24), (11, -23.5), (13.5, -.6), (14.3, 0), (13.5, .4), (13.0, 0), (10.2, -23.2), (0, -23.2)], bm_, 64)
    b.parent = root
    hm = chrome_mat()
    hd = tube(name + "Handle", [Vector((14 * cos(a), 0, 9 * sin(a))) for a in [k * pi / 24 for k in range(25)]], .35, hm, 8)
    hd.location = (0, 0, -1)
    hd.parent = root
    return root


def pour_to(p0, land):
    """Start velocity for a stream leaving p0 sideways that lands at `land`, and its fall time."""
    p0, land = Vector(p0), Vector(land)
    dt = math.sqrt(max(.01, 2 * (p0.z - land.z) / 981.0))
    return ((land.x - p0.x) / dt, (land.y - p0.y) / dt, 0.0), dt


def pour_stream(name, S, p0, v0, efn, r0=.5, r1=.8, g=981.0, dt=.32, n=24, wob=.1):
    """A falling stream of water from p0 with start velocity v0 (cm/s); efn(t) -> (tail, head, flow) along it (0..1)."""
    P = []
    for i in range(n + 1):
        t = dt * i / n
        P.append(Vector(p0) + Vector(v0) * t + Vector((0, 0, -.5 * g * t * t)))
    m = flow_water_mat(name + "M", S, efn, kind="stream", alpha=.72, streak=0.0)
    rs = [r0 + (r1 - r0) * i / n for i in range(n + 1)]
    return tube(name, P, rs, m, 14)


def splash(name, S, center, fn, n=26, seed=3, r=.32, spread=9.0, up=60.0):
    """Droplets thrown up where a stream lands. fn(t) -> (age seconds since start, strength 0..1) or None."""
    rnd = random.Random(seed)
    m = water_mat("DropM", .75)
    drops = []
    for i in range(n):
        a = rnd.uniform(0, 2 * pi)
        sp = rnd.uniform(.4, 1.0) * spread
        vz = rnd.uniform(.5, 1.0) * up
        ph = rnd.uniform(0, .35)
        o = B.prim("uv_sphere", f"{name}{i}", m, center, radius=r * rnd.uniform(.6, 1.2), segments=12, ring_count=6)

        def pos(t, a=a, sp=sp, vz=vz, ph=ph):
            q = fn(t)
            if not q:
                return (center[0], center[1], center[2] - 50)
            age, k = q
            tt = (age + ph) % .38
            z = center[2] + vz * tt - 490 * tt * tt
            if k < .05 or z < center[2] - .5:
                return (center[0], center[1], center[2] - 50)
            return (center[0] + cos(a) * sp * tt * 4, center[1] + sin(a) * sp * tt * 4, z)
        B.track(o, "location", pos, S)
        drops.append(o)
    return drops


def bubbles(name, S, path, efn, n=14, seed=5, r=(.5, 1.4)):
    """White air bubbles riding along a path (list of Vector). efn(t) -> head along the path 0..1, or -1 (hidden)."""
    rnd = random.Random(seed)
    m = M("BubbleM", (.70, .90, 1.0), .02, clip=False, coat=1.0, alpha=.30, spec=1.0)
    L = [0.0]
    for a, b in zip(path, path[1:]):
        L.append(L[-1] + (b - a).length)

    def at(u):
        d = u * L[-1]
        for i in range(len(L) - 1):
            if L[i + 1] >= d:
                k = (d - L[i]) / max(1e-6, L[i + 1] - L[i])
                return path[i].lerp(path[i + 1], k)
        return path[-1]
    obs = []
    for i in range(n):
        lag = i / n * .5
        rr = rnd.uniform(*r)
        off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * .9
        o = B.prim("uv_sphere", f"{name}{i}", m, (0, 0, 0), radius=rr, segments=20, ring_count=10)
        o.scale = (1, 1, .8)

        def pos(t, lag=lag, off=off):
            h = efn(t)
            u = h - lag
            if h < 0 or u < 0 or u > 1:
                return (0, 0, -80)
            return tuple(at(u) + off)
        B.track(o, "location", pos, S)
        obs.append(o)
    return obs


def arrow(name, pts, r, color, S=None, grow=None, strength=3.0):
    """A glowing arrow along points (tube plus cone head). grow(t) -> 0..1 reveals it along its length."""
    m = glow(name + "M", color, strength, clip=False)
    a, b = Vector(pts[-2]), Vector(pts[-1])
    d = (b - a)
    body = tube(name, [Vector(p) for p in pts[:-1]] + [b - d.normalized() * r * 3.0], r, m, 12)
    hd = B.prim("cone", name + "Head", m, tuple(b - d.normalized() * r * 2.2), radius1=r * 2.4, radius2=0, depth=r * 4.4, vertices=24)
    hd.rotation_mode = "QUATERNION"
    hd.rotation_quaternion = d.normalized().to_track_quat("Z", "Y")
    if grow and S:
        for o in (body, hd):
            B.track(o, "scale", lambda t: (1, 1, 1) if grow(t) > .02 else (.001, .001, .001), S)
    return body, hd


def vortex(name, S, center, efn, r0=6.0, depth=5.5):
    """A water funnel over the open flush valve: a spinning cone of streaks, on while the tank drains."""
    m = flow_water_mat(name + "M", S, lambda t: (0.0, 1.02 if FL.flap(efn(t)) > 20 and FL.tank(efn(t)) > TANK_LOW + .6 else 0.0, 1.0), kind="stream", alpha=.55)
    prof = []
    for i in range(13):
        k = i / 12
        prof.append((r0 * (1 - k) ** 1.7 + 3.0 * k, -depth * k))
    ob = lathe(name, prof + [(0, -depth)], m, 48)
    ob.location = center
    me = ob.data
    at = me.attributes.new("u", "FLOAT", "POINT")
    at.data.foreach_set("value", [(math.atan2(v.co.y, v.co.x) / (2 * pi)) % 1.0 * .2 + .5 for v in me.vertices])
    B.track(ob, "rotation_euler", lambda t: (0, 0, -7.0 * t), S)
    return ob


# ---------- more water and glow pieces ----------
def trap_liner(S, glow_fn=None):
    """A thin skin just inside the bent pipe (normals inward), white; it glows orange when the pipe is named."""
    m = B.mat("LinerM", PORCELAIN, .15, coat=.6, emit=ORANGE, emit_strength=0.0)
    b = B.bsdf(m)
    finish(m, PEACH_CUT, True, False)
    P = [Vector((0, -7.0, 12.6))] + trap_pts(.6)[1:]
    ob = tube("TrapLiner", P, TRAP_R - .03, m, 24, caps=False)
    ob.data.flip_normals()
    if glow_fn:
        B.track(b.inputs["Emission Strength"], "default_value", glow_fn, S)
    return ob


def ripples(name, S, center, fn, n=4, r_max=9.0):
    """Rings spreading on the water where a stream lands. fn(t) -> strength 0..1 (0 hides them)."""
    m = glow(name + "M", (.80, .93, 1.0), .5, clip=False)
    obs = []
    for i in range(n):
        o = torus(f"{name}{i}", 1.0, .035, m, center)

        def sc(t, i=i):
            k = fn(t)
            if k <= .02:
                return (.001, .001, .001)
            ph = (t * 1.3 + i / n) % 1.0
            r = .6 + ph * r_max
            return (r, r, 1.0)
        B.track(o, "scale", sc, S)
        obs.append(o)
    return obs


def swirl_water_mat(S, spin_fn, name="BowlWaterM"):
    """Bowl water with a spiral of ripples on its surface that turns while it drains (bump only)."""
    m = B.mat(name, WATER, .04, alpha=.55, spec=.8, coat=.6, emit=(.10, .45, 1.0), emit_strength=.12)
    nt = m.node_tree
    b = B.bsdf(m)
    tc, sep = N(nt, "TexCoord"), N(nt, "SeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    dx = math_(nt, "SUBTRACT", sep.outputs["X"], 0.0)
    dy = math_(nt, "SUBTRACT", sep.outputs["Y"], -8.0)
    ang = math_(nt, "ARCTAN2", dy, dx)
    rad = math_(nt, "SQRT", math_(nt, "ADD", math_(nt, "MULTIPLY", dx, dx), math_(nt, "MULTIPLY", dy, dy)))
    v = N(nt, "Value")
    sp = v.outputs[0]
    k = N(nt, "Value")
    amp = k.outputs[0]
    arg = math_(nt, "ADD", math_(nt, "MULTIPLY", ang, 3.0), math_(nt, "ADD", math_(nt, "MULTIPLY", rad, .9), sp))
    wave = math_(nt, "MULTIPLY", math_(nt, "SINE", arg), amp)
    bp = N(nt, "Bump")
    bp.inputs["Strength"].default_value = .6
    bp.inputs["Distance"].default_value = .3
    nt.links.new(wave, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    mix = N(nt, "Mix", data_type="RGBA")             # light spiral bands, so the turning reads from above
    mix.inputs["A"].default_value = (*WATER, 1)
    mix.inputs["B"].default_value = (.62, .90, 1.0, 1)
    nt.links.new(math_(nt, "MULTIPLY", math_(nt, "ADD", wave, amp), .6), mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    finish(m, WATER_CUT, True, False)
    B.track(v.outputs[0], "default_value", lambda t: spin_fn(t)[0], S)
    B.track(k.outputs[0], "default_value", lambda t: spin_fn(t)[1], S)
    return m


def flow_tube(name, S, pts, r, efn, alpha=.7):
    """Water running along a path; efn(t) -> (tail, head, flow)."""
    m = flow_water_mat(name + "M", S, efn, kind="stream", alpha=alpha, streak=.15)
    return tube(name, pts, r, m, 14)


PASS_PTS = rounded([(0, VALVE[1], 44), (0, VALVE[1], 37.2), (0, 17, 36.6), (0, 6.5, 37.6)], 3, 8)


def rim_ring_pts():
    c, ax, ay = -13.0, 15.9, 21.1
    return [Vector((ax * cos(a), c + ay * sin(a), 38.0)) for a in [pi / 2 + 2 * pi * j / 72 for j in range(73)]]


def tank_outflow(S, efn):
    """The tank's water on its way to the bowl: through the passage, round the rim channel (both seen only in section)."""
    on = lambda t: FL.rim_flow(efn(t))
    a = flow_tube("PassWater", S, PASS_PTS, 2.1, lambda t: (0.0, min(1.02, on(t) * 3), on(t)))
    ring = rim_ring_pts()
    half1 = ring[:37]
    half2 = ring[36:][::-1]
    b = flow_tube("RimWaterA", S, half1, 1.1, lambda t: (0.0, min(1.02, on(t) * 2.2), on(t)))
    c = flow_tube("RimWaterB", S, half2, 1.1, lambda t: (0.0, min(1.02, on(t) * 2.2), on(t)))
    return a, b, c


def refill_flow(S, efn, tp):
    """Fresh water: out of the fill valve's foot into the tank, and along the refill tube into the overflow pipe and down."""
    on = lambda t: FL.valve_open(efn(t))
    fx, fy = FILL
    outs = []
    for k in range(6):
        a = 2 * pi * k / 6 + .3
        p0 = Vector((fx + 2.7 * cos(a), fy + 2.7 * sin(a), 43.2))
        P = [p0 + Vector((cos(a), sin(a), 0)) * (s * 3.2) + Vector((0, 0, -1.0 * s * s)) for s in [i / 6 for i in range(7)]]
        outs.append(flow_tube(f"FootJet{k}", S, P, .55, lambda t: (0.0, 1.02 if on(t) > .2 else 0.0, 1.0), alpha=.75))
    rt = tp.refill_pts
    tube_w = flow_tube("RefillWater", S, rt, .3, lambda t: (0.0, 1.02 if on(t) > .2 else 0.0, 1.0), alpha=.9)
    drop = flow_tube("OverDrop", S, [Vector((0, OVER[1], 74.8)), Vector((0, OVER[1], 72.0)), Vector((0, OVER[1], 44.5)), Vector((0, OVER[1] - 1.2, 43.6)), Vector((0, VALVE[1] + 1.0, 43.0)), Vector((0, VALVE[1], 41.0))],
                     .55, lambda t: (0.0, 1.02 if on(t) > .2 else 0.0, 1.0), alpha=.8)
    return outs, tube_w, drop
