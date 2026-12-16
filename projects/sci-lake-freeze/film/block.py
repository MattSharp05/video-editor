"""The lake cut open like a slice of cake: soil, snow, pines, water coloured by temperature, an ice lid.

Front cut at y = 0 facing the camera (-Y). Water surface z = 0. Colour language: amber = warm water, deep blue = the
heaviest water (about 39 F), pale blue = colder and lighter, white = ice.
"""
from frost import *   # noqa: F401,F403
from lake import new_mat

WARM, HEAVY, LIGHT = (.95, .36, .06), (.003, .055, .34), (.30, .72, .95)
W2, DEP, BOT, DY = 2.5, 3.7, -4.9, 4.2          # half width, lake depth, block bottom, block depth


def bowl(x, y, w=2.08, dep=DEP):
    """Height of the ground: a snowy bank around a lake that is deepest at the front cut."""
    q = math.hypot(x / w, max(0, y - .2) / 3.35)
    n_ = .10 * noise.noise(Vector((x * .9, y * .9, 3))) + .03 * noise.noise(Vector((x * 3, y * 3, 5)))
    if q >= 1:
        return .20 + .22 * B.smooth(q, 1, 1.35) + n_ * .8
    return .20 - (dep + .20) * (1 - q ** 3.2) ** .75 + n_


def soil_mat():
    """Cut face in bands measured down from the surface (vertex attribute `down`): snow, turf, clay, stones."""
    m, n = new_mat("Soil")
    d = n("ShaderNodeAttribute", attribute_name="down").outputs["Fac"]
    geo = n("ShaderNodeNewGeometry")
    p = geo.outputs["Position"]
    nz = n("ShaderNodeTexNoise", {"Vector": p, "Scale": 1.6, "Detail": 5}).outputs["Fac"]
    fine = n("ShaderNodeTexNoise", {"Vector": p, "Scale": 22, "Detail": 5}).outputs["Fac"]
    dd = n.math("ADD", d, n.math("MULTIPLY", n.math("SUBTRACT", nz, .5), .55))
    col = n.ramp(n.remap(dd, 0, 3.2), [(0, (.10, .055, .028)), (.12, (.20, .105, .05)), (.35, (.33, .19, .10)), (.62, (.24, .15, .10)), (1, (.15, .12, .11))])
    wob = n("ShaderNodeTexNoise", {"Vector": p, "Scale": 5.0, "Detail": 2}).outputs["Color"]
    pw = n("ShaderNodeVectorMath", {0: p, 1: n("ShaderNodeVectorMath", {0: wob, "Scale": .16}, op="SCALE").outputs[0]}, op="ADD").outputs[0]
    st = None
    for sc, th in ((1.7, .30), (4.2, .24)):
        vo = n("ShaderNodeTexVoronoi", {"Vector": pw, "Scale": sc})
        rnd = n("ShaderNodeSeparateXYZ", {0: vo.outputs["Color"]})
        q = n.math("MULTIPLY", n.remap(n.math("SUBTRACT", vo.outputs["Distance"], n.math("MULTIPLY", rnd.outputs[1], .12)), th, th - .05, 0, 1), n.math("GREATER_THAN", rnd.outputs[0], .5))
        st = q if st is None else n.math("MAXIMUM", st, q)
    col = n.mixc(st, col, n.mixc(wob, (.22, .20, .19), (.42, .38, .33)))
    col = n.mixc(n.remap(fine, .35, .75, 0, .5), col, (.07, .04, .025))
    bump = n("ShaderNodeBump", {"Height": n.math("ADD", fine, n.math("MULTIPLY", st, 1.5)), "Strength": .5, "Distance": .03})
    b = n("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": .85, "Normal": bump.outputs[0]})
    n("ShaderNodeOutputMaterial", {"Surface": b.outputs[0]})
    m["nofog"] = True
    return m


class Block:
    """b = Block(S, cols=fn(t) -> (bottom, middle, top), ice=fn(t) -> thickness, snow=True). Parent everything to b.root."""

    def __init__(self, S, cols=None, ice=None, season="winter", x0=0.0, name="", pines=True, water=True, fogk=.62, stones_=True, weeds=True,
                 icy=None, dep=DEP, bot=BOT, closed=False, lip=True, icex=None, facek=.22):
        self.S, self.name, self.icex, self.facek = S, name, icex, facek
        self.g = lambda x, y: bowl(x, y, dep=dep)
        self.root = B.empty("Block" + name)
        self.obs = []
        keep = set(bpy.data.objects)
        nx, ny = 100, 70
        xs = [W2 * (2 * i / nx - 1) for i in range(nx + 1)]
        ys = [DY * j / ny for j in range(ny + 1)]
        top = [(x, y, self.g(x, y)) for y in ys for x in xs]
        fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
        # ground above the waterline is snow (or autumn grass), below it is lake bed
        m, n = new_mat("Top" + name)
        geo = n("ShaderNodeNewGeometry")
        z = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeTexCoord").outputs["Object"]}).outputs["Z"]
        nz = n("ShaderNodeTexNoise", {"Vector": geo.outputs["Position"], "Scale": 14, "Detail": 6}).outputs["Fac"]
        sand = n.mixc(n.remap(nz, .35, .65), (.36, .32, .24), (.22, .20, .16))
        land = n.mixc(n.remap(nz, .35, .65), (.86, .92, 1), (.80, .88, 1)) if season == "winter" else n.mixc(n.remap(nz, .35, .65), (.36, .20, .03), (.20, .20, .03))
        base = n.mixc(n.remap(z, .0, .05), sand, land)
        bp = n("ShaderNodeBump", {"Height": nz, "Strength": .35, "Distance": .03})
        pb = n("ShaderNodeBsdfPrincipled", {"Base Color": base, "Roughness": .8, "Normal": bp.outputs[0]})
        n("ShaderNodeOutputMaterial", {"Surface": pb.outputs[0]})
        B.mesh("Top" + name, top, fs, m)
        self.bedmat = m
        # cut faces: front, left, right
        soil = soil_mat()
        rows = 46
        for nm, line in (("F", [(x, 0.0) for x in xs]), ("L", [(-W2, y) for y in reversed(ys)]), ("R", [(W2, y) for y in ys])) + ((("K", [(x, DY) for x in reversed(xs)]),) if closed else ()):
            vs, dn = [], []
            for (x, y) in line:
                h = self.g(x, y)
                for k in range(rows + 1):
                    q = (k / rows) ** 1.5
                    vs.append((x, y, h + (bot - h) * q))
                    dn.append((h - bot) * q)
            f2 = [(i * (rows + 1) + k, i * (rows + 1) + k + 1, (i + 1) * (rows + 1) + k + 1, (i + 1) * (rows + 1) + k) for i in range(len(line) - 1) for k in range(rows)]
            o = B.mesh("Cut" + nm + name, vs, f2, soil)
            o.data.attributes.new("down", "FLOAT", "POINT").data.foreach_set("value", dn)
        # a band of snow along the top of the cut
        if season == "winter" and lip:
            sm = snow_mat("SnowB" + name)
            for nm, line in (("F", [(x, -.015) for x in xs if self.g(x, 0) > .02]), ):
                for part in ([p for p in line if p[0] < 0], [p for p in line if p[0] > 0]):
                    vs = []
                    for (x, y) in part:
                        h, th = self.g(x, 0), .13 + .03 * sin(x * 7)
                        for a in range(9):
                            q = pi * a / 8
                            vs.append((x, y - .035 * sin(q) + .02, h + .02 - th * (a / 8)))
                    f2 = [(i * 9 + a, i * 9 + a + 1, (i + 1) * 9 + a + 1, (i + 1) * 9 + a) for i in range(len(part) - 1) for a in range(8)]
                    B.mesh("SnowLip" + name, vs, f2, sm)
        # ---- water
        self.cols = cols or (lambda t: (HEAVY, B.lerp(HEAVY, LIGHT, .25), LIGHT))
        self.water = water
        if water:
            self.front = self._water_front(xs)
        self.k = fogk
        if stones_:
            r = random.Random(7)
            ms = [B.mat(f"BSt{name}{k}", c, .7, noise=(5, tuple(q * .6 for q in c), .7)) for k, c in enumerate(((.30, .29, .27), (.42, .34, .25), (.20, .22, .25)))]
            for i in range(26):
                x, y = r.uniform(-1.7, 1.7), .12 + 2.2 * r.random() ** 1.6
                s = r.uniform(.05, .20)
                me = rock_mesh(r.randrange(6)).copy()
                me.materials.append(r.choice(ms))
                o = B.link(bpy.data.objects.new("BStone", me))
                o.location, o.scale, o.rotation_euler = (x, y + s, self.g(x, y + s) + s * .2), (s, s, s), (0, 0, r.uniform(0, 6))
        if weeds:
            for i, (x, y, h) in enumerate(((-1.35, .45, .8), (-1.05, .9, 1.15), (1.25, .5, .75), (.75, 1.5, 1.0), (1.5, .9, .6), (-.4, 1.9, 1.0))):
                weed(S, x, y, self.g(x, y), h, 7, 60 + i, sway=.10, root_r=.08)
        if pines:
            for i, (x, y, h) in enumerate(((-2.05, 2.3, 1.7), (-1.5, 3.75, 2.1), (-.65, 3.95, 1.6), (.35, 3.9, 2.2), (1.25, 3.8, 1.7), (2.0, 3.1, 2.1), (2.2, 1.9, 1.35), (-2.25, 1.2, 1.15))):
                pine(x, y, self.g(x, y) - .05, h, i, season == "winter")
        self.icefn = ice
        if ice:
            self._ice(xs, icy)
        for o in bpy.data.objects:
            if o not in keep and o.parent is None and o is not self.root:
                o.parent = self.root
        self.root.location = (x0, 0, 0)

    def temp_color(self, n, z):
        """Water colour by height from three animated colours."""
        c = []
        for k in range(3):
            rgb = n("ShaderNodeRGB")
            B.track(rgb.outputs[0], "default_value", lambda t, k=k: (*self.cols(t)[k], 1), self.S, 2)
            c.append(rgb.outputs[0])
        lo = n.mixc(n.remap(z, -DEP, -1.5, 0, 1, True), c[0], c[1])
        return n.mixc(n.remap(z, -1.5, -.1, 0, 1, True), lo, c[2])

    def _water_front(self, xs):
        """The wet face of the cut: clear tinted skin with a soft sheen, so things behind it stay sharp."""
        vs, rows = [], 30
        sel = [x for x in xs if self.g(x, 0) < 0]
        for x in sel:
            h = self.g(x, 0)
            for k in range(rows + 1):
                vs.append((x, .004, h * k / rows))
        fs = [(i * (rows + 1) + k, (i + 1) * (rows + 1) + k, (i + 1) * (rows + 1) + k + 1, i * (rows + 1) + k + 1) for i in range(len(sel) - 1) for k in range(rows)]
        m, n = new_mat("WaterFace" + self.name)
        m["nofog"] = True
        geo = n("ShaderNodeNewGeometry")
        z = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]}).outputs["Z"]
        col = self.temp_color(n, z)
        em = n("ShaderNodeEmission", {"Color": col, "Strength": 1.0})
        a = n("ShaderNodeMixShader", {0: self.facek, 1: n("ShaderNodeBsdfTransparent").outputs[0], 2: em.outputs[0]})
        gl = n("ShaderNodeBsdfGlossy", {"Roughness": .10, "Color": (1, 1, 1, 1)})
        out = n("ShaderNodeMixShader", {0: .045, 1: a.outputs[0], 2: gl.outputs[0]})
        lp = n("ShaderNodeLightPath")
        fin = n("ShaderNodeMixShader", {0: lp.outputs["Is Shadow Ray"], 1: out.outputs[0], 2: n("ShaderNodeBsdfTransparent").outputs[0]})
        n("ShaderNodeOutputMaterial", {"Surface": fin.outputs[0]})
        return B.mesh("WaterFace" + self.name, vs, fs, m)

    def soak(self, skip=()):
        """Everything behind the cut and below the surface fades into the water colour with depth behind the face."""
        for m in list(bpy.data.materials):
            if not m.node_tree or m.get("nofog") or m.get("fogged") or any(m.name.startswith(s) for s in skip):
                continue
            out = next((x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL"), None)
            if not out or not out.inputs["Surface"].links:
                continue
            m["fogged"] = True
            n = NT(m.node_tree)
            src = out.inputs["Surface"].links[0].from_socket
            geo, lp = n("ShaderNodeNewGeometry"), n("ShaderNodeLightPath")
            p = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]})
            f = n.math("SUBTRACT", 1, n.math("EXPONENT", n.math("MULTIPLY", n.math("MAXIMUM", p.outputs["Y"], 0), -self.k)))
            f = n.math("MULTIPLY", f, n.math("LESS_THAN", p.outputs["Z"], 0.0))
            f = n.math("MULTIPLY", f, n.math("GREATER_THAN", p.outputs["Y"], .003))
            f = n.math("MULTIPLY", f, n.math("SUBTRACT", 1, lp.outputs["Is Diffuse Ray"]))
            f = n.math("MULTIPLY", f, n.math("SUBTRACT", 1, lp.outputs["Is Shadow Ray"]))
            e = n("ShaderNodeEmission", {"Color": self.temp_color(n, p.outputs["Z"]), "Strength": 1.0})
            mx = n("ShaderNodeMixShader", {0: f, 1: src, 2: e.outputs[0]})
            n.link(mx.outputs[0], out.inputs["Surface"])

    def _ice(self, xs, icy):
        """The lid: a slab that thickens downward (shape key), with a bright cut edge."""
        S = self.S
        m = icy or ice_mat("IceLid" + self.name, rough=.10, cracks=.75, cloud=.6, scale=1.6, glow=.10)
        m["nofog"] = True
        nx, ny = 60, 40
        X = [2.12 * (2 * i / nx - 1) for i in range(nx + 1)]
        Y = [.0 + 3.5 * j / ny for j in range(ny + 1)]
        vt = [(x, y, .012) for y in Y for x in X]
        vb = [(x, y, min(-.05, max(-1.0, self.g(x, y) - .01))) for y in Y for x in X]
        N = len(vt)
        w = nx + 1
        fs = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(ny) for i in range(nx)]
        fb = [tuple(N + q for q in reversed(f)) for f in fs]
        side = [(N + i, N + i + 1, i + 1, i) for i in range(nx)]
        ob = B.mesh("IceLid" + self.name, vt + vb, fs + fb + side, m, smooth_shade=False)
        ob.shape_key_add(name="Basis")
        k = ob.shape_key_add(name="Thin")
        k.data.foreach_set("co", [q for v in vt for q in v] + [q for (x, y, z) in vb for q in (x, y, .004 + .03 * noise.noise(Vector((x * 1.5, y * 1.5, 0))))])
        B.track(k, "value", lambda t: 1 - B.clamp(self.icefn(t)), S)
        ob.location.y = -.012
        if self.icex:
            B.track(ob, "location", lambda t: self.icex(t), S)
        B.visible(ob, lambda t: self.icefn(t) > .004, S)
        self.ice = ob


    def bottom_ice(self, level):
        """The what-if: ice filling the bowl from the bed up to level(t), as a bright cut face and a rising floor."""
        S = self.S
        o = self.front
        me = o.data.copy()
        m = ice_mat("IceUp", rough=.2, cracks=.9, cloud=.9, scale=1.6, glow=.35)
        m["nofog"] = True
        n = NT(m.node_tree)
        out_ = next(x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL")
        src = out_.inputs["Surface"].links[0].from_socket
        geo = n("ShaderNodeNewGeometry")
        z = n("ShaderNodeSeparateXYZ", {0: geo.outputs["Position"]}).outputs["Z"]
        wob = n("ShaderNodeTexNoise", {"Vector": geo.outputs["Position"], "Scale": 2.5}).outputs["Fac"]
        lv = n("ShaderNodeValue")
        B.track(lv.outputs[0], "default_value", level, S)
        e = n.math("ADD", lv.outputs[0], n.math("MULTIPLY", n.math("SUBTRACT", wob, .5), .12))
        tr = n("ShaderNodeBsdfTransparent")
        solid = n("ShaderNodeMixShader", {0: .55, 1: src, 2: n("ShaderNodeEmission", {"Color": (.42, .66, .86, 1), "Strength": .55}).outputs[0]})
        rim = n("ShaderNodeMixShader", {0: n.remap(n.math("SUBTRACT", e, z), 0, .07, 1, 0), 1: solid.outputs[0], 2: n("ShaderNodeEmission", {"Color": (.8, .95, 1, 1), "Strength": 1.3}).outputs[0]})
        mx = n("ShaderNodeMixShader", {0: n.math("LESS_THAN", z, e), 1: tr.outputs[0], 2: rim.outputs[0]})
        n.link(mx.outputs[0], out_.inputs["Surface"])
        me.materials.clear()
        me.materials.append(m)
        f = B.link(bpy.data.objects.new("IceUpF", me))
        f.location.y = -.01
        f.parent = self.root
        fl = B.mat("IceUpTop", (.62, .82, .95), .22, coat=.5, noise=(2.5, (.9, .97, 1), .9), bump=(5, .5))
        g = B.prim("plane", "IceUpT", fl, size=1)
        g.scale = (4.16, 3.6, 1)
        g.parent = self.root
        B.track(g, "location", lambda t: (0, 1.8, level(t)), S)


def top_water(S, name="Surf", rough=.05, z=-.004):
    """The open lake surface inside the block, with small ripples."""
    m, n = new_mat(name)
    m["nofog"] = True
    geo, lp = n("ShaderNodeNewGeometry"), n("ShaderNodeLightPath")
    nz = n("ShaderNodeTexNoise", {"Vector": geo.outputs["Position"], "Scale": 3.5, "Detail": 3}, noise_dimensions="4D")
    B.track(nz.inputs["W"], "default_value", lambda t: t * .8, S, 2)
    bp = n("ShaderNodeBump", {"Height": nz.outputs["Fac"], "Strength": .35, "Distance": .05})
    gl = n("ShaderNodeBsdfGlossy", {"Roughness": rough, "Normal": bp.outputs[0]})
    fr = n("ShaderNodeFresnel", {"IOR": 1.33, "Normal": bp.outputs[0]})
    a = n("ShaderNodeMixShader", {0: n.math("ADD", fr.outputs[0], .06, True), 1: n("ShaderNodeBsdfTransparent").outputs[0], 2: gl.outputs[0]})
    fin = n("ShaderNodeMixShader", {0: lp.outputs["Is Shadow Ray"], 1: a.outputs[0], 2: n("ShaderNodeBsdfTransparent").outputs[0]})
    n("ShaderNodeOutputMaterial", {"Surface": fin.outputs[0]})
    vs = [(x * 2.12 / 20, y * 3.5 / 20, z) for y in range(21) for x in range(-20, 21)]
    fs = [(j * 41 + i, j * 41 + i + 1, (j + 1) * 41 + i + 1, (j + 1) * 41 + i) for j in range(20) for i in range(40)]
    return B.mesh(name, vs, fs, m)


def stage(S, target=(0, 0, -1.6), r=9.0, p=.36, back=(.045, .20, .30), ground=BOT, world=((.012, .04, .065), (.03, .12, .18)), floor=(.02, .075, .105), **tp):
    """Studio for the block: dark teal, a soft glow behind, warm key, cool fill, narrow rim."""
    B.world(world[0], 1.0, world[1])
    ls = B.three_point(target, r, p, **tp)
    for l in ls:
        l.visible_glossy = l.visible_transmission = l.visible_camera = False
    m, n = new_mat("BackM")
    m["nofog"] = True
    tc = n("ShaderNodeTexCoord")
    ln = n("ShaderNodeVectorMath", {0: tc.outputs["Object"]}, op="LENGTH")
    e = n("ShaderNodeEmission", {"Color": (*back, 1), "Strength": n.remap(ln.outputs["Value"], 0, 15, 1.1, .25, True)})
    n("ShaderNodeOutputMaterial", {"Surface": e.outputs[0]})
    b = B.prim("plane", "BackP", m, (target[0], 17, target[2] + 1), size=80)
    b.rotation_euler = (pi / 2, 0, 0)
    b.visible_shadow = False
    if ground is not None:
        fm = B.mat("FloorM", floor, .5)
        fm["nofog"] = True
        B.prim("plane", "FloorP", fm, (0, 0, ground - .01), size=80)
    return ls
