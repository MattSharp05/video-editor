"""Circuit board, radio, desk, computer, gadgets and waves for the keyboard film (see parts.py for units and colours)."""
from parts import *   # noqa: F401,F403
from parts import B, N, M, State, Vector, Matrix, math_, finish, glow, slab, tube, loft, text, rounded, dense, pulse_mat, rrect   # noqa: F401

DESK = -1.95
BOARD = (.030, .012, .034)            # dark aubergine solder mask
COPPER = (.95, .46, .20)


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


def light(target=(0, 0, 0), r=20, key=1.0, fill=1.0, rim=1.0, warm=(1, .80, .62), cool=(.72, .70, 1.0), az=-38):
    """Soft warm key from the back left, pale fill from the front right, a long narrow rim. Scales with r."""
    t = Vector(target)
    q = r * r
    d = lambda a, e: orbit((0, 0, 0), 1, a, e)
    ks = (B.area("Key", t + d(180 + az, 46) * r, t, 13 * key * q, r * .42, warm),
          B.area("Fill", t + d(35, 30) * r, t, 2.2 * fill * q, r * .9, cool),
          B.area("Rim", t + d(118, 24) * r, t, 13 * rim * q, r * .10, (1, .9, .88), size_y=r * .8))
    return ks


def dark_room(k=1.0):
    B.world((.010 * k, .008 * k, .016 * k), 1.0, (.030 * k, .022 * k, .045 * k))


def bokeh(y=60, z=10, n=14, seed=4, spread=34, size=(.8, 1.7), k=1.0, cols=((1, .50, .16), (1, .34, .20), (.75, .25, .60))):
    """Out-of-focus room lights far behind the desk."""
    r = random.Random(seed)
    for i in range(n):
        c = r.choice(cols)
        o = B.prim("uv_sphere", f"Bk{i}", B.emission(f"BkM{i}", c, r.uniform(1.5, 4.5) * k), (r.uniform(-spread, spread), y + r.uniform(-6, 6), z + r.uniform(-3, 22)),
                   radius=r.uniform(*size), segments=64, ring_count=32)
        o.visible_glossy = False
        o.visible_diffuse = False


def desk(size=160, color=(.030, .021, .026)):
    """Dark stained wood with long grain."""
    m = B.mat("DeskM", color, .42, spec=.45)
    nt = m.node_tree
    b = B.bsdf(m)
    tc, mp, nz, wv = N(nt, "TexCoord"), N(nt, "Mapping"), N(nt, "TexNoise"), N(nt, "TexNoise")
    mp.inputs["Scale"].default_value = (.05, .55, 1)
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 1.0, 10, .5
    mx = N(nt, "Mix", data_type="RGBA")
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*[c * .6 for c in color], 1), (*[c * 1.35 for c in color], 1)
    mr = N(nt, "MapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .3, .7
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    nt.links.new(nz.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    rr = N(nt, "MapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = .52, .34
    fine, fm = N(nt, "TexNoise"), N(nt, "Mapping")
    fm.inputs["Scale"].default_value = (.5, 14, 1)
    fine.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], fm.inputs[0]); nt.links.new(fm.outputs[0], fine.inputs["Vector"])
    nt.links.new(math_(nt, "ADD", math_(nt, "MULTIPLY", nz.outputs[0], .6), math_(nt, "MULTIPLY", fine.outputs[0], .4)), mr.inputs["Value"])
    nt.links.new(mr.outputs[0], rr.inputs["Value"]); nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    bp = N(nt, "Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .18, .05
    nt.links.new(mr.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    nt.nodes.remove(wv)
    finish(m, color, clip=False)
    o = B.prim("plane", "Desk", m, (0, 20, DESK), size=size)
    return o


# ---------- waves ----------
class Waves:
    """Radio waves as light: faint round shells in the air, and bands of light that wash over every surface they pass.

    sources: dicts with origin, color, front(t) (how far the first wave has got), gap (distance between waves), k.
    Create before any material is made. `bands(t)` scales the light on surfaces."""

    def __init__(self, S, sources, width=.16, decay=70.0, surf=1.0):
        self.S, self.src = S, sources
        self.groups = []
        for i, s in enumerate(sources):
            g, sock = shared_value(f"Front{i}", -1)
            B.track(sock, "default_value", s["front"], S)
            self.groups.append(g)
        self.width, self.decay, self.surf = width, decay, surf
        State.wash = {"add": self.add}

    def add(self, nt, src):
        geo = N(nt, "NewGeometry")
        for g, s in zip(self.groups, self.src):
            d = N(nt, "VectorMath", operation="DISTANCE")
            nt.links.new(geo.outputs["Position"], d.inputs[0])
            d.inputs[1].default_value = s["origin"]
            dist = d.outputs["Value"]
            back = math_(nt, "SUBTRACT", use_value(nt, g), dist)                      # > 0 once the first wave has passed
            ph = math_(nt, "FRACT", math_(nt, "DIVIDE", back, s["gap"]))
            w = s.get("width", self.width)
            band = math_(nt, "POWER", math_(nt, "SUBTRACT", 1, math_(nt, "DIVIDE", ph, w * 2.2), clamp=True), 1.6)
            n = s.get("count", 99)
            on = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", back, 0), math_(nt, "LESS_THAN", back, n * s["gap"]))
            fall = math_(nt, "EXPONENT", math_(nt, "DIVIDE", dist, -s.get("decay", self.decay)))
            e = N(nt, "Emission")
            e.inputs["Color"].default_value = (*s["color"], 1)
            nt.links.new(math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", band, on), math_(nt, "MULTIPLY", fall, .9 * s.get("k", 1) * self.surf)), e.inputs["Strength"])
            ad = N(nt, "AddShader")
            nt.links.new(src, ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1])
            src = ad.outputs[0]
        return src

    def shells(self, n=6, k=1.0, rim=6.5, fade=60.0, zmin=None):
        """Round shells riding the same fronts."""
        for i, s in enumerate(self.src):
            for j in range(min(n, s.get("count", 99))):
                m = bpy.data.materials.new(f"Shell{i}_{j}")
                m.use_nodes = True
                nt = m.node_tree
                nt.nodes.clear()
                lw, e, tr, ad, o = N(nt, "LayerWeight"), N(nt, "Emission"), N(nt, "BsdfTransparent"), N(nt, "AddShader"), N(nt, "OutputMaterial")
                p = math_(nt, "POWER", lw.outputs["Facing"], rim)
                amp = N(nt, "Value")
                e.inputs["Color"].default_value = (*s["color"], 1)
                nt.links.new(math_(nt, "MULTIPLY", math_(nt, "ADD", p, .004), amp.outputs[0]), e.inputs["Strength"])
                nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs["Surface"])
                ob = B.prim("uv_sphere", f"ShellO{i}_{j}", m, s["origin"], radius=1, segments=128, ring_count=64)
                ob.visible_shadow = False
                ob.visible_glossy = False
                rad = lambda t, s=s, j=j: s["front"](t) - j * s["gap"]
                B.track(ob, "scale", lambda t, rad=rad: (max(.001, rad(t)),) * 3, self.S)
                B.track(amp.outputs[0], "default_value", lambda t, rad=rad, s=s: 1.1 * k * s.get("k", 1) * math.exp(-max(0, rad(t)) / fade) * B.clamp(rad(t) / 1.5), self.S)


# ---------- ones and zeros ----------
def bit_mats():
    return (M("Tile", (.035, .05, .045), .18, coat=.6, clip=False, wash=False), glow("BitOn", GREEN, 5.5, clip=False), glow("BitOff", (.14, .70, .30), 1.0, clip=False))


class Bits:
    """A row of little dark tiles, each with a glowing one or a dim zero. Tiles lie in the root's xz plane, facing -y."""

    def __init__(self, S, bits, size=.5, gap=1.14, loc=(0, 0, 0), rot=(0, 0, 0), show=None, flat=False, parent=None, name="Bits", on=None):
        self.S, self.n = S, len(bits)
        self.root = B.empty(name, loc)
        self.root.rotation_euler = rot
        if parent:
            self.root.parent = parent
        body, m1, m0 = bit_mats()
        if on:
            m1 = on
        self.tiles = []
        for i, b in enumerate(bits):
            e = B.empty(f"{name}{i}", ((i - (self.n - 1) / 2) * size * gap, 0, 0))
            e.parent = self.root
            o = slab(f"{name}T{i}", size, size, -size * .16, size * .16, body, size * .16, size * .05)
            o.parent = e
            o.rotation_euler = (0, 0, 0) if flat else (pi / 2, 0, 0)
            g = {}
            for v in "01":
                q = text(f"{name}G{i}{v}", v, m1 if v == "1" else m0, size * .98, depth=size * .015)
                q.parent = e
                q.location, q.rotation_euler = ((0, 0, size * .175), (0, 0, 0)) if flat else ((0, -size * .175, 0), (pi / 2, 0, 0))
                q.visible_shadow = False
                g[v] = q
            self.tiles.append((e, g))
            val = b if callable(b) else (lambda t, b=b: b)
            for v in "01":
                B.visible(g[v], lambda t, v=v, val=val: str(val(t)) == v, S)
            if show:
                B.track(e, "scale", lambda t, i=i: (max(.001, show(t, i)),) * 3, S)

    def move(self, i, fn):
        B.track(self.tiles[i][0], "location", fn, self.S)


FOUR = "00000100"


# ---------- circuit board ----------
def board_mat(name="BoardM"):
    key = "M:" + name
    if key in B.CACHE:
        return B.CACHE[key]
    m = B.mat(name, BOARD, .34, coat=.35, spec=.5)
    nt = m.node_tree
    b = B.bsdf(m)
    tc, nz = N(nt, "TexCoord"), N(nt, "TexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 60, 3
    bp = N(nt, "Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .10, .004
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    B.CACHE[key] = finish(m, (.10, .05, .10))
    return B.CACHE[key]


def traces(paths, w=.045, z=.004, mat=None, name="Trace"):
    """Flat covered copper tracks: slightly raised ribbons with mitred corners, joined into one mesh."""
    mat = mat or M("TraceM", (.105, .035, .085), .28, metal=.35, coat=.3)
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
            for s, zz in ((-1, -.01), (-.85, z), (.85, z), (1, -.01)):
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
            obs.append(slab("g", L * .42, W_ * .62, .012 + H - .002, .016 + H, glow("LedGlow", AMBER, 18), .03, .001, (0, 0, 0)))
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


def zigzag(x0, y0, w, h, turns):
    """The folded copper line of a printed antenna, starting at its feed (bottom left)."""
    p, step = [(x0, y0 - .42), (x0, y0)], h / turns
    P = [(x0, y0 - .45), (x0, y0)]
    x, y = x0, y0
    for i in range(turns):
        x = x0 + (w if i % 2 == 0 else 0)
        P.append((x, y))
        y += step
        P.append((x, y))
    P.append((x0 + (w if turns % 2 == 0 else 0), y))
    return P


class Radio:
    """Radio module: its own small board, a metal can, and the zig-zag antenna at the end (about 1.6 x 2.6 cm)."""

    def __init__(self, S, loc=(0, 0, 0), run=None, strength=9, base=0.0):
        R = self.root = B.empty("Radio", loc)
        bd = slab("RadioBoard", 1.75, 2.75, .0, .085, M("RadioBoardM", (.012, .014, .020), .35, coat=.4), .05, .012)
        bd.parent = R
        steel = M("CanM", (.62, .61, .62), .26, metal=1.0, bump=(35, .04))
        can = slab("Can", 1.42, 1.42, .085, .30, steel, .07, .035, (0, -.50, 0))
        can.parent = R
        rim = slab("CanLip", 1.50, 1.50, .085, .115, steel, .06, .01, (0, -.50, 0))
        rim.parent = R
        for i in range(9):                                              # solder edges along both sides
            for sx in (-1, 1):
                o = slab("Cast", .13, .14, -.01, .092, M("Pad", GOLD, .25, metal=1.0), .03, .01, (sx * .84, -1.2 + i * .21, 0))
                o.parent = R
        P = [(x, y, .0) for x, y in zigzag(-.64, .46, 1.28, .80, 5)]
        m, head = pulse_mat("AntM", GREEN, strength, .9, base, (1.0, .55, .22), .22)
        pts = dense(rounded([(x, y, .098) for x, y, _ in P], .035, 3), .03)
        self.ant = tube("Antenna", pts, .030, m, 10)
        self.ant.scale = (1, 1, .55)
        self.ant.location = (0, 0, .098 * .45)
        self.ant.parent = R
        self.head = head
        if run:
            B.track(head, "default_value", run, S)
        self.tip = Vector(loc) + Vector((0, .9, .12))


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


# ---------- computer and desk things ----------
class Laptop:
    """A plain laptop, hinge at the origin's y, screen towards -y."""

    def __init__(self, loc=(0, 0, DESK), tilt=14, w=30, yaw=0, glow_k=1.0, keys=True):
        self.root = R = B.empty("Laptop", loc)
        R.rotation_euler = (0, 0, math.radians(yaw))
        al = M("LapM", (.34, .31, .33), .34, metal=.9, bump=(150, .03), clip=False)
        dk = M("LapDark", (.018, .017, .021), .30, clip=False)
        self.w, self.h = w, w * .64
        b = slab("LapBase", w, w * .68, .0, 1.15, al, 1.2, .25, (0, -w * .34, .15))
        b.parent = R
        if keys:
            km = slab("LapKey", w * .064, w * .058, 1.20, 1.42, dk, .22, .06).data
            for o in [o for o in bpy.data.objects if o.data == km]:
                bpy.data.objects.remove(o)
            for i in range(12):
                for j in range(5):
                    o = B.link(bpy.data.objects.new("lk", km))
                    o.location, o.parent = ((i - 5.5) * w * .073, -w * .10 - j * w * .068, .06), R
            pad = slab("Pad", w * .32, w * .19, 1.28, 1.33, M("LapPad", (.27, .245, .26), .25, metal=.8, clip=False), .5, .02, (0, -w * .55, 0))
            pad.parent = R
        self.lid = L = B.empty("Lid", (0, 0, 1.2))
        L.parent = R
        L.rotation_euler = (math.radians(-tilt), 0, 0)
        # lid stands in xz; the screen faces -y
        bk = slab("LidB", w, self.h, -.28, .28, al, 1.2, .16)
        bk.rotation_euler, bk.location, bk.parent = (pi / 2, 0, 0), (0, .25, self.h / 2), L
        bz = slab("Bezel", w - .35, self.h - .35, -.02, .05, dk, 1.0, .02)
        bz.rotation_euler, bz.location, bz.parent = (pi / 2, 0, 0), (0, -.03, self.h / 2), L
        self.sw, self.sh = w - 1.5, self.h - 1.7
        sm = B.emission("ScreenM", (.030, .016, .045), 1.0 * glow_k)
        sc = slab("Screen", self.sw, self.sh, 0, .02, sm, .5, .005)
        sc.rotation_euler, sc.location, sc.parent = (pi / 2, 0, 0), (0, -.085, self.h / 2 + .15), L
        self.face = B.empty("Face", (0, -.115, self.h / 2 + .15))          # xz plane on the screen, facing -y
        self.face.parent = L
        hg = B.prim("cylinder", "Hinge", dk, (0, .12, 1.2), radius=.42, depth=w * .8)
        hg.rotation_euler, hg.parent = (0, pi / 2, 0), R

    def put(self, s, size, x, z, mat, depth=.01):
        o = text("Scr", s, mat, size, (x, -.07 - depth, z), (pi / 2, 0, 0), depth=depth, align="CENTER")
        o.parent = self.face
        o.visible_shadow = False
        return o

    def panel(self, w, h, x, z, mat, y=0.0, r=.4):
        o = slab("Panel", w, h, 0, .02, mat, r, .004)
        o.rotation_euler, o.location, o.parent = (pi / 2, 0, 0), (x, -y, z), self.face
        return o


def mug(loc, color=(.62, .50, .40), s=1.0):
    R = B.empty("Mug", loc)
    R.scale = (s,) * 3
    n = 72
    prof = [(0, 0), (3.3, 0), (3.75, .25), (3.95, 1.0), (4.0, 8.6), (3.9, 8.85), (3.7, 8.85), (3.6, 8.6), (3.5, 1.0), (3.2, .6), (0, .6)]
    vs = [(r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), z) for r, z in prof for j in range(n)]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
    m = M("MugM" + str(color[0]), color, .28, coat=.4, clip=False)
    o = B.mesh("MugB", vs, fs, m)
    o.parent = R
    h = tube("Handle", dense(rounded([(3.8, 0, 7.2), (6.3, 0, 7.2), (6.3, 0, 2.2), (3.75, 0, 2.2)], 2.0, 10), .3), .55, m, 14)
    h.parent = R
    c = B.prim("cylinder", "Coffee", M("CoffeeM", (.05, .018, .008), .12, clip=False), (0, 0, 7.6), radius=3.62, depth=.1, vertices=72)
    c.parent = R
    return R


def plant(loc, s=1.0, seed=2):
    R = B.empty("Plant", loc)
    R.scale = (s,) * 3
    pot = loft("Pot", [[(r * cos(2 * pi * j / 64), r * sin(2 * pi * j / 64), z) for j in range(64)] for r, z in ((3.2, 0), (3.4, .2), (4.2, 6.5), (4.3, 7.0), (4.05, 7.0), (3.9, 6.2))], M("PotM", (.60, .23, .13), .7, clip=False, bump=(8, .15)))
    pot.parent = R
    r = random.Random(seed)
    lm = M("LeafM", (.035, .12, .06), .35, clip=False, coat=.25, noise=(.6, (.06, .17, .08), .8))
    for i in range(16):
        a, ln, up = i * 2.4 + r.uniform(-.3, .3), r.uniform(9, 14), r.uniform(.75, 1.35)
        vs, fs = [], []
        for k in range(17):
            u = k / 16
            x = ln * u * cos(up) * (1 + .4 * u)
            z = 6 + ln * u * sin(up) * (1 - .38 * u * u)
            w = 1.7 * math.sin(pi * min(1, u * 1.02 + .02)) ** .8 * (1 - .3 * u)
            for j in (-1, -.5, 0, .5, 1):
                vs.append((x * cos(a) - j * w * sin(a), x * sin(a) + j * w * cos(a), z + .35 * abs(j) * w * .6))
        fs = [(k * 5 + j, k * 5 + j + 1, k * 5 + 6 + j, k * 5 + 5 + j) for k in range(16) for j in range(4)]
        o = B.mesh("Leaf", vs, fs, lm)
        o.parent = R
        sol = o.modifiers.new("S", "SOLIDIFY")
        sol.thickness = .07
    return R


def earbuds(loc, yaw=0, s=1.0):
    """Open charging case with two buds."""
    R = B.empty("Buds", loc)
    R.rotation_euler, R.scale = (0, 0, math.radians(yaw)), (s,) * 3
    w = M("BudW", (.74, .68, .70), .22, coat=.6, clip=False)
    k = M("BudK", (.03, .03, .035), .4, clip=False)
    a = slab("CaseB", 6.2, 2.6, 0, 3.0, w, 1.25, .6); a.parent = R
    b = slab("CaseIn", 5.4, 1.9, 2.9, 3.03, k, .9, .02); b.parent = R
    lid = slab("CaseL", 6.2, 2.6, 0, 1.7, w, 1.25, .6); lid.parent = R
    lid.location, lid.rotation_euler = (0, 2.4, 3.2), (math.radians(-75), 0, 0)
    g = M("BudTip", (.42, .38, .42), .5, clip=False)
    for sx in (-1, 1):                                                  # standing in the case: stem down, rubber tip to the side
        q = B.prim("uv_sphere", "Bud", w, (sx * 1.25, 0, 5.7), radius=.98, segments=48, ring_count=28); q.scale = (.95, .85, .95); q.parent = R
        st = slab("Stem", .72, .62, 2.4, 5.8, w, .30, .12, (sx * .82, 0, 0)); st.parent = R
        t = B.prim("uv_sphere", "BudT", g, (sx * 2.15, 0, 5.9), radius=.55, segments=32, ring_count=20); t.scale = (.7, 1, 1); t.parent = R
    return R


def watch(loc, yaw=0, s=1.0):
    R = B.empty("Watch", loc)
    R.rotation_euler, R.scale = (0, 0, math.radians(yaw)), (s,) * 3
    st = M("StrapM", (.80, .36, .10), .6, clip=False)
    pts = [(0, 3.0 * cos(a) * 1.0, 2.7 + 2.65 * sin(a)) for a in [2 * pi * i / 48 for i in range(49)]]
    vs, fs = [], []
    for i in range(48):
        a = 2 * pi * i / 48
        for x, q in ((-1.1, 1), (1.1, 1), (1.1, .92), (-1.1, .92)):
            vs.append((x, 3.0 * q * cos(a), 2.7 + 2.7 * q * sin(a)))
    fs = [(i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % 48) * 4 + (j + 1) % 4, ((i + 1) % 48) * 4 + j) for i in range(48) for j in range(4)]
    o = B.mesh("Strap", vs, fs, st, False); o.parent = R
    f = slab("WatchB", 3.5, 4.1, -.45, .45, M("WatchM", (.10, .10, .115), .25, metal=.9, clip=False), .9, .2)
    f.rotation_euler, f.location, f.parent = (math.radians(58), 0, 0), (0, -2.3, 4.5), R
    g = slab("WatchF", 3.0, 3.6, .45, .50, B.emission("WatchScr", (1, .55, .12), .9), .7, .02)
    g.rotation_euler, g.location, g.parent = (math.radians(58), 0, 0), (0, -2.3, 4.5), R
    return R


def speaker(loc, yaw=0, s=1.0):
    R = B.empty("Speaker", loc)
    R.rotation_euler, R.scale = (0, 0, math.radians(yaw)), (s,) * 3
    b = slab("SpkB", 8, 8, 0, 11.5, M("SpkM", (.30, .12, .36), .75, clip=False, wash=False, bump=(30, .5)), 3.9, .7); b.parent = R
    t = slab("SpkT", 6.6, 6.6, 11.4, 11.62, M("SpkTop", (.05, .045, .055), .35, clip=False), 3.2, .08); t.parent = R
    r = B.prim("torus", "SpkR", glow("SpkGlow", (.65, .20, 1.0), 3, clip=False), (0, 0, 11.6), major_radius=2.6, minor_radius=.10, major_segments=64); r.parent = R
    return R
