"""Shared shader and shape helpers, copied from the toilet film (src/helpers.py.part on claude/sci-toilet-flush),
which took them from the keyboard and microwave films. 1 unit = 1 cm in this film."""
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
MINT, SILVER = (.55, .85, .72), (.80, .82, .85)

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
    cut_gain = 2.35
    tag = ''            # added to material names, so one scene can hold two versions of a part
    flip = False        # True: keep the near side of the cut instead (the half that is lifted away)
    cut_piston = False  # True: the piston is sliced too (only while the arm is joined to it)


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
        gone = math_(nt, "GREATER_THAN" if State.flip else "LESS_THAN", sep.outputs[State.axis], use_value(nt, State.cut))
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
    name += State.tag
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


