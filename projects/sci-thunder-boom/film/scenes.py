"""Why lightning makes thunder: 26 shots. Run one: Blender -b --factory-startup -P scenes.py -- --shot s01 --frames mid

Sets: meadow (1 unit = 1 m, life size), valley (miles, toy scale), yard (the farmhouse up close), beads (air, enlarged).
Every motion is a function of seconds, cued by spoken words (S.cue)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *   # noqa: F401,F403

ONE = lambda t: 1.0
FAR = (3.6, 47)                         # the strike seen from the farmhouse


def night(power=1.0, moon=1.0, top=(.016, .034, .085), low=(.115, .115, .165)):
    B.world(low, .55 * power, top)
    B.sun("Moon", (.55, .72, -.75), 1.0 * moon, 6, (.62, .76, 1.0))


def settle(t, at, n=3.2, f=9.0, amp=1.0):
    """A knock that dies away: 0 before `at`."""
    return 0.0 if t < at else amp * math.exp(-(t - at) * n) * sin((t - at) * f)


def vane_spin(at, turns=2.2, dur=2.4):
    return lambda t: 2 * pi * turns * B.out(t, at, at + dur, 3)


# ---------------------------------------------------------------- 1 the strike
def soft_belly(m, z0, z1):
    """The underside of a near cloud fades into the sky between heights z0 and z1, so its rim is not a cut-out edge."""
    N, L = nodes(m)
    g, sp, nz = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeTexNoise")
    L(g.outputs["Position"], sp.inputs[0])
    L(g.outputs["Position"], nz.inputs["Vector"])
    nz.inputs["Scale"].default_value = .45
    h = math_(m, "ADD", sp.outputs[2], math_(m, "MULTIPLY", math_(m, "SUBTRACT", nz.outputs[0], .5), 3.0))
    L(math_(m, "POWER", step_(m, h, z0, z1, 0, 1), 1.5), B.bsdf(m).inputs["Alpha"])
    return m


@B.shot("s01", "cycles", 40)
def s01(S):
    night(1.15, 1.2)
    meadow(S, puddle=False)
    b = meadow_bolt(S, lamp=.5)
    cloud(S, soft_belly(cloud_mat(S, lambda t: 2.4, (1.0, 8, 13), 14, ns=.2), 13.5, 19), (0, 16, 15.5), (5.4, 2.0, .62), 360, 4, .10, drift=.05, k=4.5, rr=(.26, .36), bumps=((.55, .20), (.22, .09)))
    rain(S, b.P, 1700, 3, (-3.4, 3.6), (-2.2, 8), 6.2, speed=1.1, size=(.0030, .0052), stretch=13, light=.16, sub=2)
    z0 = meadow_z(*MHIT)
    sparks(S, (*MHIT, z0 + .05))
    l = B.point("HitL", (MHIT[0] - .05, MHIT[1] - .30, z0 + .22), 26, .10, (.78, .80, 1))
    l.visible_glossy = False
    bloom(S, .55, .35, 2.5)
    z = meadow_z(*MHIT)
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (B.lerp((-.95, -4.9, .52), (-.62, -3.8, .60), k(t)), B.lerp((.0, .6, 1.75), (.02, .6, 1.32), k(t)), B.lerp(30, 36, k(t))), 30,
        3.2, lambda t: (*MHIT, z + .5), wout=.5)


@B.shot("s02", "cycles", 20)
def s02(S):
    night()
    valley(S)
    house(S, (-1.0, 1.6), 1.0, vane_spin(S.dur - .28), scale=1.0)
    b = Bolt(S, ONE, (1.6, 50, 25), (*FAR, valley_z(*FAR) - .1), 11, .085, 7, 22, 26, .10, halo=.9)
    cloud(S, cloud_mat(S, lambda t: 2.4, (1.6, 47, 25), 13, ns=.15), (0, 54, 25.5), (5.4, 2.0, .62), 330, 4, .10, drift=.3, k=7, rr=(.26, .36), bumps=((.55, .20), (.22, .09)))
    t0, t1 = S.cue("hear") - .25, S.dur - .25
    R = lambda t: 45.6 * B.clamp((t - t0) / (t1 - t0)) ** .92 + 1.5 * max(0, t - t1)
    front(S, FAR, R, lambda t: 1.5 * B.smooth(t, t0, t0 + .15) * (1 - .55 * B.smooth(R(t), 25, 45)), valley_z, height=1.3)
    bloom(S, .5, .3, 2.5)
    cam(S, lambda t: (B.lerp((.1, -8.6, 2.5), (-.05, -7.6, 2.3), B.smooth(t, 0, S.dur)), (.35, 8, 3.0)), 35, win=-.5)


# ---------------------------------------------------------------- the shock wave, the sound, the house
def yard(S, spin=None, rattle=None, push=None, warm=1.0, n=60000):
    dusk(S, 1.0, .9)
    land()
    pines(S, 95, push=push)
    house(S, spin=spin, rattle=rattle, warm=warm)
    hx = lambda x, y: abs(x + 1.7) < .84 and abs(y - .4) < .7
    blades(n, ground, (-5.5, 6, -9, 6), h=(.05, .14), w=.009, clear=hx, dense=1.5)


@B.shot("s14", "cycles", 32)
def s14(S):
    t0 = S.cue("shock") - .12
    R = lambda t: .05 + 5.2 * B.clamp((t - t0) / (S.dur - t0 + .15)) ** 1.15 if t > t0 else .001
    lean = lambda t, d: -.42 * math.exp(-((R(t) - d - .35) / .7) ** 2) if R(t) > .1 else 0
    spin_at = next((f / 30 for f in range(S.n) if R(f / 30) > 2.9), 1.5)
    yard(S, vane_spin(spin_at), push=lean)
    b = Bolt(S, ONE, r=.032, halo=.7, lamp=.8)
    cloud(S, cloud_mat(S, lambda t: 2.6, (.35, 1.0, CLOUD_Z + .6)))
    rain(S, b.P, 3200, 3, (-7, 7.5), (-4.5, 8), 8.6, R=R, size=(.007, .012), stretch=7, light=.18)
    shell(S, b.P, R, lambda t: 1.25 * B.smooth(t, t0, t0 + .12) * (1 - .45 * B.smooth(R(t), 1.5, 6)), edge=7.5, wobble=.07, z1=CLOUD_Z + .1, z0=-9)
    front(S, HIT, R, lambda t: 1.3 * B.smooth(t, t0, t0 + .12), ground, height=.5)
    bloom(S, .5, .3, 2.5)
    cam(S, lambda t: (B.lerp((2.1, -10.6, 1.15), (1.5, -12.2, 1.7), B.smooth(t, 0, S.dur)), (.10, 1.2, 3.05)), 38)


@B.shot("s15", "cycles", 20)
def s15(S):
    night(1.15)
    valley(S)
    at = (2.2, 22)
    Bolt(S, lambda t: .75 - .35 * B.smooth(t, .3, 2.2), (.6, 24, 15), (*at, valley_z(*at) - .1), 11, .06, 7, 7, 24, .10, halo=.7)
    t0 = S.cue("weakens")
    v = 5.2
    for i in range(4):
        R = lambda t, i=i: max(.02, 2.2 + v * t - 2.1 * i)
        br = lambda t, i=i: (1.9 if i == 0 else 1.0 * B.smooth(t, t0 + .12 * i, t0 + .4 + .12 * i)) * B.lerp(1.0, .34, B.smooth(t, t0, S.dur)) * (R(t) > .1)
        front(S, at, R, br, valley_z, height=B.lerp(2.3, .8, min(1, i / 1.5)), name=f"Fr{i}")
    bloom(S, .5, .3, 2.5)
    cam(S, lambda t: (B.lerp((-3.2, -2.5, 11.5), (-1.9, -1.0, 13.0), B.smooth(t, 0, S.dur)), (1.2, 19, -2.0)), 38)


@B.shot("s16", "cycles", 20)
def s16(S):
    t0 = S.cue("boom") + .02
    rt = lambda t: 0 if t < t0 else math.exp(-(t - t0) * 2.2)
    R = lambda t: 2.0 + 6.5 * max(0, t - t0 + .22)
    yard(S, vane_spin(t0, 2.6, 2.2), rt, n=14000)
    front(S, (4.2, 3.0), lambda t: 4.3 + 4.6 * t, lambda t: .9 * (1 - B.smooth(4.3 + 4.6 * t, 5.0, 6.9)), ground, height=1.9)
    B.area("Side", (3.5, 1.5, 3.4), (-1.7, .2, 1.2), 420, 1.4, (.70, .72, 1))
    bloom(S, .5, .3, 2.5)
    jolt = lambda t: .05 * settle(t, t0, 5, 38)
    cam(S, lambda t: ((-.55, -4.7 + .25 * B.smooth(t, 0, S.dur), 1.35 + jolt(t)), (-1.45, .3, 1.22 + jolt(t) * .6)), 46, win=.5)


# ---------------------------------------------------------------- the miles-long bolt
def sky_bolt(S, seed=41):
    return Bolt(S, ONE, (-14, 62, 27), (6.5, 24, valley_z(6.5, 24) - .1), seed, .13, 4, 26, 26, .13, halo=.9, name="Long")


@B.shot("s18", "cycles", 32)
def s18(S):
    night(1.0)
    valley(S, lights=60, tk=.72, clear=(6.5, 24))
    b = sky_bolt(S)
    cloud(S, cloud_mat(S, lambda t: 2.3, (-13, 58, 22), 24, ns=.13), (-4, 70, 27), (7.2, 2.4, .70), 420, 4, .10, drift=.3, k=7, rr=(.26, .36), bumps=((.55, .20), (.22, .09)))
    t1 = S.cue("every") - .30
    P = b.P
    b.core.visible_glossy = False
    for i, z in enumerate((1.2, 6.2, 11.4, 16.4, 20.6)):           # nearest the ground first, each a beat later
        p = at_height(P, z)
        ti, k = t1 + .11 * i, (1.0, .85, 1.1, .8, .95)[i]
        o = B.prim("uv_sphere", f"Pu{i}", shell_mat(f"Pu{i}M", GOLD, S, lambda t, ti=ti, k=k: 1.5 * k * B.smooth(t, ti, ti + .15), 6.5, .006), p, radius=1, segments=96, ring_count=48)
        B.track(o, "scale", lambda t, ti=ti: (max(.001, .4 + 4.6 * (t - ti)) if t > ti else .001,) * 3, S)
        for a in ("visible_shadow", "visible_diffuse", "visible_glossy"):
            setattr(o, a, False)
    bloom(S, .5, .3, 2.5)
    cam(S, lambda t: (B.lerp((6.5, -9, 9.5), (3.0, -12, 10.5), B.smooth(t, 0, S.dur)), B.lerp((.8, 36, 8.4), (.2, 36, 8.6), B.smooth(t, 0, S.dur))), 34, win=-.5)


@B.shot("s26", "cycles", 28)
def s26(S):
    night()
    valley(S)
    t1 = S.cue("away") + .12
    house(S, (-1.0, 1.6), 1.0, vane_spin(t1, 2.4, 3), scale=1.0)
    Bolt(S, lambda t: 1 - .62 * B.smooth(t, .2, 1.8), (1.6, 50, 25), (*FAR, valley_z(*FAR) - .1), 11, .085, 7, 22, 26, .10, halo=.9)
    cloud(S, cloud_mat(S, lambda t: 2.4 - 1.5 * B.smooth(t, .2, 1.8), (1.6, 47, 25), 13, ns=.15), (0, 54, 25.5), (5.4, 2.0, .62), 330, 4, .10, drift=.3, k=7, rr=(.26, .36), bumps=((.55, .20), (.22, .09)))
    for i in range(3):
        R = lambda t, i=i: max(.02, 45.6 * (t + .35) / (t1 + .35) - 4.2 * i)
        front(S, FAR, R, lambda t, i=i: (1.25, .7, .4)[i] * (1 - .55 * B.smooth(R(t), 25, 45)) * (1 - B.smooth(R(t), 45.2, 50)), valley_z, height=(1.3, 1.0, .8)[i], name=f"Fr{i}")
    bloom(S, .5, .3, 2.5)
    cam(S, lambda t: (B.lerp((-.05, -7.4, 2.3), (.35, -9.6, 3.1), B.smooth(t, 0, S.dur + .8)), B.lerp((.35, 8, 3.0), (.45, 8, 3.1), B.smooth(t, 0, S.dur + .8))), 35)


# ---------------------------------------------------------------- 2 the wrong idea
@B.shot("s03", "cycles", 20)
def s03(S):
    dusk(S, 1.1, 1.0)
    land()
    pines(S, 110)
    B.area("Key", (-4, -7, 9), (0, 1.5, 4.6), 900, 2.5, (.92, .95, 1))
    tb = S.cue("bumping") + .12
    gap = lambda t: 1.75 * (1 - B.smooth(t, -.6, tb)) + .20 * B.out(t, tb, tb + .9, 2) if t > tb else 1.75 * (1 - B.smooth(t, -.6, tb)) + .0
    for sg in (-1, 1):
        m = cloud_mat(S, None, base=(.70, .74, .84), name=f"Toy{sg}")
        B.bsdf(m).inputs["Emission Color"].default_value = (.55, .62, .80, 1)
        B.bsdf(m).inputs["Emission Strength"].default_value = .16
        c = cloud(S, m, (0, 1.6, 4.5), (1.25, .7, .62), 17, 7 + sg, .05, name=f"Puff{sg}", drift=0, k=.82, bumps=((.9, .10),), rr=(.34, .42))
        B.track(c, "location", lambda t, sg=sg: (sg * (1.16 + gap(t)), 1.6, 4.5 + .10 * sg), S)
        sq = lambda t: .10 * settle(t, tb - .05, 4, 11)
        B.track(c, "scale", lambda t: (.82 * (1 - sq(t)), .82, .66 * (1 + sq(t))), S)
    red = B.mat("No", (.85, .02, .015), .35, coat=.5, emit=(1, .03, .02), emit_strength=.7)
    e = B.empty("X", (0, -.9, 4.45))
    for a in (45, -45):
        o = B.prim("cube", "Bar", red, (0, 0, 0), size=1, smooth_shade=False)
        o.scale = (2.3, .22, .34)
        bpy.ops.object.transform_apply(location=False, scale=True, rotation=False)
        B.bevel(o, .08, 4)
        o.rotation_euler = (0, math.radians(a), 0)
        o.parent = e
    ts = tb + .16
    B.track(e, "scale", lambda t: (max(.001, B.out(t, ts, ts + .28, 3) * (1 + .10 * settle(t, ts + .16, 7, 14))),) * 3, S)
    cam(S, lambda t: (B.lerp((.2, -9.4, 3.1), (0, -8.7, 3.3), B.smooth(t, 0, S.dur)), (0, 1.6, 3.95)), 38)


# ---------------------------------------------------------------- 3 the air, shown as beads
def air_round(S, bolt, g=.15, r1=.62, z=(.15, 2.5), front=1.3):
    P = field(g, lambda x, y, zz: .045 < math.hypot(x - MHIT[0], y - MHIT[1]) < r1 + .25, (MHIT[0] - 1, MHIT[1] - 1, z[0]), (MHIT[0] + 1, MHIT[1] + 1, z[1]))
    Q, ax = [], []
    for p in P:
        a = at_height(bolt.P, p.z)
        q = Vector((p.x - MHIT[0] + a.x, p.y - MHIT[1] + a.y, p.z))
        if math.hypot(q.x - a.x, q.y - a.y) < r1 and (q.y > a.y - .04 or abs(q.x - a.x) > front * (a.y - q.y) + .10):
            Q.append(q)
            ax.append((a.x, a.y, p.z))
    return Q, ax


@B.shot("s04", "cycles", 28)
def s04(S):
    night(1.0, .9)
    meadow(S, puddle=False)
    b = meadow_bolt(S, lambda t: .55, r=.020, lamp=.5, halo=.6)
    Q, ax = air_round(S, b)
    rain(S, b.P, 900, 3, (-3.4, 3.6), (1.6, 8), 6.2, speed=1.1, size=(.0030, .0052), stretch=13, light=.16, sub=2)
    t0 = S.cue("beads", default=S.cue("air") + .5) - .2
    m = air_mat("AirB", (.05, .22, .75), emit=.08)
    beads(S, Q, ax, sizes(len(Q), .040), m, grow=lambda t: max(.001, B.out(t, t0, t0 + .55, 3)), jitter=.008, sub=3)
    B.area("Key", (-3, -4, 3.5), (0, .6, 1.2), 160, 1.5, (.85, .92, 1))
    bloom(S, .5, .3, 2.5)
    k = lambda t: B.smooth(t, 0, S.dur)
    cam(S, lambda t: (B.lerp((-1.0, -4.3, 1.25), (-.35, -2.9, 1.35), k(t)), (.10, .6, 1.22)), 32, 4, lambda t: (MHIT[0], MHIT[1] - .35, 1.2))


def cutaway(g=.155, r1=1.8, h=3.0, seed=1):
    """A half column of air sliced open, so the hot line in the middle shows."""
    P = field(g, lambda x, y, z: math.hypot(x, y) < r1 and y > -.10, (-r1, -.1, -h), (r1, r1 * .6, h), seed, .26)
    return P, [(0, 0, p.z) for p in P]


@B.shot("s05", "cycles", 24)
def s05(S):
    studio(S)
    P, ax = cutaway()
    beads(S, P, ax, sizes(len(P), .064), air_mat("AirB", (.05, .22, .75), emit=.05), heat=lambda t: 2.4 * B.smooth(t, .15, .85), spread_heat=.30, jitter=.010, sub=3)
    B.track(B.point("Core", (0, -.35, 0), 0, .4, (1, .45, .1)).data, "energy", lambda t: 14 * B.smooth(t, .15, .85), S)
    bloom(S, .5, .25, 1.5)
    cam(S, lambda t: (B.lerp((.5, -4.6, .5), (.35, -3.8, .35), B.smooth(t, 0, S.dur + .4)), (0, 0, -.1)), 38, 5, lambda t: (0, -.1, 0))


@B.shot("s06", "cycles", 24)
def s06(S):
    studio(S, .9)
    t1, t5 = S.cue("five"), S.cue("surface") + .05
    lv = lambda t: .42 + .58 * B.smooth(t, -.4, t1 - .05) + 4.0 * B.smooth(t, t1 - .05, t5)     # in suns: 0.4 -> 1 -> 5
    Z = lambda s: -1.55 + .70 * s
    x0 = -.62
    glass = shell_mat("Glass", (.55, .70, 1.0), S, lambda t: .55, 2.0, .02)
    o = B.prim("cylinder", "Tube", glass, (x0, 0, .35), radius=.27, depth=4.0, vertices=64)
    o = B.prim("uv_sphere", "BulbG", glass, (x0, 0, -1.86), radius=.50, segments=64, ring_count=32)
    amb = B.mat("Amber", (1, .25, .01), .25, coat=.6, emit=(1, .24, .008), emit_strength=1.1)
    B.prim("uv_sphere", "Bulb", amb, (x0, 0, -1.86), radius=.40, segments=64, ring_count=32)
    c = B.prim("cylinder", "Col", amb, (x0, 0, 0), radius=.17, depth=1, vertices=48)
    B.track(c, "scale", lambda t: (1, 1, Z(lv(t)) + 1.86), S)
    B.track(c, "location", lambda t: (x0, 0, (Z(lv(t)) - 1.86) / 2), S)
    tick = B.mat("Tick", (.75, .80, .90), .4, emit=(.7, .8, 1), emit_strength=.25)
    for i in range(1, 6):
        B.prim("cube", "Tk", tick, (x0 + .40, -.05, Z(i)), size=1, smooth_shade=False).scale = (.20, .04, .035)
        ti = t1 - .05 + (t5 - t1 + .05) * (i - 1) / 4.6 if i > 1 else -1
        sm = B.mat(f"Sun{i}", (1, .55, .05), .6, emit=(1, .40, .01), emit_strength=1.3, bump=(5, .6), noise=(4, (1, .25, .01), .9))
        e = B.prim("uv_sphere", "Sun", sm, (.42, 0, Z(i)), radius=.255, segments=48, ring_count=24)
        rays = []
        for k in range(12):
            a = 2 * pi * k / 12
            ry = B.prim("cone", "Ray", sm, (.335 * cos(a), 0, .335 * sin(a)), radius1=.042, radius2=0, depth=.10, vertices=16)
            ry.rotation_euler = (0, pi / 2 - a, 0)
            ry.parent = e
        B.track(e, "scale", lambda t, ti=ti: (max(.001, B.out(t, ti, ti + .22, 3) * (1 + .12 * settle(t, ti + .1, 8, 16))),) * 3, S)
        B.track(e, "rotation_euler", lambda t: (0, .25 * t, 0), S)
    bloom(S, .5, .3, 1.6)
    c0 = (x0, 1.5, -1.9)                                    # the air behind heats with the column, from the bulb up
    P = field(.21, lambda x, y, z: True, (-3.2, 1.5, -7.0), (3.2, 1.9, 4.2), 9, .28)
    beads(S, P, [c0] * len(P), sizes(len(P), .085), air_mat("AirB", (.015, .07, .28), hot=(.26, .045, .0), emit=.01), heat=lambda t: 1.6,
          spread_heat=lambda t: .8 + 1.9 * lv(t), jitter=.07, sub=3)
    cam(S, lambda t: (B.lerp((.5, -8.6, -.2), (.15, -7.9, -.05), B.smooth(t, 0, S.dur)), (0, 0, -.45)), 36)


@B.shot("s07", "cycles", 24)
def s07(S):
    studio(S)
    P = field(.15, lambda x, y, z: abs(x) < 3.6 and y > -.1, (-3.6, -.1, -4.6), (3.0, .4, 3.8), 4, .26)
    th = S.cue("millionths")
    beads(S, [p + Vector((.42, 1.0, .3)) for p in P], [(.42, 1.0, p.z + .3) for p in P], sizes(len(P), .062), air_mat("AirB", (.05, .22, .75), emit=.05),
          heat=lambda t: 2.6 * B.smooth(t, th - .1, th + .35), spread_heat=.34, jitter=.045, sub=3)
    e = B.empty("Watch", (-.50, -.6, -.35))
    e.scale = (.60,) * 3
    e.rotation_euler = (0, 0, math.radians(-8))
    met = B.mat("Steel", (.75, .78, .85), .22, metal=1)
    red = B.mat("WRed", (.75, .05, .03), .35, coat=.5)
    face = B.mat("Face", (.88, .87, .82), .5)
    ink = B.mat("Ink", (.02, .025, .04), .5)

    def add(o, r=None):
        if r:
            o.rotation_euler = r
        o.parent = e
        return o
    add(B.prim("cylinder", "Case", red, (0, .12, 0), radius=.86, depth=.26, vertices=128), (pi / 2, 0, 0))
    add(B.prim("torus", "Rim", met, (0, -.02, 0), major_radius=.82, minor_radius=.07, major_segments=128, minor_segments=24), (pi / 2, 0, 0))
    add(B.prim("cylinder", "Face", face, (0, -.02, 0), radius=.78, depth=.03, vertices=128), (pi / 2, 0, 0))
    add(B.prim("cylinder", "Stem", met, (0, .10, .98), radius=.10, depth=.24, vertices=48))
    bt = add(B.prim("cylinder", "Button", red, (0, .10, 1.14), radius=.17, depth=.14, vertices=48))
    B.track(bt, "location", lambda t: (0, .10, 1.14 - .07 * B.smooth(t, th - .16, th - .06) * (1 - B.smooth(t, th + .10, th + .28))), S)
    add(B.prim("torus", "Loop", met, (0, .10, 1.30), major_radius=.20, minor_radius=.035), (pi / 2, 0, 0))
    for k in range(60):
        a = 2 * pi * k / 60
        big = k % 5 == 0
        q = add(B.prim("cube", "Mk", ink, (.69 * sin(a), -.045, .69 * cos(a)), size=1, smooth_shade=False), (0, a, 0))
        q.scale = (.035 if big else .014, .012, .13 if big else .065)
    h = B.empty("HandE", (0, -.07, 0))
    h.parent = e
    q = B.prim("cube", "Hand", red, (0, 0, .28), size=1, smooth_shade=False)
    q.scale = (.035, .02, .72)
    q.parent = h
    q = B.prim("cylinder", "Hub", met, (0, -.01, 0), radius=.07, depth=.05, vertices=32)
    q.rotation_euler = (pi / 2, 0, 0)
    q.parent = h
    B.track(h, "rotation_euler", lambda t: (0, .075 * B.smooth(t, th, S.dur + .3) + .014 * sin(t * 55) * B.smooth(t, th, th + .1), 0), S)
    B.area("Face", (-2, -5, 1.5), (0, -.6, -.5), 120, 1.6, (1, .96, .9))
    bloom(S, .5, .25, 1.6)
    cam(S, lambda t: (B.lerp((.2, -6.0, .15), (.05, -5.2, .0), B.smooth(t, 0, S.dur)), (0, 0, .12)), 36)


# ---------------------------------------------------------------- 5 the squeeze before the burst (from above)
def disc(S, R=None, heat=None, g=.135, r1=3.4, core=.42, rad=.060, grow=None, swell=.0, jitter=.01, seed=3, thick=.30, lift=0.0):
    P = field(g, lambda x, y, z: math.hypot(x, y) < r1, (-r1, -r1, 0), (r1, r1, thick), seed, .25)
    return beads(S, P, [(0, 0, p.z) for p in P], sizes(len(P), rad), air_mat("AirB", (.05, .22, .75), emit=.05), R=R, heat=heat or (lambda t: 2.6),
                 spread_heat=core * 1.5, core=core, squeeze=.22, jitter=jitter, swell=swell, sub=3, shadow=True, name="Disc", thick=.8, lift=lift)


def floor(S):
    B.prim("plane", "Floor", haze(B.mat("FloorM", (.010, .018, .040), .55, spec=.3), (.024, .036, .068), 7, 30, 1.0), (0, 0, -.10), size=900)


def top_light(S, hot=lambda t: 1.0):
    B.track(B.point("Core", (0, 0, .75), 0, .35, (1, .45, .1)).data, "energy", lambda t: 13 * hot(t), S)


@B.shot("s08", "cycles", 24)
def s08(S):
    studio(S)
    floor(S)
    k = lambda t: B.smooth(t, S.cue("needs") - .1, S.dur)
    disc(S, R=lambda t: .43 + .16 * k(t), jitter=.018, swell=.30)
    top_light(S)
    bloom(S, .5, .25, 1.6)
    cam(S, lambda t: (B.lerp((.0, -2.3, 6.2), (.0, -1.9, 5.0), B.smooth(t, 0, S.dur)), (0, -.06, 0)), 40)


@B.shot("s09", "cycles", 24)
def s09(S):
    studio(S)
    floor(S)
    tp = S.cue("pushes")
    R = lambda t: .59 + .05 * B.smooth(t, 0, tp) + .012 * sin(t * 46) * B.smooth(t, .3, tp)
    disc(S, R=R, jitter=.026, swell=.34)
    gold = B.mat("ArrowG", (1, .62, .08), .35, emit=(1, .42, .01), emit_strength=.5)
    for i in range(8):
        a = 2 * pi * i / 8 + .39
        o = arrow(gold, .62, .062)
        o.rotation_euler = (0, 0, a)
        B.track(o, "scale", lambda t: (max(.001, B.out(t, tp - .25, tp + .15, 3)),) * 3, S)
        rr = lambda t: .30 + .13 * B.smooth(t, tp - .2, tp + .2) + .035 * sin((t - tp) * 13) * (t > tp)
        B.track(o, "location", lambda t, a=a: (rr(t) * cos(a), rr(t) * sin(a), .52), S)
    top_light(S)
    bloom(S, .5, .25, 1.6)
    cam(S, lambda t: (B.lerp((.0, -1.9, 5.0), (.0, -1.75, 4.2), B.smooth(t, 0, S.dur)), (0, -.06, 0)), 40)


@B.shot("s10", "cycles", 28)
def s10(S):
    studio(S)
    P, ax = cutaway(.150, 1.7, 3.0, 6)
    R = lambda t: .40 + .10 * B.smooth(t, 0, S.dur) + .010 * sin(t * 52)
    beads(S, P, ax, sizes(len(P), .064), air_mat("AirB", (.05, .22, .75), emit=.05), R=R, heat=lambda t: 2.6, spread_heat=.55, core=.36, squeeze=.22, jitter=.02, sub=3, swell=.25)
    B.point("Core", (0, -.45, 0), 16, .4, (1, .45, .1))
    bloom(S, .5, .25, 1.6)
    cam(S, lambda t: (B.lerp((1.5, -4.0, .9), (.75, -2.75, .45), B.smooth(t, 0, S.dur)), (0, 0, -.05)), 40, 3.5, lambda t: (0, -.15, 0))


@B.shot("s11", "cycles", 40)
def s11(S):
    studio(S)
    floor(S)
    t0 = S.cue("bursts") - .06
    R = lambda t: .50 if t < t0 else .50 + 2.5 * B.clamp((t - t0) / 1.0) ** .75
    disc(S, R=R, r1=7.5, g=.135, thick=.42, lift=.9, swell=.25, jitter=.01)
    top_light(S, lambda t: 2 + 14 * B.smooth(t, t0, t0 + .4))
    bloom(S, .55, .3, 1.5)
    cam(S, lambda t: (B.lerp((.5, -3.6, 3.6), (.8, -5.2, 5.3), B.out(t, t0 - .2, S.dur + .2, 2)), (0, 0, 0)), 38)


@B.shot("s12", "cycles", 40)
def s12(S):
    studio(S, .9)
    floor(S)
    t1 = S.cue("slamming")
    R = lambda t: 1.5 + 4.4 * B.out(t, -.1, S.dur + .3, 1.4)
    P = field(.15, lambda x, y, z: abs(x) < 1.6 + .62 * (y + 3.2) and math.hypot(x, y - 4) < 7.4, (-7, -3.2, 0), (7, 9.5, .50), 5, .26)
    beads(S, P, [(0, 4.0, p.z) for p in P], sizes(len(P), .064), air_mat("AirB", (.05, .22, .75), emit=.03), R=R, heat=lambda t: 2.6, spread_heat=1.1, core=.7, squeeze=.20, jitter=.008, sub=4, shadow=True,
          thick=1.2, lift=1.9)
    B.point("Core", (0, 4.0, 1.5), 900, .5, (1, .50, .14))
    B.track(B.point("Back", (0, 3, 1.2), 260, .3, (1, .55, .16)), "location", lambda t: (0, 4.0 - R(t) + 1.5, 1.5), S)
    bloom(S, .55, .3, 1.5)
    cam(S, lambda t: (B.lerp((.9, -4.9, 3.5), (.35, -3.9, 1.5), B.smooth(t, 0, S.dur + .1)), B.lerp((0, 2.6, -.6), (0, 2.4, .05), B.smooth(t, 0, S.dur + .1))), 36, 5, lambda t: (0, 4.0 - R(t), .5))


# ---------------------------------------------------------------- 8 the squeeze is passed along
@B.shot("s13", "cycles", 24)
def s13(S):
    studio(S)
    floor(S)
    ta, tb = S.cue("squeezes") - .15, S.dur + .9
    PR = lambda t: -.3 + 7.6 * B.clamp((t - ta) / (tb - ta))
    pulse = lambda t: (PR(t), .62, .52)
    L0 = -3.2
    P = field(.17, lambda x, y, z: True, (L0, -.75, .0), (L0 + 8.5, .75, .95), 8, .20)
    beads(S, P, [(L0, p.y, p.z) for p in P], sizes(len(P), .058), air_mat("AirB", (.05, .22, .75), emit=.05), pulse=pulse, jitter=.005, sub=3, shadow=True)
    B.track(B.point("Glow", (0, -.9, .6), 14, .3, (1, .6, .1)), "location", lambda t: (L0 + PR(t), -.9, .6), S)
    bloom(S, .5, .25, 1.6)
    cam(S, lambda t: (B.lerp((-3.9, -3.7, 2.9), (-2.9, -3.8, 2.9), B.smooth(t, 0, S.dur)), B.lerp((-1.7, 0, .15), (-.4, 0, .15), B.smooth(t, 0, S.dur))), 33)


# ---------------------------------------------------------------- 10 the rumble
@B.shot("s17", "cycles", 32)
def s17(S):
    B.world((.05, .06, .10), .6, (.016, .03, .075))
    t0 = S.cue("rumble") - .25
    amp = lambda t: .18 + .82 * B.smooth(t, t0, t0 + .5)
    B.box = box
    wd = B.mat("SillW", (.36, .20, .10), .45, bump=(24, .35), noise=(5, (.24, .12, .06), .9))
    wh = B.mat("FrameW", (.70, .68, .62), .5)
    box("Sill", wd, (0, -.95, -.06), (5, 3.4, .12), .03)
    for x in (-1.15, 1.15):
        box("Jamb", wh, (x, .72, 1.7), (.16, .14, 3.6), .02)
    box("Mid", wh, (0, .74, 2.05), (2.3, .10, .10), .02)
    box("MidV", wh, (0, .74, 2.9), (.09, .10, 1.8), .02)
    box("Bot", wh, (0, .72, .05), (2.5, .16, .12), .02)
    red = B.mat("Cup", (.70, .10, .06), .28, coat=.6)
    cup = lathe([(0, .03), (.22, .03), (.24, .0), (.27, .02), (.30, .09), (.40, .30), (.45, .52), (.46, .60), (.445, .612), (.43, .60), (.42, .52), (.37, .30), (.27, .10), (0, .08)], red, "CupO")
    hd = B.prim("torus", "Handle", red, (.50, 0, .34), major_radius=.15, minor_radius=.036, major_segments=64, minor_segments=20)
    hd.rotation_euler = (pi / 2, 0, 0)
    lathe([(0, -.02), (.36, -.02), (.62, .05), (.64, .065), (.62, .07), (.36, .015), (0, .012)], B.mat("Saucer", (.80, .78, .72), .3, coat=.5), "SaucerO")
    n, mr = 96, 46
    vs, fs, rr = [], [], []
    for i in range(mr + 1):
        for k in range(n):
            q = .425 * i / mr
            vs.append((q * cos(2 * pi * k / n), q * sin(2 * pi * k / n), .50)); rr.append(q)
    for i in range(mr):
        for k in range(n):
            fs.append((i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n))
    tea = B.mesh("Tea", vs, fs, B.mat("TeaM", (.16, .045, .008), .06, spec=.8, coat=.5))
    tea.shape_key_add(name="Basis")
    K, A = 2 * pi / .105, .0085
    for nm, f in (("C", cos), ("S", sin)):
        sk = tea.shape_key_add(name=nm)
        sk.slider_min = -1
        for v, q in zip(sk.data, rr):
            v.co.z += A * f(K * q) * min(1, (.43 - q) / .05)
        w = 2 * pi * 2.6
        B.track(sk, "value", (lambda t: amp(t) * cos(w * t)) if nm == "C" else (lambda t: amp(t) * sin(w * t)), S)
    r = random.Random(4)                                   # rain on the glass
    dm = B.mat("DropM", (.55, .70, 1), .05, coat=1, emit=(.5, .65, 1), emit_strength=.02, trans=.9)
    for _ in range(150):
        o = B.prim("uv_sphere", "Dr", dm, (r.uniform(-1.05, 1.05), .80, r.uniform(.15, 3.2)), radius=r.uniform(.006, .017), segments=12, ring_count=8)
        o.scale = (1, .4, r.uniform(1, 1.8))
    vs = []
    hill = B.mat("HillM", (.03, .07, .06), .9, emit=(.03, .06, .085), emit_strength=.6)
    for j, (yy, hh) in enumerate(((14, 1.0), (22, 2.6))):
        V = [(x * .5, yy, -6) for x in range(-40, 41)] + [(x * .5, yy, hh * .5 + 1.3 * noise.noise(Vector((x * .11, j * 7, 1)))) for x in range(-40, 41)]
        B.mesh("Hill", V, [(i, i + 1, i + 82, i + 81) for i in range(80)], hill)
    cl = cloud(S, cloud_mat(S, lambda t: .8 + .5 * B.smooth(t, .2, 1.4), (1.5, 24, 9), 9), (0, 27, 10.5), (3.2, 1.2, .8), 46, 4, .14, drift=.1, k=3.4)
    B.area("Lamp", (-2.2, -2.6, 2.6), (0, 0, .4), 95, .9, (1, .70, .40))
    w = B.area("Win", (1.0, 2.2, 2.6), (0, 0, .4), 110, 1.4, (.60, .68, 1))
    wl = B.emission("FarW", (1, .55, .2), 5)
    for _ in range(26):
        x = r.gauss(-.5, 2.6)
        B.prim("cube", "FW", wl, (x, 13.4, r.uniform(-.6, .35)), size=.075, smooth_shade=False)
    cam(S, lambda t: (B.lerp((-.35, -2.9, 1.50), (-.15, -2.25, 1.32), B.smooth(t, 0, S.dur)), (0, .1, .86)), 36, 5, lambda t: (0, 0, .5))


# ---------------------------------------------------------------- 11 near booms first, far booms later
@B.shot("s19", "cycles", 24)
def s19(S):
    dusk(S, 1.0, .9)
    land()
    pines(S, 95, near=1.4)
    b = Bolt(S, ONE, (3.4, 1.9, 9.6), (.75, 1.1, ground(.75, 1.1) - .02), 29, .035, 4, .8, halo=.7, rough=.07)
    cloud(S, cloud_mat(S, lambda t: 2.4, (3.2, 1.6, 9.8), 3), (1.2, 2.8, 10.6), (5.2, 2.4, 1.0))
    ear = Vector((-1.35, .3, 1.15))
    v = (ear - at_height(b.P, 8.2)).length / (S.dur - .30)
    hits = []
    for i, z in enumerate((1.3, 4.6, 8.2)):
        p = at_height(b.P, z)
        D = (ear - p).length
        t0 = 0.0
        hits.append(t0 + D / v)
        R = lambda t, D=D: B.clamp((t - t0) * v, .02, D)
        o = B.prim("uv_sphere", f"Wv{i}", shell_mat(f"Wv{i}M", GOLD, S, lambda t, D=D: 1.25 * B.smooth(t, .05, .25) * (1 - B.smooth((t - t0) * v, D - .3, D + 2.2)), 4.0, .004), p, radius=1, segments=96, ring_count=48)
        B.track(o, "scale", lambda t: (max(.02, (t - t0) * v),) * 3, S)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        k = B.prim("uv_sphere", "Knot", B.emission("KnotM", (1, .55, .05), 7), p, radius=.11)
        k.visible_shadow = False
    kick = lambda t: sum(B.out(t, h, h + .6, 3) for h in hits)
    house(S, spin=lambda t: 2.2 * kick(t), rattle=lambda t: sum(0 if t < h else math.exp(-(t - h) * 7) for h in hits))
    bloom(S, .5, .3, 2.5)
    cam(S, lambda t: (B.lerp((.9, -13.6, 2.6), (.75, -12.9, 2.7), B.smooth(t, 0, S.dur)), (.75, 1.0, 4.35)), 37)


@B.shot("s20", "cycles", 24)
def s20(S):
    tk = S.cue("crack")
    rt = lambda t: 0 if t < tk else math.exp(-(t - tk) * 5)
    yard(S, vane_spin(tk, 2.0, 1.2), rt, n=14000)
    b = Bolt(S, ONE, r=.036, halo=.7, lamp=.8)
    cloud(S, cloud_mat(S, lambda t: 2.4, (.35, 1.0, CLOUD_Z + .6)))
    t0 = tk - .62
    rain(S, b.P, 2200, 3, (-7, 7.5), (-3.5, 8), 8.6, speed=1.4, size=(.007, .012), stretch=7, light=.18)
    loud = lambda u: math.exp(-((u - .43) / .022) ** 2) + .34 * math.exp(-((u - .50) / .03) ** 2)
    bars(S, .0, -4.2, .62, 2.45, loud, t0, t0 + 1.45, top=1.25)
    bloom(S, .5, .3, 2.5)
    cam(S, lambda t: (B.lerp((.35, -10.2, 1.9), (.2, -9.4, 1.8), B.smooth(t, 0, S.dur)), (.0, .8, 1.95)), 37)


@B.shot("s21", "cycles", 20)
def s21(S):
    night()
    valley(S)
    t0 = S.cue("booms") - .3
    house(S, (-1.0, 1.6), 1.0, lambda t: 1.3 * t + .35 * sin(t * 5), lambda t: .35, scale=1.0)
    Bolt(S, lambda t: .6, (1.6, 50, 25), (*FAR, valley_z(*FAR) - .1), 11, .085, 7, 16, 26, .10, halo=.7)
    cloud(S, cloud_mat(S, lambda t: 1.7, (1.6, 47, 25), 13, ns=.15), (0, 54, 25.5), (5.4, 2.0, .62), 330, 4, .10, drift=.3, k=7, rr=(.26, .36), bumps=((.55, .20), (.22, .09)))
    for i in range(6):
        R = lambda t, i=i: max(.02, 9 + 13 * t + 5.4 * i)
        front(S, FAR, R, lambda t, R=R: .62 * B.smooth(R(t), 6, 12) * (1 - B.smooth(R(t), 36, 45)), valley_z, height=.9, name=f"Fr{i}")
    loud = lambda u: B.smooth(u, 0, .14) * (1 - .9 * B.smooth(u, .62, 1)) * (.62 + .38 * sin(u * 31) * sin(u * 12.3 + 1))
    bars(S, .0, -3.6, .97, 1.85, loud, t0, S.dur - .15, top=.40)
    bloom(S, .5, .3, 2.5)
    cam(S, lambda t: (B.lerp((-.05, -7.9, 2.35), (.0, -7.5, 2.3), B.smooth(t, 0, S.dur)), (.35, 8, 1.5)), 35)


# ---------------------------------------------------------------- 13 slow heat
def candle(S, spread, heat):
    studio(S, .55)
    floor(S)
    wax = B.mat("Wax", (.80, .74, .62), .5, sss=.4, sss_radius=(1, .5, .25), sss_scale=.12)
    lathe([(0, 0), (.30, 0), (.31, .03), (.30, .95), (.27, 1.0), (.20, .97), (0, .95)], wax, "Candle")
    B.mesh("Dish", *(lambda o: (o, []))([]), None) if 0 else lathe([(0, -.08), (.55, -.08), (.66, .03), (.62, .04), (.52, -.03), (0, -.03)], B.mat("DishM", (.10, .22, .30), .3, coat=.4), "DishO")
    B.prim("cylinder", "Wick", B.mat("WickM", (.03, .02, .02), .8), (0, 0, 1.02), radius=.018, depth=.18, vertices=16)
    prof = [(.001, 0), (.07, .04), (.105, .12), (.10, .22), (.065, .36), (.03, .48), (.001, .58)]
    fl = lathe(prof, halo_mat("FlameM", (1, .38, .05), S, lambda t: 7 + .4 * sin(t * 5), 1.1), "Flame")
    fl.location = (0, 0, 1.06)
    B.track(fl, "scale", lambda t: (1 + .03 * sin(t * 6), 1, 1 + .05 * sin(t * 4.3 + 1)), S)
    fi = lathe([(a * .5, b * .55) for a, b in prof], B.emission("FlIn", (1, .72, .35), 9), "FlameIn")
    fi.location = (0, 0, 1.09)
    B.track(B.point("FlL", (0, -.12, 1.4), 45, .12, (1, .55, .2)).data, "energy", lambda t: 45 + 2 * sin(t * 5), S)
    c = Vector((0, 0, 1.75))
    P = field(.21, lambda x, y, z: (Vector((x, y, z)) - c).length < 1.35 and y > -.12 and not (math.hypot(x, y) < .42 and z < 1.15) and not (math.hypot(x, y) < .17 and z < 1.75) and z > .35,
              (-1.35, -.12, .3), (1.35, .9, 3.2), 5, .28)
    beads(S, P, [tuple(c - Vector((0, 0, .15)))] * len(P), sizes(len(P), .068), air_mat("AirB", (.05, .22, .75), emit=.05, crush=(.05, .22, .75)), R=spread, heat=heat, spread_heat=1.0,
          core=.9, squeeze=.10, jitter=.022, sub=3)
    bloom(S, .5, .3, 1.8)


@B.shot("s22", "cycles", 24)
def s22(S):
    candle(S, lambda t: .95 + .05 * t, lambda t: .6 + .30 * t)
    cam(S, lambda t: (B.lerp((-.5, -6.6, 2.2), (-.25, -6.1, 2.1), B.smooth(t, 0, S.dur)), (0, 0, 1.42)), 38)


@B.shot("s23", "cycles", 24)
def s23(S):
    candle(S, lambda t: 1.06 + .30 * B.smooth(t, -.3, S.dur + .4), lambda t: 1.25 + .25 * t)
    cam(S, lambda t: (B.lerp((.9, -4.9, 2.35), (.55, -4.7, 2.3), B.smooth(t, 0, S.dur)), (0, 0, 1.62)), 38)


# ---------------------------------------------------------------- 14 the answer
@B.shot("s24", "cycles", 32)
def s24(S):
    night(1.0, .9)
    meadow(S, puddle=False)
    on = S.cue("thin") - .40                              # the bolt first, then the air along it heats: cause before effect
    b = meadow_bolt(S, lambda t: .08 + .22 * B.smooth(t, on, on + .45) if t >= on else 0.0, r=.022, lamp=.5, halo=.8)
    h = lambda t: B.smooth(t, on + .30, S.cue("line") + .55)
    Q, ax = air_round(S, b, .165, 1.25, (.12, 5.2), front=.75)
    z = meadow_z(*MHIT) + .06                             # the thin line itself: beads one above the other
    while z < 5.2:
        p = at_height(b.P, z)
        Q.append(Vector((p.x + (.062 if len(Q) % 2 else -.062), p.y - .02, z)))     # hugging the bolt on both sides
        ax.append((p.x, p.y, z))
        z += .060
    beads(S, Q, ax, sizes(len(Q), .036), air_mat("AirB", (.05, .22, .75), emit=.07), heat=lambda t: 1.25 * h(t), spread_heat=.27, jitter=.030, sub=3)
    rain(S, b.P, 900, 3, (-3.4, 3.6), (1.8, 8), 6.2, speed=1.1, size=(.0030, .0052), stretch=13, light=.16, sub=2)
    for i in range(4):
        p = at_height(b.P, .5 + i * 1.1)
        B.track(B.point(f"W{i}", (p.x, p.y - .12, p.z), 0, .15, (1, .42, .10)).data, "energy", lambda t: 30 * h(t), S)
    B.area("Key", (-3, -4, 3.5), (0, .6, 1.2), 130, 1.5, (.80, .88, 1))
    bloom(S, .5, .35, 1.2)
    cam(S, lambda t: (B.lerp((-.7, -3.6, .85), (-.35, -2.9, .95), B.smooth(t, 0, S.dur)), (.08, .6, 1.25)), 32, 3.5, lambda t: (*MHIT, 1.1))


@B.shot("s25", "cycles", 40)
def s25(S):
    night(1.0, .9)
    meadow(S, puddle=False)
    t0 = S.cue("bursts") - .10
    b = meadow_bolt(S, lambda t: .30 + .70 * B.smooth(t, 0, t0 + .1), r=.022, lamp=.5, halo=.8)
    Q, ax = air_round(S, b, .165, 1.25, (.12, 5.2), front=.75)
    R = lambda t: .10 + .24 * B.clamp(t / t0) ** 1.3 if t < t0 else .34 + .80 * B.clamp((t - t0) / 1.0) ** .7
    beads(S, Q, ax, sizes(len(Q), .036), air_mat("AirB", (.05, .22, .75), emit=.07), R=R, heat=lambda t: 1.3 + 1.7 * B.smooth(t, 0, t0), spread_heat=lambda t: .27 + .15 * B.smooth(t, 0, t0), core=.14, squeeze=.22, sub=2, swell=.2, thick=.5)
    shell(S, b.P, R, lambda t: .9 * B.smooth(t, t0, t0 + .12), edge=7.5)
    front(S, MHIT, R, lambda t: 1.0 * B.smooth(t, t0, t0 + .12), meadow_z, height=.22)
    rain(S, b.P, 700, 3, (-3, 3), (-1.5, 6), 5.0, speed=.5, size=(.005, .008), stretch=3, light=.12, R=R)
    B.track(B.point("Hot", (MHIT[0], MHIT[1] - .2, 1.1), 0, .3, (1, .45, .1)).data, "energy", lambda t: 40 * B.smooth(t, 0, t0 + .3), S)
    bloom(S, .55, .35, 2.0)
    cam(S, lambda t: (B.lerp((-.55, -3.3, 1.0), (-.75, -5.0, 1.15), B.out(t, t0 - .3, S.dur + .3, 2)), (.06, .6, 1.45)), 33)


if __name__ == "__main__":
    B.main(os.path.dirname(os.path.abspath(__file__)))
