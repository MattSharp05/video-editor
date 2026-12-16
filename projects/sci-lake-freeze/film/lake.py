"""Building blocks for the lake film: fish, water, ice, light, plants, snow, pines. 1 unit = one fish length. Z up.

Water look without a volume: every underwater material ends in fog() (blue by distance from the camera), so depth costs
nothing. Light through the surface: caustic_lid(), a sheet only shadow rays see, tints the sunlight with a moving
caustic pattern, so the dancing light on the bed and the shafts come from one pattern.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Quaternion, Vector, noise

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../lab/blender-science-run"))
import bsci as B   # noqa: E402

sin, cos, pi = math.sin, math.cos, math.pi


class NT:
    """Short way to write node trees: n = NT(mat.node_tree); n("ShaderNodeMath", op="MULTIPLY", _0=.., _1=socket)."""

    def __init__(self, tree):
        self.t = tree

    def __call__(self, kind, _in=None, **kw):
        nd = self.t.nodes.new(kind)
        for k, v in kw.items():
            if k == "op":
                nd.operation = v
            else:
                setattr(nd, k, v)
        for k, v in (_in or {}).items():
            s = nd.inputs[k]
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            else:
                s.default_value = v
        return nd

    def math(self, op, a, b=0.0, clamp=False):
        nd = self("ShaderNodeMath", {0: a, 1: b}, op=op)
        nd.use_clamp = clamp
        return nd.outputs[0]

    def remap(self, v, a, b, c=0.0, d=1.0, smooth=False):
        nd = self("ShaderNodeMapRange", {"Value": v, "From Min": a, "From Max": b, "To Min": c, "To Max": d})
        if smooth:
            nd.interpolation_type = "SMOOTHSTEP"
        return nd.outputs["Result"]

    def mixc(self, f, a, b):
        nd = self.t.nodes.new("ShaderNodeMix")
        nd.data_type = "RGBA"
        for k, v in (("Factor", f), ("A", a), ("B", b)):
            s = next(i for i in nd.inputs if i.name == k and i.enabled)
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s)
            else:
                s.default_value = v if not isinstance(v, tuple) else (*v[:3], 1)
        return next(o for o in nd.outputs if o.enabled)

    def ramp(self, f, stops):
        nd = self("ShaderNodeValToRGB", {"Fac": f})
        e = nd.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for el, (p, c) in zip(e, stops):
            el.position, el.color = p, (*c, 1)
        return nd.outputs["Color"]

    def link(self, a, b):
        self.t.links.new(a, b)


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, NT(m.node_tree)


# ---------- underwater air: colour by distance ----------
DEEP, MID, TOP = (.004, .045, .085), (.010, .16, .24), (.10, .50, .62)


class Fog:
    """Underwater haze. One per scene; fog.add(material) on everything below the surface. d = thickness per unit."""

    def __init__(self, d=.10, z0=-5.0, z1=0.0, deep=DEEP, mid=MID, top=TOP, gain=1.0):
        self.d, self.z0, self.z1, self.cols, self.gain = d, z0, z1, (deep, mid, top), gain

    def color(self, n, z):
        a, b, c = self.cols
        return n.ramp(n.remap(z, self.z0, self.z1), [(0, a), (.55, b), (1, c)])

    def add(self, m):
        if m.get("fogged"):
            return m
        m["fogged"] = True
        n = NT(m.node_tree)
        out = next(x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL")
        src = out.inputs["Surface"].links[0].from_socket
        cd, geo, lp = n("ShaderNodeCameraData"), n("ShaderNodeNewGeometry"), n("ShaderNodeLightPath")
        z = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]}).outputs["Z"]
        f = n.math("SUBTRACT", 1, n.math("EXPONENT", n.math("MULTIPLY", cd.outputs["View Distance"], -self.d)))
        f = n.math("MULTIPLY", f, n.math("SUBTRACT", 1, lp.outputs["Is Diffuse Ray"]))
        f = n.math("MULTIPLY", f, n.math("SUBTRACT", 1, lp.outputs["Is Shadow Ray"]))
        e = n("ShaderNodeEmission", {"Color": self.color(n, z), "Strength": self.gain})
        mx = n("ShaderNodeMixShader", {0: f, 1: src, 2: e.outputs[0]})
        n.link(mx.outputs[0], out.inputs["Surface"])
        return m

    def all(self, skip=()):
        for m in bpy.data.materials:
            if m.node_tree and not m.get("nofog") and m.name not in skip:
                if any(x.type == "OUTPUT_MATERIAL" and x.inputs["Surface"].links for x in m.node_tree.nodes):
                    self.add(m)

    def world(self, strength=1.0, horizon=True):
        """Same colours behind everything, by view direction."""
        w = bpy.context.scene.world.node_tree
        n = NT(w)
        z = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeTexCoord").outputs["Generated"]}).outputs["Z"]
        a, b, c = self.cols
        bg = w.nodes["Background"]
        n.link(n.ramp(n.remap(z, -.7, .7), [(0, a), (.40, b), (.50, c), (1, c)] if horizon else [(0, a), (.5, b), (1, c)]), bg.inputs["Color"])
        bg.inputs["Strength"].default_value = strength


# ---------- light through moving water ----------
def caustic_nodes(n, vec, S, scale=1.0, speed=.35):
    """0..1 bright net that folds over itself: the cell edges of two drifting Voronoi patterns, warped by noise.
    (3D with time as the third axis; 4D distances are nearly uniform and gave a flat light.)"""
    res = None
    flat = n("ShaderNodeVectorMath", {0: vec, 1: (1, 1, 0)}, op="MULTIPLY").outputs[0]
    for k, (sc, off) in enumerate(((1.0, 0.0), (1.55, 4.0))):
        tv = n("ShaderNodeCombineXYZ")
        B.track(tv.inputs["Z"], "default_value", lambda t, off=off: off + t * speed, S, 2)
        v1 = n("ShaderNodeVectorMath", {0: flat, 1: tv.outputs[0]}, op="ADD").outputs[0]
        wv = n("ShaderNodeTexNoise", {"Vector": v1, "Scale": .9 * scale * sc, "Detail": 1.0})
        ds = n("ShaderNodeVectorMath", {0: wv.outputs["Color"], 1: (.5, .5, .5)}, op="SUBTRACT")
        sc2 = n("ShaderNodeVectorMath", {0: ds.outputs[0], "Scale": 1.3 / scale}, op="SCALE")
        v2 = n("ShaderNodeVectorMath", {0: v1, 1: sc2.outputs[0]}, op="ADD")
        vo = n("ShaderNodeTexVoronoi", {"Vector": v2.outputs[0], "Scale": 1.25 * scale * sc}, feature="DISTANCE_TO_EDGE")
        d = n.math("POWER", n.remap(vo.outputs["Distance"], 0, .30, 1, 0), 3.2)
        res = n.math("MULTIPLY", d, .7) if res is None else n.math("ADD", res, n.math("MULTIPLY", d, .45), True)
    return res


def caustic_lid(S, z=0.0, size=40, scale=1.0, lo=.16, speed=.35, tint=(.75, .97, 1.0), center=(0, 0)):
    """A sheet at height z that only shadow rays meet: sunlight through it becomes a moving caustic net.
    lo = light between the bright lines (the lines are 1), so give the sun about 2.5x its plain strength."""
    m, n = new_mat("CausticLid")
    m["nofog"] = True
    geo, lp = n("ShaderNodeNewGeometry"), n("ShaderNodeLightPath")
    c = caustic_nodes(n, geo.outputs["Position"], S, scale, speed)
    v = n.math("ADD", lo, n.math("MULTIPLY", c, 1 - lo))
    col = n("ShaderNodeVectorMath", {0: tint, "Scale": v}, op="SCALE")
    tr = n("ShaderNodeBsdfTransparent", {"Color": col.outputs[0]})
    clear = n("ShaderNodeBsdfTransparent")
    mx = n("ShaderNodeMixShader", {0: lp.outputs["Is Shadow Ray"], 1: clear.outputs[0], 2: tr.outputs[0]})
    n("ShaderNodeOutputMaterial", {"Surface": mx.outputs[0]})
    p = B.prim("plane", "CausticLid", m, (*center, z), size=size)
    p.visible_camera = p.visible_diffuse = p.visible_glossy = p.visible_transmission = False
    return p


def shafts(S, n_=9, seed=1, origin=(0, 3, 0), width=7, length=7, tilt=.22, strength=.35, color=(.55, .9, 1.0), drift=.12):
    """Soft light shafts: upright additive cards that widen downward, flicker and drift. No volume needed."""
    r = random.Random(seed)
    for i in range(n_):
        m, n = new_mat(f"Shaft{seed}_{i}")
        m["nofog"] = True
        tc = n("ShaderNodeTexCoord")
        x = n("ShaderNodeSeparateXYZ", {0: tc.outputs["UV"]})
        edge = n.math("POWER", n.math("SINE", n.math("MULTIPLY", x.outputs["X"], pi)), 2.0)
        fall = n.math("MULTIPLY", n.math("POWER", x.outputs["Y"], 1.4), n.remap(x.outputs["Y"], 1.0, .93))
        a = n.math("MULTIPLY", edge, fall)
        em = n("ShaderNodeEmission", {"Color": (*color, 1)})
        st = n("ShaderNodeValue")
        ph, w = r.uniform(0, 9), r.uniform(.7, 1.5)
        B.track(st.outputs[0], "default_value", lambda t, ph=ph, w=w: strength * (.55 + .45 * sin(t * w + ph)), S, 2)
        n.link(n.math("MULTIPLY", a, st.outputs[0]), em.inputs["Strength"])
        ad = n("ShaderNodeAddShader", {0: n("ShaderNodeBsdfTransparent").outputs[0], 1: em.outputs[0]})
        n("ShaderNodeOutputMaterial", {"Surface": ad.outputs[0]})
        x0 = origin[0] + width * ((i + r.random() * .8) / n_ - .5)
        y0 = origin[1] + r.uniform(-1.5, 1.5)
        w0, w1 = r.uniform(.15, .45), r.uniform(.7, 1.5)
        dx = tilt * length
        ob = B.mesh(f"Shaft{i}", [(-w0, 0, 0), (w0, 0, 0), (dx + w1, 0, -length), (dx - w1, 0, -length)], [(3, 2, 1, 0)], m)
        uv = ob.data.uv_layers.new()
        for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l.uv = c
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
        B.track(ob, "location", lambda t, x0=x0, y0=y0, ph=ph: (x0 + drift * sin(t * .8 + ph), y0, origin[2]), S, 2)


# ---------- the fish ----------
def lookup(x, pts):
    for (a, p), (b, q) in zip(pts, pts[1:]):
        if x <= b:
            k = B.clamp((x - a) / (b - a))
            k = k * k * (3 - 2 * k)
            return p + (q - p) * k
    return pts[-1][1]


TOPP = [(0, .0), (.03, .030), (.10, .068), (.20, .120), (.32, .158), (.45, .150), (.65, .098), (.82, .048), (.92, .040), (1, .046)]
BOTP = [(0, .0), (.03, .026), (.10, .058), (.22, .098), (.38, .122), (.55, .104), (.70, .072), (.82, .042), (.92, .034), (1, .042)]
WIDP = [(0, .0), (.03, .028), (.10, .052), (.22, .076), (.38, .082), (.58, .060), (.80, .026), (.92, .014), (1, .006)]


def fish_mesh(palette=0):
    """A yellow perch: one mesh, head at +X, length about 1.2 with the tail. Colours are painted per vertex."""
    key = f"fish{palette}"
    if key in B.CACHE:
        return B.CACHE[key]
    back, side, belly, bar, fin = (
        ((.10, .13, .025), (.95, .50, .045), (.98, .86, .60), (.035, .055, .015), (1.0, .20, .02)),
        ((.05, .09, .13), (.42, .62, .70), (.90, .94, .95), (.03, .05, .08), (.75, .35, .12)),
    )[palette]
    V, F, C, M, U = [], [], [], [], []
    nu, na = 72, 48
    for i in range(nu + 1):
        u = (i / nu) ** 1.25
        tp, bt, wd = lookup(u, TOPP), lookup(u, BOTP), lookup(u, WIDP)
        for j in range(na):
            a = 2 * pi * j / na
            s, c = sin(a), cos(a)
            z = s * (tp if s > 0 else bt)
            y = wd * (abs(c) ** .85) * (1 if c > 0 else -1) * (1 - .25 * max(0, s))
            V.append((.5 - u, y, z + .012 * (1 - u)))
            h = s                                             # -1 belly .. 1 back
            k = B.clamp((h + .35) / .9)
            col = B.lerp(belly, side, min(1, k * 2.4)) if h < .05 else B.lerp(side, back, B.clamp((h - .25) / .6) ** 1.1)
            if u > .2:
                q = (u - .27) / .108
                f = abs(q - round(q))
                wide = .23 + .12 * B.clamp(h)
                b = B.clamp((wide - f) / .10) * B.clamp((h + .45 + .15 * (round(q) % 2)) / .25) * (round(q) in range(0, 7))
                col = B.lerp(col, bar, .88 * b)
            g = abs(u - (.205 + .035 * cos(a * 1) ** 2 - .02 * abs(h)))         # gill cover edge
            if abs(h) < .86:
                col = B.lerp(col, (.12, .07, .02), .75 * B.clamp(1 - g / .007))
            if u < .075 and abs(h + .16 - u * .9) < .13:                        # mouth line
                col = B.lerp(col, (.10, .035, .02), .8)
            col = B.lerp(col, fin, B.clamp((u - .90) / .05))                    # the wrist of the tail melts into the fin
            C.append(col)
    for i in range(nu):
        for j in range(na):
            F.append((i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j))
            M.append(0)

    def sheet(outline_a, outline_b, rows=14, cols=6, thick=.004, col=fin, side_y=lambda p: (0, 1, 0), dark=0.0):
        """A fin between two polylines (base and tip), with rays as ripples in the colour."""
        for sgn in (1, -1):
            base = len(V)
            for r in range(rows + 1):
                k = r / rows
                A, Bp = outline_a(k), outline_b(k)
                ny = Vector(side_y(k))
                for c_ in range(cols + 1):
                    q = c_ / cols
                    p = Vector(A).lerp(Vector(Bp), q) + ny * sgn * thick * (1 - .8 * q) * (1 + .8 * cos(r * pi))
                    V.append(tuple(p))
                    C.append(B.lerp(B.lerp(col, (.35, .05, .01), .45 * (r % 2)), (.03, .03, .03), dark * B.clamp(q * 1.4 - .6)))
            for r in range(rows):
                for c_ in range(cols):
                    q0 = base + r * (cols + 1) + c_
                    f_ = (q0, q0 + 1, q0 + cols + 2, q0 + cols + 1)
                    F.append(f_ if sgn > 0 else f_[::-1])
                    M.append(1)

    X = lambda u: .5 - u
    topz = lambda u: lookup(u, TOPP) + .012 * (1 - u) - .008
    botz = lambda u: -lookup(u, BOTP) + .012 * (1 - u) + .008
    dors = (.42, .44, .14) if palette == 0 else fin
    # spiny dorsal, soft dorsal, anal, pelvic, tail, pectorals
    sheet(lambda k: (X(.27 + .27 * k), 0, topz(.27 + .27 * k)),
          lambda k: (X(.31 + .30 * k), 0, topz(.27 + .27 * k) + .135 * (sin(pi * min(1, .20 + .80 * k ** .75)) ** .7) + .006 * (round(k * 18) % 2)), rows=18, col=dors, dark=.8)
    sheet(lambda k: (X(.57 + .17 * k), 0, topz(.57 + .17 * k)),
          lambda k: (X(.61 + .19 * k), 0, topz(.57 + .17 * k) + .095 * (1 - .55 * k)), rows=12, col=dors)
    sheet(lambda k: (X(.62 + .12 * k), 0, botz(.62 + .12 * k)),
          lambda k: (X(.67 + .13 * k), 0, botz(.62 + .12 * k) - .085 * (1 - .5 * k)), rows=10)
    for s in (1, -1):
        sheet(lambda k, s=s: (X(.30 + .04 * k), s * (.030 - .01 * k), botz(.32) + .008),
              lambda k, s=s: (X(.38 + .085 * k), s * .055, botz(.32) - .095 * (1 - .45 * k)), rows=8)
        sheet(lambda k, s=s: (X(.235 + .006 * k), s * (.078), -.018 - .045 * k),
              lambda k, s=s: (X(.36 + .02 * sin(k * pi)), s * .150, -.010 - .125 * k), rows=10, col=B.lerp(fin, (1, .62, .2), .5),
              side_y=lambda p: (.35, 1, 0))

    def tail(k):
        a = (k - .5) * 1.9
        r = .20 + .075 * abs(k - .5) * 2
        return (X(.985) - r * cos(a), 0, .002 + r * sin(a) * 1.02)
    sheet(lambda k: (X(.96), 0, .004 + (k - .5) * .085), tail, rows=20, cols=8)
    nb = len(V)
    # eyes: gold ring and pupil, set into the head
    for s in (1, -1):
        for rad, off, mi, col in ((.030, .0, 2, (1.0, .62, .10)), (.0205, .0145, 3, (.004, .004, .006))):
            c = Vector((X(.105), s * (.0415 + off), .030))
            b0 = len(V)
            for i in range(13):
                for j in range(24):
                    th, ph = pi * i / 12, 2 * pi * j / 24
                    V.append((c.x + rad * sin(th) * cos(ph), c.y + rad * .62 * cos(th) * s, c.z + rad * sin(th) * sin(ph)))
                    C.append(col)
            for i in range(12):
                for j in range(24):
                    F.append((b0 + i * 24 + j, b0 + i * 24 + (j + 1) % 24, b0 + (i + 1) * 24 + (j + 1) % 24, b0 + (i + 1) * 24 + j))
                    M.append(mi)
    me = bpy.data.meshes.new(key)
    me.from_pydata(V, [], F)
    me.update()
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.polygons.foreach_set("material_index", M)
    at = me.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", [x for c in C for x in (*c, 1)])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index in (0, 2, 3)])
    bm.to_mesh(me)
    bm.free()
    # materials
    body = B.mat("FishBody", rough=.30, coat=.55, sss=.12, sss_scale=.03, fast_sss=True)
    n = NT(body.node_tree)
    bs = B.bsdf(body)
    p = n("ShaderNodeVertexColor", layer_name="Paint")
    n.link(p.outputs[0], bs.inputs["Base Color"])
    tc = n("ShaderNodeTexCoord")
    mp = n("ShaderNodeMapping", {0: tc.outputs["Object"], "Scale": (44, 10, 52)})
    vo = n("ShaderNodeTexVoronoi", {"Vector": mp.outputs[0], "Scale": 1.0})
    bp = n("ShaderNodeBump", {"Height": vo.outputs["Distance"], "Strength": .22, "Distance": .004})
    n.link(bp.outputs[0], bs.inputs["Normal"])
    finm = B.mat("FishFin", rough=.4, coat=.2)
    n = NT(finm.node_tree)
    bs = B.bsdf(finm)
    p = n("ShaderNodeVertexColor", layer_name="Paint")
    n.link(p.outputs[0], bs.inputs["Base Color"])
    tl = n("ShaderNodeBsdfTranslucent", {"Color": p.outputs[0]})
    out = next(x for x in finm.node_tree.nodes if x.type == "OUTPUT_MATERIAL")
    mx = n("ShaderNodeMixShader", {0: .45, 1: bs.outputs[0], 2: tl.outputs[0]})
    n.link(mx.outputs[0], out.inputs["Surface"])
    ring = B.mat("FishRing", (1, .60, .09), .18, coat=1)
    pup = B.mat("FishPupil", (.003, .003, .004), .04, coat=1)
    for m in (body, finm, ring, pup):
        me.materials.append(m)
    B.CACHE[key] = me
    return me


def fish(S, name="Fish", path=None, beat=lambda t: 1.7, amp=1.0, size=1.0, phase=0.0, palette=0):
    """path(t) -> (location, heading radians about Z, pitch radians, roll). beat(t): tail beats a second.
    The body wave is two shape keys (a standing sine and cosine), so it costs nothing and blurs correctly."""
    me = fish_mesh(palette).copy()
    ob = B.link(bpy.data.objects.new(name, me))
    ob.shape_key_add(name="Basis")
    for nm, fn in (("SwimA", sin), ("SwimB", cos)):
        k = ob.shape_key_add(name=nm)
        k.slider_min, k.slider_max = -2, 2
        co = []
        for v in me.vertices:
            s = .5 - v.co.x
            a = .010 + .085 * max(0, s) ** 2.0
            co += [v.co.x, v.co.y + a * fn(5.2 * s), v.co.z]
        k.data.foreach_set("co", co)
    kb = me.shape_keys.key_blocks
    ph, acc = [], phase
    for f in range(-1, S.n + 2):
        acc += beat(f / B.FPS) / B.FPS * 2 * pi
        ph.append(acc)
    P = lambda t: ph[max(0, min(len(ph) - 1, round(t * B.FPS) + 1))]
    A = amp if callable(amp) else (lambda t: amp)
    B.track(kb["SwimA"], "value", lambda t: A(t) * cos(P(t)), S)
    B.track(kb["SwimB"], "value", lambda t: -A(t) * sin(P(t)), S)
    ob.scale = (size,) * 3
    if path:
        ob.rotation_mode = "QUATERNION"

        def rot(t):
            p = path(t)
            q = Quaternion((0, 0, 1), p[1]) @ Quaternion((0, 1, 0), -p[2])
            return q @ Quaternion((1, 0, 0), p[3]) if len(p) > 3 else q
        B.track(ob, "location", lambda t: path(t)[0], S)
        B.track(ob, "rotation_quaternion", rot, S)
    return ob


# ---------- the bed: sand, stones, weeds ----------
def ground_fn(x, y, z0, seed=0, rough=1.0):
    p = Vector((x * .35 + seed, y * .35, 0))
    return z0 + rough * (.45 * noise.noise(p) + .12 * noise.noise(p * 3.1) + .03 * noise.noise(p * 11))


def bed(S, z0=-3.5, size=(26, 30), res=150, seed=0, rough=1.0, center=(0, 6), color=(.42, .33, .20)):
    nx, ny = res, res
    vs = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = center[0] + size[0] * (i / nx - .5), center[1] + size[1] * (j / ny - .5)
            vs.append((x, y, ground_fn(x, y, z0, seed, rough)))
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    return B.mesh("Bed", vs, fs, B.mat("Sand", color, .9, noise=(2.2, tuple(c * .55 for c in color), .8), bump=(34, .5)))


def rock_mesh(i):
    key = f"rock{i}"
    if key not in B.CACHE:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
        o = bpy.context.object
        r = random.Random(100 + i)
        off = Vector((r.uniform(0, 50), r.uniform(0, 50), 0))
        sq = Vector((r.uniform(.9, 1.3), r.uniform(.8, 1.1), r.uniform(.55, .8)))
        for v in o.data.vertices:
            d = v.co.normalized()
            k = 1 + .38 * noise.noise(d * 1.2 + off) + .10 * noise.noise(d * 3.5 + off)
            v.co = Vector((d.x * sq.x, d.y * sq.y, d.z * sq.z)) * k
        for p in o.data.polygons:
            p.use_smooth = True
        B.CACHE[key] = o.data
        bpy.data.objects.remove(o)
    return B.CACHE[key]


def stones(n, area_, z0, seed=2, rmin=.08, rmax=.45, gseed=0, rough=1.0, avoid=None, mat_=None):
    """Stones sunk a third into the bed, coloured by a few shared materials."""
    r = random.Random(seed)
    ms = [B.mat(f"Stone{seed}_{k}", c, .7, noise=(3, tuple(q * .6 for q in c), .7), bump=(12, .35))
          for k, c in enumerate(((.26, .27, .27), (.38, .31, .23), (.17, .20, .23), (.46, .42, .35)))]
    for i in range(n):
        x, y = r.uniform(*area_[0]), r.uniform(*area_[1])
        s = rmin + (rmax - rmin) * r.random() ** 2.5
        if avoid and avoid(x, y, s):
            continue
        me = rock_mesh(r.randrange(6)).copy()
        me.materials.clear()
        me.materials.append(mat_ or r.choice(ms))
        o = B.link(bpy.data.objects.new(f"Stone{i}", me))
        o.location = (x, y, ground_fn(x, y, z0, gseed, rough) + s * .18)
        o.scale = (s, s, s)
        o.rotation_euler = (r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(0, 6.3))


def weed(S, x, y, z, h=1.4, blades=7, seed=0, color=(.06, .30, .05), sway=.16, root_r=.10):
    """A clump of ribbon weed; each blade bends more toward its tip, swaying on two shape keys."""
    r = random.Random(seed)
    m = B.CACHE.get("weedm")
    if not m:
        m = B.mat("Weed", color, .45, coat=.2, noise=(5, (.20, .42, .06), .9))
        n = NT(m.node_tree)
        out = next(q for q in m.node_tree.nodes if q.type == "OUTPUT_MATERIAL")
        tl = n("ShaderNodeBsdfTranslucent", {"Color": (.16, .50, .06, 1)})
        n.link(n("ShaderNodeMixShader", {0: .35, 1: B.bsdf(m).outputs[0], 2: tl.outputs[0]}).outputs[0], out.inputs["Surface"])
        B.CACHE["weedm"] = m
    V, F, K = [], [], []
    seg = 16
    for b in range(blades):
        a, d = r.uniform(0, 2 * pi), root_r * r.random()
        hb, w = h * r.uniform(.6, 1.1), r.uniform(.022, .04) * (1 + h * .25)
        lean, la, ph = r.uniform(.05, .35), r.uniform(0, 2 * pi), r.uniform(0, 6)
        f = r.uniform(0, pi)
        base = len(V)
        for i in range(seg + 1):
            k = i / seg
            c = Vector((d * cos(a) + lean * hb * k * k * cos(la), d * sin(a) + lean * hb * k * k * sin(la), hb * k))
            ww = w * (1 - k ** 3) * (.6 + .4 * sin(min(1, k * 3) * pi / 2))
            tw = f + k * 1.2
            for s in (-1, 1):
                V.append(c + Vector((cos(tw), sin(tw), 0)) * ww * s)
                K.append((k, ph))
        for i in range(seg):
            q = base + 2 * i
            F.append((q, q + 1, q + 3, q + 2))
    ob = B.mesh(f"Weed{seed}", V, F, m)
    ob.location = (x, y, z - .03)
    ob.shape_key_add(name="Basis")
    for nm, fn in (("A", sin), ("B", cos)):
        kk = ob.shape_key_add(name=nm)
        kk.slider_min = -2
        kk.data.foreach_set("co", [q for v, (k, ph) in zip(V, K) for q in
                                   (v[0] + sway * h * k ** 1.5 * fn(2.4 * k + ph * .25), v[1] + sway * .4 * h * k ** 1.5 * fn(2.4 * k + ph), v[2])])
    kb = ob.data.shape_keys.key_blocks
    B.track(kb["A"], "value", lambda t: cos(1.5 * t + seed), S, 2)
    B.track(kb["B"], "value", lambda t: -sin(1.5 * t + seed), S, 2)
    return ob


def motes(S, n=90, box=((-3, 3), (-1, 6), (-3, 0)), seed=4, r=(.004, .011), color=(.8, .95, 1), strength=.8):
    """Tiny drifting specks: they give the water depth and show that it is water."""
    rr = random.Random(seed)
    m = B.emission("Mote", color, strength)
    for i in range(n):
        p = Vector(tuple(rr.uniform(*b) for b in box))
        o = B.prim("ico_sphere", f"Mote{i}", m, p, subdivisions=1, radius=rr.uniform(*r))
        o.visible_shadow = o.visible_diffuse = False
        v, ph = Vector((rr.uniform(-.06, .06), 0, rr.uniform(-.05, .03))), rr.uniform(0, 6)
        B.track(o, "location", lambda t, p=p, v=v, ph=ph: p + v * t + Vector((.03 * sin(t + ph), 0, .02 * cos(t * 1.3 + ph))), S, 3)


# ---------- ice ----------
def ice_mat(name="Ice", color=(.80, .94, 1.0), rough=.06, cracks=.6, cloud=.35, scale=1.0, glow=.0, base=.0):
    """Glass with a blue heart, milky clouds and white crack sheets. Shadow rays pass (tinted), so light gets under it."""
    m, n = new_mat(name)
    geo, lp = n("ShaderNodeNewGeometry"), n("ShaderNodeLightPath")
    vec = n("ShaderNodeVectorMath", {0: geo.outputs["Position"], "Scale": scale}, op="SCALE").outputs[0]
    nz = n("ShaderNodeTexNoise", {"Vector": vec, "Scale": 2.2, "Detail": 7, "Roughness": .62})
    wv = n("ShaderNodeVectorMath", {0: nz.outputs["Color"], "Scale": .35}, op="SCALE").outputs[0]
    v2 = n("ShaderNodeVectorMath", {0: vec, 1: wv}, op="ADD").outputs[0]
    cr = None
    for sc, w, g in ((.8, .022, 1.0), (2.1, .012, .5)):
        vo = n("ShaderNodeTexVoronoi", {"Vector": v2, "Scale": sc}, feature="DISTANCE_TO_EDGE")
        q = n.math("MULTIPLY", n.remap(vo.outputs["Distance"], 0, w, 1, 0, True), g)
        cr = q if cr is None else n.math("MAXIMUM", cr, q)
    milk = n.math("MULTIPLY", n.remap(nz.outputs["Fac"], .48, .75, 0, 1, True), cloud)
    k = n.math("MAXIMUM", n.math("MULTIPLY", cr, cracks), milk, True)
    k = n.math("MAXIMUM", k, base)
    bump = n("ShaderNodeBump", {"Height": nz.outputs["Fac"], "Strength": .25, "Distance": .06})
    gl = n("ShaderNodeBsdfPrincipled", {"Base Color": (*color, 1), "Roughness": rough, "IOR": 1.31, "Transmission Weight": 1.0,
                                        "Normal": bump.outputs[0]})
    wh = n("ShaderNodeBsdfPrincipled", {"Base Color": (.86, .95, 1, 1), "Roughness": .5, "Emission Color": (.55, .85, 1, 1), "Emission Strength": glow})
    body = n("ShaderNodeMixShader", {0: k, 1: gl.outputs[0], 2: wh.outputs[0]})
    tr = n("ShaderNodeBsdfTransparent", {"Color": n.mixc(k, tuple(c * .93 for c in color), (.45, .60, .68))})
    mx = n("ShaderNodeMixShader", {0: lp.outputs["Is Shadow Ray"], 1: body.outputs[0], 2: tr.outputs[0]})
    n("ShaderNodeOutputMaterial", {"Surface": mx.outputs[0]})
    return m


def snow_mat(name="Snow"):
    m = B.mat(name, (.88, .93, 1.0), .75, sss=.35, sss_radius=(.6, .8, 1), sss_scale=.10, bump=(26, .35), fast_sss=True)
    return m


def snow_fn(x, y, seed=0):
    p = Vector((x * .30, y * .30, seed * 7.1))
    return .5 * noise.noise(p) + .16 * noise.noise(p * 2.7) + .02 * noise.noise(p * 9)


def pine(x, y, z, h=3.0, seed=0, snow=True):
    """A toy pine: drooping lobed skirts with snow on the upper faces (by normal, in the material)."""
    k = seed % 4
    key = f"pine{k}{snow}"
    if key not in B.CACHE:
        r = random.Random(40 + k)
        V, F = [], []
        tiers, na = 7, 56
        for q in range(tiers):
            zt = .20 + .80 * (q / tiers) ** .92
            rad = .34 * (1 - q / tiers) ** .85 + .035
            hh = .27 * (1 - .45 * q / tiers)
            lobes, ph = 9 + (q * 3 + k) % 4, r.uniform(0, 6)
            base = len(V)
            for i in range(9):
                u = i / 8
                for j in range(na):
                    a = 2 * pi * j / na
                    lob = 1 + .20 * u * cos(lobes * a + ph) + .05 * u * sin(17 * a + ph * 2)
                    rr = rad * (u ** .8) * lob
                    V.append((rr * cos(a), rr * sin(a), zt + hh * (1 - u) - .10 * hh * u * u - .05 * u * (1 - lob)))
            for i in range(8):
                for j in range(na):
                    F.append((base + i * na + j, base + (i + 1) * na + j, base + (i + 1) * na + (j + 1) % na, base + i * na + (j + 1) % na))
        tr = len(V)
        for zz in (0, .4):
            for j in range(12):
                V.append((.035 * cos(j * pi / 6), .035 * sin(j * pi / 6), zz))
        F += [(tr + j, tr + (j + 1) % 12, tr + 12 + (j + 1) % 12, tr + 12 + j) for j in range(12)]
        m = B.CACHE.get(f"pinem{snow}")
        if not m:
            m = B.mat("Pine", (.02, .12, .07), .8)
            n = NT(m.node_tree)
            geo = n("ShaderNodeNewGeometry")
            nzv = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Normal"]}).outputs["Z"]
            ns = n("ShaderNodeTexNoise", {"Vector": geo.outputs["Position"], "Scale": 5.0, "Detail": 4}).outputs["Fac"]
            f = n.remap(n.math("ADD", nzv, n.math("MULTIPLY", ns, .9)), .92, 1.10, 0, 1, True)
            n.link(n.mixc(f, (.018, .11, .075), (.88, .94, 1.0) if snow else (.05, .20, .07)), B.bsdf(m).inputs["Base Color"])
            B.CACHE[f"pinem{snow}"] = m
        o = B.mesh(key, V, F, m)
        B.CACHE[key] = o.data
        bpy.data.objects.remove(o)
    ob = B.link(bpy.data.objects.new(f"Pine{seed}", B.CACHE[key]))
    ob.location, ob.scale, ob.rotation_euler = (x, y, z), (h, h, h), (0, 0, seed * 1.7)
    return ob
