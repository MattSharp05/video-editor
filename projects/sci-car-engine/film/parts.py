"""Models for the car engine film. 1 unit = 1 cm. x right, y away from the viewer (along the crankshaft), z up.

One cylinder, built to real proportions: bore 8.8, stroke 8.6, rod 14, a pent roof, two valves, two camshafts and a
spark plug. Every moving part is placed from one number, the crank angle c in degrees (0 = piston at the top, start of
the intake stroke; 0-180 intake, 180-360 squeeze, 360 spark, 360-540 push, 540-720 out). Valves ride their cams by the
real flat-follower rule (support function of the lobe), so cam and bucket always touch.

Colour language, kept all film: teal = the engine block and head; orange = the piston; purple = the rod; gold = the
crank and everything that carries the spin to the wheels; sky blue = the intake valve and the air; green = fuel;
magenta = the exhaust valve; lime = the valve springs; white = the spark plug; warm yellow and orange glow = burning;
grey = used gas; cherry red = the car.
Cuts are done in the materials (kit.finish): every solid is closed, so where the cutting plane removes its front, the
back faces seen inside are painted as a flat cut face in the part's colour.
"""
from kit import *   # noqa: F401,F403

# ---------- engine numbers ----------
R, ROD, BORE = 4.3, 14.0, 4.4
PIN_CROWN = 3.2                  # piston pin to crown
APEX, ROOF_TAN = 23.9, math.tan(math.radians(18))
VTILT = math.radians(18)
SEAT_X = 2.2                     # valve seat centres at x = -2.2 (intake) and +2.2 (exhaust)
VR = 1.7                         # valve head radius
CAM_D = 12.0                     # seat centre to cam centre, along the valve axis
CAM_R0 = 1.6                     # cam base circle
LIFT = 1.35
DECK = 22.5

TEAL = (.01, .36, .40)
ORANGE = (1.0, .23, .01)
PURPLE = (.26, .05, .72)
GOLD = (1.0, .68, .03)
SKY = (.03, .30, 1.0)
GREEN = (.08, .80, .06)
MAGENTA = (.85, .02, .32)
LIME = (.42, .85, .02)
CHERRY = (.80, .008, .02)
AIR = (.62, .86, 1.0)
GREY = (.62, .62, .66)
FLAME = (1.0, .62, .12)


def pin_z(c):
    th = math.radians(c)
    return R * cos(th) + math.sqrt(ROD * ROD - (R * sin(th)) ** 2)


def crown(c):
    return pin_z(c) + PIN_CROWN


def roof(x):
    return APEX - abs(x) * ROOF_TAN


def lift_profile(cc, open_at, width=230.0):
    """Designed lift at crank angle cc for a valve opening at `open_at` for `width` crank degrees."""
    k = ((cc - open_at) % 720.0)
    if k >= width:
        return 0.0
    return LIFT * sin(pi * k / width) ** 2


def lift_in(c):
    return lift_profile(c, -15.0)


def lift_ex(c):
    return lift_profile(c, 505.0)


def valve_axis(side):
    """side -1 = intake (left), +1 = exhaust (right). Returns (seat centre, unit axis pointing up and out)."""
    seat = Vector((side * SEAT_X, 0, roof(SEAT_X)))
    a = Vector((side * sin(VTILT), 0, cos(VTILT)))
    return seat, a


class Cam:
    """A lobe whose radius at local angle psi gives designed lift at the crank angle that brings psi to the follower.
    Rotation about +y is c / 2 (same way round as the crank). offset(c) is the real flat-follower push."""

    def __init__(self, side):
        self.side = side
        seat, a = valve_axis(side)
        self.centre = seat + a * CAM_D
        # direction from cam centre to the follower is -a; its angle about +y (x = sin, z = cos convention)
        d = -a
        self.phi = math.atan2(d.x, d.z)
        self.fn = lift_in if side < 0 else lift_ex
        self.n = 360
        self.rho = []
        for i in range(self.n):
            psi = 2 * pi * i / self.n
            cc = math.degrees(2 * (self.phi - psi)) % 720.0
            self.rho.append(CAM_R0 + self.fn(cc))

    def rot(self, c):
        return math.radians(c) / 2

    def offset(self, c):
        r = self.rot(c)
        best = 0.0
        for i, p in enumerate(self.rho):
            w = 2 * pi * i / self.n + r - self.phi
            best = max(best, p * cos(w))
        return best - CAM_R0


# ---------- materials ----------
def block_mat():
    return M("BlockM", TEAL, .38, coat=.35, cut_color=(.12, .80, .74), bump=(25, .04))


def piston_mat():
    return M("PistonM" + ("" if State.cut_piston else "W"), ORANGE, .32, metal=.15, coat=.6, cut_color=(1.0, .42, .10), clip=State.cut_piston)


def rod_mat():
    return M("RodM", PURPLE, .28, metal=.15, coat=.6, clip=False)


def gold_mat():
    return M("GoldM", GOLD, .24, metal=.35, coat=.6, clip=False)


def cam_mat():
    return M("CamM", GOLD, .24, metal=.35, coat=.6, clip=False)


def spring_mat():
    return M("SpringM", LIME, .30, metal=.1, coat=.5, clip=False)


def ivalve_mat():
    return M("IValveM", SKY, .26, metal=.1, coat=.5, clip=False)


def evalve_mat():
    return M("EValveM", MAGENTA, .26, metal=.1, coat=.5, clip=False)


def ceramic_mat():
    return M("CeramicM", (.92, .92, .90), .25, coat=.6, clip=False)


def steel():
    return M("SteelM", (.72, .75, .80), .26, metal=.85, bump=(90, .03), clip=False)


def rubber_mat():
    return M("RubberM", (.035, .035, .05), .6, clip=False)


# ---------- engine solids ----------
def sharp(ob, deg=32):
    """Marks hard edges after a boolean, so flat faces shade flat."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(deg))
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(ob.data)
    bm.free()


def trim_bits(y_half):
    """Outside detail: a flange with bolts round the crankcase, ribs up the sides, bolts on the cam cover."""
    m, st = block_mat(), M("BoltM", (.72, .75, .80), .26, metal=.85)
    fl = box("Flange", -11.4, 11.4, -y_half - 1.5, y_half + 1.5, 5.9, 7.1, m, r=2.4, b=.3)
    inn = box("FlangeIn", -7.4, 7.4, -y_half + .2, y_half - .2, 5, 8, None, r=1.0, b=.2)
    bool_cut(fl, inn)
    apply_mods(fl)
    bpy.data.objects.remove(inn)
    sharp(fl)
    for x in (-9.6, -4.8, 0, 4.8, 9.6):
        for y in (-y_half - .55, y_half + .55):
            lathe("Bolt", [(0, 0), (.62, 0), (.62, .55), (.5, .68), (0, .68)], st, 6, False, (x, y, 7.1))
    for k in range(5):
        z = 10.5 + 3.2 * k
        for s in (-1, 1):
            box("Rib", min(s * 7.3, s * 8.5), max(s * 7.3, s * 8.5), -y_half + .8, y_half - .8, z, z + .8, m, r=.4, b=.2)
    for x in (-8.6, 8.6):
        for y in (-y_half + 1.6, y_half - 1.6):
            lathe("CBolt", [(0, 0), (.6, 0), (.6, .55), (.48, .68), (0, .68)], st, 6, False, (x, y, 39.5))


def chamber_cutter(z0=2.0, n=64):
    """Bore cylinder whose top follows the pent roof (closed, outward normals)."""
    vs = [(BORE * cos(2 * pi * j / n), BORE * sin(2 * pi * j / n), z0) for j in range(n)]
    vs += [(BORE * cos(2 * pi * j / n), BORE * sin(2 * pi * j / n), roof(BORE * cos(2 * pi * j / n))) for j in range(n)]
    vs += [(0, 0, z0)]
    fs = []
    for j in range(n):
        k = (j + 1) % n
        fs.append((j, k, n + k, n + j))
        fs.append((k, j, 2 * n))
    # top: two flat half roofs meeting at the ridge (x = 0)
    q = n // 4
    fs.append(tuple(n + (k % n) for k in range(3 * q, 5 * q + 1)))
    fs.append(tuple(n + k for k in range(q, 3 * q + 1)))
    ob = B.mesh("ChamberCut", vs, fs, None, False)
    return ob


def bool_cut(ob, cutter, op="DIFFERENCE"):
    m = ob.modifiers.new("Bool", "BOOLEAN")
    m.operation, m.object, m.solver = op, cutter, "EXACT"
    cutter.hide_render = cutter.hide_viewport = True
    return m


def cyl_between(name, a, b, r, mat=None, n=32):
    a, b = Vector(a), Vector(b)
    d = b - a
    ob = B.prim("cylinder", name, mat, tuple((a + b) / 2), vertices=n, radius=r, depth=d.length)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    return ob


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)
    return ob


def port_path(side):
    seat, a = valve_axis(side)
    s = side
    return rounded([seat - a * .8, seat + a * 1.6, Vector((s * 6.4, 0, 27.6)), Vector((s * 11, 0, 28.6)),
                    Vector((s * 16.5, 0, 29.0))], 2.2, 8)


def head_block(y_half=6.4):
    """Cylinder block, head and crankcase as one closed teal solid, with bore, chamber, ports, guides and pockets cut."""
    if "head_block" in B.CACHE:
        return B.CACHE["head_block"]
    m = block_mat()
    body = box("Block", -7.6, 7.6, -y_half, y_half, 5.5, 31.0, m, r=1.2, b=.5)
    case = box("Case", -10.5, 10.5, -y_half - .6, y_half + .6, -12.5, 7.0, m, r=2.2, b=.6)
    bool_cut(body, case, "UNION")
    case.hide_render = case.hide_viewport = True
    apply_mods(body)
    cuts = [chamber_cutter()]
    cav = B.prim("cylinder", "CaseCut", None, (0, 0, 0), vertices=64, radius=8.6, depth=2 * y_half - 1.2)
    cav.rotation_euler = (pi / 2, 0, 0)
    cuts.append(cav)
    for side in (-1, 1):
        cuts.append(tube(f"Port{side}", port_path(side), 1.6, None, n=72))
        seat, a = valve_axis(side)
        cuts.append(cyl_between(f"Guide{side}", seat + a * 1.0, seat + a * 6.0, .55))
        cuts.append(cyl_between(f"Pocket{side}", seat + a * 5.3, seat + a * 13.0, 1.8))
    cuts.append(cyl_between("PlugCut", (0, 0, APEX - .6), (0, 0, 32), .75))
    cuts.append(cyl_between("PlugWell", (0, 0, 27.0), (0, 0, 32), 1.35))
    for c in cuts:
        bool_cut(body, c)
    apply_mods(body)
    for c in cuts:
        bpy.data.objects.remove(c)
    bpy.data.objects.remove(case)
    sharp(body)
    B.CACHE["head_block"] = body
    trim_bits(y_half)
    return body


def port_pipes():
    """Two curved pipes that carry the air and fuel in (sky blue) and the burned gas out (magenta), cut like the block."""
    for side, col, cc in ((-1, SKY, (.25, .60, 1.0)), (1, MAGENTA, (1.0, .25, .55))):
        s = side
        q = [Vector((s * x, 0, z)) for x, z in ((7.0, 27.8), (14.5, 29.2), (19.0, 30.0), (19.0, 42.0))]
        pts = [q[0] * (1 - t) ** 3 + q[1] * 3 * t * (1 - t) ** 2 + q[2] * 3 * t * t * (1 - t) + q[3] * t ** 3 for t in [i / 26 for i in range(27)]]
        o = tube(f"Pipe{s}", pts, 2.35, M(f"PipeM{s}", col, .3, coat=.6, cut_color=cc), 32)
        i = tube(f"PipeIn{s}", [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]], 1.78, None, 32)
        bool_cut(o, i)
        apply_mods(o)
        bpy.data.objects.remove(i)


def cam_cover(y_half=6.4):
    """Hollow cover over the cams (teal), open where the cut removes it."""
    m = block_mat()
    out = box("Cover", -10.2, 10.2, -y_half, y_half, 30.6, 39.5, m, r=2.0, b=.6)
    inn = box("CoverIn", -9.2, 9.2, -y_half + 1, y_half - 1, 29.0, 38.5, None, r=1.5, b=.3)
    bool_cut(out, inn)
    hole = cyl_between("CoverPlug", (0, 0, 30), (0, 0, 41), 1.35)
    bool_cut(out, hole)
    apply_mods(out)
    sharp(out)
    bpy.data.objects.remove(inn)
    bpy.data.objects.remove(hole)
    return out


# ---------- moving parts ----------
def piston(name="Piston"):
    m = piston_mat()
    prof = [(0, -3.8), (BORE - .35, -3.8), (BORE - .06, -3.6), (BORE - .06, -.2), (BORE - .02, 0)]
    # rings: three grooves near the top
    z = .2
    pts = [(0, -3.8), (BORE - .3, -3.8), (BORE - .07, -3.55), (BORE - .07, 1.05)]
    for g in (1.15, 1.75, 2.35):
        pts += [(BORE - .07, g), (BORE - .32, g + .05), (BORE - .32, g + .22), (BORE - .07, g + .27)]
    pts += [(BORE - .07, 2.95), (BORE - .2, PIN_CROWN - .02), (BORE - .45, PIN_CROWN), (0, PIN_CROWN)]
    pts = [(0, 2.0), (3.0, 2.0), (3.55, 1.5), (3.6, -3.8)] + pts[1:]
    ob = lathe(name, pts, m, n=72)
    rings = []
    rm = M("RingM" + ("C" if State.cut_piston else ""), (.85, .86, .90), .2, metal=.8, clip=State.cut_piston)
    for i, g in enumerate((1.15, 1.75, 2.35)):
        rp = [(BORE - .34, g + .06), (BORE - .03, g + .06), (BORE - .03, g + .21), (BORE - .34, g + .21)]
        r = lathe(f"{name}Ring{i}", rp + [(BORE - .34, g + .06)], rm, n=72)
        r.parent = ob
        rings.append(r)
    pin = cyl_between(name + "Pin", (0, -4.36, 0), (0, 4.36, 0), .95, steel(), 40)
    pin.parent = ob
    return ob


def con_rod(name="Rod"):
    m = rod_mat()
    # big end ring around the crank pin (r 1.6 -> 2.5), beam, small end ring (r .95 -> 1.6). In the rod's frame:
    # big end at the origin, small end at +z ROD. Thickness along y: 2.0.
    big = lathe(name + "Big", [(1.62, -1.0), (2.6, -1.0), (2.75, -.8), (2.75, .8), (2.6, 1.0), (1.62, 1.0), (1.62, -1.0)], m, n=48)
    big.rotation_euler = (pi / 2, 0, 0)
    small = lathe(name + "Small", [(.97, -.9), (1.55, -.9), (1.68, -.75), (1.68, .75), (1.55, .9), (.97, .9), (.97, -.9)], m, n=40)
    small.rotation_euler = (pi / 2, 0, 0)
    small.location = (0, 0, ROD)
    # I-beam: a tapered slab between the eyes
    L = []
    for z, w in ((2.2, 1.5), (ROD - 1.4, .9)):
        L.append([(x, y, z) for x, y in rrect(w * 2, 1.4, .3, 4)])
    beam = loft(name + "Beam", L, m)
    for o in (big, small):
        o.parent = beam
    bolt = steel()
    for s in (-1, 1):
        b = cyl_between(name + f"Bolt{s}", (s * 2.1, 0, -2.4), (s * 2.1, 0, -.6), .32, bolt, 16)
        b.parent = beam
    return beam


def crankshaft(name="Crank", y_half=5.2, pins=((0.0, 0.0),), web_t=.9, front=True, half=1.25):
    """Crankshaft along y. pins: (y centre, phase degrees) for each throw. Origin on the main axis."""
    m = gold_mat()
    root = B.empty(name)
    # the main shaft stops at every throw: between a pair of webs there is only the offset pin, so the arm can swing
    edge = half + web_t / 2
    ends = [-y_half - 4 if front else None] + [v for yc, _ in sorted(pins) for v in (yc - edge, yc + edge)] + [y_half + 1.5]
    for k in range(0, len(ends), 2):
        if ends[k] is not None:
            main = cyl_between(name + f"Main{k}", (0, ends[k], 0), (0, ends[k + 1], 0), 1.9, m, 48)
            main.parent = root
    for k, (yc, ph) in enumerate(pins):
        a = math.radians(ph)
        px, pz = R * sin(a), R * cos(a)
        p = cyl_between(name + f"Pin{k}", (px, yc - half, pz), (px, yc + half, pz), 1.58, m, 40)
        p.parent = root
        for s in ((-1, 1) if front else (1,)):
            # web: a rounded plate from the main axis to the pin, with a fat counterweight opposite
            pts = []
            for i in range(25):
                t = pi * i / 24
                pts.append((2.3 * cos(t), R + 2.3 * sin(t)))
            for i in range(25):
                t = pi * i / 24
                pts.append((4.3 * cos(t + pi), -.8 + 4.4 * sin(t + pi)))
            yy = yc + s * (half + web_t / 2)
            L = [[(x * cos(-a) - z * sin(-a) * 0 + 0, 0, 0) for x, z in pts]]
            vs = []
            for dy in (-web_t / 2, web_t / 2):
                for x, z in pts:
                    # rotate the web outline by the throw's phase about y
                    vs.append((x * cos(a) + z * sin(a), yy + dy, -x * sin(a) + z * cos(a)))
            nn = len(pts)
            fs = [tuple(range(nn))[::-1] if False else tuple(range(nn)), tuple(range(nn, 2 * nn))[::-1]]
            for i in range(nn):
                j = (i + 1) % nn
                fs.append((i, j, nn + j, nn + i)[::-1])
            w = B.mesh(name + f"Web{k}{s}", vs, fs, m, False)
            bv = B.bevel(w, .22, 3, 40)
            w.modifiers.new("WN", "WEIGHTED_NORMAL")
            w.parent = root
    return root


def valve(side, name=None):
    name = name or ("IValve" if side < 0 else "EValve")
    m = ivalve_mat() if side < 0 else evalve_mat()
    # in the valve's frame: seat face at z = 0, axis +z
    prof = [(0, -.05), (VR - .1, -.05), (VR, .05), (VR - .1, .25), (.9, .55), (.42, 1.6), (.42, CAM_D - CAM_R0 - 1.0),
            (0, CAM_D - CAM_R0 - 1.0)]
    ob = lathe(name, prof, m, n=48)
    bk = lathe(name + "Bucket", [(0, CAM_D - CAM_R0 - 1.6), (1.45, CAM_D - CAM_R0 - 1.6), (1.5, CAM_D - CAM_R0 - .1),
                                 (1.4, CAM_D - CAM_R0), (0, CAM_D - CAM_R0)], steel(), n=40)
    bk.parent = ob
    ret = lathe(name + "Ret", [(0.42, 9.0), (1.25, 9.0), (1.25, 9.3), (.42, 9.5)], m, n=32)
    ret.parent = ob
    return ob


def spring_coil(name, z0, z1, r=1.12, wire=.17, turns=4.6, n=10):
    """Helix in its own frame from z = 0 to 1 (scaled in z by the shot), radius r. Ends ground flat."""
    pts = []
    k = int(turns * 24)
    for i in range(k + 1):
        t = i / k
        a = 2 * pi * turns * t
        pts.append((r * cos(a), r * sin(a), t))
    ob = tube(name, pts, wire, spring_mat(), n)
    return ob


def spark_plug(name="Plug"):
    root = B.empty(name)
    st = steel()
    cer = ceramic_mat()
    body = lathe(name + "Thread", [(0, APEX - .35), (.7, APEX - .35), (.7, 27.6), (0, 27.6)], st, 32)
    hexn = lathe(name + "Hex", [(0, 27.6), (1.25, 27.6), (1.25, 29.6), (0, 29.6)], st, 6, smooth=False)
    ins = lathe(name + "Ins", [(0, 29.6), (.85, 29.6), (.75, 33), (.62, 33.2), (.62, 37.2), (.4, 37.6), (0, 37.6)], cer, 40)
    ribs = []
    for z in (33.6, 34.4, 35.2, 36.0, 36.8):
        r = torus(name + f"Rib{z}", .66, .1, cer, (0, 0, z))
        ribs.append(r)
    term = lathe(name + "Term", [(0, 37.6), (.3, 37.6), (.3, 38.8), (.42, 39.0), (0, 39.2)], st, 24)
    tip = lathe(name + "Tip", [(0, APEX - .64), (.13, APEX - .64), (.16, APEX - .60), (.16, APEX - .35), (0, APEX - .35)], st, 16)
    gnd = tube(name + "Gnd", [(.55, 0, APEX - .35), (.55, 0, APEX - 1.58), (-.1, 0, APEX - 1.58)], .14, st, 10)
    for o in (body, hexn, ins, term, tip, gnd, *ribs):
        o.parent = root
    return root


class Engine:
    """One cylinder. ca(t) -> crank angle in degrees. Places every part per frame."""

    def __init__(self, S, ca, cut=True, cover=True, plug=True, y_half=6.4, crank_front=False, pipes=True, rod=True, crank=True):
        self.S, self.ca = S, ca
        self.block = head_block(y_half)
        if cover:
            self.cover = cam_cover(y_half)
        if pipes:
            port_pipes()
        self.piston = piston()
        self.rod = con_rod() if rod else None
        self.crank = crankshaft(front=crank_front) if crank else None
        self.cams, self.valves, self.springs = [], [], []
        for side in (-1, 1):
            cam = Cam(side)
            seat, a = valve_axis(side)
            lobe = self.lobe_mesh(cam, side)
            self.cams.append((cam, lobe))
            v = valve(side)
            v.rotation_mode = "QUATERNION"
            v.rotation_quaternion = a.to_track_quat("Z", "Y")
            self.valves.append((cam, v, seat, a))
            sp = spring_coil(f"Spring{side}", 0, 1)
            sp.rotation_mode = "QUATERNION"
            sp.rotation_quaternion = a.to_track_quat("Z", "Y")
            sp.location = seat + a * 5.35
            self.springs.append((cam, sp))
        if plug:
            self.plug = spark_plug()
        self.animate()

    def lobe_mesh(self, cam, side):
        n = cam.n
        pts = [(cam.rho[i] * sin(2 * pi * i / n), cam.rho[i] * cos(2 * pi * i / n)) for i in range(n)]
        vs = []
        for dy in (-.8, .8):
            vs += [(x, dy, z) for x, z in pts]
        fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n
            fs.append((i, j, n + j, n + i))
        lobe = B.mesh(f"Lobe{side}", vs, fs, cam_mat(), True)
        B.bevel(lobe, .12, 2, 50)
        shaft = cyl_between(f"CamShaft{side}", (0, -6.0, 0), (0, 6.0, 0), .95, cam_mat(), 32)
        shaft.parent = lobe
        lobe.location = cam.centre
        return lobe

    def animate(self):
        S, ca = self.S, self.ca
        B.track(self.piston, "location", lambda t: (0, 0, pin_z(ca(t))), S)
        if self.rod:
            self.rod.rotation_mode = "XYZ"

        def rod_loc(t):
            th = math.radians(ca(t))
            return (R * sin(th), 0, R * cos(th))

        def rod_rot(t):
            th = math.radians(ca(t))
            x = R * sin(th)
            return (0, -math.asin(x / ROD), 0)
        if self.rod:
            B.track(self.rod, "location", rod_loc, S)
            B.track(self.rod, "rotation_euler", rod_rot, S)
        if self.crank:
            B.track(self.crank, "rotation_euler", lambda t: (0, math.radians(ca(t)), 0), S)
        for cam, lobe in self.cams:
            B.track(lobe, "rotation_euler", lambda t, cam=cam: (0, cam.rot(ca(t)), 0), S)
        for cam, v, seat, a in self.valves:
            B.track(v, "location", lambda t, cam=cam, seat=seat, a=a: tuple(seat - a * cam.offset(ca(t))), S)
        for cam, sp in self.springs:
            # spring from the pocket floor (5.35 along the axis) to under the retainer (9.0 - offset)
            B.track(sp, "scale", lambda t, cam=cam: (1, 1, 9.0 - 5.35 - cam.offset(ca(t))), S)


# ---------- studio ----------
def view(exposure=0.0):
    v = bpy.context.scene.view_settings
    v.view_transform, v.look, v.exposure = "Khronos PBR Neutral", "None", exposure      # keeps toy colours saturated (AgX washed them out)


def studio(bottom=(.42, .20, .85), top=(1.0, .42, .55), strength=.8):
    """Every scene starts here: clears the per-scene switches, then a bright gradient world."""
    State.cut, State.axis, State.wash, State.cut_gain, State.cut_piston = None, "Y", None, 2.35, False
    State.tag, State.flip = "", False
    view()
    B.world(bottom, strength, top)


def floor_disc(z=-12.6, r=400, color=(.50, .30, .95)):
    m = M("FloorM", color, .45, clip=False)
    return disc("Floor", r, z - 1, z, m, n=96, b=.2)
