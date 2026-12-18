"""Models for the microwave film. 1 unit = 1 cm. x right, y away from the viewer, z up; the counter top is z = 0.

Colour language, kept all film: mint = the microwave's body; silver = metal that turns the waves back (box, door mesh,
waveguide); magenta = the waves (our stand-in: they can't be seen); gold = electrons in the tube; copper = the tube's block;
cobalt blue = the minus end of a water bit, white = its plus ends; orange = heat; green = the soup; yellow = the bowl;
peach and cream = the kitchen, which carries no meaning.
Cuts are done in the materials (shader helpers copied from the keyboard film): every solid is closed, so where the
cutting plane removes its front, the back faces seen inside it are painted as a flat cut face (see `finish`).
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

MINT = (.045, .52, .40)
MINT_DK = (.020, .25, .19)
SILVER = (.80, .82, .85)
MAGENTA = (1.0, .06, .52)
GOLD = (1.0, .48, .02)
COPPER = (.90, .38, .17)
COBALT = (.03, .16, .95)
PEARL = (.92, .92, .95)
ORANGE = (1.0, .30, .03)
SOUP = (.22, .62, .06)
BOWL = (1.0, .62, .03)
PEACH = (1.0, .56, .38)
CREAM = (.93, .84, .70)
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
        grain = math_(nt, "ADD", math_(nt, "MULTIPLY", fine.outputs[0], .22), math_(nt, "ADD", math_(nt, "MULTIPLY", wide.outputs[0], .34), .38))
        lamp = math_(nt, "EXPONENT", math_(nt, "MULTIPLY", math_(nt, "ABSOLUTE", math_(nt, "ADD", pz.outputs["Z"], -.10)), -.02))     # nearly even over the cut face
        nt.links.new(math_(nt, "MULTIPLY", grain, math_(nt, "ADD", math_(nt, "MULTIPLY", lamp, .30), .30)), e.inputs["Strength"])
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


# ---------- keys ----------
ROW = {0: (.94, 9), 1: (.94, 9), 2: (.82, 5), 3: (.80, -2), 4: (.86, -8), 5: (.86, -8)}        # height, tilt in degrees
CAP_Z = .62                                 # bottom edge of a key at rest
TRAVEL = .40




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


# ---------- the kitchen ----------
def kitchen(back=48, w=160):
    """Counter, tiled wall, a window glow from the left. Quiet colours: nothing here carries meaning."""
    B.world((1.0, .78, .60), .55, (1.0, .90, .78))
    box("Counter", -w / 2, w / 2, -46, back, -5, 0, M("CounterM", (.95, .91, .84), .35, noise=(.9, (.86, .80, .73), .6), bump=(3, .05)), .6, .4)
    box("CounterEdge", -w / 2, w / 2, -47.5, -45, -5.6, -.2, M("EdgeM", (.98, .70, .42), .45), .4, .4)
    box("Wall", -w / 2, w / 2, back, back + 4, -6, 140, M("WallM", PEACH, .8, noise=(2, (1.0, .62, .44), .5)), .2, .1)
    tm = M("TileM", (1.0, .96, .90), .22, coat=.4)
    for i in range(-11, 12):
        for j in range(5):
            x, z = i * 7.2 + (3.6 if j % 2 else 0), .2 + j * 7.2 + 3.6
            if abs(x) < w / 2 - 4:
                box(f"Tile{i}_{j}", x - 3.35, x + 3.35, back - .7, back, z - 3.35, z + 3.35, tm, .6, .35)
    # quiet props: a wooden board and a jar of spoons
    wood = M("WoodM", (.62, .34, .14), .55, noise=(1.5, (.45, .22, .08), .9), bump=(6, .1))
    bd = box("Board", -14, 14, -1, 1, 0, 38, wood, 3, .6)
    bd.location = (-48, back - 6, 0)
    bd.rotation_euler = (math.radians(-12), 0, math.radians(8))
    jar = lathe("Jar", [(0, 0), (5, 0), (5.4, .5), (5.4, 15), (5.0, 15.6), (0, 15.6)], M("JarM", (.98, .90, .55), .25, coat=.6), loc=(44, 22, 0))
    for k in range(4):
        sp = B.prim("cylinder", f"Spoon{k}", wood, (44 + (k - 1.5) * 1.6, 22 + (k % 2) * 1.2, 22), radius=.5, depth=18, vertices=12)
        sp.rotation_euler = (math.radians(8 * (k - 1.5)), math.radians(6 * (k - 1.5)), 0)
        B.prim("uv_sphere", f"SpoonHead{k}", wood, (44 + (k - 1.5) * 1.6 + .2 * (k - 1.5), 22 + (k % 2) * 1.2, 31.5), radius=1.6, segments=24, ring_count=12).scale = (1, .45, 1.3)
    return jar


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


# ---------- the microwave ----------
CAV = (-23, 9, -17, 17, 3, 26)          # cooking box: x0 x1 y0 y1 z0 z1
PLATE = (-7, 0, 4.6)                    # top centre of the turning plate
WIN = (-20, 7, 7, 25)                   # window opening in the door: x0 x1 z0 z1
MAG = (18.5, 0, 20)                     # centre of the tube's block; its axis runs along x, the antenna points to -x


class Microwave:
    """The whole oven. door(t) -> 0 shut .. 1 open (degrees 0..100). Parts are reachable as attributes."""

    def __init__(self, S, door=None, panel=True, lamp=1.0, inside=True, mag=True, door_on=True, tube_S=None, spin=lambda t: 0.0, on=lambda t: 1.0, digits="1:00"):
        bm, ln = body_mat(), liner_mat()
        x0, x1, y0, y1, z0, z1 = CAV
        self.root = B.empty("Oven")
        P = []
        # outer shell (mint), each wall a closed slab
        P += [box("ShTop", -25, 25, -19, 19, 28.6, 30, bm, .9, .5), box("ShBot", -25, 25, -19, 19, 1, 2.4, bm, .9, .4),
              box("ShL", -25, -23.6, -19, 19, 1.2, 29.8, bm, .6, .4), box("ShR", 23.6, 25, -19, 19, 1.2, 29.8, bm, .6, .4),
              box("ShBack", -25, 25, 17.6, 19, 1.2, 29.8, bm, .6, .4)]
        # the cooking box: metal walls just inside the shell
        P += [box("LnFloor", x0 - .5, x1 + .5, y0, y1 + .5, z0 - .6, z0, ln, .1, .05),
              box("LnTop", x0 - .5, x1 + .5, y0, y1 + .5, z1, z1 + .6, ln, .1, .05),
              box("LnL", x0 - .5, x0, y0, y1 + .5, z0 - .6, z1 + .6, ln, .1, .05),
              box("LnR1", x1, x1 + .6, y0, y1 + .5, z0 - .6, 15.5, ln, .1, .05), box("LnR2", x1, x1 + .6, y0, y1 + .5, 24.5, z1 + .6, ln, .1, .05),
              box("LnR3", x1, x1 + .6, y0, -4.5, 15.5, 24.5, ln, .1, .05), box("LnR4", x1, x1 + .6, 4.5, y1 + .5, 15.5, 24.5, ln, .1, .05),
              box("LnBack", x0 - .5, x1 + .6, y1, y1 + .6, z0 - .6, z1 + .6, ln, .1, .05)]
        # the front frame round the opening (metal, the door seals on it)
        fr = M("FrameM", (.70, .72, .75), .3, metal=.8)
        P += [box("FrL", -23.6, x0, -19, y0, 2.4, 28.6, fr, .1, .05), box("FrR", x1, 13, -19, y0, 2.4, 28.6, fr, .1, .05),
              box("FrB", x0, x1, -19, y0, 2.4, z0 - .6, fr, .1, .05), box("FrT", x0, x1, -19, y0, z1 + .6, 28.6, fr, .1, .05)]
        # the right-hand bay: a wall between the cooking box and the tube
        P += [box("Bay", 13, 23.6, -19, -18.2, 2.4, 28.6, M("BayM", MINT_DK, .45), .1, .05)]
        for fx in (-21, 21):
            for fy in (-15, 15):
                P.append(disc(f"Foot{fx}{fy}", 1.6, 0, 1.05, M("FootM", (.06, .06, .07), .7), (fx, fy, 0), 24, .2))
        for p in P:
            p.parent = self.root
        # mica cover over the waveguide's mouth, on the right wall inside the box
        self.mica = box("Mica", x1 - .12, x1 + .02, -4.5, 4.5, 15.5, 24.5, M("MicaM", (.86, .70, .45), .5, noise=(4, (.76, .58, .36), .7)), .5, .03)
        # waveguide: a hollow metal duct from the tube to the box (open towards the box)
        wg = M("WgM", (.74, .76, .80), .28, metal=1.0)
        self.wg = [box("WgTop", x1 + .6, 13.5, -5, 5, 24.5, 25.2, wg, .1, .05), box("WgBot", x1 + .6, 13.5, -5, 5, 14.8, 15.5, wg, .1, .05),
                   box("WgFront", x1 + .6, 13.5, -5.6, -5, 14.8, 25.2, wg, .1, .05), box("WgBack", x1 + .6, 13.5, 5, 5.6, 14.8, 25.2, wg, .1, .05),
                   box("WgEnd", 13.5, 14.1, -5.6, 5.6, 14.8, 25.2, wg, .1, .05)]
        if mag:
            self.tube = Tube(MAG, tube_S, spin, on) if tube_S else Tube(MAG)
        # turning plate on its roller ring
        px, py, pz = PLATE
        self.plate_root = B.empty("PlateRoot", (px, py, 0))
        gl = glass_mat("PlateGlass", (.80, .95, .90), .30)
        pl = lathe("Plate", [(0, pz - .5), (12.2, pz - .5), (13, pz - .15), (13.1, pz + .3), (12.6, pz + .35), (11.8, pz), (0, pz)], gl, 96)
        pl.parent = self.plate_root
        self.plate = pl
        rr = M("RollerM", (.45, .46, .48), .5)
        torus("RollerRing", 7, .25, rr, (px, py, z0 + .5))
        for k in range(3):
            a = 2 * pi * k / 3
            w = B.prim("cylinder", f"Roller{k}", rr, (px + 7 * cos(a), py + 7 * sin(a), z0 + .75), radius=.7, depth=.6, vertices=20)
            w.rotation_euler = (pi / 2, 0, a)
        disc("Coupler", 1.5, z0, pz - .5, M("CouplerM", (.42, .43, .46), .4, metal=.6), (px, py, 0), 6, .1)
        # door
        self.door_root = B.empty("DoorHinge", (-25, -19, 0))
        D = []
        D.append(ring_plate("Door", 38, 29, -6, 15.5, 27, 18, -6.5, 16, -21, -19.6, bm, 1.2, .9))
        D.append(ring_plate("DoorIn", 34, 25.6, -6, 15.5, 29, 20, -6.5, 16, -19.6, -19.05, M("DoorInM", (.20, .22, .24), .4, metal=.3), .6, .5))
        g = quad_xz("Pane", -20.5, 7.5, 6.5, 25.5, -20.3, glass_mat("PaneM", (.65, .80, .80), .10))
        mh = quad_xz("MeshSheet", -20.7, 7.7, 6.3, 25.7, -19.35, mesh_mat())
        hd = box("Handle", 9.2, 11.2, -23.6, -21, 8, 23, M("HandleM", (.94, .92, .88), .3, coat=.5), .9, .5)
        for k, zz in enumerate((9, 22)):
            D.append(box(f"HandleFoot{k}", 9.5, 10.9, -21.4, -20.8, zz - .8, zz + .8, M("HandleM", (.94, .92, .88), .3), .3, .2))
        D += [g, mh, hd]
        self.pane, self.mesh = g, mh
        for p in D:
            p.parent = self.door_root
            p.location = Vector(p.location) - Vector((-25, -19, 0))
        self.door_parts = D
        if door:
            B.track(self.door_root, "rotation_euler", lambda t: (0, 0, -math.radians(100) * door(t)), S)
        if not door_on:
            for p in D:
                p.hide_render = True
        # control panel
        if panel:
            pm = M("PanelM", (.10, .13, .14), .25, coat=.8)
            box("Panel", 13.4, 23.4, -19.6, -19, 2.8, 28.2, pm, .7, .25)
            box("Display", 14.6, 22.2, -19.8, -19.5, 22.4, 26.2, M("DispM", (.01, .02, .02), .1, coat=1), .4, .1)
            self.digits = text("Digits", digits, glow("DigitM", (.30, 1.0, .85), 6), 2.6, (18.4, -19.85, 24.3), (pi / 2, 0, 0), .02)
            km = M("KeyM", (.93, .90, .84), .35, coat=.4)
            for i in range(3):
                for j in range(4):
                    box(f"Btn{i}{j}", 14.8 + i * 2.6, 16.8 + i * 2.6, -20.2, -19.5, 18.6 - j * 2.3, 20.2 - j * 2.3, km, .4, .25)
            st_ = box("StartBtn", 14.8, 22, -20.3, -19.5, 4.2, 6.8, M("StartM", (1.0, .78, .10), .3, coat=.6), .7, .3)
            self.start_btn = st_
        # lamp in the box's ceiling corner
        self.lamp = B.point("Lamp", (x1 - 3, y1 - 4, z1 - 1.5), 18 * lamp, 1.2, (1.0, .80, .55))
        self.lamp.data.use_soft_falloff = True
        lb = B.prim("uv_sphere", "LampBulb", glow("LampBulbM", (1.0, .85, .6), 4 * lamp), (x1 - .9, y1 - 4, z1 - 1.5), radius=.9, segments=16, ring_count=8)
        lb.visible_shadow = False


def fin_plate(name, x0, x1, h, r, mat, n=64):
    """A square cooling fin (half-size h) in the yz plane with a round hole (radius r) for the copper block."""
    sq = []
    for j in range(n):
        a = 2 * pi * j / n + pi / 4
        c, s = cos(a), sin(a)
        k = h / max(abs(c), abs(s))
        sq.append((k * c, k * s))
    ci = [(r * cos(2 * pi * j / n + pi / 4), r * sin(2 * pi * j / n + pi / 4)) for j in range(n)]
    vs = [(x0, y, z) for y, z in sq] + [(x0, y, z) for y, z in ci] + [(x1, y, z) for y, z in sq] + [(x1, y, z) for y, z in ci]
    fs = []
    for j in range(n):
        k = (j + 1) % n
        fs += [(j, n + j, n + k, k), (2 * n + j, 2 * n + k, 3 * n + k, 3 * n + j), (j, k, 2 * n + k, 2 * n + j), (n + j, 3 * n + j, 3 * n + k, n + k)]
    return B.mesh(name, vs, fs, mat, False)


class Tube:
    """The wave-making tube (magnetron), outside the cooking box. Axis along x, antenna pointing to -x into the waveguide."""

    def __init__(self, c, S=None, spin=lambda t: 0.0, on=lambda t: 1.0):
        cx, cy, cz = c
        self.root = B.empty("TubeRoot", c)
        mag = M("MagnetM", (.12, .12, .13), .6, bump=(40, .2))
        fin = M("FinM", (.82, .84, .86), .25, metal=1.0)
        cu = M("CopperM", COPPER, .28, metal=1.0)
        yoke = M("YokeM", (.55, .57, .60), .35, metal=.9)
        P = []
        # stacked cooling fins round the copper block
        for i in range(9):
            x = -2.0 + i * .5
            P.append(fin_plate(f"Fin{i}", x - .06, x + .06, 4.4, 2.3, fin))
        if S is None:
            P.append(lathe("Block", [(0, -2.6), (2.0, -2.6), (2.0, 2.6), (0, 2.6)], cu, 48))
            P[-1].rotation_euler = (0, pi / 2, 0)
        for s, nm in ((-1, "MagTop"), (1, "MagBot")):
            r = lathe(nm, [(1.2, -.55), (3.5, -.55), (3.5, .55), (1.2, .55), (1.2, -.55)], mag, 64)
            r.rotation_euler, r.location = (0, pi / 2, 0), (s * 3.3, 0, 0)
            P.append(r)
        # steel yoke strapped round the magnets
        P += [box("YokeA", -4.0, 4.0, -4.8, -4.4, -4.8, 4.8, yoke, .2, .1), box("YokeB", -4.0, 4.0, 4.4, 4.8, -4.8, 4.8, yoke, .2, .1)]
        # antenna: a stem and a domed cap, into the waveguide
        P.append(lathe("AntStem", [(0, 0), (.75, 0), (.75, 1.8), (.55, 2.0), (0, 2.0)], fin, 32))
        P[-1].rotation_euler, P[-1].location = (0, -pi / 2, 0), (-3.85, 0, 0)
        P.append(lathe("AntCap", [(0, 0), (.95, 0), (.95, .9), (.7, 1.5), (0, 1.75)], M("CapM", (.78, .80, .84), .2, metal=1.0), 32))
        P[-1].rotation_euler, P[-1].location = (0, -pi / 2, 0), (-5.6, 0, 0)
        # filter box with two terminals
        P.append(box("Filter", 3.9, 4.9, -3.2, 3.2, -3.2, 3.2, M("FilterM", (.70, .72, .75), .3, metal=.9), .3, .1))
        for k in (-1, 1):
            P.append(B.prim("cylinder", f"Term{k}", M("TermM", (.95, .80, .35), .3, metal=1), (5.0, k * 1.2, 0), radius=.3, depth=.4, vertices=16))
            P[-1].rotation_euler = (0, pi / 2, 0)
        for p in P:
            p.parent = self.root
        self.parts = P
        self.core = None
        if S is not None:
            self.core = Core(S, spin, on, depth=4.4, n_e=900)
            self.core.root.parent = self.root
            self.core.root.rotation_euler = (0, 0, pi / 2)      # its axis (y) along the tube's axis (x)


# ---------- the soup ----------
BOWL_OUT = [(0, 0), (3.6, 0), (3.9, .45), (4.3, .7), (6.2, 2.4), (7.6, 5.2), (8.15, 6.6), (8.0, 6.95)]
BOWL_IN = [(7.55, 6.85), (7.3, 6.2), (6.0, 3.4), (4.2, 1.5), (2.5, 1.1), (0, 1.05)]
SOUP_TOP = 5.6


def bowl(loc, cut=True):
    """Yellow bowl with green soup. Returns (root, soup). loc = the bowl's foot centre."""
    root = B.empty("BowlRoot", loc)
    bm = M("BowlM", BOWL, .22, coat=.8, clip=cut)
    b = lathe("Bowl", BOWL_OUT + BOWL_IN, bm, 96)
    # soup: follows the inside of the bowl up to its surface
    sp = [(0, 1.08)]
    for r, z in BOWL_IN[::-1][1:]:
        if z < SOUP_TOP:
            sp.append((r - .03, z + .03))
    rt = 7.62 - .35 * (SOUP_TOP - 5.2) / .99         # inside radius at the surface (between 6.0/3.4 and 7.3/6.2)
    rt = 6.0 + (7.3 - 6.0) * (SOUP_TOP - 3.4) / (6.2 - 3.4) - .03
    sp += [(rt, SOUP_TOP - .05), (rt - .25, SOUP_TOP), (0, SOUP_TOP)]
    s = lathe("Soup", sp, soup_mat(cut), 96)
    for o in (b, s):
        o.parent = root
    return root, s


def soup_mat(cut=True):
    key = "M:SoupM" + ("" if cut else "Whole")
    if key not in B.CACHE:
        B.CACHE[key] = finish(B.mat("SoupM", SOUP, .18, sss=.25, sss_radius=(.6, 1.0, .3), sss_scale=.4, fast_sss=True,
                                    noise=(3, (.30, .70, .08), .5), bump=(9, .12), coat=.6), SOUP, cut)
    return B.CACHE[key]


# ---------- water bits ----------
def water(name, loc, size=1.0, k=1.0, signs=True, parent=None):
    """One water bit: a big cobalt end (minus) and two small white ends (plus). Local +z points from the minus end to the
    plus ends, so the plus side follows a field pointing up. Faces -y. Returns its root (rotate about y)."""
    R = B.empty(name, loc)
    if parent:
        R.parent = parent
    R.scale = (size,) * 3
    o = B.prim("uv_sphere", name + "O", M("OxyM", COBALT, .22, coat=.8, clip=False), (0, 0, -.12), radius=.62, segments=32, ring_count=16)
    o.parent = R
    hs = []
    for sx in (-1, 1):
        a = math.radians(52.25)
        h = B.prim("uv_sphere", name + f"H{sx}", M("HydM", PEARL, .25, coat=.8, clip=False), (sx * sin(a) * .62, 0, -.12 + cos(a) * .62), radius=.40, segments=24, ring_count=12)
        h.parent = R
        hs.append(h)
    if signs:
        sm = glow("SignM", (1, 1, 1), 2.5, clip=False)
        t = text(name + "Minus", "−", sm, .62, (0, -.66, -.22), (pi / 2, 0, 0), .04)
        t.parent = R
        for sx, h in zip((-1, 1), hs):
            t = text(name + f"Plus{sx}", "+", glow("SignDk", (.05, .05, .08), 1.0, clip=False), .42, (h.location.x, -.42, h.location.z), (pi / 2, 0, 0), .03)
            t.parent = R
    return R


def shot(name, samples=24):
    """Register a shot: Cycles, per-scene switches cleared, more transparent bounces (cut-away layers and holey sheets)."""
    def deco(fn):
        def run(S):
            State.cut, State.axis, State.wash = None, "Y", None
            S.after_engine = [lambda s, e: setattr(s.cycles, "transparent_max_bounces", 160)]
            fn(S)
        B.SHOTS[name] = (run, "cycles", samples)
        return fn
    return deco


# ---------- inside the tube ----------
NV = 10                      # vanes in the copper block; 5 spokes of electrons (half the vanes)


def vane_ring(name, R0, R1, r_in, depth, mat, n=NV, t_root=.30, t_tip=.13):
    """The copper block seen end-on: an outer ring and n vanes pointing at the centre. Axis along y, from y = -depth/2 to +depth/2.
    Built as one closed outline extruded along y, so a cut plane shows one clean copper face."""
    pts = []
    m = 18                                                           # points along each outer arc between vanes
    for i in range(n):
        a0 = 2 * pi * i / n
        hw_root = t_root / 2 / R0
        hw_tip = t_tip / 2 / r_in
        # vane: up one side to the tip, across, down the other side
        pts += [(R0 * cos(a0 - hw_root), R0 * sin(a0 - hw_root)), (r_in * cos(a0 - hw_tip), r_in * sin(a0 - hw_tip)),
                (r_in * cos(a0 + hw_tip), r_in * sin(a0 + hw_tip)), (R0 * cos(a0 + hw_root), R0 * sin(a0 + hw_root))]
        a1 = 2 * pi * (i + 1) / n
        for k in range(1, m):                                         # the pocket's round back wall
            a = a0 + hw_root + (a1 - hw_root - a0 - hw_root) * k / m
            pts.append((R0 * cos(a), R0 * sin(a)))
    outer = [(R1 * cos(2 * pi * j / len(pts) + .0001), R1 * sin(2 * pi * j / len(pts) + .0001)) for j in range(len(pts))]
    outer = [(R1 * cos(math.atan2(y, x)), R1 * sin(math.atan2(y, x))) for x, y in pts]   # same angles, so quads stay tidy
    L = len(pts)
    vs = []
    for y in (-depth / 2, depth / 2):
        vs += [(x, y, z) for x, z in pts] + [(x, y, z) for x, z in outer]
    fs = []
    for j in range(L):
        k = (j + 1) % L
        fs.append((j, k, L + k, L + j)[::-1])                                       # front face (y-), inner outline to outer
        fs.append((2 * L + j, 2 * L + k, 3 * L + k, 3 * L + j))                     # back face
        fs.append((j, k, 2 * L + k, 2 * L + j))                                     # inner walls (vanes, pockets)
        fs.append((L + j, L + k, 3 * L + k, 3 * L + j)[::-1])                       # outside of the block
    ob = B.mesh(name, vs, fs, mat, False)
    ob.modifiers.new("WN", "WEIGHTED_NORMAL")
    return ob


class Core:
    """The tube opened up, axis along y: copper block with vanes, the centre rod, iron end pieces, and the electron spokes.
    spin(t) -> angle of the spokes in radians. glow(t) -> 0..1 electrons on."""

    def __init__(self, S, spin, on=lambda t: 1.0, depth=2.2, n_e=650, seed=4):
        self.root = B.empty("Core")
        n0 = set(bpy.data.objects.keys())
        cu = M("CopperM", COPPER, .30, metal=1.0, bump=(80, .04))
        self.block = vane_ring("Block", 1.55, 2.25, .62, depth, cu)
        straps = M("StrapM", (1.0, .55, .30), .25, metal=1.0)
        for s, r in ((-1, .95), (1, 1.18)):
            torus(f"Strap{s}", r, .045, straps, (0, s * (depth / 2 + .05), 0), (pi / 2, 0, 0), 96, 10)
        fe = M("PoleM", (.30, .31, .34), .35, metal=.9)
        for s in (-1, 1):
            p = lathe(f"Pole{s}", [(0, 0), (2.25, 0), (2.25, .3), (.9, 1.2), (.45, 1.25), (0, 1.25)], fe, 64)
            p.rotation_euler = (s * pi / 2, 0, 0)
            p.location = (0, s * (depth / 2 + .25), 0)
        rod = M("RodM", (.86, .86, .90), .25, metal=1.0)
        disc("Rod", .17, -depth / 2 - 1.3, depth / 2 + 1.3, rod, n=24, b=.03).rotation_euler = (pi / 2, 0, 0)
        # electrons: five curved spokes from the rod to the vane tips, as one mesh of little balls
        r = random.Random(seed)
        bm_ = bmesh.new()
        for i in range(n_e):
            k = i % (NV // 2)
            u = r.random() ** .8
            rad = .22 + u * (.60 - .22) + r.gauss(0, .015)
            a = 2 * pi * k / (NV // 2) + 1.25 * u + r.gauss(0, .025 + .045 * u)   # trailing curve, wider at the tips
            y = r.uniform(-depth / 2 + .08, depth / 2 - .08)
            m_ = Matrix.Translation((rad * cos(a), y, rad * sin(a)))
            bmesh.ops.create_icosphere(bm_, subdivisions=1, radius=.016 + .010 * r.random(), matrix=m_)
        me = bpy.data.meshes.new("Electrons")
        bm_.to_mesh(me)
        bm_.free()
        self.el = B.link(bpy.data.objects.new("Electrons", me))
        em = glow("ElecM", GOLD, 1.2, clip=False)
        self.el.data.materials.append(em)
        self.el.visible_shadow = False
        B.track(self.el, "rotation_euler", lambda t: (0, -spin(t), 0), S)
        B.track(self.el, "scale", lambda t: (max(.001, on(t)),) * 3, S)
        L = B.point("ElecLight", (0, -depth / 2 + .2, 0), 0, .4, (1.0, .70, .20))
        B.track(L.data, "energy", lambda t: 2.5 * on(t), S)
        self.light = L
        for k in set(bpy.data.objects.keys()) - n0:
            o = bpy.data.objects[k]
            if o.parent is None and o is not self.root:
                o.parent = self.root
