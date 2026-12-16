"""Why a lake freezes from the top: one builder per shot. 1 unit = one fish length. Z up, water surface z = 0.

Colour code: amber = warm water, deep blue = 39 F (heaviest), pale blue = colder and lighter, white = ice.
Sets: under the ice (u_), the lake block (block.py), the snowy bank (bank), the molecules.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *   # noqa: F401,F403
from lake import new_mat

B.BOUNCES = (8, 2, 3, 8, 0)
SM = B.smooth
BLUE, PALE, AMB = (.005, .07, .62), (.16, .64, 1.0), (1.0, .24, .015)


def dolly(S, a, b, lens=50, t0=None, t1=None, ease=SM, drift=.12, **k):
    """Camera from a to b ((loc, target) each), eased over t0..t1, with a little drift so it never stops dead."""
    t0, t1 = 0 if t0 is None else t0, S.dur if t1 is None else t1

    def fn(t):
        q = ease(t, t0, t1) * (1 - drift) + drift * t / S.dur
        return B.lerp(a[0], b[0], q), B.lerp(a[1], b[1], q)
    return B.camera(fn, S, lens, **k)


# ================= under the ice =================
def u_world(S, z0=-3.4, light=1.0, weeds=14, d=.12, seed=0, **f):
    """Bed, stones, weeds and moving caustics below the ice."""
    fog = Fog(d, z0, .2, **f)
    fog.world(1.0)
    bed(S, z0, res=110)
    stones(70, ((-6, 6), (-1, 12)), z0, rmax=.75)
    for i in range(weeds):
        r = random.Random(i + seed)
        x, y = r.uniform(-3.6, 3.6), r.uniform(1.8, 7)
        weed(S, x, y, ground_fn(x, y, z0), r.uniform(.9, 2.1), seed=i)
    caustic_lid(S, -.03)
    B.sun("Sun", (.25, .25, -1), 6.5 * light, .6, (1, .95, .84))
    motes(S, 60)
    return fog


def slab(y0=-4.0, th=.7, rough=.06, name="Ice", **k):
    """The ice sheet, from y0 back to the far distance. Its light does not flood the bed (that kills the caustics)."""
    m = ice_mat(name, rough=rough, **{**dict(cracks=.6, cloud=.4, scale=1.0), **k})
    m["nofog"] = True
    o = B.prim("cube", name, m, (0, y0 + 200, th / 2), size=1)
    o.scale = (400, 400, th)
    o.visible_diffuse = False
    return o


@B.shot("s01", "cycles", 16)
def s01(S):
    """Split view: wind and snow above, a live fish below, one slab of ice between."""
    fog = u_world(S, d=.07, light=1.25, deep=(.008, .13, .20), mid=(.02, .24, .34), top=(.10, .52, .66))
    w = bpy.context.scene.world.node_tree
    n = NT(w)                                                      # sky above the horizon, water below it
    bg = w.nodes["Background"]
    wat = bg.inputs["Color"].links[0].from_socket
    z = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeTexCoord").outputs["Generated"]}).outputs["Z"]
    sky = n.ramp(n.remap(z, 0, .6), [(0, (.80, .66, .56)), (.35, (.42, .60, .80)), (1, (.12, .30, .62))])
    n.link(n.mixc(n.math("GREATER_THAN", z, 0.0), wat, sky), bg.inputs["Color"])
    slab(-1.6, .62, glow=.30, cloud=.7, cracks=.9)
    hm, hn = new_mat("IceHeart")                                   # the cut face itself, just in front of the glass: refraction there showed a seam and brown smudges
    hm["nofog"] = True
    hz = hn("ShaderNodeSeparateXYZ", {0: hn("ShaderNodeNewGeometry").outputs["Position"]}).outputs["Z"]
    hv = hn("ShaderNodeNewGeometry").outputs["Position"]
    hnz = hn("ShaderNodeTexNoise", {"Vector": hv, "Scale": 1.6, "Detail": 6, "Roughness": .6})
    hw = hn("ShaderNodeVectorMath", {0: hv, 1: hn("ShaderNodeVectorMath", {0: hnz.outputs["Color"], "Scale": .5}, op="SCALE").outputs[0]}, op="ADD").outputs[0]
    hc = hn.remap(hn("ShaderNodeTexVoronoi", {"Vector": hw, "Scale": 1.5}, feature="DISTANCE_TO_EDGE").outputs["Distance"], 0, .022, .75, 0, True)
    hk = hn.math("MAXIMUM", hc, hn.math("MULTIPLY", hn.remap(hnz.outputs["Fac"], .45, .75, 0, 1, True), .45))
    hcol = hn.mixc(hk, hn.ramp(hn.remap(hz, 0, .62), [(0, (.10, .46, .66)), (1, (.46, .78, .93))]), (.86, .96, 1))
    hn("ShaderNodeOutputMaterial", {"Surface": hn("ShaderNodeEmission", {"Color": hcol, "Strength": .8}).outputs[0]})
    hp = B.prim("plane", "IceHeart", hm, (0, -1.615, .31), size=1)
    hp.scale, hp.rotation_euler = (40, .64, 1), (pi / 2, 0, 0)
    hp.visible_shadow = hp.visible_diffuse = False
    fish(S, "F1", lambda t: ((-.10 + .16 * t, -2.2, -.92 + .04 * sin(2 * t)), .10, .03), beat=lambda t: 2.0, size=1.25)
    fish(S, "F2", lambda t: ((1.6 - .3 * t, 2.6, -2.1), pi - .2, 0), size=.8, phase=2)
    fog.all(skip=("Ice",))
    back = B.prim("plane", "FarWater", fog.add(B.mat("Far", (0, .05, .08), 1)), (0, 26, -15), size=1)
    back.scale, back.rotation_euler = (80, 30, 1), (pi / 2, 0, 0)
    sm = snow_mat()
    q = B.bsdf(sm).inputs
    q["Emission Color"].default_value, q["Emission Strength"].default_value = (.72, .84, 1, 1), .30
    vs = [(x * .2, -1.6 + y * .2, .62 + max(.02, .12 + .5 * snow_fn(x * .2, y * .2 + 3) + .05 * y * .2 * (y > 12))) for y in range(0, 90) for x in range(-45, 46)]
    fs = [(j * 91 + i, j * 91 + i + 1, (j + 1) * 91 + i + 1, (j + 1) * 91 + i) for j in range(89) for i in range(90)]
    B.mesh("SnowTop", vs, fs, sm)
    lip = [(x * .1, -1.63 - .07 * sin(pi * a / 8), .62 + (max(.02, .12 + .5 * snow_fn(x * .1, 3))) * (1 - a / 8) - .10 * (a / 8) * (1 + .4 * sin(x * .9))) for x in range(-90, 91) for a in range(9)]
    B.mesh("SnowEdge", lip, [(i * 9 + a, i * 9 + a + 1, (i + 1) * 9 + a + 1, (i + 1) * 9 + a) for i in range(180) for a in range(8)], sm)
    sh = B.prim("plane", "Shade", sm, (0, -9.3, .02), size=1)           # the bed in front of the cut edge is under the lake too
    sh.scale = (40, 16, 1)
    sh.visible_camera = sh.visible_diffuse = sh.visible_glossy = sh.visible_transmission = False
    for i in range(15):
        r = random.Random(i + 11)
        x, y = r.uniform(-5.5, 5.5), r.uniform(4.5, 13)
        pine(x, y, .9, r.uniform(2.0, 3.8), i)
    B.area("SkyKey", (-5, -5, 6), (0, 1, 1), 700, 3, (1, .85, .68)).visible_glossy = False
    B.area("FishKey", (-3, -6.5, .2), (0, -2, -1.0), 260, 1.5, (1, .80, .52)).visible_glossy = False
    snowfall(S, 170, ((-5, 5), (-2.5, 6), (.8, 6)), wind=(-3.4, 0, -1.5), r=(.014, .034))
    dolly(S, ((.1, -8.2, .30), (0, 0, -.55)), ((.05, -6.6, -.25), (0, 0, -.85)), 42)


def hero(S, spring=False):
    """The view that opens and closes the film: looking up at the ice past one perch."""
    fog = u_world(S, light=1.0)
    if not spring:
        slab(glow=.10)
        shafts(S, 9, 1, (0, 3.5, 0), 8, 4.5, strength=.30)
    B.area("FishKey", (-3, -4, -.4), (0, 0, -1.6), 150, 1.5, (1, .84, .58)).visible_glossy = False
    return fog


@B.shot("s02", "cycles", 16)
def s02(S):
    fog = hero(S)
    a = S.cue("alive")
    fish(S, "F1", lambda t: ((-1.25 + 1.25 * B.out(t, 0, a + .3), 0, -1.45 + .05 * sin(1.7 * t)), .10 - .55 * SM(t, a - .5, a + .3), .05), beat=lambda t: 1.9 - .7 * SM(t, .8, a))
    fish(S, "F2", lambda t: ((1.5 - .25 * t, 2.8, -1.9), pi + .2, 0), phase=2, size=.85)
    fog.all(skip=("Ice",))
    dolly(S, ((-.5, -4.6, -1.95), (-.15, 0, -1.05)), ((.35, -3.6, -2.15), (0, 0, -1.15)), 32)


@B.shot("s03", "cycles", 16)
def s03(S):
    """Frost races down from the ceiling and stops an inch from the fish's nose."""
    fog = Fog(.16, -4.5, .6)
    fog.world(1.0, False)
    motes(S, 50, ((-2, 2), (-.5, 4), (-3, 0)))
    f = S.cue("freeze")
    front = lambda t: .15 + 3.0 * SM(t, .10, f + .12) ** .9
    ob, _ = crystals(S, front, [(x, 1.55, .0 + .12 * abs(i % 3 - 1)) for i, x in enumerate((-1.1, -.55, 0, .5, 1.05))], 60, 64, .05, .024, 4, name="Frost")
    o2, _ = crystals(S, lambda t: .8 * front(t), [(x, 1.55, .25 * (i % 2)) for i, x in enumerate((-1.4, -.8, -.2, .3, .8, 1.4))], 70, 64, .05, .015, 9, mat_=crystal_mat("CrystalB", .08), name="FrostB")
    o2.rotation_euler, o2.location = (pi / 2, 0, 0), (0, .9, .1)
    ob.rotation_euler = (pi / 2, 0, 0)
    ob.location = (.12, .06, .05)
    slab(-3, .5, glow=.12)
    bpy.data.objects["Ice"].location.z = 1.75
    fish(S, "F1", lambda t: ((.10 - .14 * SM(t, f - .15, f + .2), 0, -1.16 + .02 * sin(2 * t)), -.12, .12 * SM(t, f - .5, f)), beat=lambda t: 1.6 - .9 * SM(t, f - .1, f + .2), size=1.15)
    fog.all(skip=("Ice", "Crystal"))
    B.three_point((0, 0, -.6), 3.4, .6)
    for l in ("Key", "Fill", "Rim"):
        bpy.data.objects[l].visible_glossy = bpy.data.objects[l].visible_transmission = False
    dolly(S, ((.1, -5.0, -.10), (0, 0, -.50)), ((.05, -4.3, -.70), (0, 0, -.88)), 45, 0, f + .1)


# ================= the block =================
WIN = lambda t: (HEAVY, B.lerp(HEAVY, LIGHT, .25), LIGHT)
COLD = lambda t: (HEAVY, HEAVY, B.lerp(HEAVY, LIGHT, .08))
FALL = lambda t: ((.010, .13, .20), (.025, .22, .28), (.10, .36, .36))


def lake_fish(S, x=-.2, z=-2.9, v=.22, size=.75, name="F1", y=.35, left=False, beat=1.5, phase=0):
    return fish(S, name, lambda t: ((x + (-v if left else v) * t, y, z + .03 * sin(1.5 * t + phase)), pi - .1 if left else .1, 0), beat=lambda t: beat, size=size, phase=phase)


@B.shot("s04", "cycles", 16)
def s04(S):
    """One clean cut; the front half of the lake slides away."""
    stage(S)
    b = Block(S, WIN, lambda t: .35)
    lake_fish(S)
    lake_fish(S, .8, -2.2, .2, .62, "F2", .8, True, phase=1)
    b.soak(skip=("IceLid",))
    k = Block(S, WIN, lambda t: .35, name="Fr", pines=False, stones_=False, weeds=False, closed=True)
    k.root.rotation_euler.z = pi
    c = S.cue("slice")
    go = lambda t: max(0, t - c - .28)
    B.track(k.root, "location", lambda t: (9.5 * go(t) ** 1.8, -.03 - 1.0 * SM(t, c + .2, c + .7), -2.2 * go(t) ** 2), S)
    B.track(k.root, "rotation_euler", lambda t: (0, .28 * SM(t, c + .3, c + 1.1), pi - .25 * SM(t, c + .3, c + 1.1)), S)
    g = B.emission("Blade", (.75, .95, 1), 7)
    p = B.prim("cube", "Blade", g, (0, 0, 0), size=1)
    p.scale = (.07, .03, 9)
    p.visible_shadow = False
    B.track(p, "location", lambda t: (-3.2 + 6.6 * SM(t, c - .02, c + .26), -.02, -1.5), S)
    B.visible(p, lambda t: c - .03 < t < c + .25, S)
    dolly(S, ((-4.6, -17.2, 6.6), (0, -.6, -1.5)), ((-2.6, -15.0, 3.6), (0, .4, -1.45)), 50)


@B.shot("s05", "cycles", 16)
def s05(S):
    """Down the cut face: ice, water, fish."""
    stage(S)
    b = Block(S, WIN, lambda t: .42)
    f, w = S.cue("fish"), S.cue("water")
    fish(S, "F1", lambda t: ((-.45 + .30 * (t - f + .6), .30, -2.75), .1, 0), beat=lambda t: 1.8, size=.85)
    lake_fish(S, .9, -2.05, .2, .55, "F2", 1.0, True)
    b.soak(skip=("IceLid",))
    B.camera(lambda t: ((-.5 + .3 * t / S.dur, -6.6 - .5 * SM(t, w, f), B.lerp(.55, -2.0, SM(t, w - .25, f + .35)) - .04 * t),
                        (0, .2, B.lerp(-.25, -2.45, SM(t, w - .25, f + .35)) - .04 * t)), S, 50)


def wind(S, z0, z1, x=(-3.2, 3.2), n_=7, strength=1.1, seed=3, y=(-.6, .5), gate=None):
    """Cold air: white streaks running left over the water, with a few flakes."""
    e = B.empty("Wind")
    for o in wisps(S, n_, (z0, z1), y, x[0], x[1], seed, 1.5, .016, (.75, .93, 1), strength * .75, gate, .14):
        o.parent = e
    e.rotation_euler = (0, -pi / 2, 0)                # up becomes left
    return e


def fall_block(S, cols=FALL):
    stage(S, back=(.06, .22, .30))
    b = Block(S, cols, season="fall")
    top_water(S)
    return b


@B.shot("s06", "cycles", 16)
def s06(S):
    """Fall: warm drops along the top, cold wind sweeps in."""
    b = fall_block(S)
    c = S.cue("cold")
    m = jelly("Amb", AMB)
    for i, x in enumerate((-1.32, -.82, -.34, .16, .68, 1.22)):
        drop(S, f"D{i}", m, lambda t, x=x, i=i: (x + .03 * sin(2 * t + i), .25, -.30 + .03 * sin(2.6 * t + i * 1.7)), .19)
    wind(S, .25, 1.15, gate=lambda i, t: SM(t, c - .35, c + .1))
    snowfall(S, 60, ((-3.2, 3.2), (-.8, 2), (.1, 2.6)), wind=(-3.2, 0, -.5), r=(.010, .02))
    b.soak()
    dolly(S, ((-.9, -7.4, 1.35), (0, .4, -.15)), ((-.2, -5.7, .75), (0, .3, -.28)), 50)


@B.shot("s07", "cycles", 16)
def s07(S):
    """One drop goes from amber to deep blue and tips under."""
    b = fall_block(S)
    c = S.cue("chills")
    m = jelly("Amb", AMB)
    k = lambda t: SM(t, c, c + .55)
    me = jelly("Me", lambda t: B.lerp(AMB, BLUE, k(t)), S=S)
    for i, x in enumerate((-1.1, -.55, .55, 1.1)):
        drop(S, f"D{i}", m, lambda t, x=x, i=i: (x - .28 * (1 if x > 0 else -1) * SM(t, 1.0, 1.6), .25, -.30 + .03 * sin(2.6 * t + i * 1.7)), .19)
    drop(S, "Me", me, lambda t: (.02 * sin(3 * t), .28, -.30 - 1.0 * max(0, t - c - .45) ** 1.7), .21, squash=lambda t: -.10 * SM(t, c + .5, c + .9))
    wind(S, .12, .7, (-2.4, 2.4), 6, gate=lambda i, t: 1 - .6 * SM(t, .8, 1.4))
    b.soak()
    B.camera(lambda t: ((.15, -3.5 + .3 * t, .10 - .45 * SM(t, c + .5, S.dur + .3)), (0, .2, -.22 - .50 * SM(t, c + .5, S.dur + .3))), S, 50)


def sink_x(i):
    return (-.45, .05, .42, -.18, .28, -.36, .16, .5, -.05, -.3, .36)[i % 11]


@B.shot("s08", "cycles", 16)
def s08(S):
    """Whole lake: blue drops sink through the middle, amber ones rise at the sides."""
    h = S.cue("heavier", default=.8)
    cols = lambda t: (B.lerp(FALL(0)[0], HEAVY, SM(t, h, S.dur)), FALL(0)[1], FALL(0)[2])
    b = fall_block(S, cols)
    bl, am = jelly("Blu", BLUE), jelly("Amb", AMB)
    for i in range(11):
        t0 = -1.3 + i * .28
        drop(S, f"B{i}", bl, lambda t, i=i, t0=t0: (sink_x(i) + .10 * sin(2.2 * t + i), .24 + .02 * i, max(-3.12 + .16 * (i % 3), -.3 - 1.05 * max(0, t - t0) ** 1.25)), lambda t, t0=t0: .165 * SM(t, t0 - .35, t0), squash=lambda t: -.08)
    for i in range(10):
        s, t0 = (-1 if i % 2 else 1), -1.6 + i * .32
        drop(S, f"A{i}", am, lambda t, i=i, s=s, t0=t0: (s * (1.08 + .26 * sin(1.3 * t + i * 2.4)) - s * .12 * max(0, -.6 - (-2.2 + .9 * max(0, t - t0))) , .24, min(-.28, -2.2 + .9 * max(0, t - t0))), lambda t, t0=t0: .165 * SM(t, t0 - .35, t0))
    b.soak()
    dolly(S, ((.5, -9.5, -.2), (0, .3, -1.1)), ((.9, -13.4, 1.3), (0, .3, -1.45)), 50, ease=B.out)


@B.shot("s10", "cycles", 16)
def s10(S):
    """The sinking slows and stops. At the surface one blue drop starts down, is chilled paler, and bobs back up."""
    w, o_ = S.cue("water"), S.cue("odd")
    cols = lambda t: (HEAVY, B.lerp(FALL(0)[1], HEAVY, .75), B.lerp(FALL(0)[2], HEAVY, .45))
    b = fall_block(S, cols)
    bl = jelly("Blu", BLUE)
    stop = lambda t: t - .5 * max(0, t) ** 2 if t < 1 else .5
    for i in range(11):
        z0 = -1.35 - 1.6 * ((i * .618) % 1)
        hx = random.Random(i + 70).uniform(-1.15, 1.15)
        drop(S, f"B{i}", bl, lambda t, i=i, z0=z0, hx=hx: (hx * (1 - .30 * max(0, -z0 - 1.5)), .25 + .03 * i, max(-3.05, z0 - .7 * stop(t) + .02 * sin(1.8 * t + i))), .165)
    me = jelly("Me", lambda t: B.lerp(BLUE, PALE, SM(t, w - .30, w + .35)), .25, S)
    z = lambda t: -.32 - .62 * SM(t, .1, w + .10) + .66 * SM(t, w + .25, o_ + .30) + .05 * math.exp(-3 * max(0, t - o_ - .2)) * sin(9 * max(0, t - o_ - .2))
    drop(S, "Me", me, lambda t: (.04 + .05 * sin(1.8 * t), .33, z(t)), .24, squash=lambda t: -.10 * SM(t, w + .2, w + .5) * (1 - SM(t, o_, o_ + .3)))
    wind(S, .10, .65, (-2.4, 2.4), 6, gate=lambda i, t: SM(t, .2, .7))
    b.soak()
    B.camera(lambda t: ((.3 - .1 * t, -8.2 + .95 * SM(t, .2, o_), -.35 + .05 * t), (0, .2, -1.15 + .25 * SM(t, .2, o_))), S, 50)


# ================= the bank: seesaw and glasses =================
def bank(S, target=(0, 0, 0), z=-1.7, r=6, key=1.0):
    """Snow, blurred pines and an evening sky."""
    B.world((.50, .36, .34), .75, (.04, .12, .30))
    vs = [(x * .25, y * .25, z + (max(0, y * .25 - 2.5) * .10) + .25 * snow_fn(x * .25, y * .25) * SM(math.hypot(x, y) * .25, 1.6, 3.2)) for y in range(-48, 70) for x in range(-40, 41)]
    fs = [(j * 81 + i, j * 81 + i + 1, (j + 1) * 81 + i + 1, (j + 1) * 81 + i) for j in range(117) for i in range(80)]
    B.mesh("SnowG", vs, fs, snow_mat())
    for i in range(13):
        q = random.Random(i + 31)
        x, y = (i - 6) * 1.25 + q.uniform(-.4, .4), q.uniform(7, 12)
        pine(x, y, z + .4, q.uniform(2.6, 4.6), i)
    for l in B.three_point(target, r, .42 * key):
        l.visible_glossy = False


def saw_cups(S, tilt):
    bank(S)
    return seesaw(S, tilt, arm=1.02)


UP = Vector((0, 0, .56))


@B.shot("s11", "cycles", 16)
def s11(S):
    """An equal-sized amber drop waits; the 39-degree drop lands opposite it."""
    h = S.cue("thirtynine")
    k = lambda t: max(0, t - h)
    tl = lambda t: -.26 + (.26 + .20) * SM(t, h, h + .45) + .05 * math.exp(-3 * k(t)) * sin(13 * k(t)) * (t > h)
    cup = saw_cups(S, tl)
    drop(S, "W", jelly("JW", AMB), lambda t: cup(-1, t) + UP, .46)
    drop(S, "H", jelly("JH", BLUE), lambda t: cup(1, t) + UP + Vector((0, 0, 4.6 * max(0, h - t) ** 1.6)), .46, squash=lambda t: .16 * math.exp(-5 * k(t)) * cos(16 * k(t)) * (t >= h) - .08 * (t < h))
    dolly(S, ((.5, -9.6, 1.5), (0, 0, .75)), ((.15, -8.9, .9), (0, 0, .45)), 50)


@B.shot("s12", "cycles", 16)
def s12(S):
    """Low, under the heavy end, as it settles to the snow."""
    h = S.cue("heavy")
    tl = lambda t: .16 + .24 * SM(t, h - .25, h + .35)
    cup = saw_cups(S, tl)
    drop(S, "W", jelly("JW", AMB), lambda t: cup(-1, t) + UP, .46)
    drop(S, "H", jelly("JH", BLUE), lambda t: cup(1, t) + UP, .46, squash=lambda t: .10 * SM(t, h - .1, h + .3))
    dolly(S, ((3.2, -5.5, -.75), (.12, 0, .30)), ((2.8, -5.1, -.95), (.12, 0, .12)), 40)


@B.shot("s13", "cycles", 16)
def s13(S):
    """Two equal 39-degree drops balance; one gets colder, and its end lifts a little."""
    c, l = S.cue("colder"), S.cue("lighter")
    tl = lambda t: .17 * SM(t, l - .55, l + .45)
    cup = saw_cups(S, tl)
    drop(S, "H", jelly("JH", BLUE), lambda t: cup(1, t) + UP, .46)
    drop(S, "P", jelly("JP", lambda t: B.lerp(BLUE, PALE, SM(t, c - .1, c + .6)), .35, S), lambda t: cup(-1, t) + UP, .46)
    e = wind(S, .55, 1.5, (-1.2, 3.2), 6, 1.2, gate=lambda i, t: SM(t, c - .35, c) * (1 - SM(t, l - .5, l)), y=(-.8, -.2))
    dolly(S, ((-.5, -8.6, .9), (0, 0, .5)), ((-.2, -8.3, .65), (0, 0, .45)), 50)


@B.shot("s14", "cycles", 16)
def s14(S):
    """At the surface the wind chills blue drops paler; they stay up there and spread into a layer. The blue stays below."""
    c, st, tp = S.cue("coldest"), S.cue("stays"), S.cue("top")
    top = lambda t: B.lerp(B.lerp(HEAVY, LIGHT, .10), LIGHT, SM(t, c, tp + .1))
    b = fall_block(S, lambda t: (HEAVY, HEAVY, top(t)))
    bl = jelly("Blu", BLUE)
    for i in range(8):
        t0 = c - .15 + .07 * ((i * 5) % 8)
        m = jelly(f"Pal{i}", lambda t, t0=t0: B.lerp(BLUE, PALE, SM(t, t0, t0 + .45)), .22, S)
        x = -1.45 + .415 * i
        drop(S, f"P{i}", m, lambda t, x=x, i=i: (x, .27, -.34 - .12 * (i % 2) * (1 - SM(t, st - .2, tp)) + .14 * SM(t, st - .2, tp) + .025 * sin(3 * t + i)), .165, squash=lambda t: .42 * SM(t, st, tp + .15))
    for i, (bx, zz) in enumerate(((-1.15, -1.75), (-.72, -2.2), (-.30, -1.80), (.12, -2.42), (.50, -1.95), (.95, -2.25), (1.28, -1.70), (-.35, -2.60), (.62, -2.65))):
        drop(S, f"B{i}", bl, lambda t, i=i, bx=bx, zz=zz: (bx, .4, zz + .02 * sin(1.5 * t + i)), .165)
    wind(S, .10, .7, (-2.4, 2.4), 7, gate=lambda i, t: SM(t, .1, .5))
    b.soak()
    dolly(S, ((.6, -6.6, .35), (0, .2, -.85)), ((-.3, -5.5, .30), (0, .2, -.78)), 50)


@B.shot("s15", "cycles", 16)
def s15(S):
    """Skimming the water as needles of ice race past and knit together."""
    B.world((.22, .42, .60), .9, (.03, .10, .26))
    nx, ny = 110, 130
    front = lambda t: .9 + 4.0 * max(0, t / S.dur) ** 1.1
    cm = crystal_mat(glow=.30)
    ob, data = crystals(S, front, [(-.9, -2.2, 0), (1.3, -1.2, .2), (-1.8, 1.0, .5), (.3, 2.6, .9), (2.4, 3.0, 1.0)], nx, ny, .06, .026, 8, .012, cm)

    def sheet(n, age):
        a = n.remap(age, .0, 1.1, 0, .85, True)
        ic = n("ShaderNodeBsdfPrincipled", {"Base Color": (.55, .80, .92, 1), "Roughness": .22, "Coat Weight": .4, "Emission Color": (.4, .75, .95, 1), "Emission Strength": .10})
        return n("ShaderNodeMixShader", {0: a, 1: n("ShaderNodeBsdfTransparent").outputs[0], 2: ic.outputs[0]}).outputs[0]
    skim(S, front, data, nx, ny, sheet, .004, 1.1)
    w = B.mat("Water", (.004, .05, .14), .06, spec=.6, bump=(3, .06))
    B.prim("plane", "Water", w, (0, 10, 0), size=60)
    for i in range(12):
        q = random.Random(i + 3)
        pine((i - 6) * 1.6, 10 + q.uniform(0, 3), -.1, q.uniform(2.2, 4), i, False)
    B.sun("Low", (.35, -.9, -.32), 3.2, 1.5, (1, .78, .55))
    B.area("Cool", (-4, -3, 4), (0, 1, 0), 260, 3, (.6, .8, 1)).visible_glossy = False
    B.camera(lambda t: ((-.3 + .25 * t, -4.3 + 1.1 * t, .78 - .12 * t), (.05, .2 + 1.2 * t, .10)), S, 38)


# ================= molecules =================
D = .80
COLS, ROWS = 4, 5


def mol_scene(S, snap, wiggle=1.0, frame=True, swell=lambda t: 1.0):
    """Jumbled molecules click into six-sided rings. snap(i, t) -> 0..1. The gold frame keeps the old size."""
    stage(S, (0, 0, 0), 6, .46, back=(.03, .17, .30), ground=None)
    P = honeycomb(COLS, ROWS, D)
    w = max(x for x, _ in P) - min(x for x, _ in P) + D * .87
    h = max(z for _, z in P) - min(z for _, z in P) + D * .75
    k = 1 / 1.22                                                   # old size: the same count in less room
    Q = packed(len(P), math.sqrt(w * h * k * k / len(P) / .87), 4, w * k)
    left = list(range(len(Q)))
    pair = [None] * len(P)
    for i in sorted(range(len(P)), key=lambda i: -math.hypot(*P[i])):
        j = min(left, key=lambda j: (Q[j][0] - P[i][0]) ** 2 + (Q[j][1] - P[i][1]) ** 2)
        left.remove(j)
        pair[i] = Q[j]
    me = molecule_mesh()
    for i, (x, z) in enumerate(P):
        o = B.link(bpy.data.objects.new(f"M{i}", me))
        o.scale = (1.12,) * 3
        o.rotation_mode = "QUATERNION"
        r = random.Random(i)
        q0 = Quaternion((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)), r.uniform(0, 6)) if True else None
        ax = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        q0 = Quaternion(ax, r.uniform(0, 6))
        q1 = ice_bonds(i)
        a, ph = pair[i], r.uniform(0, 6)

        def loc(t, a=a, x=x, z=z, ph=ph, i=i):
            s = snap(i, t)
            j = .075 * wiggle * (1 - s)
            g_ = swell(t)
            return (B.lerp(a[0], x * g_, s) + j * sin(9 * t + ph), .25 * (1 - s) * sin(ph * 3) + j * cos(7 * t + ph), B.lerp(a[1], z * g_, s) + j * sin(8 * t + 2 * ph))

        def rot(t, q0=q0, q1=q1, ax=ax, ph=ph, i=i):
            s = min(1, snap(i, t))
            return (Quaternion(ax, .9 * sin(3.2 * t + ph) * (1 - s)) @ q0).slerp(q1, s)
        B.track(o, "location", loc, S)
        B.track(o, "rotation_quaternion", rot, S)
    if frame:
        g = B.emission("Gold", (1, .55, .06), 1.5)
        fw, fh = w * k / 2 + .08, h * k / 2 + .08
        for nm, l, sc in (("a", (0, .5, fh), (fw * 2, .03, .035)), ("b", (0, .5, -fh), (fw * 2, .03, .035)), ("c", (fw, .5, 0), (.035, .03, fh * 2)), ("d", (-fw, .5, 0), (.035, .03, fh * 2))):
            o = B.prim("cube", "Fr" + nm, g, l, size=1)
            o.scale = sc
    return w, h


def pop(t, a, d=.28):
    """0 -> 1 with a small overshoot."""
    q = B.clamp((t - a) / d)
    return 1 + 2.2 * (q - 1) ** 3 + 1.2 * (q - 1) ** 2 if q < 1 else 1


@B.shot("s16", "cycles", 16)
def s16(S):
    """Jumbled molecules fill a gold box; they lock into six-sided rings, and the same count no longer fits the box."""
    p, a = S.cue("pushes"), S.cue("apart")
    P = honeycomb(COLS, ROWS, D)
    mol_scene(S, lambda i, t: max(0, pop(t, a - .75 + .16 * math.hypot(*P[i]), .45)))
    dolly(S, ((-1.3, -15.6, 1.1), (0, 0, -.75)), ((.5, -16.0, .2), (0, 0, -.75)), 50)


# ================= glasses =================
def glasses(S, oil=True, oil_x=lambda t: 1.02, water_x=-1.02):
    stage(S, (0, 0, 1.2), 6, .50, back=(.16, .42, .58), ground=-.01, world=((.16, .34, .46), (.40, .62, .78)), floor=(.16, .40, .54))
    tumbler("Wa", water_x, glassy("Wm", (.62, .88, 1), 1.33, tint=(.80, .95, 1)), .82)
    if oil:
        for o in tumbler("Oi", 0, glassy("Om", (1, .74, .16), 1.47, tint=(1, .85, .45), glow=((1, .40, .03), .16)), .82):
            B.track(o, "location", lambda t: (oil_x(t), 0, 0), S)


def ice_cube(S, pos, size=.74):
    c = B.prim("cube", "IceC", ice_mat("IceC", cracks=.55, cloud=.9, scale=2.2, glow=.28), size=size)
    B.bevel(c, .09, 5)
    B.track(c, "location", lambda t: pos(t)[:3], S)
    B.track(c, "rotation_euler", lambda t: pos(t)[3], S)
    return c


@B.shot("s18", "cycles", 16)
def s18(S):
    """An ice cube let go under water bobs up and floats, a sliver above the surface."""
    glasses(S, False, water_x=0)
    l = S.cue("lighter")
    k = lambda t: max(0, t - l)
    z = lambda t: 1.66 - 1.05 * (1 - SM(t, l - .35, l + .20)) + .13 * math.exp(-2.6 * k(t)) * sin(9 * k(t))
    ice_cube(S, lambda t: (.04 * sin(2 * t), 0, z(t), (.14 + .10 * sin(2.3 * t), .16 * cos(1.9 * t), .5 + .2 * t)))
    dolly(S, ((-.5, -6.2, 1.9), (0, 0, 1.10)), ((.15, -5.3, 2.25), (0, 0, 1.22)), 50)


@B.shot("s19", "cycles", 16)
def s19(S):
    """A second glass, golden oil, slides in beside the first."""
    d = S.cue("dont", default=.9)
    glasses(S, True, lambda t: 1.02 + 4.5 * (1 - B.out(t, .05, d + .1)))
    ice_cube(S, lambda t: (-1.02, 0, 1.66 + .02 * sin(3 * t), (.14, .10 * sin(2 * t), .5 + .1 * t)))
    dolly(S, ((-.6, -11.2, 2.3), (0, 0, 1.45)), ((0, -10.3, 2.0), (0, 0, 1.45)), 50)


@B.shot("s20", "cycles", 16)
def s20(S):
    """The frozen oil cube drops in, sinks and clunks; the ice still floats."""
    s = S.cue("sinks")
    glasses(S)
    ice_cube(S, lambda t: (-1.02, 0, 1.66 + .025 * sin(3 * t), (.14, .10 * sin(2 * t), .7 + .1 * t)))
    m = B.mat("OilC", (1.0, .90, .58), .4, sss=.6, sss_scale=.2, fast_sss=True, emit=(1, .85, .5), emit_strength=.30)
    c = B.prim("cube", "OilC", m, size=.70)
    B.bevel(c, .09, 5)
    e = s - .12                                                     # enters the oil
    hit = s + .42

    def pos(t):
        z = 1.9 + 5.2 * max(0, e - t) ** 1.5 if t < e else B.lerp(1.9, .60, B.clamp((t - e) / (hit - e)) ** 1.25)
        return (1.02, 0, z + (.05 * math.exp(-9 * (t - hit)) * abs(sin(16 * (t - hit))) if t > hit else 0))
    B.track(c, "location", pos, S)
    B.track(c, "rotation_euler", lambda t: (.5 * (1 - SM(t, e, hit)), .4 * (1 - SM(t, e, hit)), .6 + .3 * SM(t, 0, hit)), S)
    dolly(S, ((.7, -10.6, 2.0), (0, 0, 1.45)), ((.3, -9.9, 1.6), (0, 0, 1.40)), 50)


# ================= the lid =================
NIGHT = dict(back=(.018, .07, .17), world=((.008, .02, .05), (.02, .05, .14)), floor=(.012, .04, .09))


@B.shot("s21", "cycles", 16)
def s21(S):
    """Night. Heat streams off open water; the ice slides over it like a lid and the stream thins."""
    l = S.cue("lid")
    stage(S, p=.17, **NIGHT)
    sl = lambda t: B.out(t, l - .65, l + .02, 2)
    b = Block(S, WIN, lambda t: .30, icex=lambda t: (0, 7.5 * (1 - sl(t)) - .012, .25 * (1 - sl(t))))
    B.visible(b.ice, lambda t: sl(t) > .01, S)
    top_water(S)
    lake_fish(S)
    wisps(S, 18, (-1.7, 1.7), (.05, .7), .0, 1.9, 2, .9, .065, strength=2.2, gate=lambda i, t: 1 - (1 if i % 4 else .55) * SM(t, l - .45, l + .15))
    b.soak(skip=("IceLid",))
    dolly(S, ((-1.2, -14.0, 3.2), (0, .5, -.35)), ((-.5, -12.2, 2.3), (0, .5, -.45)), 50)


@B.shot("s22", "cycles", 16)
def s22(S):
    """Close on the edge: thick heat below, a few thin threads get through."""
    stage(S, p=.20, **NIGHT)
    b = Block(S, WIN, lambda t: .42, stones_=False)
    for k in range(4):                                              # pairs that part to either side under the ice
        wisps(S, 2, (-1.0 + .66 * k, -.96 + .66 * k), (-.10, -.05), -2.1, -.47, 50 + k, .8, .045, strength=2.0, spread=.04, bend=.30)
    wisps(S, 5, (-1.0, 1.0), (.10, .30), .10, 1.1, 9, .6, .016, strength=.9, spread=.05)   # the little that gets out starts above the ice
    b.soak(skip=("IceLid",))
    dolly(S, ((.9, -4.9, .25), (.05, .2, -.45)), ((.1, -4.5, -.05), (0, .2, -.50)), 50)


@B.shot("s23", "cycles", 16)
def s23(S):
    """Down to the deep blue: the heavier water lies at the bottom, and glows as it is named."""
    stage(S)
    b = Block(S, WIN, lambda t: .42)
    h = S.cue("heavier")
    g = lambda t: SM(t, h - .1, h + .2) * (1 - .6 * SM(t, h + .6, h + 1.2))
    bl = jelly("Blu", lambda t: B.lerp(BLUE, (.005, .16, 1.0), g(t)), .5, S)
    for i, (bx, bz) in enumerate(((-1.02, -2.72), (-.66, -2.92), (-.34, -2.66), (-.02, -2.98), (.30, -2.74), (.62, -2.97), (.95, -2.70), (-.30, -3.10), (.36, -3.12))):
        drop(S, f"B{i}", bl, lambda t, i=i, bx=bx, bz=bz: (bx, .25, bz + .015 * sin(1.4 * t + i)), lambda t: .15 * (1 + .16 * g(t)))
    lake_fish(S, .75, -2.25, .10, .62, "F1", .5, True, 1.0)
    b.soak(skip=("IceLid",))
    q = lambda t: SM(t, 0, 1.0) * .9 + .1 * t / S.dur
    B.camera(lambda t: ((-.3 + .3 * q(t), -7.4 + 1.7 * q(t), B.lerp(-.6, -2.0, q(t))), (0, .2, B.lerp(-1.75, -2.48, q(t)))), S, 50)


@B.shot("s24", "cycles", 16)
def s24(S):
    """Still and quiet: three perch rest just above the bed."""
    fog = Fog(.16, -4.2, 1.2, deep=(.004, .035, .16), mid=(.006, .08, .32), top=(.04, .28, .62))
    fog.world(1.0, False)
    z0 = -3.4
    bed(S, z0, res=110)
    stones(80, ((-5, 5), (-1, 9)), z0, rmax=.7)
    for i in range(15):
        r = random.Random(i + 40)
        x, y = r.uniform(-3, 3), r.uniform(1.2, 5)
        weed(S, x, y, ground_fn(x, y, z0), r.uniform(.8, 1.9), seed=i, sway=.08)
    caustic_lid(S, -.03)
    B.sun("Sun", (.25, .25, -1), 2.6, .6, (.75, .92, 1))
    motes(S, 60, ((-2, 2), (-1, 4), (-3.2, -.5)))
    for i, (x, y, z, hd, sz) in enumerate(((.02, 0, -2.52, .12, 1.0), (.55, 1.2, -1.62, .25, .9), (-.85, 1.6, -2.02, -.1, .85))):
        fish(S, f"F{i}", lambda t, x=x, y=y, z=z, hd=hd, i=i: ((x + .02 * t, y, z + .025 * sin(1.3 * t + i * 2)), hd, .02 * sin(t + i)), beat=lambda t: .55, amp=.45, size=sz, phase=i * 2)
    B.area("FishKey", (-2.5, -3.5, -.6), (0, 0, -2.5), 130, 1.4, (1, .88, .66)).visible_glossy = False
    fog.all()
    dolly(S, ((.5, -4.4, -1.9), (0, 0, -2.15)), ((.1, -3.8, -2.05), (0, 0, -2.2)), 40)


# ================= what if =================
ODD = dict(back=(.16, .035, .20), world=((.05, .012, .06), (.14, .03, .17)), floor=(.07, .02, .09), warm=(1, .62, .80), cool=(.70, .45, 1), rim=(1, .7, .95))
ODDC = lambda t: ((.16, .16, .42), (.13, .06, .30), (.20, .05, .26))


@B.shot("s25", "cycles", 16)
def s25(S):
    """Another world, violet: the coldest water sinks, and ice starts on the bottom."""
    stage(S, **ODD)
    b = Block(S, ODDC)
    top_water(S)
    k = S.cue("sank", default=1.2)
    lv = lambda t: -3.75 + 1.0 * SM(t, k, S.dur + .4)
    b.bottom_ice(lv)
    pa = jelly("Pal", PALE, .25)
    for i in range(11):
        t0 = -.3 + .15 * i
        drop(S, f"P{i}", pa, lambda t, i=i, t0=t0: (.85 * sin(i * 2.3), .2, max(-3.1 + .1 * (i % 3), -.3 - 1.5 * max(0, t - t0) ** 1.2)), .15, squash=lambda t: -.06)
    lake_fish(S, -.5, -1.7, .25, .7)
    snowfall(S, 110, ((-4, 4), (-2, 6), (-5, 5)), wind=(.3, 0, 1.1), r=(.012, .026))
    b.soak(skip=("IceLid", "IceUp"))
    dolly(S, ((2.4, -15.8, 2.6), (0, .5, -1.5)), ((1.4, -13.2, 1.4), (0, .4, -1.65)), 50)


@B.shot("s26", "cycles", 16)
def s26(S):
    """The ice floor climbs and crowds the fish against the surface."""
    stage(S, **ODD)
    b = Block(S, ODDC)
    top_water(S)
    u = S.cue("up", default=1.6)
    lv = lambda t: -2.75 + 1.75 * SM(t, .15, u + .2)
    b.bottom_ice(lv)
    for i, (x, v, y, sz, lf) in enumerate(((-.78, .10, .30, .66, False), (.80, .10, .45, .60, True), (.10, .06, .9, .44, False))):
        fish(S, f"F{i}", lambda t, x=x, v=v, y=y, i=i, lf=lf: ((x + (-v if lf else v) * t, y, max(lv(t) + (.30, .52, .78)[i], (-1.75, -1.35, -.9)[i]) + .03 * sin(5 * t + i)), pi - .1 if lf else .1, .22 * SM(t, .3, 1.0)), beat=lambda t: 3.2, size=sz, phase=i)
    b.soak(skip=("IceLid", "IceUp"))
    dolly(S, ((-.9, -8.4, -.9), (0, .2, -1.55)), ((-.2, -7.0, -.2), (0, .2, -1.15)), 50)


def pair(S, push, deep=True):
    stage(S, (0, 0, .5), 11, .36, ground=None)
    g = lambda t: push(t)
    icy = ice_mat("IceLidP", rough=.2, cracks=1.0, cloud=.9, scale=1.6, glow=.28, base=.55)
    sh = Block(S, COLD, g, icy=icy, name="Sh", facek=.72, dep=.85, bot=-2.0, weeds=False, stones_=False)
    sh.root.location.z = 3.75
    if not deep:
        return sh, None
    dp = Block(S, COLD, g, icy=icy, name="Dp", pines=False)
    lake_fish(S)
    dp.soak(skip=("IceLid",))
    return sh, dp


@B.shot("s27", "cycles", 16)
def s27(S):
    """Same cold, two lakes: a shallow one above, a deep one below."""
    pair(S, lambda t: .12 + .48 * SM(t, .1, S.dur + .5))
    dolly(S, ((-1.8, -17.6, 2.2), (0, .6, .15)), ((-1.1, -16.2, 1.8), (0, .6, .20)), 50)


@B.shot("s28", "cycles", 16)
def s28(S):
    """In the shallow one the ice reaches the mud."""
    f = S.cue("solid", default=1.2)
    pair(S, lambda t: .50 + .50 * SM(t, .05, f + .25), False)
    dolly(S, ((.8, -13.4, 4.9), (0, .4, 3.15)), ((.2, -9.7, 4.2), (0, .4, 3.10)), 50)


@B.shot("s29", "cycles", 16)
def s29(S):
    """Back to the deep lake: the same view as the first cut, with the lid bobbing on it."""
    stage(S)
    b = Block(S, WIN, lambda t: .35, icex=lambda t: (0, -.012, .05 * sin(3.2 * t)))
    lake_fish(S, -.6)
    lake_fish(S, .9, -2.2, .2, .62, "F2", .8, True, phase=1)
    snowfall(S, 70, ((-4, 4), (-1, 5), (.2, 5)), wind=(-.5, 0, -.8), r=(.012, .024))
    b.soak(skip=("IceLid",))
    dolly(S, ((-2.6, -15.0, 3.6), (0, .4, -1.45)), ((-1.0, -11.6, 1.6), (0, .4, -1.05)), 50)


@B.shot("s30", "cycles", 16)
def s30(S):
    """The opening view in spring: the ceiling breaks up, sun pours in and the fish swims up into it."""
    fog = hero(S, True)
    h, sp = S.cue("helps"), S.cue("spring")
    m = ice_mat("IceF", cracks=.5, cloud=.35, glow=.10)
    m["nofog"] = True
    pts = []
    r = random.Random(12)
    for j in range(7):
        for i in range(7):
            pts.append(((i - 3 + .5 * (j % 2)) * 1.75 + r.uniform(-.2, .2), -2.5 + j * 1.6 + r.uniform(-.2, .2)))
    for k, (x, y) in enumerate(pts):
        n_ = r.randint(6, 8)
        rad = [r.uniform(.92, 1.14) for _ in range(n_)]
        ring = [(rad[i] * cos(2 * pi * (i + r.uniform(-.2, .2)) / n_), rad[i] * sin(2 * pi * (i + r.uniform(-.2, .2)) / n_)) for i in range(n_)]
        vs = [(a, b, 0) for a, b in ring] + [(a, b, .45) for a, b in ring]
        fs = [tuple(reversed(range(n_))), tuple(range(n_, 2 * n_))] + [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)]
        o = B.mesh(f"Floe{k}", vs, fs, m, False)
        o.visible_diffuse = False
        B.bevel(o, .05, 2)
        dx, dy, sp_ = x * .22 + r.uniform(-.2, .2), (y - 1) * .10, r.uniform(-.25, .25)
        g = lambda t: SM(t, h - .1, S.dur + .6)
        B.track(o, "location", lambda t, x=x, y=y, dx=dx, dy=dy, k=k: (x + dx * g(t) * 2.4, y + dy * g(t) * 2, -.02 + .03 * sin(2 * t + k) * g(t)), S)
        B.track(o, "rotation_euler", lambda t, a=sp_: (0, 0, a * g(t) * 2), S)
        B.track(o, "scale", lambda t: (1 - .42 * g(t), 1 - .42 * g(t), 1 - .5 * g(t)), S)
    sf, n = new_mat("SpringSky")
    e = n("ShaderNodeEmission", {"Color": n.mixc(caustic_nodes(n, n("ShaderNodeNewGeometry").outputs["Position"], S, .8), (.04, .36, .52), (1, .74, .30))})
    B.track(e.inputs["Strength"], "default_value", lambda t: .55 + .75 * SM(t, h, sp + .3), S)
    n("ShaderNodeOutputMaterial", {"Surface": e.outputs[0]})
    sk = B.prim("plane", "SpringSky", sf, (0, 60, .55), size=200)
    sk.visible_shadow = sk.visible_diffuse = sk.visible_glossy = False
    shafts(S, 10, 1, (0, 3.2, 0), 8, 4.8, strength=.42, color=(1, .86, .52))
    sn = bpy.data.objects["Sun"].data
    B.track(sn, "energy", lambda t: 5 + 7 * SM(t, h, sp + .2), S)
    fish(S, "F1", lambda t: ((-.28 + .20 * t + .1 * SM(t, sp - .6, sp + .4), .0, -1.65 + .62 * SM(t, h + .2, S.dur + .2)), .10 - .25 * SM(t, .3, 1.2), .50 * SM(t, h + .1, sp) * (1 - .5 * SM(t, sp, sp + .6))), beat=lambda t: 2.0, size=1.12)
    fish(S, "F2", lambda t: ((1.6 - .35 * t, 2.8, -1.9 + .12 * t), pi + .2, .12), phase=2, size=.85)
    fog.all(skip=("Ice", "IceF"))
    dolly(S, ((.35, -3.6, -2.15), (0, 0, -1.15)), ((.0, -4.4, -2.2), (0, 0, -1.05)), 32)


if __name__ == "__main__":
    B.main(os.path.dirname(os.path.abspath(__file__)))
