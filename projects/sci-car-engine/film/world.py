"""Everything round the engine for the car engine film: gas dots, fire, arrows, wheel, toy car and road, inline four,
gears and the drive line, bike pedals. 1 unit = 1 cm; the car is a toy, about 2.6 m long, so its engine reads."""
from parts import *   # noqa: F401,F403

SPARK = Vector((0, 0, APEX - 1.1))


def ss(x, a, b):
    return B.smooth(x, a, b)


def info_mat(name, rough=.35, emit=0.0):
    """Plastic whose colour is the object's own colour (ob.color), so it can change over time."""
    key = "M:" + name
    if key not in B.CACHE:
        m = B.mat(name, (1, 1, 1), rough, coat=.4)
        nt = m.node_tree
        oi = N(nt, "ObjectInfo")
        nt.links.new(oi.outputs["Color"], B.bsdf(m).inputs["Base Color"])
        nt.links.new(oi.outputs["Color"], B.bsdf(m).inputs["Emission Color"])
        B.bsdf(m).inputs["Emission Strength"].default_value = emit
        B.CACHE[key] = m
    return B.CACHE[key]


def copies(name, me, n, mat):
    if not me.materials:
        me.materials.append(mat)
    obs = []
    for i in range(n):
        o = B.link(bpy.data.objects.new(f"{name}{i}", me))
        obs.append(o)
    return obs


def ball(name, r=1.0, sub=3, noise_amt=0.0, seed=0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        if noise_amt:
            v.co *= 1 + noise_amt * noise.noise(v.co * 1.6 + Vector((seed * 7.1, 3, 1)))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------- inside the chamber ----------
class Gas:
    """Dots of air (pale blue) and fuel (green) that ride the real space over the piston: in through the pipe and round
    the open valve, squeezed as the piston rises, gone where the fire has passed. All placed from the crank angle."""

    def __init__(self, S, ca, n_air=120, n_fuel=44, burn=None, seed=4, r=(.25, .30), clear=None):
        rnd = random.Random(seed)
        air = ball("AirDot", r[0], 3)
        fuel = ball("FuelDot", r[1], 3)
        am = info_mat("DotM", .3, .35)
        obs = copies("Air", air, n_air, am) + copies("Fuel", fuel, n_fuel, am)
        seat, a = valve_axis(-1)
        side = Vector((a.z, 0, -a.x))
        path = self.pipe_path(-1)
        for i, o in enumerate(obs):
            isf = i >= n_air
            col = GREEN if isf else (.55, .82, 1.0)
            ph, rad, w = rnd.uniform(0, 2 * pi), math.sqrt(rnd.uniform(.0, 1)) * (BORE - .5), rnd.uniform(0, 1)
            e = 8 + 165 * rnd.random()
            th, sp = rnd.uniform(0, 2 * pi), rnd.uniform(.6, 1.6)
            off = Vector((0, rnd.uniform(-1.1, 1.1), rnd.uniform(-1.1, 1.1)))
            gap = seat - a * 1.0 + (side * cos(th) + Vector((0, 1, 0)) * sin(th)) * (VR + .25)

            def pos(t):
                c = ca(t) % 720
                if c < e:
                    p = 1 - (e - c) / 120.0
                    if p <= 0:
                        return None
                    q = p * (len(path) - 1)
                    j = min(int(q), len(path) - 2)
                    v = path[j].lerp(path[j + 1], q - j) + off * (1 - ss(p, .72, .9))
                    return v.lerp(gap, ss(p, .8, 1.0))
                return gap.lerp(self.inside(ph + .35 * sin(sp * t * 2.2 + i), rad, w, c), ss(c - e, 0, 60))

            def loc(t):
                v = pos(t)
                return tuple(v) if v else tuple(path[0] + off)

            def scl(t):
                v = pos(t)
                k = 0.0 if v is None else 1.0
                if v and callable(clear):
                    k *= clear(v)
                elif v and clear:                    # keep dots out of the lens
                    k *= ss((v - Vector(clear[0])).length, clear[1], clear[1] + clear[2])
                if v and burn:
                    k *= 1 - ss(burn(t) - (v - SPARK).length, -.3, .5)
                return (max(k, .001),) * 3
            B.track(o, "location", loc, S)
            B.track(o, "scale", scl, S)
            o.color = (*col, 1)

    @staticmethod
    def pipe_path(side):
        s = side
        q = [Vector((s * x, 0, z)) for x, z in ((7.0, 27.8), (14.5, 29.2), (19.0, 30.0), (19.0, 42.0))]
        far = [q[0] * (1 - t) ** 3 + q[1] * 3 * t * (1 - t) ** 2 + q[2] * 3 * t * t * (1 - t) + q[3] * t ** 3 for t in [1 - i / 14 for i in range(15)]]
        near = [p for p in reversed(port_path(side)) if abs(p.x) < 6.9][:-1]
        return far + near

    @staticmethod
    def inside(ph, rad, w, c, m=.4):
        x, y = rad * cos(ph), rad * sin(ph)
        lo, hi = crown(c) + m, roof(x) - m
        return Vector((x, y, lo + (max(hi, lo) - lo) * w))


def fire_mat(name="FireM"):
    """Soft glowing ball: white-yellow in the middle, orange at the rim, fading out. ob.color mixes in the cooled grey."""
    key = "M:" + name
    if key in B.CACHE:
        return B.CACHE[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    lw, oi = N(nt, "LayerWeight"), N(nt, "ObjectInfo")
    lw.inputs["Blend"].default_value = .5
    face = math_(nt, "SUBTRACT", 1, lw.outputs["Facing"])
    cr = N(nt, "ValToRGB")
    el = cr.color_ramp.elements
    el[0].position, el[0].color = .05, (.95, .05, .0, 1)
    el[1].position, el[1].color = .95, (1.0, .66, .06, 1)
    e2 = cr.color_ramp.elements.new(.5)
    e2.color = (1.0, .24, .0, 1)
    nt.links.new(face, cr.inputs[0])
    em, tr, mx, out = N(nt, "Emission"), N(nt, "BsdfTransparent"), N(nt, "MixShader"), N(nt, "OutputMaterial")
    nt.links.new(cr.outputs[0], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.25
    al = math_(nt, "MULTIPLY", math_(nt, "POWER", face, 1.5), math_(nt, "MULTIPLY", oi.outputs["Alpha"], .8), clamp=True)
    nt.links.new(al, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    B.CACHE[key] = m
    return m


def smoke_mat(name="SmokeM"):
    key = "M:" + name
    if key in B.CACHE:
        return B.CACHE[key]
    m = B.mat(name, (.42, .40, .46), .9)
    nt = m.node_tree
    b = B.bsdf(m)
    b.inputs["Emission Color"].default_value = (.42, .40, .46, 1)
    b.inputs["Emission Strength"].default_value = .25
    lw, oi = N(nt, "LayerWeight"), N(nt, "ObjectInfo")
    lw.inputs["Blend"].default_value = .4
    face = math_(nt, "SUBTRACT", 1, lw.outputs["Facing"])
    nt.links.new(math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", math_(nt, "POWER", face, 2.0), .62), oi.outputs["Alpha"], clamp=True), b.inputs["Alpha"])
    B.CACHE[key] = m
    return m


def fire_body(S, ca, burn, cool, drift=5.0):
    """The fire itself: one glowing body that fills the space over the piston (its floor rides the crown), with flame
    tongues drifting up through it; it only shows where the flame has got to."""
    n, r, z1 = 72, BORE - .06, .05
    c0, c1 = crown(0), crown(180)
    pts = [(r * cos(2 * pi * j / n), r * sin(2 * pi * j / n)) for j in range(n)]
    rows = 14
    vs = [(x, y, c1 + .02 + (roof(x) - z1 - c1) * k / rows) for k in range(rows + 1) for x, y in pts]
    fs = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(rows) for j in range(n)]
    ob = B.mesh("FireBody", vs, fs, None, True)
    ob.shape_key_add(name="Basis")
    key = ob.shape_key_add(name="Up")
    for i, v in enumerate(key.data):
        x, y = pts[i % n]
        k = i // n
        v.co = (x, y, c0 + .02 + (roof(x) - z1 - c0) * k / rows)
    B.track(key, "value", lambda t: B.clamp((crown(ca(t) % 720) - c1) / (c0 - c1)), S)
    m = bpy.data.materials.new("FireBodyM")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    geo, mp, ns = N(nt, "NewGeometry"), N(nt, "Mapping"), N(nt, "TexNoise")
    mp.inputs["Scale"].default_value = (.34, .34, .20)
    B.track(mp.inputs["Location"], "default_value", lambda t: (.3 * sin(2 * t), 0, -drift * .2 * t), S)
    ns.inputs["Scale"].default_value, ns.inputs["Detail"].default_value, ns.inputs["Distortion"].default_value = 1.0, 3.0, 1.1
    nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], ns.inputs["Vector"])
    lw = N(nt, "LayerWeight")
    lw.inputs["Blend"].default_value = .4
    heat = math_(nt, "SUBTRACT", math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", ns.outputs[0], .20), 1.9), math_(nt, "MULTIPLY", lw.outputs["Facing"], .75), clamp=True)
    cr = N(nt, "ValToRGB")
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, .16, 0, 1)
    e[1].position, e[1].color = .85, (1.0, .96, .62, 1)
    for p, c in ((.20, (1.0, .38, 0, 1)), (.45, (1.0, .70, .03, 1))):
        q = cr.color_ramp.elements.new(p)
        q.color = c
    nt.links.new(heat, cr.inputs[0])
    dist = N(nt, "VectorMath", operation="DISTANCE")
    dist.inputs[1].default_value = tuple(SPARK)
    nt.links.new(geo.outputs["Position"], dist.inputs[0])
    b, cl = N(nt, "Value"), N(nt, "Value")
    B.track(b.outputs[0], "default_value", lambda t: burn(t) - .9, S)
    B.track(cl.outputs[0], "default_value", lambda t: 1 - cool(t), S)
    edge = math_(nt, "SUBTRACT", math_(nt, "ADD", b.outputs[0], math_(nt, "MULTIPLY", ns.outputs[0], 1.6)), dist.outputs["Value"])
    a = math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", edge, 2.2, clamp=True), cl.outputs[0], clamp=True)
    a = math_(nt, "MULTIPLY", a, math_(nt, "ADD", .62, math_(nt, "MULTIPLY", heat, .45)), clamp=True)
    em, tr, mx, out = N(nt, "Emission"), N(nt, "BsdfTransparent"), N(nt, "MixShader"), N(nt, "OutputMaterial")
    em.inputs["Strength"].default_value = 1.25
    nt.links.new(cr.outputs[0], em.inputs["Color"])
    nt.links.new(a, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    ob.data.materials.append(m)
    ob.visible_shadow = False
    return ob


def flame_front(S, burn):
    """The young flame: a lumpy glowing ball that grows from the spark until it reaches the tube's wall. Built at full
    size under the slanted roof, then shrunk towards the spark, so it can never poke through the metal."""
    me = ball("Front", 1.0, 5, .0)
    zc, lo = 22.35, 21.6
    for v in me.vertices:
        x, y, z = v.co
        k = 1 + .22 * noise.noise(Vector((x, y, z)) * 2.3 + Vector((4, 1, 7)))
        x, y = x * 3.95 * min(k, 1.05), y * 3.95 * min(k, 1.05)
        top = roof(x) - .12 - zc
        v.co = (x, y, z * k * .9 * top if z > 0 and top > 0 else (z * top if z > 0 else -z * k * .9 * (lo - zc)))
    me.materials.append(four_fire_mat((.55, .55, .8), "FrontFire"))
    o = B.link(bpy.data.objects.new("Front", me))
    o.visible_shadow = False
    r = lambda t: B.clamp((burn(t) - .15) / 4.3) if burn(t) < 8 else 0.0
    B.track(o, "scale", lambda t: (max(r(t), .001), max(r(t), .001), max(min(1, r(t) * 2.6), .001)), S)
    B.track(o, "location", lambda t: (0, 0, B.lerp(22.85, zc, min(1, r(t) * 2))), S)
    o.color = (1, 1, 1, 1)
    return o


class Fire:
    """Fire balls that light up as the flame passes and then ride the space over the piston, so the hot gas swells as
    the piston drops. burn(t) = how far the flame has spread from the spark (cm); cool(t) 0..1 fades them out."""

    def __init__(self, S, ca, burn, cool=lambda t: 0.0, n=70, seed=9, light=1.0):
        rnd = random.Random(seed)
        fire_body(S, ca, burn, cool)
        if n == 0:
            flame_front(S, burn)
        n = n // 4
        mes = [ball(f"Fire{k}", 1, 3, .16, k) for k in range(4)]
        fm = fire_mat()
        for k in mes:
            k.materials.append(fm)
        self.obs = []
        for i in range(n):
            o = B.link(bpy.data.objects.new(f"FireB{i}", mes[i % 4]))
            ph, rad, w = 2.39996 * i, math.sqrt((i + .5) / n) * (BORE - 2.3), (i * .7548777) % 1.0
            sz, sp = rnd.uniform(.75, 1.05), rnd.uniform(3, 6)
            o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), 0)

            def loc(t, ph=ph, rad=rad, w=w, sp=sp, i=i):
                c = ca(t) % 720
                r = self.size(c)
                return tuple(Gas.inside(ph + .25 * sin(sp * t + i), rad, .5 + (w - .5) * .98, c, min(r * .55, .9)))

            def scl(t, sz=sz, sp=sp, i=i, loc=loc):
                c = ca(t) % 720
                d = (Vector(loc(t)) - SPARK).length
                k = ss(burn(t) - d, -.1, .9) * sz * (1 + .12 * sin(sp * 2 * t + 2 * i))
                r = max(self.size(c) * k, .001)
                gap = (roof(Vector(loc(t)).x) - crown(c)) / 2
                return (r, r, min(r, max(gap * .95, .001)))
            B.track(o, "location", loc, S)
            B.track(o, "scale", scl, S)
            B.track(o, "color", lambda t: (1, 1, 1, 1 - cool(t)), S)
            self.obs.append(o)
        L = B.point("FireLight", (0, -1.5, APEX - 3), 0, 1.5, (1.0, .45, .12))
        L.visible_glossy = False
        B.track(L.data, "energy", lambda t: light * 15000 * ss(burn(t), 0, 5) * (1 - cool(t)) ** 4, S)
        B.track(L, "location", lambda t: (0, -2.0, (crown(ca(t) % 720) + APEX) / 2), S)

    @staticmethod
    def size(c):
        h = APEX - crown(c)
        return .75 + 1.25 * B.clamp((h - 2.4) / 8.6)


class Smoke:
    """Burned gas: grey puffs over the piston, then out round the second valve and away up the magenta pipe."""

    def __init__(self, S, ca, show=lambda t: 1.0, n=130, seed=5):
        rnd = random.Random(seed)
        mes = [ball(f"Smoke{k}", 1, 3, .14, k + 5) for k in range(4)]
        for k in mes:
            k.materials.append(smoke_mat())
        seat, a = valve_axis(1)
        side = Vector((a.z, 0, -a.x))
        path = list(reversed(Gas.pipe_path(1)))
        for i in range(n):
            o = B.link(bpy.data.objects.new(f"SmokeB{i}", mes[i % 4]))
            ph, rad, w = 2.39996 * i, math.sqrt((i + .5) / n) * (BORE - 1.5), (i * .7548777) % 1.0
            e = 545 + 150 * rnd.random()
            sp1, sp2, sp3 = rnd.uniform(0, 2 * pi), rnd.uniform(.3, 1.2), rnd.uniform(-1, 1)
            th, sz, sp = rnd.uniform(0, 2 * pi), rnd.uniform(.8, 1.2), rnd.uniform(1, 3)
            gap = seat - a * .9 + (side * cos(th) + Vector((0, 1, 0)) * sin(th)) * (VR + .1)
            o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), 0)

            def at(t):
                c = ca(t) % 720
                r = sz * (.6 + .55 * B.clamp((APEX - crown(c) - 2.4) / 8.6))
                v = Gas.inside(ph + .3 * sin(sp * t + i), rad, w, c, min(r * .7, .9))
                v.z = min(v.z, roof(v.x) - .9 * r - 1.0 * (1 - ss(c, 540, 580)))          # below the door until it opens
                if c < e:
                    k = ss(c, e - 30, e)
                    return v.lerp(gap, k), r * (1 - .45 * k)
                p = (c - e) / 95.0
                if p >= 1:
                    return path[-1].copy(), .001
                q = p * (len(path) - 1)
                j = min(int(q), len(path) - 2)
                return gap.lerp(path[j].lerp(path[j + 1], q - j) + Vector((sp3, sp2 * sin(sp1 + 5 * p), sp2 * cos(sp1 + 5 * p))), ss(p, 0, .12)), sz * (.42 + .3 * p)
            B.track(o, "location", lambda t: tuple(at(t)[0]), S)
            B.track(o, "scale", lambda t: (max(at(t)[1] * show(t), .001),) * 3, S)


def halo_mat():
    """Soft blue-white glow round the spark."""
    m = bpy.data.materials.new("HaloM")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    lw = N(nt, "LayerWeight")
    lw.inputs["Blend"].default_value = .5
    em, tr, mx, out = N(nt, "Emission"), N(nt, "BsdfTransparent"), N(nt, "MixShader"), N(nt, "OutputMaterial")
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (.08, .30, 1.0, 1), 1.8
    nt.links.new(math_(nt, "MULTIPLY", math_(nt, "POWER", math_(nt, "SUBTRACT", 1, lw.outputs["Facing"]), 2.6), .8, clamp=True), mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def spark_fx(S, t0, hold=.35):
    """Jagged white-blue arcs across the plug's gap, new shape every two frames, and a flash light."""
    m = glow("ArcM", (.75, .85, 1.0), 14, clip=False)
    a, b = Vector((0, -.05, APEX - .62)), Vector((0, -.05, APEX - 1.46))
    n = int(hold * 15)
    rnd = random.Random(3)
    for k in range(n):
        for q in range(3):
            pts = [a.lerp(b, j / 7) + Vector((rnd.uniform(-.14, .14), rnd.uniform(-.14, .14), 0)) * sin(pi * j / 7) * (.9 + .55 * q) for j in range(8)]
            o = tube(f"Arc{k}{q}", pts, .034, m, 6)
            B.visible(o, lambda t, k=k: t0 + k / 15 <= t < t0 + (k + 1) / 15, S)
    g = B.prim("ico_sphere", "SparkGlow", halo_mat(), tuple((a + b) / 2), radius=1, subdivisions=3)
    B.track(g, "scale", lambda t: (max(.001, .75 * ss(t, t0, t0 + .06) * (1 - ss(t, t0 + hold, t0 + hold + .2)) * (1 + .06 * sin(20 * t))),) * 3, S)
    L = B.point("SparkLight", (0, -.6, APEX - 1.4), 0, .3, (.8, .88, 1.0))
    L.visible_glossy = False
    B.track(L.data, "energy", lambda t: 1000 * ss(t, t0, t0 + .12) * (1 - ss(t, t0 + hold, t0 + hold + .2)) * (1 + .04 * sin(20 * t)), S)


# ---------- arrows ----------
def arrow(name, pts, r, color=(1, 1, 1), S=None, on=None, strength=1.1, loc=None, rim=(.05, .03, .12)):
    """A solid arrow along points with a dark edge, popped in by on(t) 0..1; loc(t) moves it."""
    m, dk = glow(name + "M", color, strength, clip=False), glow("ArrowRim", rim, 1, clip=False)
    P = [Vector(p) for p in pts]
    d = (P[-1] - P[-2]).normalized()
    root = B.empty(name)
    mid = P[len(P) // 2]
    root.location = mid
    neck = P[-1] - d * r * 3.6
    q = [p for p in P if (p - P[-1]).dot(d) < -r * 3.7] or [P[0]]
    q = [p for p in P[:-1] if (P[-1] - p).length > r * 3.8]
    for k, (mt, g) in enumerate(((m, 0), (dk, .22 * r))):
        o = tube(name + f"S{k}", [p - mid for p in q + [neck]], r + g, mt, 16)
        h = B.prim("cone", name + f"H{k}", mt, tuple(P[-1] - d * r * 2 - mid), radius1=r * 2.3 + g * 2, radius2=0, depth=r * 4 + g * 4, vertices=32)
        h.rotation_mode = "QUATERNION"
        h.rotation_quaternion = d.to_track_quat("Z", "Y")
        for x in (o, h):
            x.parent = root
            x.visible_shadow = False
            if k:                                  # the edge: only its inside faces show, so it reads as an outline
                x.data.materials.clear()
                x.data.materials.append(outline_mat(rim))
    if S and on:
        B.track(root, "scale", lambda t: (max(.001, on(t)),) * 3, S)
    if S and loc:
        B.track(root, "location", lambda t: tuple(mid + Vector(loc(t))), S)
    return root


def outline_mat(color):
    key = "M:Outline"
    if key not in B.CACHE:
        m = B.emission("Outline", color, 1)
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        e = out.inputs["Surface"].links[0].from_socket
        g, mx, tr = N(nt, "NewGeometry"), N(nt, "MixShader"), N(nt, "BsdfTransparent")
        nt.links.new(g.outputs["Backfacing"], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(e, mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        B.CACHE[key] = m
    return B.CACHE[key]


def arc_pts(c, r, a0, a1, y, n=28):
    """Arc in the xz plane about c; angle 0 = up, positive = clockwise seen from the front (the crank's way)."""
    return [Vector((c[0] + r * sin(math.radians(a0 + (a1 - a0) * i / n)), y, c[1] + r * cos(math.radians(a0 + (a1 - a0) * i / n)))) for i in range(n + 1)]


# ---------- wheel, gears ----------
def join(obs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = name
    return obs[0]


def wheel(name, r=26.0, w=15.0, hub=GOLD):
    """Car wheel about the y axis: black tyre with tread blocks, bright hub with five spokes and a painted valve dot."""
    root = B.empty(name)
    ru = M("TyreM", (.022, .022, .030), .62, clip=False)
    prof = [(r * .66, -w / 2 + 1.2), (r * .74, -w / 2 + .1), (r * .90, -w / 2 + .3), (r * .975, -w / 2 + 1.7), (r * .985, 0), (r * .975, w / 2 - 1.7),
            (r * .90, w / 2 - .3), (r * .74, w / 2 - .1), (r * .66, w / 2 - 1.2), (r * .66, -w / 2 + 1.2)]
    ty = lathe(name + "Tyre", prof, ru, 96)
    bl = []
    for i in range(44):
        for s in (-1, 1):
            b = slab(name + "Tr", 2.3, w * .36, 0, r * .045, ru, .3, .2)
            a = 2 * pi * (i + (.5 if s > 0 else 0)) / 44
            b.rotation_euler = (0, 0, 0)
            b.matrix_world = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r * .965, 0, s * w * .22)) @ Matrix.Rotation(pi / 2, 4, "Y") @ Matrix.Rotation(pi / 2, 4, "Z") @ Matrix.Rotation(pi / 2, 4, "Z")
            bl.append(b)
    ty = join([ty] + bl, name + "Tyre")
    hm = M(name + "HubM", hub, .26, metal=.35, coat=.6, clip=False)
    rim = lathe(name + "Rim", [(r * .60, -w / 2 + 1.0), (r * .67, -w / 2 + .6), (r * .67, w / 2 - .6), (r * .60, w / 2 - 1.0), (r * .57, 0), (r * .60, -w / 2 + 1.0)], hm, 72)
    cap = lathe(name + "Cap", [(0, -w / 2 + .4), (r * .13, -w / 2 + .4), (r * .17, -w / 2 + 1.2), (r * .17, w / 2 - 1), (0, w / 2 - 1)], hm, 40)
    parts = [ty, rim, cap]
    for i in range(5):
        a = 2 * pi * i / 5
        sp = slab(name + "Sp", r * .52, r * .15, -w / 2 + 1.4, -w / 2 + 4.2, hm, r * .05, .5)
        sp.matrix_world = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r * .36, 0, 0))
        parts.append(sp)
    back = lathe(name + "Back", [(0, w * .05), (r * .6, w * .05), (r * .6, w * .12), (0, w * .12)], M("HubBack", (.10, .08, .16), .5, clip=False), 48)
    parts.append(back)
    for o in parts:
        o.matrix_world = Matrix.Rotation(-pi / 2, 4, "X") @ o.matrix_world      # local -z (outer face) turns to -y
        o.parent = root
    return root


def gear(name, teeth, m=.8, t=2.2, mat=None, bore=1.6, holes=5, axis="Y"):
    """Spur gear about y with involute-like teeth (module m, pitch radius teeth*m/2), a dished web and round holes."""
    rp, ra, rf = teeth * m / 2, teeth * m / 2 + m * .95, teeth * m / 2 - m * 1.15
    pts = []
    for i in range(teeth):
        a = 2 * pi * i / teeth
        hp = pi / (2 * teeth) * .96                      # half tooth angle at the pitch line
        for da, r in ((-hp * 1.75, rf), (-hp * 1.42, rf + m * .25), (-hp, rp), (-hp * .72, rp + m * .5), (-hp * .42, ra), (hp * .42, ra), (hp * .72, rp + m * .5), (hp, rp), (hp * 1.42, rf + m * .25), (hp * 1.75, rf)):
            pts.append((r * sin(a + da), r * cos(a + da)))
    n = len(pts)
    vs = [(x, y, z) for y in (-t / 2, t / 2) for x, z in pts]
    ri, rw = rf - m * .9, bore + max(.5, rf * .12)
    rings = []
    def ring(r, y):
        k = len(vs)
        for x, z in pts:
            a = math.atan2(x, z)
            vs.append((r * sin(a), y, r * cos(a)))
        return list(range(k, k + n))
    F = []
    def band(A, C):
        for i in range(n):
            j = (i + 1) % n
            F.append((A[i], A[j], C[j], C[i]))
    front, backr = list(range(n)), list(range(n, 2 * n))
    d = t * .22
    a1, a2, a3, a4 = ring(ri, -t / 2), ring(ri - .15, -t / 2 + d), ring(rw + .15, -t / 2 + d), ring(rw, -t / 2 - .15)
    a5 = ring(bore, -t / 2 - .15)
    c1, c2, c3, c4 = ring(ri, t / 2), ring(ri - .15, t / 2 - d), ring(rw + .15, t / 2 - d), ring(rw, t / 2 + .15)
    c5 = ring(bore, t / 2 + .15)
    band(front, backr)
    for A, C in ((a1, front), (a2, a1), (a3, a2), (a4, a3), (a5, a4), (backr, c1), (c1, c2), (c2, c3), (c3, c4), (c4, c5), (c5, a5)):
        band(A, C)
    ob = B.mesh(name, vs, F, mat or gold_mat(), False)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    if holes and ri - rw > 2.0:
        hr, hd = (ri - rw) * .30, (ri + rw) / 2
        for k in range(holes):
            a = 2 * pi * k / holes
            c = cyl_between(name + f"Hc{k}", (hd * sin(a), -t, hd * cos(a)), (hd * sin(a), t, hd * cos(a)), hr)
            bool_cut(ob, c)
        apply_mods(ob)
        for o in [x for x in bpy.data.objects if x.name.startswith(name + "Hc")]:
            bpy.data.objects.remove(o)
    B.bevel(ob, .07 * m / .8, 2, 40)
    sharp(ob, 30)
    return ob


# ---------- inline four, seen from the side of the car ----------
PITCH = 11.0
OFFS = (0.0, 540.0, 180.0, 360.0)          # firing order 1-3-4-2


class Four:
    """Four cylinders in a row along the world's x. Built in engine axes under one root (turned so the engine's y runs along
    +x and its +x faces the viewer); the block is cut at the root's own mid plane, so the near half is gone."""

    def __init__(self, S, ca, root, fire=False, block=True, lamp=1.0):
        self.lamp = lamp
        ys = [(k - 1.5) * PITCH for k in range(4)]
        self.ys = ys
        obs = []
        if block:
            L = 2 * PITCH + 3.5
            body = box("Block4", -7.4, 7.4, -L, L, 5.5, 30.0, block_mat(), r=1.2, b=.5)
            case = box("Case4", -9.8, 9.8, -L - .6, L + .6, -10.5, 7.0, block_mat(), r=2.0, b=.6)
            bool_cut(body, case, "UNION")
            apply_mods(body)
            cuts = [box("CaseIn4", -8.4, 8.4, -L + .9, L - .9, -9.2, 5.0, None, r=1.4, b=.4)]
            for y in ys:
                cuts.append(cyl_between("Bore4", (0, y, 3.0), (0, y, 23.6), BORE, None, 56))
                cuts.append(cyl_between("PlugW4", (0, y, 23.0), (0, y, 31.0), .72))
            for c in cuts:
                bool_cut(body, c)
            apply_mods(body)
            for c in cuts + [case]:
                bpy.data.objects.remove(c)
            half = box("Near4", 0.02, 30, -60, 60, -30, 60, None, r=.1, b=.05)      # the near half comes off
            body.data.materials.clear()
            for mt in (M("Block4M", TEAL, .38, coat=.35, clip=False), M("Block4CutM", (.06, .62, .58), .5, clip=False)):
                body.data.materials.append(mt)
            bool_cut(body, half)
            apply_mods(body)
            bpy.data.objects.remove(half)
            for p in body.data.polygons:
                p.material_index = 1 if (abs(p.normal.x) > .99 and abs(p.center.x) < .06) else 0
            sharp(body)
            obs.append(body)
            for y in ys:
                for ob in self.plug(y):
                    obs.append(ob)
        cr = crankshaft("Crank4", 2 * PITCH + 4, tuple((y, o % 360) for y, o in zip(ys, OFFS)), front=True)
        B.track(cr, "rotation_euler", lambda t: (0, math.radians(ca(t)), 0), S)
        fly = lathe("Fly", [(0, -.0), (9.0, 0), (9.2, .3), (9.2, 2.2), (9.0, 2.5), (6.5, 2.5), (6.3, 1.4), (3, 1.4), (2.8, 2.7), (0, 2.7)], gold_mat(), 72)
        fly.rotation_euler = (-pi / 2, 0, 0)
        hold = B.empty("FlyHold", (0, 2 * PITCH + 5.2, 0))
        fly.parent = hold
        notch = [cyl_between(f"FlyB{k}", (5 * sin(k * pi / 3), 1.2, 5 * cos(k * pi / 3)), (5 * sin(k * pi / 3), 3.0, 5 * cos(k * pi / 3)), .7, steel(), 6) for k in range(6)]
        for b in notch:
            b.parent = hold
        B.track(hold, "rotation_euler", lambda t: (0, math.radians(ca(t)), 0), S)
        obs += [cr, hold]
        self.k = []
        for i, (y, off) in enumerate(zip(ys, OFFS)):
            c = lambda t, off=off: (ca(t) - off) % 720
            p, r = piston(f"P4{i}"), con_rod(f"R4{i}")
            for ch in p.children:
                if ch.name.startswith(f"P4{i}Pin"):
                    ch.rotation_euler = (0, 0, 0)
            B.track(p, "location", lambda t, c=c, y=y: (0, y, pin_z(c(t))), S)
            r.rotation_mode = "XYZ"
            B.track(r, "location", lambda t, c=c, y=y: (R * sin(math.radians(c(t))), y, R * cos(math.radians(c(t)))), S)
            B.track(r, "rotation_euler", lambda t, c=c: (0, -math.asin(R * sin(math.radians(c(t))) / ROD), 0), S)
            obs += [p, r]
            if fire:
                obs += self.flames(S, c, y, i)
            self.k.append(c)
        for o in obs:
            if o.parent is None:
                o.parent = root

    @staticmethod
    def plug(y):
        a = lathe("Plug4", [(0, 22.9), (.7, 22.9), (.7, 30.0), (1.2, 30.0), (1.2, 31.6), (0, 31.6)], steel(), 24, loc=(0, y, 0))
        b = lathe("Ins4", [(0, 31.6), (.8, 31.6), (.62, 34), (.62, 37), (.35, 37.4), (.35, 38.4), (0, 38.4)], ceramic_mat(), 24, loc=(0, y, 0))
        return [a, b]

    def flames(self, S, c, y, i):
        """Fire over one piston: lights at its spark (crank angle 360), swells on the way down, then goes clear."""
        n, rows, r = 56, 10, BORE - .06
        vs = [(r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), k / rows) for k in range(rows + 1) for j in range(n)]
        fs = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(rows) for j in range(n)]
        fs += [tuple(range(n))[::-1], tuple(range(rows * n, (rows + 1) * n))]
        o = B.mesh(f"F4{i}", vs, fs, four_fire_mat(), True)
        o.visible_shadow = False
        on = lambda t: ss(c(t), 356, 378) * (1 - ss(c(t), 445, 525))
        B.track(o, "location", lambda t: (0, y, crown(c(t)) + .03), S)
        B.track(o, "scale", lambda t: ((1, 1, max(23.55 - crown(c(t)), .01)) if on(t) > .01 else (.001,) * 3), S)
        B.track(o, "color", lambda t: (1, 1, 1, on(t)), S)
        L = B.point(f"F4L{i}", (3.0, y, 20), 0, 1.5, (1.0, .45, .12))
        L.visible_glossy = False
        B.track(L.data, "energy", lambda t: 9000 * on(t) * self.lamp, S)
        return [o, L]


def four_fire_mat(scale=(.34, .34, 1.3), name="FourFire"):
    key = "M:" + name
    if key in B.CACHE:
        return B.CACHE[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, mp, ns, oi, lw = N(nt, "TexCoord"), N(nt, "Mapping"), N(nt, "TexNoise"), N(nt, "ObjectInfo"), N(nt, "LayerWeight")
    mp.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value, ns.inputs["Distortion"].default_value, ns.inputs["Scale"].default_value = 3, 1.1, 1.0
    lw.inputs["Blend"].default_value = .4
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ns.inputs["Vector"])
    heat = math_(nt, "SUBTRACT", math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", ns.outputs[0], .20), 1.9), math_(nt, "MULTIPLY", lw.outputs["Facing"], .75), clamp=True)
    cr = N(nt, "ValToRGB")
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, .16, 0, 1)
    e[1].position, e[1].color = .85, (1.0, .96, .62, 1)
    for p, c in ((.20, (1.0, .38, 0, 1)), (.45, (1.0, .70, .03, 1))):
        cr.color_ramp.elements.new(p).color = c
    nt.links.new(heat, cr.inputs[0])
    em, tr, mx, out = N(nt, "Emission"), N(nt, "BsdfTransparent"), N(nt, "MixShader"), N(nt, "OutputMaterial")
    em.inputs["Strength"].default_value = 1.25 if name == "FourFire" else 1.7
    nt.links.new(cr.outputs[0], em.inputs["Color"])
    al = math_(nt, "MULTIPLY", oi.outputs["Alpha"], .92)
    if name != "FourFire":                           # the young flame thins out at its edges
        al = math_(nt, "MULTIPLY", al, math_(nt, "MULTIPLY", math_(nt, "POWER", math_(nt, "SUBTRACT", 1.0, lw.outputs["Facing"]), 1.7), math_(nt, "ADD", .75, math_(nt, "MULTIPLY", heat, 1.1))), clamp=True)
    nt.links.new(al, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    B.CACHE[key] = m
    return m


# ---------- the car ----------
WR = 21.0                                    # wheel radius
AX_F, AX_R = 74.0, -76.0                     # axles
ENG_X, ENG_Z, ENG_S = 24.0, 30.0, 0.92       # the engine inside the car: crank centre and scale
TRACK_Y = 34.0


def car_mat(xray=None, S=None):
    """Cherry paint. xray(t): 0 solid .. 1 see-through."""
    key = "M:CarM" + ("X" if xray else "")
    if key in B.CACHE:
        return B.CACHE[key]
    m = B.mat("CarM", CHERRY, .22, coat=.9, metal=.0)
    if xray:
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        src = out.inputs["Surface"].links[0].from_socket
        lw, v, tr, em, mx, m2 = N(nt, "LayerWeight"), N(nt, "Value"), N(nt, "BsdfTransparent"), N(nt, "Emission"), N(nt, "MixShader"), N(nt, "MixShader")
        lw.inputs["Blend"].default_value = .35
        em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (1.0, .22, .26, 1), .8
        tr.inputs["Color"].default_value = (1, .97, .97, 1)
        nt.links.new(math_(nt, "ADD", .035, math_(nt, "MULTIPLY", math_(nt, "POWER", lw.outputs["Facing"], 2.6), .5), clamp=True), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(v.outputs[0], m2.inputs[0]); nt.links.new(src, m2.inputs[1]); nt.links.new(mx.outputs[0], m2.inputs[2])
        nt.links.new(m2.outputs[0], out.inputs["Surface"])
        B.track(v.outputs[0], "default_value", xray, S)
    B.CACHE[key] = m
    return m


def body_loops(rows, n=9):
    """rows: (x, half width, z bottom, z top, corner radius) -> loops in the yz plane for loft()."""
    L = []
    for x, hw, z0, z1, r in rows:
        L.append([(x, -y, (z0 + z1) / 2 + z) for y, z in rrect(2 * hw, z1 - z0, r, n)])
    return L


def spline_rows(rows, step=3.0):
    """Smooth (Catmull-Rom) rows along x."""
    out_, xs = [], [r[0] for r in rows]
    x = xs[0]
    while x <= xs[-1] + 1e-6:
        i = max(0, min(len(rows) - 2, sum(1 for q in xs if q <= x) - 1))
        p0, p1, p2, p3 = rows[max(0, i - 1)], rows[i], rows[i + 1], rows[min(len(rows) - 1, i + 2)]
        t = (x - p1[0]) / (p2[0] - p1[0])
        r = [x]
        for k in range(1, 5):
            m1 = (p2[k] - p0[k]) / (p2[0] - p0[0]) * (p2[0] - p1[0])
            m2 = (p3[k] - p1[k]) / (p3[0] - p1[0]) * (p2[0] - p1[0])
            r.append((2 * t ** 3 - 3 * t * t + 1) * p1[k] + (t ** 3 - 2 * t * t + t) * m1 + (3 * t * t - 2 * t ** 3) * p2[k] + (t ** 3 - t * t) * m2)
        out_.append(tuple(r))
        x += step
    return out_


class Car:
    """A cherry-red toy roadster coupe, long hood, its near side cut open over the engine. Root moves along x; wheels turn by
    distance over radius. drive: show gearbox, shaft and back axle."""

    def __init__(self, S, x, ca, fire=False, drive=False, open_hood=True, xray=None, axle_glow=None):
        self.root = root = B.empty("CarRoot")
        B.track(root, "location", lambda t: (x(t), 0, 0), S)
        cm = car_mat(xray, S)
        rows = spline_rows([(-122, 27, 30, 50, 9), (-116, 33, 24, 58, 11), (-95, 38, 20, 64, 13), (-60, 40, 18, 66, 13), (-20, 40, 18, 66, 13), (20, 40, 18, 67, 13),
                            (60, 39, 18, 64, 13), (95, 36, 20, 57, 12), (112, 31, 23, 50, 10), (119, 25, 28, 44, 7)])
        body = loft("CarBody", body_loops(rows), cm)
        cuts = []
        for ax in (AX_F, AX_R):
            for s in (-1, 1):
                cuts.append(cyl_between("Arch", (ax, s * 60, WR), (ax, s * 19, WR), WR + 3.2, None, 64))
        cuts.append(box("Bay", -12, 58, -30, 30, 5 if drive else 14, 90 if open_hood else 58, None, r=4, b=1))
        if open_hood:
            cuts.append(box("Side", -9, 49.5, -60, -10, 23.5, 90, None, r=3, b=1))
        if drive:
            cuts.append(box("Tunnel", -112, 0, -30, 30, 5, 50, None, r=4, b=1))
        for c in cuts:
            bool_cut(body, c)
        apply_mods(body)
        for c in cuts:
            bpy.data.objects.remove(c)
        sharp(body, 40)
        obs = [body]
        # cabin: glass house under a red roof
        gl = glass_mat("CarGlass" + ("X" if xray else ""), (.45, .78, 1.0), .10 if xray else .30)
        cab = spline_rows([(-88, 25, 60, 64.5, 2), (-80, 28, 60, 76, 6), (-62, 29.5, 60, 92, 10), (-40, 30, 60, 96, 11), (-22, 29.5, 60, 92, 10), (-8, 28, 60, 78, 7), (0, 27, 60, 65, 2)], 2.0)
        obs.append(loft("Glass", body_loops(cab), gl))
        roof_ = spline_rows([(-72, 27, 84, 87.0, 1.2), (-62, 29.8, 88, 93, 2.2), (-40, 30.6, 91, 97.4, 3), (-24, 29.8, 88.5, 93.2, 2.2), (-17, 28, 84.5, 87.5, 1.2)], 2.0)
        obs.append(loft("Roof", body_loops(roof_), cm))
        for s in (-1, 1):
            for pts in ([(-84, 26.5, 64), (-76, 28.4, 78), (-66, 29.4, 88)], [(-44, 30.2, 64), (-44, 30.5, 80), (-44, 30.2, 93)], [(-3, 27.2, 64), (-11, 28.6, 77), (-21, 29.4, 89)]):
                obs.append(tube("Pillar", [(px, s * py, pz) for px, py, pz in dense_curve(pts)], 1.7, cm, 12))
        chrome = M("ChromeM", (.80, .82, .86), .15, metal=.9, clip=False)
        lampf, lampr = glow("LampF", (1.0, .92, .62), 1.3, clip=False), glow("LampR", (1.0, .10, .05), 1.2, clip=False)
        for s in (-1, 1):
            h = lathe("HeadL", [(0, 0), (5.6, 0), (6.4, 1.0), (6.4, 5), (0, 5)], chrome, 40)
            h.rotation_euler, h.location = (0, -pi / 2, 0), (117.5, s * 22, 44)
            g = lathe("HeadG", [(0, -1.2), (3, -1.0), (5.2, -.1), (5.2, .4), (0, .4)], lampf, 40)
            g.rotation_euler, g.location = (0, -pi / 2, 0), (117.4, s * 22, 44)
            tl = slab("TailL", 6, 10, 0, 3, lampr, 2, 1)
            tl.rotation_euler, tl.location = (0, -pi / 2, 0), (-117.5, s * 22, 46)
            obs += [h, g, tl]
            tl.hide_render = bool(xray)                # it would sit in front of the axle gear
        obs.append(box("BumpF", 114, 122, -30, 30, 24, 30, chrome, r=3, b=1.4))
        obs.append(box("BumpR", -125, -117, -31, 31, 26, 32, chrome, r=3, b=1.4))
        dark = M("TrimM", (.05, .035, .08), .5, clip=False)
        if not xray:
            obs.append(box("Seat", -62, -36, -24, 24, 44, 78, M("SeatM", (.95, .62, .25), .6, clip=False), r=6, b=3))
        for s in (-1, 1):
            if not xray:
                obs.append(tube("DoorLine", [(px, s * 40.05, pz) for px, pz in ((-48, 64), (-48, 34), (-44, 27), (-14, 27))], .28, dark, 8))
            if not xray:
                obs.append(box("Handle", -44, -36, s * 40.6 - .8, s * 40.6 + .8, 53, 55, chrome, r=.7, b=.5))
        # engine
        self.eng = er = B.empty("EngRoot", (ENG_X, 0, ENG_Z))
        er.rotation_euler, er.scale = (0, 0, -pi / 2), (ENG_S,) * 3
        self.four = Four(S, ca, er, fire=fire)
        obs.append(er)
        if not drive:
            obs.append(box("BayFloor", -9, 56, -26, 30, 15, 17.5, dark, r=3, b=1))
        lamp = B.point("BayLamp", (ENG_X + 6, -95, 78), 95000, 14, (1.0, .93, .84))
        lamp.visible_glossy = False
        obs.append(lamp)
        # wheels
        self.wheels = []
        for ax in (AX_F, AX_R):
            for s in (-1, 1):
                h = B.empty("WH", (ax, s * TRACK_Y, WR))
                h.rotation_euler = (0, 0, 0 if s < 0 else pi)
                wh = wheel(f"W{ax:.0f}{s}", WR, 13.0)
                wh.parent = h
                B.track(wh, "rotation_euler", lambda t, s=s: (0, (x(t) / WR) * (1 if s < 0 else -1), 0), S)
                obs.append(h)
                self.wheels.append(wh)
        if drive:
            obs += self.driveline(S, ca, x)
        for o in obs:
            if o.parent is None:
                o.parent = root

    def driveline(self, S, ca, x):
        """Gearbox behind the engine, the shaft down the middle, the back axle: all gold, turning."""
        gm = gold_mat()
        a = lambda t: x(t) / WR
        out_ = []
        cx = ENG_X - (2 * PITCH + 9) * ENG_S
        def along(ob, y0, z0, spin, x0):
            h = B.empty("Along", (x0, y0, z0))
            h.rotation_euler = (0, 0, -pi / 2)
            ob.parent = h
            B.track(ob, "rotation_euler", lambda t: (0, spin(t), 0), S)
            out_.append(h)
        gm = M("DriveM", GOLD, .24, metal=.2, coat=.6, clip=False, emit=GOLD, emit_strength=.35)
        g2m = M("Drive2M", (1.0, .30, .0), .24, metal=.2, coat=.6, clip=False, emit=(1.0, .30, .0), emit_strength=.4)
        g1 = gear("GB1", 14, 1.2, 4.0, gm, 1.5, 0)
        g2 = gear("GB2", 19, 1.2, 4.0, g2m, 1.5, 5)
        dc, th = 1.2 * (14 + 19) / 2, math.radians(135)             # the big gear sits towards the viewer and down
        gy, gz = -dc * sin(th), ENG_Z + dc * cos(th)
        # angles run about the shaft's own axis (0 = up, clockwise seen from the back of the car looking forward = towards -y)
        a1 = lambda t: math.radians(ca(t))
        a2 = lambda t: th + pi + pi / 19 - (a1(t) - th) * 14 / 19
        along(g1, 0, ENG_Z, a1, cx - 3)
        along(g2, gy, gz, a2, cx - 3)
        s0 = B.empty("Shaft")
        zs = gz
        L0, L1 = cx - 1, AX_R + 9
        sh = cyl_between("ShaftC", (0, 0, 0), (0, L0 - L1, 0), 2.3, gm, 32)
        sh.parent = s0
        for q in (0.12, .85):
            for k in range(2):
                f = box("Flange", -3.6, 3.6, (L0 - L1) * q - .7, (L0 - L1) * q + .7, -1.6, 1.6, gm, r=.8, b=.4)
                f.rotation_euler = (0, k * pi / 2, 0)
                f.parent = s0
        along(s0, gy, zs, a2, L1)
        # back axle with a ring gear
        ax = B.empty("Axle", (AX_R, 0, WR))
        c1 = cyl_between("AxleC", (0, -TRACK_Y, 0), (0, TRACK_Y, 0), 2.0, gm, 32)
        c1.parent = ax
        rg = gear("Ring", 22, 1.2, 3.0, g2m, 2.0, 5)
        rg.location = (0, gy + 7.6, 0)                                # its face meets the little gear on the shaft's end
        pn = gear("Pinion", 8, 1.2, 3.0, gm, 1.6, 0)
        pn.parent, pn.location = s0, (0, -1.6, 0)
        rg.parent = ax
        B.track(ax, "rotation_euler", lambda t: (0, a(t), 0), S)
        out_.append(ax)
        return out_


def dense_curve(pts, n=10):
    a, b, c = (Vector(p) for p in pts)
    m = b * 2 - (a + c) / 2
    return [a * (1 - t) ** 2 + m * 2 * t * (1 - t) + c * t * t for t in [i / n for i in range(n + 1)]]


def outdoors(S, x=None, near=True, seed=2):
    """Sunny toy country road: blue sky, green hills, lollipop trees, a lilac-grey road with white dashes."""
    State.cut, State.axis, State.wash, State.cut_gain, State.cut_piston = None, "Y", None, 2.35, False
    view()
    B.world((.50, .80, 1.0), .75, (.05, .32, .95))
    B.sun("Sun", (.45, .75, -.75), 3.0, 4, (1.0, .92, .78))
    rnd = random.Random(seed)
    grass = M("GrassM", (.12, .52, .03), .9, clip=False, noise=(.02, (.22, .62, .04), .8))
    quad = B.mesh("Ground", [(-3000, -1500, -.6), (4000, -1500, -.6), (4000, 6000, -.6), (-3000, 6000, -.6)], [(0, 1, 2, 3)], grass, False)
    road = M("RoadM", (.13, .11, .20), .8, clip=False, noise=(.35, (.17, .15, .25), .7))
    box("Road", -3000, 4000, -95, 95, -3, 0, road, r=1, b=.2)
    wh = M("LineM", (.95, .93, .88), .6, clip=False)
    for s in (-1, 1):
        box("Edge", -3000, 4000, s * 86 - 2, s * 86 + 2, -1, .15, wh, r=.5, b=.05)
    for k in range(-12, 40):
        box("Dash", k * 70, k * 70 + 34, 60, 65, -1, .15, wh, r=.5, b=.05)
    leaf = [M(f"LeafM{k}", c, .7, clip=False) for k, c in enumerate(((.05, .42, .04), (.10, .55, .05), (.30, .62, .03), (.95, .45, .03)))]
    trunk = M("TrunkM", (.30, .13, .05), .8, clip=False)
    blobs = [ball(f"Leaf{k}", 1, 4, .20, k) for k in range(3)]
    for k in range(3):
        blobs[k].materials.append(leaf[k])
    for i in range(90):
        tx, ty = -900 + i * 34 + rnd.uniform(-14, 14), rnd.choice((150, 210, 290, 420, 600)) + rnd.uniform(-20, 40)
        s = rnd.uniform(.8, 1.3)
        cyl_between("Trunk", (tx, ty, -1), (tx, ty, 50 * s), 4 * s, trunk, 12)
        me = blobs[i % 3]
        for j in range(3):
            o = B.link(bpy.data.objects.new("LeafB", me))
            o.location = (tx + rnd.uniform(-10, 10) * s, ty + rnd.uniform(-8, 8), (58 + 18 * j) * s)
            o.scale = ((30 - 6 * j) * s,) * 3
            o.rotation_euler = (0, 0, rnd.uniform(0, 6))
    hill = M("HillM", (.10, .46, .10), .95, clip=False)
    for i in range(16):
        o = B.prim("uv_sphere", "Hill", hill, (-2200 + i * 420, 2600 + rnd.uniform(-300, 500), -260), radius=1, segments=48, ring_count=24)
        o.scale = (rnd.uniform(420, 640), 320, rnd.uniform(430, 620))
    cl = M("CloudM", (1, 1, 1), .9, clip=False)
    cb = ball("CloudB", 1, 4, .05, 9)
    cb.materials.append(cl)
    for i in range(14):
        cx, cz = -2600 + i * 520 + rnd.uniform(-100, 100), rnd.uniform(1000, 1900)
        for dx, dz, r_ in ((-190, -30, 85), (-85, 10, 125), (50, 25, 150), (175, -20, 100)):
            o = B.link(bpy.data.objects.new("Cloud", cb))
            o.location, o.scale = (cx + dx, 4200, cz + dz), (r_ * 1.25, r_, r_ * .8)
    if near:
        tuft = tuft_mesh()
        for i in range(260):
            o = B.link(bpy.data.objects.new("Tuft", tuft))
            o.location = (-500 + i * 9 + rnd.uniform(-4, 4), rnd.choice((102, 112, 125, 140)) + rnd.uniform(-5, 5), -.6)
            o.scale = (rnd.uniform(.7, 1.4),) * 3
            o.rotation_euler = (0, 0, rnd.uniform(0, 6))


def tuft_mesh():
    vs, fs = [], []
    rnd = random.Random(1)
    for k in range(14):
        a, l = rnd.uniform(0, 6.28), rnd.uniform(7, 14)
        bx, by = rnd.uniform(-3, 3), rnd.uniform(-3, 3)
        dx, dy = cos(a), sin(a)
        i = len(vs)
        vs += [(bx - dy * .7, by + dx * .7, 0), (bx + dy * .7, by - dx * .7, 0), (bx + dx * l * .2 + dy * .4, by + dy * l * .2 - dx * .4, l * .6),
               (bx + dx * l * .2 - dy * .4, by + dy * l * .2 + dx * .4, l * .6), (bx + dx * l * .5, by + dy * l * .5, l)]
        fs += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
    me = bpy.data.meshes.new("Tuft")
    me.from_pydata(vs, [], fs)
    me.materials.append(M("TuftM", (.16, .60, .04), .8, clip=False))
    return me


# ---------- bike pedals ----------
def shoe(name, col=(.03, .30, 1.0)):
    """A sneaker, toe to +x, sole's underside at z = 0, ankle at the back, with a short sock and trouser leg above."""
    root = B.empty(name)
    um, so = M(name + "M", col, .5, clip=False), M("SoleM", (.93, .93, .90), .5, clip=False)
    def foot(rows, mat, nm):
        L = [[(x + q, y, z) for q, y in rrect(l, w, r, 8)] for x, l, w, z, r in rows]
        return loft(nm, L, mat)
    sole = foot([(1, 26.5, 8.6, 0, 4.2), (1, 27.4, 9.4, .5, 4.6), (1, 27.6, 9.6, 2.2, 4.7), (1, 27.0, 9.2, 2.8, 4.5)], so, name + "Sole")
    up = foot([(1, 26.6, 9.0, 2.6, 4.4), (.9, 26.6, 9.2, 4.2, 4.5), (.2, 24.6, 8.8, 6.2, 4.3), (-2.0, 19.6, 8.4, 8.0, 4.1), (-5.2, 13.2, 8.2, 9.6, 4.0), (-7.0, 9.8, 8.0, 11.6, 3.9), (-7.2, 9.4, 7.8, 13.2, 3.8)], um, name + "Up")
    parts = [sole, up]
    for k in range(4):
        lx = 5.0 - k * 2.6
        lz = 7.0 + k * .95
        parts.append(tube(name + f"L{k}", [(lx, -3.0, lz - .5), (lx - .3, 0, lz + .75), (lx, 3.0, lz - .5)], .42, so, 10))
    parts.append(foot([(-7.2, 8.6, 7.2, 12.8, 3.5), (-7.2, 8.4, 7.0, 18, 3.4)], M("SockM", (1.0, .80, .10), .8, clip=False), name + "Sock"))
    parts.append(foot([(-7.4, 11.6, 10.6, 17.2, 5.0), (-7.4, 12.2, 11.2, 18, 5.2), (-7.6, 13.4, 12.6, 40, 6.0), (-7.8, 15.0, 14.2, 62, 6.8), (-8.4, 17.0, 16.4, 125, 7.8)], M("JeanM", (.06, .10, .42), .85, clip=False), name + "Leg"))
    for o in parts:
        o.parent = root
    return root


class Pedals:
    """Bike crank about y at the origin, turning by ang(t) degrees (0 = near arm up, clockwise), with two shoes pushing."""
    ARM = 17.0

    def __init__(self, S, ang):
        gm = gold_mat()
        st = steel()
        A = self.ARM
        rot = B.empty("PedRot")
        ring = gear("ChainRing", 44, .62, .9, gm, 2.2, 5)
        ring.parent = rot
        ring.location = (0, -3.75, 0)
        bb = cyl_between("BB", (0, -7.0, 0), (0, 7.0, 0), 1.7, st, 32)
        bb.parent = rot
        for s, y in ((1, -6.0), (-1, 6.0)):
            arm = loft(f"Arm{s}", [[(x, z2, z) for x, z2 in rrect(w, 1.7, .6, 5)] for z, w in ((-2.4, 3.0), (-1.8, 4.2), (0, 4.6), (2.2, 3.8), (A - 2, 2.9), (A + .6, 3.0), (A + 1.8, 2.0))], gm)
            arm.rotation_euler = (0, 0 if s > 0 else pi, 0)
            arm.location = (0, y, 0)
            arm.parent = rot
        B.track(rot, "rotation_euler", lambda t: (0, math.radians(ang(t)), 0), S)
        for k, (s, y) in enumerate(((1, -12.2), (-1, 12.2))):
            pr = B.empty(f"Ped{k}")
            pd = box(f"Pedal{k}", -5, 5, -5.0, 5.0, -1.2, 1.2, M("PedM", (.42, .85, .02), .45, clip=False), r=1.2, b=.4)
            for q in range(4):
                g = box("Grip", -4.6 + q * 2.6, -3.6 + q * 2.6, -4.6, 4.6, 1.1, 1.55, M("PedD", (.05, .12, .02), .6, clip=False), r=.2, b=.1)
                g.parent = pr
            ax = cyl_between("PedAx", (0, -5 if s < 0 else 0, 0), (0, 0 if s < 0 else 5.5, 0), .7, st, 20)
            sh = shoe(f"Shoe{k}", (.03, .30, 1.0))
            sh.location = (-7.0, 0, 1.5)
            for o in (pd, ax, sh):
                o.parent = pr
            f = lambda t, s=s, y=y: (s * A * sin(math.radians(ang(t))), y, s * A * cos(math.radians(ang(t))))
            B.track(pr, "location", f, S)
            B.track(pr, "rotation_euler", lambda t, s=s: (0, math.radians(8 + 7 * s * sin(math.radians(ang(t)))), 0), S)
        for z0, z1 in ((13.7, 5.5), (-13.7, -5.5)):               # the chain runs back to the rear wheel
            cyl_between("Chain", (0, -3.75, z0), (-75, -3.75, z1 + 4), .62, rubber_mat(), 12)
        fr = M("FrameM", (.42, .85, .02), .3, coat=.6, clip=False)
        for a, b, r in (((0, 0, 0), (-16, 0, 60), 2.1), ((0, 0, 0), (52, 0, 52), 2.5), ((0, 3.2, 0), (-60, 3.6, 4), 1.4), ((0, -0.4, 0), (-60, -0.4, 4), 1.2)):
            cyl_between("Frame", a, b, r, fr, 28)
        cyl_between("BBShell", (0, -1.6, 0), (0, 4.4, 0), 3.1, fr, 40)
