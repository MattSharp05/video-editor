"""How a Bluetooth keyboard sends a letter: 34 shots. Units and colours: parts.py; sets: world.py."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *   # noqa: F401,F403,E402

PINK, YEL, VIO = (1.0, .10, .38), (1.0, .55, .03), (.42, .12, 1.0)
CREAMY = (1.0, .80, .52)               # "this one": marks A's place, never the signal
LAP = (0, 44, DESK)
ANT = (7.5, 6.2, .4)                  # where the radio sits in the keyboard: back edge, right of the middle


def shot(name, samples=20):
    def deco(fn):
        def run(S):
            State.cut = State.wash = None
            S.after_engine = [lambda s, e: setattr(s.cycles, "transparent_max_bounces", 128)]     # rays pass many cut-away layers
            fn(S)
        B.SHOTS[name] = (run, "cycles", samples)
        return fn
    return deco


def down_up(t, a, b, c=None, d=None):
    """0 -> 1 between a and b, back to 0 between c and d."""
    v = B.smooth(t, a, b)
    return v if c is None else v * (1 - B.out(t, c, d, 2))


def glyph_mat(color, k):
    """Bright face, deep glowing sides: a solid lit sign, not a flat sticker."""
    key = f"M:Gly{color}{k}"
    if key not in B.CACHE:
        m = B.emission("Gly", color, k)
        nt = m.node_tree
        e = next(n for n in nt.nodes if n.type == "EMISSION")
        tc, sx = N(nt, "TexCoord"), N(nt, "SeparateXYZ")
        nt.links.new(tc.outputs["Normal"], sx.inputs[0])
        f = math_(nt, "POWER", math_(nt, "ABSOLUTE", sx.outputs["Z"]), 3)
        nt.links.new(math_(nt, "ADD", math_(nt, "MULTIPLY", f, k * .80), k * .20), e.inputs["Strength"])
        B.CACHE[key] = m
    return B.CACHE[key]


def glyph(name, s, size, loc, rot=(pi / 2, 0, 0), k=3.0, color=GREEN, depth=None):
    """A thick glowing character standing upright, facing -y."""
    o = text(name, s, glyph_mat(color, k * .55), size, loc, rot, depth=depth or size * .10)
    B.bevel(o, size * .02, 3)
    return o


def spark(S, name, path, size=.07, power=3.0, k=30, on=None, tail=8):
    """A bright green grain with its own light. path(t) -> position."""
    R = B.empty(name)
    B.track(R, "location", path, S)
    o = B.prim("uv_sphere", name + "S", glow("SparkM", GREEN, k * .22, clip=False), radius=size, segments=24, ring_count=16)
    l = B.point(name + "L", (0, 0, 0), power, size * 2, GREEN)
    o.parent = l.parent = R
    for i in range(1, tail + 1):
        q = B.prim("uv_sphere", f"{name}T{i}", glow(f"SparkT{i}", GREEN, k * .20 * .78 ** i, clip=False), radius=size * .88 ** i, segments=16, ring_count=10)
        B.track(q, "location", lambda t, i=i: path(t - .016 * i), S)
        B.track(q, "scale", lambda t, i=i: (max(.001, on(t) if on else 1),) * 3, S)
    if on:
        B.track(o, "scale", lambda t: (max(.001, on(t)),) * 3, S)
        B.track(l.data, "energy", lambda t: power * on(t), S)
    return R


def along(pts, u):
    P = [Vector(p) for p in pts]
    L = [(b - a).length for a, b in zip(P, P[1:])]
    d = B.clamp(u) * sum(L)
    for a, b, q in zip(P, P[1:], L):
        if d <= q:
            return a.lerp(b, d / q)
        d -= q
    return P[-1]


# ---------- sets ----------
def foam(w, d, loc):
    """The soft pad that fills a keyboard's tray below the circuit board."""
    return slab("Foam", w, d, -1.39, -.67, M("FoamM", (.21, .055, .085), .95, noise=(9, (.26, .07, .10), .8), bump=(26, .5)), .05, .02, loc)


def desk_set(S, near=None, lap=True, extras=True, bk=1.0, light_at=(0, 18, 0), r=62, key=.55, rim=1.0, fill=.8, legends=True, plate=1.0, screen=1.0):
    dark_room(.8)
    ks = keyboard(S, near=near, legends=legends, plate_glow=plate)
    desk()
    L = None
    if lap:
        L = Laptop(LAP, glow_k=screen)
        # the screen lights the desk in front of it
        a = B.area("ScreenL", (LAP[0], LAP[1] - 2.5, 10), (LAP[0], 10, -2), 260 * screen, 24, (.60, .34, .85), size_y=14)
        a.visible_glossy = False
        a.visible_camera = False
    if extras:
        mug((-15.5, 24, DESK), s=.9).rotation_euler = (0, 0, 2.2)
        plant((19, 50, DESK), 1.15)
    bokeh(y=105, z=2, n=20, spread=46, size=(1.2, 2.6), k=bk)
    light(light_at, r, key, fill, rim)
    return ks, L


def switch_set(S, press, cut=-.03, finger_on=False, cap=True, r=6, key=1.0, fill=2.2, rim=1.0, label="A", lift=None):
    """One cut-open key on its piece of plate and board."""
    State.cut, sock = shared_value("Cut", cut)
    B.world((.030, .012, .026), 1.0, (.085, .030, .060))
    sw = Switch(S, press=press)
    k = None
    if cap:
        k = Key(label, 1, 3, 0, 0)
        k.press(press, S) if not lift else B.track(k.root, "location", lambda t: (0, 0, CAP_Z - TRAVEL * press(t) + lift(t)), S)
        for i in (-1, 1):                                             # neighbours, at rest
            Key("S" if i > 0 else "", 1, 3, i * U, 0)
            Switch(S, i * U, 0)
    pm = M("PlateM", (.06, .045, .055), .42, metal=.7)
    for i in (-1.5, -.5, .5, 1.5):
        slab("PlS", U - 1.53, 6, -.16, 0, pm, .02, .01, (i * U, 1.5, 0))
    for yy in (-2.2, 2.6):
        slab("PlT", 9, 3.6, -.16, 0, pm, .02, .01, (0, yy, 0))
    slab("Bd", 9, 6, -.66, -.50, board_mat(), .05, .01, (0, 1.2, 0))
    slab("Tr", 9, 6, -1.6, -1.4, M("CaseFloorM", (.05, .02, .035), .5, metal=.5), .05, .01, (0, 1.2, 0))
    foam(9, 6, (0, 1.2, 0))
    for i in (-1, 0, 1):                                              # the amber lamp behind each switch
        o = slab("Led", .34, .20, -.50, -.40, glow("LedW", AMBER, 14, clip=False), .03, .01, (i * U, .95, 0))
        l = B.point("LedL", (i * U, .95, -.05), 1.6, .12, AMBER)
    light((0, 0, .3), r, key=key, fill=fill, rim=rim)
    B.point("InLamp", (.12, .52, .02), .55, .10, AMBER)
    for p, e in (((.15, -2.2, .5), 9), ((1.5, -1.6, -.1), 5)):          # cards for the gold to reflect
        B.area("GoldL", p, (.52, 0, -.05), e, .9, (1, .86, .66))
    if finger_on:
        finger(S, lambda t: (0, .06, CAP_Z - TRAVEL * press(t) + .735 + finger_on(t)), lean=36, yaw=-62)
    return sw, k, sock


def grid_lines():
    """Row and column copper of the key matrix. Returns {row: pts}, {column: pts}, the key positions by (row, column)."""
    by = {}
    for lab, x, y, w, row in key_pos():
        by.setdefault(row, []).append((x, y, lab))
    for v in by.values():
        v.sort()
    rows = {r: [(-KW / 2 - .2, (3 - r) * U - .58), (KW / 2 + .2, (3 - r) * U - .58)] for r in range(1, 5)}
    cols, pos = {}, {}
    for c in range(13):
        pts = []
        for r in range(1, 5):
            x, y, lab = by[r][c]
            pos[(r, c)] = (x, y, lab)
            pts.append((x + .45, y))
        P = [(pts[0][0], pts[0][1] + 1.2)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            P += [(x0, y0 - .55), (x1, y1 + .95)] if abs(x1 - x0) > .02 else [(x0, y0 - .55)]
        P += [(pts[-1][0], pts[-1][1] - .9)]
        cols[c] = P
    return rows, cols, pos


# ---------- 1: the press ----------
@shot("s01", 32)
def s01(S):
    """A finger comes down on the glowing A."""
    dark_room(.8)
    ks = keyboard(S, near=(AX + 2, 9))
    desk()
    bokeh(y=44, z=2, n=14, spread=26, size=(.7, 1.5), k=.9)
    light((AX + 2, AY, 1), 17, .85, 1.0, 1.2)
    hit = S.cue("press") + .16
    pr = lambda t: B.smooth(t, hit, hit + .13)
    ks["A"].press(pr, S)
    up = lambda t: 2.9 * (1 - B.smooth(t, -.12, hit + .01))
    finger(S, lambda t: (AX + .05, AY + .05, CAP_Z - TRAVEL * pr(t) + .735 + up(t)), lean=36, yaw=-16)
    l = B.point("Flare", (AX, AY + .2, .55), 0, .2, AMBER)
    B.track(l.data, "energy", lambda t: 16 * pr(t), S)
    c = (AX + .25, AY + .1, 1.25)
    cam(S, lambda t: (orbit(c, 11.6 - 1.5 * B.smooth(t, 0, S.dur), 34 - 5 * t, 36 - 2 * t), c), 62, 3.2, focus=lambda t: (AX, AY - .3, 1.3))


@shot("s02", 32)
def s02(S):
    """The key springs back with its A still on it; a green spark drops away underneath."""
    State.cut, _ = shared_value("Cut", AY - .955)
    dark_room(.8)
    ks = keyboard(S, near=(AX + 1, 9))
    slab("Bd", KW + .2, KD + .2, -.66, -.50, board_mat(), .05, .01, (0, U * .5, 0))
    foam(KW + .1, KD + .1, (0, U * .5, 0))
    for x in (-1, 0, 1, 2, 3):
        Switch(S, AX + x * U, AY)
    desk()
    bokeh(y=44, z=2, n=14, spread=26, size=(.7, 1.5), k=.9)
    light((AX + 1, AY, .5), 15, .8, 1.3, 1.2)
    t0, t1 = S.cue("letter") - .05, S.cue("leaves")
    pr = lambda t: 1 - B.out(t, .05, .22, 2) + .10 * math.exp(-9 * max(0, t - .2)) * sin(34 * (t - .2)) * (t > .2)
    ks["A"].press(pr, S)
    finger(S, lambda t: (AX + .05, AY + .05 - 1.2 * B.smooth(t, .1, .9), CAP_Z + .34 + .42 * B.out(t, .05, .2, 2) + 3.6 * B.smooth(t, .12, .95)), lean=36, yaw=-16)
    l = B.point("Al", (AX, AY - .6, 2.1), 0, .25, (1, .62, .25))
    B.track(l.data, "energy", lambda t: 5 * B.smooth(t, t0, t0 + .3), S)
    pth = [(AX, AY - 1.05, .60), (AX, AY - 1.05, -.58), (AX + 4.2, AY - 1.05, -.58)]
    spark(S, "Sp", lambda t: along(pth, .22 * B.smooth(t, t1 - .25, t1 + .25) + .78 * B.smooth(t, t1 + .25, S.dur + .9)), .075, 9,
          on=lambda t: B.smooth(t, t1 - .32, t1 - .18))
    c0, c1 = Vector((AX + .2, AY, 1.15)), Vector((AX + .2, AY, .35))
    c = lambda t: c0.lerp(c1, B.smooth(t, t0 + .2, t1 + .2))
    cam(S, lambda t: (orbit(c(t), 8.8 - 1.0 * B.smooth(t, 0, S.dur), 16 - 9 * B.smooth(t, 0, S.dur), 29 - 8 * B.smooth(t, 0, S.dur)), c(t)), 60, 6)


@shot("s03", 28)
def s03(S):
    """SHOWPIECE: the cutting plane sweeps through the keyboard as the camera falls towards the A."""
    State.cut, sock = shared_value("Cut", -20)
    a, b = AY - 7.2, AY - .03
    B.track(sock, "default_value", lambda t: B.lerp(a, b, B.smooth(t, .05, 1.55)), S)
    dark_room(1.2)
    keyboard(S, near=(AX + 2, 13))
    slab("Bd", KW + .2, KD + .2, -.66, -.50, board_mat(), .05, .01, (0, U * .5, 0))
    foam(KW + .1, KD + .1, (0, U * .5, 0))
    for lab, x, y, w, row in key_pos():
        if row == 3 and abs(x - AX) < 9:
            Switch(S, x, y)
    simple_switches(near=(AX + 2, 10), skip=("A", "S", "D", "F", "G", "CAPS", "H"))
    desk()
    bokeh(y=44, z=12, n=16, spread=26, size=(.5, 1.1), k=.5)
    light((AX + 1, AY, .5), 17, .8, 1.5, 1.1)
    for p, e in (((.15, -2.2, .5), 9), ((1.5, -1.6, -.1), 5)):
        B.area("GoldL", (AX + p[0], AY + p[1], p[2]), (AX + .52, AY, -.05), e, .9, (1, .86, .66))
    edge = B.area("CutL", (AX + 2, a, 6), (AX + 2, a, 0), 60, 14, (1, .82, .66), size_y=.5)
    edge.visible_camera = False
    B.track(edge, "location", lambda t: (AX + 2, B.lerp(a, b, B.smooth(t, .05, 1.55)) - 2.0, 4.5), S)
    tg = lambda t: Vector((AX + 2.4, AY - 2, .6)).lerp(Vector((AX + .08, AY, .48)), B.smooth(t, .1, S.dur))
    cam(S, lambda t: (orbit(tg(t), B.lerp(25, 5.5, B.smooth(t, 0, S.dur)), B.lerp(34, 7, B.smooth(t, 0, S.dur)), B.lerp(46, 10, B.smooth(t, 0, S.dur))), tg(t)), 55, 7, win=.05)


# ---------- 3-5: the switch ----------
@shot("s04")
def s04(S):
    """One key cut open: the stem, the spring, and the two metal strips on the right."""
    switch_set(S, lambda t: .16 * B.smooth(t, .3, .7) * (1 - B.smooth(t, .8, 1.2)))
    c = lambda t: Vector((.02, 0, .50)).lerp(Vector((.28, 0, .12)), B.smooth(t, .4, S.dur + .1))
    cam(S, lambda t: (orbit(c(t), 6.2 - 3.1 * B.smooth(t, .2, S.dur + .15), 9 - 15 * B.smooth(t, 0, S.dur), 10), c(t)), 58, 6)


@shot("s05", 28)
def s05(S):
    """SHOWPIECE: macro on the gap between the two gold contacts."""
    sw, _, _ = switch_set(S, lambda t: .13 * max(0, sin(t * 3.4)), r=4, fill=3, cap=True)
    g = B.point("Gap", (.50, .34, -.02), .35, .03, (1, .62, .25))
    c = (.475, -.02, -.05)
    cam(S, lambda t: (orbit(c, 1.62 - .34 * B.smooth(t, 0, S.dur), -17 + 12 * t, 12 - 2 * t), c), 62, 6, win=-.08)


@shot("s06")
def s06(S):
    """Every cap lifts off; each key has its own switch below."""
    dark_room(1.0)
    ks = keyboard(S, near=(-5, 11), plate_glow=.5)
    simple_switches(near=(-5, 12), skip=())
    desk()
    light((-6, 1, 0), 24, .85, 1.1, 1.2)
    caps = [o for o in bpy.data.objects if o.name.startswith("K_")]
    r = random.Random(2)
    for o in caps:
        x, y, z = o.location
        d = .02 + .035 * math.hypot(x - AX, y - AY) + r.uniform(0, .05)
        if any(ww > 5 and abs(x - kx) < .1 and abs(y - ky) < .1 for _, kx, ky, ww, _ in key_pos()):
            B.track(o, "location", lambda t, x=x, y=y: (x, y - 26 * max(0, t - .1) ** 2, CAP_Z + 2.2 * B.smooth(t, .05, .5)), S)
            continue
        B.track(o, "location", lambda t, x=x, y=y, d=d: (x, y, CAP_Z + 17 * max(0, B.clamp((t - d) / .95)) ** 2.1), S)
        tx, ty = r.uniform(-.3, .3), r.uniform(-.3, .3)
        B.track(o, "rotation_euler", lambda t, d=d, tx=tx, ty=ty: (tx * B.smooth(t, d, d + 1), ty * B.smooth(t, d, d + 1), 0), S)
    sp = B.point("Spot", (AX, AY, 2.2), 0, .3, CREAMY)
    B.track(sp.data, "energy", lambda t: 14 * B.smooth(t, S.cue("own") - .1, S.cue("spot")), S)
    rg = B.prim("torus", "SpotR", glow("SpotG", CREAMY, 5, clip=False), (AX, AY, .05), major_radius=.98, minor_radius=.085, major_segments=64)
    B.track(rg, "scale", lambda t: (max(.001, B.out(t, S.cue("own") - .1, S.cue("spot"), 2)),) * 3, S)
    c = lambda t: Vector((-6.5, 1, .6)).lerp(Vector((AX + 1.7, .4, .4)), B.smooth(t, 0, S.dur))
    cam(S, lambda t: (orbit(c(t), 21 - 5 * B.smooth(t, 0, S.dur), 20 - 9 * t, 47 + 3 * t), c(t)), 52, 5.6)


@shot("s07")
def s07(S):
    """SHOWPIECE: the copper grid under the keys, with A's crossing lit."""
    dark_room(1.6)
    rows, cols, pos = grid_lines()
    slab("Bd", KW + 1.5, KD + 2, -.16, 0, board_mat(), .4, .03, (0, U * .5, 0))
    cu = M("CopperM", (1.0, .46, .19), .24, metal=1.0)
    for r, p in rows.items():
        if r != 3:
            traces([p], .15, .03, cu, "Row")
    for c, p in cols.items():
        if c != 1:
            traces([[(x, y) for x, y in p]], .12, .055, cu, "Col")
    mr, hr = pulse_mat("RowP", CREAMY, 2.6, 1.2, .55, (1.0, .46, .19), .24)
    mc, hc = pulse_mat("ColP", CREAMY, 2.6, 1.2, .55, (1.0, .46, .19), .24)
    tube("RowA", dense([(x, y, .03) for x, y in rows[3]], .3), .062, mr, 12)
    tube("ColA", dense([(x, y, .06) for x, y in cols[1]], .2), .055, mc, 12)
    t0 = S.cue("wire") - .12
    B.track(hr, "default_value", lambda t: -.02 + 1.35 * B.out(t, t0, t0 + .55, 2), S)
    B.track(hc, "default_value", lambda t: -.02 + 1.35 * B.out(t, t0 + .18, t0 + .7, 2), S)
    stubs = []
    for (r, c), (x, y, lab) in pos.items():                            # each switch joins its column and, through a diode, its row
        stubs += [[(x + .12, y + .36), (x + .30, y + .36), (x + .45, y + .21)], [(x - .35, y + .12), (x - .45, y + .02), (x - .45, y - .12)], [(x - .45, y - .38), (x - .45, y - .58)]]
    traces(stubs, .07, .02, cu, "Stub")
    bus = [[(-KW / 2 + 1 + i * .3, -U * 1.5 - .9 - i * .28), (KW / 2 - 3 + i * .3, -U * 1.5 - .9 - i * .28)] for i in range(5)]
    traces(bus, .09, .012)
    for (r, c), (x, y, lab) in pos.items():                           # pads, a diode and a small printed letter at each crossing
        for dx, dy in ((-.35, .12), (.12, .36)):
            q = B.prim("cylinder", "PadO", M("Pad", GOLD, .25, metal=1.0), (x + dx, y + dy, .012), radius=.13, depth=.03, vertices=28)
        smd("d", (x - .45, y - .25, 0), pi / 2, .9)
        if len(lab) == 1:
            silk(lab, (x - .02, y - .13, .003), .34)
    xa, ya = cols[1][0][0], rows[3][0][1]
    xc = next(x for x, y, l in pos.values() if l == "A") + .45
    sp = B.point("Spot", (xc, ya, .7), 0, .15, CREAMY)
    B.track(sp.data, "energy", lambda t: 7 * B.smooth(t, t0 + .3, t0 + .6), S)
    dt = B.prim("uv_sphere", "Cross", glow("CrossG", CREAMY, 6, clip=False), (xc, ya, .08), radius=.14, segments=32, ring_count=20)
    B.track(dt, "scale", lambda t: (max(.001, B.out(t, t0 + .3, t0 + .55, 2) * (1 + .12 * sin(t * 12))),) * 3, S)
    light((-7, 1, 0), 22, 1.1, 1.2, 1.5)
    c = lambda t: Vector((-7.4, .9, 0)).lerp(Vector((xc + .6, ya + .3, 0)), B.smooth(t, 0, S.dur))
    cam(S, lambda t: (orbit(c(t), 17.5 - 6.5 * B.smooth(t, 0, S.dur), -16 + 10 * t, 50 - 9 * B.smooth(t, 0, S.dur)), c(t)), 52, 4.5, win=.06)


@shot("s08")
def s08(S):
    """The finger pushes the key; the stem slides down inside."""
    h = S.cue("down")
    pr = lambda t: .06 * B.smooth(t, 0, .2) + .94 * B.smooth(t, h - .10, h + .45)
    switch_set(S, pr, fill=3.6, finger_on=lambda t: .30 * (1 - B.smooth(t, -.25, .12)), r=7)
    c = (.06, 0, .72)
    cam(S, lambda t: (orbit(c, 6.8 - .8 * B.smooth(t, 0, S.dur), 8 - 8 * t, 8), c), 58, 7)


@shot("s09", 28)
def s09(S):
    """SHOWPIECE: the strip springs across, gold meets gold, a green flash."""
    h = S.cue("joins") + .03
    pr = lambda t: .08 + .09 * B.smooth(t, 0, h - .08) + .43 * B.smooth(t, h - .07, h + .03) + .15 * B.smooth(t, h + .1, S.dur + .3)
    sw, _, _ = switch_set(S, pr, r=4, fill=3)
    l = B.point("Fl", (.487, -.16, -.07), 0, .03, GREEN)
    B.track(l.data, "energy", lambda t: (t > h - .01) * (1.3 * math.exp(-5 * (t - h)) + .42), S)
    o = B.prim("uv_sphere", "FlS", glow("FlM", GREEN, 7, clip=False), (.487, -.062, -.07), radius=.013, segments=24, ring_count=16)
    B.track(o, "scale", lambda t: (max(.001, (t > h - .01) * (.8 + 1.6 * math.exp(-9 * max(0, t - h)))),) * 3, S)
    rr = random.Random(5)
    for i in range(90):
        a, v = rr.uniform(0, 2 * pi), rr.uniform(.35, 1.0) ** 2 * 2.3
        d = Vector((cos(a), -rr.uniform(0, .35), sin(a))).normalized()
        q = B.prim("uv_sphere", f"Sk{i}", glow("SkM", (.10, 1, .30), 16, clip=False), radius=1, segments=10, ring_count=8)
        q.rotation_mode = "QUATERNION"
        q.rotation_quaternion = d.to_track_quat("Z", "Y")
        lf, th = rr.uniform(.16, .5), rr.uniform(.0012, .0032)
        B.track(q, "location", lambda t, d=d, v=v: tuple(Vector((.487, -.09, -.07)) + d * v * (1 - math.exp(-5 * max(0, t - h))) * .22 + Vector((0, 0, -.5)) * max(0, t - h) ** 2), S)
        B.track(q, "scale", lambda t, lf=lf, th=th, v=v: ((lambda k: (max(1e-4, th * k), max(1e-4, th * k), max(1e-4, .016 * v * k)))((t > h) * (1 - B.clamp((t - h) / lf)))), S)
    for nm, x in (("Wa", .46), ("Wb", .640)):                         # current runs down both legs
        pts = dense([(x if nm == "Wa" else .59, -.10, -.10), (x, -.10, -.40), (x, -.10, -.62)], .02)
        m, hd = pulse_mat(nm + "M", GREEN, 8, 1.4, .5)
        tube(nm, pts, .012, m, 8)
        B.track(hd, "default_value", lambda t: -.02 + 1.4 * B.smooth(t, h + .04, h + .5), S)
    c = (.475, -.02, -.07)
    cam(S, lambda t: (orbit(c, 1.40 + .10 * B.smooth(t, h, h + .4), -8 + 9 * t, 10), c), 62, 7)


def pulse_line(S, name, pts, r, head, tail=.35, base=.16, k=9, rest=(1.0, .46, .19)):
    m, h = pulse_mat(name + "M", GREEN, k, tail, base, rest, .24)
    o = tube(name, pts, r, m, 10)
    B.track(h, "default_value", head, S)
    return o


@shot("s10")
def s10(S):
    """Light races along the copper, over the board, with the camera chasing it."""
    dark_room(1.4)
    slab("Bd", 44, 16, -.16, 0, board_mat(), .4, .03, (0, 0, 0))
    lanes = [[(-18, y), (-6, y), (-4, y + .8 * (1 if i % 2 else .6)), (4, y + .8 * (1 if i % 2 else .6)), (6, y), (18, y)] for i, y in enumerate([-2.4, -1.9, -1.4, .9, 1.4, 1.9, 2.4])]
    cu = M("CopperM", (1.0, .46, .19), .24, metal=1.0)
    traces([[(x, y) for x, y in p] for p in lanes], .16, .03, cu)
    main = dense(rounded([(-18, -.2, .05), (-7, -.2, .05), (-5.2, .35, .05), (3.5, .35, .05), (5.0, -.3, .05), (18, -.3, .05)], .8, 8), .12)
    u = lambda t: .16 + .62 * B.smooth(t, -.4, S.dur + .25)
    pulse_line(S, "Run", main, .085, u, .30, .10, 12)
    hd = lambda t: along(main, u(t))
    spark(S, "Hd", lambda t: hd(t) + Vector((0, 0, .06)), .10, 5, 26, tail=0)
    busy_board(7, -15, 15, 3.1, 6.5, 70, leds=True)
    busy_board(8, -15, 15, -6.4, -3.0, 70, leds=True)
    qfp("Sm1", 1.1, 8, (-3.5, 4.2, 0)); qfp("Sm2", .9, 7, (7.5, -4.2, 0))
    light((0, 0, 0), 14, .30, .45, .25)
    bpy.data.objects["Key"].visible_glossy = bpy.data.objects["Fill"].visible_glossy = False
    cam(S, lambda t: (hd(t) + Vector((-2.9, -2.9, 2.0)), hd(t) + Vector((1.2, .25, 0))), 38, 3.2, focus=lambda t: hd(t), win=.06, wout=-.05)


# ---------- 6: the chip ----------
def chip_set(S, wires=8, hot=2):
    """The main chip with its bundle of grid wires arriving from the left. Returns the wires' points."""
    dark_room(1.5)
    slab("Bd", 26, 22, -.16, 0, board_mat(), .4, .03)
    R = qfp("Main", 3.0, 16, (0, 0, 0), None, h=.30)
    W_ = []
    for i in range(wires):
        y = (i - (wires - 1) / 2) * .34
        yy = (i - (wires - 1) / 2) * .62
        W_.append(dense(rounded([(-12, yy, .03), (-4.6, yy, .03), (-3.4, y, .03), (-1.66, y, .03)], .25, 5), .10))
    for k, sx in ((1, 1),):
        traces([[(1.7, (i - 7.5) * .172), (2.6, (i - 7.5) * .172), (3.4, (i - 7.5) * .34), (12, (i - 7.5) * .34)] for i in range(16)], .06, .006)
    traces([[((i - 7.5) * .172, 1.7), ((i - 7.5) * .172, 2.4), ((i - 7.5) * .40, 3.3), ((i - 7.5) * .40, 10)] for i in range(16)], .06, .006)
    busy_board(5, -6, 6, 3.6, 8, 46, leds=True)
    busy_board(6, -6, 6, -8, -3.0, 60, leds=True)
    busy_board(9, 3.6, 8, -3, 3, 22)
    can = slab("Xtal", .95, .42, .0, .24, M("CanM", (.62, .61, .62), .26, metal=1.0), .2, .04, (2.6, -2.6, 0))
    light((0, 0, 0), 14, .95, 1.0, 1.5)
    return W_


@shot("s11")
def s11(S):
    """The chip checks its wires one after another; one of them answers."""
    W_ = chip_set(S)
    hit = S.cue("spot") - .10
    n, hot = len(W_), 5
    for i, p in enumerate(W_):
        m, h = pulse_mat(f"W{i}", GREEN, 7, .5, 0, (1.0, .46, .19), .24)
        tube(f"Wire{i}", p, .065, m, 10)
        step = hit / (hot + .6)
        a = i * step - .05
        if i < hot:                                                   # a quick look, nothing
            B.track(h, "default_value", lambda t, a=a: (2.0 if t < a else 2.0 - 2.1 * B.clamp((t - a) / .24)) if False else (-1 if t < a else 1.6 * (t - a) / .34), S)
        elif i == hot:
            B.track(h, "default_value", lambda t: -1 if t < hit - .25 else B.clamp((t - hit + .25) / .25) * 1.0 + .0, S)
        if i == hot:
            m2, h2 = pulse_mat("Whot", GREEN, 14, 3, .5, (1.0, .46, .19), .24)
            tube("WireHot", p, .078, m2, 10)
            B.track(h2, "default_value", lambda t: -1 if t < hit - .12 else 1.2 * B.out(t, hit - .12, hit + .22, 2), S)
    sc = B.area("Sweep", (-3, -1.6, 1.2), (-3, -1.6, 0), 3, .3, GREEN, size_y=.3)
    sc.visible_camera = False
    ys = [(i - (n - 1) / 2) * .62 for i in range(n)]
    B.track(sc, "location", lambda t: (-4.2, B.lerp(ys[0], ys[hot], B.clamp(t / hit)), 1.3), S)
    l = B.point("Hot", (-1.9, .6, .5), 0, .1, GREEN)
    B.track(l.data, "energy", lambda t: 10 * B.smooth(t, hit, hit + .15), S)
    c = lambda t: Vector((-2.6, 0, 0)).lerp(Vector((-.8, .2, .1)), B.smooth(t, 0, S.dur))
    cam(S, lambda t: (orbit(c(t), 12.4 - 2.6 * B.smooth(t, 0, S.dur), -24 + 12 * t, 38), c(t)), 52, 4.5)


@shot("s12", 28)
def s12(S):
    """A green 4 burns up through the top of the chip."""
    W_ = chip_set(S)
    pm, h = pulse_mat("Whot", GREEN, 8, 3, .5, (1.0, .46, .19), .24)
    for i, p in enumerate(W_):
        tube(f"Wire{i}", p, .078 if i == 5 else .065, pm if i == 5 else M("CopperM", (1.0, .46, .19), .24, metal=1.0), 10)
    B.track(h, "default_value", lambda t: 1.0, S)
    t0 = S.cue("number") - .05
    g = glyph("Four", "4", 2.3, (0, 0, 0), (0, 0, 0), 3.2, depth=.10)
    B.track(g, "location", lambda t: (0, -.05, .25 + .42 * B.out(t, t0, t0 + .35, 3)), S)
    B.track(g, "scale", lambda t: (1, 1, 1), S)
    l = B.point("FourL", (0, 0, 1.3), 0, .5, GREEN)
    B.track(l.data, "energy", lambda t: 34 * B.smooth(t, t0, t0 + .25) * (1 + 1.2 * math.exp(-7 * max(0, t - t0 - .2))), S)
    c = (0, 0, .25)
    cam(S, lambda t: (orbit(c, 8.6 - 1.3 * B.smooth(t, 0, S.dur), -12 + 9 * t, 52), c), 55, 5, win=.05)


# ---------- 7: no cable ----------
@shot("s13")
def s13(S):
    """The keyboard, bare desk, and the computer beyond it: nothing joins them."""
    desk_set(S)
    c = lambda t: Vector((-1, 13, 1)).lerp(Vector((1.5, 21, 2)), B.smooth(t, 0, S.dur))
    cam(S, lambda t: (Vector((-21 + 9 * B.smooth(t, -.2, S.dur + .3), -41 + 4 * t, 30 - 3 * t)), c(t)), 40, 5.6, win=-.06)


@shot("s14")
def s14(S):
    """The 4 stands at the back edge of the keyboard, looking out over the gap."""
    ks, L = desk_set(S, light_at=(0, 12, 0), r=46, key=.6)
    q = L.put("?", 9, 0, 0, glow("ScrQ", (.75, .48, 1.0), 1.6, clip=False))
    x, y = 2.2, 7.15
    t0 = S.cue("cross")
    g = glyph("Four", "4", 4.4, (x, y, 2.5), k=2.4)
    edge = lambda t: -2.3 * (1 - B.smooth(t, -.1, .55)) + .28 * B.smooth(t, .55, .8) * (1 - B.smooth(t, .95, 1.25))
    B.track(g, "location", lambda t: (x, y + edge(t), 2.48 + .55 * abs(sin(t * 8.4)) * (1 - B.smooth(t, .45, .6)) + .30 * abs(sin((t - t0) * 9)) * (t > t0)), S)
    B.track(g, "rotation_euler", lambda t: (pi / 2 - .20 * B.smooth(t, .55, .85) * (1 - B.smooth(t, 1.0, 1.3)), 0, .10 * sin(t * 4)), S)
    l = B.point("FL", (x, y - 1.2, 3), 26, .6, GREEN)
    c = lambda t: Vector((1.2, 15, 3.4))
    cam(S, lambda t: (Vector((6.4 - 3.2 * B.smooth(t, 0, S.dur), -10.5 + 1.2 * t, 7.4 - .9 * t)), c(t)), 36, 4, focus=lambda t: (x, y, 3) if t < t0 else Vector((x, y, 3)).lerp(Vector((0, 38, 6)), .25 * B.smooth(t, t0, S.dur)))


# ---------- 8: the radio ----------
def radio_set(S, run, strength=9, base=.0, lz=12):
    dark_room(1.5)
    slab("Bd", 26, 12, -.16, 0, board_mat(), .5, .03, (0, -3.2, 0))     # the radio sits at the board's edge
    rd = Radio(S, (0, 1.0, 0), run, strength, base)
    busy_board(11, -7, -1.4, -6, 2.0, 46, leds=True)
    busy_board(12, 1.4, 7, -6, 2.0, 46, leds=True)
    busy_board(13, -1.3, 1.3, -6, -1.4, 12)
    traces([[(-.84 - .0, -.2 + i * .21), (-1.5, -.2 + i * .21), (-2.3, -1.2 + i * .21), (-2.3 - .2 * i, -6)] for i in range(6)], .05, .006)
    light((0, 1, 0), lz, .95, 1.0, 1.6)
    return rd


@shot("s15")
def s15(S):
    """Down onto the radio: the signal runs up the folded copper antenna."""
    t0 = S.cue("radio") - .12
    radio_set(S, lambda t: -.02 + 1.9 * B.smooth(t, t0, S.dur + .2), 10, .0)
    feed = dense(rounded([(.2, -6, .04), (.2, -2.2, .04), (-.2, -1.2, .04), (-.2, -.4, .04)], .4, 6), .1)
    pulse_line(S, "Feed", feed, .06, lambda t: -.02 + 1.5 * B.smooth(t, -.1, t0 + .1), .5, .12, 10)
    l = B.point("AL", (0, 1.9, .8), 0, .3, GREEN)
    B.track(l.data, "energy", lambda t: 7 * B.smooth(t, t0 + .1, S.dur), S)
    c = lambda t: Vector((0, -.6, 0)).lerp(Vector((0, 1.55, .1)), B.smooth(t, 0, S.dur))
    cam(S, lambda t: (orbit(c(t), 12.5 - 6.9 * B.smooth(t, -.1, S.dur + .1), 24 - 12 * t, 46 - 8 * t), c(t)), 55, 4, win=.06)


@shot("s16", 28)
def s16(S):
    """The 4 breaks into eight tiles, ones and zeros, above the antenna."""
    radio_set(S, lambda t: .5 + t, 5, .25)
    t0 = S.cue("as") - .08
    z, y = 1.62, 1.3
    g = glyph("Four", "4", 1.5, (0, y, z), k=2.8)
    B.track(g, "scale", lambda t: (max(.001, (1 + .12 * sin(t * 7)) * (1 - B.smooth(t, t0 - .02, t0 + .16))),) * 3, S)
    sz = .285
    bt = Bits(S, FOUR, sz, 1.10, (0, y, z), name="B")
    for i in range(8):
        x = (i - 3.5) * sz * 1.10
        d = t0 + .03 * abs(i - 3.5)
        bt.move(i, lambda t, x=x, d=d, i=i: (x * B.out(t, d, d + .38, 3), 0, .35 * sin(pi * B.clamp((t - d) / .42)) * (1 if i % 2 else -1)))
        B.track(bt.tiles[i][0], "scale", lambda t, d=d: (max(.001, B.out(t, d - .04, d + .2, 2)),) * 3, S)
        B.track(bt.tiles[i][0], "rotation_euler", lambda t, d=d: (0, 0, pi * 2 * (1 - B.out(t, d, d + .5, 3))), S)
    l = B.point("FL", (0, y - .6, z), 5, .3, GREEN)
    c = lambda t: (0, 1.3, 1.12)
    cam(S, lambda t: (orbit(c(t), 8.6 - .6 * B.smooth(t, 0, S.dur), -10 + 9 * t, 15), c(t)), 58, 5)


@shot("s17", 28)
def s17(S):
    """SHOWPIECE: the message as a wave: lazy wiggles for each zero, tight ones for the one."""
    dark_room(1.3)
    slab("Bd", 60, 12, -.16, 0, board_mat(), .5, .03, (0, 4, 0))
    busy_board(21, -13, 13, -1.4, 8, 120, leds=True)
    w, A_ = 2.1, .92                                                   # width of one bit, height of the wave
    cyc = {"0": 2, "1": 5}
    msg = FOUR
    pts, ph, n = [], 0.0, 90
    for b in msg:
        for i in range(n):
            pts.append((len(pts) / n * w, 0, A_ * sin(2 * pi * ph)))
            ph += cyc[b] / n
    pts.append((len(msg) * w, 0, 0))
    R = B.empty("Wave", (0, 0, 2.75))
    m, h = pulse_mat("WaveM", GREEN, 4.6, 9, .55, (.1, .6, .25), .3)
    h.default_value = 1.4
    o = tube("WaveT", pts, .075, m, 12)
    o.parent = R
    x1 = (msg.index("1") + .5) * w
    off = lambda t: B.lerp(x1 - 5.2, x1 + .6, B.smooth(t, -.15, S.dur - .25))
    B.track(R, "location", lambda t: (-off(t), 0, 2.75), S)
    for i, b in enumerate(msg):
        q = Bits(S, [b], .86, loc=((i + .5) * w, -.05, -1.75), name=f"Q{i}", parent=R)
    l = B.point("WL", (0, -1.2, 2.5), 10, .6, GREEN)
    light((0, 0, 1), 13, .7, 1.2, 1.4)
    cam(S, lambda t: (Vector((-.8 + 1.0 * t, -12.2 + .5 * t, 4.0)), Vector((0, 0, 2.15))), 50, 5.6, win=.06)


# ---------- 9: the waves ----------
@shot("s18", 28)
def s18(S):
    """Waves lift off the back of the keyboard and wash over its keys."""
    wv = Waves(S, [dict(origin=ANT, color=GREEN, front=lambda t: 1.2 + 11.5 * t, gap=5.6, k=.6)], width=.15, decay=26)
    desk_set(S, lap=False, extras=False, light_at=(4, 4, 0), r=34, key=.42, rim=.8, plate=.7)
    wv.shells(4, 1.5, 6.5, 24)
    c = lambda t: Vector((5.5, 4, 1.6))
    cam(S, lambda t: (orbit(c(t), 25 + 3 * t, -28 + 7 * t, 27), c(t)), 46, 5.6)


def pack(S, name, bits, color, icon, size=.62, jumble=None, show=None):
    """A message: a dark slab with eight tiles and a hanging label in its sender's colour."""
    R = B.empty(name)
    w = size * 1.12 * 8 + .7
    bd = slab(name + "Bd", w, size * 2.1, -.16, .16, M("PackM", (.045, .045, .052), .22, coat=.6, clip=False, wash=False), .3, .06)
    bd.rotation_euler, bd.parent = (pi / 2, 0, 0), R
    rimm = glow(name + "Rim", color, 2.6, clip=False)
    rm = tube(name + "Edge", [(x, -.10, z) for x, z in rrect(w, size * 2.1, .3)] + [(rrect(w, size * 2.1, .3)[0][0], -.10, rrect(w, size * 2.1, .3)[0][1])], .045, rimm, 8, caps=False)
    rm.parent = R
    on = None if color == GREEN else glow(name + "On", color, 4, clip=False)
    bt = Bits(S, bits, size, 1.12, (0, -.2, 0), parent=R, name=name + "b", on=on)
    # the label: a tag on a loop, above the left corner
    tg = B.empty(name + "Tag", (-w * .5 + 1.0, -.05, size * 1.05))
    tg.parent = R
    t = slab(name + "Tg", 1.7, 1.35, -.07, .07, M(name + "TagM", tuple(.12 + .72 * c for c in color) if color != GREEN else (.05, .55, .16), .4, clip=False, wash=False), .22, .03)
    t.rotation_euler, t.location, t.parent = (pi / 2, 0, 0), (0, 0, 1.05), tg
    lp = B.prim("torus", name + "Lp", M("Brass", (.82, .47, .20), .24, metal=1.0), (0, 0, .24), major_radius=.22, minor_radius=.04, major_segments=32)
    lp.rotation_euler, lp.parent = (pi / 2, 0, 0), tg
    ic = icon_mesh(icon, name)
    ic.parent = tg
    ic.location = (0, -.09, 1.05)
    return R, bt, tg


def padlock(S, parent, loc, opened=None):
    """Brass padlock; opened(t) 0..1 lifts and swings the shackle."""
    R = B.empty("Lock", loc)
    R.parent = parent
    br = M("KeyBrass", (1.0, .62, .22), .22, clip=False, wash=False, metal=1.0)
    st = M("Shackle", (.82, .82, .86), .18, clip=False, wash=False, metal=1.0)
    dk = M("IconD", (.02, .02, .02), .5, clip=False, wash=False)
    for nm, a, b, z0, z1, m, x, z in (("LkB", 1.25, 1.0, -.24, .24, br, 0, 0), ("LkH", .22, .22, .235, .25, dk, 0, .08), ("LkS", .10, .34, .235, .25, dk, 0, -.12)):
        o = slab(nm, a, b, z0, z1, m, .18 if nm == "LkB" else .05 if nm == "LkS" else .105, .05 if nm == "LkB" else .003)
        o.rotation_euler, o.location, o.parent = (pi / 2, 0, 0), (x, 0, z), R
    P = [(-.36, 0, -.1), (-.36, 0, .42)] + [(-.36 * cos(pi * i / 20), 0, .42 + .36 * sin(pi * i / 20)) for i in range(1, 20)] + [(.36, 0, .42), (.36, 0, -.1)]
    h = tube("LkT", [(p[0] + .36, 0, p[2]) for p in P], .095, st, 18)
    h.parent = R
    h.location = (-.36, 0, .40)
    if opened:
        B.track(h, "location", lambda t: (-.36, 0, .40 + .30 * opened(t)), S)
        B.track(h, "rotation_euler", lambda t: (0, 0, -.9 * opened(t)), S)
    return R


def icon_mesh(kind, name):
    """Cut-paper icons for the labels: keyboard, buds, watch, speaker."""
    R = B.empty(name + "Ic")
    w = glow("IconW", (1, 1, .94), 1.5, clip=False)

    def sl(a, b, x, z, r=.04, m=w, d=.02):
        o = slab(name + "i", a, b, 0, d, m, r, .004)
        o.rotation_euler, o.location, o.parent = (pi / 2, 0, 0), (x, 0, z), R
    dk = M("IconD", (.02, .02, .02), .5, clip=False, wash=False)
    if kind == "keyboard":
        sl(1.25, .72, 0, 0, .12)
        for i in range(5):
            for j in range(2):
                sl(.14, .14, (i - 2) * .21, .17 - j * .20, .03, dk, .035)
        sl(.62, .11, 0, -.21, .03, dk, .035)
    elif kind == "buds":
        for s in (-1, 1):
            sl(.36, .36, s * .30, .16, .17); sl(.13, .50, s * .24, -.15, .06)
    elif kind == "watch":
        sl(.34, 1.05, 0, 0, .06); sl(.62, .62, 0, 0, .16); sl(.44, .44, 0, 0, .1, dk, .035)
    else:
        sl(.62, 1.0, 0, 0, .1); sl(.40, .40, 0, -.18, .19, dk, .035); sl(.2, .2, 0, .28, .09, dk, .035)
    return R


@shot("s19", 32)
def s19(S):
    """SHOWPIECE: the whole desk: green shells sweep past the mug and the plant and reach the computer."""
    wv = Waves(S, [dict(origin=ANT, color=GREEN, front=lambda t: 9 + 31 * t, gap=11, k=.95)], width=.09, decay=60)
    ks, L = desk_set(S, light_at=(0, 20, 0), r=60, key=.30, rim=.7, fill=.6, plate=.7, bk=.8)
    wv.shells(4, 1.7, 6.5, 60)
    c = lambda t: Vector((3.5, 20, 4.2))
    cam(S, lambda t: (Vector((-27 + 5 * t, -33 + 1.5 * t, 33 - 1.5 * t)), c(t)), 40, 8, win=.05)


@shot("s20", 28)
def s20(S):
    """Earbuds, a watch and a speaker send waves of their own."""
    src = [dict(origin=(-7, 14, 2.4), color=PINK, front=lambda t: 1 + 13 * t, gap=8, k=1.0), dict(origin=(5.6, 20, 3), color=YEL, front=lambda t: -2 + 13 * t, gap=8.6, k=.9),
           dict(origin=(-4, 33, 8), color=VIO, front=lambda t: -4 + 14 * t, gap=9, k=1.3), dict(origin=ANT, color=GREEN, front=lambda t: 18 + 13 * t, gap=8, k=.55)]
    wv = Waves(S, src, width=.08, decay=26)
    desk_set(S, lap=False, extras=False, light_at=(0, 18, 0), r=46, key=.5, rim=1.0, fill=.8, plate=.8)
    earbuds((-7, 14, DESK), 18, 1.15), watch((5.6, 20, DESK), -25, 1.35), speaker((-4, 33, DESK), 10, 1.15)
    wv.shells(2, .95, 9, 30)
    c = lambda t: Vector((-1, 20, 3.4))
    cam(S, lambda t: (orbit(c(t), 47 - 3 * t, 16 - 9 * t, 27), c(t)), 46, 5.6, win=-.06)


@shot("s21", 28)
def s21(S):
    """All the colours wash over the computer at once."""
    O = [((-30, 16, 4), PINK, 0), ((32, 12, 5), YEL, 3), ((-14, 2, 6), VIO, 5), (ANT, GREEN, 1)]
    wv = Waves(S, [dict(origin=o, color=c, front=lambda t, p=p: 34 + p + 22 * t, gap=17, k=.75) for o, c, p in O], width=.06, decay=48)
    ks, L = desk_set(S, light_at=(0, 34, 4), r=50, key=.4, fill=.6)
    q = L.put("?", 12, 0, 0, glow("ScrQ", (.85, .62, 1.0), 2.2, clip=False))
    t0 = S.cue("yours")
    B.track(q, "scale", lambda t: (.82 + .22 * B.out(t, t0 - .05, t0 + .2, 2),) * 3, S)
    wv.shells(1, .8, 11, 60)
    c = (0, 42, 8)
    cam(S, lambda t: (orbit(c, 53 - 8 * B.smooth(t, 0, S.dur), 12 - 12 * t, 14), c), 46, 8)


# ---------- 11: label, scramble, code ----------
def air(S, r=16, key=.9, floor=True):
    """A dark place in front of the computer, with soft room lights behind."""
    B.world((.016, .010, .022), 1.0, (.045, .025, .06))
    bokeh(y=46, z=6, n=12, spread=20, size=(.5, 1.2), k=.5)
    light((0, 0, 0), r, key, 1.4, 1.4)
    if not floor:
        return
    z = -5.4                                                          # the computer's own circuit board, far below
    slab("Floor", 120, 90, z - .4, z, board_mat(), .5, .05, (0, 20, 0))
    rr = random.Random(12)
    for i in range(150):
        o = smd(rr.choice("rrccdl"), (round(rr.uniform(-16, 16)) * 1.0, round(rr.uniform(-9, 34)) * 1.0, z), rr.choice((0, pi / 2)), 3.4)
    for x, y, w, p in ((-7, 14, 6, 14), (6.5, 7, 4.2, 10), (3.5, 22, 7.5, 16), (-5.5, 1, 3.2, 8)):
        qfp(f"Fl{x}", w, p, (x, y, z), h=.6)
    lanes = [[(-30, -6 + i * .55), (-4 + i * .3, -6 + i * .55), (4 + i * .3, 2 + i * .55), (40, 2 + i * .55)] for i in range(9)]
    traces([[(x, y) for x, y in p] for p in lanes], .22, .03, M("CopperM", (1.0, .46, .19), .24, metal=1.0)).location.z = z
    g = traces([[(x, y) for x, y in lanes[4]]], .26, .06, glow("FloorGo", GREEN, 2.2, clip=False))
    g.location.z = z
    for i in range(4):
        B.point(f"FlL{i}", (-8 + i * 5.5, 2 + 6 * (i % 2), z + 1.6), 60, .5, (1, .45, .18) if i % 2 else (.55, .35, 1))


SCR = "10110001"
CODE = "10110101"


@shot("s22", 28)
def s22(S):
    """Four messages arrive. The one with the keyboard label is the one the computer keeps."""
    air(S, 22)
    t0 = S.cue("marks") - .05
    rows = [("P", "01101010", PINK, "buds", 4.3), ("G", SCR, GREEN, "keyboard", -.1), ("Y", "11010011", YEL, "watch", -4.5), ("V", "10011100", VIO, "speaker", 8.4)]
    for i, (n, bits, col, ic, z) in enumerate(rows):
        R, bt, tg = pack(S, n, bits, col, ic)
        good = n == "G"
        dr = lambda t, i=i: 13 * (1 - B.out(t, -.35 + .07 * i, .55 + .07 * i, 3))
        away = lambda t: B.smooth(t, t0 + .25, t0 + 1.05)
        if good:
            B.track(R, "location", lambda t, z=z, dr=dr: (-dr(t), -2.6 * B.smooth(t, t0, t0 + .7), z), S)
            B.track(R, "scale", lambda t: (1 + .10 * B.smooth(t, t0, t0 + .6),) * 3, S)
            B.track(tg, "rotation_euler", lambda t: (0, .30 * sin((t - t0) * 9) * math.exp(-2.2 * max(0, t - t0)) * (t > t0) + .06 * sin(t * 4), 0), S)
            B.track(tg, "scale", lambda t: (1 + .42 * B.out(t, S.cue("label") - .05, S.cue("label") + .2, 2),) * 3, S)
        else:
            sg = 1 if i % 2 else -1
            B.track(R, "location", lambda t, z=z, dr=dr, sg=sg: (dr(t) * sg + sg * 15 * away(t), 2.5 * away(t), z + .10 * sin(t * 3 + z)), S)
            B.track(R, "rotation_euler", lambda t, sg=sg: (0, .30 * sg * away(t), -.5 * sg * away(t)), S)
            B.track(tg, "rotation_euler", lambda t, i=i: (0, .10 * sin(t * 4 + i), 0), S)
    c = lambda t: Vector((0, 0, 2.6)).lerp(Vector((-.2, -2, .65)), B.smooth(t, t0, S.dur))
    cam(S, lambda t: (c(t) + Vector((1.8 - 1.8 * t, -30 + 10.6 * B.smooth(t, t0 - .2, S.dur), 1.4)), c(t)), 52, 6, win=.07)


def flick(i, seed=0):
    r = random.Random(i * 7 + seed)
    sq = [r.choice("01") for _ in range(40)]
    return lambda t: sq[int(max(0, t) * 11 + i * .37) % 40]


@shot("s23", 28)
def s23(S):
    """The message up close: its ones and zeros are a muddle, forever changing places."""
    air(S, 14)
    perm = [3, 6, 0, 5, 7, 1, 4, 2]
    R, bt, tg = pack(S, "G", [(lambda t, i=i, f=flick(i): SCR[i] if t < .12 else SCR[perm[i]] if t > S.dur - .36 else f(t)) for i in range(8)], GREEN, "keyboard")
    t0 = S.cue("scrambled") - .05
    padlock(S, R, (2.35, -.25, 1.28))
    w = .62 * 1.12
    order = [0, 1, 2, 3, 4, 5, 6, 7]
    for i in range(8):
        a, b = (i - 3.5) * w, (perm[i] - 3.5) * w
        bt.move(i, lambda t, a=a, b=b, i=i: (B.lerp(a, b, B.smooth(t, t0, t0 + .5)), -.55 * sin(pi * B.smooth(t, t0, t0 + .5)) * (1 if i % 2 else .4), .75 * sin(pi * B.smooth(t, t0, t0 + .5)) * (1 if i % 2 else -1)))
        B.track(bt.tiles[i][0], "rotation_euler", lambda t, i=i: (0, .16 * sin(t * 13 + i * 2) + .5 * sin(pi * B.smooth(t, t0, t0 + .5)) * (1 if i % 2 else -1), 0), S)
    c = (0, 0, .45)
    cam(S, lambda t: (orbit(c, 18.4 - .8 * t, -14 + 12 * t, 5), c), 55, 6)


@shot("s24", 28)
def s24(S):
    """The computer's copy of the secret code slides over the message; tile by tile it turns into 00000100."""
    air(S, 14)
    t0, t1 = S.cue("knows"), S.cue("secret") - .02
    done = lambda i: t1 + .075 * i
    R, bt, tg = pack(S, "G", [(lambda t, i=i: FOUR[i] if t > done(i) else SCR[i]) for i in range(8)], GREEN, "keyboard")
    kt = B.empty("KeyTag", (-2.35, -.2, -1.12))
    br = M("KeyBrass", (1.0, .62, .22), .22, clip=False, wash=False, metal=1.0)
    ring = B.prim("torus", "KeyRing", br, (0, 0, 0), major_radius=.36, minor_radius=.095, major_segments=64, minor_segments=20)
    ring.rotation_euler = (pi / 2, 0, 0)
    bits = [ring, slab("KeyBar", 1.75, .20, -.09, .09, br, .05, .03, (1.28, 0, 0)), slab("KeyT1", .17, .42, -.085, .085, br, .03, .03, (1.98, -.26, 0)), slab("KeyT2", .17, .30, -.085, .085, br, .03, .03, (1.64, -.20, 0))]
    for o in bits[1:]:
        o.rotation_euler = (pi / 2, 0, 0)
        o.location = (o.location.x, 0, o.location.y)
    for o in bits:
        o.parent = kt
    kt.scale = (1.15,) * 3
    padlock(S, R, (2.35, -.25, 1.28), lambda t: B.out(t, S.cue("code") + .10, S.cue("code") + .30, 2))
    cream = glow("CodeOn", (1.0, .78, .48), 3.6, clip=False)
    CR = B.empty("Code")
    cb = slab("CodeBar", .62 * 1.12 * 8 + .6, .86, -.12, .12, M("CodeM", (.80, .62, .47), .35, metal=.4, clip=False, wash=False), .22, .04)
    cb.rotation_euler, cb.parent = (pi / 2, 0, 0), CR
    cd = Bits(S, CODE, .62, 1.12, (0, -.16, 0), parent=CR, name="C", on=cream)
    kt.parent = CR
    B.track(kt, "rotation_euler", lambda t: (0, -.9 * B.smooth(t, t1 - .15, t1 + .12) * (1 - B.smooth(t, t1 + .5, t1 + .75)) + .05 * sin(5 * t), 0), S)
    R.location = (0, 0, -.5)
    CRz = lambda t: -2.35 - 4.2 * (1 - B.out(t, -.1, t0 + .15, 3)) + .42 * B.smooth(t, t1 - .18, t1)
    B.track(CR, "location", lambda t: (0, -.15, CRz(t)), S)
    for i in range(8):
        B.track(bt.tiles[i][0], "rotation_euler", lambda t, i=i: (2 * pi * B.out(t, done(i) - .10, done(i) + .22, 2), 0, 0), S)
        B.track(cd.tiles[i][0], "location", lambda t, i=i: ((i - 3.5) * .62 * 1.12, 0, .30 * max(0, 1 - abs(t - done(i)) / .12)), S)
    l = B.point("Sw", (0, -1.2, -.6), 0, .3, GREEN)
    B.track(l.data, "location", lambda t: (0, 0, 0), S) if False else None
    B.track(l, "location", lambda t: (B.lerp(-2.6, 2.6, B.clamp((t - t1) / .6)), -1.3, -1.0), S)
    B.track(l.data, "energy", lambda t: 24 * B.smooth(t, t1 - .1, t1 + .05), S)
    c = (0, 0, -.45)
    cam(S, lambda t: (orbit(c, 18.6 - .4 * t, 10 - 8 * t, 4), c), 55, 7)


# ---------- 12-13: the letter list ----------
LIST = [("4", "A"), ("5", "B"), ("6", "C"), ("7", "D"), ("8", "E")]


def board_list(S, flip=None, hot=None, second="Q", first="A", glow_k=1.0):
    """A split-flap board: number on the left, letter on the right. flip(t, i): 0 first letter .. 1 second."""
    fr = M("FrameM", (.13, .035, .06), .35, metal=.8, clip=False, wash=False)
    R = B.empty("List")
    b = slab("Frame", 8.8, 14.6, -.6, .10, fr, .8, .12)
    b.rotation_euler, b.parent = (pi / 2, 0, 0), R
    fl = M("Flap", (.022, .022, .026), .42, clip=False, wash=False, bump=(70, .06))
    wh = glow("FlapInk", (.95, .84, .70), .62, clip=False)
    ax = M("Tin", (.80, .79, .77), .24, metal=1.0)
    for i, (n, l) in enumerate(LIST):
        z = (2 - i) * 2.72
        hotm = None
        for j, (x, w) in enumerate(((-2.1, 3.4), (1.95, 3.7))):
            bk = slab("FlB", w, 2.36, -.02, .05, fl, .16, .02)
            bk.rotation_euler, bk.location, bk.parent = (pi / 2, 0, 0), (x, -.16, z), R
            if j == 1 and flip:
                for k, ch in enumerate((first if i == 0 else l, second if i == 0 else l)):
                    e = B.empty("FlE", (x, -.26, z))
                    e.parent = R
                    card = slab("Card", w - .06, 2.30, -.02, .02, fl, .14, .008)
                    card.rotation_euler, card.parent = (pi / 2, 0, 0), e
                    tx = text("FlT", ch, hot if (hot and i == 0) else wh, 1.85, (0, -.03, 0), (pi / 2, 0, 0), depth=.012)
                    tx.parent = e
                    # the front card falls away round its lower edge, the next one is right behind it
                    if k == 0:
                        B.track(e, "rotation_euler", lambda t, i=i: (pi * 1.0 * B.smooth(flip(t, i), 0, .5), 0, 0), S)
                        B.visible(card, lambda t, i=i: flip(t, i) < .25, S)
                        B.visible(tx, lambda t, i=i: flip(t, i) < .25, S)
                    else:
                        B.track(e, "rotation_euler", lambda t, i=i: (-pi / 2 * (1 - B.out(flip(t, i), .25, 1, 2)), 0, 0), S)
                        B.visible(card, lambda t, i=i: flip(t, i) >= .25, S)
                        B.visible(tx, lambda t, i=i: flip(t, i) >= .25, S)
            else:
                tx = text("FlT", n if j == 0 else l, hot if (hot and i == 0) else wh, 1.85, (x, -.23, z), (pi / 2, 0, 0), depth=.012)
                tx.parent = R
            ln = slab("Slit", w, .016, 0, .02, M("SlitM", (.0, .0, .0), .9, clip=False, wash=False), .01, .002)
            ln.rotation_euler, ln.location, ln.parent = (pi / 2, 0, 0), (x, -.215 if not (j == 1 and flip) else -.30, z), R
            for sx in (-1, 1):
                p = slab("Pin", .10, .42, 0, .10, ax, .03, .01)
                p.rotation_euler, p.location, p.parent = (pi / 2, 0, 0), (x + sx * (w / 2 + .02), -.20, z), R
    return R


def hot_mat(S, k):
    m = B.emission("HotInk", GREEN, 1)
    B.track(strength_of(m), "default_value", k, S)
    return m


@shot("s25", 28)
def s25(S):
    """The tiles close up into a 4."""
    air(S, 14)
    R, bt, tg = pack(S, "G", FOUR, GREEN, "keyboard")
    t0 = S.cue("the") - .05
    for i in range(8):
        x = (i - 3.5) * .62 * 1.12
        bt.move(i, lambda t, x=x: (x * (1 - B.smooth(t, t0, t0 + .28)), -.9 * B.smooth(t, t0 - .1, t0 + .2), 0))
        B.track(bt.tiles[i][0], "scale", lambda t: (max(.001, 1 - B.smooth(t, t0 + .14, t0 + .30)),) * 3, S)
    g = glyph("Four", "4", 5.0, (0, -1.5, .1), k=2.8)
    B.track(g, "scale", lambda t: (max(.001, 1.0 * B.out(t, t0 + .18, t0 + .42, 2) + .12 * max(0, sin((t - t0 - .3) * 9)) * math.exp(-5 * max(0, t - t0 - .3)) * (t > t0 + .3)),) * 3, S)
    l = B.point("FL", (0, -3, 0), 0, .5, GREEN)
    B.track(l.data, "energy", lambda t: 70 * B.smooth(t, t0 + .15, t0 + .4), S)
    c = (0, 0, .3)
    cam(S, lambda t: (orbit(c, 18.6 - 1.0 * t, -6 + 8 * t, 4), c), 55, 6)


@shot("s26", 28)
def s26(S):
    """The 4 flies to the list and its row lights: 4 is A."""
    air(S, 24, 1.3, floor=False)
    t0 = S.cue("checks")
    t1 = S.cue("letter") - .05
    hot = hot_mat(S, lambda t: .6 + 2.6 * B.smooth(t, t0 - .05, t0 + .2))
    board_list(S, flip=lambda t, i: 0, hot=hot)
    g = glyph("Four", "4", 2.3, (0, 0, 0), k=2.8)
    z0 = 2 * 2.72
    B.track(g, "location", lambda t: tuple(Vector((-6.0, -9, -4.5)).lerp(Vector((-2.1, -.5, z0)), B.smooth(t, -.15, t0 + .02)) + Vector((0, 0, 1.2 * sin(pi * B.smooth(t, -.15, t0 + .02))))), S)
    B.track(g, "scale", lambda t: (max(.001, 1 - B.smooth(t, t0 - .02, t0 + .12)),) * 3, S)
    tr = spark(S, "Go", lambda t: (B.lerp(-1.0, 1.0, B.smooth(t, t1 - .15, t1 + .1)), -.6, z0), .12, 14, on=lambda t: B.smooth(t, t1 - .2, t1 - .12) * (1 - B.smooth(t, t1 + .1, t1 + .25)))
    l = B.point("RL", (0, -2.5, z0), 0, .6, GREEN)
    B.track(l.data, "energy", lambda t: 80 * B.smooth(t, t0, t0 + .25), S)
    c = lambda t: Vector((0, 0, -1.0)).lerp(Vector((0, 0, -.3)), B.smooth(t, t0, S.dur))
    cam(S, lambda t: (orbit(c(t), 35 - 5 * B.smooth(t, 0, S.dur), -15 + 9 * t, 2), c(t)), 55, 8, win=.06)


def typed(S, L, rows, size=10, color=(.94, .90, 1.0), z=0.0):
    """Letters on the laptop's screen: rows of (char, x, time it appears)."""
    m = glow("ScrInk", color, 2.6, clip=False)
    for ch, x, at in rows:
        o = L.put(ch, size, x, z, m)
        B.track(o, "scale", lambda t, at=at: (max(.001, (t >= at) * (1 + .22 * math.exp(-11 * max(0, t - at)))),) * 3, S)
    return m


def window(L):
    """A plain writing page on the screen."""
    L.panel(L.sw - 3.4, L.sh - 2.6, 0, -.2, B.emission("PageM", (.085, .045, .12), 1.0), .02, .6)
    for i, c in enumerate(((1, .25, .2), (1, .62, .15), (.3, .8, .4))):
        L.panel(.55, .55, -L.sw / 2 + 2.6 + i * .95, L.sh / 2 - 2.2, B.emission(f"Dot{i}", c, .7), .045, .27)


def cursor(S, L, x, size=10, on=lambda t: True):
    o = L.panel(.24, size * .86, 0, 0, glow("CurM", GREEN, 3, clip=False), .05, .1)
    B.track(o, "location", lambda t: (x(t), -.05, -.1), S)
    B.visible(o, lambda t: on(t) and (t * 2.2) % 1 < .62, S)
    return o


@shot("s27", 28)
def s27(S):
    """An A lands on the computer's screen."""
    ks, L = desk_set(S, light_at=(0, 34, 4), r=50, key=.5, fill=.8, screen=1.2)
    window(L)
    t0 = S.cue("types")
    typed(S, L, [("A", -1.2, t0 + .08)], 12)
    cursor(S, L, lambda t: -1.2 if t < t0 + .08 else 4.6, 12)
    l = B.point("AL", (0, 38, 9), 0, 2, (.9, .8, 1))
    B.track(l.data, "energy", lambda t: 900 * B.smooth(t, t0 + .05, t0 + .12) * (.4 + .6 * math.exp(-5 * max(0, t - t0 - .1))), S)
    c = (0, 43, 8.6)
    cam(S, lambda t: (orbit(c, 47 - 5 * B.out(t, 0, S.dur, 2), -9 + 7 * t, 12), c), 48, 8, win=.06)


@shot("s28", 32)
def s28(S):
    """The A cap pops off, turns over, and comes down as a Q."""
    dark_room(.8)
    ks = keyboard(S, near=(AX + 1, 8))
    simple_switches(near=(AX, 4), skip=())
    desk()
    bokeh(y=44, z=2, n=14, spread=26, size=(.7, 1.5), k=.9)
    light((AX + 1, AY, 1), 16, .9, 1.1, 1.2)
    t0, t1 = S.cue("that") - .12, S.cue("Q") + .0
    hop = lambda t: B.out(t, t0 - .25, t0 + .30, 2) - B.smooth(t, t1 - .32, t1 + .02)
    h = lambda t: 2.5 * hop(t)

    def swap(old, new, high, d):
        """One cap hops, turns over and lands with its French letter."""
        k0 = ks[old]
        k1 = Key(new, 1, k0.row, k0.x, k0.y)
        sp = lambda t: 2 * pi * B.smooth(t - d, t0 - .05, t1 - .22)
        half = lambda t: sp(t) < pi
        for k, vis in ((k0, half), (k1, lambda t: not half(t))):
            B.track(k.root, "location", lambda t: (k0.x, k0.y, CAP_Z + high * hop(t - d)), S)
            B.track(k.root, "rotation_euler", lambda t: (0, sp(t), 0), S)
            for o in [k.cap] + k.legends:
                B.visible(o, vis, S)
    swap("A", "Q", 2.5, 0)
    swap("Q", "A", 1.5, .04)
    swap("W", "Z", 1.5, .07)
    swap("Z", "W", 1.5, .06)
    c = lambda t: Vector((AX + .25, AY + .2, 1.5 + .28 * h(t)))
    cam(S, lambda t: (orbit(c(t), 10.6 - .5 * t, 20 - 8 * t, 34 - 2 * t), c(t)), 60, 3.6, focus=lambda t: (AX, AY - .4, 1.3 + .8 * h(t)), win=-.06)


@shot("s29", 28)
def s29(S):
    """The list flips over: 4 is now Q, the rest stay put."""
    air(S, 24, 1.3, floor=False)
    t0 = S.cue("French") - .15
    hot = hot_mat(S, lambda t: .9 + 2.2 * B.smooth(t, t0 + .35, t0 + .6))
    board_list(S, flip=lambda t, i: B.clamp((t - t0 - .07 * (4 - i)) / .42), hot=hot)
    l = B.point("RL", (0, -2.5, 5.4), 0, .6, GREEN)
    B.track(l.data, "energy", lambda t: 15 + 80 * B.smooth(t, t0 + .4, t0 + .7), S)
    c = lambda t: Vector((.3, 0, -1.0)).lerp(Vector((.3, 0, -.3)), B.smooth(t, t0, S.dur + .2))
    cam(S, lambda t: (orbit(c(t), 34 - 4 * B.smooth(t, 0, S.dur), 17 - 10 * t, 2), c(t)), 55, 8, win=.06)


@shot("s30", 28)
def s30(S):
    """The same 4 flies in, and the screen types Q."""
    ks, L = desk_set(S, light_at=(0, 34, 4), r=50, key=.5, fill=.8, screen=1.2)
    window(L)
    t0, t1 = S.cue("types") - .04, S.cue("Q") - .02
    typed(S, L, [("Q", 0, t1)], 12)
    cursor(S, L, lambda t: -4.8 if t < t1 else 6.6, 12)
    g = glyph("Four", "4", 5.4, (0, 0, 0), k=2.6)
    B.track(g, "location", lambda t: tuple(Vector((3.2, 30, 7.0)).lerp(Vector((0, 41.5, 10.5)), B.smooth(t, t0 - .42, t1 - .02))), S)
    B.track(g, "scale", lambda t: (max(.001, B.out(t, -.05, .12, 2) * (1 - B.smooth(t, t1 - .10, t1 + .02))),) * 3, S)
    l = B.point("AL", (0, 38, 9), 0, 2, (.9, .8, 1))
    B.track(l.data, "energy", lambda t: 900 * B.smooth(t, t1 - .03, t1 + .04) * (.4 + .6 * math.exp(-5 * max(0, t - t1))), S)
    c = (0, 43, 8.6)
    cam(S, lambda t: (orbit(c, 49 - 5 * B.out(t, 0, S.dur, 2), 9 - 6 * t, 12), c), 48, 8)


# ---------- 14: lost and sent again ----------
def fly(a, b, k, lift=5):
    return Vector(a).lerp(Vector(b), k) + Vector((0, 0, lift * sin(pi * k)))


@shot("s31", 28)
def s31(S):
    """A message meets another gadget's wave in mid air and falls apart."""
    t0 = S.cue("lost") - .06
    Waves(S, [dict(origin=(9.2, 28, 3), color=YEL, front=lambda t: 12.2 + 30 * (t - t0 + .05), gap=9, k=1.8, count=3)], width=.08, decay=60)
    wv = State.wash
    desk_set(S, light_at=(0, 18, 0), r=50, key=.5)
    watch((9.2, 28, DESK), -35, 1.5)
    R, bt, tg = pack(S, "G", SCR, GREEN, "keyboard", 1.0)
    p = lambda t: fly((-2, 5, 4), (2, 38, 7), .12 + .42 * B.smooth(t, -.4, t0 + .02) + .02 * max(0, t - t0), 5)
    B.track(R, "location", lambda t: tuple(p(t)), S)
    R.rotation_euler = (-.1, 0, 0)
    r = random.Random(9)
    for i, (e, g) in enumerate(bt.tiles):
        x = (i - 3.5) * 1.12
        v = Vector((r.uniform(-9, -1), r.uniform(-7, 3), r.uniform(3, 11)))
        ax = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))
        B.track(e, "location", lambda t, x=x, v=v: tuple(Vector((x, 0, 0)) + (v * (t - t0) + Vector((0, 0, -16)) * (t - t0) ** 2 if t > t0 else Vector())), S)
        B.track(e, "rotation_euler", lambda t, ax=ax: tuple(ax * 1.5 * max(0, t - t0)), S)
    for nm in ("GBd", "GEdge", "GTag"):
        o = bpy.data.objects[nm]
        l0, r0 = o.location.copy(), o.rotation_euler.copy()
        v = Vector((-5, 1, 4)) if nm == "GTag" else Vector((-2.5, 0, 2))   # the tray and its glowing edge stay together
        B.track(o, "location", lambda t, l0=l0, v=v: tuple(l0 + (v * (t - t0) + Vector((0, 0, -15)) * (t - t0) ** 2 if t > t0 else Vector())), S)
        B.track(o, "rotation_euler", lambda t, r0=r0: (r0[0] + .10 * max(0, t - t0), r0[1] - .55 * max(0, t - t0), r0[2]), S)
    sh = bpy.data.materials["GRim"]
    B.track(strength_of(sh), "default_value", lambda t: 2.6 if t < t0 else max(.8, 2.6 - 9 * (t - t0)), S)
    src = [dict(origin=(9.2, 28, 3), color=YEL, front=lambda t: 12.2 + 30 * (t - t0 + .05), gap=9, k=1.6, count=3)]
    w3 = Waves.__new__(Waves)
    w3.S, w3.src = S, src
    w3.shells(2, 1.1, 7, 60)
    fl = B.point("Fl", (1, 21, 10), 0, 1, (1, .7, .2))
    B.track(fl.data, "energy", lambda t: (t > t0) * 2600 * math.exp(-9 * max(0, t - t0)), S)
    c = lambda t: p(min(t, t0)) + Vector((0, 2, -2.2))
    cam(S, lambda t: (Vector((-13 + 2 * t, -6, 13.5)), c(t)), 44, 6, focus=lambda t: p(min(t, t0)), win=.06)


@shot("s32", 28)
def s32(S):
    """The keyboard sends the same message again; it lands in the computer."""
    ks, L = desk_set(S, light_at=(0, 22, 0), r=54, key=.5)
    window(L)
    t0, t1 = S.cue("sends") - .12, S.dur - .28
    R, bt, tg = pack(S, "G", SCR, GREEN, "keyboard", 1.0)
    k = lambda t: B.smooth(t, t0 - .1, t1)
    B.track(R, "location", lambda t: tuple(fly((0, 6, 3.2), (0, 43, 9.6), k(t), 7)), S)
    B.track(R, "scale", lambda t: (max(.001, 1.0 * B.out(t, .12, .45, 2) * (1 - B.smooth(t, t1 - .10, t1 + .03))),) * 3, S)
    B.track(tg, "rotation_euler", lambda t: (0, .22 * sin(t * 8), 0), S)
    typed(S, L, [("A", -1.2, t1)], 12)
    l = B.point("KL", (6, 6, 2), 0, 1, GREEN)
    B.track(l.data, "energy", lambda t: 300 * B.smooth(t, .05, .3) * (1 - B.smooth(t, t0 + .3, t1)), S)
    c = lambda t: Vector((1, 14, 4)).lerp(Vector((0, 36, 8)), k(t))
    cam(S, lambda t: (Vector((-12 + 5 * k(t), -23 + 12 * k(t), 18 - 2 * k(t))), c(t)), 42, 6, focus=lambda t: fly((0, 6, 3.2), (0, 43, 9.6), k(t), 7))


# ---------- 15: the end ----------
WORD = [("H", "11"), ("E", "8"), ("L", "15"), ("L", "15"), ("O", "18")]


@shot("s33", 32)
def s33(S):
    """SHOWPIECE: the keys type HELLO; a green number jumps out of each key and sails off."""
    ks, L = desk_set(S, light_at=(2, 4, 0), r=36, key=.6, fill=.9, rim=1.1)
    window(L)
    n = len(WORD)
    tp = [.22 + i * (S.dur - .62) / (n - 1) for i in range(n)]
    P = [Vector((ks[c].x, ks[c].y, 0)) for c, _ in WORD]
    for c in "HELO":
        hits = [tp[i] for i in range(n) if WORD[i][0] == c]
        ks[c].press(lambda t, hits=hits: max(B.smooth(t, h - .07, h) * (1 - B.out(t, h + .05, h + .16, 2)) for h in hits), S)

    for i, (c, num) in enumerate(WORD):
        g = glyph(f"N{i}", num, 2.5, (0, 0, 0), k=2.8)
        a, b = P[i] + Vector((0, .9, 1.4)), Vector(((-8.5, -3.2, .5, 2, 3.5)[i], 40, 10))      # in typing order, never crossing on screen
        B.track(g, "location", lambda t, a=a, b=b, h=tp[i]: tuple(fly(a, b, B.clamp((t - h) / 1.9) ** 1.35, 4.5) + Vector((0, 0, .9 * B.out(t, h, h + .3, 2)))), S)
        B.track(g, "scale", lambda t, h=tp[i]: (max(.001, B.out(t, h - .02, h + .16, 2)),) * 3, S)
        l = B.point(f"NL{i}", tuple(a), 0, .4, GREEN)
        B.track(l.data, "energy", lambda t, h=tp[i]: 46 * B.smooth(t, h - .02, h + .05) * math.exp(-3.0 * max(0, t - h)), S)
    c = lambda t: Vector((-1.9, 8.0, 2.8))
    cam(S, lambda t: (Vector((3.6 - 2.0 * t, -20.5 + .6 * t, 16.5 - .4 * t)), c(t)), 38, 5, focus=lambda t: (-1, 2, 1.5), win=.06)


@shot("s34", 32)
def s34(S):
    """The numbers reach the screen and become HELLO; pull back to the glowing keyboard."""
    ks, L = desk_set(S, light_at=(0, 24, 0), r=60, key=.55, rim=1.1, screen=1.25)
    window(L)
    n = len(WORD)
    t0, t1 = S.cue("turns") - .15, S.cue("letters") + .10
    at = [B.lerp(t0, t1, i / (n - 1)) for i in range(n)]
    xs = [(i - 2) * 4.7 for i in range(n)]
    typed(S, L, [(c, xs[i], at[i]) for i, (c, _) in enumerate(WORD)], 6.4)
    cursor(S, L, lambda t: xs[0] - 2.2 if t < at[0] else xs[max(i for i in range(n) if t >= at[i])] + 2.7, 6.4)
    for i, (c, num) in enumerate(WORD):
        g = glyph(f"N{i}", num, 3.1, (0, 0, 0), k=2.6)
        b = Vector((xs[i], 42.6, 10.2))
        a = Vector((-6 + i * 3.2, 17 + i * .8, 8.5 + (i % 2) * 1.2))
        B.track(g, "location", lambda t, a=a, b=b, i=i: tuple(fly(a, b, B.smooth(t, at[i] - 1.15, at[i]), 4.5) + Vector((0, 0, .35 * sin(t * 4 + i)))), S)
        B.track(g, "scale", lambda t, i=i: (max(.001, 1 - B.smooth(t, at[i] - .035, at[i] + .02)),) * 3, S)
    sl = B.point("SL", (0, 37, 9), 0, 3, (.9, .8, 1))
    B.track(sl.data, "energy", lambda t: 1400 * sum(math.exp(-6 * (t - a)) for a in at if t >= a) ** .7 * .5 if t >= at[0] else 0, S)
    c0, c1 = Vector((0, 40, 8.2)), Vector((0, 22, 3.8))
    e = lambda t: B.smooth(t, .1, S.dur + .5)
    cam(S, lambda t: (Vector((6 - 13 * e(t), -8, 15)).lerp(Vector((-5, -37, 22.5)), e(t)), c0.lerp(c1, e(t))), 42, 8, win=-.05)


if __name__ == "__main__":
    B.main(os.path.dirname(os.path.abspath(__file__)))
