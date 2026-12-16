"""Props for single shots: water drops, seesaw, glasses with ice and oil, heat wisps, arrows of snow wind."""
from block import *   # noqa: F401,F403
from lake import new_mat


def jelly(name, col, glow=.25, S=None):
    """Clear coloured drop that stays bright in front of anything: tinted glass look without refraction noise.
    col: (r, g, b) or fn(t)."""
    m, n = new_mat(name)
    m["nofog"] = True                                        # the water tint would cut through it at the front face
    rgb = n("ShaderNodeRGB")
    if callable(col):
        B.track(rgb.outputs[0], "default_value", lambda t: (*col(t), 1), S)
    else:
        rgb.outputs[0].default_value = (*col, 1)
    lw = n("ShaderNodeLayerWeight", {"Blend": .35})
    rim = n.mixc(n.math("MULTIPLY", lw.outputs["Facing"], .45), rgb.outputs[0], (1, 1, 1))
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": rgb.outputs[0], "Roughness": .10, "Coat Weight": 1.0, "Subsurface Weight": .5, "Subsurface Scale": .12,
                                       "Subsurface Radius": (1, 1, 1), "Emission Color": rim, "Emission Strength": glow})
    p.subsurface_method = "BURLEY"
    n("ShaderNodeOutputMaterial", {"Surface": p.outputs[0]})
    return m


def drop_mesh(tip=.55):
    """A water drop: round belly, soft tip up. Radius 1."""
    key = f"drop{tip}"
    if key not in B.CACHE:
        V, F, nv, na = [], [], 40, 48
        for i in range(nv + 1):
            a = pi * i / nv
            z, r = cos(a), sin(a)
            if z > 0:
                r *= (1 - z ** 2) ** (.5 * tip)
                z *= 1 + .55 * tip
            V += [(r * cos(2 * pi * j / na), r * sin(2 * pi * j / na), z) for j in range(na)]
        for i in range(nv):
            F += [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for j in range(na)]
        o = B.mesh(key, V, [f[::-1] for f in F])
        B.CACHE[key] = o.data
        bpy.data.objects.remove(o)
    return B.CACHE[key]


def drop(S, name, m, pos, size=.16, tip=.0, squash=None):
    """pos(t) -> location. squash(t): >0 flattens, <0 stretches."""
    me = drop_mesh(tip).copy()
    me.materials.clear()
    me.materials.append(m)
    o = B.link(bpy.data.objects.new(name, me))
    B.track(o, "location", pos, S)
    if squash or callable(size):
        sz = size if callable(size) else (lambda t: size)
        sq = squash or (lambda t: 0)
        B.track(o, "scale", lambda t: (max(.001, sz(t) * (1 + .5 * sq(t))), max(.001, sz(t) * (1 + .5 * sq(t))), max(.001, sz(t) * (1 - sq(t)))), S)
    else:
        o.scale = (size,) * 3
    return o


def lathe(name, prof, m, n_=96):
    vs = [(r * cos(2 * pi * j / n_), r * sin(2 * pi * j / n_), z) for r, z in prof for j in range(n_)]
    fs = [(i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) * n_ + (j + 1) % n_, (i + 1) * n_ + j) for i in range(len(prof) - 1) for j in range(n_)]
    o = B.mesh(name, vs, fs, m)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def glassy(name, color=(1, 1, 1), ior=1.45, rough=.0, tint=None, glow=None):
    """Real refraction; shadow rays pass so nothing inside goes black."""
    m, n = new_mat(name)
    lp = n("ShaderNodeLightPath")
    g = n("ShaderNodeBsdfPrincipled", {"Base Color": (*color, 1), "Roughness": rough, "IOR": ior, "Transmission Weight": 1.0})
    if glow:
        g.inputs["Emission Color"].default_value, g.inputs["Emission Strength"].default_value = (*glow[0], 1), glow[1]
    tr = n("ShaderNodeBsdfTransparent", {"Color": (*(tint or tuple(.9 * c + .05 for c in color)), 1)})
    mx = n("ShaderNodeMixShader", {0: n.math("MAXIMUM", lp.outputs["Is Shadow Ray"], lp.outputs["Is Diffuse Ray"]), 1: g.outputs[0], 2: tr.outputs[0]})
    n("ShaderNodeOutputMaterial", {"Surface": mx.outputs[0]})
    return m


def thin_glass():
    """Glass wall without refraction: clear, with bright edges and reflections (the liquid does the bending)."""
    m, n = new_mat("GlassM")
    lw, lp = n("ShaderNodeLayerWeight", {"Blend": .22}), n("ShaderNodeLightPath")
    gl = n("ShaderNodeBsdfGlossy", {"Roughness": .03, "Color": (1, 1, 1, 1)})
    tr = n("ShaderNodeBsdfTransparent", {"Color": n.mixc(lw.outputs["Facing"], (.97, 1, 1), (.62, .80, .86))})
    a = n("ShaderNodeMixShader", {0: n.math("MULTIPLY", lw.outputs["Fresnel"], .8), 1: tr.outputs[0], 2: gl.outputs[0]})
    f = n("ShaderNodeMixShader", {0: lp.outputs["Is Shadow Ray"], 1: a.outputs[0], 2: n("ShaderNodeBsdfTransparent", {"Color": (.95, .98, 1, 1)}).outputs[0]})
    n("ShaderNodeOutputMaterial", {"Surface": f.outputs[0]})
    return m


def tumbler(name, x, liquid, r=.95, h=2.5, fill=1.95):
    """A drinking glass with a thick base, and a liquid body that just overlaps the wall (no air gap line)."""
    g = B.CACHE.get("glassm") or thin_glass()
    B.CACHE["glassm"] = g
    prof = [(0, 0), (r * .90, 0), (r * .96, .05), (r, .30), (r * 1.06, h), (r * 1.045, h + .03), (r * 1.01, h), (r * .95, .34), (r * .88, .24), (0, .22)]
    a = lathe(name + "G", prof, g)
    rl = lambda z: r * .95 + (r * .06) * (z - .34) / (h - .34) + .004
    b = lathe(name + "L", [(0, .215), (r * .885, .235), (rl(.34), .34), (rl(fill), fill - .03), (rl(fill) - .03, fill), (0, fill)], liquid)
    a.location.x = b.location.x = x
    return a, b


def wisps(S, n_, x, y, z0, z1, seed=1, rate=1.0, width=.06, color=(1, .42, .06), strength=2.2, gate=None, spread=.12, bend=0.0):
    """Heat leaking up: glowing ribbons that rise, curl and fade. gate(i, t) -> 0..1 dims a ribbon."""
    r = random.Random(seed)
    obs = []
    for i in range(n_):
        m, n = new_mat(f"Wisp{seed}_{i}")
        m["nofog"] = True
        uv = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeTexCoord").outputs["UV"]})
        mv = n("ShaderNodeValue")
        ph, sp = r.uniform(0, 1), r.uniform(.8, 1.2)
        B.track(mv.outputs[0], "default_value", lambda t, ph=ph, sp=sp: (t * .75 * rate * sp + ph) % 1.0 * 1.7 - .35, S)
        d = n.math("SUBTRACT", mv.outputs[0], uv.outputs["Y"])
        body = n.math("MULTIPLY", n.remap(d, 0, .26, 0, 1, True), n.remap(d, .22, .75, 1, 0, True))
        edge = n.math("POWER", n.math("SINE", n.math("MULTIPLY", uv.outputs["X"], pi)), 1.5)
        ends = n.math("MULTIPLY", n.remap(uv.outputs["Y"], .02, .34, 0, 1, True), n.remap(uv.outputs["Y"], 1, .66, 0, 1, True))
        gt = n("ShaderNodeValue")
        B.track(gt.outputs[0], "default_value", lambda t, i=i: strength * (gate(i, t) if gate else 1), S)
        st = n.math("MULTIPLY", n.math("MULTIPLY", n.math("MULTIPLY", body, edge), ends), gt.outputs[0])
        e = n("ShaderNodeEmission", {"Color": (*color, 1), "Strength": st})
        fa = n("ShaderNodeBsdfTransparent", {"Color": n.mixc(n.math("MULTIPLY", st, .35, True), (1, 1, 1), (.4, .25, .15))})
        n("ShaderNodeOutputMaterial", {"Surface": n("ShaderNodeAddShader", {0: fa.outputs[0], 1: e.outputs[0]}).outputs[0]})
        x0, y0 = r.uniform(*x), r.uniform(*y)
        z_0, z_1 = z0 + r.uniform(-.1, .1), z1 + r.uniform(-.2, .2)
        seg, V, F, U = 40, [], [], []
        p0, am, fr = r.uniform(0, 6), spread * r.uniform(.6, 1.3), r.uniform(1.0, 1.6)
        for k in range(seg + 1):
            q = k / seg
            def at(q):                                  # bend: the ribbon turns and spreads under a ceiling
                o = max(0, q - .55) / .45
                h_ = min(q, .55 + .45 * (o - .5 * o * o)) if bend else q
                return Vector((am * sin(p0 + q * fr * 2 * pi) * (.3 + q) + bend * o * o * (1 if i % 2 else -1), z_0 + (z_1 - z_0) * h_ / (.775 if bend else 1)))
            c_, tg = at(q), (at(q + .01) - at(q - .01)).normalized()
            w = width * (1 - .4 * q)
            V += [(c_.x - w * tg.y, .02 * sin(q * 9), c_.y + w * tg.x), (c_.x + w * tg.y, -.02 * sin(q * 9), c_.y - w * tg.x)]
            U += [(0, q), (1, q)]
        F = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(seg)]
        o = B.mesh(f"Wisp{i}", V, F, m)
        uvl = o.data.uv_layers.new()
        for l in o.data.loops:
            uvl.data[l.index].uv = U[l.vertex_index]
        o.location = (x0, y0, 0)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        obs.append(o)
    return obs


def snowfall(S, n_=160, box=((-4, 4), (-3, 6), (0, 6)), seed=5, wind=(-1.6, 0, -1.5), r=(.012, .03)):
    """Snow blown by a cold wind; flakes wrap inside the box."""
    rr = random.Random(seed)
    m = B.emission("Flake", (.85, .94, 1), .9)
    m["nofog"] = True
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
    o0 = bpy.context.object
    me = o0.data
    me.materials.append(m)
    bpy.data.objects.remove(o0)
    for i in range(n_):
        o = B.link(bpy.data.objects.new(f"Fl{i}", me))
        o.visible_shadow = False
        p, ph = [rr.uniform(*b) for b in box], rr.uniform(0, 6)
        s = rr.uniform(*r)
        o.scale = (s * 1.5, s, s)
        k = rr.uniform(.7, 1.3)

        def pos(t, p=p, ph=ph, k=k):
            q = []
            for a in range(3):
                lo, hi = box[a]
                q.append(lo + (p[a] - lo + wind[a] * k * t) % (hi - lo))
            return (q[0] + .08 * sin(3 * t + ph), q[1], q[2])
        B.track(o, "location", pos, S)
        o.animation_data.action and None


def seesaw(S, tilt, loc=(0, 0, 0), arm=1.9):
    """A toy balance: gold beam on a steel post, two cups. tilt(t) in radians, + = right side down.
    Returns fn(side, t) -> cup floor centre in world space."""
    root = B.empty("Saw", loc)
    gold = B.mat("SawGold", (.95, .50, .06), .28, coat=.8)
    steel = B.mat("SawSteel", (.50, .56, .62), .25, metal=.9)
    white = B.mat("SawCup", (.86, .90, .93), .35, coat=.6)
    post = lathe("Post", [(0, -1.7), (.75, -1.7), (.78, -1.62), (.70, -1.52), (.16, -1.40), (.11, -1.1), (.09, 0), (0, .05)], steel)
    post.parent = root
    beam = B.empty("Beam")
    beam.parent = root
    b = B.prim("cube", "BeamB", gold, (0, 0, 0), size=1)
    b.scale = (arm * 2 + .2, .16, .13)
    B.bevel(b, .05, 5)
    b.parent = beam
    hub = B.prim("cylinder", "Hub", steel, (0, 0, 0), vertices=48, radius=.17, depth=.30)
    hub.rotation_euler = (pi / 2, 0, 0)
    hub.parent = beam
    B.track(beam, "rotation_euler", lambda t: (0, tilt(t), 0), S)

    def cup(side, t):
        a = tilt(t)
        return Vector(loc) + Vector((side * arm * cos(a), 0, -side * arm * sin(a) + .22))
    for sd in (-1, 1):
        c = lathe(f"Cup{sd}", [(0, 0), (.52, .02), (.66, .14), (.70, .24), (.64, .22), (.50, .08), (0, .05)], white, 64)
        st = B.prim("cylinder", f"CupS{sd}", gold, (0, 0, -.11), vertices=32, radius=.095, depth=.28)   # gold and thick: a steel stem vanished against the sky at phone size
        st.parent = c
        B.track(c, "location", lambda t, sd=sd: cup(sd, t), S)
    return cup
