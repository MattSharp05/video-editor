"""Why a stone arch stands with no glue: 27 shots. Run one: Blender -b --factory-startup -P scenes.py -- --shot s01 --frames mid
Sets: the meadow by day (s01-s09), at dusk (s10-s17, s27-s29), the computer test room (s18-s26). Every motion is cued by spoken words."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *   # noqa: F401,F403

sm, lerp = B.smooth, B.lerp
MID = (0, 0, 2.55)                        # centre of the arch and its blocks
HOOK0, HOOK1 = ((3.4, -13.6, 4.2), (.05, 0, 2.45), 35), ((3.0, -11.6, .95), (.1, 0, 2.55), 35)


def blocks(**k):
    return [block(-1, **k), block(1, **k)]


def settle(t, at, n=5.0, f=30.0, amp=1.0):
    return 0.0 if t < at else amp * math.exp(-(t - at) * n) * sin((t - at) * f)


def path(*keys):
    """Piecewise smooth number: path((t0, v0), (t1, v1), ...), straight between keys."""
    def f(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for (a, x), (b, y) in zip(keys, keys[1:]):
            if t <= b:
                return x + (y - x) * (t - a) / max(1e-6, b - a)
        return keys[-1][1]
    return f


def ease_cam(a, b, S, t0=0.0, t1=None):
    t1 = S.dur if t1 is None else t1
    return lambda t: tuple(lerp(x, y, sm(t, t0, t1)) if isinstance(x, (int, float)) else lerp(tuple(x), tuple(y), sm(t, t0, t1)) for x, y in zip(a, b))


# ---------------------------------------------------------------- 1-2 the question, and the wrong idea
@B.shot("s01", "cycles", 24)
def s01(S):
    meadow(S)
    st = arch()
    e = closing(-.45, S.cue("glue") + .28, .85)
    explode(S, st, e)
    for b, sd in zip(blocks(), (-1, 1)):
        x0 = b.location.x
        B.track(b, "location", lambda t, sd=sd, x0=x0: (x0 + sd * .55 * e(0, t), 0, Z0 / 2), S)
    cam(S, ease_cam(HOOK0, HOOK1, S, -.6, S.dur + .4))


@B.shot("s02", "cycles", 24)
def s02(S):
    on = S.cue("top") - .03
    meadow(S, sunfn=lambda t: 1 - .93 * sm(t, .05, on - .35))
    arch()
    blocks()
    d = bpy.data.lights.new("Spot", "SPOT")
    d.spot_size, d.spot_blend, d.shadow_soft_size, d.color = math.radians(13), .25, .12, (.93, .97, 1)
    sp = B.link(bpy.data.objects.new("Spot", d))
    sp.location = (-2.4, -6.5, 9.2)
    B.aim(sp, centre(6, .6))
    B.track(d, "energy", lambda t: 5200.0 if t >= on else 0.0, S)
    cam(S, lambda t: (lerp((1.2, -12.2, 1.5), (.75, -6.2, 2.9), sm(t, .1, S.dur + .5)), lerp((0, 0, 2.7), (0, 0, 3.72), sm(t, .1, S.dur * .8)), 35))


@B.shot("s03", "cycles", 24)
def s03(S):
    gone, land = S.cue("no"), S.cue("alone")
    meadow(S, sunfn=lambda t: .30)
    st = arch()
    blocks()
    for i, o in st.items():
        if i != 6:
            B.visible(o, lambda t: t < gone, S)
            puff(S, centre(i, .6), gone - .02, 2, .34, .5, .25, .15, .35, i)
    c = centre(6, .6)
    rest = .30
    H = c.z - rest
    tf = math.sqrt(2 * H / 9.8)
    t0 = land - tf
    z = lambda t: c.z - min(H, 4.9 * max(0, t - t0) ** 2) + abs(settle(t, land, 9, 16, .10))
    st[6].rotation_mode = "XYZ"
    B.track(st[6], "location", lambda t: (0, 0, z(t)), S)
    B.track(st[6], "rotation_euler", lambda t: (0, .05 * settle(t, land, 6, 17), 0), S)
    puff(S, (0, 0, 0), land, 13, .62, 1.3, 1.5, .4, .7, 3)
    d = bpy.data.lights.new("Spot", "SPOT")
    d.spot_size, d.spot_blend, d.shadow_soft_size, d.color = math.radians(15), .3, .12, (.93, .97, 1)
    sp = B.link(bpy.data.objects.new("Spot", d))
    sp.location = (-2.4, -6.5, 9.2)
    sp.rotation_mode = "QUATERNION"
    B.track(sp, "rotation_quaternion", lambda t: (Vector((0, 0, z(t))) - sp.location).to_track_quat("-Z", "Y"), S)
    d.energy = 5200
    cam(S, lambda t: ((.9, -11.6 + .3 * sm(t, 0, S.dur), 1.5), (0, 0, 2.35)), 35, jolts=[(land, .07)])


# ---------------------------------------------------------------- 3 the wedge
def flat(i=6):
    """Stone 6 is upright: wide side up. Every stone is the same wedge, so the rank uses copies of it."""
    o = stone(6)
    o["tint"] = random.Random(i * 7 + 3).random()
    return o


@B.shot("s04", "cycles", 24)
def s04(S):
    meadow(S, grass=16000)
    turn = S.cue("wedge") - .12
    h = .30
    for k in range(13):                                             # three rows, like a class photo
        row, n0 = (0, 0) if k < 4 else (1, 4) if k < 8 else (2, 8)
        cnt = (4, 4, 5)[row]
        x = (k - n0 - (cnt - 1) / 2) * (.82, .98, 1.02)[row] + (0, .30, .0)[row]
        y = -1.0 + 2.1 * row
        o = flat(k)
        at = -.40 + .07 * ((k * 5) % 13)
        up = (0, .36, .80)[row]
        if k == n0:
            sh = B.prim("cube", "Shelf", granite(), (0, y, up / 2 - .01), size=1, smooth_shade=False)
            sh.scale = (cnt * 1.0 + .7, 1.5, max(.02, up))
            bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
            B.bevel(sh, .03, 3)
            sh.hide_render = row == 0
        o.rotation_mode = "XYZ"
        B.track(o, "location", lambda t, x=x, y=y, at=at, up=up: (x, y, up + h + 2.6 * (1 - B.clamp((t - at) / .30) ** 2) + abs(settle(t, at + .30, 9, 18, .07))), S)
        B.track(o, "rotation_euler", lambda t, k=k: (0, 0, 1.45 * (1 - B.out(t, turn + .018 * k, turn + .42 + .018 * k, 3))), S)
        if at + .3 > 0:
            puff(S, (x, y - .3, up), at + .30, 4, .18, .6, .4, .10, .35, k)
    cam(S, lambda t: (lerp((.75, -8.2, 2.2), (.15, -7.2, 1.9), sm(t, 0, S.dur)), (.05, .6, 1.0)), 35)


@B.shot("s05", "cycles", 28)
def s05(S):
    meadow(S, grass=9000)
    o = flat(2)
    o.location = (0, 0, .95)
    ped = B.prim("cylinder", "Ped", granite(), (0, 0, .32), radius=.62, depth=.64, vertices=64)
    B.bevel(ped, .04, 3)
    y = -DEPTH / 2 - .03
    wt, wb = (RI + .6) * sin(pi / 26), RI * sin(pi / 26)
    zt, zb = .95 + .30, .95 - .30
    w, n = S.cue("wide"), S.cue("narrow")
    for zz, ww, t0 in ((zt, wt, w), (zb, wb, n)):
        chalk(S, (-ww, y, zz), (ww, y, zz), t0 - .04, t0 + .28, .017)
        for sd in (-1, 1):
            u = .09 if zz == zt else -.09
            chalk(S, (sd * ww, y, zz - .06), (sd * ww, y, zz + .06), t0 + (.0 if sd < 0 else .24), t0 + (.08 if sd < 0 else .34), .013)
    cam(S, lambda t: (lerp((.50, -3.0, 1.55), (.16, -2.62, 1.30), sm(t, 0, S.dur)), (0, 0, .93 + .0 * t)), 42, 4.0, lambda t: (0, -.5, .95))


# ---------------------------------------------------------------- 4 why a wedge doesn't drop
def post(x, y=0, h=1.0, w=.5, m=None):
    p = B.prim("cube", "Post", m or granite(), (x, y, h / 2), size=1, smooth_shade=False)
    p.scale = (w, .9, h)
    bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
    B.bevel(p, .03, 3)
    return p


SLOT = (pi / 2)


def slot(cx, z, i_mid=6):
    """Stones 5 and 7 held up by posts, with an empty wedge-shaped slot between them."""
    out = []
    for i in (5, 7):
        o = stone(i)
        o.location = Vector(o.location) + Vector((cx, 0, z))
        out.append(o)
    return out


@B.shot("s06", "cycles", 24)
def s06(S):
    meadow(S, grass=9000)
    lift = -2.05                                          # the ring's crown comes down to eye level
    zc = centre(6, .6).z + lift
    L_, R_ = -.86, .86
    # right: a wedge over a wedge slot; left: a straight block over a straight slot
    ns = slot(R_, lift)
    for o in ns:
        post(o.location.x + (.22 if o.location.x > R_ else -.22) * 0, 0, o.location.z - .33, .42)
    hw = .30
    m = stone_mat()

    def straight(x, z, w, tint):
        o = B.prim("cube", "Straight", m, (0, 0, 0), size=1, smooth_shade=False)
        o.scale = (w, DEPTH, .6)
        bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
        tag(o.data, [v.co.copy() for v in o.data.vertices], 100)
        B.bevel(o, .028, 3)
        setup(o, 3)
        o["tint"] = tint
        o.location = (x, 0, z)
        return o
    for sd in (-1, 1):
        o = straight(L_ + sd * .52, zc, .46, .2 + .3 * (sd > 0))
        post(o.location.x, 0, zc - .31, .40)
    a = S.cue("pulls") - .10
    drop = lambda t: .5 * 5.2 * max(0, t - a) ** 2
    b = straight(L_, 0, .56, .75)
    z0 = zc + .78
    B.track(b, "location", lambda t: (L_, 0, max(.31, z0 - drop(t))), S)
    k = stone(6)
    jam = lambda t: max(0.10, .78 - min(drop(t), .68))
    B.track(k, "location", lambda t: (R_, 0, zc + jam(t)), S)
    puff(S, (L_, 0, 0), a + math.sqrt(2 * (z0 - .31) / 5.2), 7, .25, .7, .5, .15, .45, 2)
    cam(S, lambda t: (lerp((.10, -6.6, 2.15), (.04, -6.0, 1.75), sm(t, 0, S.dur)), lerp((0, 0, 1.55), (0, 0, 1.30), sm(t, .3, S.dur))), 35)


@B.shot("s07", "cycles", 28)
def s07(S):
    meadow(S, grass=7000)
    lift = -2.05
    zc = centre(6, .6).z + lift
    for o in slot(0, lift):
        post(o.location.x, 0, o.location.z - .33, .42)
    j = S.cue("jams")
    k = stone(6)
    B.track(k, "location", lambda t: (0, 0, zc + .10 * (1 - B.clamp(t / j) ** 1.6) - .006 * settle(t, j, 12, 60)), S)
    for sd in (-1, 1):
        for q, z in enumerate((.2, -.05)):
            puff(S, (sd * .27, -.5, zc + z), j, 5, .13, .8, .22, .06, .75, 5 + q + sd)
    cam(S, lambda t: (lerp((.95, -3.2, 2.45), (.70, -2.8, 2.25), sm(t, 0, S.dur)), (0, 0, zc - .02)), 35, 5.6, lambda t: (0, -.5, zc), jolts=[(j, .022)])


# ---------------------------------------------------------------- 5 pushes and pushes back
def trio_posts(lift):
    for i in (5, 7):
        c = centre(i, .6)
        post(c.x * 1.25, 0, c.z + lift - .40, .60)


@B.shot("s08", "cycles", 28)
def s08(S):
    meadow(S, grass=7000)
    lift = -2.05
    a, b = S.cue("pushes"), S.cue("push")
    k = lambda t: .62 * sm(t, a - .05, a + .22) + settle(t, a + .2, 4, 17, .12) - 1.20 * sm(t, b - .05, b + .22) - settle(t, b + .2, 4, 17, .14) + .50 * sm(t, S.dur - .42, S.dur - .12)
    objs = {5: jelly(S, 5, lambda t: 0, lambda t: -k(t)), 6: jelly(S, 6, k, k), 7: jelly(S, 7, lambda t: -k(t), lambda t: 0)}
    for i, o in objs.items():
        c = Vector(o.location) + Vector((0, 0, lift))
        o.location = c
    trio_posts(lift)
    cz = centre(6, .6).z + lift
    cam(S, lambda t: (orbit((0, 0, cz), 3.55, lerp(16, -10, sm(t, 0, S.dur)), 13), (0, 0, cz - .12)), 35, 5.6, lambda t: (0, -.5, cz))


@B.shot("s09", "cycles", 28)
def s09(S):
    meadow(S, grass=7000, power=.62)
    lift = -2.05
    cz = centre(6, .6).z + lift
    st = {i: stone(i) for i in (5, 6, 7)}
    for o in st.values():
        o.location = Vector(o.location) + Vector((0, 0, lift))
    trio_posts(lift)
    q = S.cue("squeeze")
    lv = lambda j, t: {7: 1.0 * sm(t, q - .08, q + .10), 6: 1.0 * sm(t, q + .12, q + .32)}.get(j, 0)
    gold(S, st, lv)
    hoops(S, lv, at=(0, 0, lift), joints=(6, 7), w=.022, glow=2.3)
    for j, sd in ((7, -1), (6, 1)):
        l = B.point("GL", (sd * .30, -.95, cz), 0, .12, (1, .50, .10))
        l.visible_glossy = False
        B.track(l.data, "energy", lambda t, j=j: 26 * lv(j, t), S)
    bloom(S, .5, .4)
    cam(S, lambda t: (lerp((-.25, -3.7, cz + .75), (-.50, -2.65, cz + .46), B.out(t, 0, .7, 3)), lerp((0, 0, cz), (-.06, -.2, cz), B.out(t, 0, .7, 3))), 35)


# ---------------------------------------------------------------- 6 stone to stone
def glass():
    return stone_mat("GlassM", "glass")


def th(j):
    return pi * j / N


@B.shot("s10", "cycles", 28)
def s10(S):
    meadow(S, dusk=True, grass=44000)
    gs = arch(mat=glass())
    blocks()
    a0, a1 = pi * .56, pi * .17                                       # the glow runs from the top stone down the right side
    R = RI + .30
    P = lambda a, dr=0.0, y=0.0: Vector(((R + dr) * cos(a), y, (R + dr) * sin(a) + Z0))
    run = lambda t: lerp(a0, a1, B.clamp(t / S.dur))
    pas = {j: next((f / 30 for f in range(-90, S.n + 1) if run(f / 30) <= th(j)), 99) if th(j) < a0 else 99 for j in range(14)}
    flash = lambda j, t: 0 if t < pas[j] else .28 + 1.1 * math.exp(-(t - pas[j]) * 4.5)
    hoops(S, flash, w=.028, glow=2.1)
    gold(S, gs, lambda j, t: 1.35 * flash(j, t))                      # judge: the gold should fill each stone it passes
    ribbon(S, lambda a, t: (.38 + .95 * math.exp(-max(0, a - run(t)) * 4)) * sm(a - run(t), -.02, .03) * (a < a0), r=R, w=.026, glow=2.4)
    bd = B.prim("uv_sphere", "Bead", B.emission("BeadM", (1, .40, .02), 5), radius=.075)
    bd.visible_glossy = False
    bd.visible_shadow = False
    B.track(bd, "location", lambda t: tuple(P(run(t))), S)
    l = B.point("BeadL", (0, 0, 0), 30, .08, (1, .50, .10))
    l.visible_glossy = False
    B.track(l, "location", lambda t: tuple(P(run(t), 0, -.7)), S)
    bloom(S, .55, .4, 1.4)
    eye = lambda t: P(run(t) + .10, 1.0, -2.75) + Vector((-.9, 0, .25))
    cam(S, lambda t: (eye(t), P(run(t) - .10, -.02, 0)), 30, 4.0, lambda t: P(run(t), 0, -.5))


@B.shot("s11", "cycles", 28)
def s11(S):
    meadow(S, dusk=True)
    arch(mat=glass())
    blocks()
    t1 = S.cue("sides") + .12
    front = lambda t: lerp(.10, pi / 2 + .05, B.clamp((t + .15) / (t1 + .15)))
    lv = lambda j, t: sm(front(t) - abs(th(j) - pi / 2), -.04, .06)
    hoops(S, lambda j, t: lv(j, t) * (.75 + .6 * math.exp(-max(0, front(t) - abs(th(j) - pi / 2)) * 5)), w=.045, glow=2.1)
    ribbon(S, lambda a, t: .9 * sm(front(t) - abs(a - pi / 2), -.02, .05), r=RI + .30, w=.026, glow=2.1)
    for sd in (-1, 1):
        l = B.point("Foot", (sd * 1.75, -1.0, 1.9), 0, .25, (1, .50, .10))
        l.visible_glossy = False
        B.track(l.data, "energy", lambda t: 10 + 420 * sm(t, t1 - .25, t1 + .05), S)
    l = B.point("Crown", (0, -1.0, 2.9), 90, .3, (1, .50, .10))
    l.visible_glossy = False
    bloom(S, .6, .5, 1.4)
    cam(S, lambda t: (lerp((1.5, -15.5, 2.3), (.7, -11.9, 1.5), B.out(t, -.1, S.dur, 2)), (0, 0, 2.6)), 35)


# ---------------------------------------------------------------- 7 the end blocks
def feet_gold(S, st, level=1.0, at=(0, 0, 0)):
    gold(S, st, lambda j, t: level(j, t) if callable(level) else level)


SLIDE = 1.2                                                  # bake second the skid reaches


@B.shot("s12", "cycles", 24)
def s12(S):
    meadow(S, dusk=True, power=1.5)
    swap, go = S.cue("ends") + .02, S.cue("pushes") - .12
    fr = path((go, 0), (S.dur, SLIDE))
    s = Sim(S, "slide", fr, box=True, chips=False)
    for b in s.blocks:
        show(b, lambda t: t >= swap, S)
    for b in blocks():
        show(b, lambda t: t < swap, S)
    for sd in (-1, 1):
        puff(S, (sd * 2.6, -.9, .6), swap - .02, 7, .42, .6, .8, .3, .35, 4 + sd)
        puff(S, (sd * 3.3, -.7, .05), go + .75, 6, .3, 1.0, .7, .12, .4, 9 + sd)
    op = opening("slide")
    g = lambda j, t: (.85 if j not in (0, 13) else .85 + .7 * sm(t, swap, go)) * (1 - sm(op(j, fr(t)), .012, .07))   # an open joint goes dark
    gold(S, s.st, g)
    for sd in (-1, 1):
        l = B.point("Foot", (sd * 2.2, -1.1, 1.75), 60, .2, (1, .50, .10))
        l.visible_glossy = False
    bloom(S, .5, .35)
    cam(S, ease_cam(((1.0, -12.4, 1.25), (0, 0, 2.5)), ((.5, -13.2, 1.15), (0, 0, 2.3)), S))


@B.shot("s14", "cycles", 24)
def s14(S):
    meadow(S, dusk=True, power=1.5)
    thud = .05
    st = arch()
    for b in blocks():
        B.track(b, "scale", lambda t: (1 + .10 * math.exp(-max(0, t - thud) * 14), 1 + .10 * math.exp(-max(0, t - thud) * 14), 1 - .05 * math.exp(-max(0, t - thud) * 14)), S)
    for sd in (-1, 1):
        puff(S, (sd * 2.6, -.3, .02), thud - .02, 14, .55, 1.3, 1.5, .22, .75, 4 + sd)
    h = S.cue("stop")
    gold(S, st, lambda j, t: .9 + (.9 * math.exp(-((t - h) / .3) ** 2) if j in (0, 13) else 0))
    for sd in (-1, 1):
        l = B.point("Foot", (sd * 2.2, -1.1, 1.75), 60, .2, (1, .50, .10))
        l.visible_glossy = False
    bloom(S, .5, .35)
    cam(S, ease_cam(((5.6, -8.4, .95), (.55, 0, 2.05)), ((5.0, -8.9, 1.05), (.45, 0, 2.15)), S), 35, jolts=[(thud, .10)])


# ---------------------------------------------------------------- 8 one stone goes missing
G = 9                                                        # the side stone


@B.shot("s15", "cycles", 24)
def s15(S):
    meadow(S, dusk=True, power=1.6)
    st = arch()
    blocks()
    gold(S, st, lambda j, t: .75)
    c = centre(G, .6)
    tgt = c + Vector((.05, -.95, .30))
    start = centre(3, .6) + Vector((.6, -1.5, 1.5))
    k = lambda t: sm(t, -.25, S.cue("one") + .25)
    grip = lambda t: (Vector(start).lerp(tgt, k(t)) + Vector((.10 * sin(t * 5) * (1 - k(t)), 0, .05 * sin(t * 4))), Vector((.18 * sin(t * 5 + 1) * (1 - k(t)), -.62, .78)))
    plunger(S, grip, lambda t: Vector(grip(t)[0]) + Vector((.3, -2.2, 9)))
    bloom(S, .5, .3)
    cam(S, ease_cam(((2.4, -9.2, 5.4), (.25, 0, 2.9)), ((.4, -8.6, 4.6), (-.55, 0, 2.9)), S))


@B.shot("s16", "cycles", 28)
def s16(S):
    meadow(S, dusk=True, power=1.6)
    st = arch()
    blocks()
    m = S.cue("missing")
    gold(S, st, lambda j, t: .75 * (1 - sm(t, m - .05, m + .12)))
    prop(st[G], "ghost", lambda t: sm(t, m - .04, m + .14), S)
    B.visible(st[G], lambda t: t < m + .16, S)
    dashes(S, G, lambda t: t >= m)
    bloom(S, .4, .25)
    c = centre(G, .6)
    cam(S, lambda t: (lerp((-.9, -7.4, 4.1), (-1.15, -4.9, 3.7), sm(t, 0, S.dur * .8)), lerp((-.7, 0, 2.95), tuple(c + Vector((.12, 0, -.05))), sm(t, 0, S.dur * .7))), 35)


# ---------------------------------------------------------------- 9 it can't cross; into the computer
@B.shot("s17", "cycles", 28)
def s17(S):
    meadow(S, dusk=True, grass=9000)
    arch(mat=glass(), skip=(G,))
    blocks()
    dashes(S, G, lambda t: True, strength=2.4)
    hit, off = S.cue("cant") + .05, S.cue("gap") + .02
    edge = th(G)
    f = path((0, pi * .40), (hit, edge))
    die = lambda t: 1 - sm(t, off - .05, off + .22)
    press = lambda t: 0 if t < hit else (.5 + .5 * sin((t - hit) * 17)) * math.exp(-(t - hit) * .9)
    ribbon(S, lambda a, t: die(t) * (sm(f(t) - a, -.02, .03) * (a < edge)), r=RI + .30, w=.030, glow=2.1, a0=pi * .25, a1=edge)
    hoops(S, lambda j, t: (0 if j > G else die(t) * sm(f(t) - th(j), -.03, .03) * (.8 + (.9 * press(t) if j == G else 0))), joints=range(3, G + 1), w=.040, glow=2.1)
    p = Vector(((RI + .3) * cos(edge), -.75, (RI + .3) * sin(edge) + Z0))
    l = B.point("EdgeL", p, 0, .10, (1, .50, .10))
    l.visible_glossy = False
    B.track(l.data, "energy", lambda t: die(t) * sm(t, hit - .1, hit + .05) * (30 + 50 * press(t)), S)
    bloom(S, .55, .5, 1.4)
    c = centre(G, .6)
    cam(S, lambda t: (lerp((-.35, -5.6, 3.75), (-1.05, -4.1, 3.6), sm(t, 0, S.dur)), lerp((-.55, 0, 3.25), tuple(c + Vector((.10, 0, .02))), sm(t, 0, hit + .2))), 35)


FAR = 15.0


@B.shot("s18", "cycles", 28)
def s18(S):
    bpy.context.scene.render.motion_blur_shutter = .18                 # judge: blur smeared the gap edges on the way through
    lab(S, 1.0, lambda t: 1.5 * sm(t, .05, .55) + .8 * math.exp(-((t - .45) / .22) ** 2), at=(0, FAR, 0), far=24)
    c = centre(G, .6)
    g = {i: stone(i, mat=glass()) for i in (7, 8, 10, 11)}
    for o in g.values():
        B.visible(o, lambda t: t < .6, S)
    st = arch()
    shut = S.cue("computer") + .16
    e = closing(.15, shut, 1.0)
    explode(S, st, lambda i, t: e(i, t) + 5.5 * (1 - B.out(t, .10 + .025 * i, .95 + .02 * i, 3)), at=(0, FAR, 0))
    for b, sd in zip(blocks(), (-1, 1)):
        B.track(b, "location", lambda t, sd=sd: (sd * (2.6 + .55 * e(0, t)), FAR, Z0 / 2 + 5 * (1 - B.out(t, .02, .62, 3))), S)
    gold(S, st, lambda j, t: .9 * sm(t, shut + .02 + .012 * abs(j - 6.5), shut + .16 + .012 * abs(j - 6.5)))
    bloom(S, .5, .35)
    k = lambda t: B.clamp(t / 1.75)
    way = lambda t: 1 - (1 - k(t)) ** 2.4

    def f(t):
        y = lerp(-3.4, FAR - 12.4, way(t))
        near = 1 - sm(y, .4, FAR - 12.5)
        pos = (lerp(1.1, c.x, near), y, lerp(1.55, c.z, near))
        return pos, (lerp(0, c.x, near), y + 8 if y < FAR - 12.4 - .01 else FAR, lerp(2.55 - .9 * (1 - way(t)) * 1.2, c.z, near)), lerp(35, 24, 1 - sm(t, .2, 1.5))
    dashes(S, G, lambda t: f(t)[0][1] < -1.5, r=.007)
    for b in [x for x in bpy.context.scene.objects if x.name.startswith("Block")]:
        show(b, lambda t: t >= .27, S)
    for o in st.values():
        B.visible(o, lambda t: t >= .27, S)
    cam(S, lambda t: (f(t)[0], (f(t)[1][0], lerp(f(t)[0][1] + 8, FAR, way(t)), f(t)[1][2]), f(t)[2]))


# ---------------------------------------------------------------- 10 the side stone
def grip_on(sim, i, T=.6):
    """Plunger on the front of a pulled stone, riding with it."""
    make = yank()(sim, centre(i, T))

    def g(t):
        p, q = make(t)
        d = q @ Vector((0, -1, 0))
        return p + sim.off + d * (DEPTH / 2 + .004), d + Vector((0, 0, .0))
    return g


def rope_to(g, up=(2.6, -7.5, 7.5)):
    return lambda t: Vector(g(t)[0]) + Vector(up)


SIDE0 = .72                                                  # bake second at the end of s19
SIDE1 = 2.02                                                 # and at the end of s20


@B.shot("s19", "cycles", 24)
def s19(S):
    lab(S)
    p = S.cue("pulled") - .04
    fr = path((p, 0), (S.dur, SIDE0 - .08))
    s = Sim(S, "side", fr, pulled=yank())
    gold(S, s.st, lambda j, t: .9 * (1 - sm(t, p + .05, p + .16)))
    g = grip_on(s, G)
    plunger(S, g, rope_to(g), lambda t: 1 + .35 * sm(t, p - .22, p - .02) * (1 - sm(t, p, p + .12)) - .35 * math.exp(-((t - .12) / .07) ** 2))
    bloom(S, .5, .3)
    cam(S, lambda t: (lerp((-4.9, -7.0, 3.3), (-4.6, -7.7, 3.0), sm(t, 0, S.dur)), (-.55, -.5, 2.95)), 35)


@B.shot("s20", "cycles", 32)
def s20(S):
    lab(S, 1.05)
    cr = S.cue("crash")
    fr = path((0, SIDE0 - .08), (cr, 1.60), (S.dur, SIDE1))
    s = Sim(S, "side", fr, pulled=yank(), chip_k=2.6)
    g = grip_on(s, G)
    plunger(S, g, rope_to(g))
    for n, (ts, pos, v) in enumerate([q for q in landings("side", 2.5, hi=2.05) if q[1][2] < 1.0]):
        at = next((f / 30 for f in range(S.n + 1) if fr(f / 30) >= ts), None)
        if at is not None:
            puff(S, (pos[0], pos[1], max(.02, pos[2] - .3)), at - .01, 14, .85, 1.1, 1.5, .55, .5, 20 + n, .8, .8)          # judge: thinner, clears so the landing shows
    b = B.area("Back", (1.5, 7.5, 1.6), (0, 0, 1.4), 1500, 3.0, (.70, .84, 1), 2)
    b.visible_glossy = False
    cam(S, lambda t: (lerp((2.5, -9.0, .70), (1.6, -6.5, .60), sm(t, .1, S.dur)), lerp((-.15, 0, 2.35), (-.10, 0, 1.45), sm(t, .2, cr + .15))), 32, jolts=[(cr, .10), (cr + .28, .05)])


# ---------------------------------------------------------------- 11 the top stone
TOP0, TOUCH = .30, .615


@B.shot("s21", "cycles", 24)
def s21(S):
    lab(S)
    whole, p = S.cue("it") - .02, S.cue("pulled") - .04
    back = lambda t: SIDE1 * (1 - sm(t, -.35, whole)) if t < whole else 0
    a = Sim(S, "side", back, pulled=yank(), vis=lambda t: t < whole)
    b = Sim(S, "top", path((p, 0), (S.dur, TOP0)), pulled=yank(), vis=lambda t: t >= whole)
    gold(S, b.st, lambda j, t: .9 * sm(t, whole, whole + .10) * (1 - sm(t, p + .10, p + .24)))
    g = grip_on(b, 6)
    on = lambda t: t >= whole + .05
    for o in plunger(S, lambda t: (g(t)[0] + Vector((.0, -1.2, .6)) * (1 - B.out(t, whole + .05, p - .10, 3)), g(t)[1]), rope_to(g, (1.2, -6, 8)),
                     lambda t: 1 - .4 * math.exp(-((t - p + .08) / .05) ** 2)):
        B.visible(o, on, S)
    bloom(S, .5, .3)
    cam(S, lambda t: (lerp((2.2, -11.4, 1.1), (1.7, -8.2, 3.6), sm(t, whole - .3, S.dur)), lerp((0, 0, 2.3), (0, -.1, 3.25), sm(t, whole - .3, S.dur - .1))), 35)


def top_gap(sec):
    """Opening between stones 5 and 7 (m) at a bake second, from the bake."""
    d = B.CACHE.get("topnpz")
    if d is None:
        z = np.load(os.path.join(HERE, "out/sim/top.npz"))
        P, own = z["poses"], z["stone"]
        rel = P @ np.linalg.inv(P[0].astype(np.float64))
        res = []
        for f in range(len(P)):
            q = []
            for i, u in ((5, 1), (7, -1)):
                k = np.where(own == i)[0][0]
                a = ang(i, u)
                q.append([(rel[f, k] @ np.array([r * cos(a), 0, r * sin(a) + Z0, 1]))[0] for r in (RI, RI + .6)])
            res.append(min(q[0][0] - q[1][0], q[0][1] - q[1][1]))
        d = B.CACHE["topnpz"] = np.array(res)
    return float(np.interp(60 + sec * 60, np.arange(len(d)), d))


@B.shot("s23", "cycles", 32)
def s23(S):
    lab(S, .62)
    ln, cl = S.cue("leaned") - .05, S.cue("gap") - .06
    shut = next(k / 240 for k in range(60, 240) if top_gap(k / 240) < .006)          # bake second at which the gap is gone
    fr = path((0, TOP0), (ln, .36), (cl, shut), (S.dur, max(shut + .03, TOUCH)))
    s = Sim(S, "top", fr, pulled=yank(), whole=(7,))
    for o in s.st[6]:
        o.hide_render = True
    gold(S, s.st, lambda j, t: (1.3 + .9 * math.exp(-((t - cl - .22) / .10) ** 2)) * sm(t, cl + .04, cl + .12) if j in (6, 7) else 0)
    gp = lambda t: max(0.0, top_gap(fr(t)))
    beam(S, gp)
    b = B.area("Above", (0, 0, 8.6), (0, 0, 0), 1500, .7, (.86, .93, 1), 1.0)
    b.visible_glossy = False
    f = B.area("Under", (-2.5, -4.0, .4), (0, 0, 3.6), 260, 2.2, (.62, .78, 1))
    f.visible_glossy = False
    bloom(S, .5, .35, 1.4)
    cam(S, lambda t: (lerp((1.35, -2.9, .55), (.70, -2.85, 1.25), sm(t, 0, S.dur)), lerp((-.02, 0, 3.75), (0, 0, 3.30), sm(t, 0, S.dur))), 30, jolts=[(cl, .02)])


@B.shot("s24", "cycles", 24)
def s24(S):
    lab(S)
    s = Sim(S, "top", lambda t: TOUCH + .03 + t, pulled=yank())
    gold(S, s.st, lambda j, t: 0 if (j in (6, 7) and t < .05) else .9 + .8 * math.exp(-t * 6))
    for o in s.st[6]:
        o.hide_render = True
    bloom(S, .5, .35)
    cam(S, lambda t: (lerp((1.3, -11.6, 1.55), (1.3, -12.4, 1.55), B.out(t, 0, .6, 3)), (0, 0, 2.45)), 35)


# ---------------------------------------------------------------- 12 a thinner arch
TK = (0, 5.2, 0)
THIN0 = .40


@B.shot("s25", "cycles", 24)
def s25(S):
    lab(S, 1.15, at=(0, 2, 0))
    shut, p = S.cue("always") + .02, S.cue("work") - .02
    e = closing(-.12, shut, 1.0)
    on0, on1 = (lambda t: t < shut + .05), (lambda t: t >= shut + .05)
    fr = path((p, 0), (S.dur, THIN0))
    for T, case, at in ((.3, "thin", (0, 0, 0)), (.6, "top", TK)):
        st = arch(T=T)
        explode(S, st, e, at, T)
        for o in st.values():
            B.visible(o, on0, S)
        s = Sim(S, case, fr, T=T, at=at, pulled=yank(), vis=on1)
        for b in [block(sd, at=at) for sd in (-1, 1)]:
            show(b, on0, S)
        gold(S, s.st, lambda j, t: .9 * sm(t, shut + .05, shut + .16) * (1 - sm(t, p + .12, p + .28)))
        g = grip_on(s, 6, T)
        for o in plunger(S, lambda t, g=g: (g(t)[0] + Vector((0, -1.0, .8)) * (1 - B.out(t, -.1, p - .10, 3)), g(t)[1]), rope_to(g, (1.0, -4, 9))):
            B.visible(o, lambda t: t > .02, S)
    bloom(S, .5, .3)
    cam(S, ease_cam(((2.6, -13.6, 7.6), (.1, 2.0, 2.2)), ((2.0, -13.0, 7.0), (.1, 2.0, 2.3)), S), 35)


@B.shot("s26", "cycles", 28)
def s26(S):
    lab(S, 1.15, at=(0, 2, 0))
    fell = S.cue("fell")
    fr = path((0, THIN0), (S.cue("thinner") - .1, .68), (fell, 1.32), (S.dur, 1.95))
    a = Sim(S, "thin", fr, T=.3, pulled=yank())
    g = grip_on(a, 6, .3)
    plunger(S, g, rope_to(g, (1.0, -4, 9)))
    k = Sim(S, "top", path((0, THIN0), (.55, TOUCH + .05), (S.dur, 2.2)), at=TK, pulled=yank())
    g2 = grip_on(k, 6)
    plunger(S, g2, rope_to(g2, (1.0, -4, 9)))
    gold(S, k.st, lambda j, t: .95 * sm(t, .62, .74))
    for n, (ts, pos, v) in enumerate([q for q in landings("thin", 2.5, hi=2.2) if q[1][2] < 1.0][:9]):
        at = next((f / 30 for f in range(S.n + 1) if fr(f / 30) >= ts), None)
        if at is not None:
            puff(S, (pos[0], pos[1], max(.02, pos[2] - .3)), at - .01, 7, .42, 1.2, 1.0, .25, .6, 40 + n)
    bloom(S, .5, .3)
    cam(S, ease_cam(((2.0, -13.0, 7.0), (.1, 2.0, 2.3)), ((1.6, -11.8, 5.6), (.05, 1.6, 2.2)), S), 35, jolts=[(fell, .07)])


# ---------------------------------------------------------------- 13 the answer
@B.shot("s27", "cycles", 24)
def s27(S):
    meadow(S, dusk=True, power=1.7)
    for q in range(-3, 4):
        st = arch(at=(5.2 * q, 0, 0))
        random.seed(q)
        for i, o in st.items():
            o["tint"] = random.random()
            x = 5.2 * q + centre(i, .6).x                              # a pulse runs along the row from "stand"
            for nm in ("gL", "gR"):
                prop(o, nm, lambda t, x=x: .55 + 1.5 * math.exp(-((x + 5 - 9.5 * (t - S.cue("stand") + .1)) / 1.1) ** 2), S)
    for q in range(-4, 4):
        block(1, at=(5.2 * q, 0, 0))
    bloom(S, .5, .35)
    k = lambda t: sm(t, -.35, S.dur + .25)

    def f(t):
        a = k(t)
        return lerp((.2, -3.4, .75), (-6.4, -12.2, 2.9), a), lerp((0, 2.2, 3.3), (1.3, 0, 2.5), sm(t, -.2, S.dur * .75)), lerp(24, 34, a)
    cam(S, f)


@B.shot("s28", "cycles", 28)
def s28(S):
    meadow(S, dusk=True, power=1.7)
    q, back = S.cue("squeezes"), S.cue("stones") + .05
    wave = lambda j, t: sm(t, q - .10 + .045 * abs(j - 6.5), q + .12 + .045 * abs(j - 6.5))
    amp = lambda j, t: ((-1) ** j) * (.62 * wave(j, t) * (1 - .75 * sm(t, q + .35, back)) + settle(t, q + .12 + .045 * abs(j - 6.5), 3.5, 19, .20))
    J = lambda j, t: 0 if j in (0, 13) else amp(j, t)
    for i in range(N):
        o = jelly(S, i, lambda t, i=i: -J(i, t), lambda t, i=i: J(i + 1, t), n=10)
        B.visible(o, lambda t: t < back, S)
        gold(S, {i: o}, lambda j, t: .8 * wave(j, t))
    st = arch()
    for o in st.values():
        B.visible(o, lambda t: t >= back, S)
    gold(S, st, lambda j, t: .9 + .8 * math.exp(-max(0, t - back) * 6))
    blocks()
    bloom(S, .5, .35)
    cam(S, lambda t: (orbit(MID, lerp(10.6, 12.4, sm(t, 0, S.dur)), lerp(34, 9, sm(t, -.2, S.dur + .2)), lerp(6, 2, sm(t, 0, S.dur))), (0, 0, 2.6)), 35)


@B.shot("s29", "cycles", 28)
def s29(S):
    meadow(S, dusk=True, power=1.7)
    st = arch()
    blocks()
    b = S.cue("blocks")
    gold(S, st, lambda j, t: .9 + (1.1 * sm(t, b - .12, b + .05) * (1 - .55 * sm(t, b + .3, b + 1.0)) if j in (0, 13) else 0))
    hoops(S, lambda j, t: sm(t, b - .12, b + .05) * (1 - .3 * sm(t, b + .3, b + 1.0)), joints=(0, 13), w=.05, glow=2.1)
    for sd in (-1, 1):
        l = B.point("Foot", (sd * 2.75, -1.35, 1.75), 0, .25, (1, .50, .10))
        l.visible_glossy = False
        B.track(l.data, "energy", lambda t: 170 * sm(t, b - .12, b + .05) * (1 - .4 * sm(t, b + .3, b + 1.0)), S)
    bloom(S, .5, .35)
    cam(S, ease_cam(((1.5, -11.6, 1.6), (0, 0, 2.5), 35), HOOK0, S, -.2, S.cue("in") + .1))


if __name__ == "__main__":
    B.main(os.path.dirname(os.path.abspath(__file__)))
