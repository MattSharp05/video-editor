"""How a microwave heats soup: 22 shots. Units, colours and models: parts.py (1 unit = 1 cm).

    Blender -b --factory-startup -P scenes.py -- --shot s05 [--frames all] [--scale 100] [--resume]

Every motion is a function of seconds into the shot, cued by spoken words (S.cue), so a new take only changes shots.json.
The waves are drawn pink (they can't be seen). Their bounce in the metal box is computed, not placed: each wall's echo is a
shell centred on the source's mirror image in that wall, so every front leaves a wall at the right place and time.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *   # noqa: F401,F403,E402

X0, X1, Y0, Y1, Z0, Z1 = CAV
MOUTH = (X1 - .1, 0.0, 20.0)                 # the waveguide's mouth behind the mica
BOWL_AT = (PLATE[0], PLATE[1], PLATE[2])
SOUP_C = (PLATE[0], PLATE[1], PLATE[2] + 3.4)
C_WAVE = 15.0                                # drawn speed of the wave fronts, cm per second (slowed a great deal)


# ---------- helpers ----------
def spin_plate(mw, S, t0=0.0, rate=.30):
    B.track(mw.plate_root, "rotation_euler", lambda t: (0, 0, rate * (t + t0)), S)


def oven_bowl(mw, S, t0=0.0, cut=False):
    root, soup = bowl((0, 0, PLATE[2]), cut)
    root.parent = mw.plate_root
    spin_plate(mw, S, t0)
    return root, soup


def shimmer(soup, S, k=lambda t: 1.0):
    """Moves the soup's surface ripples (its bump noise) so the soup looks alive."""
    nt = soup.active_material.node_tree
    mp = N(nt, "Mapping")
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    for n in nt.nodes:
        if n.type == "TEX_NOISE" and n.inputs["Scale"].default_value == 9:
            nt.links.new(tc.outputs["Object"], mp.inputs[0])
            nt.links.new(mp.outputs[0], n.inputs["Vector"])
    B.track(mp.inputs["Location"], "default_value", lambda t: (0, 0, .5 * t * k(t)), S)


def puff_mat(name, seed, light=1.0):
    """A soft white puff (from the popcorn film): opaque in the middle, gone at the rim, broken up by noise."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    Nn, L = nt.nodes.new, nt.links.new
    lw = Nn("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = .5
    inv = Nn("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
    L(lw.outputs["Facing"], inv.inputs[1])
    pw = Nn("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    L(inv.outputs[0], pw.inputs[0])
    tc, mp, nz, mr = Nn("ShaderNodeTexCoord"), Nn("ShaderNodeMapping"), Nn("ShaderNodeTexNoise"), Nn("ShaderNodeMapRange")
    mp.inputs["Location"].default_value = (seed * 3.7, 0, 0)
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.7, 4
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .38, .64
    L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], nz.inputs["Vector"]); L(nz.outputs[0], mr.inputs["Value"])
    a1, a2 = Nn("ShaderNodeMath"), Nn("ShaderNodeMath")
    a1.operation = a2.operation = "MULTIPLY"
    L(pw.outputs[0], a1.inputs[0]); L(mr.outputs[0], a1.inputs[1])
    L(a1.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = 0
    df, em, ad, tr, mx, o = (Nn("ShaderNodeBsdfDiffuse"), Nn("ShaderNodeEmission"), Nn("ShaderNodeAddShader"),
                             Nn("ShaderNodeBsdfTransparent"), Nn("ShaderNodeMixShader"), Nn("ShaderNodeOutputMaterial"))
    df.inputs["Color"].default_value = (.5, .5, .5, 1)
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (.92, .96, 1, 1), .42 * light
    L(df.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1])
    L(a2.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(ad.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    return m, a2.inputs[1], mp


def steam(S, n, seed, birth, life, vel, r0, r1, origin, spread=.6, strength=.5, light=1.0, parent=None):
    """Soft rising puffs. birth(i) -> seconds. Each rises, swells and thins out."""
    r = random.Random(seed)
    for i in range(n):
        b0 = birth(i)
        o = Vector(origin(i) if callable(origin) else origin) + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .3))) * spread
        v = Vector(vel) * r.uniform(.75, 1.25) + Vector((r.gauss(0, .3), r.gauss(0, .3), 0))
        m, dens, mp = puff_mat(f"Puff{seed}_{i}", r.uniform(0, 30), light)
        for q in range(3):
            ob = B.prim("ico_sphere", f"PuffO{seed}_{i}_{q}", m, o, subdivisions=3, radius=1)
            ob.visible_shadow = False
            if parent:
                ob.parent = parent
            jt = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))) * .45
            sz = r.uniform(.7, 1.1)
            rad = lambda t, b0=b0, sz=sz: (r0 + (r1 - r0) * B.out((t - b0) / life, 0, 1, 2)) * sz
            alive = lambda t, b0=b0: 0 < (t - b0) / life < 1
            B.track(ob, "location", lambda t, o=o, v=v, b0=b0, jt=jt, rad=rad: o + v * B.out((t - b0) / life, 0, 1, 2) * life + jt * rad(t), S, step=2)
            B.track(ob, "scale", lambda t, rad=rad, alive=alive: (max(.001, rad(t) * alive(t)),) * 3, S, step=2)
        B.track(dens, "default_value", lambda t, b0=b0: min(1, strength * 1.5) * B.smooth((t - b0) / life, 0, .15) * (1 - B.smooth((t - b0) / life, .35, 1)), S)


def front_mat(name, box, k=6.0):
    """A pink wave front: bright at its rim (where we look along it), see-through elsewhere, shown only inside box
    (x0, x1, y0, y1, z0, z1, world). Returns (material, strength socket)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    lw = N(nt, "LayerWeight")
    lw.inputs["Blend"].default_value = .30
    rim = math_(nt, "POWER", lw.outputs["Facing"], 2.6)
    geo, sp = N(nt, "NewGeometry"), N(nt, "SeparateXYZ")
    nt.links.new(geo.outputs["Position"], sp.inputs[0])
    inside = None
    for ax, lo, hi in (("X", box[0], box[1]), ("Y", box[2], box[3]), ("Z", box[4], box[5])):
        a = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", sp.outputs[ax], lo), math_(nt, "LESS_THAN", sp.outputs[ax], hi))
        inside = a if inside is None else math_(nt, "MULTIPLY", inside, a)
    val = N(nt, "Value")
    val.outputs[0].default_value = 1.0
    alpha = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", math_(nt, "ADD", math_(nt, "MULTIPLY", rim, .9), .012), inside), val.outputs[0], clamp=True)
    em, tr, mx, ad, o = N(nt, "Emission"), N(nt, "BsdfTransparent"), N(nt, "MixShader"), N(nt, "AddShader"), N(nt, "OutputMaterial")
    em.inputs["Color"].default_value = (*MAGENTA, 1)
    nt.links.new(math_(nt, "MULTIPLY", alpha, k), em.inputs["Strength"])
    nt.links.new(em.outputs[0], ad.inputs[0])
    nt.links.new(tr.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], o.inputs["Surface"])
    return m, val.outputs[0]


def mirror_sources(p, walls=("x0", "y0", "y1", "z0", "z1")):
    """The source and its first mirror images in the box's walls (x1 holds the source itself)."""
    x, y, z = p
    out = [Vector(p)]
    W = {"x0": (2 * X0 - x, y, z), "x1": (2 * X1 - x, y, z), "y0": (x, 2 * Y0 - y, z), "y1": (x, 2 * Y1 - y, z),
         "z0": (x, y, 2 * Z0 - z), "z1": (x, y, 2 * Z1 - z)}
    out += [Vector(W[w]) for w in walls]
    return out


def fronts(S, src, box, t0=0.0, every=.42, n=8, c=C_WAVE, k=5.0, rmax=60, walls=("x0", "y0", "y1", "z0", "z1"), on=lambda t: 1.0, name="F", echo=.5):
    """Trains of pink fronts leaving src at t0, t0+every...; with their echoes from the walls (weaker). Shown only inside box."""
    for i in range(n):
        tb = t0 + i * every
        mats = []
        for j, w in enumerate((1.0, echo)):
            m, val = front_mat(f"{name}M{i}_{j}", box, k * w)
            B.track(val, "default_value", lambda t, tb=tb: on(t) * B.smooth(t, tb, tb + .12) * max(0.0, 1 - (t - tb) * c / rmax), S)
            mats.append(m)
        for j, p in enumerate(mirror_sources(src, walls)):
            m = mats[min(j, 1)]
            ob = B.prim("uv_sphere", f"{name}{i}_{j}", m, tuple(p), segments=72, ring_count=36, radius=1)
            ob.visible_shadow = False
            ob.visible_diffuse = ob.visible_glossy = False
            B.track(ob, "scale", lambda t, tb=tb: ((max(.01, (t - tb) * c) if tb < t < tb + rmax / c else .001),) * 3, S)


def glow_add(name, color):
    """Light that adds to what is behind it and fades to nothing (an emission-only glow goes dark as it dims).
    Returns (material, strength socket)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em, tr, ad, o = N(nt, "Emission"), N(nt, "BsdfTransparent"), N(nt, "AddShader"), N(nt, "OutputMaterial")
    em.inputs["Color"].default_value = (*color, 1)
    nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs["Surface"])
    return m, em.inputs["Strength"]


def card_light(name, loc, target, power, size, color=(1, 1, 1)):
    a = B.area(name, loc, target, power, size, color)
    a.visible_glossy = False
    a.visible_camera = False
    return a


# ---------- the push and the water bits ----------
def push_of(S, t1, t2):
    """The waves' push in the soup: +1 = up. Up on the word at t1, down on the word at t2, and on swinging."""
    T = max(.6, t2 - t1)
    return lambda t: math.cos(pi * (t - t1) / T)


def arrow(S, E, loc=(-4.2, 0, 0), scale=1.0):
    """A big pink arrow whose length and direction follow E(t) (the push)."""
    R = B.empty("Arrow", loc)
    R.scale = (scale,) * 3
    pm = glow("ArrowM", MAGENTA, 1.3, clip=False)
    sh = B.prim("cylinder", "ArrowShaft", pm, (0, 0, .5), radius=.16, depth=1, vertices=32)
    hd = B.prim("cone", "ArrowHead", pm, (0, 0, 1.18), radius1=.42, radius2=0, depth=.7, vertices=32)
    ax = B.empty("ArrowAxis")
    ax.parent = R
    sh.parent = hd.parent = ax
    B.track(ax, "scale", lambda t: (1, 1, max(.06, abs(E(t))) * 2.2), S)
    B.track(ax, "rotation_euler", lambda t: (0 if E(t) >= 0 else pi, 0, 0), S)
    L = B.point("ArrowL", loc, 0, .5, MAGENTA)
    B.track(L.data, "energy", lambda t: 1.2 * abs(E(t)), S)
    return R


def soup_world(k=1.0):
    """Inside the soup: a green glow all round, soft specks drifting out of focus."""
    B.world((.10, .42, .04), 1.0 * k, (.42, .86, .16))
    r = random.Random(11)
    sm = glow("SpeckM", (.75, 1.0, .45), 1.2, clip=False)
    for i in range(70):
        p = (r.uniform(-14, 14), r.uniform(4, 30), r.uniform(-12, 12))
        o = B.prim("uv_sphere", f"Speck{i}", sm, p, radius=r.uniform(.05, .16), segments=12, ring_count=6)
        o.visible_shadow = False
    k_, f_, m_ = lights((0, 0, 0), 12, key=.9, fill=1.2, rim=1.2)
    return k_


class Crowd:
    """Water bits filling the view. Each turns about y (the camera looks along +y): d(theta)/dt = -kappa * E(t) * sin(theta),
    the turn a push gives a plus-minus pair, with drag. Angles are integrated once per frame, then keyed."""

    def __init__(self, S, E, n=40, box=(-6.5, 6.5, 0, 9, -8, 8), kappa=2.2, seed=5, size=1.0, jig=lambda t: 0.0, heat=lambda t: 0.0, signs=True, keep=None):
        r = random.Random(seed)
        self.bits = []
        pts = []
        tries = 0
        while len(pts) < n and tries < 5000:
            tries += 1
            p = Vector((r.uniform(box[0], box[1]), r.uniform(box[2], box[3]), r.uniform(box[4], box[5])))
            if keep and not keep(p):
                continue
            if all((p - q).length > 2.4 * size for q in pts):
                pts.append(p)
        dt = 1 / B.FPS / 4
        for i, p in enumerate(pts):
            th0 = r.uniform(-pi, pi)
            ang, th = {}, th0
            for f in range(-1, S.n + 2):
                t = f / B.FPS
                for _ in range(4):
                    th += -kappa * E(t) * math.sin(th) * dt
                ang[f] = th
            ph = [r.uniform(0, 6.3) for _ in range(6)]
            R = water(f"W{i}", tuple(p), size, signs=signs)
            B.track(R, "rotation_euler", lambda t, ang=ang, ph=ph: (0, ang[min(S.n + 1, max(-1, round(t * B.FPS)))] + jig(t) * .35 * math.sin(9 * t + ph[3]), 0), S)
            B.track(R, "location", lambda t, p=p, ph=ph: p + Vector((math.sin(7.3 * t + ph[0]), math.sin(8.1 * t + ph[1]) * .5, math.sin(6.7 * t + ph[2]))) * jig(t) * .28 * size, S)
            self.bits.append(R)
        # heat: the bits' own colours warm towards orange, and an orange glow grows among them
        # (the plus ends go white -> orange; the blue ends stay blue: a blue-orange mix would pass through lilac)
        m = B.CACHE.get("M:HydM")
        if m and heat(S.dur) > 0:
            b = B.bsdf(m)
            b.inputs["Emission Color"].default_value = (*ORANGE, 1)
            B.track(b.inputs["Base Color"], "default_value", lambda t: (*B.lerp(PEARL, ORANGE, .9 * heat(t)), 1), S)
            B.track(b.inputs["Emission Strength"], "default_value", lambda t: .8 * heat(t), S)
            wm = next((n for n in bpy.context.scene.world.node_tree.nodes if n.type == "MIX"), None)
            if wm:
                def path(h, c0, c1, c2):          # green -> lemon -> orange (a straight mix goes olive)
                    h = h ** .7
                    return B.lerp(c0, c1, h / .5) if h < .5 else B.lerp(c1, c2, (h - .5) / .5)
                B.track(wm.inputs["A"], "default_value", lambda t: (*path(heat(t), (.10, .42, .04), (.70, .62, .02), (.85, .25, .02)), 1), S)
                B.track(wm.inputs["B"], "default_value", lambda t: (*path(heat(t), (.42, .86, .16), (1.0, .92, .25), (1.0, .62, .12)), 1), S)
        self.heatL = B.point("HeatL", ((box[0] + box[1]) / 2, box[2] + 2, 0), 0, 4, ORANGE)
        B.track(self.heatL.data, "energy", lambda t: 900 * heat(t), S)


def heat_soup_mat(S, wave, front, pinkband=1.0):
    """Section of the soup in the half-bowl shots. Depth d = distance in from the nearest surface (side, bottom, top):
    pink where the waves still are (fading within about one inch), orange where heat has reached (d < front(t))."""
    m = B.mat("HotSoupM", SOUP, .25, sss=.0, noise=(3, (.30, .70, .08), .4))
    nt = m.node_tree
    b = B.bsdf(m)
    tc, sp = N(nt, "TexCoord"), N(nt, "SeparateXYZ")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    r = math_(nt, "SQRT", math_(nt, "ADD", math_(nt, "MULTIPLY", sp.outputs["X"], sp.outputs["X"]), math_(nt, "MULTIPLY", sp.outputs["Y"], sp.outputs["Y"])))
    fc = N(nt, "FloatCurve")
    cv = fc.mapping.curves[0]
    pts = [(1.05, 2.4), (1.5, 4.2), (3.4, 6.0), (6.2, 7.3), (7.0, 7.6)]       # inside wall radius against height
    cv.points[0].location, cv.points[1].location = (pts[0][0] / 8, pts[0][1] / 8), (pts[-1][0] / 8, pts[-1][1] / 8)
    for z, rr in pts[1:-1]:
        cv.points.new(z / 8, rr / 8)
    fc.mapping.clip_max_y = 1
    fc.mapping.update()
    fc.inputs["Factor"].default_value = 1
    nt.links.new(math_(nt, "DIVIDE", sp.outputs["Z"], 8), fc.inputs["Value"])
    R = math_(nt, "MULTIPLY", fc.outputs[0], 8)
    d_side = math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", R, r), .85)
    d_bot = math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", sp.outputs["Z"], 1.1), 1.6)
    d_top = math_(nt, "SUBTRACT", SOUP_TOP, sp.outputs["Z"])
    d = math_(nt, "MINIMUM", math_(nt, "MINIMUM", d_side, d_bot), d_top)
    wv, fv = N(nt, "Value"), N(nt, "Value")
    hot = math_(nt, "SUBTRACT", 1, math_(nt, "DIVIDE", math_(nt, "SUBTRACT", d, fv.outputs[0]), .9), clamp=True)
    pink = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", math_(nt, "EXPONENT", math_(nt, "MULTIPLY", d, -1.15)), wv.outputs[0]), math_(nt, "SUBTRACT", 1, hot))
    mp_ = N(nt, "Mix", data_type="RGBA")
    mp_.inputs["A"].default_value, mp_.inputs["B"].default_value = (*SOUP, 1), (*MAGENTA, 1)
    nt.links.new(math_(nt, "MULTIPLY", pink, .75, clamp=True), mp_.inputs["Factor"])
    mx = N(nt, "Mix", data_type="RGBA")
    nt.links.new(mp_.outputs["Result"], mx.inputs["A"])
    mx.inputs["B"].default_value = (*ORANGE, 1)
    nt.links.new(math_(nt, "MULTIPLY", hot, .9), mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], b.inputs["Base Color"])
    em = N(nt, "Mix", data_type="RGBA")
    em.inputs["A"].default_value, em.inputs["B"].default_value = (*ORANGE, 1), (*MAGENTA, 1)
    ratio = math_(nt, "DIVIDE", pink, math_(nt, "ADD", math_(nt, "ADD", pink, math_(nt, "MULTIPLY", hot, .6)), .001), clamp=True)
    nt.links.new(ratio, em.inputs["Factor"])
    nt.links.new(em.outputs["Result"], b.inputs["Emission Color"])
    nt.links.new(math_(nt, "ADD", math_(nt, "MULTIPLY", pink, 1.1 * pinkband), math_(nt, "MULTIPLY", hot, .9)), b.inputs["Emission Strength"])
    B.track(wv.outputs[0], "default_value", wave, S)
    B.track(fv.outputs[0], "default_value", front, S)
    return finish(m, (.20, .55, .06), clip=False)


# ---------- shots ----------
@shot("s01", 28)
def s01(S):
    """Hook: the lit oven with its door away; the bowl turns on its plate, the soup shimmers, a wisp of steam. No pink yet."""
    kitchen()
    mw = Microwave(S, door_on=False)
    root, soup = oven_bowl(mw, S)
    shimmer(soup, S)
    steam(S, 4, 1, lambda i: 1.2 + i * .35, 2.2, (0, 0, 4.0), .8, 3.0, lambda i: (BOWL_AT[0] + (i - 1.5) * 1.6, 0, BOWL_AT[2] + 5.8), .8, .35)
    lights((-7, 0, 9), 30, key=.45, fill=.55, rim=.8)
    cam(S, lambda t: (B.lerp((-2.5, -36, 17.5), (-3.5, -31, 16.0), B.smooth(t, 0, S.dur)), (-7, 0, 9.0)), 30, 5.6, focus=lambda t: SOUP_C)


@shot("s02", 28)
def s02(S):
    """'It heats your soup by shaking its water': close over the soup; steam lifts on 'shaking'."""
    kitchen()
    mw = Microwave(S, door_on=False)
    root, soup = oven_bowl(mw, S, 2.4)
    shimmer(soup, S, lambda t: 1 + 2 * B.smooth(t, S.cue("shaking") - .3, S.cue("shaking") + .4))
    sh = S.cue("shaking")
    steam(S, 7, 2, lambda i: sh - .6 + i * .22, 2.2, (0, 0, 4.5), .7, 3.4, lambda i: (BOWL_AT[0] + (i % 3 - 1) * 2.2, (i % 2 - .5) * 2, BOWL_AT[2] + 5.9), .9, .55)
    lights((-7, 0, 9), 30, key=.45, fill=.55, rim=.8)
    cam(S, lambda t: (B.lerp((-4.5, -15.5, 15.5), (-5.5, -13.0, 14.4), B.smooth(t, 0, S.dur)), (-7, 0, 9.6)), 38, 4.0)


@shot("s03", 28)
def s03(S):
    """The slice: a cut sweeps through the closed oven from the front; the camera falls towards the tube's bay."""
    State.cut, sock = shared_value("Cut", -30)
    t0 = .15
    t1 = S.cue("tube") + .15
    B.track(sock, "default_value", lambda t: B.lerp(-23.0, 0.0, B.smooth(t, t0, t1)), S)
    kitchen()
    mw = Microwave(S, tube_S=S, spin=lambda t: 2.4 * t, on=lambda t: B.smooth(t, t1, t1 + .4))
    root, soup = oven_bowl(mw, S, 4.8)
    shimmer(soup, S)
    steam(S, 4, 3, lambda i: i * .5, 2.4, (0, 0, 4.0), .7, 3.0, lambda i: (BOWL_AT[0] + (i - 1.5) * 1.6, 0, BOWL_AT[2] + 5.8), .8, .35)
    lights((0, 0, 15), 70, key=.8, fill=.7, rim=.9)
    cam(S, lambda t: (B.lerp(orbit((4, 0, 15), 96, -10, 14), orbit((14, 0, 19), 52, -4, 8), B.smooth(t, .2, S.dur)),
                      B.lerp((2, 0, 15), (15, 0, 19), B.smooth(t, .2, S.dur))), 40)


@shot("s04", 28)
def s04(S):
    """'The magnet swings tiny bits of electricity': the tube, cut along its axis; push into the copper block as the electrons start."""
    State.cut, sock = shared_value("Cut", 0.0)
    on = lambda t: B.smooth(t, S.cue("tiny") - .2, S.cue("electricity") + .2)
    kitchen()
    mw = Microwave(S, tube_S=S, spin=lambda t: 2.6 * t, on=on, panel=False)
    # the magnet rings light up as "magnet" is said, so the card points at them and not at the whole tube
    mb = B.bsdf(B.CACHE["M:MagnetM"])
    mb.inputs["Emission Color"].default_value = (1.0, .86, .62, 1)
    mg = S.cue("magnet")
    lit = lambda t: B.smooth(t, mg - .1, mg + .15) * (1 - .55 * B.smooth(t, mg + 1.6, mg + 2.4))
    B.track(mb.inputs["Emission Strength"], "default_value", lambda t: 2.2 * lit(t), S)
    # the camera sees the rings' cut faces, which finish() paints with a flat emission: light those too
    for e in [n for n in B.CACHE["M:MagnetM"].node_tree.nodes if n.type == "EMISSION"]:
        base = e.inputs["Color"].default_value[:3]
        B.track(e.inputs["Color"], "default_value", lambda t, base=base: (*B.lerp(base, (1.0, .30, .22), lit(t)), 1), S)
    lights(MAG, 26, key=.8, fill=1.0, rim=1.0)
    card_light("TubeFill", (MAG[0] - 6, -14, MAG[2] + 6), MAG, 3500, 8, (1.0, .9, .8))
    # two cream arrows point down at the rings while "magnet" is said; the camera holds wide until they go
    am = glow("MagArrowM", (1.0, .95, .85), 3.0, clip=False)
    for sx in (-1, 1):
        A = B.empty(f"MagArrow{sx}", (MAG[0] + sx * 3.3, -1.0, MAG[2] + 6.6))
        B.prim("cylinder", f"MagArrowShaft{sx}", am, (0, 0, .9), radius=.22, depth=1.8, vertices=24).parent = A
        hd = B.prim("cone", f"MagArrowHead{sx}", am, (0, 0, -.45), radius1=.62, radius2=0, depth=.9, vertices=24)
        hd.rotation_euler = (pi, 0, 0)
        hd.parent = A
        for c in A.children:
            c.visible_shadow = False
            B.visible(c, lambda t: mg - .05 < t < mg + 1.3, S)
        B.track(A, "location", lambda t, sx=sx: (MAG[0] + sx * 3.3, -1.0, MAG[2] + 6.6 + .35 * math.sin(9 * t)), S)
    k = lambda t: B.smooth(t, mg + 1.1, S.dur)
    cam(S, lambda t: (B.lerp(orbit(MAG, 30, 18, 16), orbit((MAG[0] - .3, 0, MAG[2]), 16.5, 6, 6), k(t)),
                      B.lerp(MAG, (MAG[0] - .3, 0, MAG[2]), k(t))), 45, 6.0)


@shot("s05", 32)
def s05(S):
    """'called electrons, in circles': end-on into the copper block; gold spokes whirl round the rod."""
    State.cut, sock = shared_value("Cut", -.02)
    B.world((1.0, .62, .42), .55, (1.0, .80, .60))
    Core(S, lambda t: 2.6 * (t + 2.6))
    lights((0, 0, 0), 9, key=1.4, fill=2.0, rim=1.5)
    card_light("CoreFace", (0, -9, 2), (0, 0, 0), 900, 6, (1.0, .92, .82))
    cam(S, lambda t: (B.lerp(orbit((0, 0, 0), 8.2, 12, 10), orbit((0, 0, 0), 6.6, 4, 4), B.smooth(t, 0, S.dur)), (0, 0, 0)), 50, 5.6)


@shot("s06", 32)
def s06(S):
    """'The electrons whirl past gaps in the metal': close on the vanes; each gap glows pink as a spoke tip sweeps past it."""
    State.cut, sock = shared_value("Cut", -.02)
    B.world((1.0, .62, .42), .55, (1.0, .80, .60))
    spin = lambda t: 2.6 * (t + 4.3)
    Core(S, spin)
    gm = []
    for j in range(NV):
        a = 2 * pi * (j + .5) / NV
        m, gs = glow_add(f"Gap{j}", MAGENTA)
        o = B.prim("uv_sphere", f"GapGlow{j}", m, (1.08 * cos(a), .5, 1.08 * sin(a)), radius=.21, segments=24, ring_count=12)
        o.scale = (1, 1.5, 1)
        o.visible_shadow = False
        def pulse(t, a=a):
            v = 0.0
            for k in range(NV // 2):
                d = (a - (2 * pi * k / (NV // 2) + 1.25 + spin(t)) + pi) % (2 * pi) - pi
                v += math.exp(-d * d / .06)
            return v * B.smooth(t, S.cue("gaps") - .6, S.cue("gaps") - .1)
        B.track(gs, "default_value", lambda t, pulse=pulse: 9 * pulse(t), S)
        B.track(o, "scale", lambda t, pulse=pulse: (max(.001, .4 + .8 * pulse(t)), 1.5, max(.001, .4 + .8 * pulse(t))), S)
        # a pink ring leaves the gap each time a spoke passes: a wave being made
        per = 2 * pi / (NV // 2) / 2.6
        age = lambda t, a=a: (2 * pi / (NV // 2) - (a - 1.25 - spin(t)) % (2 * pi / (NV // 2))) / 2.6
        on_ = lambda t: B.smooth(t, S.cue("gaps") - .4, S.cue("gaps"))
        rm, rs = glow_add(f"Ring{j}", MAGENTA)
        rg = torus(f"GapRing{j}", 1, .05, rm, (1.08 * cos(a), .62, 1.08 * sin(a)), (pi / 2, 0, 0), 48, 8)
        rg.visible_shadow = False
        B.track(rg, "scale", lambda t, age=age, on_=on_: ((max(.001, (.12 + 1.0 * age(t) / per) * (on_(t) > .05)),) * 2 + (1,)), S)
        B.track(rs, "default_value", lambda t, age=age, on_=on_: 6.0 * on_(t) * (1 - age(t) / per) ** 1.5, S)
    lights((0, 0, 0), 9, key=1.4, fill=2.0, rim=1.5)
    card_light("CoreFace", (0, -9, 2), (0, 0, 0), 900, 6, (1.0, .92, .82))
    cam(S, lambda t: (B.lerp(orbit((.6, 0, .55), 4.6, 22, 18), orbit((.9, 0, .7), 3.6, 10, 10), B.smooth(t, 0, S.dur)), B.lerp((.6, 0, .55), (.9, 0, .7), B.smooth(t, 0, S.dur))), 50, 4.0)


@shot("s07", 28)
def s07(S):
    """'making waves you can't see': the tube and its metal pipe cut open; pink fronts leave the antenna, run down the pipe
    and out through the mica into the box."""
    State.cut, sock = shared_value("Cut", 0.0)
    kitchen()
    mw = Microwave(S, tube_S=S, spin=lambda t: 2.6 * (t + 6), panel=False)
    root, soup = oven_bowl(mw, S, 15)
    tip = (MAG[0] - 7.2, 0, MAG[2])
    fronts(S, tip, (X1 - .2, 13.6, 0.02, 5.0, 15.5, 24.5), 0, .36, 6, 11, 8, 40, walls=(), name="Wg")
    fronts(S, MOUTH, (X0, X1, 0.02, Y1, Z0, Z1), .55, .36, 5, 13, 8, 40, walls=(), name="Mo")
    lights((MAG[0] - 4, 0, 20), 30, key=.8, fill=1.0, rim=1.0)
    cam(S, lambda t: (B.lerp(orbit((MAG[0] - 3, 0, 20), 26, -8, 10), orbit((MAG[0] - 7, 0, 19.5), 34, -14, 8), B.smooth(t, 0, S.dur)),
                      B.lerp((MAG[0] - 3, 0, 20), (MAG[0] - 9, 0, 19), B.smooth(t, 0, S.dur))), 40)


@shot("s08", 28)
def s08(S):
    """The bounce: the cut oven; pink fronts pour from the mouth and bounce off every metal wall (mirror sources)."""
    State.cut, sock = shared_value("Cut", 0.0)
    kitchen()
    mw = Microwave(S, tube_S=S, spin=lambda t: 2.6 * (t + 8))
    root, soup = oven_bowl(mw, S, 17)
    fronts(S, MOUTH, (X0, X1, 0.02, Y1, Z0, Z1), -1.4, .42, 11, C_WAVE, 7, 55, name="Bo")
    lights((-7, 0, 15), 60, key=.45, fill=.6, rim=.9)
    cam(S, lambda t: (B.lerp(orbit((-6, 0, 14), 70, -6, 8), orbit((-6, 0, 14), 58, 8, 12), B.smooth(t, 0, S.dur)), (-6, 0, 14)), 40)


@shot("s09", 28)
def s09(S):
    """'The door has a metal sheet with tiny holes': from inside the box, looking at the door's holey sheet; fronts head for it."""
    kitchen()
    mw = Microwave(S)
    root, soup = oven_bowl(mw, S, 20)
    fronts(S, MOUTH, (X0, X1, Y0, Y1, Z0, Z1), -1.0, .42, 10, C_WAVE, 2.6, 55, name="Dr")
    lights((-7, -20, 15), 40, key=.6, fill=.7, rim=.6)
    cam(S, lambda t: (B.lerp((2, -52, 19), (-3.5, -26.5, 17.2), B.out(t, 0, S.dur, 2)), B.lerp((-5, -19.4, 15), (-5.5, -19.4, 16.2), B.smooth(t, 0, S.dur))), 40, 4.0,
        focus=lambda t: (-5.5, -19.35, 16))


def mesh_patch(pitch=.55, hole=.19):
    """A patch of the door's sheet at macro size: the holey metal (both faces) with a thin frame of solid metal."""
    m = mesh_mat(pitch, hole, "MacroMeshM", 1.15)
    a = quad_xz("SheetA", -4.6, 24, -11, 11, 0, m)
    b = quad_xz("SheetB", -4.6, 24, -11, 11, .04, m)
    return a, b


def sine_wave(S, name, y_of, length=26, amp=2.6, wl=12.0, x=0.0, z0=0.0, mirror=False, on=lambda t: 1.0, head=None):
    """A pink wave drawn as the classic curve: a glowing line, a soft sheet under it, and push arrows.
    y_of(t) -> where its front edge is; it travels along y. mirror: the echo, reflected at y = 0, travelling back."""
    R = B.empty(name)
    pts = [(x, s * .25, z0 + amp * math.sin(2 * pi * s * .25 / wl)) for s in range(int(length / .25) + 1)]
    pm = glow(name + "M", MAGENTA, 4.0, clip=False)
    tb = tube(name + "Line", pts, .09, pm, 12)
    tb.parent = R
    vs, fs = [], []
    for i, p in enumerate(pts):
        vs += [(p[0], p[1], z0), p]
        if i:
            fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    sm = glow(name + "SheetM", MAGENTA, .6, clip=False)
    nt = sm.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    mx, tr = N(nt, "MixShader"), N(nt, "BsdfTransparent")
    mx.inputs[0].default_value = .62
    nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    sh = B.mesh(name + "Sheet", vs, fs, sm, False)
    sh.parent = R
    for k in range(0, len(pts), 6):
        p = pts[k]
        h = p[2] - z0
        if abs(h) < .3:
            continue
        a = B.prim("cylinder", f"{name}Ar{k}", pm, (p[0], p[1], z0 + h / 2), radius=.035, depth=abs(h) * .82, vertices=8)
        a.parent = R
    if head:                                  # an arrowhead at the leading end: "start" points -y, "end" points +y
        hy = 0.0 if head == "start" else pts[-1][1]
        hz = z0 + amp * math.sin(2 * pi * hy / wl)
        ah = B.prim("cone", name + "Head", pm, (x, hy + (-.35 if head == "start" else .35), hz), radius1=.42, radius2=0, depth=.9, vertices=24)
        ah.rotation_euler = (pi / 2 if head == "start" else -pi / 2, 0, 0)
        ah.parent = R
    if mirror:
        R.scale = (1, -1, 1)
    B.track(R, "location", lambda t: (0, y_of(t), 0), S)
    B.track(R, "scale", lambda t: (max(.001, on(t)), -1 if mirror else 1, max(.001, on(t))), S)
    return R


@shot("s10", 32)
def s10(S):
    """'The waves are too big for the holes': macro of the sheet. A pink wave many holes wide comes in and turns back."""
    B.world((1.0, .70, .62), .6, (1.0, .88, .78))
    a, b = mesh_patch()
    # behind the sheet (inside the oven): warm lamp light; in front: the kitchen
    card_light("InsideL", (0, 16, 4), (0, 0, 0), 2600, 12, (1.0, .86, .66))
    # the camera sits just off the sheet's plane on the far side (so no line of sight to a wave crosses the sheet): light that face
    card_light("FaceL", (-8, -14, 6), (4, 0, 0), 2600, 12, (1.0, .94, .86))
    hit = S.cue("are") + .1        # early, so the bounce holds about 2 s
    v = 5.5
    # incoming wave: its front edge reaches the sheet at `hit`; the echo leaves from the sheet as the front arrives
    inc = sine_wave(S, "In", lambda t: (hit - t) * v + 6 * (1 - B.smooth(t, 0, .7)), length=9, amp=2.2, wl=9.0, x=-5.0, z0=3.0, head="start")
    clip_y(inc, 0.06)
    # in high, out low, so the two never cross over the sheet. the echo: a wave whose leading edge leaves the sheet at `hit`; only the part already back out (y > 0) shows
    ech = sine_wave(S, "Echo", lambda t: (t - hit) * v - 9.85, length=9, amp=2.2, wl=9.0, x=-5.0, z0=-1.6, mirror=False, head="end")   # always on: clip_y hides it until it comes back out (scaling it in pulled it toward x=0, behind the sheet)
    clip_y(ech, 0.06)
    lights((0, 0, 0), 20, key=.7, fill=.8, rim=1.0)
    cam(S, lambda t: (B.lerp((-17, -7.5, 4.0), (-16, -7.0, 3.4), B.smooth(t, 0, S.dur)), (-2.5, 3.6, .6)), 28, 8.0, focus=lambda t: (-5.0, 3, 0))


def clip_y(R, y0):
    """Hide the parts of a wave that have passed through the sheet (world y < y0)."""
    for o in R.children_recursive:
        if o.type != "MESH":
            continue
        for ms in o.material_slots:
            m = ms.material
            nt = m.node_tree
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            src = out.inputs["Surface"].links[0].from_socket
            geo, sp = N(nt, "NewGeometry"), N(nt, "SeparateXYZ")
            nt.links.new(geo.outputs["Position"], sp.inputs[0])
            g = math_(nt, "LESS_THAN", sp.outputs["Y"], y0)
            mx, tr = N(nt, "MixShader"), N(nt, "BsdfTransparent")
            nt.links.new(g, mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs["Surface"])


def clip_back(R, S, hit, v):
    """The echo is drawn as a wave leaving the sheet: hide the part that hasn't 'come back' yet (world y beyond the
    distance travelled since the hit)."""
    for o in R.children_recursive:
        if o.type != "MESH":
            continue
        for ms in o.material_slots:
            m = ms.material
            nt = m.node_tree
            if any(n.name == "BackClip" for n in nt.nodes):
                continue
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            src = out.inputs["Surface"].links[0].from_socket
            geo, sp = N(nt, "NewGeometry"), N(nt, "SeparateXYZ")
            nt.links.new(geo.outputs["Position"], sp.inputs[0])
            lim = N(nt, "Value")
            lim.name = "BackClip"
            B.track(lim.outputs[0], "default_value", lambda t: max(0.0, (t - hit) * v), S)
            g = math_(nt, "GREATER_THAN", sp.outputs["Y"], lim.outputs[0])
            mx, tr = N(nt, "MixShader"), N(nt, "BsdfTransparent")
            nt.links.new(g, mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs["Surface"])


@shot("s11", 28)
def s11(S):
    """'so they stay inside': outside the door. Warm light streams out through the holes; pink stays behind the sheet."""
    kitchen()
    mw = Microwave(S, lamp=1.6)
    root, soup = oven_bowl(mw, S, 26)
    fronts(S, MOUTH, (X0, X1, Y0 - 2.2, Y1, Z0, Z1), -2.0, .42, 9, C_WAVE, 7, 55, name="Ou")
    lights((-6, -20, 15), 50, key=.55, fill=.7, rim=.8)
    cam(S, lambda t: (B.lerp((10, -70, 21), (6, -60, 19), B.smooth(t, 0, S.dur)), (-6, -19, 16)), 40)


@shot("s12", 28)
def s12(S):
    """'Then the waves reach the soup': the cut oven; fronts sweep over the bowl; the camera dives at the soup."""
    State.cut, sock = shared_value("Cut", 0.0)
    kitchen()
    mw = Microwave(S, tube_S=S, spin=lambda t: 2.6 * (t + 12))
    root, soup = oven_bowl(mw, S, 28)
    shimmer(soup, S)
    fronts(S, MOUTH, (X0, X1, 0.02, Y1, Z0, Z1), -2.0, .42, 11, C_WAVE, 7, 55, name="Sp")
    lights((-7, 0, 12), 45, key=.45, fill=.6, rim=.9)
    def cm(t):
        u = B.smooth(t, .2, S.dur) ** 1.4
        return (B.lerp(orbit(SOUP_C, 48, -8, 18), (SOUP_C[0] + .3, -4.0, SOUP_C[2] + 6.5), u), B.lerp(SOUP_C, (SOUP_C[0], 1.0, SOUP_C[2] + 1.6), u))
    cam(S, cm, 40)


@shot("s13", 24)
def s13(S):
    """'The waves push one way, then the other': inside the soup. The pink push swings up, then down; the bits turn to follow."""
    soup_world()
    E = push_of(S, S.cue("one"), S.cue("other"))
    Crowd(S, E, n=34, box=(-6, 6, 1, 10, -8, 8), signs=False)
    arrow(S, E, (-1.5, -5, -1.8), 1.3)
    cam(S, lambda t: (B.lerp((0, -17, .5), (0, -14.5, .2), B.smooth(t, 0, S.dur)), (0, 3, 0)), 40, 3.2, focus=lambda t: (0, 0, 0))


@shot("s14", 24)
def s14(S):
    """'billions of times a second': wider in the soup, the push keeps swinging; many bits rock with it."""
    soup_world()
    t1 = -S.cue("billions") * 0 - .85
    E = push_of(S, t1, t1 + .95)
    Crowd(S, E, n=60, box=(-9, 9, 0, 14, -11, 11), signs=False, seed=6)
    arrow(S, E, (-1.8, -6, -2.0), 1.4)
    cam(S, lambda t: (B.lerp((0, -22, 1), (1.2, -25, 1.5), B.smooth(t, 0, S.dur)), (0, 4, 0)), 38, 4.0, focus=lambda t: (0, 0, 0))


@shot("s15", 28)
def s15(S):
    """'Each water bit has a plus end and a minus end': one bit, big; its plus and minus signs; slow turn to show both."""
    soup_world()
    R = water("Hero", (0, 0, 0), 2.2)
    B.track(R, "rotation_euler", lambda t: (0, -.35 + .25 * B.smooth(t, 0, S.dur), 0), S)
    for i, (x, z) in enumerate(((-3.6, 5.2), (3.4, -4.6), (3.2, 6.0), (-3.4, -5.8))):
        w = water(f"Bg{i}", (x, 7 + i, z), 1.3, signs=False)
        w.rotation_euler = (0, i * 1.3, 0)
    pl, mi = S.cue("plus"), S.cue("minus")
    for nm, tc in (("HydM", pl), ("OxyM", mi)):
        b = B.bsdf(B.CACHE["M:" + nm])
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1) if nm == "HydM" else (*COBALT, 1)
        B.track(b.inputs["Emission Strength"], "default_value", lambda t, tc=tc, nm=nm: (.45 if nm == "HydM" else .55) * B.smooth(t, tc - .15, tc + .1) * (1 - B.smooth(t, tc + .9, tc + 1.3)), S)
    cam(S, lambda t: (B.lerp((0, -11.5, .6), (.4, -9.6, .4), B.smooth(t, 0, S.dur)), (0, 0, .2)), 45, 4.0, focus=lambda t: (0, -1, 0))


@shot("s16", 28)
def s16(S):
    """'The push tugs the ends opposite ways': the big bit beside the arrow; plus ends swing towards its tip, minus end away."""
    soup_world()
    E = push_of(S, S.cue("tugs"), S.cue("opposite") + .4)
    R = water("Hero", (.7, 0, 0), 1.9)
    ang, th = {}, -1.4
    for f in range(-1, S.n + 2):
        t = f / B.FPS
        for _ in range(4):
            th += -2.6 * E(t) * math.sin(th) / B.FPS / 4
        ang[f] = th
    B.track(R, "rotation_euler", lambda t: (0, ang[min(S.n + 1, max(-1, round(t * B.FPS)))], 0), S)
    arrow(S, E, (-2.4, -.5, -1.9), 1.25)
    # the tug drawn on the bit itself: a small arrow off the plus end along the push, one off the minus end against it
    th_at = lambda t: ang[min(S.n + 1, max(-1, round(t * B.FPS)))]
    on = lambda t: B.smooth(t, S.cue("tugs") - .1, S.cue("tugs") + .2)
    for nm, z, sg in (("TugPlus", 1.05, 1), ("TugMinus", -.95, -1)):
        tg = arrow(S, lambda t, sg=sg: sg * E(t) * on(t), (0, 0, 0), .5)
        B.track(tg, "location", lambda t, z=z: (.7 + 1.9 * z * math.sin(th_at(t)), -1.6, 1.9 * z * math.cos(th_at(t))), S)
        for c in tg.children_recursive:
            if c.type == "MESH":
                B.visible(c, lambda t: on(t) > .3 and abs(E(t)) > .2, S)
    for i, (x, z) in enumerate(((5.5, 5.5), (6.4, -4.2), (-1.5, -6.5))):
        water(f"Bg{i}", (x, 8 + i, z), 1.3, signs=False).rotation_euler = (0, i * 1.7, 0)
    cam(S, lambda t: (B.lerp((-.4, -14, .5), (-.2, -12.8, .3), B.smooth(t, 0, S.dur)), (-.4, 0, 0)), 40, 4.0, focus=lambda t: (0, -1, 0))


@shot("s17", 24)
def s17(S):
    """'so the bits twist back and forth': the crowd, all rocking with each swing."""
    soup_world()
    E = push_of(S, .05, 1.0)
    Crowd(S, E, n=44, box=(-8, 8, 0, 11, -10, 10), kappa=2.6, seed=7)
    arrow(S, E, (-1.2, -5.5, -2.0), 1.4)
    cam(S, lambda t: (B.lerp((.5, -19, 2), (0, -18, 1), B.smooth(t, 0, S.dur)), (0, 3, 0)), 40, 4.0, focus=lambda t: (0, 0, 0))


@shot("s18", 24)
def s18(S):
    """'The twisting bits bump their neighbors': closer, the bits jostle and knock; the first orange warmth where they meet."""
    soup_world()
    E = push_of(S, .1, .9)
    bm = S.cue("bump")
    Crowd(S, E, n=30, box=(-6, 6, 0, 8, -8, 8), kappa=2.6, seed=8, signs=False,
          jig=lambda t: .4 + 1.6 * B.smooth(t, bm - .4, bm + .3), heat=lambda t: .3 * B.smooth(t, bm, S.dur))
    cam(S, lambda t: (B.lerp((0, -13, .4), (.6, -11.5, .2), B.smooth(t, 0, S.dur)), (0, 2, 0)), 42, 4.0, focus=lambda t: (0, 0, 0))


@shot("s19", 24)
def s19(S):
    """'All that shaking is heat!': the whole crowd shakes and glows orange as 'heat' is said."""
    soup_world(.9)
    E = push_of(S, .1, .9)
    ht = S.cue("heat")
    Crowd(S, E, n=56, box=(-9, 9, 0, 13, -11, 11), kappa=2.6, seed=9, signs=False,
          jig=lambda t: 2.0, heat=lambda t: .3 + .7 * B.smooth(t, ht - .4, ht + .15))
    cam(S, lambda t: (B.lerp((0, -16, .5), (0, -21, .8), B.smooth(t, 0, S.dur)), (0, 3, 0)), 40, 4.0, focus=lambda t: (0, 0, 0))


def half_soup(mat, parent):
    """The soup cut in half at y = 0: a half lathe (y >= 0) closed by a flat face on the cut, so the section can carry
    its own pattern. Same profile as bowl()'s soup."""
    sp = [(0, 1.08)]
    for r, z in BOWL_IN[::-1][1:]:
        if z < SOUP_TOP:
            sp.append((r - .03, z + .03))
    rt = 6.0 + (7.3 - 6.0) * (SOUP_TOP - 3.4) / (6.2 - 3.4) - .03
    sp += [(rt, SOUP_TOP - .05), (rt - .25, SOUP_TOP), (0, SOUP_TOP)]
    n, m = 48, len(sp)
    vs, fs = [], []
    for k in range(n + 1):
        a = pi * k / n
        vs += [(r * cos(a), r * sin(a), z) for r, z in sp]
    for k in range(n):
        for i in range(m - 1):
            fs.append((k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i))
    fs.append(tuple(range(0, m)) + tuple(n * m + i for i in range(m - 2, 0, -1)))
    ob = B.mesh("HalfSoup", vs, fs, mat, True)
    bm_ = bmesh.new()
    bm_.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    bm_.to_mesh(ob.data)
    bm_.free()
    ob.parent = parent
    return ob


def half_bowl(S, wave, front, t_spin):
    State.cut, sock = shared_value("Cut", 0.0)
    kitchen()
    mw = Microwave(S, tube_S=S, spin=lambda t: 2.6 * (t + 30))
    root, soup = oven_bowl(mw, S, 0, cut=True)
    B.track(mw.plate_root, "rotation_euler", lambda t: (0, 0, 0), S)          # held still: the cut stays on the section
    soup.hide_render = True
    hs = half_soup(heat_soup_mat(S, wave, front), root)
    return mw, hs


@shot("s20", 32)
def s20(S):
    """'The waves only reach about one inch into the soup': the bowl cut in half; pink only in the outer inch."""
    oi = S.cue("one")
    mw, soup = half_bowl(S, lambda t: B.smooth(t, 0, .5), lambda t: -1.0 + 1.4 * B.smooth(t, oi, S.dur + .3), 0)
    # a cream bracket one inch long, from the soup's side inwards, at mid height
    br = M("BracketM", (1.0, .96, .86), .3, clip=False, emit=(1, .96, .86), emit_strength=.6)
    z = SOUP_C[2] - .3
    xo = PLATE[0] - 5.8
    for nm, a_, b_ in (("BrBar", (xo, -.15, z), (xo + 2.54, -.15, z)),):
        bar = B.prim("cube", nm, br, ((a_[0] + b_[0]) / 2, -.2, z), size=1)
        B.track(bar, "scale", lambda t: (max(.001, 2.54 * B.smooth(t, oi - .3, oi + .3)),) + ((.2, .2) if t > oi - .3 else (.001, .001)), S)
        bar.location.x = xo + 1.27
        B.visible(bar, lambda t: t > oi - .15, S)
        for k, xx in enumerate((xo, xo + 2.54)):
            tk = B.prim("cube", f"BrTick{k}", br, (xx, -.2, z), size=1)
            B.visible(tk, lambda t: t > oi - .15, S)
            B.track(tk, "scale", lambda t: ((.2, .2) if t > oi - .3 else (.001, .001)) + (max(.001, 1.1 * B.smooth(t, oi - .3, oi + .1)),), S)
    lights((-7, 0, 10), 30, key=.7, fill=.8, rim=.8)
    cam(S, lambda t: (B.lerp((-6, -30, 12.5), (-6.5, -25, 11), B.smooth(t, 0, S.dur)), (-7.5, 0, 7.6)), 45, 8.0)


@shot("s21", 32)
def s21(S):
    """'The middle warms later, as heat spreads toward it': same cut; orange creeps from the outer layer to the middle."""
    mw, soup = half_bowl(S, lambda t: 1.0, lambda t: .4 + 2.2 * B.smooth(t, .2, S.dur - .2), 0)
    lights((-7, 0, 10), 30, key=.7, fill=.8, rim=.8)
    cam(S, lambda t: (B.lerp((-6.5, -25, 11), (-7, -23, 10.2), B.smooth(t, 0, S.dur)), (-7, 0, 7.4)), 45, 8.0)


@shot("s22", 28)
def s22(S):
    """'So a microwave heats food by shaking its water': the oven on the counter; 0:00; the door swings open, steam rolls out."""
    kitchen()
    op = S.cue("shaking") - .2
    mw = Microwave(S, door=lambda t: .62 * B.smooth(t, op, op + 1.4), digits="0:00")
    root, soup = oven_bowl(mw, S, 40)
    shimmer(soup, S, lambda t: 2)
    steam(S, 12, 22, lambda i: -.6 + i * .32, 2.6, (0, -1.2, 4.2), .9, 4.6, lambda i: (BOWL_AT[0] + (i % 3 - 1) * 2.2, (i % 2 - .5) * 2, BOWL_AT[2] + 6.0), 1.0, .6)
    lights((0, 0, 15), 70, key=.8, fill=.7, rim=.9)
    cam(S, lambda t: (B.lerp(orbit((-2, 0, 14), 92, -14, 12), orbit((-2, 0, 15), 122, -18, 14), B.smooth(t, 0, S.dur)), B.lerp((0, 0, 13), (1.5, 0, 15), B.smooth(t, 0, S.dur))), 40)


B.main(os.path.dirname(os.path.abspath(__file__)))
