"""Models for the iPhone camera film. 1 unit = 1 mm unless a scene says otherwise.

Colour language (one colour per part, all film): duck yellow; phone and its body purple; sapphire cover pale ice;
lenses clear aqua glass in a teal barrel; coil copper (glows gold when it carries power); magnets hot pink; springs
silver; chip lilac with a silver light-catching face; buckets white; bits of electricity gold; windows red, green, blue;
light from the duck's head yellow, from the grass green. No black sets: every place has a bright sky or studio sweep.
"""
import json
from math import sin, cos, pi

from kit import *   # noqa: F401,F403
from kit import B, N, M, State, Vector, Matrix, math_, finish, glow, slab, tube, loft, text, rounded, dense, rrect, finger   # noqa: F401
import optics as O

HERE = os.path.dirname(os.path.abspath(__file__))
YELLOW, GRASS = (1.0, .80, .06), (.20, .85, .12)
PURPLE = (.30, .13, .62)
TEAL = (.0, .52, .52)
COPPER = (.95, .42, .18)
PINK = (1.0, .07, .42)
LILAC = (.62, .46, .95)
GOLD = (1.0, .66, .16)
RED, GREEN, BLUE = (1.0, .04, .03), (.10, 1.0, .12), (.06, .22, 1.0)
MINT = (.70, .95, .85)
TEX = os.path.join(HERE, "tex")


# ---------- light, camera, sets ----------
def orbit(c, r, a, el):
    a, el = math.radians(a), math.radians(el)
    return Vector((c[0] + r * sin(a) * cos(el), c[1] - r * cos(a) * cos(el), c[2] + r * sin(el)))


def cam(S, fn, lens=50, fstop=None, focus=None, win=0.0, wout=0.0, shift=-.06):
    """fn(t) -> (location, target[, lens[, roll]]); win / wout: a whip in over the first 0.13 s / out over the last 0.11 s (radians)."""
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
        v = Quaternion((0, 0, 1), a) @ (tgt - loc)
        return (loc, loc + v) + tuple(r[2:])
    c = B.camera(f, S, lens, fstop, focus)
    c.data.shift_y = shift
    return c


def light(target=(0, 0, 0), r=20, key=1.0, fill=1.0, rim=1.0, warm=(1, .88, .72), cool=(.75, .85, 1.0), az=-40):
    """Bright soft key from the front left, a big pale fill, a narrow rim. Power scales with r^2."""
    t = Vector(target)
    q = r * r
    d = lambda a, e: orbit((0, 0, 0), 1, a, e)
    return (B.area("Key", t + d(az, 42) * r, t, 16 * key * q, r * .6, warm),
            B.area("Fill", t + d(70, 20) * r, t, 6 * fill * q, r * 1.1, cool),
            B.area("Rim", t + d(160, 30) * r, t, 14 * rim * q, r * .15, (1, .95, .92), size_y=r * .9))


def studio(bottom=(.30, .62, 1.0), top=(1.0, .62, .84), k=1.25):
    """Bright sweep for the inside views: a soft sky-to-lilac gradient (never black)."""
    B.world(tuple(c * k for c in bottom), 1.0, tuple(c * k for c in top))


# ---------- materials ----------
def glass(name="LensGlass", tint=(.80, 1.0, .96), ior=1.54, rough=.02):
    key = "M:" + name
    if key not in B.CACHE:
        m = B.mat(name, tint, rough, trans=1.0, ior=ior, spec=.5)
        B.CACHE[key] = m
    return B.CACHE[key]


def image_mat(name, path, k=1.0, extend=True, base=None, rough=.35):
    """An image as glowing paint (k) over an optional base colour."""
    key = f"M:{name}"
    if key in B.CACHE:
        return B.CACHE[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    im = N(nt, "TexImage")
    im.image = bpy.data.images.load(path, check_existing=True)
    im.extension = "EXTEND" if extend else "REPEAT"
    im.interpolation = "Cubic"
    nt.links.new(im.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = k
    b.inputs["Base Color"].default_value = (*(base or (0.02, 0.02, 0.02)), 1)
    b.inputs["Roughness"].default_value = rough
    B.CACHE[key] = m
    return m


# ---------- revolved shapes ----------
def revolve(name, prof, mat, half=False, steps=96, smooth=True, z_off=0.0):
    """prof: closed list of (r, z) points, counter-clockwise in the r-z plane. Revolved about z. half=True keeps x>=... the
    half facing away from -y (y >= 0) and closes the cut with flat faces, so the inside can be filmed from -y."""
    n = len(prof)
    a0, a1 = (0.0, pi) if half else (0.0, 2 * pi)
    k = steps // 2 if half else steps
    rings = k + 1 if half else k
    vs, fs = [], []
    for i in range(rings):
        a = a0 + (a1 - a0) * i / k
        for r, z in prof:
            vs.append((r * cos(a), r * sin(a), z + z_off))
    for i in range(rings - 1 if half else rings):
        i2 = (i + 1) % rings
        for j in range(n):
            j2 = (j + 1) % n
            fs.append((i * n + j, i * n + j2, i2 * n + j2, i2 * n + j))
    ob = B.mesh(name, vs, fs, mat, smooth)
    if half:                                            # cap both ends of the half with the profile polygon
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        for base in (0, (rings - 1) * n):
            try:
                f = bm.faces.new([bm.verts[base + j] for j in range(n)])
                f.smooth = False
            except ValueError:
                pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
    else:
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    if smooth:
        ob.data.set_sharp_from_angle(angle=math.radians(40)) if hasattr(ob.data, "set_sharp_from_angle") else None
    return ob


def lens_profile(e, shift=0.0, nr=28):
    """Closed r-z outline of one element: front surface, flat flange edge, back surface."""
    zf, t, c1, c2, a1, a2, cl, ro, ni = e
    front = [(ro * i / nr, zf + shift - O.sag(c1, a1, min(cl, ro * i / nr)) - (0 if ro * i / nr <= cl else 0)) for i in range(nr + 1)]
    back = [(ro * i / nr, zf - t + shift - O.sag(c2, a2, min(cl, ro * i / nr))) for i in range(nr + 1)]
    # past the clear opening the element turns into a flat ring (the flange that sits on the barrel's steps)
    fz, bz = front[-1][1], back[-1][1]
    mid = (fz + bz) / 2
    th = max(.18, min(.35, (fz - bz) * .8))
    flange_f = [(r, max(z, mid + th / 2) if r > cl else z) for r, z in front]
    flange_b = [(r, min(z, mid - th / 2) if r > cl else z) for r, z in back]
    ring = [(1e-4, flange_b[0][1])] + flange_b[1:] + list(reversed(flange_f[1:])) + [(1e-4, flange_f[0][1])]
    return ring


# ---------- the camera module (mm; optical axis z; sensor face at z = 0) ----------
class Module:
    """A phone main camera, built from the parts the film names. half=True cuts it open (y < 0 removed).
    lift(t) -> exploded offsets per layer; shift(t) -> how far the lens stack has moved (mm, + = away from the chip)."""
    LAYERS = ("flex", "chip", "ir", "base", "magnets", "coil", "barrel", "spring", "can", "cover")

    def __init__(self, S, half=False, parent=None, explode=None, shift=None, image=None, parts=None, cover=True, can=True, glow_coil=None, glow_part=None):
        self.S, self.half, self.exploded = S, half, bool(explode)
        self.root = B.empty("Module")
        if parent:
            self.root.parent = parent
        self.L = {}
        parts = parts or self.LAYERS
        for nm in self.LAYERS:
            e = B.empty("L_" + nm)
            e.parent = self.root
            self.L[nm] = e
        if explode:
            for i, nm in enumerate(self.LAYERS):
                B.track(self.L[nm], "location", lambda t, nm=nm: (0, 0, explode(t, nm)), S)
        self.moving = B.empty("LensMove")
        self.moving.parent = self.L["barrel"]
        if shift:
            B.track(self.moving, "location", lambda t: (0, 0, shift(t)), S)
        hl = glow_part or (lambda t, nm: 0.0)
        self.hl = hl
        if "chip" in parts: self.chip(image)
        if "flex" in parts: self.flex()
        if "ir" in parts: self.ir()
        if "base" in parts: self.base()
        if "magnets" in parts: self.magnets()
        if "coil" in parts: self.coil(glow_coil)
        if "barrel" in parts: self.barrel()
        if "spring" in parts: self.spring()
        if "can" in parts and can: self.can()
        if "cover" in parts and cover: self.cover()

    def rim(self, name, ob, color, layer):
        """A glow that lights a part when its name is said (meaning: 'this one')."""
        m = ob.active_material
        b = m.node_tree.nodes.get("Principled BSDF")
        if b is None:
            return
        b.inputs["Emission Color"].default_value = (*[min(1, c * 1.2 + .15) for c in color], 1)
        B.track(b.inputs["Emission Strength"], "default_value", lambda t: .9 * self.hl(t, layer), self.S)

    def own(self, name, color, rough=.4, **kw):
        """A material only this layer uses (so its highlight lights it alone)."""
        return B.mat(name, color, rough, **kw)

    # -- the chip
    def chip(self, image):
        P = self.L["chip"]
        pk = slab("Package", 13.0, 11.2, -1.05, -.22, self.own("PkgM", LILAC, .38, coat=.4), .5, .08)
        pk.parent = P
        self.rim("Package", pk, LILAC, "chip")
        die = slab("Die", 10.4, 8.0, -.22, -.02, B.mat("DieM", (.55, .55, .62), .22, metal=.85, noise=(40, (.62, .52, .78), .6)), .12, .03)
        die.parent = P
        face = B.prim("plane", "DieFace", None, (0, 0, -.015), size=1)
        face.scale = (9.8, 7.4, 1)
        face.parent = P
        self.face = face
        if image:
            face.data.materials.append(image)
        else:
            face.data.materials.append(B.mat("FaceM", (.62, .60, .72), .18, metal=.6, noise=(140, (.70, .55, .85), .5), bump=(220, .08)))
        gm = B.mat("BondM", (1.0, .72, .30), .22, metal=1.0)
        for side in (-1, 1):                                             # gold wire bonds along the long edges
            for i in range(26):
                x = -4.6 + 9.2 * i / 25
                a, b = Vector((x, side * 3.85, -.03)), Vector((x, side * 5.05, -.22))
                m = (a + b) / 2 + Vector((0, 0, .32))
                pts = [a.lerp(m, k / 6) if k <= 6 else m.lerp(b, (k - 6) / 6) for k in range(13)]
                pts = [a * (1 - u) ** 2 + m * 2 * u * (1 - u) + b * u * u for u in [k / 12 for k in range(13)]]
                w = tube("Bond", pts, .022, gm, 6)
                w.parent = P
                pad = slab("Pad", .22, .34, -.23, -.20, gm, .03, .01, (x, side * 5.05, 0))
                pad.parent = P

    def flex(self):
        P = self.L["flex"]
        fm = self.own("FlexM", (1.0, .45, .05), .35, coat=.3)
        f = slab("Flex", 14.5, 13.2, -1.45, -1.12, fm, .8, .05)
        f.parent = P
        t = slab("FlexTail", 6.0, 18.0, -1.42, -1.15, fm, .6, .05, (2.5, -14.5, 0))
        t.parent = P
        for i in range(9):
            c = B.prim("cylinder", "Cap", B.mat("CapM", (.80, .62, .40), .4), (-5.6 + i * 1.4, -6.1, -1.05), radius=.28, depth=.3, vertices=16)
            c.rotation_euler = (0, pi / 2, 0)
            c.parent = P

    def ir(self):
        P = self.L["ir"]
        g = slab("IR", 9.2, 7.8, .70, .91, glass("IRGlass", (.80, .92, 1.0), 1.52), .3, .03)
        g.parent = P
        fr = self.frame("IRFrame", 11.0, 9.6, 9.2, 7.8, .62, .99, self.own("BaseM", MINT, .45))
        fr.parent = P

    def frame(self, name, ow, od, iw, idp, z0, z1, mat):
        """A rectangular frame (closed solid) as one mesh: outer rounded box minus an inner opening."""
        L = []
        o, i = rrect(ow, od, .5, 6, 4), rrect(iw, idp, .3, 6, 4)
        vs = [(x, y, z0) for x, y in o] + [(x, y, z1) for x, y in o] + [(x, y, z1) for x, y in i] + [(x, y, z0) for x, y in i]
        n = len(o)
        fs = []
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
            for j in range(n):
                k = (j + 1) % n
                fs.append((a * n + j, a * n + k, b * n + k, b * n + j))
        ob = B.mesh(name, vs, fs, mat, False)
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
        return ob

    def base(self):
        P = self.L["base"]
        b = self.frame("Base", 13.4, 13.4, 9.6, 9.6, 1.0, 1.6, self.own("BaseM", MINT, .45))
        b.parent = P
        if self.half:
            self.halve(b)

    def magnets(self):
        P = self.L["magnets"]
        mm = self.own("MagM", PINK, .32, coat=.6)
        self.mags = []
        for i, (x, y, w, d) in enumerate(((5.95, 0, 1.1, 7.0), (-5.95, 0, 1.1, 7.0), (0, 5.95, 7.0, 1.1), (0, -5.95, 7.0, 1.1))):
            if self.half and y < -1:
                continue
            if self.half and y == 0:
                y, d = 1.75, 3.5                                   # cut in half with everything else
            m = slab(f"Magnet{i}", w, d, 2.0, 5.6, mm, .12, .06, (x, y, 0))
            m.parent = P
            self.mags.append(m)
        self.rim("Magnet0", self.mags[0], PINK, "motor")

    def coil(self, glow_coil):
        """Copper wire wound round the lens carrier: a real helix of 22 turns, plus the carrier it sits on."""
        P = self.moving
        car = revolve("Carrier", [(4.25, 1.9), (4.75, 1.9), (4.75, 5.9), (4.25, 5.9)], self.own("CarM", MINT, .45), self.half)
        car.parent = P
        cm = B.mat("CoilM", COPPER, .28, metal=1.0)
        b = B.bsdf(cm)
        b.inputs["Emission Color"].default_value = (1.0, .42, .08, 1)
        self.coil_glow = b.inputs["Emission Strength"]
        if glow_coil:
            B.track(self.coil_glow, "default_value", lambda t: .9 * glow_coil(t), self.S)
        # 66 turns (22 per layer, 3 layers) packed into a band: the winding shows as fine grooves, one per turn
        nt = cm.node_tree
        tc, sz = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sz.inputs[0])
        from kit import math_ as _m
        groove = _m(nt, "ABSOLUTE", _m(nt, "SINE", _m(nt, "MULTIPLY", sz.outputs["Z"], pi * 22 / 3.0)))
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = .03
        nt.links.new(groove, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        w = revolve("Coil", [(4.86, 2.4), (5.32, 2.4), (5.36, 2.5), (5.36, 5.3), (5.32, 5.4), (4.86, 5.4)], cm, self.half, 160, smooth=True)
        w.parent = P
        self.coil_obj = cm
        self.hl_coil = b

    def barrel(self):
        """The teal barrel with seven lenses held on steps, and thin violet spacer rings between them."""
        P = self.moving
        bm_ = self.own("BarrelM", TEAL, .35, coat=.5)
        els = O.ELEMENTS
        prof = [(4.05, .9), (4.25, .9), (4.25, 7.0), (3.2, 7.0), (2.35, 6.82), (2.25, 6.55)]
        steps = []
        for e in els:                                                    # the inside wall steps out under each element
            zf, t, *_r, cl, ro, ni = e
            steps.append((ro + .02, zf - t / 2))
        inner = [(2.25, 6.55)]
        for (ro, zm) in steps:
            inner += [(ro + .02, min(inner[-1][1], zm + .3)), (ro + .02, zm - .35)]
        inner += [(4.05, .9)]
        prof = [(4.05, .9), (4.25, .9), (4.25, 7.0), (3.2, 7.0), (2.35, 6.82)] + inner[:-1]
        bar = revolve("Barrel", prof, bm_, self.half, 128, smooth=False)
        bar.parent = P
        self.barrel_obj = bar
        self.rim("Barrel", bar, TEAL, "lenses")
        self.lenses = []
        for i, e in enumerate(els):
            g = glass(f"Lens{i}", (.86, 1.0, .97), O.N_PLASTIC[e[8]])
            ob = revolve(f"Lens{i}", lens_profile(e), g, self.half, 128)
            ob.parent = P
            self.lenses.append(ob)
        sp = self.own("SpacerM", (.42, .30, .72), .5)
        for a, b in zip(els, els[1:]):
            z0, z1 = b[0] - .02, a[0] - a[1] + .02
            ro = max(a[7], b[7])
            if z1 - z0 > .05:
                s = revolve("Spacer", [(ro - .55, z0), (ro, z0), (ro, z0 + .06), (ro - .55, z0 + .06)], sp, self.half, 96, smooth=False)
                s.parent = P

    def spring(self):
        """The flat leaf spring that holds the lens carrier: a thin ring with zigzag arms to the frame corners."""
        P = self.L["spring"] if self.exploded else self.moving      # it rides on the carrier's top (measured: carrier top z 5.9)
        sm = B.mat("SpringM", (.88, .90, .95), .18, metal=1.0)
        r = revolve("SpringRing", [(4.3, 5.90), (5.0, 5.90), (5.0, 5.97), (4.3, 5.97)], sm, self.half, 96, smooth=False)
        r.parent = P
        for q in range(4):
            a = pi / 4 + q * pi / 2
            if self.half and sin(a) < 0:
                continue
            pts = []
            for i in range(31):
                u = i / 30
                rr = 5.0 + 3.2 * u
                aa = a + .35 * sin(u * pi * 3) * (1 - u)
                pts.append((rr * cos(aa), rr * sin(aa), 5.935))
            w = tube("SpringArm", pts, .09, sm, 6)
            w.parent = P

    def can(self):
        P = self.L["can"]
        cm = B.mat("CanM", (.92, .93, .97), .22, metal=1.0)
        top = self.frame("CanTop", 13.6, 13.6, 8.6, 8.6, 6.3, 6.5, cm)
        top.parent = P
        for x, y, w, d in ((6.7, 0, .2, 13.6), (-6.7, 0, .2, 13.6), (0, 6.7, 13.6, .2), (0, -6.7, 13.6, .2)):
            if self.half and y < -1:
                continue
            s = slab("CanSide", w, d, 1.0, 6.5, cm, .05, .02, (x, y, 0))
            s.parent = P

    def cover(self):
        P = self.L["cover"]
        c = revolve("Cover", [(0.001, 7.42), (4.6, 7.42), (4.6, 7.72), (0.001, 7.72)], glass("Sapphire", (.92, .98, 1.0), 1.77, .01), self.half, 128, smooth=False)
        c.parent = P
        ring = revolve("CoverRing", [(4.6, 7.37), (5.3, 7.37), (5.3, 7.79), (4.6, 7.79)], self.own("CoverRingM", (.55, .40, .90), .2, metal=1.0), self.half, 128, smooth=False)
        ring.parent = P
        self.rim("CoverRing", ring, (.70, .90, 1.0), "cover")

    def halve(self, ob):
        """Cut a closed mesh with the y = 0 plane, keep y >= 0, and fill the cut."""
        bm = bmesh.new(); bm.from_mesh(ob.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True)
        edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        try:
            bmesh.ops.edgeloop_fill(bm, edges=edges)
        except Exception:
            pass
        bm.to_mesh(ob.data); bm.free()


# ---------- rays ----------
def ray_mat(name, color, k=6.0):
    return glow(name, color, k, clip=False)


def ray_paths(h, shift=0.0, n=5, D=300.0, pupil=1.45, ztop=9.5, past=0.0):
    """Ray points (x = ray height, z) for one object point; past extends each ray beyond the sensor plane (for a ray that
    has not met the chip yet). The meridional plane is x-z, drawn just in front of the cut (y = -0.04)."""
    out = []
    for pts, ok in O.bundle(h, D, n, pupil, shift, ztop):
        if not ok:
            continue
        out.append([(y, -.04, z) for y, z in pts])
    return out


class Rays:
    """Light from two points of the duck, traced each frame through the moving lenses. A curve per ray whose points are
    keyed every frame, so the bend follows the lens stack when it moves."""

    def __init__(self, S, parent, sources, shift=lambda t: 0.0, grow=lambda t: 1.0, n=5, r=.045, step=1):
        self.objs = []
        for h, color, name in sources:
            m = ray_mat("Ray" + name, color, 7.0)
            for i in range(n):
                cu = bpy.data.curves.new(f"R{name}{i}", "CURVE")
                cu.dimensions = "3D"
                cu.bevel_depth = r
                cu.bevel_resolution = 3
                sp = cu.splines.new("POLY")
                sp.points.add(15)
                ob = B.link(bpy.data.objects.new(f"R{name}{i}", cu))
                ob.data.materials.append(m)
                ob.parent = parent
                ob.visible_shadow = False
                self.objs.append((ob, sp, h, i))
        self.S, self.n = S, n
        for f in range(-1, S.n + 2, step):
            t = f / B.FPS
            s = shift(t)
            g = grow(t)
            cache = {}
            for ob, sp, h, i in self.objs:
                if h not in cache:
                    cache[h] = [p for p, ok in O.bundle(h, 300.0, n, 1.45, s, 9.5)]
                pts = cache[h][i]
                pts = [(y, z) for y, z in pts]
                L = [0.0]
                for a, b in zip(pts, pts[1:]):
                    L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
                d = g * L[-1]
                res = []
                for k in range(16):                         # resample to 16 points along the drawn length
                    u = d * k / 15
                    j = max(0, min(len(L) - 2, next((q for q in range(len(L) - 1) if L[q + 1] >= u), len(L) - 2)))
                    w = 0 if L[j + 1] == L[j] else (u - L[j]) / (L[j + 1] - L[j])
                    y = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * w
                    z = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * w
                    res.append((y, z))
                for k, (y, z) in enumerate(res):
                    sp.points[k].co = (y, -.06, z, 1)
                    sp.points[k].keyframe_insert("co", frame=f)


# ---------- the phone ----------
def phone(S, screen=None, parent=None, bump_glow=None):
    """A purple phone like a recent Pro model, no logo. Local: x width, y height, z out of the screen; the back is at
    z = -3.9 and the main camera sits at MAIN (back view: top left)."""
    R = B.empty("Phone")
    if parent:
        R.parent = parent
    W, H, T = 71.5, 147.5, 7.85
    body = slab("Body", W, H, -T / 2 + .3, T / 2 - .3, B.mat("BackM", PURPLE, .55, coat=.25, noise=(.05, (.34, .16, .68), .3), spec=.4), 11.0, 1.4)
    body.parent = R
    frame = slab("Frame", W + .2, H + .2, -T / 2 + 1.2, T / 2 - 1.2, B.mat("FrameM", (.42, .26, .78), .18, metal=1.0), 11.1, .6)
    frame.parent = R
    gl = slab("Glass", W - 1.2, H - 1.2, T / 2 - .5, T / 2 - .05, B.mat("FrontGlass", (.01, .01, .012), .05, coat=1.0), 10.4, .3)
    gl.parent = R
    sc = B.prim("plane", "Screen", screen or B.mat("ScreenOff", (.02, .02, .03), .1), (0, 0, T / 2 - .03))
    sc.scale = (W / 2 - 1.6, H / 2 - 1.6, 1)
    sc.parent = R
    # round the screen's corners in its own material: an alpha mask would cost bounces, so the plane is a rounded mesh
    sc.data = rounded_plane(W - 3.2, H - 3.2, 9.6, screen)
    sc.scale = (1, 1, 1)
    isl = slab("Island", 18, 5.2, T / 2 - .04, T / 2 + .01, B.mat("IslandM", (.004, .004, .006), .2), 2.6, .1, (0, H / 2 - 9, 0))
    isl.parent = R
    for y in (40, 28, 14):                                   # buttons on the left
        b = slab("Btn", 1.2, 9 if y != 40 else 5, -1.5, 1.5, B.mat("FrameM2", (.42, .26, .78), .18, metal=1.0), .5, .3, (-W / 2 - .45, y, 0))
        b.parent = R
    pb = slab("Power", 1.2, 16, -1.5, 1.5, B.mat("FrameM2", (.42, .26, .78), .18, metal=1.0), .5, .3, (W / 2 + .45, 30, 0))
    pb.parent = R
    # camera plateau on the back (back view: top left = local +x, because the back faces -z)
    bx, by = W / 2 - 19.5, H / 2 - 19.5
    pl = slab("Plateau", 35.5, 36.5, -T / 2 - 1.2, -T / 2 + .2, B.mat("PlatM", (.36, .18, .70), .12, coat=.8), 7.5, .9, (bx, by, 0))
    pl.parent = R
    ringm = B.mat("LensRing", (.46, .30, .82), .15, metal=1.0)
    lensm = B.mat("LensFace", (.015, .02, .04), .03, coat=1.0, spec=.8)
    spots = {"main": (bx + 8.2, by + 8.0), "wide": (bx + 8.2, by - 8.0), "tele": (bx - 7.8, by), "flash": (bx - 8.5, by + 10.5), "lidar": (bx - 8.5, by - 10.5)}
    for k in ("main", "wide", "tele"):
        x, y = spots[k]
        r = revolve("CamRing" + k, [(6.2, -T / 2 - 1.2), (7.4, -T / 2 - 1.2), (7.4, -T / 2 - 3.4), (7.0, -T / 2 - 3.7), (6.2, -T / 2 - 3.6)], ringm, False, 96)
        r.location = (x, y, 0); r.parent = R
        f = B.prim("cylinder", "CamGlass" + k, lensm, (x, y, -T / 2 - 3.4), radius=6.3, depth=.3, vertices=64)
        f.parent = R
        inner = B.prim("cylinder", "CamIn" + k, B.mat("CamInM", (.10, .08, .22), .1, metal=.6), (x, y, -T / 2 - 3.1), radius=3.2, depth=.2, vertices=48)
        inner.parent = R
    fx, fy = spots["flash"]
    fl = B.prim("cylinder", "Flash", B.mat("FlashM", (.95, .88, .70), .3), (fx, fy, -T / 2 - 1.35), radius=2.6, depth=.3, vertices=48)
    fl.parent = R
    lx, ly = spots["lidar"]
    li = B.prim("cylinder", "Lidar", lensm, (lx, ly, -T / 2 - 1.35), radius=2.4, depth=.3, vertices=48)
    li.parent = R
    R["main"] = spots["main"]
    return R


def rounded_plane(w, h, r, mat):
    pts = rrect(w, h, r, 10)
    me = bpy.data.meshes.new("RPlane")
    me.from_pydata([(x, y, 0) for x, y in pts] + [(0, 0, 0)], [], [(i, (i + 1) % len(pts), len(pts)) for i in range(len(pts))])
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (v.x / w + .5, v.y / h + .5)
    if mat:
        me.materials.append(mat)
    return me


def tripod(parent=None, h=95.0):
    """A small phone tripod: three legs standing on the ground (z = 0) and a clamp at the top."""
    R = B.empty("Tripod")
    if parent:
        R.parent = parent
    lm = B.mat("TripodM", (.10, .55, .95), .35, coat=.3)
    hub = B.prim("cylinder", "Hub", lm, (0, 0, h - 14), radius=5.5, depth=8, vertices=32)
    hub.parent = R
    for i in range(3):
        a = 2 * pi * i / 3 + .5
        top = Vector((3.5 * cos(a), 3.5 * sin(a), h - 16))
        bot = Vector((38 * cos(a), 38 * sin(a), 2.2))
        lg = tube("Leg", dense([top, bot], 4), 2.6, lm, 16)
        lg.parent = R
        ft = B.prim("uv_sphere", "Foot", B.mat("FootM", (.08, .40, .78), .6), tuple(bot - Vector((0, 0, 0))), radius=3.4, segments=24, ring_count=12)
        ft.scale = (1, 1, .65)
        ft.parent = R
    post = B.prim("cylinder", "Post", lm, (0, 0, h - 6), radius=3, depth=12, vertices=24)
    post.parent = R
    return R


# ---------- the garden ----------
def brighten(m, hue=.5, sat=1.0, val=1.0):
    """Insert a hue / saturation / value step before the material's base colour (CC0 scans read dark in a sunny set)."""
    if not m or not m.use_nodes or m.get("bright"):
        return
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or not b.inputs["Base Color"].links:
        return
    src = b.inputs["Base Color"].links[0].from_socket
    h = nt.nodes.new("ShaderNodeHueSaturation")
    h.inputs["Hue"].default_value, h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = hue, sat, val
    nt.links.new(src, h.inputs["Color"])
    nt.links.new(h.outputs["Color"], b.inputs["Base Color"])
    m["bright"] = 1


LOOK = {"rubber_duck_toy": (.535, 1.25, 1.15), "grass_medium_01": (.5, 1.25, 2.3), "flower_gazania": (.5, 1.3, 2.0), "periwinkle_plant": (.5, 1.3, 2.0)}


def load_gltf(name, loc=(0, 0, 0), scale=1.0, rot=0.0, keep=None):
    """Import a Poly Haven model (CC0) once per scene; returns its mesh objects under one empty."""
    R = B.empty(name, loc)
    bpy.ops.import_scene.gltf(filepath=f"{HERE}/assets/{name}/{name}.gltf")
    obs = [o for o in bpy.context.selected_objects]
    for o in obs:
        if o.type == "MESH":
            for m in o.data.materials:
                brighten(m, *LOOK.get(name, (.5, 1, 1)))
    for o in obs:
        if keep and not any(k in o.name for k in keep):
            bpy.data.objects.remove(o)
            continue
        if o.parent is None:
            o.parent = R
    R.scale = (scale,) * 3
    R.rotation_euler = (0, 0, rot)
    return R


def lawn_blades(r, cx, cy, radius, n=70000):
    """Bright cartoon grass: tapered, curved blades in one mesh; colour from a dark root to a sunny yellow-green tip.
    Short in the phone's line of sight to the duck, taller round the edges."""
    import numpy as np
    vs, fs, cs = [], [], []
    rng = np.random.default_rng(r.randint(0, 10 ** 6))
    xs = rng.uniform(-radius * .8, radius * .8, n) + cx
    ys = rng.uniform(-radius * .45, radius * 1.05, n) + cy
    for i in range(n):
        x, y = float(xs[i]), float(ys[i])
        near = abs(x) < 150 and -150 < y < 420
        h = rng.uniform(14, 30) if near else rng.uniform(26, 62) * (1 + .4 * min(1, abs(x) / 600))
        w = rng.uniform(1.6, 2.6)
        a, lean = rng.uniform(0, 2 * pi), rng.uniform(.15, .6)
        dx, dy = cos(a), sin(a)
        px, py = -dy, dx
        hue = rng.uniform(0, 1)
        base = len(vs)
        for k in range(4):
            u = k / 3
            z = h * u
            off = lean * h * u * u
            ww = w * (1 - u) ** .8 if k < 3 else 0
            cxk, cyk = x + dx * off, y + dy * off
            if k < 3:
                vs += [(cxk - px * ww, cyk - py * ww, z), (cxk + px * ww, cyk + py * ww, z)]
                cs += [u, u]
            else:
                vs.append((cxk, cyk, z)); cs.append(1.0)
        fs += [(base, base + 1, base + 3, base + 2), (base + 2, base + 3, base + 5, base + 4), (base + 4, base + 5, base + 6)]
    m = B.mat("BladeM", (.2, .7, .1), .55, sheen=.3)
    nt = m.node_tree
    b = B.bsdf(m)
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "u"
    rp = nt.nodes.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].color, e[1].color = (.03, .22, .02, 1), (.55, .90, .12, 1)
    e.new(.55).color = (.16, .58, .05, 1)
    nt.links.new(at.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0
    ob = B.mesh("Lawn Blades", vs, fs, m, True)
    at_ = ob.data.attributes.new("u", "FLOAT", "POINT")
    at_.data.foreach_set("value", cs)
    return ob


def duck(loc=(0, 0, 0), size=90.0, rot=0.0):
    """The rubber duck (Poly Haven, CC0), scaled so it is `size` mm tall, sitting on z = loc.z."""
    return load_gltf("rubber_duck_toy", loc, size / .285, rot)


def garden(S, center=(0, 0, 0), radius=900.0, seed=3, flowers=True, sun_az=-35.0):
    """Sunny lawn, flowers, a bright sky (mm). The duck and phone are added by the shot."""
    B.world((.55, .80, 1.0), 1.15, (.06, .30, 1.0))
    gm = B.mat("LawnM", (.07, .30, .03), .85, noise=(.03, (.20, .52, .06), .8), bump=(.6, .6))
    g = B.prim("plane", "Lawn", gm, center, size=radius * 2)
    r = random.Random(seed)
    cx, cy = center[0], center[1]
    lawn_blades(r, cx, cy, radius)
    if flowers:
        for i, (nm, k, x, y) in enumerate((("flower_gazania", 750, -330, 620), ("periwinkle_plant", 650, 330, 560), ("flower_gazania", 700, 160, 900), ("periwinkle_plant", 600, -480, 420), ("flower_gazania", 650, 520, 760))):
            load_gltf(nm, (cx + x, y, 0), k, r.uniform(-.4, .4))
    sun = B.sun("Sun", (0, 0, -1), 3.4, 2.5, (1, .94, .82))
    sun.rotation_euler = (math.radians(42), 0, math.radians(sun_az))
    return g
