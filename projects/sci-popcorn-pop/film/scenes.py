"""Why popcorn pops: 28 shots. 1 unit = about 8 mm (one kernel). Z up, cutaways face -Y.

Colour language: amber = hull, cream = starch, blue glints = water, orange glints = water hotter than boiling,
white puffs = steam, hot orange light = the stove.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel import *   # noqa: F401,F403  (B, math, random, Vector, noise, Quaternion, bpy, surf, shell ...)

BLUE, HOT = (.01, .16, 1.0), (1.0, .21, .0)
sin, cos, pi = math.sin, math.cos, math.pi
UP = -.085      # lens shift: the subject sits at about 42 % of frame height, above the captions


# ---------- camera ----------
def cam(S, fn, lens=50, fstop=None, focus=None, win=0.0, wout=0.0, push=0.0, shift=UP):
    """B.camera plus the kit's whips: win / wout = radians swept in the first / last 0.11 s."""
    def f(t):
        r = fn(t)
        loc, tgt = Vector(r[0]), Vector(r[1])
        a = 0
        if win:
            a += win * (1 - B.out(t, 0, .13, 2))
        if wout:
            k = B.clamp((t - (S.dur - .11)) / .11)
            a += wout * k * k
        v = tgt - loc
        if push:
            loc = loc + v * push * B.out(t, 0, S.dur, 2)
        v = Quaternion((0, 0, 1), a) @ (tgt - loc)
        return (loc, loc + v) + tuple(r[2:])
    c = B.camera(f, S, lens, fstop, focus)
    c.data.shift_y = shift
    return c


def orbit(c, r, a, el):
    """Point at radius r, azimuth a degrees (0 = in front, -Y), elevation el degrees around c."""
    a, el = math.radians(a), math.radians(el)
    return (c[0] + r * sin(a) * cos(el), c[1] - r * cos(a) * cos(el), c[2] + r * sin(el))


# ---------- worlds ----------
def studio(S, target=(0, 0, 0), r=3.4, p=.42, heat=None, back_color=(.05, .28, .36)):
    """Teal sweep, warm key, cool fill, narrow rim, soft bright patch behind the subject."""
    B.world((.012, .045, .07), 1.0, (.03, .13, .19))
    B.three_point(target, r, p)
    t = Vector(target)
    back = B.prim("plane", "Back", B.emission("BackM", back_color, .0), t + Vector((0, 7, .6)), size=30)
    back.rotation_euler = (pi / 2, 0, 0)
    m = back.data.materials[0]
    nt = m.node_tree
    e = next(n for n in nt.nodes if n.type == "EMISSION")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHERSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0, 6.5
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .55, .16
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], e.inputs["Strength"])
    if heat:
        l = B.area("Heat", t + Vector((0, -.5, -2.2)), t, 0, 2.2, (1, .42, .07))
        l.visible_glossy = False      # its mirror image read as a pale patch on the shell
        B.track(l.data, "energy", lambda x: 34 * heat(x), S)


def steel(name="Steel", color=(.17, .18, .20), rough=.30, metal=1.0):
    m = B.mat(name, color, rough, metal=metal)
    nt = m.node_tree
    b = B.bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (.25, 9, 1)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough - .09, rough + .12
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    nt.links.new(n.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    return m


PAN_R = 8.6


def flame_mat(name):
    """Gas flame: see-through blue skin, paler heart."""
    m = B.emission(name, (.03, .16, 1), 3)
    nt = m.node_tree
    e = next(n for n in nt.nodes if n.type == "EMISSION")
    o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    lw, cr = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMix")
    cr.data_type = "RGBA"
    cr.inputs["A"].default_value, cr.inputs["B"].default_value = (.06, .25, 1, 1), (.0, .05, 1, 1)
    tr, mx, mr = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = .85, .15
    L = nt.links.new
    L(lw.outputs["Facing"], cr.inputs["Factor"]); L(cr.outputs["Result"], e.inputs["Color"])
    L(lw.outputs["Facing"], mr.inputs["Value"]); L(mr.outputs["Result"], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs["Surface"])
    return m


def kitchen(S, flame=None, power=1.0, bokeh=False):
    """The pan on a gas ring in a dark teal kitchen. Floor of the pan is z = 0."""
    B.world((.010, .030, .045), 1.0, (.02, .085, .12))
    prof = [(0, 0), (PAN_R - .8, 0), (PAN_R - .25, .12), (PAN_R + .1, .5), (PAN_R + .55, 2.0), (PAN_R + .72, 2.12),
            (PAN_R + .80, 2.0), (PAN_R + .35, .4), (PAN_R - .1, -.18), (PAN_R - .8, -.3), (0, -.3)]
    n = 128
    vs = [(r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), z) for r, z in prof for j in range(n)]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
    pan = B.mesh("Pan", vs, fs, steel("PanSteel", (.075, .078, .088), .42, .55))
    B.bevel(pan, .05, 3, 20)
    h = B.prim("cube", "Handle", B.mat("HandleM", (.55, .05, .02), .35, coat=.5), (PAN_R + 5.2, 1.5, 1.9), size=1)
    h.scale = (8.6, 1.15, .55)
    h.rotation_euler = (0, -.05, .16)
    B.bevel(h, .06, 5)
    B.prim("plane", "Hob", B.mat("HobM", (.012, .014, .018), .6), (0, 0, -1.75), size=120)
    wall = B.prim("plane", "Wall", B.mat("WallM", (.02, .12, .15), .5, noise=(.4, (.03, .17, .19), 1)), (0, 34, 10), size=90)
    wall.rotation_euler = (pi / 2, 0, 0)
    k = power
    B.area("Key", (-9, -9, 13), (0, 0, 0), 3600 * k, 5, (1, .85, .66))
    B.area("Fill", (13, -8, 6), (0, 0, 0), 900 * k, 9, (.6, .78, 1))
    B.area("Rim", (5, 15, 8), (0, 0, 0), 3800 * k, 1.2, (1, .93, .82), size_y=9)
    if bokeh:
        r = random.Random(3)
        for i in range(16):
            c = r.choice([(1, .55, .18), (1, .72, .36), (.2, .75, .85)])
            B.prim("uv_sphere", f"Bk{i}", B.emission(f"BkM{i}", c, r.uniform(2, 6)),
                   (r.uniform(-19, 19), 31, r.uniform(0, 26)), radius=r.uniform(.25, .5), segments=16, ring_count=8)
    if flame:
        outer, core = flame_mat("FlTip"), flame_mat("FlCore")
        for i in range(30):
            a = 2 * pi * i / 30
            for m, w, hh in ((outer, .34, 1.0), (core, .2, .55)):
                f = B.prim("uv_sphere", "Fl", m, ((PAN_R - 1.0) * cos(a), (PAN_R - 1.0) * sin(a), -1.6), radius=1, segments=28, ring_count=20)
                for v in f.data.vertices:
                    if v.co.z > 0:
                        q = 1 - v.co.z ** 1.5
                        v.co.x *= q + .04
                        v.co.y *= q + .04
                B.track(f, "scale", lambda t, i=i, w=w, hh=hh: (w, w, max(.001, flame(t) * hh * (.82 + .14 * sin(t * 31 + i * 2.4) + .08 * sin(t * 47 + i)))), S)
        ring = B.prim("torus", "Burner", steel("BurnerM", (.12, .12, .13), .4), (0, 0, -1.68), major_radius=PAN_R - 1.0, minor_radius=.16, major_segments=128)
        l = B.point("FlL", (0, 0, -1.0), 0, 3, (.25, .5, 1))
        B.track(l.data, "energy", lambda t: 900 * flame(t), S)


def kernel_obj(name, m, loc, rot, s=1.0):
    """A whole kernel sharing one mesh."""
    if "k" not in B.CACHE:
        o = shell("KMesh", m, nv=64, na=96)
        B.CACHE["k"] = o.data
        bpy.data.objects.remove(o)
    ob = B.link(bpy.data.objects.new(name, B.CACHE["k"]))
    ob.location, ob.scale = loc, (s, s, s)
    ob.rotation_mode = "XYZ"
    ob.rotation_euler = rot
    return ob


def rest_z(rot, s=1.0, verts=None, sink=.012):
    """Height that puts the lowest point of a kernel (or of `verts`) exactly on the pan floor."""
    from mathutils import Euler
    if verts is None:
        verts = B.CACHE.setdefault("kv", [surf(i / 40, j / 40 * 2 * pi) for i in range(41) for j in range(40)])
    m = Euler(rot).to_matrix()
    ax = m[2].copy()
    return -min(ax.dot(v) for v in verts) * s - sink * s


def lying(r, x, y, s=1.0):
    """Resting pose on the pan floor: on its flat side, tip roughly level."""
    rot = (pi / 2 - .13, 0, r.uniform(0, 2 * pi))
    return (x, y, rest_z(rot, s)), rot, s


def scatter(S, m, n, seed, rmax=7.4, gap=1.0, avoid=(), jig=.0):
    r, pts, obs = random.Random(seed), [], []
    for _ in range(n * 60):
        if len(pts) >= n:
            break
        a, d = r.uniform(0, 2 * pi), rmax * math.sqrt(r.random())
        x, y = d * cos(a), d * sin(a)
        if all((x - u) ** 2 + (y - v) ** 2 > gap ** 2 for u, v in pts) and all((x - u) ** 2 + (y - v) ** 2 > q * q for u, v, q in avoid):
            pts.append((x, y))
            loc, rot, s = lying(r, x, y, r.uniform(.88, 1.1))
            o = kernel_obj(f"Kn{len(pts)}", m, loc, rot, s)
            if jig:
                ph = r.uniform(0, 9)
                B.track(o, "location", lambda t, loc=loc, ph=ph: (loc[0], loc[1], loc[2] + jig * abs(sin(t * 13 + ph)) * max(0, sin(t * 2.3 + ph))), S)
                B.track(o, "rotation_euler", lambda t, rot=rot, ph=ph: (rot[0] + jig * 1.2 * sin(t * 17 + ph), rot[1], rot[2] + jig * 2 * sin(t * 3 + ph)), S)
            obs.append(o)
    return obs, pts


def freeze(ob, name):
    """Evaluated geometry-nodes result as a plain mesh, for instancing."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.name = name
    bpy.data.objects.remove(ob)
    bm = bmesh.new()                        # keep only the biggest island
    bm.from_mesh(me)
    left, best = set(bm.verts), []
    while left:
        st = [left.pop()]
        isl = list(st)
        while st:
            for e in st.pop().link_edges:
                for v in e.verts:
                    if v in left:
                        left.remove(v)
                        st.append(v)
                        isl.append(v)
        if len(isl) > len(best):
            best = isl
    keep = set(best)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    return me


def flakes(n=4, fm=None):
    fm = fm or foam_mat()
    hm = hull_mat("HullBit")
    res = []
    for i in range(n):
        lay = flake_layout(20 + i * 3, lobes=24)
        me = freeze(foam(f"FlakeSrc{i}", lay, fm, 1.3, None, voxel=.03), f"Flake{i}")
        res.append(me)
    return res


def puff_mat(name, seed, light=1.0):
    """A soft white puff: opaque in the middle, gone at the rim, broken up by noise. About 20x cheaper than a
    volume, and it stays white in front of a lit object (a thin volume there read as grey dirt)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    lw = N("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = .5
    inv = N("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
    L(lw.outputs["Facing"], inv.inputs[1])
    pw = N("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
    L(inv.outputs[0], pw.inputs[0])
    tc, mp, nz, mr = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexNoise"), N("ShaderNodeMapRange")
    mp.inputs["Location"].default_value = (seed * 3.7, 0, 0)
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.7, 4
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .38, .64
    L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], nz.inputs["Vector"]); L(nz.outputs[0], mr.inputs["Value"])
    a1, a2 = N("ShaderNodeMath"), N("ShaderNodeMath")
    a1.operation = a2.operation = "MULTIPLY"
    L(pw.outputs[0], a1.inputs[0]); L(mr.outputs[0], a1.inputs[1])
    L(a1.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = 0
    df, em, ad, tr, mx, o = (N("ShaderNodeBsdfDiffuse"), N("ShaderNodeEmission"), N("ShaderNodeAddShader"),
                             N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial"))
    df.inputs["Color"].default_value = (.5, .5, .5, 1)
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (.92, .96, 1, 1), .42 * light
    L(df.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1])
    L(a2.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(ad.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    return m, a2.inputs[1], mp


def steam_puffs(S, n, seed, birth, life, vel, r0, r1, origin, spread=.15, mat_=None, strength=.5):
    """Soft puffs. birth(i) -> s. Each rises, swells and thins out. `strength` about 0.1 faint .. 1 thick."""
    r = random.Random(seed)
    for i in range(n):
        b0 = birth(i)
        o = Vector(origin(i) if callable(origin) else origin) + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .5))) * spread
        v = Vector(vel(i) if callable(vel) else vel) * r.uniform(.75, 1.25)
        m, dens, mp = puff_mat(f"Puff{seed}_{i}", r.uniform(0, 30))
        for q in range(3):                  # three overlapping shells per puff
            ob = B.prim("ico_sphere", f"PuffO{seed}_{i}_{q}", m, o, subdivisions=4, radius=1)
            ob.visible_shadow = False
            ob.rotation_euler = (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))
            jt = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))) * .45
            sz = r.uniform(.7, 1.1)
            rad = lambda t, b0=b0, sz=sz: (r0 + (r1 - r0) * B.out((t - b0) / life, 0, 1, 2)) * sz
            alive = lambda t, b0=b0: 0 < (t - b0) / life < 1
            B.track(ob, "location", lambda t, o=o, v=v, b0=b0, jt=jt, rad=rad: o + v * B.out((t - b0) / life, 0, 1, 2) * life + jt * rad(t), S)
            B.track(ob, "scale", lambda t, rad=rad, alive=alive: (max(.001, rad(t) * alive(t)),) * 3, S)
        B.track(dens, "default_value", lambda t, b0=b0: min(1, strength * 1.5) * B.smooth((t - b0) / life, 0, .12) * (1 - B.smooth((t - b0) / life, .3, 1)), S)


# ---------- the cutaway ----------
def bulge_key(ob, vf, S, amt):
    """vf(b) -> vertex list of the same mesh at bulge b; keyed to amt(t)."""
    ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name="Bulge")
    k.data.foreach_set("co", [c for v in vf(1.0) for c in v])
    k.slider_max = 3
    B.track(k, "value", amt, S)


def bulged(p, b):
    d = Vector((p.x, p.y, p.z * .7 + .0001)).normalized()
    n = .55 + .9 * max(0, noise.noise(p * 3.1 + Vector((7, 1, 3)))) + .25 * noise.noise(p * 6)
    return p + d * b * .075 * n


class Cut:
    """The opened kernel: back half with hull, starch face, and water glints all through the starch."""

    def __init__(self, S, bulge=None, drops=150, seed=1, heat=None, jitter=None, on=None, name="", steam=0, root=None, starch=None):
        self.S, self.root = S, root or B.empty("CutRoot" + name)
        h = hull_mat("Hull" + name)
        self.hull = h
        a, b, c = shell("CBack" + name, h, 0, pi), section("CRim" + name, h, 0, HULL), section("CFace" + name, starch or starch_mat("Starch" + name), HULL, None)
        self.parts = [a, b, c]
        for o in self.parts:
            o.parent = self.root
            if bulge:
                base = [v.co.copy() for v in o.data.vertices]
                bulge_key(o, lambda q, base=base: [bulged(p, q) for p in base], S, bulge)
        if bulge and "Rim" in bpy.data.objects:
            bpy.data.objects["Rim"].visible_glossy = False
        r = random.Random(seed)
        self.heat = heat or (lambda t: 0)
        # two shared glint materials would flash together: five groups with their own phase
        self.pts = []
        mats = []
        for g in range(5):
            m = B.mat(f"Drop{name}{g}", BLUE, .08, coat=1, emit=BLUE, emit_strength=1.0)
            bs = B.bsdf(m)

            def col(t, g=g):
                k = B.clamp(self.heat(t) * 1.25 - g * .06)
                return tuple(B.lerp(BLUE, HOT, k)) + (1,)
            for inp in ("Base Color", "Emission Color"):
                B.track(bs.inputs[inp], "default_value", col, S)
            B.track(bs.inputs["Emission Strength"], "default_value", lambda t, g=g: .62 + .10 * self.heat(t) + .16 * sin(t * 7 + g * 1.3), S)
            mats.append(m)
        tries = 0
        while len(self.pts) < drops and tries < 9000:
            tries += 1
            x, z = r.uniform(-.4, .4), r.uniform(-.47, .48)
            v = math.acos(max(-1, min(1, -(z / (1 - 2 * HULL)) * 2))) / pi
            if abs(x) > surf(v, 0, HULL).x - .035 or any((x - u) ** 2 + (z - w) ** 2 < .048 ** 2 for u, w in self.pts):
                continue
            self.pts.append((x, z))
        j = jitter or (lambda t: .0)
        order = on or (lambda x, z: -1)
        self.drops = []
        for i, (x, z) in enumerate(self.pts):
            s = r.uniform(.0085, .0165)
            o = B.prim("ico_sphere", f"D{name}{i}", mats[i % 5], (x, -.004, z), subdivisions=2, radius=1)
            o.parent = self.root
            ph, w = r.uniform(0, 6.3), r.uniform(.8, 1.3)
            t0 = order(x, z)
            B.track(o, "scale", lambda t, s=s, t0=t0, ph=ph: (s * max(.001, B.out(t, t0, t0 + .22, 2) * (1 + .5 * max(0, 1 - abs(t - t0 - .2) / .2)) if t0 >= 0 else 1),) * 3, S)
            B.track(o, "location", lambda t, x=x, z=z, ph=ph, w=w: (x * (1 + .05 * (bulge(t) if bulge else 0)) + j(t) * sin(t * 41 * w + ph), -.006, z + j(t) * cos(t * 37 * w + ph * 2)), S)
            self.drops.append(o)


def front_half(S, openk, h, root=None, bulge=None):
    """The front half of the kernel, hinged on the left edge like a locket. openk(t) 0 closed, 1 open."""
    piv = B.empty("Hinge", (-.43, 0, 0))
    st = starch_mat("StarchF")
    for o in (shell("FBack", h, pi, 2 * pi), section("FRim", h, 0, HULL), section("FFace", st, HULL, None)):
        o.parent = piv
        o.location = (.43, 0, 0)
        if bulge:
            base = [v.co.copy() for v in o.data.vertices]
            bulge_key(o, lambda q, base=base: [bulged(p, q) for p in base], S, bulge)
    B.track(piv, "rotation_euler", lambda t: (0, 0, -openk(t) * 2.45), S)
    B.track(piv, "location", lambda t: (-.43 - .05 * openk(t), -.002, 0), S)
    if root:
        piv.parent = root
    return piv


def burst(S, g, seed=4, root=None, hm=None, fm=None, layout=None, count=13):
    lay = layout or flake_layout(seed)
    f = foam("Foam", lay, fm or foam_mat(), g, S)
    ps = shards(hm or hull_mat(), count=count)
    ride(ps, lay, g, S)
    if root:
        f.parent = root
        for o, *_ in ps:
            o.parent = root
    return lay, f, ps


def seam_light(S, fn, color=(1, .42, .10)):
    """Light leaking from inside before and during the tear."""
    l = B.point("Seam", (0, 0, 0), 0, .08, color)
    B.track(l.data, "energy", fn, S)
    return l


# ---------- shots ----------
C = "cycles"


def shake(t, a, f=23):
    return Vector((sin(t * f) * a, cos(t * f * 1.17) * a * .6, abs(sin(t * f * .9)) * a * .5))


@B.shot("s01", C, 56)
def s01(S):
    """One dry-looking kernel trembling on the hot pan."""
    kitchen(S, power=.75)
    hm = hull_mat()
    scatter(S, hm, 34, 5, gap=1.15, avoid=[(0, 0, 1.5), (.9, -3, 2.2)], jig=.05)
    k = kernel_obj("Hero", hm, (0, 0, .42), (0, 0, 0))
    B.track(k, "rotation_euler", lambda t: (1.18 + .05 * sin(t * 6), .10 * sin(t * 4.2), 2.25 + .10 * sin(t * 3.1) + .02 * sin(t * 41)), S)
    B.track(k, "location", lambda t: Vector((0, 0, rest_z((1.18, 0, 2.25)))) + shake(t, .004 + .006 * t), S)
    cam(S, lambda t: (orbit((0, 0, .42), 4.4 - .5 * t, 16 - 8 * t, 20), (0, 0, .42)), 62, 2.2, push=.10)


@B.shot("s02", C, 56)
def s02(S):
    """The shell unzips and the foam lunges out."""
    kitchen(S, power=.75)
    hm = hull_mat()
    scatter(S, hm, 34, 5, gap=1.15, avoid=[(0, 0, 2.0), (.9, -3, 2.4)], jig=.05)
    root = B.empty("R")
    t0 = S.cue("blow") - .12
    z0 = rest_z((1.18, 0, 2.25))
    B.track(root, "rotation_euler", lambda t: (1.18 - .7 * B.out(t, t0, S.dur + .4, 2), .03 * sin(t * 43) * (t < t0), 2.25), S)
    B.track(root, "location", lambda t: Vector((0, 0, z0 + .85 * B.out(t, t0, t0 + 1.2, 2))) + shake(t, .018 * B.smooth(t, 0, t0) * (t < t0 + .05)), S)
    g = lambda t: .10 * B.smooth(t, t0 - .5, t0) + .95 * B.out(t, t0, S.dur + .7, 2.2)
    _, fo, ps = burst(S, g, 4, root, hm)
    crack = S.cue("is")                     # hairline cracks first, then the split
    k = kernel_obj("Whole", hm, (0, 0, 0), (0, 0, 0))
    k.parent = root
    B.visible(k, lambda t: t < crack, S)
    for o in [fo] + [q[0] for q in ps]:
        B.visible(o, lambda t: t >= crack, S)
    l = seam_light(S, lambda t: 14 * B.smooth(t, crack, t0) * (1 - B.smooth(t, t0, t0 + .7)))
    l.parent = root
    cam(S, lambda t: (orbit((0, 0, .6), 4.3 - .5 * B.smooth(t, 0, t0) + .9 * B.out(t, t0, S.dur, 2), -14 + 5 * t, 11), (0, 0, .45 + .7 * B.out(t, t0, S.dur))), 55, 2.8, win=.07)


@B.shot("s03", C, 48)
def s03(S):
    """The finished flake tumbles through the air in slow motion; more pop behind."""
    kitchen(S, power=.8)
    hm, fm = hull_mat(), foam_mat()
    scatter(S, hm, 40, 8, gap=1.1, jig=.06)
    root = B.empty("R")
    root.rotation_mode = "XYZ"
    burst(S, lambda t: 1.15, 4, root, hm, fm)
    B.track(root, "location", lambda t: (-.2 + .12 * t, 0, 2.3 + .75 * t - .24 * t * t), S)
    B.track(root, "rotation_euler", lambda t: (.4 + .55 * t, .2 + .3 * t, .6 * t), S)
    # two more pop behind on the beats
    mes = flakes(2, fm)
    for i, (x, y, tp) in enumerate(((-2.4, 3.2, S.cue("water")), (2.3, 4.4, S.cue("popcorn")))):
        k = kernel_obj(f"Bk{i}", hm, (x, y, .32), (1.4, 0, i * 2))
        B.visible(k, lambda t, tp=tp: t < tp, S)
        o = B.link(bpy.data.objects.new(f"Pop{i}", mes[i]))
        B.visible(o, lambda t, tp=tp: t >= tp, S)
        B.track(o, "scale", lambda t, tp=tp: (.35 + .6 * B.out(t, tp, tp + .3),) * 3, S)
        B.track(o, "location", lambda t, tp=tp, x=x, y=y: (x, y, .5 + max(0, 4.0 * (t - tp) - 2.4 * (t - tp) ** 2)), S)
        B.track(o, "rotation_euler", lambda t, tp=tp: (2.6 * (t - tp), 1.4 * (t - tp), 0), S)
    steam_puffs(S, 5, 31, lambda i: -.6 + .6 * i, 2.2, (0, 0, .7), .35, 1.0, (0, .2, 2.6), .35, strength=.10)
    cam(S, lambda t: (orbit((0, 0, 2.5), 6.1 - .25 * t, -10 + 7 * t, 2), (0, 0, 2.45 + .25 * B.smooth(t, 0, 2))), 50, 2.8, win=-.07, wout=.10)


@B.shot("s04", C, 56)
def s04(S):
    """The kernel opens in place like a locket."""
    studio(S)
    k = lambda t: B.smooth(t, .25, 1.25)
    c = Cut(S, drops=0)
    front_half(S, k, c.hull)
    cam(S, lambda t: (orbit((-.12 * k(t), 0, 0), 3.0 + .25 * k(t), 24 - 22 * k(t), 8), (-.20 * k(t), 0, 0)), 58, win=.07)


def mallet(name="Mallet"):
    root = B.empty(name)
    head = B.prim("cylinder", name + "H", steel(name + "S", (.62, .64, .68), .2), (0, 0, 0), vertices=48, radius=.085, depth=.26)
    head.rotation_euler = (0, pi / 2, 0)
    B.bevel(head, .015, 4)
    hd = B.prim("cylinder", name + "W", B.mat(name + "Wd", (.62, .07, .03), .35, coat=.6), (.02, 0, .48), vertices=32, radius=.028, depth=.95)
    for o in (head, hd):
        o.parent = root
    return root


@B.shot("s05", C, 56)
def s05(S):
    """A little hammer bounces off the rim: knock on 'hard', knock on 'tight'."""
    studio(S, (.2, 0, .05), 3.4, .42)
    hits = [S.cue("hard"), S.cue("tight")]
    root = B.empty("KR")
    Cut(S, drops=0, root=root)
    kick = lambda t: sum(math.exp(-9 * (t - h)) * sin((t - h) * 38) for h in hits if t >= h)
    B.track(root, "location", lambda t: (-.018 * kick(t), 0, 0), S)
    B.track(root, "rotation_euler", lambda t: (0, -.03 * kick(t), 0), S)
    m = mallet()
    m.scale = (1.9,) * 3
    px = surf(.5 + .02, 0).x

    def swing(t):
        a = .75
        for h in hits:
            if t < h:
                a = min(a, .75 * B.clamp((h - t) / .16) ** 2)
            else:
                a = min(a, .75 * B.out(t, h, h + .28, 2)) if t - h < .28 else a
        return a
    r = random.Random(4)                    # chips of light thrown off at each hit
    cm = B.emission("Chip", (1, .62, .2), 3)
    for h in hits:
        for i in range(9):
            q = B.prim("ico_sphere", "Chip", cm, (0, 0, 0), subdivisions=2, radius=.011)
            v = Vector((r.uniform(.3, 1.2), r.uniform(-.8, 0), r.uniform(-1, 1)))
            B.track(q, "location", lambda t, v=v, h=h: Vector((px + .01, -.05, .12)) + v * .6 * B.out(t, h, h + .4, 2), S)
            B.track(q, "scale", lambda t, h=h: (max(.001, (t >= h) * (1 - (t - h) / .4)),) * 3, S)
    m.rotation_mode = "XYZ"
    B.track(m, "location", lambda t: (px + .262 + .34 * swing(t), -.02, .12 + .20 * swing(t)), S)
    B.track(m, "rotation_euler", lambda t: (0, .95 * swing(t) + .12, 0), S)
    cam(S, lambda t: (orbit((.20, 0, .12), 4.15 - .2 * t, 14 - 5 * t, 8), (.20, 0, .12)), 58, 5.6, win=-.07, wout=.10)


@B.shot("s06", C, 56)
def s06(S):
    """The starchy middle, light going into it."""
    studio(S)
    c = Cut(S, drops=0)
    gm = B.mat("GrainM", (.98, .86, .60), .5, sss=.5, sss_scale=.03, fast_sss=True)
    r, pts, t0 = random.Random(2), [], S.cue("starch") - .45
    for _ in range(20000):                      # the starch shows its grains in a wave
        x, z = r.uniform(-.42, .42), r.uniform(-.47, .49)
        v = math.acos(max(-1, min(1, -(z / (1 - 2 * HULL)) * 2))) / pi
        if abs(x) < surf(v, 0, HULL).x - .03 and all((x - u) ** 2 + (z - w) ** 2 > .045 ** 2 for u, w in pts):
            pts.append((x, z))
    for i, (x, z) in enumerate(pts):
        o = B.prim("ico_sphere", f"G{i}", gm, (x, .004, z), subdivisions=3, radius=.029 * r.uniform(.85, 1.1))
        a = t0 + .55 * (.5 - z) + .06 * r.random()
        B.track(o, "scale", lambda t, a=a: (max(.001, B.out(t, a, a + .22, 2) * (1 + .35 * max(0, 1 - abs(t - a - .2) / .18))),) * 3, S)
    l = B.area("Sweep", (-1.5, -1.0, .6), (0, 0, 0), 22, .18, (1, .9, .7), 1.4)
    B.track(l, "location", lambda t: (-1.5 + 1.9 * B.smooth(t, 0, S.dur), -1.0, .5), S)
    cam(S, lambda t: (orbit((0, 0, 0), 2.7 - .75 * B.out(t, 0, S.dur, 2), 10 - 8 * t, 6), (0, 0, .02)), 58, win=.07)


@B.shot("s07", C, 56)
def s07(S):
    """Water glints light up all through the starch."""
    studio(S, p=.36)
    a = S.cue("water") - .1
    c = Cut(S, drops=170, on=lambda x, z: a + .75 * (math.hypot(x, z - .05) / .5) + .1 * abs(sin(x * 40 + z * 31)), jitter=lambda t: .0012)
    cam(S, lambda t: (orbit((0, 0, 0), 2.0 + .12 * t, 2 + 3 * t, 5), (0, 0, .02)), 58, wout=-.10)


@B.shot("s08", C, 48)
def s08(S):
    """The gas ring catches under the pan."""
    f0 = S.cue("heat") - .25
    fl = lambda t: B.out(t, f0, f0 + .35, 2) * (1 + .5 * max(0, 1 - abs(t - f0 - .25) / .2))
    kitchen(S, flame=fl, power=.8)
    scatter(S, hull_mat(), 62, 11, gap=1.02, jig=.03)
    cam(S, lambda t: (orbit((0, 0, .2), 30 - 2.5 * t, -24 + 8 * t, 15), (0, 0, .1)), 50, 4, win=-.07)


def glow_under(S, heat):
    """Orange heat climbing behind and below the cutaway."""
    l = B.area("HeatB", (0, .9, -1.4), (0, 0, 0), 0, 1.6, (1, .40, .06))
    l.visible_glossy = False
    B.track(l.data, "energy", lambda t: 38 * heat(t), S)


@B.shot("s09", C, 56)
def s09(S):
    """Blue water turns orange: hotter than boiling."""
    h = lambda t: B.smooth(t, .15, S.dur - .25)
    studio(S, p=.34, heat=h)
    glow_under(S, h)
    Cut(S, drops=170, heat=h, jitter=lambda t: .0015 + .006 * h(t))
    cam(S, lambda t: (orbit((0, 0, 0), 2.15 - .15 * t, -8 + 5 * t, 4), (0, 0, .01)), 58)


@B.shot("s10", C, 56)
def s10(S):
    """Close at the wall: hot drops fling themselves at the hull and bounce back."""
    studio(S, (.35, 0, .1), 2.3, .34, heat=lambda t: .7)
    glow_under(S, lambda t: 1)
    c = Cut(S, drops=170, heat=lambda t: 1, jitter=lambda t: .0065)
    r = random.Random(5)
    m = B.mat("Runner", HOT, .08, coat=1, emit=HOT, emit_strength=1.6)
    for i in range(9):
        z = -.16 + .06 * i
        wall = surf(math.acos(-2 * z) / pi, 0, HULL).x - .022
        ph, per = r.uniform(0, .5), r.uniform(.42, .6)
        o = B.prim("ico_sphere", f"Run{i}", m, (0, 0, 0), subdivisions=2, radius=.019)

        def pos(t, z=z, wall=wall, ph=ph, per=per):
            u = ((t + ph) / per) % 1
            return (wall - .20 * 4 * u * (1 - u), -.03, z + .02 * sin(t * 9 + ph * 9))
        B.track(o, "location", pos, S)

        def sq(t, ph=ph, per=per):
            u = ((t + ph) / per) % 1
            k = max(0, 1 - min(u, 1 - u) / .09)
            return (1 - .5 * k, 1 + .35 * k, 1 + .35 * k)
        B.track(o, "scale", sq, S)
    cam(S, lambda t: (orbit((.30, 0, .08), 1.25 - .05 * t, 6 - 6 * t, 4), (.27, 0, .07)), 58, 8, wout=.10)


def boulders(S, m, n=70, seed=3, melt=None, r=(.30, .46), box=(2.3, 1.1, 3.0)):
    """Packed starch grains as one volume-meshed body: separate at melt 0, slumped into one wobbling mass at 1."""
    rr = random.Random(seed)
    pts = []
    for _ in range(20000):
        if len(pts) >= n:
            break
        p = Vector((rr.uniform(-box[0], box[0]), rr.uniform(0, box[1] * 2), rr.uniform(-box[2], box[2])))
        q = rr.uniform(*r)
        if all((p - a).length > (q + b) * .93 for a, b in pts):
            pts.append((p, q))
    obs = []
    for i, (p, q) in enumerate(pts):
        o = B.prim("ico_sphere", f"Gr{i}", m, p, subdivisions=4, radius=q)
        for v in o.data.vertices:
            d = v.co.normalized()
            v.co += d * q * (.16 * noise.noise(d * 1.6 + Vector((i, 0, 0))) + .05 * noise.noise(d * 4 + Vector((0, i, 0))))
        o.rotation_euler = (rr.uniform(0, 6), rr.uniform(0, 6), 0)
        obs.append((o, p, q))
    return obs


@B.shot("s11", C, 56)
def s11(S):
    """Between the packed starch grains one hot drop flashes into steam and shoves its neighbours."""
    studio(S, (0, 0, 0), 5, .34, heat=lambda t: .6, back_color=(.30, .13, .035))
    sm = starch_mat("Grain")
    t0 = S.cue("turns") + .1
    e = lambda t: B.out(t, t0, t0 + .75, 2.4)
    for i, (o, p, q) in enumerate(boulders(S, sm)):
        c = Vector((0, .2, 0))
        d = p - c
        away = d.normalized() * max(0, 1.05 - d.length * .42) * .62
        B.track(o, "location", lambda t, p=p, away=away, i=i: p + away * e(t) + Vector((sin(t * 19 + i), 0, cos(t * 17 + i))) * .006, S)
    r = random.Random(9)
    m = B.mat("DropHot", HOT, .05, coat=1, emit=HOT, emit_strength=1.1)
    for i in range(44):
        p = Vector((r.uniform(-1.9, 1.9), r.uniform(-.35, .1), r.uniform(-2.6, 2.6)))
        if p.length < .7:
            continue
        o = B.prim("ico_sphere", f"Hd{i}", m, p, subdivisions=3, radius=r.uniform(.045, .085))
        B.track(o, "location", lambda t, p=p, i=i: p + p.normalized() * .28 * e(t) + Vector((sin(t * 33 + i), 0, cos(t * 29 + i * 2))) * .02, S)
    hero = B.prim("ico_sphere", "HeroDrop", B.mat("HeroDropM", HOT, .05, coat=1, emit=HOT, emit_strength=1.8), (0, -.25, 0), subdivisions=4, radius=.16)
    B.track(hero, "scale", lambda t: (max(.001, (1 + .14 * sin(t * 30)) * (1 - B.smooth(t, t0, t0 + .22))),) * 3, S)
    steam_puffs(S, 9, 41, lambda i: t0 + .02 * i, 2.4, lambda i: (.55 * cos(i * 2.3), -.12, .55 * sin(i * 2.3)), .16, .62, (0, -.2, 0), .05, strength=.9)
    l = B.point("Flash", (0, -.5, 0), 0, .2, (1, .8, .6))
    B.track(l.data, "energy", lambda t: 4 + 60 * max(0, 1 - abs(t - t0 - .08) / .22), S)
    cam(S, lambda t: (orbit((0, 0, 0), 5.4 - .6 * B.out(t, 0, t0) + .5 * e(t), -8 + 6 * t, 4), (0, 0, 0)), 52, 5.6, win=-.07)


def push_pulse(t, beats, a=.5, width=.5):
    return sum(a * B.out(t, b, b + .12, 2) * (1 - B.smooth(t, b + .12, b + width)) for b in beats)


def wall_steam(S, n, seed, when=lambda i: 0, strength=.8):
    r = random.Random(seed)
    for i in range(n):
        z = r.uniform(-.2, .42)
        side = r.choice((-1, 1))
        x = surf(math.acos(-2 * max(-.49, min(.49, z))) / pi, 0, HULL).x - .05
        steam_puffs(S, 1, seed * 100 + i, lambda _, i=i: when(i), .75, (side * .06, -.02, .02), .03, .085, (side * (x - .13), -.05, z), .0, strength=strength)


@B.shot("s12", C, 56)
def s12(S):
    """Steam slams into the wall from inside; the hull swells with each push."""
    beats = [S.cue("pushes"), S.cue("on") + .1, S.cue("shell")]
    b = lambda t: .25 * B.smooth(t, 0, .6) + .5 * B.smooth(t, beats[0], beats[-1] + .3) + push_pulse(t, beats, .75)
    studio(S, p=.34, heat=lambda t: .8)
    glow_under(S, lambda t: 1)
    Cut(S, bulge=b, drops=170, heat=lambda t: 1, jitter=lambda t: .007)
    wall_steam(S, 14, 7, lambda i: beats[i % 3] - .25 + .04 * (i % 4))
    cam(S, lambda t: (orbit((0, 0, 0), 2.25 - .12 * t, 12 - 6 * t, 5), (0, 0, .02)), 58)


@B.shot("s13", C, 48)
def s13(S):
    """The pot with the locked lid: it rattles, the clamps hold."""
    studio(S, (0, 0, .2), 7, .40, heat=lambda t: .7)
    root = B.empty("Pot", (0, 0, -.9))
    body = B.prim("cylinder", "Body", steel("PotS", (.55, .57, .60), .22), (0, 0, .75), vertices=96, radius=1.25, depth=1.7)
    B.bevel(body, .16, 8)
    lid = B.empty("Lid")
    red = B.mat("Red", (.60, .035, .02), .28, coat=.8)
    prof = [(0, .52), (.35, .50), (.8, .38), (1.12, .18), (1.30, .05), (1.36, -.02), (1.36, -.14), (1.28, -.16), (0, -.16)]
    n = 96
    dome = B.mesh("Dome", [(r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), z) for r, z in prof for j in range(n)],
                  [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)], red)
    knob = B.prim("uv_sphere", "Knob", B.mat("Blk", (.02, .02, .022), .35, coat=.5), (0, 0, .64), radius=.19, segments=48, ring_count=24)
    for o in (dome, knob):
        o.parent = lid
    dark = B.mat("Clamp", (.95, .50, .04), .3, metal=.0, coat=.7)
    clamps = []
    for i in range(4):
        a = pi / 4 + i * pi / 2 + pi / 4
        c = B.empty(f"Cl{i}")
        for (x, z, sx, sz) in ((1.40, 1.48, .13, .62), (1.22, 1.80, .42, .12), (1.30, 1.18, .34, .12)):
            o = B.prim("cube", "ClB", dark, (x, 0, z), size=1)
            o.scale = (sx, .30, sz)
            B.bevel(o, .035, 4)
            o.parent = c
        c.rotation_euler = (0, 0, a)
        clamps.append(c)
    for o in [body, lid] + clamps:
        o.parent = root
    for s in (-1, 1):
        h = B.prim("torus", "Hnd", B.mat(f"Hm{s}", (.02, .02, .022), .35, coat=.5), (s * 1.42, 0, .85), major_radius=.26, minor_radius=.07, major_segments=48)
        h.parent = root
        h.rotation_euler = (pi / 2, 0, 0)
    holds = S.cue("holds")
    am = lambda t: .35 + .65 * B.smooth(t, 0, holds) + .5 * push_pulse(t, [holds, S.cue("locked"), S.cue("lid")], 1)
    B.track(lid, "location", lambda t: (0, 0, 1.66 + .030 * am(t) * abs(sin(t * 34)) + .02 * am(t)), S)
    B.track(lid, "rotation_euler", lambda t: (.022 * am(t) * sin(t * 37), .022 * am(t) * cos(t * 31), 0), S)
    B.track(root, "location", lambda t: Vector((0, 0, -.95)) + shake(t, .008 * am(t), 35), S)
    for i, c in enumerate(clamps):
        B.track(c, "scale", lambda t, i=i: (1, 1, 1 + .006 * am(t) * sin(t * 34 + i)), S)
    steam_puffs(S, 14, 51, lambda i: -.3 + .22 * i, .9, lambda i: (1.5 * cos(i * 1.9), 1.5 * sin(i * 1.9) - .2, .35), .07, .34,
                lambda i: (1.3 * cos(i * 1.9), 1.3 * sin(i * 1.9), .62), .03, strength=.5)
    B.prim("torus", "PotRing", steel("PotRingM", (.12, .12, .13), .4), (0, 0, -1.62), major_radius=1.0, minor_radius=.05, major_segments=96)
    pf = flame_mat("PotFl")
    for i in range(15):
        a = i / 15 * 2 * pi
        f = B.prim("uv_sphere", "Fl", pf, (cos(a), sin(a), -1.58), radius=1, segments=28, ring_count=20)
        for v in f.data.vertices:
            if v.co.z > 0:
                q = 1 - v.co.z ** 1.5
                v.co.x *= q + .04
                v.co.y *= q + .04
            else:
                v.co.z *= .15                  # flat foot on the burner, not an icicle below it
        B.track(f, "scale", lambda t, i=i: (.095, .095, .42 + .05 * sin(t * 31 + i * 2.4) + .03 * sin(t * 47 + i)), S)
    cam(S, lambda t: (orbit((0, 0, .1), 9.0 - .5 * t, -16 + 9 * t, 14), (0, 0, .12)), 55, win=.07, wout=-.10)


def jelly_mat():
    m = B.mat("Jelly", (.98, .74, .38), .12, coat=1, sss=.7, sss_radius=(1, .6, .3), sss_scale=.14, fast_sss=True)
    return m


@B.shot("s14", C, 56)
def s14(S):
    """Hard grains swell, lose their edges and slump into one wobbling jelly."""
    studio(S, (0, 0, 0), 5, .40, heat=lambda t: .5, back_color=(.30, .13, .035))
    t0, t1 = S.cue("goes") - .45, S.cue("soft") + .35
    k = lambda t: B.smooth(t, t0, t1)
    rr = random.Random(8)
    pts = []
    for _ in range(30000):
        p = Vector((rr.uniform(-1.25, 1.25), rr.uniform(-.5, .9), rr.uniform(-1.2, 1.35)))
        q = rr.uniform(.24, .38)
        if all((p - a).length > (q + b) * 1.02 for a, b in pts) and p.length < 1.5:
            pts.append((p, q))
    me = bpy.data.meshes.new("JP")
    me.from_pydata([tuple(p) for p, _ in pts], [], [])
    at = me.attributes.new("rad", "FLOAT", "POINT")
    at.data.foreach_set("value", [q for _, q in pts])
    ob = B.link(bpy.data.objects.new("JellyBody", me))
    ob.shape_key_add(name="Basis")
    sk = ob.shape_key_add(name="Slump")
    for i, (p, q) in enumerate(pts):
        sk.data[i].co = (p.x * .86, p.y * .86, (p.z + 1.2) * .70 - 1.05)
    B.track(sk, "value", k, S)
    ng = bpy.data.node_groups.new("JGN", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    sg = ng.interface.new_socket("Grow", in_out="INPUT", socket_type="NodeSocketFloat")
    sb = ng.interface.new_socket("Blur", in_out="INPUT", socket_type="NodeSocketInt")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes.new, ng.links.new
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    ra = N("GeometryNodeInputNamedAttribute")
    ra.inputs["Name"].default_value = "rad"
    ml = N("ShaderNodeMath")
    ml.operation = "MULTIPLY"
    L(ra.outputs["Attribute"], ml.inputs[0])
    L(gi.outputs["Grow"], ml.inputs[1])
    m2p = N("GeometryNodeMeshToPoints")
    L(gi.outputs["Geometry"], m2p.inputs["Mesh"])
    p2v = N("GeometryNodePointsToVolume")
    p2v.inputs["Resolution Mode"].default_value = "Size"
    p2v.inputs["Voxel Size"].default_value = .03
    L(m2p.outputs[0], p2v.inputs["Points"])
    L(ml.outputs[0], p2v.inputs["Radius"])
    v2m = N("GeometryNodeVolumeToMesh")
    L(p2v.outputs[0], v2m.inputs["Volume"])
    pos = N("GeometryNodeInputPosition")
    bl = N("GeometryNodeBlurAttribute")
    bl.data_type = "FLOAT_VECTOR"
    L(pos.outputs[0], next(i for i in bl.inputs if i.enabled and i.name == "Value"))
    L(gi.outputs["Blur"], bl.inputs["Iterations"])
    sp = N("GeometryNodeSetPosition")
    L(v2m.outputs[0], sp.inputs["Geometry"])
    L(next(o for o in bl.outputs if o.enabled), sp.inputs["Position"])
    ss = N("GeometryNodeSetShadeSmooth")
    L(sp.outputs[0], ss.inputs[0])
    sm = N("GeometryNodeSetMaterial")
    jm = jelly_mat()
    bs = B.bsdf(jm)
    B.track(bs.inputs["Roughness"], "default_value", lambda t: .55 - .46 * k(t), S)
    B.track(bs.inputs["Coat Weight"], "default_value", lambda t: k(t), S)
    sm.inputs["Material"].default_value = jm
    L(ss.outputs[0], sm.inputs["Geometry"])
    L(sm.outputs[0], go.inputs[0])
    md = ob.modifiers.new("J", "NODES")
    md.node_group = ng
    a, b = getattr(md.properties.inputs, sg.identifier), getattr(md.properties.inputs, sb.identifier)
    B.track(a, "value", lambda t: 1 + .34 * k(t), S)
    for f in range(-1, S.n + 2):
        b.value = int(22 * k(f / 30))
        b.keyframe_insert("value", frame=f)
    w = lambda t: k(t) * (math.exp(-1.1 * max(0, t - S.cue("like"))) * .10 * sin((t - S.cue("like")) * 15) if t > S.cue("like") else 0)
    B.track(ob, "scale", lambda t: (1 - .6 * w(t), 1 - .6 * w(t), 1 + w(t)), S)
    # a finger-poke from the little hammer makes it wobble
    ml_ = mallet("Poke")
    ml_.scale = (2.4,) * 3
    hit = S.cue("like")
    B.track(ml_, "location", lambda t: (.15, -.3, 1.02 + 1.9 * (1 - B.out(t, hit - .45, hit, 2)) + .9 * B.smooth(t, hit + .08, hit + .6)), S)
    cam(S, lambda t: (orbit((0, 0, -.1), 5.8 - .3 * t, 14 - 7 * t, 10), (0, 0, -.05)), 50, win=.07)


@B.shot("s15", C, 56)
def s15(S):
    """Two steps up: more glow, more bulge."""
    b1, b2 = S.cue("heat"), S.cue("push")
    b = lambda t: .6 + .5 * B.out(t, b1, b1 + .3) + .7 * B.out(t, b2, b2 + .3) + .08 * sin(t * 25)
    studio(S, p=.32, heat=lambda t: .7 + .8 * B.out(t, b1, b1 + .25))
    glow_under(S, lambda t: .8 + 1.6 * B.out(t, b1, b1 + .25))
    Cut(S, bulge=b, drops=170, heat=lambda t: 1, jitter=lambda t: .007 + .005 * B.smooth(t, b1, b2))
    wall_steam(S, 16, 9, lambda i: (b1, b2)[i % 2] - .2 + .05 * (i % 5))
    cam(S, lambda t: (orbit((0, 0, 0), 2.55 - .2 * B.out(t, b1, b1 + .3) - .22 * B.out(t, b2, b2 + .3), -14 + 5 * t, 6), (0, 0, .02)), 58, win=-.07)


@B.shot("s16", C, 56)
def s16(S):
    """Very close on the whole shell: it swells and shivers, light behind the thin skin."""
    studio(S, (0, 0, .1), 2.6, .30, heat=lambda t: 1.2)
    hm = hull_mat()
    bs = B.bsdf(hm)
    bs.inputs["Emission Color"].default_value = (1, .30, .01, 1)
    B.track(bs.inputs["Emission Strength"], "default_value", lambda t: .02 + .10 * B.smooth(t, .2, S.dur) * (1 + .25 * sin(t * 22)), S)
    o = shell("Whole", hm)
    base = [v.co.copy() for v in o.data.vertices]
    bulge_key(o, lambda q: [bulged(p, q) for p in base], S, lambda t: .5 + .7 * B.smooth(t, 0, S.dur) + .10 * sin(t * 27))
    B.track(o, "location", lambda t: shake(t, .006 + .006 * t, 47), S)
    cam(S, lambda t: (orbit((.02, 0, .10), 2.75 - .3 * t, 18 - 9 * t, 12), (.0, 0, .12)), 58, 5.6)


@B.shot("s17", C, 56)
def s17(S):
    """The dial climbs while the kernel beside it strains."""
    studio(S, (0, 0, .1), 4, .38, heat=lambda t: 1)
    end = S.cue("degrees")
    k = lambda t: B.smooth(t, .1, end + .25)
    g = B.empty("Gauge", (.02, .35, .72))
    brass = B.mat("Brass", (.80, .46, .12), .22, metal=1)
    bz = B.prim("torus", "Bezel", brass, major_radius=.60, minor_radius=.06, major_segments=96, minor_segments=24)
    face = B.prim("cylinder", "Face", B.mat("DialM", (.85, .83, .76), .45), vertices=96, radius=.60, depth=.05)
    for o in (bz, face):
        o.parent = g
        o.rotation_euler = (pi / 2, 0, 0)
    A0, A1 = math.radians(215), math.radians(-35)
    for i in range(41):
        u = i / 40
        a = A0 + (A1 - A0) * u
        big = i % 5 == 0
        c = B.lerp((.04, .30, .75), (.95, .13, .02), B.smooth(u, .25, .85))
        o = B.prim("cube", "Tick", B.mat(f"Tk{i}", c, .4), (cos(a) * .47, -.035, sin(a) * .47), size=1)
        o.scale = (.11 if big else .07, .015, .022 if big else .014)
        o.rotation_euler = (0, -a, 0)
        o.parent = g
    nd = B.empty("NP", (0, -.06, 0))
    nd.parent = g
    ne = B.prim("cube", "Needle", B.mat("Ndl", (.75, .03, .02), .3, coat=.5), (.17, 0, 0), size=1)
    ne.scale = (.46, .018, .030)
    ne.parent = nd
    hb = B.prim("uv_sphere", "Hub", brass, (0, 0, 0), radius=.055, segments=32, ring_count=16)
    hb.parent = nd
    B.track(nd, "rotation_euler", lambda t: (0, -(A0 + (A1 - A0) * (.18 + .70 * k(t) + .008 * sin(t * 43))), 0), S)
    hm = hull_mat()
    bs = B.bsdf(hm)
    bs.inputs["Emission Color"].default_value = (1, .30, .01, 1)
    B.track(bs.inputs["Emission Strength"], "default_value", lambda t: .02 + .10 * k(t), S)
    o = shell("Whole", hm)
    base = [v.co.copy() for v in o.data.vertices]
    bulge_key(o, lambda q: [bulged(p, q) for p in base], S, lambda t: .4 + .75 * k(t) + .08 * sin(t * 27))
    B.track(o, "location", lambda t: Vector((0, -.25, -.62)) + shake(t, .005 + .010 * k(t), 47), S)
    cam(S, lambda t: (orbit((0, 0, .08), 5.3 - .22 * t, -7 + 4 * t, 3), (0, 0, .06)), 58, win=.07)


@B.shot("s18", C, 56)
def s18(S):
    """It rips, in extreme slow motion, steam jetting from the tear."""
    studio(S, (0, 0, .1), 3.6, .42)
    t0 = S.cue("rips") - .04
    g = lambda t: .09 * B.smooth(t, 0, t0) + .80 * B.out(t, t0, S.dur + .9, 2.0)
    r = B.empty("R")
    r.rotation_euler = (.25, .1, 0)
    B.track(r, "location", lambda t: shake(t, .012 * (t < t0)), S)
    burst(S, g, 7, r)
    seam_light(S, lambda t: 1.5 + 22 * max(0, 1 - abs(t - t0 - .1) / .35)).parent = r
    steam_puffs(S, 10, 61, lambda i: t0 + .05 * i, 1.3, lambda i: (1.3 * sin(i * 2.1), -.5, .55 + .5 * cos(i * 1.7)), .10, .65, (0, -.1, .35), .08, strength=.40)
    cam(S, lambda t: (orbit((0, 0, .08), 3.2 + 1.25 * B.out(t, t0, S.dur, 2), 12 - 7 * t, 7), (.16 * B.smooth(t, t0, S.dur), 0, .08)), 55)


@B.shot("s19", C, 56)
def s19(S):
    """Inside the starch: bubbles swell until they press flat against each other. That is foam."""
    studio(S, (0, 0, 0), 5, .42, back_color=(.30, .13, .035))
    r = random.Random(12)
    pts = []
    for _ in range(40000):
        p = Vector((r.uniform(-1.9, 1.9), r.uniform(-.2, 1.7), r.uniform(-2.9, 2.9)))
        if all((p - q).length > .62 for q in pts):
            pts.append(p)
    m = B.mat("Film", (.98, .78, .42), .2, coat=.8, sss=.7, sss_radius=(1, .65, .35), sss_scale=.12, fast_sss=True)
    for i, p in enumerate(pts):
        near = [(q - p) for q in pts if q is not p and (q - p).length < 1.45]
        o = B.prim("ico_sphere", f"Bb{i}", m, p, subdivisions=5, radius=1)
        dirs = [v.co.normalized() for v in o.data.vertices]
        # final shape: a soft Voronoi cell (the bubble pressed by its neighbours)
        fin = []
        for d in dirs:
            rad = .62
            for q in near:
                c = d.dot(q)
                if c > 1e-3:
                    rad = min(rad, q.length_squared / 2 / c * .985)
            fin.append(rad)
        o.data.vertices.foreach_set("co", [c for d in dirs for c in d * .07])
        o.shape_key_add(name="Basis")
        mid = o.shape_key_add(name="Round")
        mid.data.foreach_set("co", [c for d, f in zip(dirs, fin) for c in d * min(f, .30)])
        cel = o.shape_key_add(name="Cell")
        cel.data.foreach_set("co", [c for d, f in zip(dirs, fin) for c in d * f])
        dl = .30 * p.length / 2.5 + r.uniform(0, .14)
        e1, e2 = (lambda t, dl=dl: B.smooth(t, dl, dl + .38)), (lambda t, dl=dl: B.smooth(t, dl + .32, dl + .85))
        B.track(mid, "value", lambda t, e1=e1, e2=e2: e1(t) * (1 - e2(t)), S)
        B.track(cel, "value", e2, S)
        B.track(o, "location", lambda t, p=p, e2=e2, i=i: p * (.94 + .06 * e2(t)) + Vector((sin(t * 8 + i), 0, cos(t * 7 + i))) * .012, S)
    cam(S, lambda t: (orbit((0, 0, 0), 4.2 + 1.2 * B.smooth(t, 0, S.dur), -7 + 6 * t, 3), (0, 0, 0)), 52, 5.6, wout=.10)


def flake_with_leg(S, root, g, leg, hm, fm):
    """The flake plus one starch leg pointing down. leg(t): length 0..1."""
    lay = [x for x in flake_layout(11, first=(0, -.3, 1)) if x[0].z > -.38]
    burst(S, g, 11, root, hm, fm, layout=lay)
    r = random.Random(5)
    lg = [(Vector((.02 * i, -.1, -.20 - .13 * i)), .20 - .016 * i + r.uniform(-.015, .015), 0, None) for i in range(6)]
    lg.append((Vector((.16, -.12, -.93)), .15, 0, None))
    lg.append((Vector((.0, -.16, -.94)), .14, 0, None))
    o = foam("Leg", lg, fm, lambda t: 2.0, S)
    o.parent = root
    B.track(o, "scale", lambda t: (.75 + .25 * leg(t), .75 + .25 * leg(t), max(.05, leg(t))), S)
    return o


@B.shot("s20", C, 56)
def s20(S):
    """Side-on: a leg of starch pushes out, presses on the pan and squashes."""
    kitchen(S, power=.8)
    hm, fm = hull_mat(), foam_mat()
    scatter(S, hm, 40, 21, gap=1.1, avoid=[(0, 0, 2.2), (0, -4, 3.2)], jig=.05)
    kick, go = S.cue("kicks"), S.cue("leg")
    leg = lambda t: .35 + .65 * B.out(t, kick - .25, kick + .12, 2) - .34 * B.smooth(t, kick + .15, go + .02) + .36 * B.out(t, go + .05, go + .2, 2)
    root = B.empty("R")
    lift = lambda t: max(.60, leg(t) * 1.04)
    B.track(root, "location", lambda t: (0, 0, lift(t) + 1.6 * B.smooth(t, go + .08, go + .75)), S)
    B.track(root, "rotation_euler", lambda t: (0, .12 * sin(t * 3) - .16 * B.smooth(t, kick, go) + .5 * B.smooth(t, go + .05, go + .8), 0), S)
    flake_with_leg(S, root, lambda t: .34 + .55 * B.out(t, 0, go + .3, 1.6), leg, hm, fm)
    e = B.emission("Dust", (1, .72, .35), 0)
    en = next(n for n in e.node_tree.nodes if n.type == "EMISSION")
    o = B.prim("torus", "Ring", e, (0, 0, .03), major_radius=1, minor_radius=.03, major_segments=64)
    B.track(en.inputs["Strength"], "default_value", lambda t: 5 * max(0, 1 - (t - kick) / .35) * (t > kick), S)
    B.track(o, "scale", lambda t: ((.2 + 2.6 * (t - kick)) if 0 < t - kick < .35 else .001,) * 2 + (.5,), S)
    cam(S, lambda t: (orbit((0, 0, 1.0), 6.0 - .15 * t, 6 - 4 * t, 4), (0, 0, 1.0 + .7 * B.smooth(t, go + .1, go + .8))), 50, 4, win=-.07)


@B.shot("s21", C, 48)
def s21(S):
    """The popcorn somersaults up and away from the pan."""
    kitchen(S, power=.8)
    hm, fm = hull_mat(), foam_mat()
    scatter(S, hm, 60, 21, gap=1.05, jig=.06)
    root = B.empty("R")
    tj = S.cue("jumps")
    B.track(root, "location", lambda t: (.3 * t, 0, 1.7 + 4.1 * B.out(t, 0, 1.5, 2)), S)
    B.track(root, "rotation_euler", lambda t: (.5, .5 + 5.6 * B.out(t, 0, 2.2, 1.6), .3), S)
    flake_with_leg(S, root, lambda t: .92 + .1 * t, lambda t: 1 - .35 * B.smooth(t, .2, 1), hm, fm)
    cam(S, lambda t: (orbit((0, 0, 3.0), 7.6, 2 + 6 * t, 12 - 5 * t), (.1, 0, 2.2 + 3.5 * B.out(t, 0, 1.5, 2))), 50, 2.8, wout=-.10)


def big_flake(S, g, wob, hm, fm, seed=11):
    root = B.empty("R")
    root.rotation_mode = "XYZ"
    root.rotation_euler = (.2, .1, .5)
    burst(S, g, seed, root, hm, fm)
    B.track(root, "scale", lambda t: (1 + wob(t), 1 + wob(t + .05), 1 - wob(t)), S)
    return root


@B.shot("s22", C, 56)
def s22(S):
    """Steam streams out of the wobbling flake."""
    studio(S, (0, 0, 0), 4.2, .40)
    big_flake(S, lambda t: 1.1, lambda t: .035 * sin(t * 14), hull_mat(), foam_mat())
    steam_puffs(S, 20, 71, lambda i: -.75 + .08 * i, 1.3, lambda i: (1.0 * sin(i * 2.4), -.35, .9 + .8 * cos(i * 2.4)), .14, .7,
                lambda i: (.6 * sin(i * 2.4), -.35, .25 + .4 * cos(i * 2.4)), .08, strength=.42)
    cam(S, lambda t: (orbit((0, 0, 0), 5.2 - .25 * t, -8 + 6 * t, 6), (0, 0, .03)), 55, win=.07)


@B.shot("s23", C, 56)
def s23(S):
    """Steam gone, wobble gone: the hammer knocks and it stays put."""
    studio(S, (0, 0, 0), 4.2, .42)
    stop = S.cue("turns")
    big_flake(S, lambda t: 1.1, lambda t: .03 * sin(t * 14 + 2) * (1 - B.smooth(t, .1, stop)), hull_mat(), foam_mat())
    m = mallet()
    m.scale = (2.2,) * 3
    hits = [S.cue("firm") + .05, S.cue("firm") + .45]

    def lift(t):
        a = 1.0
        for h in hits:
            if t < h:
                a = min(a, B.clamp((h - t) / .22) ** 2)
            elif t - h < .3:
                a = min(a, B.out(t, h, h + .3, 2))
        return a
    top = .76
    B.track(m, "location", lambda t: (.0, -.1, top + .19 + 1.0 * lift(t) + 1.0 * (1 - B.smooth(t, .1, .7))), S)
    B.track(m, "rotation_euler", lambda t: (0, .35 * lift(t), 0), S)
    steam_puffs(S, 5, 75, lambda i: -1.0 + .1 * i, 1.4, (0, -.2, 1.4), .2, .8, (0, -.2, .5), .25, strength=.30)
    cam(S, lambda t: (orbit((0, 0, .1), 5.5 - .2 * t, 2 + 5 * t, 7), (.1, 0, .22)), 55, wout=.10)


def popped_pan(S, hm, fm, n, seed, gap=1.75, avoid=(), zmax=0):
    mes = flakes(4, fm)
    r = random.Random(seed)
    pts = []
    for _ in range(9000):
        if len(pts) >= n:
            break
        a, d = r.uniform(0, 2 * pi), 7.2 * math.sqrt(r.random())
        x, y = d * cos(a), d * sin(a)
        if all((x - u) ** 2 + (y - v) ** 2 > gap ** 2 for u, v in pts) and all((x - u) ** 2 + (y - v) ** 2 > q * q for u, v, q in avoid):
            pts.append((x, y))
    obs = []
    for i, (x, y) in enumerate(pts):
        o = B.link(bpy.data.objects.new(f"PF{i}", mes[i % 4]))
        s = r.uniform(.8, 1.05)
        o.scale = (s,) * 3
        up, rot = r.uniform(0, zmax), (r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6))
        o.rotation_euler = rot
        o.location = (x, y, rest_z(rot, s, [v.co for v in o.data.vertices][::7], .04) + up)
        obs.append(o)
    return obs, pts


@B.shot("s24", C, 48)
def s24(S):
    """A pan of fluffy flakes, and two small hard kernels that never popped."""
    kitchen(S, power=.75)
    hm, fm = hull_mat(), foam_mat()
    popped_pan(S, hm, fm, 46, 4, 1.55, avoid=[(0, -1.2, 2.1), (0, -5, 3.0)])
    for i, (x, y, rz) in enumerate(((-.42, -1.3, 3.9), (.62, -1.0, 2.4))):
        k = kernel_obj(f"Dud{i}", hm, (x, y, rest_z((1.44, 0, rz))), (1.44, 0, rz))
        B.track(k, "rotation_euler", lambda t, rz=rz, i=i: (1.44, .10 * sin(t * 5 + i) * math.exp(-1.2 * t), rz + .25 * math.exp(-1.5 * t)), S)
    cam(S, lambda t: (orbit((.1, -1.2, .4), 8.6 - 2.5 * B.smooth(t, 0, 1.9), -10 + 5 * t, 34 - 8 * B.smooth(t, 0, 2)), (.1, -1.1, .42)), 52, 4, win=-.07)


@B.shot("s25", C, 56)
def s25(S):
    """Top: full of water, swelling. Bottom: dried out, a few glints, hardly a push."""
    studio(S, (0, 0, 0), 4.4, .40, heat=lambda t: .6)
    tw = S.cue("push")
    a, b = B.empty("Wet", (0, 0, .64)), B.empty("Dry", (0, 0, -.60))
    bl = lambda t: .5 + .9 * B.smooth(t, 0, tw) + .35 * push_pulse(t, [.5, 1.0, 1.5, tw, tw + .5], 1) + .05 * sin(t * 25)
    Cut(S, bulge=bl, drops=170, heat=lambda t: 1, jitter=lambda t: .007, name="W", root=a)
    Cut(S, bulge=lambda t: .10 * push_pulse(t, [tw, tw + .5], 1), drops=11, seed=6, heat=lambda t: 1, jitter=lambda t: .004, name="D", root=b,
        starch=B.mat("DryStarch", (.56, .38, .17), .85, sss=.3, sss_scale=.03, noise=(7, (.28, .16, .06), .9), bump=(40, .5)))
    B.track(a, "rotation_euler", lambda t: (0, .012 * sin(t * 44), 0), S)
    dim = lambda t: B.smooth(t, .5, 1.3)
    cam(S, lambda t: (orbit((0, 0, 0), 5.25 - .5 * dim(t), 8 - 4 * t, 3), (0, 0, .0 - .10 * dim(t))), 55, shift=-.06)


@B.shot("s26", C, 56)
def s26(S):
    """Back to the first cutaway view, now hot."""
    studio(S, p=.34, heat=lambda t: .7)
    glow_under(S, lambda t: 1.2)
    t0 = S.cue("trapped")
    Cut(S, bulge=lambda t: .7 + .3 * B.smooth(t, 0, t0) + .45 * push_pulse(t, [t0, S.cue("water")], 1), drops=170, heat=lambda t: 1, jitter=lambda t: .008)
    cam(S, lambda t: (orbit((0, 0, 0), 2.7 - .28 * t, 10 - 4 * t, 6), (0, 0, .02)), 58, win=.07)


@B.shot("s27", C, 56)
def s27(S):
    """The front half swings shut over the hot drops, and the whole shell strains."""
    studio(S, p=.34, heat=lambda t: 1)
    glow_under(S, lambda t: 1.4)
    k = lambda t: 1 - B.smooth(t, .05, .85)
    root = B.empty("Rt")
    bl = lambda t: .95 + .05 * sin(t * 29)
    c = Cut(S, bulge=bl, drops=170, heat=lambda t: 1, jitter=lambda t: .008, root=root)
    front_half(S, k, c.hull, root, bl)
    bs = B.bsdf(c.hull)
    bs.inputs["Emission Color"].default_value = (1, .30, .01, 1)
    B.track(bs.inputs["Emission Strength"], "default_value", lambda t: .01 + .12 * B.smooth(t, .8, S.dur), S)
    B.track(root, "location", lambda t: shake(t, .012 * B.smooth(t, .7, S.dur), 47), S)
    B.track(root, "scale", lambda t: (1 + .05 * B.smooth(t, .9, S.dur) + .012 * sin(t * 31) * B.smooth(t, .8, 1.2),) * 3, S)
    cam(S, lambda t: (orbit((-.08 * k(t), 0, 0), 3.1 - .55 * B.smooth(t, .2, S.dur), 4 + 10 * B.smooth(t, 0, S.dur), 7), (-.18 * k(t), 0, 0)), 58)


@B.shot("s28", C, 48)
def s28(S):
    """The same pan as 'add heat', now everything goes."""
    kitchen(S, flame=lambda t: 1.15, power=1.05)
    hm, fm = hull_mat(), foam_mat()
    obs, pts = scatter(S, hm, 62, 11, gap=1.02, jig=.05)
    mes = flakes(4, fm)
    r = random.Random(14)
    t0 = S.cue("does") - .35
    for i, (o, (x, y)) in enumerate(zip(obs, pts)):
        if i % 12 == 5:
            continue                                 # a few stay shut
        tp = t0 + (0 if i < 5 else r.uniform(0, 1.25) ** 1.0)
        B.visible(o, lambda t, tp=tp: t < tp, S)
        f = B.link(bpy.data.objects.new(f"P{i}", mes[i % 4]))
        B.visible(f, lambda t, tp=tp: t >= tp, S)
        s, vz, ax = r.uniform(.9, 1.15), r.uniform(4.5, 12), Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))
        vx, vy = -x * .12 + r.gauss(0, .5), -y * .12 + r.gauss(0, .5)

        fl = rest_z(tuple(ax * 2.2), s, [v.co for v in f.data.vertices][::7], .04)

        def z(a, vz=vz, fl=fl):
            return max(fl, .5 + vz * a - 7.5 * a * a)
        B.track(f, "scale", lambda t, tp=tp, s=s: (s * (.4 + .6 * B.out(t, tp, tp + .12)),) * 3, S)
        B.track(f, "location", lambda t, tp=tp, x=x, y=y, vx=vx, vy=vy, z=z: (x + vx * (t - tp), y + vy * (t - tp), z(max(0, t - tp))), S)
        B.track(f, "rotation_euler", lambda t, tp=tp, ax=ax, vz=vz: tuple(ax * 2.2 * B.out(t - tp, 0, vz / 7.5, 1.3)), S)
    cam(S, lambda t: (orbit((0, 0, .4), 30 - 1.2 * t, -14 + 5 * t, 15), (0, 0, .9)), 50, 5.6, win=.07)


if __name__ == "__main__":
    B.main(os.path.dirname(os.path.abspath(__file__)))
