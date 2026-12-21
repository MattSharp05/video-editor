"""How a car engine makes a car go: 26 shots. Units, colours and models: parts.py (engine) and world.py (the rest).

    Blender -b --factory-startup -P scenes.py -- --shot s05 [--frames all] [--scale 100] [--resume]

Every motion is a function of seconds, cued by spoken words, and every engine part, dot, flame and puff is placed from one
number, the crank angle c (0-180 in, 180-360 squeeze, 360 spark, 360-540 push, 540-720 out)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *   # noqa: F401,F403,E402

HERE = os.path.dirname(os.path.abspath(__file__))
K = .25
shot = lambda n, s=16: B.shot(n, "cycles", s)


def L(t, r, k=1.0):
    return lights(t, r, key=K * k, fill=K * 1.6 * k, rim=K * k)


def ramp(*pts):
    """Smooth-ish piecewise path through (time, value): monotone cubic, no overshoot."""
    P = sorted(pts)
    n = len(P)
    d = [(P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0]) for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]

    def f(t):
        if t <= P[0][0]:
            return P[0][1] + m[0] * (t - P[0][0])
        if t >= P[-1][0]:
            return P[-1][1] + m[-1] * (t - P[-1][0])
        i = next(j for j in range(n - 1) if t <= P[j + 1][0])
        h = P[i + 1][0] - P[i][0]
        x = (t - P[i][0]) / h
        return (2 * x ** 3 - 3 * x * x + 1) * P[i][1] + (x ** 3 - 2 * x * x + x) * h * m[i] + (3 * x * x - 2 * x ** 3) * P[i + 1][1] + (x ** 3 - x * x) * h * m[i + 1]
    return f


def section(S, ca, cut=0.0, floor=True, **kw):
    """Studio, engine cut open at y = cut (number or fn)."""
    studio()
    g, sock = shared_value("Cut", cut(0) if callable(cut) else cut)
    State.cut = g
    if callable(cut):
        B.track(sock, "default_value", cut, S)
    State.cut_piston = kw.pop("cut_piston", False)
    if floor:
        floor_disc()
    return Engine(S, ca, **kw)


def move(S, a, b, ta, tb, lens=40, fstop=None, t0=0.0, t1=None, shake=None):
    """Camera eased from orbit a to orbit b: a, b = (distance, yaw, pitch); ta, tb = targets."""
    t1 = t1 or S.dur + .3

    def f(t):
        k = B.smooth(t, t0, t1) * .6 + B.clamp((t - t0) / (t1 - t0)) * .4
        d, y, p = B.lerp(a, b, k)
        tg = Vector(B.lerp(ta, tb, k))
        if shake:
            q = shake(t)
            tg = tg + Vector((sin(61 * t), 0, sin(83 * t + 1))) * q
        return orbit(tg, d, y, p), tuple(tg), lens
    return cam(S, f, lens, fstop)


big = lambda k: k if k > .3 else 0.0            # never leave a speck of an arrow
V = 170.0                                       # the car's speed, cm/s


@shot("s01")
def s01(S):
    """Hook: the red car rolls along, side cut open, orange pistons pumping up and down beside its turning front wheel."""
    outdoors(S)
    x = lambda t: -300 + V * t
    Car(S, x, lambda t: 40 + 430 * t, fire=True)
    f = lambda t: B.smooth(t, .1, S.dur + .4)
    tg = lambda t: (x(t) + B.lerp(40, 50, f(t)), 0, B.lerp(46, 42, f(t)))
    cam(S, lambda t: (orbit(tg(t), B.lerp(310, 195, f(t)), -20 + 8 * t / S.dur, 7), tg(t), 40))


@shot("s02")
def s02(S):
    """'But a car's wheels spin around!': low beside the front wheel, pistons still pumping behind it."""
    outdoors(S)
    x = lambda t: V * t
    Car(S, x, lambda t: 300 + 430 * t, fire=True)
    cam(S, lambda t: (orbit((x(t) + 60, -20, 36 - 4 * t / S.dur), 135 - 14 * t / S.dur, -30 + 26 * B.smooth(t, 0, S.dur), 5), (x(t) + 60, -20, 36 - 4 * t / S.dur), 34))


@shot("s03")
def s03(S):
    """Hero: one orange piston standing on its skirt, rings shining, three more behind."""
    studio()
    floor_disc(-3.8)
    for k, (px, py) in enumerate(((0, 0), (-9.5, 13), (10.5, 15), (1.5, 27))):
        p = piston(f"P{k}")
        p.location = (px, py, 0)
        p.rotation_euler = (0, 0, .25 + .3 * k)
        if k == 0:
            B.track(p, "rotation_euler", lambda t: (0, 0, -.5 + .75 * t / S.dur), S)
    L((0, 0, 0), 30, 1.1)
    move(S, (31, -22, 20), (24, -8, 14), (0, 0, 1.2), (0, 0, .6), fstop=2.8)


@shot("s04")
def s04(S):
    """Showpiece 'the slice': the closed engine splits, its front half slides away, and the piston slides in its tube."""
    section(S, lambda t: 30 + 250 * t, crank_front=False)
    # the front half: the same solids again, really cut at y = 0 (a shader cut slips against a moving part)
    half = lambda t: 26 * B.smooth(t, .03, .85)
    side = lambda t: 70 * B.smooth(t, .28, 1.2)
    old, before = State.cut, set(bpy.data.objects)
    State.cut, State.tag = None, "F"
    B.CACHE.pop("head_block", None)
    head_block()
    cam_cover()
    port_pipes()
    State.cut, State.tag = old, ""
    B.CACHE.pop("head_block", None)
    root = B.empty("FrontHalf")
    for o in set(bpy.data.objects) - before - {root}:
        if o.type == "MESH":
            keep = box("Keep", -80, 80, -80, -.004, -80, 80, None, r=.1, b=.01)
            keep.matrix_world = o.matrix_world.inverted() @ keep.matrix_world if o.matrix_world != Matrix() else keep.matrix_world
            bool_cut(o, keep, "INTERSECT")
            keep.hide_render = True
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before - {root}:
        if o.parent is None and not o.name.startswith("Keep"):
            o.parent = root
    root.scale = (1.002, 1, 1.002)                 # a hair bigger: two faces in one place would ghost
    B.track(root, "location", lambda t: (side(t), -.03 - half(t), 0), S)
    L((0, 0, 14), 70)
    move(S, (100, -30, 14), (66, -12, 8), (0, 0, 14), (0, 0, 15))


@shot("s05")
def s05(S):
    """Macro: the cam turns, pushes the blue valve down, and the little door opens."""
    to = S.cue("opens")
    ca = ramp((0, 706), (to, 758), (S.dur, 794))
    section(S, ca, floor=False)
    Gas(S, lambda t: max(ca(t) - 720, .01))
    L((-4, 0, 28), 34, 1.1)
    move(S, (34, -4, 6), (30, -16, 4), (-3.4, 0, 28.0), (-3.0, 0, 26.6), fstop=5.6)


@shot("s06")
def s06(S):
    """The piston falls; blue air and green fuel stream in round the open door."""
    tf = S.cue("falling")
    ca = ramp((0, 62), (tf, 78), (S.dur, 168))
    section(S, ca)
    Gas(S, ca)
    L((0, 0, 18), 62)
    arrow("Down", [(0, -6.2, 3), (0, -6.2, -3.4)], .8, (1, 1, 1), S, lambda t: B.out(t, tf - .05, tf + .2) * (1 - ss(t, S.dur - .3, S.dur)), loc=lambda t: (0, 0, pin_z(ca(t)) - .3))
    move(S, (60, -14, 8), (64, 4, 5), (-2, 0, 22), (-1, 0, 20.5))


@shot("s07")
def s07(S):
    """Showpiece 'under the doors': from inside the tube, looking up; the blue door shuts flush with the roof."""
    ts = S.cue("shuts")
    ca = ramp((0, 104), (ts - .35, 128), (ts + .12, 205), (ts + .3, 217), (S.dur, 222))
    studio()
    e = Engine(S, ca, rod=False, crank=False)
    for o in (e.piston, *e.piston.children):       # the lens stands where the piston is
        o.hide_render = True
    eye = (3.6, -1.2, 19.6)
    Gas(S, ca, n_air=42, n_fuel=16, r=(.18, .21), clear=lambda v: min(ss((v - Vector(eye)).length, 4.6, 5.4), ss((v - valve_axis(-1)[0]).length, 2.2, 2.8)))   # out of the lens and off the door
    for x, y, en, c in ((-2.6, -3.2, 1100, (1, .88, .74)), (3.0, 2.4, 800, (.74, .84, 1)), (2.6, -3.2, 600, (1, .75, .9))):
        p = B.point("In", (x, y, 15.2), en, .8, c)
        p.visible_glossy = False
    port = port_path(-1)
    q = B.point("PortLight", tuple(port[len(port) // 3]), 1300, .4, (.75, .90, 1.0))   # daylight down the pipe: the gap glows
    q.visible_glossy = False
    f = lambda t: t / S.dur
    cam(S, lambda t: ((eye[0] - .3 * f(t), eye[1], eye[2] + .1 * f(t)), (-1.8, 0.1, 22.6), 18))


@shot("s08")
def s08(S):
    """The piston rises and the dots crowd together; a warm glow grows."""
    tr = S.cue("rising")
    ca = ramp((0, 215), (tr, 232), (S.cue("squeezes") + .5, 318), (S.dur, 345))
    section(S, ca)
    Gas(S, ca)
    L((0, 0, 18), 62)
    arrow("Up", [(0, -6.2, -3.4), (0, -6.2, 3)], .8, (1, 1, 1), S, lambda t: B.out(t, tr - .05, tr + .2) * (1 - ss(t, S.dur - .3, S.dur)), loc=lambda t: (0, 0, pin_z(ca(t)) - .3))
    move(S, (64, 6, 5), (56, -8, 6), (0, 0, 20.5), (0, 0, 22.5))


@shot("s09")
def s09(S):
    """Macro at the plug's tip: blue-white arcs jump the gap, with the packed dots standing round it."""
    ts = S.cue("spark")
    ca = lambda t: 328 + 14 * t / S.dur
    section(S, ca, floor=False)
    tl = S.cue("lights")
    burn = lambda t: 2.0 * ss(t, tl - .1, S.dur + .1)          # the first flame starts in the gap while the arc still burns
    Gas(S, ca, burn=burn, clear=lambda v: max(ss(abs(v.x), 1.05, 1.5), ss(v.y, .5, 1.1)))   # nothing stands in front of the gap
    Fire(S, ca, burn, n=0, light=.25)
    spark_fx(S, ts, tl - ts + .45)
    L((0, 0, 23), 22, .9)
    move(S, (11, -16, 5), (7.6, -6, 3), (0, 0, 23.1), (0, 0, 22.9), fstop=8)


@shot("s10")
def s10(S):
    """The flame spreads out from the spark and eats up the dots."""
    ca = lambda t: 342 + 32 * t / S.dur
    section(S, ca, floor=False)
    burn = lambda t: 2.0 + 5.0 * ss(t, 0, S.cue("super") + .25)
    Gas(S, ca, burn=burn, clear=lambda v: max(ss(abs(v.x), 1.3, 2.3), ss(v.y, -1.0, 0)))   # the young flame stays in view
    Fire(S, ca, burn, n=0)
    L((0, 0, 23), 40, .8)
    move(S, (25, -8, 10), (21, 8, 7), (0, 0, 22.6), (0, 0, 22.2))


@shot("s11")
def s11(S):
    """The hot gas swells: fire fills the growing space over the piston."""
    ca = ramp((0, 375), (S.cue("hot"), 390), (S.cue("swells"), 407), (S.dur, 424))
    section(S, ca)
    Fire(S, ca, lambda t: 30, n=80)
    L((0, 0, 20), 55, .8)
    move(S, (57, 10, 8), (61, -8, 6), (0, 0, 23), (0, 0, 22))


@shot("s12")
def s12(S):
    """'Shoves the piston down hard!': the big push, arrow riding the piston, camera kicked; the fire cools to grey."""
    ts = S.cue("shoves")
    th = S.cue("hard") + .12
    ca = ramp((0, 424), (ts, 429), (ts + .6, 478), (th, 526), (S.dur, 536))
    section(S, ca)
    cool = lambda t: ss(t, th - .4, th + .4)
    Fire(S, ca, lambda t: 30, cool=cool, n=80)
    Smoke(S, ca, show=cool)
    L((0, 0, 16), 60, .85)
    arrow("Push", [(0, -6.4, 4.4), (0, -6.4, -3.2)], .95, (1, 1, 1), S, lambda t: B.out(t, ts - .05, ts + .15) * (1 - ss(t, th, th + .2)), loc=lambda t: (0, 0, pin_z(ca(t)) + 1.5))
    move(S, (56, -10, 7), (64, -4, 5), (0, 0, 21.5), (0, 0, 19.8), shake=lambda t: .26 * ss(t, ts, ts + .08) * (1 - ss(t, ts + .2, th + .1)))


@shot("s13")
def s13(S):
    """Macro: the second cam pushes the pink valve; the other door opens."""
    to = S.cue("opens")
    ca = ramp((0, 512), (to, 556), (S.dur, 606))
    section(S, ca, floor=False)
    Smoke(S, ca)
    L((4, 0, 28), 34, 1.1)
    move(S, (34, 6, 6), (30, 16, 4), (3.4, 0, 29.6), (3.0, 0, 28.4), fstop=5.6)


@shot("s14")
def s14(S):
    """The piston rises and pushes the grey burned gas out of the pink pipe."""
    tr = S.cue("rising")
    ca = ramp((0, 604), (tr, 612), (S.dur, 706))
    section(S, ca)
    Smoke(S, ca)
    L((0, 0, 18), 62)
    arrow("Up", [(0, -6.2, -3.4), (0, -6.2, 3)], .8, (1, 1, 1), S, lambda t: B.out(t, tr - .05, tr + .2) * (1 - ss(t, S.dur - .3, S.dur)), loc=lambda t: (0, 0, pin_z(ca(t)) - .3))
    move(S, (64, 12, 6), (62, -4, 8), (1, 0, 20.5), (3, 0, 22.5))


# ---------- a straight push can't spin a wheel ----------
WHZ = -16.0


def straight_rig(S, press):
    """A piston in half a tube over a wheel on a stand; its arm's end pushes straight down on the tyre. press(t) 0..1."""
    studio()
    State.cut, _ = shared_value("Cut", 0.0)
    r = 12.0
    top = WHZ + r
    floor_disc(WHZ - r - 5)
    sl = lathe("Sleeve", [(BORE, 11), (BORE + 2.2, 11), (BORE + 2.2, 30), (BORE, 30), (BORE, 11)], block_mat(), 72)
    z = lambda t: top + 2.72 + 5.2 * (1 - press(t)) - .72 * press(t)
    p, a = piston("Pis"), con_rod("Arm")
    B.track(p, "location", lambda t: (0, 0, z(t) + ROD), S)
    B.track(a, "location", lambda t: (0, 0, z(t)), S)
    w = wheel("W", r, 7.0)
    w.location = (0, 0, WHZ)
    B.track(w, "scale", lambda t: (1 + .02 * press(t), 1, 1 - .06 * press(t)), S)
    st = steel()
    cyl_between("Ax", (0, -6.5, WHZ), (0, 6.5, WHZ), 1.0, st)
    for y in (-6, 6):
        box("Post", -1.2, 1.2, y - .7, y + .7, WHZ - r - 5, WHZ + 1.4, M("PostM", (.24, .10, .55), .4, clip=False), r=.5, b=.3)
    for s in (-1, 1):
        box("Hang", s * 9.4 - 2.9, s * 9.4 + 2.9, 1.2, 4.2, 17, 24, block_mat(), r=.6, b=.3)
        box("Col", s * 12 - 1.2, s * 12 + 1.2, 1.4, 4.0, WHZ - r - 5, 26, M("PostM", (.24, .10, .55), .4, clip=False), r=.5, b=.3)
    return z


@shot("s15")
def s15(S):
    """A piston pumps straight up and down in its tube over a still wheel; each arrow shows only on its own stroke."""
    pr = lambda t: .5 - .5 * cos(2 * pi * 1.15 * t)
    straight_rig(S, pr)
    a = S.cue("straight")
    dn = lambda t: sin(2 * pi * 1.15 * t)          # > 0 while it presses down
    on = lambda t: B.out(t, a - .5, a - .25)
    arrow("U", [(6.9, -5, 1.5), (6.9, -5, 8.5)], .8, (1, 1, 1), S, lambda t: big(on(t) * ss(-dn(t), .05, .35)))
    arrow("D", [(6.9, -5, 8.5), (6.9, -5, 1.5)], .8, (1, 1, 1), S, lambda t: big(on(t) * ss(dn(t), .05, .35)))
    L((0, 0, 4), 66)
    move(S, (80, -16, 8), (76, -10, 6), (1.5, 0, 9), (1.5, 0, 9))


@shot("s16")
def s16(S):
    """The arm pushes straight down on a wheel again and again; the tyre dents, the wheel never turns."""
    pr = lambda t: (.5 - .5 * cos(2 * pi * 1.4 * t)) ** .8
    straight_rig(S, pr)
    L((0, 0, -6), 60)
    arrow("Dn", [(5.6, -3, 7), (5.6, -3, -1.5)], .9, (1, 1, 1), S, lambda t: big(ss(sin(2 * pi * 1.4 * t), .05, .35)))
    move(S, (80, -34, 8), (74, -42, 9), (0, 0, 8), (0, 0, 8))


# ---------- arm and crank ----------
@shot("s17")
def s17(S):
    """The purple arm slides in from the front, onto the piston and the gold crank together; a steel pin locks it."""
    tj = S.cue("joins")
    c = 38.0
    e = section(S, lambda t: c, cut_piston=True, rod=False, crank_front=False)
    rod = con_rod()
    th = math.radians(c)
    home = Vector((R * sin(th), 0, R * cos(th)))
    k = lambda t: B.smooth(t, .05, tj - .05)
    B.track(rod, "location", lambda t: tuple(home + Vector((0, -16 * (1 - k(t)), 0))), S)
    rod.rotation_euler = (0, -math.asin(R * sin(th) / ROD), 0)
    pin = next(o for o in e.piston.children if o.name.startswith("PistonPin"))
    B.track(pin, "location", lambda t: (0, -15 * (1 - B.smooth(t, tj - .05, tj + .4)), 0), S)
    B.visible(pin, lambda t: t > tj - .12, S)
    L((0, 0, 12), 60)
    move(S, (62, -38, 12), (50, -20, 9), (1, 0, 12), (1, 0, 11))


def stand(S, ca):
    """The bent bar on two posts, with its arm and piston, out of the engine."""
    studio()
    floor_disc()
    cr, rod, p = crankshaft(front=True, half=2.3), con_rod(), piston()          # a wide throw, so gold shows on both sides of the arm
    pm = M("StandM", (.30, .42, .62), .4, clip=False)
    for y in (-7.6, 6.0):
        box("Post", -2.8, 2.8, y - .8, y + .8, -12.6, 25.0, pm, r=.6, b=.3)
    guide = lathe("Guide", [(BORE + .08, 7.0), (BORE + .5, 7.0), (BORE + .5, 24.5), (BORE + .08, 24.5), (BORE + .08, 7.0)], glass_mat("GuideM", (.86, .94, 1.0), .05), 72)
    guide.visible_shadow = False
    for z in (8.0, 23.4):                          # two rings hold the clear tube to the posts
        lathe("Clamp", [(BORE + .52, z - .5), (BORE + 1.1, z - .5), (BORE + 1.1, z + .5), (BORE + .52, z + .5), (BORE + .52, z - .5)], pm, 72)
        for y0, y1 in ((-7.0, -BORE - .8), (BORE + .8, 5.6)):
            box("ClampArm", -.9, .9, y0, y1, z - .45, z + .45, pm, r=.2, b=.1)
    B.track(cr, "rotation_euler", lambda t: (0, math.radians(ca(t)), 0), S)
    B.track(p, "location", lambda t: (0, 0, pin_z(ca(t))), S)
    B.track(rod, "location", lambda t: (R * sin(math.radians(ca(t))), 0, R * cos(math.radians(ca(t)))), S)
    B.track(rod, "rotation_euler", lambda t: (0, -math.asin(R * sin(math.radians(ca(t))) / ROD), 0), S)


@shot("s18")
def s18(S):
    """The gold bent bar from the side: straight, stepped out to the arm, then straight again; it turns."""
    stand(S, ramp((0, -45), (.9, -14), (1.7, 12), (S.dur, 150)))      # slow while the bend faces the viewer ("bent bar")
    L((0, 0, 6), 55)
    move(S, (62, -87, 6), (57, -76, 9), (0, -.6, 7), (0, -.6, 6.5))


@shot("s19")
def s19(S):
    """Fire pushes, and the push swings the crank round: a curved arrow follows it."""
    tt = S.cue("turns")
    ca = ramp((0, 372), (tt, 415), (S.dur, 560))
    section(S, ca)
    cool = lambda t: ss(ca(t), 500, 540)
    Fire(S, ca, lambda t: 30, cool=cool, n=80)
    Smoke(S, ca, show=cool)
    L((0, 0, 10), 62, .9)
    arrow("Turn", arc_pts((0, 0), 7.3, 20, 150, -5.0), .8, (1, 1, 1), S, lambda t: B.out(t, tt - .05, tt + .2))
    move(S, (62, 10, 6), (52, -6, 6), (0, 0, 7), (0, 0, 2.6))


@shot("s20")
def s20(S):
    """Two sneakers push bike pedals round, the same way as the crank."""
    ang = lambda t: 20 + 210 * t
    Z = -46.0
    studio()
    floor_disc(Z - 6)
    Pedals(S, ang)
    L((0, 0, 0), 95)
    arrow("Turn", arc_pts((0, 0), 25.5, 62, 128, -19.0), 1.5, (1, 1, 1), S, lambda t: B.out(t, .1, .35))
    move(S, (134, -20, 9), (116, -8, 6), (9, 0, 8), (9, 0, 4))


# ---------- gears ----------
@shot("s21")
def s21(S):
    """Showpiece 'the gears': the crank's gear turns two more on a teal plate, teeth meshing."""
    studio()
    plate = box("Plate", -19, 38, 3.4, 6.4, -44, 16, block_mat(), r=4, b=.6)
    g2 = M("Gold2M", (1.0, .42, .02), .24, metal=.35, coat=.6, clip=False)
    g3 = M("Gold3M", (.95, .06, .10), .24, metal=.3, coat=.6, clip=False)
    A, Bg, C = gear("A", 14, 1.1, 3.2, gold_mat()), gear("Bg", 28, 1.1, 3.2, g2), gear("Cg", 16, 1.1, 3.2, g3)
    rb, rc = 7.7 + 15.4, 15.4 + 8.8
    b0 = math.radians(125)                      # B sits down-right of A, C down-left of B (angles from up, clockwise)
    pb = Vector((rb * sin(b0), 0, rb * cos(b0)))
    c0 = math.radians(232)
    pc = pb + Vector((rc * sin(c0), 0, rc * cos(c0)))
    Bg.location, C.location = pb, pc
    a = lambda t: 1.1 + 2.6 * t
    pa, pB, pC = 2 * pi / 14, 2 * pi / 28, 2 * pi / 16
    # a tooth of A on the line to B must meet a gap of B, and so on down the train
    ang_b = lambda t: b0 + pi + pB / 2 - ((a(t) - b0)) * 14 / 28
    ang_c = lambda t: c0 + pi + pC / 2 - ((ang_b(t) - c0)) * 28 / 16
    for o, f in ((A, a), (Bg, ang_b), (C, ang_c)):
        B.track(o, "rotation_euler", lambda t, f=f: (0, f(t), 0), S)
    for q in (Vector((0, 0, 0)), pb, pc):
        cyl_between("Boss", q + Vector((0, 1.9, 0)), q + Vector((0, 5, 0)), 2.6, block_mat())
        cyl_between("Sh", q + Vector((0, -2.6, 0)), q + Vector((0, 5, 0)), 1.62, steel())
    for x, z in ((-16, 13), (35, 13), (-16, -41), (35, -41)):
        b = cyl_between("PB", (x, 2.7, z), (x, 4, z), 1.0, steel(), 6)
    # the crank and its arm stand in front and drive the first gear
    cr, rod, hold = crankshaft(front=False), con_rod(), B.empty("CrankHold", (0, -6.0, 0))
    pis = piston()
    B.track(pis, "location", lambda t: (0, 0, pin_z(math.degrees(a(t)))), S)
    for o in (cr, rod, pis):
        o.parent = hold
    B.track(cr, "rotation_euler", lambda t: (0, a(t), 0), S)
    B.track(rod, "location", lambda t: (R * sin(a(t)), 0, R * cos(a(t))), S)
    B.track(rod, "rotation_euler", lambda t: (0, -math.asin(R * sin(a(t)) / ROD), 0), S)
    L((9, 0, -8), 64)
    move(S, (74, -26, 13), (91, -12, 8), (9, 0, -4), (13, 0, -8), fstop=11)


@shot("s22")
def s22(S):
    """Showpiece 'the x-ray car': from behind, gold spin runs from the engine through the gears and shaft to the back wheels."""
    outdoors(S)
    x = lambda t: V * t
    Car(S, x, lambda t: 40 + 430 * t, fire=False, drive=True, open_hood=False, xray=lambda t: B.smooth(t, -.4, .45))
    f = lambda t: B.smooth(t, 0, S.dur - .5)
    tg = lambda t: (x(t) + B.lerp(-20, -36, f(t)), -6, B.lerp(34, 30, f(t)))
    cam(S, lambda t: (orbit(tg(t), B.lerp(262, 205, f(t)), B.lerp(-40, -67, f(t)), B.lerp(18, 26, f(t))), tg(t), 40))


# ---------- four in a row ----------
def four_studio(S, ca, fire=True, lamp=1.0):
    studio()
    floor_disc(-10.6)
    root = B.empty("FourRoot")
    root.rotation_euler = (0, 0, -pi / 2)
    return Four(S, ca, root, fire=fire, lamp=lamp)


@shot("s23")
def s23(S):
    """Four pistons in a row fire in turn; the long gold crank spins."""
    four_studio(S, lambda t: 300 + 420 * t)
    L((0, 0, 12), 80, .95)
    move(S, (112, -50, 14), (100, -24, 10), (-4, 0, 14), (0, 0, 14))


@shot("s24")
def s24(S):
    """Closer and faster: the fires flick from piston to piston."""
    four_studio(S, lambda t: 40 + 900 * t, lamp=.45)
    L((0, 0, 14), 70, .95)
    move(S, (90, -36, 12), (93, -10, 8), (-4, 0, 17), (1.5, 0, 17))


@shot("s25")
def s25(S):
    """Back to the one cut-open tube: fuel burns, the piston is pushed."""
    tp = S.cue("pushes")
    ca = ramp((0, 352), (S.cue("burning") + .2, 366), (tp, 392), (S.dur, 530))
    section(S, ca)
    burn = lambda t: 9 * ss(t, .1, S.cue("fuel")) + 16 * ss(t, .7, 1.6)
    Gas(S, ca, burn=burn)
    Fire(S, ca, burn, n=0)
    L((0, 0, 16), 60, .85)
    arrow("Push", [(0, -6.4, 4.4), (0, -6.4, -3.2)], .95, (1, 1, 1), S, lambda t: B.out(t, tp - .05, tp + .15), loc=lambda t: (0, 0, pin_z(ca(t)) + 1.5))
    move(S, (48, 9, 10), (62, 6, 7), (0, 0, 23), (0, 0, 20))


@shot("s26")
def s26(S):
    """From the spinning gold crank in the open car, out to the whole car rolling away down the sunny road."""
    outdoors(S)
    x = lambda t: -200 + V * t
    Car(S, x, lambda t: 200 + 430 * t, fire=True)
    k = lambda t: B.smooth(t, 1.0, S.dur - .4)
    cam(S, lambda t: (orbit((x(t) + B.lerp(26, -7, k(t)), -8, B.lerp(38, 70, k(t))), B.lerp(100, 495, k(t)), B.lerp(-6, -13, k(t)), B.lerp(6, 8, k(t))), (x(t) + B.lerp(26, -7, k(t)), -8, B.lerp(38, 70, k(t))), 40))


if __name__ == "__main__":
    B.main(HERE)
