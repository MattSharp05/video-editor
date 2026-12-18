"""The whole watch: train, bridges, case, dial, hands, light and camera (units and colours: parts.py)."""
from parts import *      # noqa: F401,F403
from parts import B, X, N, M, State, Vector, Matrix, math_, flat, lathe, rim, rod, circle, capsule, curve_pts, jewel, screw, wheel, pinion, spin, text, fillet   # noqa: F401

# tooth phases that make every pair mesh when the last gear stands at th = 0 (worked out in mesh_phase)
RATIO = {"esc": 1.0, "fourth": -1 / 10, "third": 1 / 75, "centre": -1 / 600, "barrel": 1 / 4800}     # clockwise degrees per degree of the last gear


def mesh_phase(n1, a1, n2, d):
    """Rotation of gear 2 (n2 teeth) so its gap faces a tooth of gear 1 (n1 teeth, turned by a1) along direction d (radians)."""
    f = ((d - a1) / (2 * pi / n1)) % 1                     # where the line of centres falls within gear 1's pitch
    g = (.5 - f) % 1                                       # gear 2 turns the other way: mirrored position, half a pitch on
    return d + pi - g * 2 * pi / n2


def dirn(a, b):
    v = b - a
    return math.atan2(v.y, v.x)


# chain: barrel -> centre pinion (same arbor: centre wheel) -> third pinion (third wheel) -> fourth pinion (fourth wheel) -> last pinion
A_BAR = 0.0
A_CP = mesh_phase(80, A_BAR, 10, dirn(BAR, O))
A_CWH = 0.0
A_TP = mesh_phase(80, A_CWH, 10, dirn(O, T))
A_TW = 0.0
A_FP = mesh_phase(75, A_TW, 10, dirn(T, F))
A_FW = 0.0
A_EP = mesh_phase(80, A_FW, 8, dirn(F, E))


class Watch:
    """The movement. th(t): last gear, clockwise degrees; beta(t): swinging wheel; phi(t): fork (from escapement.run)."""

    def __init__(self, S, th=None, beta=None, phi=None, wind=.85, windfn=None, bridges=True, plate=True, bal=True, cock=True, ratchet=True, hair=True, fk=True, winder=True,
                 train=True, only=None, hide=()):
        self.S = S
        self.root = B.empty("Watch")
        r = self.root
        th = th or (lambda t: 0.0)
        self.w = {}
        if plate:
            self.plate = make_plate(r)
        if train:
            self.bar, self.arb, self.spring = barrel(r, wind, S if windfn else None, windfn, ratchet)
            c = wheel("Centre", 80, 5.2, 3.05, O, M("gold:centre"), .62, 5, .20, parent=r, a0=.2)
            pinion("CentreP", 10, .75, .30, 1.15, c, A_CP, (.0, 3.75))
            t3 = wheel("Third", 75, 4.3125, 2.0, T, M("gold:third"), .55, 5, .20, parent=r, a0=.5)
            pinion("ThirdP", 10, .65, 2.70, 3.45, t3, A_TP, (.1, 3.95))
            f4 = wheel("Fourth", 80, 4.0, 1.15, F, M("gold:fourth"), .50, 5, .18, parent=r, a0=.1)
            pinion("FourthP", 10, .575, 1.65, 2.50, f4, A_FP, (-1.0, 3.6))
            es = escape_wheel(r)
            es.children[0].rotation_euler = es.children[0].rotation_euler
            for ch in es.children:
                if ch.name.startswith("EscP") and not ch.name.startswith("EscPAr"):
                    ch.rotation_euler = (0, 0, A_EP)
            self.w = {"barrel": self.bar, "centre": c, "third": t3, "fourth": f4, "esc": es}
            # escapement close-ups: the centre wheel's teeth pass 0.3 above the entry jewel (overlapping it in plan by 0.15),
            # which from a low camera reads as the jewel caught in the wrong gear, so those shots leave it out
            for o in (c, t3, f4):
                for ch in o.children:
                    if ch.name.startswith(tuple(hide)):
                        ch.hide_render = ch.hide_viewport = True
            self.turn(th)
        if fk:
            self.fork = fork(r)
            if phi:
                spin(self.fork, phi, S)
        if bal:
            self.bal, self.hair = balance(r, hair, S, beta, hair)
            if beta:
                spin(self.bal, beta, S)
        if winder:
            self.winder = winding(r)
        if bridges:
            make_bridges(r, cock, ratchet)

    def turn(self, th, train=None):
        """train(t): override for the gears above the last one, in last-gear degrees (a speeded-up view)."""
        for k, o in self.w.items():
            f = th if k == "esc" or not train else train
            B.track(o, "rotation_euler", lambda t, k=k, f=f: -rad(f(t) * RATIO[k]), self.S, index=2)


def make_plate(parent):
    r = PLATE_R
    holes = []
    o = flat("Plate", [circle(r, 200)] + holes, -.9, 0, M("teal"), .12, 4, parent=parent)
    lathe("PlateRim", rim(r - .02, r + .55, -1.0, .35, .08), M("goldp"), 200, parent=parent)
    for c, rr in ((BAR, 6.35), (BAL, 5.45), (F, 4.35), (E, 2.95)):          # turned sinks round the moving parts
        lathe("Sink", rim(rr, rr + .16, -.1, .06, .05), M("tealp"), 160, (*c, 0), parent)
    for c in (O, T, F, E, P, BAL):
        jewel(c, .05, .36 if c is not BAL else .42, parent)
    for a in (28, 152, 208, 268, 330):
        q = v2(13.9, a)
        screw(q, .02, .55, parent, a)
    for s in (-1, 1):                                        # stops for the fork
        q = P + v2(X.D - X.RHO - 1.25, LINE) + v2(s * .62, LINE + 90)
        rod("Bank", .16, 0, 2.6, M("goldp"), (*q, 0), parent)
    return o


def arm(name, ctrl, z0, z1, parent, n=12):
    pts, w = curve_pts(ctrl, n)
    return flat(name, [capsule(pts, w)], z0, z1, M("pearl"), .11, 4, parent=parent)


def make_bridges(parent, cock=True, ratchet=True):
    """Slim finger bridges: they hold every top jewel and leave the gears in view."""
    def foot(q, z):
        rod("Foot", .62, 0, z, M("pearl"), (*q, 0), parent, .08, 40)
        screw(q, z + .42, .50, parent, q.x)
    # centre + third + fourth, one long curved finger per arbor from the left rim
    z = 3.95
    a1 = v2(13.6, 196)
    arm("BrA", [(*a1, .75), (-8.6, -3.6, .55), (T.x, T.y, .70)], z, z + .42, parent); foot(a1, z)
    a2 = v2(13.4, 247)
    arm("BrB", [(*a2, .75), (-2.6, -9.6, .50), (F.x, F.y, .66)], z, z + .42, parent); foot(a2, z)
    a3 = v2(13.4, 297)
    arm("BrC", [(*a3, .75), (5.6, -9.0, .50), (E.x, E.y, .62)], z - .25, z + .17, parent); foot(a3, z - .25)
    q = v2(12.6, 324)
    arm("BrD", [(*q, .70), (8.2, -5.6, .42), (P.x, P.y, .55)], 3.45, 3.80, parent)
    rod("Foot", .58, 0, 3.45, M("pearl"), (*q, 0), parent, .08, 40); screw(q, 3.80, .46, parent, 1)
    a5 = v2(13.4, 66)
    arm("BrE", [(*a5, .75), (3.0, 6.2, .55), (O.x, O.y, .74)], z, z + .42, parent); foot(a5, z)
    for c, zz in ((O, z), (T, z), (F, z), (E, z - .25)):
        jewel(c, zz + .40, .34, parent)
    jewel(P, 3.78, .30, parent)
    if cock:
        a4 = v2(13.7, 22)
        arm("Cock", [(*a4, .95), (11.2, 3.3, .85), (9.4, 1.5, .62), (BAL.x, BAL.y, .80)], 6.15, 6.70, parent)
        rod("CockF", .9, 0, 6.15, M("pearl"), (*a4, 0), parent, .08, 48); screw(a4, 6.70, .60, parent, .7)
        jewel(BAL, 6.68, .42, parent)


def winding(parent):
    """Crown wheel, stem and crown. Returns (crown wheel empty, stem empty); the stem lies along x."""
    c = B.empty("CrownW", (*CW, 0)); c.parent = parent
    o = flat("CrownWT", [gear_loop(28, 2.8, True)] + spokes(.9, 2.05, 5, .42, .36, 0, .15), 3.42, 3.68, M("brushed"), .03, 2, parent=c)
    o.rotation_euler = (0, 0, mesh_phase(42, 0, 28, dirn(BAR, CW)))
    screw((0, 0), 3.70, .62, c, .9)
    rod("CrownWA", .35, .0, 3.4, M("steel"), parent=c)
    s = B.empty("Stem", (0, 0, 2.28)); s.parent = parent
    turn = Matrix.Rotation(-pi / 2, 4, "Y")                    # local z -> -x
    for ob in (rod("StemR", .30, 7.6, 18.2, M("steel"), parent=s), flat("WindP", [gear_loop(12, 1.05, True)], 8.35, 8.95, M("pinion"), .03, 2, parent=s)):
        ob.matrix_local = turn
    k = flat("Crown", [[(q * cos(a), q * sin(a)) for a, q in ((2 * pi * i / 144, 2.45 + .13 * math.copysign(abs(sin(2 * pi * i * 24 / 144)) ** .6, sin(2 * pi * i * 24 / 144))) for i in range(144))]],
             18.4, 20.7, M("goldp"), .22, 4, parent=s)
    k.matrix_local = turn
    k2 = lathe("CrownN", rim(.2, 1.5, 17.0, 18.5, .1), M("steel"), 64, parent=s)
    k2.matrix_local = turn
    return c, s


CASE_R = 17.6


def case(parent, back=False):
    """Polished case ring and lugs; the dial side is at negative z."""
    m = M("steel")
    prof = [(15.85, -2.6), (16.2, -3.2), (16.9, -3.35), (17.5, -2.7), (18.05, -1.4), (18.15, 1.2), (18.05, 4.4), (17.5, 6.4), (16.9, 7.2), (16.2, 7.3), (15.85, 6.8)]
    lathe("CaseR", prof, m, 220, parent=parent, sharp=50)
    for sy in (-1, 1):
        for sx in (-1, 1):
            pts = [(0, -1.5), (4.6, -1.9), (7.0, -.7), (8.1, 1.2), (7.9, 2.0), (6.4, 2.0), (4.2, 1.5), (0, 2.8)]
            o = flat("Lug", [fillet([Vector(p) for p in pts], .8, 6, 12)], -1.2, 1.2, m, .35, 5, parent=parent)
            o.matrix_local = Matrix.Translation((sx * 9.3, sy * 14.4, .2)) @ Matrix.Rotation(sy * pi / 2, 4, "Z") @ Matrix.Rotation(pi / 2, 4, "X") @ Matrix.Scale(-1, 4, (0, 1, 0))


def strap(parent, length=60):
    """Orange-tan strap running off both ends, dipping away from the viewer (towards +z, the wrist)."""
    m = B.CACHE.get("M:strap")
    if not m:
        m = B.CACHE["M:strap"] = B.mat("Strap", (.70, .05, .24), .5, bump=(5, .35), noise=(1.4, (.55, .03, .18), .6))   # berry: orange is the push's colour, and cream was pale on peach
    th = B.mat("Thread", (1, .90, .80), .7)
    for sy in (-1, 1):
        n, w = 44, 8.0
        loops = []
        for i in range(n + 1):
            u = i / n
            y, z = 17.2 + length * u * (1 - .25 * u), .4 + 22 * u ** 1.8
            ww = w - 1.2 * min(1, u * 2)
            loops.append([(x * sy, sy * y, z + dz) for x, dz in ((-ww, -.5), (-ww + .4, -1.15), (0, -1.45), (ww - .4, -1.15), (ww, -.5), (ww, .7), (-ww, .7))])
        vs = [p for l in loops for p in l]
        k = len(loops[0])
        fs = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n) for j in range(k)] + [tuple(range(k))[::-1], tuple(range(n * k, n * k + k))]
        o = B.mesh("Strap", vs, fs, m)
        o.data.set_sharp_from_angle(angle=rad(50))
        B.subsurf(o, 2)
        o.parent = parent
        for side in (-1, 1):
            for i in range(26):
                u = .02 + i * .028
                y, z = 17.2 + length * u * (1 - .25 * u), .4 + 22 * u ** 1.8
                ww = (w - 1.2 * min(1, u * 2)) - .95
                q = B.prim("uv_sphere", "St", th, (side * ww, sy * y, z - 1.28), radius=1, segments=10, ring_count=6)
                q.scale = (.11, .46, .12)
                q.parent = parent
    for sy in (-1, 1):
        o = rod("Bar", .55, -8.2, 8.2, M("steel"), parent=parent)
        o.matrix_local = Matrix.Translation((0, sy * 18.2, .5)) @ Matrix.Rotation(pi / 2, 4, "Y")


def dial(parent, S=None, sec=None, minute=None, hour=None, glass=True, sub=True):
    """Teal dial with raised gold marks, at negative z (seen from below the movement). Angles in degrees clockwise as the wearer sees it."""
    D = B.empty("Dial"); D.parent = parent
    D.rotation_euler = (0, pi, 0)                              # now local +z faces the wearer, +x is 3 o'clock
    sunr = cached("dialsun", lambda: grain(B.mat("DialSun", (.02, .50, .50), .26, metal=.75, coat=.6, spec=.6), "ray", 60, .12, (.18, .34)))
    R = 15.85
    flat("DialP", [circle(R, 200), circle(.35, 24), circle(.2, 24, (0, -7))], 1.0, 1.35, sunr, .04, 3, parent=D)
    lathe("DialRing", [(14.2, 1.35), (15.9, 1.35), (15.9, 2.35), (15.5, 2.35)], cached("flange", lambda: B.mat("Flange", (.86, .88, .86), .3, metal=.3, coat=.5)), 200, parent=D)
    for i in range(60):
        a = 90 - 6 * i
        big = i % 5 == 0
        if big and i == 30:
            continue
        L, w = (2.5, .42) if big else (.65, .07)
        if i == 0:
            w = .95
        r0 = 13.55 - L
        o = flat("Mark", [[(r0, -w), (13.55, -w), (13.55, w), (r0, w)]], 1.35, 1.35 + (.42 if big else .10), M("goldp") if big else cached("cream", lambda: B.mat("CreamI", (.95, .92, .84), .4)), .10 if big else .02, 3, parent=D)
        o.rotation_euler = (0, 0, rad(a))
        if i == 0:
            g = flat("Mark", [[(r0 - .1, -.12), (13.7, -.12), (13.7, .12), (r0 - .1, .12)]], 1.6, 1.8, sunr, .02, 2, parent=D)
            g.rotation_euler = (0, 0, rad(a))
    if sub:                                                    # small seconds at six
        c = (0, -7.0)
        lathe("SubR", rim(4.15, 4.42, 1.30, 1.50, .05), M("goldp"), 128, (*c, 0), D)
        cr = cached("cream", lambda: B.mat("CreamI", (.95, .92, .84), .4))
        flat("SubF", [circle(4.2, 128), circle(.2, 24)], 1.30, 1.375, cached("subface", lambda: grain(B.mat("SubFace", (.93, .91, .84), .42, coat=.3), "ring", 30, .12)), .01, 2, (*c, 0), D)
        for i in range(60):
            L = .85 if i % 5 == 0 else .42
            o = flat("SubM", [[(3.95 - L, -.055 if i % 5 else -.10), (3.95, -.055 if i % 5 else -.10), (3.95, .055 if i % 5 else .10), (3.95 - L, .055 if i % 5 else .10)]], 1.375, 1.395, cached("ink", lambda: B.mat("Ink", (.01, .10, .12), .5)), .004, 1, (*c, 0), D)
            o.rotation_euler = (0, 0, rad(90 - 6 * i))
    H = {}
    wht = cached("handw", lambda: B.mat("HandW", (.95, .94, .90), .22, metal=.2, coat=.6))
    hh = [(-.42, -1.6), (.42, -1.6), (.62, 5.4), (0, 8.2), (-.62, 5.4)]
    mh = [(-.34, -2.0), (.34, -2.0), (.50, 8.6), (0, 12.3), (-.50, 8.6)]
    for nm, lp, z in (("hour", hh, 2.0), ("min", mh, 2.45)):
        o = flat("H" + nm, [fillet([Vector(p) for p in lp], .2, 4)], z, z + .22, wht, .08, 3, parent=D)
        o2 = lathe("Hc" + nm, rim(.1, .95 if nm == "hour" else .8, z, z + .26, .05), M("goldp"), 48, parent=D)
        H[nm] = o
    lathe("Cap", [(0, 1.3), (.42, 1.3), (.42, 2.95), (.30, 3.05), (0, 3.05)], M("goldp"), 40, parent=D, closed=False)
    s = B.empty("SecH", (0, -7.0, 0)); s.parent = D
    flat("HsecA", [[(-.10, -1.3), (.10, -1.3), (.085, 3.7), (-.085, 3.7)]], 1.75, 1.88, M("orangeh"), .03, 2, parent=s)
    flat("HsecB", [circle(.36, 32, (0, -1.35))], 1.75, 1.88, M("orangeh"), .03, 2, parent=s)
    lathe("HsecC", [(0, 1.3), (.16, 1.3), (.16, 1.7), (.40, 1.72), (.40, 1.95), (0, 1.98)], M("orangeh"), 32, parent=s, closed=False)
    H["sec"] = s
    for k, fn in (("sec", sec), ("min", minute), ("hour", hour)):
        if fn and S:
            B.track(H[k], "rotation_euler", lambda t, fn=fn: -rad(fn(t)), S, index=2)
    if glass:
        g = cached("glass", lambda: thin_glass())
        o = lathe("Crystal", [(0, 4.25), (6, 4.15), (11, 3.85), (14.5, 3.4), (15.9, 3.0)], g, 160, parent=D, closed=False)
        o.visible_shadow = False
    return D, H


def thin_glass():
    m = bpy.data.materials.new("Glass")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    fr, gl, tr, mx, o = N(nt, "Fresnel"), N(nt, "BsdfGlossy"), N(nt, "BsdfTransparent"), N(nt, "MixShader"), N(nt, "OutputMaterial")
    fr.inputs["IOR"].default_value = 1.22
    gl.inputs["Roughness"].default_value = .02
    nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    return m


# ---------- light, camera ----------
def orbit(c, r, a, el):
    """a = 0 looks from the bottom of the picture (-y); el = height above the plate."""
    a, el = rad(a), rad(el)
    return Vector((c[0] + r * sin(a) * cos(el), c[1] - r * cos(a) * cos(el), c[2] + r * sin(el)))


def cam(S, fn, lens=60, fstop=None, focus=None, win=0.0, wout=0.0, shift=-.07):
    from mathutils import Quaternion

    def f(t):
        r = fn(t)
        loc, tgt = Vector(r[0]), Vector(r[1])
        a = win * (1 - B.out(t, 0, .13, 2)) if win else 0
        if wout:
            k = B.clamp((t - (S.dur - .11)) / .11)
            a += wout * k * k
        v = Quaternion((0, 0, 1), a) @ (tgt - loc)
        return (loc, loc + v) + tuple(r[2:])
    c = B.camera(f, S, lens, fstop, focus)
    c.data.shift_y = shift
    return c


def sky(low=(1.0, .42, .20), high=(1.0, .86, .66), k=.62):
    """Bright coloured studio: what the metals reflect."""
    B.world(low, k, high)


def room(color=(1.0, .30, .12), z=-14, size=400, color2=(1.0, .50, .16)):
    """A big softly shaded coloured floor under the movement."""
    m = B.mat("Room", color, .75, spec=.2)
    nt = m.node_tree
    tc, ln, mr, mx = N(nt, "TexCoord"), N(nt, "VectorMath", operation="LENGTH"), N(nt, "MapRange"), N(nt, "Mix", data_type="RGBA")
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 8, 60
    mx.inputs["A"].default_value, mx.inputs["B"].default_value = (*color2, 1), (*color, 1)
    nt.links.new(mr.outputs[0], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], B.bsdf(m).inputs["Base Color"])
    return B.prim("plane", "Room", m, (0, 0, z), size=size)


def light(target=(0, 0, 2), r=30, key=1.0, fill=1.0, rimk=1.0, az=-35, warm=(1, .90, .76), cool=(.80, .92, 1.0)):
    """Big soft warm key, pale fill, narrow rim: full light on the subject. Scales with r."""
    t = Vector(target)
    q = r * r
    d = lambda a, e: orbit((0, 0, 0), 1, a, e)
    return (B.area("Key", t + d(180 + az, 52) * r, t, 11 * key * q, r * .75, warm),
            B.area("Fill", t + d(30, 38) * r, t, 3.2 * fill * q, r * .9, cool),
            B.area("Rim", t + d(105, 22) * r, t, 9 * rimk * q, r * .12, (1, 1, 1), size_y=r * .9))
