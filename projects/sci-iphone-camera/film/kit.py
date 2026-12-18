"""Shared shapes for the iPhone camera film: helpers copied from the keyboard film (sci-bluetooth-keyboard/film/parts.py,
same author, adapted). Units differ by scene and are stated in each scene; materials and shapes don't depend on them."""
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


def pulse_mat(name, color=(1, .8, .3), strength=14, tail=.35, base=0.0, rest=(.75, .40, .16), rough=.3):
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
