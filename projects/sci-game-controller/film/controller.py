"""The game controller: shell, sticks, buttons, board, stick module, button contacts, rumble motors, hands. Units and colours: kit.py."""
from kit import *   # noqa: F401,F403
from kit import B, N, M, State, Vector, Matrix, Quaternion, math_, glow, slab, tube, loft, text, rounded, dense, pulse_mat, rrect, shared_value   # noqa: F401
import numpy as np
from sdf import STICK_L, STICK_R, DPAD, FACE, BTNS

BZ = -.42                                 # top of the circuit board
PIV = .40                                 # height of a stick's pivot
CAP = 2.28                                # height of a stick's top at rest
BTN_TOP = 1.72
MOTOR = {"L": (-5.78, -1.15, -.42), "R": (5.78, -1.15, -.42)}


def solid(name, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    key = "sdf:" + name
    if key not in B.CACHE:
        B.CACHE[key] = sdf.mesh(name)
    me = B.CACHE[key]
    if mat and mat.name not in [m.name for m in me.materials if m]:
        if len(me.materials):
            me = me.copy()
            me.materials.clear()
        me.materials.append(mat)
    ob = B.link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler, ob.parent = loc, rot, parent
    return ob


def plastic(name, color, rough=.36, **kw):
    """Moulded plastic: faint mottling, the fine grain of a textured mould, a thin clear shine."""
    return M(name, color, rough, noise=(.7, tuple(c * .86 for c in color), .5), bump=(60, .05), coat=.25, spec=.5, **kw)


# ---------- the stick ----------
def tilt_q(tx, ty):
    """Rotation of the shaft for a push (tx right, ty away), each -1..1; about 24 degrees at the edge."""
    a = math.radians(24)
    m = math.hypot(tx, ty)
    if m > 1:
        tx, ty = tx / m, ty / m
    d = Vector((math.tan(a) * tx, math.tan(a) * ty, 1)).normalized()
    return Vector((0, 0, 1)).rotation_difference(d), d


class Stick:
    """Blue thumbstick on its pivot. push(t) -> (x, y) in -1..1. inside=True adds the module under it."""

    def __init__(self, S, at, push=None, parent=None, inside=True, cap=True, cut=False, lift=None, cover=True, sensors=True):
        self.S, self.push = S, push or (lambda t: (0, 0))
        R = self.root = B.empty("Stick", (at[0], at[1], PIV))
        R.parent = parent
        T = self.tilt = B.empty("Tilt")
        T.parent, T.rotation_mode = R, "QUATERNION"
        B.track(T, "rotation_quaternion", lambda t: tilt_q(*self.push(t))[0], S)
        if cap:
            C = self.cap = B.empty("CapE", (0, 0, CAP - PIV))
            C.parent = T
            if lift:
                B.track(C, "location", lambda t: (0, 0, CAP - PIV + lift(t)), S)
            solid("stick_cap", M("CapRubber", BLUE, .50, noise=(2, (.02, .12, .80), .5), bump=(70, .10), spec=.45, sheen=.25), C)
            sk = solid("stick_skirt", M("SkirtM", (.008, .05, .40), .34, coat=.3), C, (0, 0, PIV - CAP))
            self.skirt = sk
        if inside:
            self.module(cut, cover, sensors)

    def angles(self, t):
        d = tilt_q(*self.push(t))[1]
        return math.atan2(d.x, d.z), math.atan2(d.y, d.z)

    def module(self, cut, cover, sensors=True):
        S, R, T = self.S, self.root, self.tilt
        white = M("ShaftM", (.80, .80, .76), .30, spec=.5, coat=.2)
        steel = M("SteelM", (.74, .75, .80), .24, metal=1.0, bump=(40, .03))
        lime, cyan = plastic("LimeArm", LIME, .30), plastic("CyanArm", CYAN, .30)

        def put(o, p=R, loc=None):
            o.parent = p
            if loc:
                o.location = loc
            return o
        # shaft: ball, rod, square top
        put(B.prim("uv_sphere", "Ball", white, radius=.215, segments=40, ring_count=24), T)
        put(tube("Rod", [(0, 0, z) for z in (0, .5, .9, 1.0)], .125, white, 28), T)
        put(slab("RodTop", .33, .25, .95, 1.55, white, .04, .03), T)
        put(tube("Foot", [(0, 0, -.12), (0, 0, -.36)], .10, white, 24), T)
        # crossed arms: each turns about its own axle and has a slot the shaft slides along
        A = self.armA = B.empty("ArmA"); A.parent = R                                       # lime: follows left-right, axle along y
        B.track(A, "rotation_euler", lambda t: (0, self.angles(t)[0], 0), S)
        put(solid("yoke", lime), A)
        C = self.armB = B.empty("ArmB"); C.parent, C.rotation_mode = R, "ZYX"                                       # cyan: follows up-down, axle along x
        B.track(C, "rotation_euler", lambda t: (-self.angles(t)[1], 0, pi / 2), S)
        put(solid("yoke_in", cyan), C)
        # frame: four steel corner posts, a base, the collars that carry the axles
        put(slab("Base", 1.86, 1.86, BZ - PIV + .02, BZ - PIV + .17, steel, .10, .025))
        for sx in (-1, 1):
            for sy in (-1, 1):
                put(slab("Post", .16, .16, BZ - PIV + .1, .44, steel, .04, .02, (sx * .80, sy * .80, 0)))
        for a, b, w, d in ((0, 1, 1.5, .07), (1, 0, .07, 1.5), (-1, 0, .07, 1.5), (0, -1, 1.5, .07)):
            if cut and (a, b) == (0, -1):
                continue
            put(slab("Rail", w, d, .30, .44, steel, .03, .015, (a * .845, b * .845, 0)))
        for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1)):
            rr = slab("Bear", .42 if b else .09, .42 if a else .09, BZ - PIV + .12, -.10, steel, .03, .015, (a * .84, b * .84, 0))
            put(rr)
        # return spring under the shaft
        sp = put(coil("Spring", .40, BZ - PIV + .17, -.22, 4.2, .030, M("SpringM", (.85, .85, .9), .18, metal=1.0)))
        put(slab("Plate", .98, .98, -.25, -.19, white, .45, .015))
        self.sensors = {}
        for nm, ang, col, f in (("LR", 0, "lime", lambda t: self.angles(t)[0]), ("UD", pi / 2, "cyan", lambda t: self.angles(t)[1])):
            if sensors:
                self.sensors[nm] = Slider(S, f, R, ang, cover=cover)


def coil(name, r, z0, z1, turns, wire, mat, loc=(0, 0, 0)):
    n = int(turns * 60)
    pts = []
    for i in range(n + 1):
        k = i / n
        a = 2 * pi * turns * k
        q = min(1, max(0, (k * turns - .7) / (turns - 1.4)))
        pts.append((r * cos(a), r * sin(a), z0 + (z1 - z0) * q))
    o = tube(name, pts, wire, mat, 14)
    o.location = loc
    return o


TR, TA = .64, math.radians(21)            # the dark strip: radius of its arc, half its angle


class Slider:
    """The sensor on one side of a stick: a dark curved strip on a plate, and a metal finger turned by the arm's axle.

    The plate faces -y (then turned by `ang` about z). The strip's own light rises from none at its left end to full at its right end,
    the way voltage does along a real resistive strip, so the finger's glow is read from where it really is."""

    def __init__(self, S, angle, parent, ang=0.0, cover=True, gain=1.0, y=-.96, glowk=1.0):
        self.S, self.angle = S, angle
        R = self.root = B.empty("Sensor")
        R.parent, R.rotation_euler = parent, (0, 0, ang)
        self.y = y
        board = M("WaferM", (.83, .78, .62), .42, bump=(50, .06))
        pl = loft("Wafer", [[(x, 0, z) for x, z in self.outline(-q)] for q in (.02, 0)] and
                  [[(x, yy, z) for x, z in self.outline(q)] for q, yy in ((.02, .0), (0, -.02), (0, -.06), (.02, -.08))], board, smooth=False)
        pl.parent, pl.location = R, (0, y + .08, 0)
        # silver ends and the dark strip between them
        silver = M("SilverM", (.88, .88, .90), .22, metal=1.0)
        self.k = 0
        arc = lambda a0, a1, r0, r1, nm, mat, yy, n=64: self.sector(a0, a1, r0, r1, nm, mat, yy, n)
        arc(-TA, TA, TR - .085, TR + .085, "Strip", self.strip_mat(glowk), y - .012)
        for s in (-1, 1):
            arc(s * TA, s * (TA + .16), TR - .10, TR + .10, "End", silver, y - .014, 10)
            lead = [(sin(s * (TA + .10)) * TR, y - .006, cos(s * (TA + .10)) * TR), (s * .52, y - .006, .30), (s * .52, y - .006, -.60), (s * .52, y - .006, -.80)]
            o = tube("Lead", dense(rounded(lead, .1, 5), .05), .030, silver, 8)
            o.parent = R
        arc(-2.4, 2.4, .235, .315, "Ring", silver, y - .012, 90)
        # output: from the ring down the middle leg
        self.out = [(0, y - .006, -.27), (0, y - .006, -.80)]
        m, self.out_head = pulse_mat("OutM", PINK, 9, 4.0, 0, (.88, .88, .90), .22)
        o = tube("OutLead", dense(self.out, .05), .034, m, 10); o.parent = R
        self.out_m = m
        st = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        for l in list(st.inputs["Emission Strength"].links):
            m.node_tree.links.remove(l)
        B.track(st.inputs["Emission Strength"], "default_value", lambda t: 7 * glowk * self.level(t) ** 1.6, S)
        # the finger
        F = self.finger = B.empty("Wiper")
        F.parent = R
        B.track(F, "rotation_euler", lambda t: (0, self.angle(t), 0), S)
        hub = B.prim("cylinder", "Hub", plastic("HubM", (.86, .86, .83), .3), (0, y - .10, 0), radius=.17, depth=.16, vertices=40)
        hub.rotation_euler, hub.parent = (pi / 2, 0, 0), F
        B.bevel(hub, .02, 3)
        key = slab("HubKey", .17, .05, -.085, .085, M("HubKey", (.25, .25, .28), .4), .02, .01); key.parent, key.location = F, (0, y - .185, 0)
        gold = M("FingerM", GOLD, .20, metal=1.0, bump=(30, .02))
        vs, fs = [], []
        prof = [(.10, -.085, .105), (.20, -.10, .10), (.30, -.115, .095), (.42, -.105, .09), (.52, -.075, .085), (.60, -.034, .075), (.64, -.022, .070), (.68, -.030, .070), (.74, -.058, .068)]
        for zz, yy, ww in prof:                                          # a springy strip that bows out and lands on the track
            for dx, dy in ((-ww, 0), (ww, 0), (ww, -.014), (-ww, -.014)):
                vs.append((dx, y + yy + dy, zz))
        for i in range(len(prof) - 1):
            for j in range(4):
                fs.append((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j))
        fs += [(0, 1, 2, 3), tuple(len(vs) - 4 + j for j in (3, 2, 1, 0))]
        w = B.mesh("Finger", vs, fs, gold)
        B.subsurf(w, 2)
        w.parent = F
        tip = self.tip = B.prim("uv_sphere", "Touch", self.touch_mat(glowk), (0, y - .030, TR), radius=.060, segments=28, ring_count=18)
        tip.scale, tip.parent = (1.0, .5, 1.0), F
        axle = tube("Axle", [(0, y - .05, 0), (0, -.60, 0)], .12, plastic("HubM", (.86, .86, .83), .3), 28)
        axle.parent = F
        self.light = B.point("TipL", (0, y - .16, TR), 0, .05, PINK)
        self.light.parent = F
        B.track(self.light.data, "energy", lambda t: .9 * glowk * self.level(t) ** 1.5, S)
        if cover:
            c = slab("Cover", 1.5, .10, -.72, .86, plastic("CoverM", (.08, .62, .45), .35), .04, .02, (0, y - .30, 0))
            c.parent = R
            self.cover = c

    def outline(self, q):
        pts = []
        R0 = .86 - q
        for i in range(25):
            a = math.radians(-62 + 124 * i / 24)
            pts.append((R0 * sin(a), R0 * cos(a)))
        pts += [(.76 - q, -.66 + q), (.70 - q, -.70 + q), (-.70 + q, -.70 + q), (-.76 + q, -.66 + q)]
        return pts

    def level(self, t):
        """0..1: where the finger stands along the strip."""
        return B.clamp(.5 + .5 * self.angle(t) / TA)

    def sector(self, a0, a1, r0, r1, nm, mat, y, n):
        vs, fs, us = [], [], []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            for r, dy in ((r0, 0.012), (r0 + .008, 0), (r1 - .008, 0), (r1, .012)):
                vs.append((r * sin(a), y + dy, r * cos(a))); us.append(i / n)
        for i in range(n):
            for j in range(3):
                fs.append((i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) if a1 > a0 else (i * 4 + j, i * 4 + 1 + j, i * 4 + 5 + j, i * 4 + 4 + j))
        o = B.mesh(nm, vs, fs, mat)
        at = o.data.attributes.new("u", "FLOAT", "POINT")
        at.data.foreach_set("value", us)
        o.parent = self.root
        return o

    def strip_mat(self, k):
        m = B.mat("StripM", (.012, .010, .016), .38, spec=.5, bump=(160, .25))
        nt = m.node_tree
        b = B.bsdf(m)
        at = N(nt, "Attribute"); at.attribute_name = "u"
        b.inputs["Emission Color"].default_value = (*PINK, 1)
        nt.links.new(math_(nt, "MULTIPLY", math_(nt, "POWER", at.outputs["Fac"], 1.7), 2.6 * k), b.inputs["Emission Strength"])
        return m

    def touch_mat(self, k):
        m = B.emission("TouchM", PINK, 0)
        e = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
        B.track(e.inputs["Strength"], "default_value", lambda t: k * (.25 + 11 * self.level(t) ** 1.6), self.S)
        return m


# ---------- the button ----------
class Button:
    """A coral button on a soft dome; a black pad under it closes two rows of gold fingers on the board. press(t) 0..1."""
    TRAVEL = .22

    def __init__(self, S, at, press=None, parent=None, pads=True, dome=True, lift=None, cap=True):
        press = press or (lambda t: 0)
        self.press = press
        R = self.root = B.empty("Btn", (at[0], at[1], 0)); R.parent = parent
        C = self.cap = B.empty("BtnC", (0, 0, BTN_TOP)); C.parent = R
        B.track(C, "location", lambda t: (0, 0, BTN_TOP - self.TRAVEL * press(t) + (lift(t) if lift else 0)), S)
        if cap:
            solid("face_button", M("BtnM", RED, .22, coat=.7, spec=.5), C)
        if pads:
            contact_pad(R)
        if dome:
            self.dome(S, R, lift)

    def dome(self, S, R, lift):
        rub = M("DomeM", (.50, .80, .74), .55, sss=.25, sss_scale=.08, fast_sss=True)
        n = 56
        prof = [(.66, .0), (.66, .07), (.54, .08), (.50, .12), (.40, .42), (.36, .50), (.34, .86), (.02, .87)]
        inner = [(.02, .40), (.24, .40), (.26, .30), (.30, .28), (.40, .09), (.42, .0)]
        P = prof + inner
        vs = [(r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), z) for r, z in P for j in range(n)]
        fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
        o = B.mesh("Dome", vs, fs, rub)
        o.parent, o.location = R, (0, 0, BZ + .01)
        o.shape_key_add(name="Basis")
        k = o.shape_key_add(name="down")
        for i, (r, z) in enumerate(P):
            for j in range(n):
                z2 = z - .22 if i >= 5 and i <= 9 or i in (10,) else z - .22 * B.smooth(z, .08, .42)
                bulge = 1 + .16 * math.exp(-((z - .22) / .12) ** 2)
                k.data[i * n + j].co = Vector((r * bulge * cos(2 * pi * j / n), r * bulge * sin(2 * pi * j / n), z2))
        B.track(k, "value", lambda t: self.press(t), S)
        pill = B.prim("cylinder", "Pill", M("PillM", (.012, .012, .016), .6, bump=(80, .2)), (0, 0, BZ + .01 + .27), radius=.235, depth=.07, vertices=48)
        B.bevel(pill, .015, 3)
        pill.parent = R
        B.track(pill, "location", lambda t: (0, 0, BZ + .012 + .262 - .22 * self.press(t)), S)
        self.pill = pill
        if lift:
            for q in (o,):
                B.track(q, "location", lambda t: (0, 0, BZ + .01 + .45 * lift(t)), S)
            B.track(pill, "location", lambda t: (0, 0, BZ + .274 + .45 * lift(t)), S)


def contact_pad(R, r=.46, z=None, mats=None):
    """A round pad in two gold halves whose spokes reach between each other without touching."""
    ga = M("PadGold", GOLD, .24, metal=1.0)
    mA, mB = mats or (ga, ga)
    z = BZ + .004 if z is None else z
    obs = []
    for s, m in ((-1, mA), (1, mB)):
        a0 = math.radians(90 * s)
        arc = [(r * cos(a), r * sin(a), z + .010) for a in [a0 + math.radians(-80 + 160 * i / 30) for i in range(31)]]
        obs.append(tube("PadRim", arc, .034, m, 10))
        obs.append(tube("PadLead", dense([(0, s * r, z + .008), (0, s * (r + .36), z + .008)], .05), .030, m, 10))
        xs = (-.30, -.10, .10, .30) if s < 0 else (-.20, 0, .20)
        for x in xs:
            h = math.sqrt(r * r - x * x)
            obs.append(tube("PadSpoke", dense([(x, s * h, z + .010), (x, -s * (h - .12), z + .010)], .05), .030, m, 10))
    for o in obs:
        o.scale, o.parent = (1, 1, 1), R
    return obs


# ---------- rumble motors ----------
class Motor:
    """A short wide motor whose shaft points down the handle (-y, towards the player) and carries a lopsided copper-orange weight.

    spin(t) -> turns. At 0 turns the heavy side hangs down (-z). yaw swings the whole motor to follow the handle."""

    def __init__(self, S, at, spin, big=True, parent=None, yaw=0.0, pitch=0.0, holder=True, wires=True):
        self.spin, self.big = spin, big
        rc, ln, rw, ww = (.80, 1.00, .935, .80) if big else (.62, .86, .605, .46)
        R = self.root = B.empty("Motor", at); R.parent = parent
        R.rotation_euler = (pitch, 0, yaw)
        E = B.empty("MotorE"); E.parent, E.rotation_euler = R, (0, 0, -pi / 2)                  # built along +x, turned to point at -y
        steel = M("MotorCan", (.74, .76, .82), .20, metal=1.0, bump=(25, .03))
        r = lambda q: (rc - q)
        can = tube("Can", [(x, 0, 0) for x in (-ln, -ln + .05, -.05, 0)], [r(.06), r(0), r(0), r(.06)], steel, 72); can.parent = E
        band = tube("Band", [(x, 0, 0) for x in (-ln * .80, -ln * .78, -ln * .30, -ln * .28)], [r(-.005), r(-.035), r(-.035), r(-.005)], M("BandM", (.05, .05, .07), .7, bump=(60, .3)), 72); band.parent = E
        cap = B.prim("cylinder", "EndCap", plastic("EndCapM", (.90, .88, .80), .35), (-ln - .03, 0, 0), radius=rc * .78, depth=.12, vertices=56)
        cap.rotation_euler, cap.parent = (0, pi / 2, 0), E
        B.bevel(cap, .03, 3)
        bo = tube("Boss", [(0, 0, 0), (.07, 0, 0), (.10, 0, 0)], [.26, .26, .22], M("Brass", (.95, .62, .22), .22, metal=1.0), 40); bo.parent = E
        if wires:
            for q in (-1, 1):
                w = tube("MW", dense(rounded([(-ln - .05, q * .26, .05), (-ln - .28, q * .26, .05), (-ln - .42, q * .22, .30), (-ln - .95, q * .22, .42)], .2, 6), .06), .058,
                         M("WireO", ORANGE, .4, coat=.2) if q > 0 else M("WireK", (.04, .04, .05), .4, coat=.2), 12)
                w.parent = E
        X = self.rotor = B.empty("Rotor"); X.parent = E
        B.track(X, "rotation_euler", lambda t: (2 * pi * spin(t), 0, 0), S)
        self.wx = .22 + ww / 2
        sh = tube("Shaft", [(x, 0, 0) for x in (-.02, .4, self.wx + ww / 2 + .10, self.wx + ww / 2 + .13)], [.098, .098, .098, .080], M("SteelM", (.74, .75, .80), .24, metal=1.0), 28); sh.parent = X
        self.wm = M("WeightM", COPPER, .24, metal=1.0, noise=(1.4, (1.0, .42, .12), .6), bump=(22, .035))
        self.weight = solid("weight_big" if big else "weight_small", self.wm, X, (self.wx, 0, 0))
        if holder:
            hm = plastic("HolderM", (.05, .58, .50), .4)
            for k in (-.88, -.12):
                o = loft("Cradle", [[(x, y, z) for y, z in cradle(rc + .02)] for x in (k * ln - .06, k * ln + .06)], hm, smooth=False); o.parent = E
                bv = B.bevel(o, .018, 3)


def cradle(r):
    """A U-shaped rib that the motor sits in: the curve follows the can."""
    P = [(r * cos(a), r * sin(a)) for a in [pi + .12 + (pi - .24) * i / 40 for i in range(41)]]
    w = r + .13
    return P + [(w, P[-1][1]), (w, -r - .20), (-w, -r - .20), (-w, P[0][1])]


def runup(S_rate, t0, t1=None, up=.5, down=.6):
    """Turns made by a motor that starts at t0, climbs to S_rate turns a second and (optionally) stops after t1."""
    def f(t):
        u = max(0, t - t0)
        n = S_rate * (u * u / (2 * up) if u < up else u - up / 2)
        if t1 is not None and t > t1:
            v = min(t - t1, down)
            full = S_rate * (t1 - t0 - up / 2)
            n = full + S_rate * (v - v * v / (2 * down))
        return n
    return f


# ---------- board ----------
def outline_board(q=0.0):
    """The circuit board's edge: a bar across the body with tabs towards the grips."""
    half = [(0, 3.15), (5.9, 3.15), (6.6, 2.6), (6.75, 1.2), (6.5, -.1), (5.7, -.75), (4.2, -1.0), (3.75, -1.55), (3.3, -2.05), (1.2, -2.05), (.7, -1.7), (0, -1.7)]
    P = [(x, y) for x, y in half] + [(-x, y) for x, y in half[-2:0:-1]]
    c = (0, .6)
    return [(p.x, p.y) for p in rounded([(c[0] + (x - c[0]) * (1 - q / 5), c[1] + (y - c[1]) * (1 - q / 2.5), 0) for x, y in P] , .30, 4)]


def main_board(parent=None, busy=True, pads=True):
    from kit import board_mat, traces, qfp, smd, silk, vias, route
    R = B.empty("Board"); R.parent = parent
    before = set(bpy.data.objects)
    L = []
    for q, z in ((.03, -.16), (0, -.14), (0, -.02), (.03, 0)):
        L.append([(x, y, BZ + z) for x, y in outline_board(q)][::-1])
    loft("BoardS", L, board_mat(), smooth=False)
    edge = M("Pad", GOLD, .25, metal=1.0)
    chip = qfp("Chip", 1.30, 14, (0, .75, BZ), h=.16)
    qfp("Chip2", .62, 7, (-1.75, 2.45, BZ), h=.12)
    qfp("Chip3", .62, 7, (2.0, 2.35, BZ), h=.12)
    can = slab("Can", 1.15, 1.0, BZ, BZ + .22, M("CanM", (.70, .70, .74), .24, metal=1.0, bump=(35, .04)), .07, .035, (0, 2.45, 0))
    if busy:
        r = random.Random(11)
        pts = []
        keep = [(STICK_L[0], STICK_L[1], 1.30), (STICK_R[0], STICK_R[1], 1.30), (DPAD[0], DPAD[1], 1.25), (FACE[0], FACE[1], 1.75), (0, .75, 1.02), (0, 2.45, .85), (-1.75, 2.45, .62), (2.0, 2.35, .62)]
        while len(pts) < 78:
            x, y = round(r.uniform(-6.2, 6.2) / .17) * .17, round(r.uniform(-1.8, 2.9) / .17) * .17
            if any(math.hypot(x - a, y - b) < c for a, b, c in keep) or any(abs(x - u) < .36 and abs(y - v) < .30 for u, v in pts) or (y < -.55 and abs(x) > 3.2) or abs(x) < .6 and y < -1.4:
                continue
            pts.append((x, y))
            smd(r.choice("rrccd"), (x, y, BZ), r.choice((0, pi / 2)), 1.15)
        paths = [route(a, min([p for p in pts if p != a], key=lambda q: abs(math.hypot(q[0] - a[0], q[1] - a[1]) - 1.2))) for a in pts[:60]]
        traces(paths, .050, BZ + .006)
        vias(r, [p[1] for p in paths if len(p) > 2], BZ)
    if pads:
        for c in BTNS:
            E = B.empty("PadE", (c[0], c[1], 0)); contact_pad(E)
    for o in set(bpy.data.objects) - before:
        if not o.parent and o != R:
            o.parent = R
    return R


LANE_L = [(STICK_L[0], STICK_L[1] - 1.35), (STICK_L[0], STICK_L[1] - 1.62), (STICK_L[0] + .45, STICK_L[1] - 1.95), (-2.0, -.20 + .85), (-.95, .65)]


class Pad:
    """The whole controller. opts: clear (node group for the see-through sweep), open(t) lifts the top parts, stick(t), button(t), spin(t)."""

    def __init__(self, S, clear=None, stick=None, rstick=None, press=None, spinL=None, spinR=None, inside=False, move=None, rot=None, bottom=True, top=True, color=YELLOW, lift=None, hidef=False):
        self.S = S
        R = self.root = B.empty("Pad")
        R.rotation_mode = "XYZ"
        if move:
            B.track(R, "location", move, S)
        if rot:
            B.track(R, "rotation_euler", rot, S)
        z = spinL or (lambda t: 0)
        ym = plastic("ShellY", color, .30, clear=clear)
        ym2 = plastic("ShellY2", tuple(c * k for c, k in zip(color, (1.0, .90, .9))), .34)      # the bottom stays solid: x-ray through the top only, so the fingers under the handles stay hidden (seen through, they read as orange glitches)
        self.top = B.empty("TopE"); self.top.parent = R
        if lift:
            B.track(self.top, "location", lambda t: (0, 0, lift(t)), S)
        if top:
            solid("shell_top", ym, self.top)
        if bottom:
            solid("shell_bottom", ym2, R)
        lf = lambda k: (None if not lift else (lambda t: k * lift(t)))
        self.sl = Stick(S, STICK_L, stick, R, inside, lift=lf(.62))
        self.sr = Stick(S, STICK_R, rstick, R, inside, lift=lf(.62))
        self.btn = [Button(S, c, press if i == 3 else None, R, pads=False, dome=inside, lift=lf(.45)) for i, c in enumerate(BTNS)]
        dm = M("DpadM", (.035, .045, .16), .34, coat=.3)
        de = B.empty("DpE", (DPAD[0], DPAD[1], 1.66)); de.parent = self.top
        solid("dpad", dm, de)
        for sx in (-1, 1):
            o = slab("Mid", 1.0, .46, 1.0, 1.50, M("MidM", (.035, .045, .16), .34, coat=.3), .22, .06, (sx * 1.05, 1.9, 0)); o.parent = self.top
            g = solid("trigger", M("TrigM", BLUE, .34, coat=.3), R, (sx * 4.75, 3.55, .62))
        o = B.prim("cylinder", "Home", M("HomeM", CREAM, .25, coat=.6), (0, 2.75, 1.36), radius=.36, depth=.24, vertices=64); B.bevel(o, .05, 4); o.parent = self.top
        if inside:
            main_board(R)
            self.mL = Motor(S, MOTOR["L"], z, True, R, yaw=-.20, pitch=.16)
            self.mR = Motor(S, MOTOR["R"], spinR or z, False, R, yaw=.20, pitch=.16)
            b = slab("Battery", 5.2, 2.9, -1.55, -.72, M("BattM", (.05, .40, .62), .4, coat=.3), .25, .12, (0, .6, 0)); b.parent = R
