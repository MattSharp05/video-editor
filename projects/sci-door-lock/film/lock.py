"""The lock. 1 unit = 5 mm. The plug turns about the x axis; the key enters from -x; z is up; the side camera looks from -y.

One colour per part, all film: housing teal, plug gold, bottom pins red, top pins blue, springs lime, key silver with an
orange head, the line mint-white, bolt steel-violet, door violet. Heights of pins are worked out from the key's real
outline (`Key.rest`), so nothing that touches is placed by eye.
"""
from kit import *   # noqa: F401,F403
from kit import B, M, N, glow, hexc, math_

R, LP = 1.27, 5.45                        # plug radius and length
XP = [.98 + .80 * i for i in range(5)]    # pin places along the plug
PR, CR = .285, .31                        # pin and chamber radius
TOP, STEP = .55, .14                      # uncut key height, one step of cut
FLOOR = -.42                              # bottom of the pin holes in the plug
REST = FLOOR - (.21 - .08)                # a bottom pin's tip with no key: its cone sits on the hole's edges, hanging into the slot
CEIL, BTOP = 4.15, 4.62                   # top of the springs' holes, top of the housing
DRV = 1.45                                # top pin length
RIGHT = [2, 3, 1, 5, 2]
WRONG = [2, 5, 1, 3, 2]                  # pin 2 cut too deep (its top pin stays in), pin 4 not deep enough (its bottom pin pokes out)
H = lambda d: TOP - STEP * d              # height of a cut
LEN = [R - H(d) for d in RIGHT]           # bottom pins are made for this key

TEAL, GOLD, RED, BLUE = hexc("#12A99B"), hexc("#FFC72C"), hexc("#FF2E3E"), hexc("#1E63FF")
LIME, SILVER, ORANGE, VIOLET = hexc("#A8E61D"), hexc("#BCC6D6"), hexc("#FF7A1A"), hexc("#7A4DFF")
MINT = hexc("#B9FFE9")


def mats():
    return dict(
        shell=M("Shell", TEAL, .34, .05, grain=(38, .10), coat=.35),
        shellcut=M("ShellCut", hexc("#6FE3D3"), .42, .03, brushed=((1, 1, 14), 5, .22)),
        plug=M("Plug", GOLD, .28, .04, metal=.45, brushed=((.6, 9, 9), 6, .16)),
        plugcut=M("PlugCut", hexc("#FFD36B"), .36, .03, metal=.35, brushed=((1, 1, 14), 5, .20)),
        red=M("RedPin", RED, .22, .03, metal=.25, coat=.6), blue=M("BluePin", BLUE, .22, .03, metal=.25, coat=.6),
        spring=M("Spring", LIME, .22, 0, metal=.35, coat=.5), key=M("KeyM", SILVER, .24, .022, metal=.65, brushed=((.5, 10, 10), 7, .10)),
        keycut=M("KeyCut", hexc("#FFFFFF"), .18, .022, metal=.6), head=M("KeyHead", ORANGE, .32, .06, coat=.5, grain=(60, .05)),
        wrong=M("WrongHead", hexc("#6E7788"), .32, .06, coat=.5, grain=(60, .05)), twin=M("TwinHead", hexc("#2FB7E8"), .32, .06, coat=.5, grain=(60, .05)), steel=M("Steel", hexc("#C9D2E0"), .28, .03, metal=.9))


# ---------- solids ----------
def prism(name, pts, axis, a, b, mat):
    """Outline (u, v) pulled along an axis. x: (y, z) outline; y: (x, z) outline."""
    f = (lambda p, s: (s, p[0], p[1])) if axis == "x" else (lambda p, s: (p[0], s, p[1]))
    n = len(pts)
    vs = [f(p, a) for p in pts] + [f(p, b) for p in pts]
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    ob = B.mesh(name, vs, fs, mat, False)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    return ob


def circ(r, n=96, c=(0, 0)):
    return [(c[0] + r * cos(2 * pi * i / n), c[1] + r * sin(2 * pi * i / n)) for i in range(n)]


def cylz(name, r, z0, z1, x=0, y=0, mat=None, n=64):
    return B.prim("cylinder", name, mat, (x, y, (z0 + z1) / 2), radius=r, depth=z1 - z0, vertices=n)


def box(name, x0, x1, y0, y1, z0, z1, mat=None):
    return prism(name, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "x", x0, x1, mat)


def bake(ob, angle=35):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = me
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(angle))
    return ob


def carve(ob, cutters, live=()):
    """Subtract solids. Each cutter's own material is kept on the face it leaves. live: cutters that move (kept as modifiers)."""
    for c in list(cutters) + list(live):
        m = ob.modifiers.new("Cut", "BOOLEAN")
        m.operation, m.object, m.solver = "DIFFERENCE", c, "EXACT"
        m.material_mode = "TRANSFER"
        c.hide_render = True
        c.display_type = "WIRE"
        if c in live:
            continue
        bpy.context.view_layer.objects.active = ob
        bake(ob)
    return ob


def keyway(d=0.0):
    """The zig-zag slot, seen from the front (y, z). d shrinks it: the key is the same shape, a little smaller."""
    w = .21 - d
    return [(-w, -1.4), (w, -1.4), (w, -.72 + d), (w - .16, -.60 + d * .5), (w - .16, -.28 - d * .5), (w, -.16 - d), (w, .70), (-w, .70)]


class Key:
    """The key: an outline with five flat-bottomed cuts. `h(x)` is its top edge at x when fully in."""
    TIP, STOP = 5.05, -.36          # long enough that the tip ramp ends before cut 5's pin (contact check, draft)

    def __init__(self, cuts, head="head", name="Key", parent=None, detail=True):
        self.cuts = cuts
        mt = mats()
        xs = [self.STOP + i * .01 for i in range(int((self.TIP - self.STOP) / .01) + 1)]
        raw = [(x, self.h(x)) for x in xs]
        pts = [raw[0]]                                     # keep only the corners
        for a, b, c in zip(raw, raw[1:], raw[2:]):
            if abs((b[1] - a[1]) - (c[1] - b[1])) > 1e-5:
                pts.append(b)
        pts.append(raw[-1])
        low = -1.02
        out = [(self.STOP, low)] + [(self.TIP - .42, low), (self.TIP, low + .42)] + [(x, z) for x, z in pts[::-1] if z > low + .42 or x < self.TIP - .01]
        self.root = B.empty(name)
        if parent:
            self.root.parent = parent
        bl = prism(name + "Blade", out, "y", -.185, .185, mt["key"])
        groove = box("KG", self.STOP + .02, 9, .045, 1, -.62, -.26, mt["key"])
        carve(bl, [groove])
        bpy.data.objects.remove(groove)
        self.blade = bl
        # shoulder and head
        sh = prism(name + "Neck", [(-.90, -1.35), (self.STOP, -1.35), (self.STOP, .95), (-.90, .95)], "y", -.185, .185, mt["key"])
        o = [(-2.55 + 1.95 * cos(a) * (1.0 if cos(a) < 0 else .93), -.2 + 1.85 * sin(a)) for a in [2 * pi * i / 96 for i in range(96)]]
        hd = prism(name + "Head", o, "y", -.36, .36, mt[head])
        hole = prism("KH", circ(.46, 48, (-3.62, -.2)), "y", -2, 2, mt[head])
        dip = prism("KD", [(-2.35 + 1.15 * cos(2 * pi * i / 64), -.2 + 1.15 * sin(2 * pi * i / 64)) for i in range(64)], "y", -2, -.27, mt[head])
        carve(hd, [hole, dip])
        for q in (hole, dip):
            bpy.data.objects.remove(q)
        B.bevel(hd, .07, 4, 40)
        self.head = hd
        for q in (bl, sh, hd):
            q.parent = self.root
        self.parts = [bl, sh, hd]

    def h(self, x):
        """Top edge at x (key fully in)."""
        z = TOP
        for c, x0 in zip(self.cuts, XP):
            z = min(z, H(c) + max(0, abs(x - x0) - .11) * 1.0)
        return min(z, -.62 + (self.TIP - x) * 2.0) if x <= self.TIP + .05 else -9

    def rest(self, i, out=0.0):
        """Height of bottom pin i's tip when the key is pulled out by `out`: the highest place its cone touches."""
        z = REST
        for k in range(-28, 29):
            u = k * .01
            z = max(z, self.h(XP[i] + out + u) - max(0, abs(u) - .08) * 1.0)
        return z

    def slide(self, fn, S):
        """fn(t): how far out the key is (0 = home)."""
        B.track(self.root, "location", lambda t: (-fn(t), 0, 0), S)


def pin_bottom(name, L, mat):
    """Bottom pin: origin at its tip. A cone that fits the key's cuts, a straight side, a slightly rounded top."""
    pr = [(.0, 0), (.08, 0), (PR, PR - .08), (PR, L - .05), (PR - .015, L - .015), (PR - .05, L), (0, L)]
    return lathe(name, pr, mat)


def lathe(name, pr, mat, n=56, axis="z"):
    vs, fs = [], []
    for r, z in pr:
        for j in range(n):
            a = 2 * pi * (j + .37) / n
            vs.append((max(r, 1e-4) * cos(a), max(r, 1e-4) * sin(a), z) if axis == "z" else (z, max(r, 1e-4) * cos(a), max(r, 1e-4) * sin(a)))
    for i in range(len(pr) - 1):
        fs += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    ob = B.mesh(name, vs, fs, mat)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    ob.data.set_sharp_from_angle(angle=math.radians(38))
    return ob


def pin_top(name, mat):
    """Top pin: origin at its lower face. A shallow waist-free drum with rounded ends and a nub that seats the spring."""
    L = DRV
    return lathe(name, [(0, 0), (PR - .05, 0), (PR - .015, .015), (PR, .05), (PR, L - .05), (PR - .015, L - .015), (PR - .05, L), (.12, L), (.12, L + .09), (0, L + .10)], mat)


def coil(name, mat, turns=6.5, r=.205, w=.055, n=22, m=10):
    """Spring of unit height along z with flat ends; scaled in z by shape keys so the wire stays round."""
    def build(h):
        pts, k = [], int(turns * n)
        for i in range(k + 1):
            u = i / k
            a = 2 * pi * turns * u
            e = min(1, u * turns / 1.0, (1 - u) * turns / 1.0)                      # the closing turn at each end
            zz = w + (h - 2 * w) * u if h > 2 * w else w
            pts.append((r * cos(a), r * sin(a), zz))
        return pts
    return build, r, w, n, m


class Spring:
    """A real coil between z0(t) and a fixed top: rebuilt as a shape key pair (short, long), blended to the exact length."""

    def __init__(self, S, name, mat, x, bottom, top=CEIL, parent=None, off=None):
        build, *_ = coil(name, mat)
        a, b = .55, 3.0
        w = .055
        o1 = tube(name, build(b), w, mat, 10)
        o2 = tube(name + "s", build(a), w, mat, 10)
        o1.shape_key_add(name="Basis")
        k = o1.shape_key_add(name="Short")
        co = [c for v in o2.data.vertices for c in v.co]
        k.data.foreach_set("co", co)
        bpy.data.objects.remove(o2)
        o1.location.x = x
        if parent:
            o1.parent = parent
        self.ob = o1
        ln = lambda t: top - bottom(t)
        if S:
            k.slider_min, k.slider_max = -1, 2
            B.track(k, "value", lambda t: (b - ln(t)) / (b - a), S)
            off = off or (lambda t: (0, 0, 0))
            B.track(o1, "location", lambda t: Vector((x, 0, bottom(t))) + Vector(off(t)) * Vector((1, 1, 0)), S)
        else:
            k.value = (b - ln(0)) / (b - a); o1.location = (x, 0, bottom(0))


def shell_outline(bw=.78, r=1.98, top=BTOP):
    """Round body with the pin tower on top (y, z)."""
    a0 = math.asin(bw / r)
    pts = [(r * sin(a), r * cos(a)) for a in [a0 + (2 * pi - 2 * a0) * i / 110 for i in range(111)]]
    c = .28
    arc = lambda s, k: (s * (bw - c + c * sin(k)), top - c + c * cos(k))
    tl = [arc(-1, pi / 2 * (1 - i / 8)) for i in range(9)]
    tr = [arc(1, pi / 2 * i / 8) for i in range(9)]
    return pts + tl + tr


class Lock:
    """cut: 'y' (side view: the near half is gone), ('x', i) (end view at pin i), None (closed), or a live cutter object.
    key(t) out distance; turn(t) degrees; gaps etc. follow. lift(t, i): overrides a pin's tip height."""

    def __init__(self, S, key=None, out=None, turn=None, cut="y", lift=None, parent=None, pins=True, shell=True, springs=True, only=None, keywhole=True, plugcut=True, fly=None, bluez=None):
        mt = self.mt = mats()
        self.S = S
        self.root = B.empty("Lock")
        if parent:
            self.root.parent = parent
        self.turner = B.empty("Turner"); self.turner.parent = self.root
        self.turn = turn or (lambda t: 0)
        B.track(self.turner, "rotation_euler", lambda t: (math.radians(self.turn(t)), 0, 0), S)
        self.key = key
        self.out = out or (lambda t: 0)
        if key:
            key.root.parent = self.turner
            key.slide(self.out, S)
        self.fly = fly or (lambda t, i, k: (0, 0, 0))
        self.bz = bluez
        self.tip = lift or ((lambda t, i: key.rest(i, self.out(t))) if key else (lambda t, i: REST))
        cutters = []
        xi = None
        if cut == "y":
            big = lambda m: box("CutBox", -9, 19, -9, 0, -9, 9, m)
        elif isinstance(cut, tuple):
            xi = XP[cut[1]]
            big = lambda m: box("CutBox", -9, xi, -9, 9, -9, 9, m)
        else:
            big = None
        live = callable(cut) and not isinstance(cut, tuple)
        # housing
        self.shell = None
        if shell:
            sh = prism("ShellO", shell_outline(), "x", 0, LP, mt["shell"])
            cs = [prism("Bore", circ(R + .015), "x", -1, 9, mt["shell"])] + [cylz("Ch", CR, .8, CEIL, x, mat=mt["shell"]) for x in XP]
            if big:
                cs.append(big(mt["shellcut"]))
            carve(sh, cs, [cut(mt["shellcut"])] if live else ())
            for c in cs:
                bpy.data.objects.remove(c)
            sh.parent = self.root
            self.shell = sh
        # plug: front lip, body, keyway, pin holes
        pr = [(0, -.36), (1.50, -.36), (1.56, -.30), (1.56, -.04), (1.52, 0), (R, 0), (R, LP + .12), (R - .05, LP + .17), (0, LP + .17)]
        pl = lathe("PlugO", pr, mt["plug"], 128, "x")
        cs = [prism("Way", keyway(), "x", -2, LP - .25, mt["plugcut"])] + [cylz("Ph", CR, FLOOR, 3, x, mat=mt["plug"]) for x in XP]
        dish = lathe("Dish", [(0, -1), (1.02, -1), (1.02, -.345), (.94, -.30), (0, -.30)], mt["plug"], 96, "x")
        cs.append(dish)
        if big and plugcut:
            cs.append(big(mt["plugcut"]))
        carve(pl, cs, [cut(mt["plugcut"])] if live and plugcut else ())
        for c in cs:
            bpy.data.objects.remove(c)
        pl.parent = self.turner
        self.plug = pl
        if xi is not None and key:
            for q in list(key.parts):
                if q is key.blade:
                    c = box("CutK", -9, xi, -9, 9, -9, 9, mt["keycut"])
                    c.location = (0, 0, 0)
                    carve(q, [c]); bpy.data.objects.remove(c)
                else:
                    q.hide_render = True
        # pins and springs
        self.red, self.blue, self.springs = [], [], []
        if pins:
            for i, x in enumerate(XP):
                if (only is not None and i not in only) or (xi is not None and x < xi - .01):
                    self.red.append(None); self.blue.append(None); continue
                r_, b_ = pin_bottom(f"Red{i}", LEN[i], mt["red"]), pin_top(f"Blue{i}", mt["blue"])
                r_.parent, b_.parent = self.turner, self.root
                B.track(r_, "location", lambda t, i=i, x=x: Vector((x, 0, self.tip(t, i))) + Vector(self.fly(t, i, 'red')), S)
                B.track(b_, "location", lambda t, i=i, x=x: Vector((x, 0, self.blue_z(t, i))) + Vector(self.fly(t, i, 'blue')), S)
                self.red.append(r_); self.blue.append(b_)
                if springs:
                    self.springs.append(Spring(S, f"Spr{i}", mt["spring"], x, lambda t, i=i: self.blue_z(t, i) + self.fly(t, i, 'blue')[2] + DRV, parent=self.root, off=lambda t, i=i: self.fly(t, i, 'spring')))

    def blue_z(self, t, i):
        if self.bz:
            return self.bz(t, i)
        z = self.tip(t, i) + LEN[i]
        a = abs(self.turn(t))
        return z if a < .6 else max(z if a < 8 else 0, R)           # once the plug has turned, the top pin stands on the plug

    def line(self, t0=None, color=MINT, k=6, y=-.32, w=.06, x0=.35, x1=LP - .2):
        """The glowing line where plug meets housing."""
        m = glow("LineG", color, k)
        o = box("Line", x0, x1, y - w * .5, y + w * .5, R - w / 2, R + w / 2, m)
        o.parent = self.root
        o.visible_shadow = False
        return o, strength_of(m)


# ---------- light and backdrop ----------
def studio(c1="#FFC48A", c2="#FF8F5A", strength=.9):
    """Bright coloured room: light from everywhere, a big soft wall behind."""
    B.world(hexc(c1), strength, hexc(c2))


def lights(target=(2.7, 0, 1.5), r=12, key=1.0, fill=1.0, rim=1.0, az=-35):
    t = Vector(target)
    q = r * r
    d = lambda a, e: orbit((0, 0, 0), 1, a, e)
    k = B.area("Key", t + d(az, 50) * r, t, 11 * key * q, r * .55, (1, .95, .88))
    f = B.area("Fill", t + d(az + 85, 18) * r, t, 3.5 * fill * q, r * .9, (.86, .93, 1))
    m = B.area("Rim", t + d(180 + az * .5, 42) * r, t, 11 * rim * q, r * .16, (1, .98, .94), size_y=r * .9)
    return k, f, m


def hl(mat, fn, S, color=None, k=1.0):
    """Light a part up from inside: fn(t) 0..1."""
    b = B.bsdf(mat)
    b.inputs["Emission Color"].default_value = (*(color or b.inputs["Base Color"].default_value[:3]), 1)
    B.track(b.inputs["Emission Strength"], "default_value", lambda t: k * fn(t), S)
