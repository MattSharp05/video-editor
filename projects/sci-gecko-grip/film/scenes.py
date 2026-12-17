"""sci-gecko-grip, shot by shot. 1 unit = about 2 cm in the gecko worlds; each micro world states its own."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../../lab/blender-science-run")]
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import bsci as B
import gecko as G
import kit as K
from bsci import lerp, out, shot, smooth


def ry(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Y")


def hanging(S, glow=.9, sway=lambda t: 0, flail=lambda t: 0, curl=lambda t: 0):
    """The gecko on one toe at the origin, swaying about it."""
    g = G.Gecko(glow=glow)
    keys = {}
    for f in (-1, 0, 1):
        P = g.hang_pose(flail=f)
        keys[f] = (P, g.hang_root(P)[0])
    toe = G.TOES["HR"][1]

    def blend(t):
        f = max(-.999, min(.999, flail(t)))
        a, b = (0, 1) if f >= 0 else (0, -1)
        k = abs(f)
        (P, R), (Q, T) = keys[a], keys[b]
        return {n: P[n].lerp(Q[n], k) for n in P}, R.lerp(T, k)

    def pose(t):
        P, _ = blend(t)
        g.spin(P, toe, Matrix.Rotation(math.radians(-sway(t)), 3, "Y"))
        c = curl(t)
        if c:
            g.spin(P, toe, Matrix.Rotation(math.radians(c), 3, "X"))
        return P

    g.animate(S, pose, lambda t: ry(sway(t)) @ blend(t)[1])
    return g


@shot("s01", "cycles", 32)
def s01(S):
    K.window(S)
    K.drops(70, keep=lambda x, z: abs(x) > 1.0 or z > .5)
    hanging(S, 1.7, sway=lambda t: 5 * math.sin(t * 2.6 + .6) * math.exp(-.25 * t), flail=lambda t: .8 * math.sin(t * 5.2))
    K.halo("Halo", (0, .012, .02), .75, .35)
    p = B.point("ToeGlow", (0, .35, .05), 6, .1, K.GOLD)
    p.visible_glossy = False
    z = lambda t: smooth(t, .1, 2.7)
    B.camera(lambda t: ((lerp(1.5, .5, z(t)), lerp(6.4, 11.6, z(t)), lerp(-2.4, -4.0, z(t))), (lerp(.1, -.1, z(t)), 0, lerp(-1.15, -2.6, z(t)))), S, 50, fstop=.1, focus=lambda t: (0, -.2, -1.5))


def micro(S, top=(.030, .016, .045), low=(.008, .020, .030), k=1.0, target=(0, -1, 0), r=10.0):
    B.world(low, .6, top=top)
    K.micro_light(target, r, k)


@shot("s08", "cycles", 32)
def s08(S):
    micro(S, target=(0, 0, 9))
    k = K.keratin()
    tm, _ = K.grip_mat("Tip", K.keratin("TipK", (.62, .40, .34), (.80, .58, .46)), .04, 0)
    st = lambda t: dict(base=(0, 0, 0), d0=(0, 0, 1), crown=(0, .5 + .1 * math.sin(t * 1.6), 10.2), d1=(.04 * math.sin(t * 1.3), .16, 1))
    K.Hair(n=(12, 6, 6), spread=2.5, length=3.8, tip=.21).build(S, st, k, tm)
    for i, (x, y) in enumerate(((-4.2, -3.5), (-6.5, 2.5), (-8.5, -6), (-9.5, 5.5), (-5, 6.5), (-12, 0), (-4.5, -8), (-13, -8))):
        h = K.Hair(f"Bg{i}", n=(9, 5, 4), seed=9 + i, spread=2.2, length=3.6, sides=(8, 4), tip=.17)
        h.build(S, lambda t: dict(base=(x, y, 0), d0=(0, 0, 1), crown=(x, y + .6, 9.2 + i % 3), d1=(0, .2, 1)), k, tm, False)
    z = lambda t: smooth(t, -2.6, 2.4)
    B.camera(lambda t: ((lerp(6.0, 5.6, z(t)), lerp(-2.6, 4.6, z(t)), lerp(5.5, 19.5, z(t))), (0, lerp(0, .9, z(t)), lerp(7.2, 13.0, z(t)))), S, 45, fstop=.10, focus=lambda t: (0, .6, lerp(7.2, 13.8, z(t))))


@shot("s09", "cycles", 32)
def s09(S):
    micro(S, target=(0, -1, 0))
    k = K.keratin()
    tm, _ = K.grip_mat("Tip", K.keratin("TipK", (.62, .40, .34), (.80, .58, .46)), .05, 2.2)
    h = K.Hair(n=(12, 6, 6), spread=1.9, length=3.2, tip=.19)
    q = h.order * .75 + (np.abs(h.l3[..., 2].ravel()) / 2) * .35
    d = np.array([0, math.sin(math.radians(21)), math.cos(math.radians(21))])
    def st(t):
        a = smooth(t, 0, 1.7)
        C = np.array([0, lerp(-5.4, -1.75, a), lerp(-2.6, -1.9, a)])
        return dict(base=C - 10.5 * d, d0=d, crown=C, d1=unit3(0, .85, 1), wall=True, c=np.clip((t - 1.05 - q) / .26, 0, 1) ** 2)
    h.build(S, st, k, tm)
    K.slab(2.6)
    z = lambda t: smooth(t, 0, 3.4)
    K.shift(B.camera(lambda t: ((lerp(15, 11.5, z(t)), -.15, lerp(.4, .8, z(t))), (0, -.15, lerp(-1.4, -.4, z(t)))), S, 50, fstop=.05, focus=lambda t: (.9, -.5, 0)), -.13)


@shot("s07", "cycles", 32)
def s07(S):
    """The dive. 1 unit = 1 mm; the hairs are the s08 hair at its true relative length."""
    B.world((.008, .020, .030), .6, top=(.030, .016, .045))
    quiet = K.quiet
    quiet(B.area("Key", (7, 9, 9), (0, 0, 0), 2100, 1.6, (1, .80, .62)), B.area("Fill", (-9, 9, -6), (0, 0, 0), 420, 8, (.5, .72, 1)),
          B.area("RimA", (-8, 1.5, 5), (0, .6, 0), 900, .6, (1, .74, .5), size_y=8), B.area("RimB", (8, 1.2, -6), (0, .6, 0), 600, .6, (.45, .72, 1), size_y=8))
    K.hero_toe(B.mat("ToeSkin", (.30, .15, .20), .55, sss=.2, sss_scale=.1, fast_sss=True, noise=(1.2, (.44, .25, .27), .8), bump=(26, .35), sheen=.4))
    k = K.keratin("K", (.50, .20, .24), (.78, .42, .36))
    tm = K.keratin("TipK", (.90, .56, .46), (.98, .74, .60))
    vs = K.small_hairs(S, k, tm, 4, (6, 4, 3), spread=.95, tip=.20)
    F = np.array((.25, 0, .4))
    zz = np.linspace(.4, 1.2, 400)                                              # the middle of a hairy band
    F[2] = zz[np.argmin(np.abs(K.toe_height(np.full(400, F[0]), zz)[1] - .62))]
    F[1] = K.toe_height(F[0:1], F[2:3])[0][0] + .10
    P, R, sc = K.toe_hairs(240000, 0, 0, 3.2, 5.5, 1)
    K.scatter("Dense", P, R, sc * .0105, vs)
    lo = K.toe_hairs(26000, 0, 0, 3.2, 5.5, 2)                              # the other toes of the same foot, softer
    vs2 = [B.link(o.copy()) for o in vs]
    sp = K.scatter("Sparse", lo[0], lo[1], lo[2] * .020, vs2)["ob"]
    toe = bpy.data.objects["HeroToe"]
    C = Vector((0, -1.1, -9.2))
    for i, an in enumerate((-74, -37, 37, 74)):
        Mx = Matrix.Translation(C) @ ry(an) @ Matrix.Translation(-C + Vector((0, -.9, 0)))
        for o in (toe, sp) if i else (toe,):
            c = B.link(o.copy())
            c.matrix_world = Mx
        if i == 0:
            sp.matrix_world = Mx
    pm = B.prim("uv_sphere", "Palm", toe.data.materials[0], tuple(C + Vector((0, -.7, 0))), segments=96, ring_count=48, radius=1)
    pm.scale = (5.6, 1.5, 5.2)
    z = lambda t: .345 * smooth(t, -.5, 1.9) + .62 * smooth(t, 1.65, 3.7) + .035 * t / S.dur
    d = lambda t: 25 * (.40 / 25) ** z(t)
    v = lambda t: Vector(lerp((.10, 1, .12), (.66, .40, -.62), smooth(t, 1.5, 3.7))).normalized()
    ctr = lambda t: lerp((0, .6, -.2), tuple(F + np.array((0, .02, .03))), min(1, z(t) * 2.2) ** .7)
    cam = B.camera(lambda t: (tuple(Vector(ctr(t)) + v(t) * d(t)), ctr(t)), S, 50, fstop=1, focus=ctr)
    cam.data.clip_start = .004
    B.track(cam.data.dof, "aperture_fstop", lambda t: .050 * 26 / d(t), S)


def climb(S, f, glow=1.7, root=lambda t: Matrix(), edit=None):
    g = G.Gecko(glow=glow)
    def pose(t):
        P = g.source(f(t))
        if edit:
            edit(g, P, t)
        return P
    g.animate(S, pose, root)
    return g


def foot_at(g, limb, f):
    M = g.fk(g.source(f))
    return g.at(M, G.TOES[limb][2])


def ramp(sock, fn, S):
    B.track(sock, "default_value", fn, S)


@shot("s02", "cycles", 32)
def s02(S):
    K.window(S, frame=False)
    c = S.cue("let")
    cu = lambda t: 5 * smooth(t, .5, .9) * (1 - smooth(t, 1.0, 1.25)) + 11 * smooth(t, c - .1, S.dur + .15)
    hanging(S, 1.6, sway=lambda t: 2.2 * math.sin((t + 3.07) * 2.6 + .6), flail=lambda t: .8 * math.sin((t + 3.07) * 5.2), curl=cu)
    k, _ = K.halo("Halo", (0, .012, .02), .75, .4)
    ramp(k, lambda t: .4 * (1 - .2 * smooth(t, c, S.dur)), S)
    z = lambda t: smooth(t, 0, S.dur)
    B.camera(lambda t: ((lerp(.9, 2.6, z(t)), lerp(4.1, 2.9, z(t)), lerp(-.7, -.15, z(t))), (lerp(.05, .05, z(t)), -.1, lerp(-.55, -.12, z(t)))), S, 50, fstop=.16, focus=lambda t: (0, 0, .05))


def lab(S, k=1.0):
    """A calm teal studio behind a pane, for the two wrong answers. Seen from the gecko's side (-y)."""
    B.world((.02, .05, .06), .6, top=(.03, .08, .10))
    K.backdrop(26, (.006, .030, .036), (.018, .085, .095))
    K.quiet(B.area("Key", (-5, -8, 7), (0, 0, 0), 900 * k, 2.4, (1, .85, .68)), B.area("Fill", (7, -7, -3), (0, 0, 0), 170 * k, 6, (.5, .78, 1)),
            B.area("Rim", (6, 4, 5), (0, -.5, 0), 900 * k, 1, (.5, .85, 1), size_y=7), B.area("Rim2", (-6, 4, -2), (0, -.5, 0), 500 * k, 1, (1, .75, .5), size_y=7))


@shot("s03", "cycles", 32)
def s03(S):
    lab(S)
    K.slab_pane()
    white = B.mat("Bottle", (.86, .84, .78), .32, coat=.4, sss=.2, sss_scale=.2, fast_sss=True)
    cap = B.mat("Cap", (.85, .22, .03), .35, coat=.4)
    glue = B.mat("Glue", (.93, .92, .86), .12, coat=1, sss=.5, sss_scale=.15, fast_sss=True)
    K.pane_edges(-2.3, 2.3, -2.9, 2.5)
    b = K.lathe("Bottle", [(.01, -3.6), (1.0, -3.6), (1.16, -3.45), (1.18, -1.2), (1.05, -.75), (.62, -.42), (.5, -.3), (.5, -.1)], white)
    n = K.lathe("Nozzle", [(.62, -.32), (.64, -.12), (.56, -.02), (.34, .25), (.2, .95), (.13, 1.1), (.07, 1.1)], cap)
    lb = K.lathe("Label", [(1.185, -3.1), (1.19, -3.1), (1.2, -1.6), (1.185, -1.6)], B.mat("Label", (.05, .30, .42), .5))
    e = B.empty("Bot")
    for o in (b, n, lb):
        o.parent = e
    e.rotation_euler = (math.radians(-42), math.radians(-40), 0)
    e.scale = (.8, .8, .8)
    B.track(e, "location", lambda t: (lerp(.55, .38, out(t, 0, .5)), lerp(-1.5, -.82, out(t, 0, .5)), lerp(-.5, .28, out(t, 0, .5))), S)
    # the blob grows where the nozzle meets the glass, then runs down
    u, v = np.meshgrid(np.linspace(0, math.tau, 48, endpoint=False), np.linspace(0, 1, 24))
    def blob(t):
        g = smooth(t, .15, .9)
        run = 1.25 * smooth(t, .45, 2.4)
        rr = np.sqrt(1 - v ** 2)
        x, z0, y = .62 * g * rr * np.cos(u), .62 * g * rr * np.sin(u), -.34 * g * v
        dn = np.clip(-np.sin(u) * 2.2, 0, 1) ** 2 * (3 - 2 * np.clip(-np.sin(u) * 2.2, 0, 1)) * np.clip(rr * 3, 0, 1)      # the lower rim travels, round end and all
        x = x * (1 - .42 * dn * min(1, run * 1.5))
        return np.stack([x - .1, y - .005, z0 - run * dn + .72], -1).reshape(-1, 3)
    i = np.arange(24 * 48).reshape(24, 48)
    j = np.roll(i, -1, 1)
    ob = K.np_mesh("Blob", blob(1), np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4), glue)
    K.cache(ob, blob, S)
    K.cross(S, S.cue("not"), tuple(Vector((.25, -.8, -.75)).lerp(Vector((-2.0, -12.0, 1.2)), .30)), .62)
    B.camera(lambda t: ((lerp(-2.4, -2.0, smooth(t, 0, 2.3)), -12, 1.2), (-.1, -.8, -.1)), S, 50, fstop=.12, focus=lambda t: (-.3, -1.2, 0))


@shot("s04", "cycles", 32)
def s04(S):
    K.window(S, frame=False)
    g = climb(S, lambda t: lerp(41.0, 47.5, smooth(t, .05, 1.35)), 1.2)
    q = [foot_at(g, "HR", x) for x in np.linspace(40, 48, 33)]
    def h(t):
        x = lerp(41.0, 47.5, smooth(t, .05, 1.35))
        i = min(31, int((x - 40) * 4))
        return q[i].lerp(q[i + 1], (x - 40) * 4 - i)
    B.camera(lambda t: (tuple(h(t) + Vector((.55, 2.15, -.35))), tuple(h(t) + Vector((-.06, 0, -.10)))), S, 50, fstop=.30, focus=lambda t: tuple(h(t)))


def vac(S, fall):
    """A suction cup on a pane inside the jar; it drops at second `fall`."""
    lab(S)
    B.mesh("Pane", [(-1.85, 0, -5), (1.85, 0, -5), (1.85, 0, 2.75), (-1.85, 0, 2.75)], [(0, 1, 2, 3)], K.glass_mat(gloss=.05, tint=(.86, .97, .98)))
    K.pane_edges(-1.85, 1.85, -5, 2.75)
    cp = K.cup(B.mat("Rubber", **K.RUBBER))
    def loc(t):
        d = max(0, t - fall)
        return (-.72 - .5 * d, -.02 - .9 * min(1, d * 2.2) - .6 * d, 1.75 - 9 * d * d)
    cp.scale = (.74, .74, .74)
    cp.visible_glossy = False
    B.track(cp, "location", loc, S)
    B.track(cp, "rotation_euler", lambda t: (-3.2 * max(0, t - fall), -.8 * max(0, t - fall), 0), S)
    return cp


def arm(S, at=(.40, -.35), glow=0.0, scale=3.1, stretch=2.4):
    """One foot flat on the glass, its arm leaving the frame at the lower right."""
    g = G.Gecko(glow=glow, eps=.09)
    g.crop("upper_arm.R")
    P = g.source(24)
    M = g.fk(P)
    h = g.at(M, G.TOES["HR"][2])
    w = g.at(M, "upper_arm.R")
    a = math.degrees(math.atan2(w.x - h.x, -(w.z - h.z)))
    R = Matrix.Translation((at[0], 0, at[1])) @ Matrix.Scale(scale, 4) @ ry(a) @ Matrix.Translation((-h.x, 0, -h.z))
    g.animate(S, lambda t: P, lambda t: R)
    bpy.context.scene.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = g.mesh.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    me.transform(ev.matrix_world)
    z0 = at[1] - .22 * scale
    for v in me.vertices:
        d = z0 - v.co.z
        if d > 0:
            v.co.z = z0 - d - (stretch - 1) * max(0, d - .25)
            v.co.y -= .5 * max(0, d - .3)
    ob = B.link(bpy.data.objects.new("Arm", me))
    p = Vector((at[0], 0, at[1]))
    ob.matrix_world = Matrix.Translation(p) @ ry(-66) @ Matrix.Translation(-p)
    g.mesh.hide_render = True
    ob.visible_glossy = False
    return g


@shot("s05", "cycles", 32)
def s05(S):
    lab(S)
    K.slab_pane()
    cp = K.cup(B.mat("Rubber", **K.RUBBER))
    K.pane_edges(-2.4, 2.4, -2.9, 2.7)
    a = lambda t: out(t, 0, .22)
    B.track(cp, "location", lambda t: (0, lerp(-2.2, -.02, a(t)), .25), S)
    B.track(cp, "scale", lambda t: 1.25 * (1 - .28 * math.exp(-9 * max(0, t - .16)) * math.cos(26 * max(0, t - .16)) * (t > .16)), S, index=1)
    for i in (0, 2):
        B.track(cp, "scale", lambda t: 1.25 * (1 + .10 * math.exp(-9 * max(0, t - .16)) * math.cos(26 * max(0, t - .16)) * (t > .16)), S, index=i)
    K.cross(S, S.cue("suction") + .1, tuple(Vector((.9, -.6, -1.0)).lerp(Vector((6.2, -7.6, 1.9)), .30)), .62)
    B.camera(lambda t: ((lerp(6.5, 6.2, smooth(t, 0, 1.6)), -7.6, 1.9), (0, -.5, -.1)), S, 50, fstop=.12, focus=lambda t: (0, -1, .1))


@shot("s06", "cycles", 32)
def s06(S):
    f = S.cue("foot") - .25
    vac(S, f)
    g = arm(S, glow=0)
    h = S.cue("holds")
    ramp(g.glow, lambda t: 1.3 + .7 * smooth(t, h - .25, h + .2), S)
    k, _ = K.halo("Halo", (.25, .03, -.3), 2.2, 0)
    ramp(k, lambda t: .18 + .25 * smooth(t, h - .25, h + .2), S)
    # air: pale dots that stream up and out
    m = B.emission("Air", (.55, .9, 1), 1.6)
    rnd = random.Random(4)
    a0 = S.cue("away") - .25
    for i in range(150):
        o = B.prim("ico_sphere", "Air", m, (0, 0, 0), subdivisions=2, radius=rnd.uniform(.028, .05))
        p = Vector((rnd.uniform(-2.2, 2.2), rnd.uniform(-2.8, -.25), rnd.uniform(-2.6, 3.2)))
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * .4
        go = a0 + rnd.uniform(0, .35) + (3.2 - p.z) * .045
        def lo(t, p=p, v=v, go=go, i=i):
            d = max(0, t - go)
            q = p + v * math.sin(t * 2 + i) * .5
            zz = q.z + 7 * d * d
            k = smooth(zz, 1.2, 3.9)                                              # funnels into the pipe
            return (q.x * (1 - .93 * k), lerp(q.y, -.5, k), zz)
        o.visible_glossy = False
        B.track(o, "location", lo, S)
    dome = K.rim_glass("Dome")
    K.lathe("Jar", [(2.12, -7), (2.12, 1.9)] + [(.5 + 1.62 * math.cos(a * math.pi / 48), 1.9 + 2.0 * math.sin(a * math.pi / 48)) for a in range(1, 24)] + [(.42, 3.93), (.36, 4.0), (.34, 4.1), (.34, 9)], dome, 128).location = (0, -.5, 0)
    K.lathe("Collar", [(.36, 3.95), (.52, 3.95), (.52, 4.2), (.36, 4.2)], B.mat("Brass", (.5, .55, .58), .25, metal=1), 64).location = (0, -.5, 0)
    B.camera(lambda t: ((lerp(-1.9, -1.1, smooth(t, 0, 2.4)), -11.6, 1.7), (.0, -.3, .6)), S, 50, fstop=.2, focus=lambda t: (.4, -.3, 0))


@shot("s10", "cycles", 32)
def s10(S):
    """Closer still: beads stand for the stuff the tip and the glass are made of."""
    micro(S, target=(0, 0, 0), k=.55)
    tipm = B.mat("BeadTip", (.48, .16, .20), .3, coat=.5, sss=.2, sss_scale=.1, fast_sss=True)
    glm = B.mat("BeadGlass", (.06, .42, .48), .12, coat=.8, emit=(.04, .4, .46), emit_strength=.12)
    pull = S.cue("pull")
    snap = lambda t: out(t, pull - .05, pull + .18)
    gap = lambda t: lerp(2.6, 1.05, smooth(t, 0, .9)) - .50 * snap(t)
    L, R = B.empty("L"), B.empty("R")
    rg = np.random.default_rng(2)
    bead = {}
    for nm, m in (("T", tipm), ("G", glm)):
        o = B.prim("uv_sphere", nm, m, (0, 0, -90), segments=40, ring_count=24, radius=.53)
        bead[nm] = o.data
    for ix in range(-4, 2):
        for iz in range(-6, 7):
            for iy in range(5):
                for nm, par, sg in (("T", L, -1), ("G", R, 1)):
                    o = B.link(bpy.data.objects.new(nm, bead[nm]))
                    o.parent = par
                    z = iz * .98 + (iy % 2) * .49
                    bend = .035 * z * z if nm == "T" else 0
                    p = Vector((ix * .98 + (iy % 2) * .49, sg * (.53 + iy * .84 + bend), z))
                    if iy < 2:
                        ph = rg.random() * 6
                        B.track(o, "location", lambda t, p=p, ph=ph, sg=sg, iy=iy: tuple(p + Vector((.02 * math.sin(t * 9 + ph), -sg * (.10 * smooth(t, .9, pull) + .06 * snap(t)) * (1 - iy * .6) * (abs(p.z) < 4.2) + .02 * math.sin(t * 11 + ph * 2), .02 * math.sin(t * 8 + ph * 3)))), S, step=2)
                    else:
                        o.location = p
                if iy == 0 and abs(iz) < 5:
                    g = B.prim("uv_sphere", "Spark", B.emission("Pull", K.GOLD, 3.2), (0, 0, 0), segments=20, ring_count=12, radius=1)
                    z = iz * .98
                    nrm = 1 / (1 + .10 * z * z)
                    B.track(g, "location", lambda t, z=z, ix=ix: (ix * .98, .035 * z * z * -.5, z), S)
                    flick = rg.random() * 6
                    B.track(g, "scale", lambda t, n=nrm, q=flick: (lambda a: (a * .10, a * .40, a * .10))(max(.001, n * (.30 * smooth(t, .9, pull - .1) * (1 + .5 * math.sin(t * 17 + q)) + (.72 + .16 * math.sin(t * 19 + q)) * snap(t)))), S, step=2)
    B.track(L, "location", lambda t: (0, -gap(t) / 2, 0), S)
    B.track(R, "location", lambda t: (0, gap(t) / 2, 0), S)
    pl = B.point("PullGlow", (1.4, 0, 0), 0, .4, K.GOLD)
    pl.visible_glossy = False
    B.track(pl.data, "energy", lambda t: 260 * snap(t) + 60 * smooth(t, .9, pull), S)
    B.camera(lambda t: ((lerp(17, 13, smooth(t, 0, 3.3)), lerp(-1.5, 0, smooth(t, 0, 3.3)), lerp(3.4, 2.4, smooth(t, 0, 3.3))), (0, 0, -.2)), S, 50, fstop=.06, focus=lambda t: (1.2, 0, 0))


TIPK = ("TipK", (.36, .19, .20), (.52, .31, .29))


@shot("s11", "cycles", 32)
def s11(S):
    micro(S)
    k = K.keratin()
    tm, _ = K.grip_mat("Tip", K.keratin(*TIPK), .05, 5)
    h = K.Hair(n=(12, 6, 6), spread=1.9, length=3.2, tip=.19)
    c = np.zeros(h.N)
    x = h.lines(dict(base=(0, -9, -7), d0=(0, .5, 1), crown=(0, -4.2, -1.2), d1=(0, 1, .55)))[4]
    i = int(np.argmax(x[:, 0] * 1.0 + x[:, 1] * .8 - np.abs(x[:, 2]) * .5))
    c[i] = 1
    h.build(S, lambda t: dict(base=(0, -9, -7.5), d0=(0, .5, 1), crown=(0, -4.25 - .05 * math.sin(t * 3), -1.2), d1=(0, 1, .55), c=c), k, tm)
    K.slab(2.6)
    p = (float(x[i, 0]), 0, float(x[i, 2]))
    K.edge_halo("H", (2.7, 0, p[2]), .9, .9)
    z = lambda t: smooth(t, -.1, 1.75)
    K.shift(B.camera(lambda t: ((lerp(6.5, 17, z(t)), -.1, p[2] + .5), (0, -.1, lerp(p[2], -.4, z(t)))), S, 50, fstop=.12, focus=lambda t: p), -.10)


@shot("s12", "cycles", 32)
def s12(S):
    K.window(S, frame="V")
    K.drops(60, keep=lambda x, z: abs(x) > 1.3)
    f = S.cue("four")
    g = climb(S, lambda t: 18 + .2 * math.sin(t * 2), 0)
    dz = Matrix.Translation((0, 0, 0))
    ramp(g.glow, lambda t: 1.9 * smooth(t, f - .1, f + .45), S)
    for i, L in enumerate(("HR", "HL", "FR", "FL")):
        h = foot_at(g, L, 18)
        k, _ = K.halo("H" + L, (h.x, .012 + .004 * i, h.z), .95, 0)
        ramp(k, lambda t, i=i: .42 * smooth(t, f - .1 + i * .09, f + .2 + i * .09) + .30 * smooth(t, S.cue("billion"), S.cue("add")) + .05 * math.sin(t * 5 + i), S)
    z = lambda t: smooth(t, 0, 3)
    B.camera(lambda t: ((lerp(.9, -.3, z(t)), lerp(7.6, 10.2, z(t)), lerp(.2, -.2, z(t))), (0, 0, lerp(1.7, 1.15, z(t)))), S, 50, fstop=.12, focus=lambda t: (0, -.2, 1.5))


def pressing(S, st, glow=2.2, **kw):
    micro(S)
    k = K.keratin()
    tm, gl = K.grip_mat("Tip", K.keratin(*TIPK), .05, glow)
    h = K.Hair(n=(12, 6, 6), spread=1.9, length=3.2, tip=.19)
    h.build(S, st(h), k, tm)
    K.slab(2.6)
    return h


def press_state(h, a, sl, t):
    """a: pressed against the glass, splayed, a few tips touching. sl: slid down, every tip flat."""
    few = (h.order < .012).astype(float)
    q = h.order * .55
    c = np.maximum(few * B.clamp((a - .85) / .15), np.clip((sl - q * .9) / .25, 0, 1))
    g = np.array([0, math.sin(math.radians(22)), math.cos(math.radians(22))])
    C1 = np.array([0, -1.75, -2.0])
    crown = lerp((0, lerp(-5.0, -3.35, a), 1.2), tuple(C1), sl)
    base = lerp((0, lerp(-13, -11.2, a), -3.4), tuple(C1 - 10.5 * g), sl)
    d1 = unit3(0, 1, lerp(.12, 1.15, sl))
    return dict(base=base, d0=(0, 1, lerp(.5, 1, sl)), crown=crown, d1=d1, c=c, wall="stop")


@shot("s13", "cycles", 32)
def s13(S):
    e = S.cue("enough")
    a = lambda t: smooth(t, .12, .5) - .55 * smooth(t, .72, .95) + .55 * smooth(t, 1.0, 1.22) - .30 * smooth(t, 1.4, 1.6) + .30 * smooth(t, 1.65, 1.85)   # it tries three times
    pressing(S, lambda h: (lambda t: press_state(h, a(t), 0, t)))
    k, _ = K.edge_halo("H", (2.7, 0, 1.4), 1.3, 0)
    ramp(k, lambda t: .22 * B.clamp((a(t) - .85) / .15), S)
    K.shift(B.camera(lambda t: ((lerp(13, 11.8, smooth(t, 0, 2.1)), -.1, 1.2), (0, -.1, .4)), S, 50, fstop=.05, focus=lambda t: (.9, -.6, 0)), -.13)


@shot("s14", "cycles", 32)
def s14(S):
    s = S.cue("slide")
    sl = lambda t: smooth(t, s - .1, s + .6)
    pressing(S, lambda h: (lambda t: press_state(h, 1, sl(t), t)), 2.6)
    k, o = K.edge_halo("H", (2.7, 0, 0), 1.5, 0)
    ramp(k, lambda t: .05 + .35 * sl(t), S)
    B.track(o, "location", lambda t: (2.7, 0, lerp(1.4, -.2, sl(t))), S)
    K.shift(B.camera(lambda t: ((lerp(11.8, 10.2, smooth(t, 0, 1.8)), -.1, 1.2), (0, -.1, lerp(.4, -.6, sl(t)))), S, 50, fstop=.05, focus=lambda t: (.9, -.6, 0)), -.13)


@shot("s15", "cycles", 32)
def s15(S):
    """Thousands of hairs seen through the glass, lighting in a wave as they slide flat."""
    B.world((.02, .045, .065), .9, top=(.06, .035, .085))
    K.quiet(B.area("Key", (-34, 40, -26), (0, 0, 0), 60000, 14, (1, .80, .62)), B.area("Rim", (40, 8, -20), (0, -4, 0), 16000, 6, (.45, .72, 1), size_y=50))
    k0, t0 = K.keratin(), K.keratin(*TIPK)
    k, tm = K.lit_mat("KL", k0, .03, (1, .34, .16)), K.lit_mat("TL", t0, .48, (1, .52, .11))
    vs = K.small_hairs(S, k, tm, 4, (8, 5, 3), lean=.5, spread=1.25, tip=.23)
    rg = np.random.default_rng(1)
    gx, gz = np.meshgrid(np.arange(-34, 34, 1.15), np.arange(-42, 70, 1.15))
    n = gx.size
    P = np.stack([gx.ravel() + (np.round(gz.ravel() / 1.15) % 2) * .57 + rg.normal(0, .14, n), np.full(n, -4.9) + rg.normal(0, .08, n), gz.ravel() + rg.normal(0, .14, n)], -1)
    rot = np.stack([np.radians(-52 + rg.normal(0, 4, n)), rg.normal(0, .08, n), rg.normal(0, .15, n)], -1)
    q = (P[:, 2] + 42) / 112 + .10 * np.sin(P[:, 0] * .13) + rg.normal(0, .035, n)
    f = K.scatter("Field", P, rot, .5 + rg.normal(0, .02, n), vs, front=q, slide=(0, 1.8, -2.6), bend=18)
    ramp(f["front"], lambda t: lerp(.20, .74, B.clamp((t + .05) / 1.75)), S)
    B.mesh("Pane", [(-200, .9, -200), (200, .9, -200), (200, .9, 200), (-200, .9, 200)], [(0, 1, 2, 3)], K.glass_mat(gloss=.02))
    K.glint(1.0, ((-16, 5), (-8, 1.6), (14, 7)), .05)
    # the toe's own skin behind the hairs, in soft ridges: without it the hairs read as cut flowers
    u, w = np.meshgrid(np.linspace(-60, 60, 121), np.linspace(-60, 100, 641))
    V = np.stack([u, -3.5 + .75 * np.sin(w * .62 + .25 * np.sin(u * .11)) + .12 * np.sin(u * .9) * np.sin(w * 1.7), w], -1).reshape(-1, 3)
    i = np.arange(641 * 121).reshape(641, 121)
    K.np_mesh("Skin", V, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), K.keratin("SkinK", (.46, .17, .16), (.62, .27, .23)))
    z = lambda t: smooth(t, 0, 2)
    B.camera(lambda t: ((lerp(5, 9, z(t)), lerp(17, 30, z(t)), lerp(-2, -4, z(t))), (0, 0, lerp(-3, -1, z(t)))), S, 42, fstop=.06, focus=lambda t: (0, 0, lerp(-6, 0, z(t))))


@shot("s16", "cycles", 32)
def s16(S):
    """From the gecko's own side: it looks down at the foot that will not come off."""
    B.world((.05, .035, .03), .6, top=(.03, .03, .05))
    K.backdrop(30, (.05, .022, .012), (.10, .055, .03))
    K.bokeh(14, 24, (((1, .62, .28), 4), ((1, .8, .5), 3)), (-14, 14, -12, 16), seed=8)
    B.mesh("Pane", [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [(0, 1, 2, 3)], K.glass_mat(gloss=.02))
    K.glint(.05, ((-.9, .55), (-.1, .16), (2.6, .8)), .011, (1, .85, .7))
    K.drops(60, 12, (-3, 4, 0, 5), keep=lambda x, z: x > 1.2)
    s = S.cue("step")
    look = lambda t: smooth(t, .25, .8)
    tug = lambda t: math.sin(t * 13) * math.exp(-((t - 1.75) / .45) ** 2)
    def edit(g, P, t):
        g.spin(P, "head.001", Matrix.Rotation(math.radians(34 * look(t) + 2.5 * tug(t)), 3, "Y") @ Matrix.Rotation(math.radians(-7 * look(t)), 3, "X"))
        g.spin(P, "upper_arm.R", Matrix.Rotation(math.radians(3 * tug(t)), 3, "Z"))
        g.spin(P, "Tail.001", Matrix.Rotation(math.radians(9 * math.sin(t * 4)), 3, "Y"))
    g = climb(S, lambda t: 18, 2.4, edit=edit)  # 18: all four feet flat; 24 has the hind foot mid-step
    for i, L in enumerate(G.LIMB):
        h = foot_at(g, L, 18)
        K.halo("H" + L, (h.x, .02 + .004 * i, h.z), .8, .5)
    K.quiet(B.area("Key", (-4, -7, 7), (0, 0, 2), 900, 1.6, (1, .84, .66)), B.area("Fill", (6, -6, 0), (0, 0, 2), 120, 5, (.5, .72, 1)),
            B.area("Rim", (5, 2.5, 6), (0, -.4, 2), 700, .8, (.5, .78, 1), size_y=5), B.area("Rim2", (-5, 2.5, 1), (0, -.4, 2), 600, .8, (1, .7, .42), size_y=5))
    z = lambda t: smooth(t, 0, 2.6)
    B.camera(lambda t: ((lerp(2.5, 2.9, z(t)), lerp(-6.6, -5.4, z(t)), lerp(3.6, 3.7, z(t))), (lerp(.08, .2, z(t)), -.3, lerp(2.0, 2.2, z(t)))), S, 50, fstop=.16, focus=lambda t: (.35, -.5, 2.6))


# ---------- tilting one hair ----------
A0 = Vector((0, 0, .9))


def tilt_state(h, th, t):
    d = np.array([0, math.sin(th), math.cos(th)])
    a = np.array(A0)
    if not hasattr(h, "goal"):
        r = math.radians(16)
        d0 = np.array([0, math.sin(r), math.cos(r)])
        e = h.lines(dict(base=a - 13 * d0, d0=d0, crown=a - 3.0 * d0 - np.array([0, .4, 0]), d1=(0, .8, 1)))[4]
        h.goal = np.stack([e[:, 0], np.zeros(h.N), e[:, 2]], -1)
        lo, hi = h.goal[:, 2].min(), h.goal[:, 2].max()
        h.q = (h.goal[:, 2] - lo) / (hi - lo)
    deg = math.degrees(th)
    c = 1 - np.clip((deg - 31 - 20 * h.q - 4 * h.order) / 2.2, 0, 1)
    k = smooth(deg, 30, 60)
    return dict(base=a - (13 + 1.0 * k) * d, d0=d, crown=a - (3.0 + .9 * k) * d - np.array([0, .4, 0]), d1=unit3(0, lerp(.8, 1.1, k), 1), c=c, goal=h.goal, wall=True)


def unit3(*v):
    v = np.array(v, float)
    return tuple(v / np.linalg.norm(v))


def tilting(S, deg, cam):
    micro(S, target=(0, -2, -2), k=1.1)
    k = K.keratin()
    tm, _ = K.grip_mat("Tip", K.keratin(*TIPK), .05, 2.6)
    h = K.Hair(n=(12, 6, 6), spread=1.5, length=3.2, tip=.19)
    h.build(S, lambda t: tilt_state(h, math.radians(deg(t)), t), k, tm)
    K.slab(2.6)
    w, gold = B.emission("Scale", (.75, .85, .9), .9), B.emission("Mark", (1, .10, .06), 1.6)
    P = lambda a, r: (2.65, float(A0.y) - r * math.sin(math.radians(a)), float(A0.z) - r * math.cos(math.radians(a)))
    K.arc("Arc", [P(a, 4.9) for a in np.linspace(0, 70, 60)], .045, w)
    for a in range(0, 71, 10):
        K.arc(f"Tick{a}", [P(a, r) for r in np.linspace(4.65 if a != 30 else 4.1, 5.15 if a != 30 else 5.7, 6)], .045 if a != 30 else .10, gold if a == 30 else w)
    K.shift(B.camera(cam, S, 50, fstop=.10, focus=lambda t: (1.0, -1, 0)), -.14)
    return h


@shot("s17", "cycles", 32)
def s17(S):
    z = lambda t: smooth(t, 0, 2.2)
    tilting(S, lambda t: lerp(14, 27, smooth(t, .15, 2.1)), lambda t: ((lerp(24, 22, z(t)), -.1, -1.4), (0, -.1, -2.0)))


@shot("s18", "cycles", 32)
def s18(S):
    th, pe = S.cue("thirty"), S.cue("peel")
    z = lambda t: smooth(t, 0, 2.8)
    tilting(S, lambda t: 27 + 4 * smooth(t, .1, th + .5) + 27 * smooth(t, pe - .75, pe + .55), lambda t: ((lerp(21, 18.5, z(t)), -.1, lerp(-1.2, -.9, z(t))), (0, -.1, lerp(-1.9, -1.5, z(t)))))


# ---------- the whole toe, from the side ----------
def side_toe(S, cam, sx=-.12, fs=.10, focus=(1.6, -.5, 5), on=lambda t: 1, **kw):
    roll = kw.pop("roll")
    micro(S, target=(0, -2, 5), r=16, k=.9)
    sk = K.gecko_skin()
    rd = B.mat("Ridge", (.38, .16, .21), .42, coat=.2, sss=.2, sss_scale=.1, fast_sss=True, noise=(1.5, (.55, .30, .30), .7))
    hm, gl = K.grip_mat("Hairs", K.keratin("HK", (.50, .24, .24), (.75, .48, .40)), .06, 2.6)
    t = K.SideToe().build(S, roll, sk, rd, hm, **kw)
    K.slab(1.9)
    k, o = K.edge_halo("GripLine", (1.95, 0, 5), 1, 0)
    ramp(k, lambda q: .55 * on(q), S)
    B.track(o, "location", lambda q: (1.95, 0, (min(10.3, roll(q)) + .4) / 2), S)
    B.track(o, "scale", lambda q: (.85, .85, min(10.3, roll(q)) / 2 + 1.0), S)
    K.shift(B.camera(cam, S, 50, fstop=fs, focus=lambda t: focus), sx)
    return t


@shot("s19", "cycles", 32)
def s19(S):
    b = S.cue("back")
    z = lambda t: smooth(t, 0, 2.7)
    side_toe(S, lambda t: ((lerp(21, 18, z(t)), -.1, lerp(6.5, 7.0, z(t))), (0, -.1, lerp(4.6, 5.0, z(t)))), roll=lambda t: lerp(10.6, 5.4, smooth(t, .2, 2.6)))


@shot("s20", "cycles", 32)
def s20(S):
    side_toe(S, lambda t: ((lerp(10.0, 9.4, t), -.1, lerp(6.2, 5.2, smooth(t, 0, 1.1))), (0, -.1, lerp(5.2, 4.2, smooth(t, 0, 1.1)))), focus=(1.5, -.4, 4), roll=lambda t: lerp(5.4, 2.4, smooth(t, -.4, 1.2)))


# ---------- the pan ----------
def pan(S, z, f, cam, tail=lambda t: 0, k=.92):
    """A nonstick pan hanging on a tiled wall. z(t): where the gecko's middle is; f(t): which moment of the climb it makes."""
    B.world((.05, .045, .04), .6, top=(.08, .07, .06))
    w = B.mat("Tiles", (.34, .22, .13), .35, coat=.4)
    nt = w.node_tree
    br, tc, mp = nt.nodes.new("ShaderNodeTexBrick"), nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    for n, v in (("Color1", (.36, .20, .11, 1)), ("Color2", (.30, .165, .09, 1)), ("Mortar", (.12, .07, .045, 1)), ("Scale", .30), ("Mortar Size", .012), ("Brick Width", .9), ("Row Height", .9)):
        br.inputs[n].default_value = v
    br.offset = 0
    nt.links.new(tc.outputs["Object"], mp.inputs[0]), nt.links.new(mp.outputs[0], br.inputs["Vector"]), nt.links.new(br.outputs["Color"], B.bsdf(w).inputs["Base Color"])
    B.mesh("Wall", [(-40, .9, -40), (40, .9, -40), (40, .9, 40), (-40, .9, 40)], [(0, 1, 2, 3)], w)
    blk = B.mat("Nonstick", (.030, .031, .036), .27, coat=.35, spec=.7, noise=(34, (.075, .078, .085), .5))
    steel = B.mat("PanRim", (.55, .55, .56), .22, metal=1)
    K.lathe("Pan", [(.01, 0), (3.7, 0), (3.95, -.06), (4.15, -.25), (4.45, -.95), (4.53, -1.0)], blk, 128, "Y")
    K.lathe("PanOut", [(4.53, -1.0), (4.63, -.98), (4.63, -.9), (4.3, -.1), (4.0, .15), (.01, .16)], steel, 128, "Y")
    hm = B.mat("Handle", (.03, .025, .022), .4, coat=.3)
    for nm, m, loc, sc, bv in (("Bracket", steel, (0, -.7, 5.0), (1.5, .3, 1.3), .12), ("Handle", hm, (0, -.7, 8.2), (1.15, .5, 5.6), .22)):
        h = B.prim("cube", nm, m, loc, smooth_shade=False, size=1)
        h.scale = sc
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        B.bevel(h, bv, 6)
    def edit(g, P, t):
        for b, q in (("Tail", .5), ("Tail.001", 1), ("Tail.002", 1.1), ("Tail.003", 1.1)):
            g.spin(P, b, Matrix.Rotation(math.radians(tail(t) * q), 3, "Y"))
    sp = []
    g = climb(S, f, 0, edit=edit, root=lambda t: Matrix.Translation((0, -.02, z(t) - k * float(np.interp(f(t), range(104), SPINE(sp))))) @ Matrix.Scale(k, 4))
    K.quiet(B.area("Key", (-7, -9, 9), (0, 0, 0), 1900, 1.4, (1, .86, .68)), B.area("Fill", (8, -8, -3), (0, 0, 0), 260, 6, (.55, .75, 1)))
    B.area("Sheen", (7, -10, 9), (0, 0, 1), 1300, 3, (1, .93, .84), size_y=8)
    B.area("Rim", (6, -2, -6), (0, -.4, 0), 700, 1, (.55, .8, 1), size_y=7)
    B.camera(cam, S, 50, fstop=.2, focus=lambda t: (0, -.4, 0))
    return g


def SPINE(sp):
    """Height of the gecko's middle at every moment of the climb, so that a shot can place it exactly."""
    if not sp:
        g = next(o for o in G.LIVE)
        sp += [g.at(g.fk(g.source(q)), "spine.002").z for q in range(104)]
    return sp


@shot("s21", "cycles", 32)
def s21(S):
    te = S.cue("teflon")
    f = lambda t: 3 + 22 * min(t, te) / te + 8 * max(0, t - te)
    z = lambda t: -.05 + .95 * min(t, te + .1) / te - 1.0 * smooth(t, te + .2, te + .5) + .35 * smooth(t, te + .6, te + .95) - 1.0 * smooth(t, te + 1.1, te + 1.45) + .3 * smooth(t, te + 1.6, te + 2.0)
    w = lambda t: smooth(t, 0, 3.7)
    pan(S, z, f, lambda t: ((lerp(-8.5, -6.0, w(t)), lerp(-18.5, -12.5, w(t)), lerp(-4.5, -3.4, w(t))), (0, -.3, lerp(1.6, -.1, w(t)))), tail=lambda t: 4 * math.sin(t * 5) - 24 * smooth(t, te, 3.6))


@shot("s22", "cycles", 32)
def s22(S):
    c = S.cue("slip") - .22
    f = lambda t: 49 + 8 * math.sin(t * 17)
    pan(S, lambda t: 1.5 - 3.0 * smooth(t, c - .34, .9), f, lambda t: ((-5.2, -11.0, -3.0), (0, -.3, -.5)), tail=lambda t: -34 - 9 * math.sin(t * 12))
    K.cross(S, .56, (0, -1.3, 1.5), .85)


@shot("s23", "cycles", 32)
def s23(S):
    K.window(S, frame="V")
    K.drops(110, 7, (-3, 3, -5, 12), keep=lambda x, z: abs(x) > 1.4)
    f = lambda t: 3 + 88 * t / S.dur
    g = climb(S, f, 2.0)
    sp = [g.at(g.fk(g.source(q)), "spine.002").z for q in range(104)]
    cz = lambda t: float(np.interp(f(t), range(104), np.convolve(np.pad(sp, 15, "edge"), np.ones(31) / 31, "valid")))
    B.camera(lambda t: ((lerp(1.8, .4, smooth(t, 0, 3.1)), 9.4, cz(t) - .9), (0, 0, cz(t) - .15)), S, 50, fstop=.12, focus=lambda t: (0, -.2, cz(t)))


@shot("s24", "cycles", 32)
def s24(S):
    s, g = S.cue("slide"), S.cue("grips")
    sl = lambda t: smooth(t, s + .25, g - .05)
    side_toe(S, lambda t: ((lerp(17, 14, smooth(t, 0, 2.4)), -.1, 7.2), (0, -.1, 6.3)), focus=(1.5, -.4, 5), roll=lambda t: 10.6,
             dy=lambda t: -.75 * (1 - smooth(t, 0, s + .3)), dz=lambda t: 1.5 * (1 - sl(t)) - .0, press=sl, on=lambda t: smooth(t, g - .25, g + .05))


@shot("s25", "cycles", 32)
def s25(S):
    """Straight on from s24: the toe curls back, the hairs tilt, the gold goes out row by row."""
    side_toe(S, lambda t: ((lerp(14, 13, t), -.1, 7.2), (0, -.1, lerp(6.3, 5.4, t))), focus=(1.5, -.4, 5), roll=lambda t: lerp(10.6, 3.6, smooth(t, -.1, .72)), dy=lambda t: -1.1 * smooth(t, .46, .84), press=lambda t: 1 - smooth(t, .46, .6), on=lambda t: 1 - smooth(t, .44, .62))


@shot("s26", "cycles", 32)
def s26(S):
    """The opening window again: the foot that let go reaches up, plants, lights; all four feet on the glass, and hold."""
    K.window(S, frame="V")
    K.drops(90, 7, (-3, 3, -3, 10), keep=lambda x, z: abs(x - .3) > 1.4)
    f = lambda t: lerp(11.5, 18, out(t, -.1, .72, 2))
    g = climb(S, f, 2.2)
    for i, L in enumerate(G.LIMB):
        h = foot_at(g, L, 18)
        k, _ = K.halo("H" + L, (h.x, .012 + .004 * i, h.z), .85, 0)
        ramp(k, (lambda t: .5 * smooth(t, .5, .72)) if L in ("HR", "FL") else (lambda t: .5), S)
    z = lambda t: out(t, -.2, .85)
    B.camera(lambda t: ((lerp(1.6, .7, z(t)), lerp(7.2, 8.6, z(t)), .5), (lerp(.2, .05, z(t)), 0, lerp(1.5, 1.15, z(t)))), S, 50, fstop=.13, focus=lambda t: (.3, -.1, 1.8))


if __name__ == "__main__":
    B.main(HERE)
