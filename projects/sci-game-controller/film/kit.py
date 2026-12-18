"""Shared tools for the controller film: materials, light, camera, wires and circuit-board parts. 1 unit = 1 cm; x right, y away from the player, z up.

Mostly carried over from the keyboard film (projects/sci-bluetooth-keyboard/film/parts.py and world.py on its branch), recoloured and lit for bright sets.
Colour language, kept all film: yellow shell; blue sticks; coral buttons; lime arm = left and right; cyan arm = up and down; violet board; gold metal;
PINK light = what the thumb says; ORANGE light and the copper-orange weights = what the game says back."""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector, noise

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../lab/blender-science-run"))
import bsci as B   # noqa: E402
import sdf   # noqa: E402

sin, cos, pi = math.sin, math.cos, math.pi
PINK, ORANGE = (1.0, .025, .26), (1.0, .20, .005)
YELLOW, BLUE, RED = (.95, .40, .004), (.006, .050, .55), (.78, .018, .012)
LIME, CYAN, VIOLET = (.24, .68, .006), (.003, .42, .78), (.095, .016, .40)
CREAM, GOLD, COPPER = (.86, .74, .56), (1.0, .60, .18), (.95, .30, .07)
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


def finish(m, color=(.5, .5, .5), clip=False, wash=False, clear=None):
    """clear: a node group with one value, 0 solid .. 1 see-through behind a front that sweeps from +y+z to -y (tinted plastic, cheap to render)."""
    if clear is None:
        return m
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    geo, sep = N(nt, "TexCoord"), N(nt, "SeparateXYZ")
    nt.links.new(geo.outputs["Object"], sep.inputs[0])
    along = math_(nt, "DIVIDE", math_(nt, "ADD", sep.outputs["X"], 8.4), 16.8)                     # 0 left .. 1 right
    f = math_(nt, "SUBTRACT", math_(nt, "MULTIPLY", use_value(nt, clear), 1.3), along)
    k = math_(nt, "MULTIPLY", f, 8, clamp=True)                                                     # a front about 2 units wide: 14 read as a white bar, 4 left a milky band over the palm
    edge = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", k, math_(nt, "SUBTRACT", 1, k)), 4)          # a faint glow where it changes
    tr, gl, em = N(nt, "BsdfTransparent"), N(nt, "BsdfGlossy"), N(nt, "Emission")
    lw = N(nt, "LayerWeight")
    lw.inputs["Blend"].default_value = .5
    tint = [c ** .015 for c in color]                                                                # barely tinted: skin seen through two yellow-tinted surfaces read as orange
    tr.inputs["Color"].default_value = (*[.02 + .97 * c for c in tint], 1)
    gl.inputs["Color"].default_value = (1, .93, .72, 1)
    gl.inputs["Roughness"].default_value = .12
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = .25
    rim = math_(nt, "ADD", math_(nt, "MULTIPLY", math_(nt, "POWER", lw.outputs["Facing"], 3.0), .45), .012)
    surf, glass, mix, ad, ln = N(nt, "AddShader"), N(nt, "MixShader"), N(nt, "MixShader"), N(nt, "AddShader"), N(nt, "Emission")
    nt.links.new(gl.outputs[0], surf.inputs[0]); nt.links.new(em.outputs[0], surf.inputs[1])
    half = N(nt, "MixShader"); half.inputs[0].default_value = .45
    nt.links.new(gl.outputs[0], half.inputs[1]); nt.links.new(em.outputs[0], half.inputs[2])
    nt.links.new(rim, glass.inputs[0]); nt.links.new(tr.outputs[0], glass.inputs[1]); nt.links.new(half.outputs[0], glass.inputs[2])
    nt.links.new(k, mix.inputs[0]); nt.links.new(src, mix.inputs[1]); nt.links.new(glass.outputs[0], mix.inputs[2])
    ln.inputs["Color"].default_value = (1, .95, .75, 1)
    nt.links.new(math_(nt, "MULTIPLY", edge, .3), ln.inputs["Strength"])
    nt.links.new(mix.outputs[0], ad.inputs[0]); nt.links.new(ln.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs["Surface"])
    return m


def M(name, color, rough=.45, clip=True, wash=True, clear=None, **kw):
    key = "M:" + name
    if key not in B.CACHE:
        B.CACHE[key] = finish(B.mat(name, color, rough, **kw), color, clear=clear)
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


def pulse_mat(name, color=PINK, strength=14, tail=.35, base=0.0, rest=(.75, .40, .16), rough=.3):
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


# ---------- camera, light ----------
def orbit(c, r, a, el):
    a, el = math.radians(a), math.radians(el)
    return Vector((c[0] + r * sin(a) * cos(el), c[1] - r * cos(a) * cos(el), c[2] + r * sin(el)))


def cam(S, fn, lens=50, fstop=None, focus=None, win=0.0, wout=0.0, shift=-.085, push=0.0):
    """fn(t) -> (location, target[, lens[, roll]]); win / wout: whip in the first / last 0.11 s (radians)."""
    from mathutils import Quaternion

    def f(t):
        r = fn(t)
        loc, tgt = Vector(r[0]), Vector(r[1])
        a = 0
        if win:
            a += win * (1 - B.out(t, 0, .13, 2))
        if wout:
            k = B.clamp((t - (S.dur - .11)) / .11)
            a += wout * k * k
        v = tgt - loc
        if push:
            loc = loc + v * push * B.out(t, 0, S.dur, 2)
        v = Quaternion((0, 0, 1), a) @ (tgt - loc)
        return (loc, loc + v) + tuple(r[2:])
    c = B.camera(f, S, lens, fstop, focus)
    c.data.shift_y = shift
    return c



# ---------- circuit board ----------
def board_mat(name="BoardM"):
    key = "M:" + name
    if key in B.CACHE:
        return B.CACHE[key]
    m = B.mat(name, VIOLET, .34, coat=.35, spec=.5)
    nt = m.node_tree
    b = B.bsdf(m)
    tc, nz = N(nt, "TexCoord"), N(nt, "TexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 60, 3
    bp = N(nt, "Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .10, .004
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    B.CACHE[key] = m
    return B.CACHE[key]


def traces(paths, w=.045, z=.004, mat=None, name="Trace"):
    """Flat covered copper tracks: slightly raised ribbons with mitred corners, joined into one mesh."""
    mat = mat or M("TraceM", (.21, .075, .66), .30, coat=.3)
    vs, fs = [], []
    for pts in paths:
        P = [Vector((p[0], p[1], 0)) for p in pts]
        ww = pts[0][2] if len(pts[0]) > 2 else w
        base = len(vs)
        for i, p in enumerate(P):
            a = (p - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized()
            b = (P[i + 1] - p).normalized() if i < len(P) - 1 else a
            t = (a + b).normalized()
            nrm = Vector((-t.y, t.x, 0)) / max(.5, t.dot(a))
            for s, zz in ((-1, z - .014), (-.85, z), (.85, z), (1, z - .014)):
                q = p + nrm * s * ww / 2
                vs.append((q.x, q.y, zz))
        for i in range(len(P) - 1):
            for j in range(3):
                fs.append((base + i * 4 + j + 1, base + i * 4 + j, base + i * 4 + 4 + j, base + i * 4 + 5 + j))
    return B.mesh(name, vs, fs, mat, False)


def route(a, b, first="x"):
    """Two straight runs joined by a 45 degree one."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    m = min(abs(dx), abs(dy))
    sx, sy = math.copysign(1, dx), math.copysign(1, dy)
    if abs(dx) > abs(dy):
        k = (abs(dx) - m) / 2
        return [a, (a[0] + sx * k, a[1]), (a[0] + sx * (k + m), b[1]), b]
    k = (abs(dy) - m) / 2
    return [a, (a[0], a[1] + sy * k), (b[0], a[1] + sy * (k + m)), b]


def qfp(name, w, pins, loc, label=None, mat=None, h=.17, pitch=None):
    """A flat square chip with bent silver legs on four sides."""
    R = B.empty(name, loc)
    body = slab(name + "B", w, w, .035, .035 + h, mat or M("ChipM", (.022, .022, .026), .46, bump=(120, .08), spec=.4), .05, .035)
    body.parent = R
    dot = B.prim("cylinder", name + "Dot", M("ChipDot", (.05, .05, .055), .35), (-w * .38, w * .38, .035 + h), radius=w * .035, depth=.006, vertices=32)
    dot.parent = R
    tin = M("Tin", (.80, .79, .77), .24, metal=1.0)
    p = pitch or w * .86 / (pins - 1)
    prof = [(w / 2 - .02, .12), (w / 2 + .05, .12), (w / 2 + .085, .095), (w / 2 + .10, .035), (w / 2 + .125, .012), (w / 2 + .20, .010)]
    vs, fs = [], []
    for side in range(4):
        ca, sa = cos(side * pi / 2), sin(side * pi / 2)
        for i in range(pins):
            o = (i - (pins - 1) / 2) * p
            base = len(vs)
            for k, (x, z) in enumerate(prof):
                for y, dz in ((-p * .26, 0), (p * .26, 0), (p * .26, -.022), (-p * .26, -.022)):
                    X, Y = x, o + y
                    vs.append((X * ca - Y * sa, X * sa + Y * ca, z + dz))
            for k in range(len(prof) - 1):
                for j in range(4):
                    fs.append((base + k * 4 + j, base + k * 4 + (j + 1) % 4, base + k * 4 + 4 + (j + 1) % 4, base + k * 4 + 4 + j)[::-1])
            fs.append(tuple(base + (len(prof) - 1) * 4 + j for j in range(4)))
    lg = B.mesh(name + "Legs", vs, fs, tin, False)
    lg.parent = R
    if label:
        for i, l in enumerate(label):
            t = text(name + "Txt", l, M("ChipInk", (.30, .30, .32), .6), w * .13, (0, w * (.12 - .2 * i), .036 + h), depth=.001)
            t.parent = R
    return R


def smd(kind, loc, rot=0.0, s=1.0):
    """Tiny parts: r(esistor), c(apacitor), d(iode), l(ed)."""
    key = "smd" + kind
    if key not in B.CACHE:
        obs = []
        tin = M("Tin", (.80, .79, .77), .24, metal=1.0)
        L, W_, H = {"r": (.20, .12, .055), "c": (.20, .125, .115), "d": (.27, .16, .11), "l": (.22, .18, .10)}[kind]
        m = {"r": M("ResM", (.03, .03, .035), .35), "c": M("CapM", (.50, .31, .18), .4), "d": M("DioM", (.035, .03, .035), .4), "l": M("LedM", (.92, .88, .80), .3)}[kind]
        obs.append(slab("b", L * .72, W_, .012, .012 + H, m, .015, .012))
        for sx in (-1, 1):
            obs.append(slab("e", L * .17, W_ * 1.02, .008, .016 + H * (1 if kind != "d" else .5), tin, .012, .012, (sx * L * .43, 0, 0)))
        for sx in (-1, 1):                                              # solder fillets
            obs.append(slab("f", L * .22, W_ * 1.1, -.005, .02, tin, .02, .012, (sx * L * .56, 0, 0)))
        if kind == "d":
            obs.append(slab("k", L * .07, W_ * .98, .012 + H - .002, .0145 + H, M("DioBar", (.7, .7, .7), .5), .004, .001, (-L * .22, 0, 0)))
        if kind == "l":
            obs.append(slab("g", L * .42, W_ * .62, .012 + H - .002, .016 + H, glow("LedGlow", (.35, 1.0, .45), 18), .03, .001, (0, 0, 0)))
        B.CACHE[key] = [(o.data, o.location.copy()) for o in obs]
        for o in obs:
            bpy.data.objects.remove(o)
    R = B.empty("Smd", loc)
    R.rotation_euler = (0, 0, rot)
    R.scale = (s,) * 3
    for me, l in B.CACHE[key]:
        o = B.link(bpy.data.objects.new("smd", me))
        o.location, o.parent = l, R
    return R



def silk(txt, loc, size=.13, rot=0):
    return text("Silk", txt, M("SilkM", (.72, .66, .70), .6), size, loc, (0, 0, rot), depth=.0015)


def busy_board(seed, x0, x1, y0, y1, n, z=0.0, avoid=(), kinds="rrccd", leds=False):
    """Scatter small parts on a grid, with stub tracks between them."""
    r = random.Random(seed)
    pts, paths = [], []
    for _ in range(n * 40):
        if len(pts) >= n:
            break
        x, y = round(r.uniform(x0, x1) / .16) * .16, round(r.uniform(y0, y1) / .16) * .16
        if any(a[0] < x < a[1] and a[2] < y < a[3] for a in avoid) or any(abs(x - u) < .42 and abs(y - v) < .34 for u, v in pts):
            continue
        pts.append((x, y))
        smd("l" if leds and r.random() < .12 else r.choice(kinds), (x, y, z), r.choice((0, pi / 2)))
        if r.random() < .5:
            silk(r.choice("RCD") + str(r.randint(1, 48)), (x, y + .2, z + .002), .085)
    for i in range(len(pts) - 1):
        a, b = pts[i], min(pts[i + 1:], key=lambda q: (q[0] - pts[i][0]) ** 2 + (q[1] - pts[i][1]) ** 2)
        paths.append(route(a, b))
    vias(r, [q for p in paths for q in (p[1],)], z)
    return paths


def vias(r, pts, z):
    key = "via"
    if key not in B.CACHE:
        o = B.prim("torus", "Via", M("Pad", GOLD, .25, metal=1.0), major_radius=.034, minor_radius=.013, major_segments=20, minor_segments=8)
        B.CACHE[key] = o.data
        bpy.data.objects.remove(o)
    for p in pts:
        o = B.link(bpy.data.objects.new("via", B.CACHE[key]))
        o.location, o.scale = (p[0], p[1], z + .004), (1, 1, .5)


