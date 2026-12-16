"""How a geyser blasts: one diorama, 31 shots. See world.py for the set, the units and the colour language.

    Blender -b --factory-startup -P film/scenes.py -- --shot s05 --frames five --scale 33 --samples 16
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *   # noqa: F401,F403  (B, math, random, Vector, noise, Land, Water, column, spray, cam, orbit ...)

C = "cycles"
N = 32
B.BOUNCES = (8, 3, 4, 8, 1)
FONT = os.path.join(HERE, "../../../.venv/fonts/Montserrat-ExtraBold.ttf")
out, smooth, clamp, lerp = B.out, B.smooth, B.clamp, B.lerp


def pulse(t, at, rise=.06, fall=.35):
    """0 -> 1 -> 0 around `at`."""
    return clamp((t - at) / rise) if t < at + rise else math.exp(-(t - at - rise) / fall * 2.2)


def thump(t, beats, a=.03):
    """A camera or prop jolt on each beat."""
    return sum(a * math.exp(-9 * (t - b)) * sin((t - b) * 34) for b in beats if t >= b)


def bubble(S, m, loc, r, name="Bb"):
    o = B.prim("ico_sphere", name, m, (0, 0, 0), subdivisions=4, radius=1)
    B.track(o, "location", loc if callable(loc) else (lambda t: loc), S)
    B.track(o, "scale", lambda t: (max(.0005, r(t)),) * 3 if not isinstance(r(t), tuple) else r(t), S)
    o.visible_shadow = False
    return o


def rising(S, n, seed, z0, z1, speed=(.5, .9), r=(.010, .030), when=None, grow=1.2, mat_=None, jam=1.0):
    """Bubbles climbing the pipe between z0 and z1, following its width. when(t): 0..1 share of them alive."""
    rr = random.Random(seed)
    m = mat_ or bubble_mat(f"Rise{seed}")
    for i in range(n):
        sp, ph, u, q, rank = rr.uniform(*speed), rr.uniform(0, 1), rr.uniform(-.75, .75), rr.uniform(*r), i / n
        T = (z1 - z0) / sp

        def zz(t, sp=sp, ph=ph, T=T):
            return z0 + ((t / T + ph) % 1) * (z1 - z0)

        def at(t, u=u, i=i, zz=zz, q=q):
            z = zz(t)
            w = max(0, pipe_w(z) - q * 1.1)
            return (w * clamp(u * jam + .12 * sin(t * 4 + i), -1, 1), -.05 - .03 * cos(i * 2.1), z)

        def size(t, q=q, zz=zz, rank=rank):
            k = (zz(t) - z0) / (z1 - z0)
            a = 1 if when is None else clamp((when(t) - rank) * 12)
            return q * (1 + grow * k) * min(1, k * 12) * min(1, (1 - k) * 14) * a
        bubble(S, m, at, size, f"Rb{seed}_{i}")


def squashed(S, z, r, push, m=None, x=0.0, y=-.075):
    """The trapped steam bubble: it swells, and push(t) (0..1) flattens it."""
    m = m or bubble_mat("Trapped", (1, .97, .92), .7)

    def sc(t):
        k, q = push(t), r(t)
        return (max(.0005, min(q * (1 + .55 * k), pipe_w(z) * .93)), max(.0005, q * .8), max(.0005, q * (1 - .60 * k)))
    return bubble(S, m, lambda t: (x, y, z - r(t) * .4 * push(t)), sc, "Trapped")


def text(body, loc, size, m, parent=None, align="LEFT"):
    cu = bpy.data.curves.new("Txt", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.bevel_depth = body, size, align, "CENTER", size * .06, size * .012
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.materials.append(m)
    o = B.link(bpy.data.objects.new("Txt", cu))
    o.location, o.rotation_euler = loc, (pi / 2, 0, 0)
    if parent:
        o.parent = parent
    return o


def wisps(S, n, seed, origin, r0=.05, r1=.22, up=.35, strength=.35, birth=None, life=2.2, spread=.12):
    """Soft cheap steam above the quiet pool (popcorn's shells), n puffs."""
    rr = random.Random(seed)
    for i in range(n):
        b0 = birth(i) if birth else -life + i * (life + S.dur) / n
        m = bpy.data.materials.new(f"Wisp{seed}_{i}")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        NN, L = nt.nodes.new, nt.links.new
        lw = NN("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = .5
        f = math_(m, "POWER", math_(m, "SUBTRACT", 1, lw.outputs["Facing"]), 2.4)
        tc, mp = NN("ShaderNodeTexCoord"), NN("ShaderNodeMapping")
        mp.inputs["Location"].default_value = (rr.uniform(0, 40), 0, 0)
        L(tc.outputs["Object"], mp.inputs[0])
        k = value(m, 0)
        a = math_(m, "MULTIPLY", math_(m, "MULTIPLY", f, step_(m, tex(m, 1.6, 4, mp.outputs[0]).outputs[0], .38, .66)), k)
        df, em, ad, tr, mx, o = (NN("ShaderNodeBsdfDiffuse"), NN("ShaderNodeEmission"), NN("ShaderNodeAddShader"),
                                 NN("ShaderNodeBsdfTransparent"), NN("ShaderNodeMixShader"), NN("ShaderNodeOutputMaterial"))
        df.inputs[0].default_value, em.inputs[0].default_value, em.inputs[1].default_value = (.6, .6, .6, 1), (.93, .96, 1, 1), .5
        L(df.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1])
        L(a, mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(ad.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
        p = Vector(origin) + Vector((rr.gauss(0, 1), rr.gauss(0, 1), 0)) * spread
        dr = Vector((rr.uniform(-.2, .05), 0, rr.uniform(.8, 1.2))) * up
        age = lambda t, b0=b0: (t - b0) / life
        for q in range(2):
            ob = B.prim("ico_sphere", "Wisp", m, p, subdivisions=3, radius=1)
            ob.visible_shadow = False
            ob.rotation_euler = (rr.uniform(0, 6), rr.uniform(0, 6), 0)
            jt = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))) * .4
            rad = lambda t, age=age: r0 + (r1 - r0) * clamp(age(t))
            B.track(ob, "location", lambda t, p=p, dr=dr, jt=jt, rad=rad, age=age: p + dr * clamp(age(t)) * life + jt * rad(t), S)
            B.track(ob, "scale", lambda t, rad=rad, age=age: (rad(t) if 0 < age(t) < 1 else .0005,) * 3, S)
        B.track(k, "default_value", lambda t, age=age: min(1, strength * 2) * smooth(age(t), 0, .2) * (1 - smooth(age(t), .35, 1)), S)


# ---------- books and the balloon ----------
BOOKS = [((.04, .16, .42), .95), ((.75, .07, .04), .86), ((.06, .34, .26), 1.0), ((.82, .46, .03), .80), ((.24, .08, .34), .92)]


def book(i, w=1.0):
    col, k = BOOKS[i % 5]
    root = B.empty(f"Book{i}")
    cov = B.mat(f"Cover{i}", col, .42, coat=.35, bump=(60, .12))
    pg = B.mat(f"Pages{i}", (.86, .80, .66), .8)
    gold = B.mat(f"Gilt{i}", (.95, .66, .20), .25, metal=1)
    W, D, H = 1.25 * k * w, .92 * k, .23
    for (x, y, z, sx, sy, sz, m) in ((0, 0, H / 2 - .015, W, D, .030, cov), (0, 0, -H / 2 + .015, W, D, .030, cov), (0, -D / 2 + .015, 0, W, .034, H, cov),
                                     (0, .02, 0, W - .07, D - .07, H - .05, pg)):
        o = B.prim("cube", "Bk", m, (x, y, z), size=1)
        o.scale = (sx, sy, sz)
        B.bevel(o, .012, 3)
        o.parent = root
    for x in (-.36, .36, .30):
        o = B.prim("cube", "Gl", gold, (x * W, -D / 2 - .003, 0), size=1)
        o.scale = (.022 if x != .30 else .010, .006, H * .97)
        o.parent = root
    return root, H


def balloon_set(S, size, books, gone=None, sway=None):
    """A balloon on a rock table under a stack of books. size(t): how full it is; books: landing times;
    gone: {book index: time it slides off}."""
    light(S, 4.0)
    rock = top_mat()
    g = B.prim("plane", "Ground", B.mat("Lawn", (.12, .19, .05), .9, noise=(3, (.30, .28, .10), .8)), (0, 0, -.6), size=60)
    tb = B.prim("cylinder", "Table", B.mat("Slab", (.80, .72, .58), .7, noise=(4, (.62, .44, .26), .7), bump=(14, .6)), (0, .2, -.30), vertices=96, radius=1.75, depth=.6)
    B.bevel(tb, .07, 5)
    r = random.Random(4)
    for i in range(46):
        o = B.link(bpy.data.objects.new("Pine", pine_mesh()))
        x, y = r.uniform(-9, 9), r.uniform(6, 14)
        s = r.uniform(3.6, 6)
        o.location, o.scale, o.rotation_euler = (x, y, -.6), (s, s, s * 1.1), (0, 0, r.uniform(0, 6))
    R = .62
    m = B.mat("Balloon", (.95, .12, .02), .16, coat=1, sss=.35, sss_radius=(1, .3, .1), sss_scale=.1, fast_sss=True, emit=(1, .12, .01), emit_strength=.10)
    b = B.prim("uv_sphere", "Balloon", m, radius=1, segments=96, ring_count=64)
    flat = lambda t: sum(.17 * out(t, q, q + .10, 2) * (1 - (out(t, gone[i], gone[i] + .5, 2) if gone and i in gone else 0)) for i, q in enumerate(books))
    jig = lambda t: sum(.10 * math.exp(-7 * (t - q)) * sin((t - q) * 26) for q in books if t >= q)

    def dims(t):
        k = clamp(flat(t) + jig(t), -.1, .80)
        q = R * size(t) * (1 + .012 * sin(t * 19))
        return q * (1 + .52 * k), q * (1 - k)
    B.track(b, "scale", lambda t: (dims(t)[0], dims(t)[0], dims(t)[1]), S)
    B.track(b, "location", lambda t: (0, .1, dims(t)[1] * .97), S)
    kn = B.prim("cone", "Knot", m, (0, 0, 0), radius1=.07, radius2=.015, depth=.11, vertices=32)
    kn.rotation_euler = (0, pi / 2, 0)
    B.track(kn, "location", lambda t: (-dims(t)[0] - .03, .1, dims(t)[1] * .97), S)
    lift = 0
    for i, q in enumerate(books):
        o, H = book(i)
        base = lift + H / 2
        lift += H + .004

        def loc(t, i=i, q=q, base=base):
            z = dims(t)[1] * 1.94 + base - .02
            x = (.05, -.06, .04, -.03, .05)[i % 5]
            if t < q:
                z += 22 * (q - t) ** 2 + 3.5 * (q - t)
            if gone and i in gone and t > gone[i]:
                u = t - gone[i]
                x += (1 if i % 2 else -1) * (1.7 * out(u, 0, .5, 1.6) + 1.2 * u)
                z -= max(0, u - .22) ** 2 * 7
            return (x, .1, z)
        B.track(o, "location", loc, S)
        B.track(o, "rotation_euler", lambda t, i=i: (.02 * sin(t * 9 + i), ((-1 if i % 2 else 1) * -.9 * max(0, t - gone[i] - .18) if gone and i in gone else .012 * sin(t * 11 + i)), (.10, -.14, .06, .16, -.05)[i % 5]), S)
    return dims


# ====================================================================== shots
HOTZ = -1.45            # the top of the too-hot water once it is heated


def wide(S, a0=-9, a1=-3, d=13.2, z=.55, push=.5, el=8, **k):
    cam(S, lambda t: (orbit((0, 0, z), d - push * smooth(t, 0, S.dur), a0 + (a1 - a0) * t / S.dur, el), (0, 0, z)), 50, **k)


@B.shot("s01", C, 16)
def s01(S):
    """The blast, already roaring, over tiny visitors."""
    light(S)
    Land(S, openk=lambda t: 0, people=8, look=lambda t: .7, arm=lambda t: .8 + .15 * sin(t * 9), jump=lambda t: .8, water=False)
    column(S, 96, lift=.15, blur=True)
    spray(S, 7000, 1, height=3.8)
    spray(S, 5000, 12, height=3.0, spread=.028, size=(.008, .016), name="Core")
    cam(S, lambda t: ((2.75 - .25 * t, -3.7 + .1 * t, .62), (.38, .25, 1.02)), 40, wout=.10, shake=.012)


@B.shot("s02", C, N)
def s02(S):
    """Deep in the pipe: water glowing hot, trembling, not boiling. A steam bubble tries to open and can't."""
    light(S, 3.4)
    Land(S, people=0, trees=0, hot=lambda t: HOTZ, glow=lambda t: 1 + .16 * sin(t * 13))
    tr = lambda t: .010 * sin(t * 47)
    squashed(S, -2.25, lambda t: .075 + (.022 + .030 * t / S.dur) * sin(t * 7) + .035 * t / S.dur + .004 * sin(t * 41), lambda t: .45 + .40 * sin(t * 7 + 1.2))
    rr = random.Random(3)
    m = bubble_mat("Tiny")
    for i in range(3):
        x, z, q = rr.uniform(-.15, .15), rr.uniform(-2.62, -1.7), rr.uniform(.008, .016)
        bubble(S, m, lambda t, x=x, z=z, i=i: (x + tr(t + i), -.055, z + tr(t * 1.2 + i * 2)), lambda t, q=q, i=i: q * (.7 + .5 * abs(sin(t * 5 + i))))
    cam(S, lambda t: (orbit((0, 0, -2.15), 3.0 - .75 * smooth(t, 0, S.dur), 16 - 8 * t, 5), (0, 0, -2.13)), 50, win=-.10, shake=.006)


@B.shot("s03", C, N)
def s03(S):
    """Up the pipe: blue water stacked on the hot water, all the way to a calm pool."""
    light(S)
    Land(S, people=6, hot=lambda t: HOTZ)
    k = lambda t: smooth(t, .05, S.dur - .25)
    squashed(S, -2.25, lambda t: .09, lambda t: .8)
    cam(S, lambda t: (orbit((0, 0, -2.0 + 1.5 * k(t)), 3.2 + 4.0 * k(t), 8 - 12 * k(t), 5 + 4 * k(t)), (0, 0, -2.0 + 1.35 * k(t))), 50)


def cork(S, at, off, side):
    root = B.empty("Cork")
    m = B.mat("CorkM", (.62, .40, .20), .85, noise=(20, (.30, .16, .07), .7), bump=(30, .6))
    c = B.prim("cone", "Ck", m, (0, 0, .20), radius1=.27, radius2=.40, depth=.62, vertices=64)
    B.bevel(c, .03, 4)
    c.parent = root
    drop_in(S, root, at, off, side, .28)
    return root


def drop_in(S, root, at, off, side, rest):
    """Falls on the vent at `at`, rattles, is flicked away at `off`."""
    def loc(t):
        if t < at:
            return (0, 0, rest + 16 * (at - t) ** 2 + 2.5 * (at - t))
        if t < off:
            return (.012 * sin(t * 50), 0, rest + .03 * abs(sin((t - at) * 20)) * math.exp(-5 * (t - at)) + .012 * abs(sin(t * 37)))
        u = t - off
        return (side * 1.9 * u, -.4 * u, rest + 3.3 * u - 3.0 * u * u)
    B.track(root, "location", loc, S)
    B.track(root, "rotation_euler", lambda t: (0, side * 5.5 * max(0, t - off) + .03 * sin(t * 43) * (at < t < off), .4), S)


@B.shot("s04", C, N)
def s04(S):
    """What could hold it down? A cork: no. A boulder: no. Only the pool is left."""
    light(S)
    Land(S, openk=lambda t: 0, people=7, hot=lambda t: HOTZ, look=lambda t: .15, arm=lambda t: .5 * (pulse(t, .95) + pulse(t, 1.75)))
    a1, f1, a2, f2 = .22, .72, 1.12, 1.62
    cork(S, a1, f1, 1)
    root = B.empty("Boulder")
    st = B.mat("Bould", (.33, .31, .30), .85, noise=(5, (.17, .16, .16), .9), bump=(11, .8))
    o = B.prim("ico_sphere", "Bo", st, (0, 0, .26), subdivisions=5, radius=.46)
    for v in o.data.vertices:
        v.co *= 1 + .30 * noise.noise(v.co * 2.1) + .08 * noise.noise(v.co * 6)
    o.scale = (1, .95, .82)
    o.parent = root
    drop_in(S, root, a2, f2, -1, .22)
    red = B.emission("Cross", (1, .03, .015), 1.5)
    for f in (f1, f2):                          # each guess is crossed out as it is thrown off
        x = B.empty("X", (0, -.75, .62))
        for a in (-pi / 4, pi / 4):
            o = B.prim("cube", "XBar", red, (0, 0, 0), size=1)
            o.scale, o.rotation_euler, o.parent, o.visible_shadow = (.13, .05, .95), (0, a, 0), x, False
            B.bevel(o, .02, 3)
        B.track(x, "scale", lambda t, f=f: (max(.0005, out(t, f - .20, f - .10, 2) * (1 - smooth(t, f + .24, f + .34))),) * 3, S)
    for j, f in enumerate((f1, f2)):
        spray(S, 600, 20 + j, height=.85, spread=.35, life=1.2, t0=f, t1=f + .12, size=(.004, .012), origin=(0, 0, .30), name=f"Pf{j}")
    wisps(S, 6, 5, (0, 0, .38), strength=.28)
    cam(S, lambda t: (orbit((0, 0, .55 - .22 * smooth(t, 1.9, 2.6)), 5.0 - .9 * smooth(t, 1.8, S.dur), -16 + 7 * t, 15 + 8 * smooth(t, 1.9, S.dur)),
                      (0, 0, .62 - .30 * smooth(t, 1.9, 2.6) + thump(t, (a1, a2), .05))), 50, win=.10)


@B.shot("s05", C, N)
def s05(S):
    """The front of the block slides away: the pipe, in place."""
    light(S)
    a = S.cue("under") - .20
    Land(S, openk=lambda t: smooth(t, a, a + .85), people=7, hot=lambda t: -3.6, look=lambda t: -.2)
    wisps(S, 5, 6, (0, 0, .4), r1=.3, strength=.3)
    wide(S, -17, -5, 13.2, .05, .9, 11)


@B.shot("s06", C, N)
def s06(S):
    """Down the pipe, through the tight spot, into the wide part. All blue."""
    light(S)
    Land(S, people=5, hot=lambda t: -3.6)
    rising(S, 10, 6, -2.6, .25, (.35, .6), (.006, .012), grow=.4)
    nw = S.cue("narrow")
    z = lambda t: lerp(.12, -.70, smooth(t, 0, nw + .35)) if t < nw + .35 else lerp(-.70, -2.05, smooth(t, nw + .35, S.dur + .1))
    # a warm glint slides down the pale lining
    g = B.area("Glint", (0, 0, 0), (0, 0, -1), 14, .10, (1, .95, .8), .5)
    g.visible_glossy = True
    B.track(g, "location", lambda t: (-.32, -.65, z(t) + .15), S)
    cam(S, lambda t: (orbit((0, 0, z(t)), 2.35 + .5 * smooth(t, nw + .3, S.dur), 14 - 9 * t, 7 - 3 * t), (0, 0, z(t) - .05)), 50)


@B.shot("s07", C, N)
def s07(S):
    """The rock under the pipe glows in pulses; the water above it turns from blue to orange."""
    light(S, 3.0)
    h = S.cue("hot")
    heat = lambda t: .15 + .55 * smooth(t, .1, h - .2) + .65 * smooth(t, h - .25, h + .3) + .25 * smooth(t, .2, h) * sin(t * 7)
    Land(S, people=0, trees=0, heat=heat, hot=lambda t: -3.25 + 1.75 * smooth(t, h + .15, S.dur + .1))
    rising(S, 22, 7, -2.66, -1.2, (.3, .6), (.006, .014), when=lambda t: smooth(t, h + .3, S.dur), grow=-.6)
    l = B.area("Ember", (0, -1.5, -3.6), (0, 0, -2.6), 0, 1.4, (1, .32, .06))
    l.visible_glossy = False
    B.track(l.data, "energy", lambda t: 22 * heat(t), S)
    cam(S, lambda t: (orbit((0, 0, -2.20 + .05 * t), 3.7 - .35 * t, -13 + 6 * t, 3), (0, 0, -2.20 + .05 * t)), 50, win=.10)


ZS = [-1.30, -.92, -.54, -.16, .20]


def water_blocks(S, beats, leave=None, jolt=None):
    """The water above, as blocks stacked in the pipe. beats[i]: when block i lands (negative: already there);
    leave: {i: time it shoots up and out}; jolt(t): a shared nudge down."""
    m = B.mat("Slab", (.10, .46, .95), .05, coat=1, emit=(.05, .35, .95), emit_strength=.35, alpha=.62)
    m2 = B.mat("SlabEdge", (.75, .92, 1), .1, emit=(.6, .85, 1), emit_strength=.9)
    for i, q in enumerate(beats):
        z0, z1 = ZS[i] + .012, ZS[i + 1] - .012
        n, vs, fs = 10, [], []
        for yy in (-.115,):
            for side in (-1, 1):
                for j in range(n + 1):
                    z = z0 + (z1 - z0) * (j / n)
                    vs.append((side * pipe_w(z) * .97, yy, z - z0))
        fs = [(j, n + 1 + j, n + 2 + j, j + 1) for j in range(n)]
        o = B.mesh(f"Slab{i}", vs, fs, m, False)
        o.visible_shadow = False
        e = B.prim("cube", "Edge", m2, (0, -.118, z1 - z0), size=1)
        e.scale = (pipe_w(z1) * 1.90, .008, .012)
        e.parent = o
        e.visible_shadow = False

        def loc(t, i=i, q=q, z0=z0):
            z = z0 + 14 * max(0, q - t) ** 2 + 2.2 * max(0, q - t) + .02 * abs(thump(t, [q], 1))
            if leave and i in leave:
                z += 5 * max(0, t - leave[i]) ** 2 + 1.0 * max(0, t - leave[i])
            return (0, 0, z - (jolt(t) if jolt else 0))
        B.track(o, "location", loc, S)


@B.shot("s08", C, N)
def s08(S):
    """Blocks of water thud into place above, one on another; each one flattens the bubble below."""
    light(S, 3.8)
    hv = S.cue("heavy")
    beats = [.22, .62, 1.02, hv]
    Land(S, people=0, trees=30, hot=lambda t: HOTZ, level=lambda t: WATER)
    water_blocks(S, beats)
    push = lambda t: clamp(.05 + sum(.22 * out(t, q, q + .08, 2) for q in beats) + sum(.10 * pulse(t, q, .03, .25) for q in beats))
    squashed(S, -2.05, lambda t: .135 + .012 * sin(t * 9), push)
    cam(S, lambda t: (orbit((0, 0, -1.50), 5.8 - .2 * t, 12 - 5 * t, 4), (0, 0, -1.48 + thump(t, beats, .035))), 50, win=-.10)


@B.shot("s09", C, N)
def s09(S):
    """Books thud onto a balloon: it keeps trying to swell and can't."""
    b = [S.cue("bubbles") - .35, S.cue("like"), S.cue("on")]
    dims = balloon_set(S, lambda t: 1.0 + .05 * t, b)
    cam(S, lambda t: (orbit((0, .1, .75), 6.3 - .3 * t, -14 + 6 * t, 9), (0, .1, .78 + thump(t, b, .05))), 50, 3.2, win=.10, wout=-.10)


def thermometer(S, loc, level, h=2.1):
    """A glass thermometer, bulb at the bottom. level(t) 0..1; a pale tick and a label mark normal boiling."""
    root = B.empty("Thermo", loc)
    glass = B.mat("ThG", (.90, .95, 1), .05, coat=1, alpha=.10)
    back = B.mat("ThB", (.92, .90, .84), .5)
    red = B.mat("ThR", (1, .06, .02), .2, coat=1, emit=(1, .04, .0), emit_strength=.25)
    dark = B.mat("ThD", (.05, .07, .10), .5)
    o = B.prim("cube", "ThBk", back, (0, .035, h / 2 + .05), size=1)
    o.scale = (.30, .04, h + .28)
    B.bevel(o, .06, 6)
    o.parent = root
    o = B.prim("uv_sphere", "ThBulb", red, (0, -.02, 0), radius=.105, segments=40, ring_count=24)
    o.parent = root
    c = B.prim("cylinder", "ThCol", red, (0, -.02, 0), radius=.035, depth=1, vertices=32)
    c.parent = root
    B.track(c, "scale", lambda t: (1, 1, max(.01, .08 + (h - .08) * level(t))), S)
    B.track(c, "location", lambda t: (0, -.02, (.08 + (h - .08) * level(t)) / 2), S)
    g = B.prim("cylinder", "ThTube", glass, (0, -.02, h / 2 + .03), radius=.060, depth=h + .06, vertices=40)
    g.visible_shadow = False
    g.parent = root
    for i in range(1, 15):
        k = i / 15
        t_ = B.prim("cube", "Tk", dark, (.105, .010, h * k), size=1)
        t_.scale = (.06 if i % 5 else .09, .01, .012)
        t_.parent = root
    return root, h


@B.shot("s10", C, N)
def s10(S):
    """A thermometer climbs past normal boiling; the water beside it glows hotter and still doesn't boil."""
    light(S, 3.4)
    a, b = S.cue("gets"), S.cue("boiling")
    lv = lambda t: lerp(.22, .60, smooth(t, .1, a + .45)) + .30 * smooth(t, a + .35, b + .25)
    Land(S, people=0, trees=0, hot=lambda t: HOTZ + .10 * t, glow=lambda t: .9 + .35 * smooth(t, a, b), heat=lambda t: 1.1)
    tick = 1.22
    root, h = thermometer(S, (.50, -.16, -2.72), lv)
    white = B.emission("Lbl", (1, 1, 1), 1.0)
    bar = B.prim("cube", "BoilTick", white, (0, -.085, tick), size=1)
    bar.scale = (.36, .012, .030)
    bar.parent = root
    text("NORMAL", (.74, -.20, -2.72 + tick + .085), .150, white)
    text("BOILING", (.74, -.20, -2.72 + tick - .085), .150, white)
    for o in bpy.data.objects:
        if o.name.startswith("Txt"):
            o.visible_shadow = False
    squashed(S, -2.30, lambda t: .085 + .02 * sin(t * 8), lambda t: .55 + .3 * sin(t * 8 + 1))
    cam(S, lambda t: (orbit((.44, 0, -1.80), 5.9 - .12 * t, -2 + 2 * t, 3), (.44, 0, -1.80)), 50, win=.10)


@B.shot("s11", C, N)
def s11(S):
    """Tight: the bubble swells, and is pressed flat."""
    light(S, 3.2)
    Land(S, people=0, trees=0, hot=lambda t: HOTZ + .25, glow=lambda t: 1.25)
    q = S.cue("boil") - .08
    r = lambda t: .05 + .105 * smooth(t, 0, q) - .02 * out(t, q, q + .1)
    squashed(S, -2.25, r, lambda t: .05 + .9 * out(t, q, q + .10, 2) - .10 * pulse(t, q + .12, .05, .2))
    rising(S, 12, 11, -2.6, -1.9, (.15, .3), (.005, .010), grow=.1)
    cam(S, lambda t: (orbit((0, 0, -2.22), 1.62 - .10 * t, 8 - 5 * t, 4), (0, 0, -2.22 + thump(t, [q], .02))), 50)


OFL = -.12              # Old Faithful's water stands lower in its pipe than the rim


def probe(S, z):
    root = B.empty("Probe")
    st = B.mat("ProbeM", (.75, .77, .80), .18, metal=1)
    yl = B.mat("ProbeY", (1, .62, .02), .35, coat=.6)
    c = B.prim("cylinder", "Pb", st, (0, 0, 0), radius=.036, depth=.20, vertices=40)
    B.bevel(c, .012, 4)
    d = B.prim("cylinder", "Pc", yl, (0, 0, .115), radius=.038, depth=.05, vertices=40)
    e = B.prim("uv_sphere", "Pt", B.emission("Tip", (1, .5, .1), 4), (0, 0, -.11), radius=.020)
    w = B.prim("cylinder", "Cable", B.mat("CableM", (.03, .03, .035), .5), (0, 0, 2.14), radius=.008, depth=4.0, vertices=16)
    for o in (c, d, e, w):
        o.parent = root
    B.track(root, "location", lambda t: (.015 * sin(t * 3), -.16, z(t)), S)


@B.shot("s12", C, N)
def s12(S):
    """A probe on a cable drops down Old Faithful's pipe."""
    light(S, 3.8)
    Land(S, people=0, trees=40, hot=lambda t: HOTZ, level=lambda t: OFL)
    z = lambda t: lerp(-.78, -1.75, smooth(t, -.15, S.dur + .25))
    probe(S, z)
    rising(S, 12, 12, -2.6, OFL - .04, (.3, .5), (.006, .013), grow=.5)
    cam(S, lambda t: (orbit((0, 0, z(t) - .15), 2.15 + .55 * smooth(t, 0, S.dur), -12 + 7 * t, 2), (0, 0, z(t) - .12)), 50, win=-.10)


@B.shot("s12b", C, N)
def s12b(S):
    """The probe hangs in the glowing water while the number climbs."""
    light(S, 3.2)
    g = lambda t: .9 + .5 * smooth(t, 0, 1.4)
    Land(S, people=0, trees=0, hot=lambda t: HOTZ + .18 * t, level=lambda t: OFL, glow=g, heat=lambda t: 1.2)
    probe(S, lambda t: -1.72 - .50 * out(t, 0, .9, 2))
    squashed(S, -2.47, lambda t: .05 + .012 * sin(t * 9), lambda t: .6)
    cam(S, lambda t: (orbit((0, 0, -2.05), 3.7 - .25 * t, 10 - 5 * t, 3), (0, 0, -2.05)), 50)


@B.shot("s13", C, N)
def s13(S):
    """Quiet. One bubble grows in the pool and pops. The visitors lean in."""
    light(S)
    Land(S, openk=lambda t: 0, people=7, look=lambda t: -.3, hot=lambda t: HOTZ)
    q = S.cue("off") - .05
    bubble(S, bubble_mat("Dome", (.9, .97, 1), .5), lambda t: (-.04, -.04, WATER - .01), lambda t: .13 * out(t, .25, q, 1.8) * (t < q), "Dome")
    m = B.emission("Ripple", (.85, .95, 1), 1.0)
    for j in range(3):
        o = B.prim("torus", "Rip", m, (-.04, -.04, WATER + .004), major_radius=1, minor_radius=.02, major_segments=72, minor_segments=8)
        B.track(o, "scale", lambda t, j=j: ((.10 + .52 * (t - q - .10 * j)) if 0 < t - q - .10 * j < .38 else .0005,) * 2 + (.12,), S)
    spray(S, 90, 31, height=.28, spread=.45, life=.8, t0=q, t1=q + .06, size=(.005, .012), origin=(-.04, -.04, WATER), name="Plip")
    wisps(S, 6, 7, (0, .05, .36), r1=.2, strength=.26)
    cam(S, lambda t: (orbit((0, 0, .34), 2.45 - .28 * t, -24 + 8 * t, 25), (0, .05, .36)), 50, 4, win=.10)


@B.shot("s14", C, N)
def s14(S):
    """Bubbles climb the pipe and squeeze through the tight spot."""
    light(S, 3.8)
    Land(S, people=0, trees=0, hot=lambda t: HOTZ)
    rising(S, 34, 14, -2.2, .2, (.9, 1.5), (.016, .040), grow=.9)
    z = lambda t: lerp(-1.55, -.20, smooth(t, -.2, S.dur + .2))
    cam(S, lambda t: (orbit((0, 0, z(t)), 2.5, -10 + 8 * t, -4 + 6 * t), (0, 0, z(t) + .05)), 50, win=-.10)


@B.shot("s15", C, N)
def s15(S):
    """The pool domes up and slops over the rim: the first splash."""
    light(S)
    q = S.cue("push") - .02
    Land(S, openk=lambda t: 0, people=7, look=lambda t: .2 * smooth(t, q, q + .3), arm=lambda t: .7 * smooth(t, q + .1, q + .4), hot=lambda t: HOTZ,
         level=lambda t: WATER - .15 * smooth(t, q + .30, q + .70))
    dm = B.mat("DomeW", (.05, .42, .66), .05, coat=1, emit=(.10, .45, .70), emit_strength=.4)
    d = B.prim("uv_sphere", "DomeW", dm, radius=1, segments=64, ring_count=40)
    for v in d.data.vertices:
        v.co *= 1 + .10 * noise.noise(v.co * 2.2)
    hgt = lambda t: .015 + .26 * out(t, q - .22, q + .12, 2) * (1 - smooth(t, q + .12, q + .55)) 
    B.track(d, "location", lambda t: (0, 0, WATER - .02), S)
    B.track(d, "scale", lambda t: (.31, .31, hgt(t)) if t < q + .55 else (.0005,) * 3, S)
    spray(S, 1300, 15, height=.40, spread=.40, life=1.0, t0=q, t1=q + .38, size=(.004, .012), origin=(0, 0, .34), floor=.05)
    spray(S, 1300, 16, height=.22, spread=.95, life=1.1, t0=q + .02, t1=q + .45, size=(.004, .012), origin=(0, 0, .36), floor=.06, name="Slop")
    # sheets of water running down the cone
    run = B.mat("Run", (.10, .45, .62), .04, coat=1, alpha=.75, emit=(.2, .55, .75), emit_strength=.25)
    for i, a in enumerate((-2.15, -1.45, -.6)):
        vs, fs, n = [], [], 26
        for j in range(n + 1):
            rr_ = .36 + .75 * j / n
            aw = a + .10 * sin(j * .5 + i)
            wd = .085 * (1 - .55 * j / n) / rr_ * (1 + .25 * sin(j * 1.3 + i))
            for s_ in (-1, 0, 1):
                x, y = rr_ * cos(aw + s_ * wd), rr_ * sin(aw + s_ * wd)
                vs.append((x, y, ground(x, y) + (.016 if s_ == 0 else .002)))
        for j in range(n):
            for s_ in (0, 1):
                fs.append((j * 3 + s_, j * 3 + s_ + 1, j * 3 + s_ + 4, j * 3 + s_ + 3))
        o = B.mesh(f"Run{i}", vs, fs, run)
        bm = o.modifiers.new("Build", "BUILD")
        bm.frame_start, bm.frame_duration = round((q + .18 + .05 * i) * 30), 16
    wisps(S, 5, 8, (0, 0, .45), r0=.06, r1=.24, up=.3, strength=.22, birth=lambda i: q + .1 * i, life=1.6)
    cam(S, lambda t: (orbit((0, 0, .50), 4.1 - .2 * t, 12 - 5 * t, 13), (0, 0, .58)), 50, win=.10, wout=-.10)


@B.shot("s16", C, N)
def s16(S):
    """Two books slide off the pile and the balloon swells."""
    balloon_set(S, lambda t: 1.0 + .20 * smooth(t, .35, S.dur), [-3, -2.5, -2], {2: .22, 1: .50})
    cam(S, lambda t: (orbit((0, .1, .75), 6.1 - .25 * t, 12 - 6 * t, 8), (0, .1, .78)), 50, 3.2, win=-.10)


@B.shot("s16b", C, N)
def s16b(S):
    """The same thing in the pipe: the top blocks of water are gone, the surface is lower, the flat bubble swells."""
    light(S, 3.8)
    a, b = .22, .55
    Land(S, people=0, trees=30, hot=lambda t: HOTZ, level=lambda t: WATER - .46 * smooth(t, a, a + .3) - .36 * smooth(t, b, b + .3), glow=lambda t: 1.1)
    water_blocks(S, [-9, -9, -9, -9], {3: a, 2: b})
    squashed(S, -2.05, lambda t: .135 + .03 * smooth(t, b, S.dur) + .006 * sin(t * 16), lambda t: .92 - .42 * out(t, a, a + .25, 2) - .45 * out(t, b, b + .3, 2))
    cam(S, lambda t: (orbit((0, 0, -1.50), 5.6 - .2 * t, 5 - 4 * t, 4), (0, 0, -1.48)), 50)


def puffs(S, n, seed, at, r, m=None):
    """White steam balls that pop open in place and surge upward inside the pipe. at(i) -> (time, z)."""
    rr = random.Random(seed)
    m = m or B.mat(f"PuffW{seed}", (.97, .98, 1), .55, emit=(.85, .92, 1), emit_strength=.45, sss=.3, sss_scale=.05, fast_sss=True)
    for i in range(n):
        t0, z = at(i)
        u, q, v = rr.uniform(-.8, .8), rr.uniform(*r), rr.uniform(.7, 1.6)

        def zz(t, t0=t0, z=z, v=v):
            k = max(0, t - t0)
            return z + v * k * (.35 + k)

        def size(t, t0=t0, q=q, zz=zz):
            h = zz(t)
            return min(q * out(t, t0, t0 + .16, 2) * (1 + .4 * max(0, t - t0)), pipe_w(min(h, .3)) * .80) if h < .28 else .0005

        def loc(t, u=u, zz=zz, size=size):
            h = zz(t)
            return (max(0, pipe_w(min(h, .3)) * .97 - size(t)) * u, -.085, h)
        bubble(S, m, loc, size, f"Pw{seed}")


@B.shot("s17", C, N)
def s17(S):
    """Hot orange water bursts into white steam, from the top of the hot part."""
    light(S, 3.6)
    a, b = S.cue("turns") - .1, S.cue("steam")
    f = lambda t: lerp(-.95, -1.30, smooth(t, a, a + .3)) - .55 * smooth(t, b - .3, b + .4) if t > a - .5 else 9
    fl = lambda t: lerp(1.2, f(t), smooth(t, a - .35, a))
    Land(S, people=0, trees=0, hot=lambda t: HOTZ + .40, flash=fl, glow=lambda t: 1.15, level=lambda t: -.52)
    rr = random.Random(17)
    puffs(S, 46, 17, lambda i: (a + (S.dur - a) * i / 46, -1.12 - .85 * smooth(i / 46, 0, 1) + rr.uniform(-.08, .12)), (.040, .105))
    squashed(S, -2.3, lambda t: .12 + .03 * smooth(t, b, S.dur), lambda t: .05 + .05 * sin(t * 9))
    cam(S, lambda t: (orbit((0, 0, -1.55 - .16 * t), 3.5 - .12 * t, 10 - 6 * t, 4), (0, 0, -1.52 - .16 * t)), 50, win=.10, shake=.008)


@B.shot("s18", C, N)
def s18(S):
    """The boiling runs down the pipe to the bottom."""
    light(S, 3.8)
    fl = lambda t: lerp(-1.75, -2.50, smooth(t, 0, S.dur - .1))
    Land(S, people=4, trees=40, hot=lambda t: HOTZ + .40, flash=fl, glow=lambda t: 1.2, heat=lambda t: 1.2)
    rr = random.Random(18)
    puffs(S, 40, 18, lambda i: (-.2 + S.dur * i / 40, -1.60 - .85 * i / 40 + rr.uniform(-.05, .10)), (.05, .12))
    rising(S, 26, 19, -1.7, .28, (2.2, 3.4), (.03, .06), grow=.5)
    cam(S, lambda t: (orbit((0, 0, -1.15 - .45 * t), 5.4 - .9 * t, -10 + 6 * t, 5), (0, 0, -1.15 - .45 * t)), 50, shake=.014)


@B.shot("s19", C, 16)
def s19(S):
    """One hot drop in a glass box turns to steam: the cloud fills the box, bursts the lid and swallows the view."""
    light(S, 4.2)
    B.prim("plane", "Ground", B.mat("Lawn", (.12, .19, .05), .9, noise=(3, (.30, .28, .10), .8)), (0, 0, -.6), size=60)
    tb = B.prim("cylinder", "Table", B.mat("SlabD", (.030, .036, .046), .6, noise=(4, (.055, .06, .07), .7), bump=(14, .5)), (0, .2, -.30), vertices=96, radius=1.75, depth=.6)
    B.bevel(tb, .07, 5)
    r = random.Random(4)
    for i in range(46):
        o = B.link(bpy.data.objects.new("Pine", pine_mesh()))
        s = r.uniform(3.6, 6)
        o.location, o.scale, o.rotation_euler = (r.uniform(-9, 9), r.uniform(6, 14), -.6), (s, s, s * 1.1), (0, 0, r.uniform(0, 6))
    h = S.cue("needs") + .05
    hm = B.mat("HotDrop", (1, .36, .0), .05, coat=1, emit=(1, .30, 0), emit_strength=.35)
    d = B.prim("uv_sphere", "Drop", hm, radius=.085, segments=48, ring_count=32)
    for v in d.data.vertices:                   # a teardrop
        if v.co.z > 0:
            k = v.co.z / .085
            v.co.x, v.co.y, v.co.z = v.co.x * (1 - .55 * k), v.co.y * (1 - .55 * k), v.co.z * (1 + .9 * k)
    B.track(d, "location", lambda t: (0, 0, .26 + .02 * sin(t * 6) + 3.2 * max(0, .28 - t) ** 2), S)
    B.track(d, "scale", lambda t: (max(.001, (1 + .10 * sin(t * 34)) * (1 - smooth(t, h, h + .16))),) * 3, S)
    frame = B.mat("BoxE", (.80, .92, 1), .1, emit=(.7, .88, 1), emit_strength=.5)
    glass = B.mat("BoxG", (.85, .95, 1), .03, coat=1, alpha=.10)
    W, H = .46, .78
    lid_t = S.cue("hundreds")
    for x in (-W, W):
        for y in (-W, W):
            o = B.prim("cube", "E", frame, (x, y, H / 2), size=1)
            o.scale = (.032, .032, H)
    lid = B.empty("Lid")
    for x, y, sx, sy in ((0, -W, 2 * W, .022), (0, W, 2 * W, .022), (-W, 0, .022, 2 * W), (W, 0, .022, 2 * W)):
        o = B.prim("cube", "E", frame, (x, y, .011), size=1)
        o.scale = (sx, sy, .022)
        o = B.prim("cube", "E", frame, (x, y, 0), size=1)
        o.scale = (sx + .022, sy + (.022 if sy > 1 else 0), .028)
        o.parent = lid
    o = B.prim("cube", "LidG", glass, (0, 0, 0), size=1)
    o.scale, o.parent = (2 * W, 2 * W, .01), lid
    o.visible_shadow = False
    for y in (-W, W):
        o = B.prim("cube", "Wg", glass, (0, y, H / 2), size=1)
        o.scale = (2 * W, .008, H)
        o.visible_shadow = False
    B.track(lid, "location", lambda t: (.9 * max(0, t - lid_t), 0, H + 5.2 * max(0, t - lid_t) - 1.2 * max(0, t - lid_t) ** 2 + .012 * abs(sin(t * 40)) * (h < t < lid_t)), S)
    B.track(lid, "rotation_euler", lambda t: (.8 * max(0, t - lid_t), 1.9 * max(0, t - lid_t), 0), S)
    cloud(S, h, lid_t, W, H)
    cam(S, lambda t: (orbit((0, 0, .62 + .25 * smooth(t, lid_t, S.dur)), 4.0 + 1.1 * smooth(t, h + .3, S.dur), 18 - 6 * t, 9), (0, 0, .62 + .62 * smooth(t, lid_t, S.dur))), 50, 5.6, win=-.10)


def cloud(S, h, lid_t, W, H):
    """The baked puff (sim.py --kind puff): starts at time h."""
    v = bpy.data.volumes.new("Puff")
    v.filepath = os.path.join(HERE, "out", "sim", "puff1", "data", "fluid_data_0001.vdb")
    v.is_sequence, v.sequence_mode = True, "CLIP"
    big = lambda t: 1 + .75 * smooth(t, lid_t, S.dur)
    v.frame_duration, v.frame_offset, v.frame_start = 110, 0, round(h * 30)
    ob = B.link(bpy.data.objects.new("Puff", v))
    B.track(ob, "location", lambda t: (-1.8 * big(t), -1.5 * big(t), -.04), S)
    B.track(ob, "scale", lambda t: (big(t),) * 3, S)
    v.velocity_grid = "none"
    m, _ = steam_mat("PuffSteam", 75, .14, 1.8)
    v.materials.append(m)
    S.after_engine = getattr(S, "after_engine", []) + [vol_settings, no_blur]


@B.shot("s20", C, 16)
def s20(S):
    """Up goes the water: the column leaves the ground."""
    light(S)
    u = S.cue("up") - .02
    Land(S, people=7, look=lambda t: .7 * smooth(t, u, u + .4), arm=lambda t: .9 * smooth(t, u + .1, u + .4), jump=lambda t: .7 * smooth(t, u + .2, u + .5),
         hot=lambda t: HOTZ + .4, flash=lambda t: -2.55, heat=lambda t: 1.2, glow=lambda t: 1.2, surface=False)
    rising(S, 40, 20, -2.5, .34, (3.0, 4.6), (.03, .07), grow=.5)
    column(S, 10 - u * 30)
    spray(S, 4200, 2, height=3.9, t0=u, life=3.0, g=4.2, size=(.008, .022))
    cam(S, lambda t: (orbit((0, 0, .55 + .45 * smooth(t, u, S.dur)), 12.4 - .4 * t, -4 + 3 * t, 5), (0, 0, .45 + .5 * smooth(t, u, S.dur))), 50, shake=.02)


@B.shot("s21", C, 16)
def s21(S):
    """From the visitors' feet, looking up and up."""
    light(S)
    Land(S, openk=lambda t: 0, people=8, look=lambda t: .9, arm=lambda t: .75 + .2 * sin(t * 8), jump=lambda t: .4, water=False)
    column(S, 60)
    spray(S, 8000, 3, height=3.9)
    cam(S, lambda t: ((1.75 - .2 * t, -3.6 + .25 * t, .50 + .15 * t), (.10, .2, 1.0 + 1.35 * smooth(t, .1, S.dur))), 30, win=.10, shake=.012)


@B.shot("s22", C, 16)
def s22(S):
    """A measuring pole climbs beside the jet to 130 feet."""
    light(S)
    Land(S, openk=lambda t: 0, people=8, look=lambda t: .8, arm=lambda t: .8, water=False)
    column(S, 118, dens=13)
    spray(S, 6000, 44, height=3.95, spread=.035, size=(.007, .014), name="Core")
    spray(S, 8000, 4, height=3.95)
    top = 3.80                                  # 130 ft = 39.6 m
    k = lambda t: out(t, -.10, .34, 2)
    wh, rd = B.mat("PoleW", (.95, .95, .92), .4, emit=(1, 1, 1), emit_strength=.15), B.mat("PoleR", (.90, .05, .02), .4, coat=.4, emit=(1, .03, .01), emit_strength=.35)
    for i in range(13):
        o = B.prim("cube", "Seg", rd if i % 2 else wh, (-1.05, -.9, .02 + top / 13 * (i + .5)), size=1)
        o.scale = (.085, .085, top / 13)
        B.track(o, "scale", lambda t, i=i: (.085, .085, top / 13 * clamp(k(t) * 13 - i, .0005, 1)), S)
        B.track(o, "location", lambda t, i=i: (-1.05, -.9, .02 + top / 13 * (i + .5 * clamp(k(t) * 13 - i))), S)
    f = B.prim("cube", "Flag", rd, (0, 0, 0), size=1)
    f.scale = (1.5, .02, .05)
    B.track(f, "location", lambda t: (-.35, -.9, .03 + top * k(t)), S)
    cam(S, lambda t: (orbit((-.1, 0, 2.0), 9.6 - .35 * t, -10 + 5 * t, 3), (-.1, 0, 1.85)), 50, shake=.008)


@B.shot("s23", C, 16)
def s23(S):
    """The jet sinks; in the pipe the water is lower and no longer glows as hot."""
    light(S)
    Land(S, people=7, look=lambda t: .5 - .4 * t / S.dur, hot=lambda t: -1.2, level=lambda t: lerp(.05, -1.95, smooth(t, 0, S.dur)),
         flash=lambda t: lerp(-2.45, -1.75, smooth(t, 0, S.dur * .8)), glow=lambda t: 1.1 - .35 * t / S.dur, heat=lambda t: .9 - .35 * t / S.dur)
    rising(S, 26, 23, -2.4, .3, (2.0, 3.0), (.02, .05), when=lambda t: 1 - smooth(t, .4, S.dur), grow=.5)
    column(S, 238, dens_fn=lambda t: 1 - .88 * smooth(t, .3, S.dur))
    spray(S, 3000, 5, height=1.9, t1=.5, life=1.4, g=4.6)
    spray(S, 900, 55, height=.8, t0=.6, t1=1.5, life=.9, g=5, name="Sink")
    wide(S, 8, 1, 12.6, .55, .4, 7, win=-.10)


@B.shot("s24", C, 16)
def s24(S):
    """A last dribble at the vent, then nothing."""
    light(S)
    Land(S, openk=lambda t: 0, people=7, look=lambda t: -.1, water=False)
    spray(S, 160, 6, height=.36, spread=.22, life=.8, g=2.6, t0=-1, t1=.22, size=(.007, .016))
    spray(S, 60, 7, height=.16, spread=.3, life=.6, g=2.6, t0=.45, t1=.55, size=(.007, .014), name="Last")
    column(S, 288, dens_fn=lambda t: .16 - .13 * t / S.dur)
    cam(S, lambda t: (orbit((0, 0, .45), 4.0 + .35 * t, 16 - 6 * t, 14), (0, 0, .52)), 50, wout=.10)


@B.shot("s25", C, N)
def s25(S):
    """Water trickles in from the sides and the level climbs back up the pipe."""
    light(S, 3.8)
    lv = lambda t: lerp(-1.95, -.10, smooth(t, -.1, S.dur + .15))
    Land(S, people=5, trees=50, hot=lambda t: lerp(-1.3, -3.6, smooth(t, .05, .95)), level=lv, glow=lambda t: .95, heat=lambda t: .45)
    wm = B.mat("Seep", (.03, .36, .80), .05, coat=1, emit=(.03, .34, .75), emit_strength=.5)
    for i, (s, z) in enumerate(((-1, -.28), (1, -.95), (-1, -1.28), (1, -.10))):      # seams of water in the rock
        cu = bpy.data.curves.new("Seep", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .026, 5
        sp = cu.splines.new("NURBS")
        pts = [(s * (pipe_w(z) - .03 + .16 * j), -.012, z + .045 * j + .05 * sin(j * 2.2 + i)) for j in range(9)]
        sp.points.add(len(pts) - 1)
        sp.use_endpoint_u = True
        for q, p in zip(sp.points, pts):
            q.co = (*p, 1)
            q.radius = 1.1 - .09 * pts.index(p)
        cu.materials.append(wm)
        B.link(bpy.data.objects.new("Seep", cu))
        for j in range(9):                      # drops falling from each seam to the rising surface
            b0 = -.3 + j * .24 + .05 * i
            x = s * (pipe_w(z) - .045)
            o = bubble(S, wm, lambda t, b0=b0, z=z, x=x: (x * (1 - .25 * clamp(t - b0)), -.07, max(lv(t), z - 2.6 * max(0, t - b0) ** 2)),
                       lambda t, b0=b0, z=z: (.020, .020, .034) if t > b0 and z - 2.6 * (t - b0) ** 2 > lv(t) else (.0005,) * 3, "Dr")
    cam(S, lambda t: (orbit((0, 0, -.85), 4.7 - .25 * t, -12 + 6 * t, 4), (0, 0, -.85)), 50, win=-.10)


@B.shot("s26", C, N)
def s26(S):
    """The rock glows and the deep water turns orange again."""
    light(S, 3.0)
    h = S.cue("heats") - .1
    heat = lambda t: .45 + .85 * smooth(t, h - .2, h + .5) + .18 * sin(t * 7)
    Land(S, people=0, trees=0, heat=heat, hot=lambda t: -3.2 + 1.65 * smooth(t, h - .1, S.dur))
    rising(S, 14, 26, -2.66, -1.4, (.3, .6), (.006, .013), when=lambda t: smooth(t, h + .2, S.dur), grow=-.5)
    l = B.area("Ember", (0, -1.5, -3.6), (0, 0, -2.6), 0, 1.4, (1, .32, .06))
    l.visible_glossy = False
    B.track(l.data, "energy", lambda t: 20 * heat(t), S)
    cam(S, lambda t: (orbit((0, 0, -2.2), 3.9 - .3 * t, 10 - 5 * t, 3), (0, 0, -2.2)), 50)


@B.shot("s27", C, N)
def s27(S):
    """The same view as before: the whole geyser, quiet, loaded."""
    light(S)
    Land(S, people=7, hot=lambda t: HOTZ, look=lambda t: -.2)
    wisps(S, 5, 27, (0, 0, .4), r1=.3, strength=.3)
    rising(S, 8, 27, -2.6, -1.5, (.2, .4), (.006, .012), grow=.2)
    squashed(S, -2.25, lambda t: .10 + .015 * sin(t * 8), lambda t: .7 + .15 * sin(t * 8 + 1))
    k = lambda t: smooth(t, .1, S.dur)
    cam(S, lambda t: (orbit((0, 0, .05 - 1.35 * k(t)), 12.6 - 5.6 * k(t), -5 + 3 * t, 9 - 4 * k(t)), (0, 0, .05 - 1.35 * k(t))), 50, win=.10)


@B.shot("s28", C, N)
def s28(S):
    """Blue over orange: the same blocks of water land again and flatten the bubble."""
    light(S, 3.8)
    q = S.cue("down")
    Land(S, people=0, trees=30, hot=lambda t: HOTZ, glow=lambda t: 1 + .1 * sin(t * 9))
    squashed(S, -2.05, lambda t: .14 + .012 * sin(t * 9), lambda t: .15 + .75 * out(t, q, q + .12, 2))
    water_blocks(S, [-9, .02, .16, q])
    cam(S, lambda t: (orbit((0, 0, -1.50), 5.7 - .25 * t, 8 - 4 * t, 4), (0, 0, -1.48 + thump(t, [q], .03))), 50)


@B.shot("s29", C, 16)
def s29(S):
    """A little spills. Then it goes: back to the first frame."""
    light(S)
    a, u = S.cue("little") - .05, S.cue("out") + .12
    Land(S, people=8, look=lambda t: .7 * smooth(t, u, u + .4), arm=lambda t: .9 * smooth(t, u + .1, u + .4), jump=lambda t: .8 * smooth(t, u + .2, u + .5),
         hot=lambda t: HOTZ + .3 * smooth(t, u - .4, u), flash=lambda t: lerp(1.2, -2.5, smooth(t, u - .55, u + .25)), glow=lambda t: 1.1)
    spray(S, 2200, 29, height=.75, spread=.38, life=1.5, t0=a, t1=a + .30, size=(.006, .015), origin=(0, 0, .34), name="Spill")
    rising(S, 40, 29, -2.4, .3, (2.2, 3.8), (.03, .07), when=lambda t: smooth(t, u - .4, u), grow=.5)
    column(S, 10 - u * 30)
    spray(S, 4200, 2, height=3.9, t0=u, life=3.0, g=4.2, size=(.008, .022))
    cam(S, lambda t: (orbit((0, 0, .25 + .75 * smooth(t, u, S.dur)), 9.4 - .8 * smooth(t, 0, u) + 3.6 * smooth(t, u, S.dur), -7 + 2.2 * t, 9 - 3 * smooth(t, u, S.dur)),
                      (0, 0, .15 + .75 * smooth(t, u, S.dur))), 50, win=-.10, shake=.004)


if __name__ == "__main__":
    B.main(HERE)
