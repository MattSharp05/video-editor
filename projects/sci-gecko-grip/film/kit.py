"""Worlds and parts of the gecko film. The glass is always the plane y = 0; what grips it comes from -y."""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bsci as B

GOLD = (1.0, .62, .12)
TAU = math.tau


# ---------- vertex caches: any numpy function of time becomes an animated mesh ----------
def cache(ob, fn, S, step=1):
    """fn(t) -> (n,3) array in object space, written as PC2 so that motion blur and Cycles see real deformation."""
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/pc2")
    os.makedirs(d, exist_ok=True)
    p = f"{d}/{S.id}_{ob.name}_{os.getpid()}.pc2"
    n = len(ob.data.vertices)
    fr = range(-2, S.n + 3, step)
    with open(p, "wb") as f:
        f.write(b"POINTCACHE2\0")
        np.array([1, n], "<i4").tofile(f), np.array([-2, step], "<f4").tofile(f), np.array([len(fr)], "<i4").tofile(f)
        for k in fr:
            np.asarray(fn(k / B.FPS), "<f4").reshape(n, 3).tofile(f)
    m = ob.modifiers.new("Cache", "MESH_CACHE")
    m.cache_format, m.filepath, m.interpolation = "PC2", p, "LINEAR"
    m.frame_start, m.forward_axis, m.up_axis = -2, "POS_Y", "POS_Z"
    m.deform_mode = "OVERWRITE"
    return m


def np_mesh(name, V, F, mat, smooth=True):
    """F: (m,4) or (m,3) array of indices."""
    V, F = np.asarray(V, "f4"), np.asarray(F, "i4")
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    k = F.shape[1]
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype="i4"))
    me.polygons.foreach_set("use_smooth", np.full(len(F), smooth))
    me.update(calc_edges=True)
    me.validate()
    me.materials.append(mat)
    return B.link(bpy.data.objects.new(name, me))


def tubes(P, R, sides=6, up=(1, 0, 0)):
    """P: (n, k, 3) centre lines, R: (n, k) radii -> vertices (n*k*sides, 3)."""
    T = np.gradient(P, axis=1)
    T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9
    U = np.asarray(up, float)
    A = np.cross(T, U)
    A /= np.linalg.norm(A, axis=2, keepdims=True) + 1e-9
    C = np.cross(T, A)
    a = np.arange(sides) / sides * TAU
    V = P[:, :, None] + R[:, :, None, None] * (A[:, :, None] * np.cos(a)[None, None, :, None] + C[:, :, None] * np.sin(a)[None, None, :, None])
    return V.reshape(-1, 3)


def tube_faces(n, k, sides=6):
    i, j, s = np.meshgrid(np.arange(n), np.arange(k - 1), np.arange(sides), indexing="ij")
    a = i * k * sides + j * sides
    s2 = (s + 1) % sides
    return np.stack([a + s, a + s2, a + sides + s2, a + sides + s], -1).reshape(-1, 4)


# ---------- glass ----------
def glass_mat(name="Glass", tint=(1, 1, 1), gloss=.07, rough=.0):
    """Thin, non-refracting glass: clear, with a weak mirror that grows at grazing angles."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tr, gl, mx, lw, mr, o = N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeMixShader"), N("ShaderNodeLayerWeight"), N("ShaderNodeMapRange"), N("ShaderNodeOutputMaterial")
    tr.inputs[0].default_value = (*tint, 1)
    gl.inputs["Roughness"].default_value = rough
    lw.inputs["Blend"].default_value = .25
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = gloss, min(1, gloss * 6)
    L(lw.outputs["Facing"], mr.inputs[0]), L(mr.outputs[0], mx.inputs[0]), L(tr.outputs[0], mx.inputs[1]), L(gl.outputs[0], mx.inputs[2])
    L(mx.outputs[0], o.inputs[0])
    return m


def quiet(*lights):
    """Helper lights that must not show up as white shapes in reflections."""
    for l in lights:
        l.visible_glossy = False
    return lights


# ---------- the window at dusk ----------
def window(S, frame=True, bokeh=True, key=1.0):
    """Seen from the room (+y): gecko outside on the pane, garden far behind. Screen right is -x."""
    B.world((.035, .075, .12), .55, top=(.02, .05, .13))
    g = B.mesh("Pane", [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [(0, 1, 2, 3)], glass_mat(gloss=.035))
    sky = bpy.data.materials.new("Dusk")
    sky.use_nodes = True
    nt = sky.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc, sp, cr, e, o = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    el = cr.color_ramp.elements
    el[0].position, el[0].color = .28, (.012, .035, .045, 1)
    el[1].position, el[1].color = .95, (.03, .10, .22, 1)
    for p, c in ((.40, (.05, .10, .11, 1)), (.50, (.30, .20, .17, 1)), (.62, (.10, .20, .28, 1))):
        k = el.new(p)
        k.color = c
    L(tc.outputs["Generated"], sp.inputs[0]), L(sp.outputs["Z"], cr.inputs[0]), L(cr.outputs[0], e.inputs[0]), L(e.outputs[0], o.inputs[0])
    e.inputs[1].default_value = .5
    bd = B.mesh("Sky", [(-160, -60, -45), (160, -60, -45), (160, -60, 45), (-160, -60, 45), (-160, -60.1, -45)], [(0, 1, 2, 3)], sky)
    bd.visible_glossy = False
    if bokeh:
        rnd = random.Random(5)
        lf = [B.mat(f"Leaf{i}", c, .5, fast_sss=True) for i, c in enumerate(((.03, .10, .05), (.05, .16, .07), (.02, .07, .06)))]
        for i in range(46):                                                          # shrubs: soft leaf shapes, only ever seen blurred
            x, z = rnd.uniform(-15, 15), rnd.uniform(-19, -7)
            ob = B.prim("ico_sphere", "Shrub", lf[i % 3], (x, rnd.uniform(-26, -15), z + abs(x) * .35), subdivisions=2, radius=rnd.uniform(1.0, 2.6))
            ob.scale = (1, .6, rnd.uniform(.6, 1.1))
        for i in range(26):                                                          # garden lights
            c, st = rnd.choice((((1, .50, .22), 3.5), ((.6, .8, 1), 3.5), ((.35, .70, 1), 4.5)))
            B.prim("ico_sphere", "Bokeh", B.emission("Bk", c, st * rnd.uniform(.5, 1.2)), (rnd.uniform(-13, 13), rnd.uniform(-42, -28), rnd.uniform(-15, 2)), subdivisions=2, radius=rnd.uniform(.09, .2))
    if frame:
        wood = B.mat("Paint", (.50, .47, .42), .45, coat=.15, bump=(6, .25), noise=(3, (.40, .37, .33), .5))
        for nm, loc, sz in (("MuntinV", (2.75, .22, -3), (.62, .5, 60)), ("MuntinH", (0, .2, 2.35), (30, .46, .62)))[:2 if frame is True else 1]:
            ob = B.prim("cube", nm, wood, loc, smooth_shade=False, size=1)
            ob.scale = sz
            bpy.context.view_layer.update()
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            B.bevel(ob, .09, 5)
    quiet(B.area("Key", (6, 9, 5), (0, 0, -3), 1250 * key, 2.2, (1, .82, .62)),
          B.area("Fill", (-7, 8, -5), (0, 0, -3), 120, 6, (.5, .72, 1)),
          B.area("RimL", (5, -6, 3), (0, -.4, -2.5), 1700, 1.0, (.50, .76, 1), size_y=6),
          B.area("RimR", (-6, -5, 0), (0, -.4, -3), 1800, 1.0, (1, .70, .42), size_y=6))
    return g


def drops(n=60, seed=2, box=(-3, 3, -8, 2), keep=None):
    """A few dew drops on the outside of the pane: they say 'glass' at a glance."""
    rnd = random.Random(seed)
    m = B.mat("Dew", (1, 1, 1), .02, trans=1, ior=1.33)
    for i in range(n):
        x, z, r = rnd.uniform(box[0], box[1]), rnd.uniform(box[2], box[3]), rnd.uniform(.02, .075)
        if keep and not keep(x, z):
            continue
        ob = B.prim("uv_sphere", "Dew", m, (x, -.2 * r, z), segments=16, ring_count=10, radius=r)
        ob.scale = (1, .45, rnd.uniform(1, 1.35))


def halo(name, loc, r, strength=1.0, color=GOLD):
    """Soft light on the glass around a gripping spot. Returns the strength socket. Lies in the plane of the pane."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc, ln, mr, pw, mu, em, tr, ad, o = (N(x) for x in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeMapRange", "ShaderNodeMath", "ShaderNodeMath",
                                                       "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
    ln.operation, pw.operation, mu.operation = "LENGTH", "POWER", "MULTIPLY"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 1, 0
    pw.inputs[1].default_value, mu.inputs[1].default_value = 2.6, strength
    em.inputs["Color"].default_value = (*color, 1)
    L(tc.outputs["Object"], ln.inputs[0]), L(ln.outputs["Value"], mr.inputs[0]), L(mr.outputs[0], pw.inputs[0]), L(pw.outputs[0], mu.inputs[0])
    L(mu.outputs[0], em.inputs["Strength"]), L(em.outputs[0], ad.inputs[0]), L(tr.outputs[0], ad.inputs[1]), L(ad.outputs[0], o.inputs[0])
    ob = B.mesh(name, [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)], m)
    ob.location, ob.scale = loc, (r, r, r)
    ob.visible_shadow = ob.visible_glossy = ob.visible_diffuse = False
    return mu.inputs[1], ob


# ---------- one hair with its crown of tips (1 unit = 10 micrometres; tips drawn about 5x too wide) ----------
def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def bez(a, b, c, d, k):
    u = np.linspace(0, 1, k)[:, None]
    a, b, c, d = (np.asarray(v, float)[..., None, :] for v in (a, b, c, d))
    return (1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * c + u ** 3 * d


class Hair:
    """state(t) -> dict(base, d0, crown, d1, c): root point and direction, crown point and direction, contact 0..1 per tip."""
    def __init__(self, name="Hair", n=(10, 6, 6), seed=1, length=2.7, spread=1.15, r=.27, tip=.13, sides=(14, 6)):
        rg = np.random.default_rng(seed)
        self.name, self.n, self.L, self.r, self.tip, self.sides = name, n, length, r, tip, sides
        a, b, c = n
        self.N = a * b * c

        def sun(m, rad):
            i = np.arange(m) + .5
            q, th = np.sqrt(i / m) * rad, i * 2.39996
            return np.stack([q * np.cos(th), q * np.sin(th)], -1)
        p1 = sun(a, spread * .72) + rg.normal(0, .03, (a, 2))
        self.p1 = p1 / (np.abs(p1).max() + 1e-9)
        p2 = p1[:, None] + sun(b, spread * .26)[None] + rg.normal(0, .035, (a, b, 2))
        p3 = p2[:, :, None] + sun(c, spread * .115)[None, None] + rg.normal(0, .02, (a, b, c, 2))
        jl = lambda s, k: 1 + rg.normal(0, k, s)
        self.l1 = np.concatenate([(length * .36 * jl((a, 1), .08)), p1 * .62], -1)                     # (along, e1, e2)
        self.l2 = np.concatenate([(length * .70 * jl((a, b, 1), .06)), p2 * .9], -1)
        self.l3 = np.concatenate([(length * jl((a, b, c, 1), .03)), p3], -1)
        self.order = rg.random(self.N)                                                               # each tip's place in a queue
        self.jit = rg.normal(0, 1, (self.N, 3))
        self.g = None

    def lines(self, st):
        a, b, c = self.n
        d1 = unit(np.asarray(st["d1"], float))
        e1 = unit(np.cross(d1, (0, .3, 1)) if abs(d1[1]) > .8 else np.cross(d1, (0, 1, 0)))
        e2 = np.cross(d1, e1)
        F = np.stack([d1, e1, e2])
        C = np.asarray(st["crown"], float)
        n1, n2, n3 = C + self.l1 @ F, C + self.l2 @ F, C + self.l3 @ F
        k = np.asarray(st.get("c", 0.0), float) * np.ones(self.N)
        goal = st.get("goal")
        goal = goal if goal is not None else np.stack([n3[..., 0].ravel(), np.zeros(self.N), n3[..., 2].ravel()], -1)
        if st.get("wall") == "stop":                                           # pressed but not aligned: ends jam just short of the glass
            n3 = n3.copy()
            n3[..., 1] = np.minimum(n3[..., 1], -.40 - .22 * np.abs(self.jit[:, 0]).reshape(n3.shape[:3]))
        elif st.get("wall"):                                                   # tips that reach the glass stop there and lie flat
            k = np.maximum(k, np.clip((n3[..., 1].ravel() + .25) / .25, 0, 1))
        D = (k[:, None] * (goal - n3.reshape(-1, 3))).reshape(a, b, c, 3)
        n3 = n3 + D
        n2 = n2 + D.mean(2) * .72
        n1 = n1 + D.mean((1, 2)) * .38
        if st.get("wall"):
            n2, n1 = n2.copy(), n1.copy()
            n2[..., 1], n1[..., 1] = np.minimum(n2[..., 1], -.22), np.minimum(n1[..., 1], -.45)
        bs = np.asarray(st["base"], float)
        ln = np.linalg.norm(C - bs)
        shaft = bez(bs, bs + unit(np.asarray(st["d0"], float)) * ln * .4, C - d1 * ln * .38, C, 40)[None]
        s0 = C - d1 * self.r * 3.2 + (self.p1 * self.r * .62) @ F[1:]                           # the shaft frays into its bundles
        l1 = bez(s0, s0 + d1 * self.L * .22, n1 - d1 * self.L * .12, n1, 8)
        q1 = np.broadcast_to(n1[:, None], n2.shape)
        l2 = bez(q1, q1 + d1 * self.L * .14, n2 - d1 * self.L * .12, n2, 8).reshape(-1, 8, 3)
        q2 = np.broadcast_to(n2[:, :, None], n3.shape)
        free = unit(d1 + self.jit * .10)
        flat = unit(np.array([0, .12, 1.0]) + self.jit * (.16, 0, .05))
        ax = unit(free * (1 - k[:, None]) + flat * k[:, None])
        e = n3.reshape(-1, 3)
        q2 = q2.reshape(-1, 3)
        l3 = bez(q2, q2 + d1 * self.L * .11, e - ax * self.L * .11, e, 8)
        return shaft, l1, l2, l3, e, ax, k

    def verts(self, st):
        shaft, l1, l2, l3, e, ax, k = self.lines(st)
        s, q = self.sides
        u = np.linspace(0, 1, 40)
        rs = self.r * (1.25 - .25 * u) * np.sqrt(np.clip((1.0 - u) / .07, .02, 1))
        ridg = rs[None]
        t1 = np.linspace(self.r * .40, self.r * .22, 8)[None].repeat(len(l1), 0)
        t2 = np.linspace(self.r * .20, self.r * .12, 8)[None].repeat(len(l2), 0)
        t3 = np.linspace(self.r * .105, self.r * .05, 8)[None].repeat(len(l3), 0)
        body = np.concatenate([tubes(shaft, ridg, s), tubes(l1, t1, q), tubes(l2, t2, q), tubes(l3, t3, q)])
        # spatulas: little triangular plates, 10 vertices each
        nrm = np.array([0, 1.0, 0])[None] * k[:, None] + unit(np.cross(ax, self.jit)) * (1 - k[:, None])
        wd = unit(np.cross(ax, nrm))
        nrm = np.cross(wd, ax)
        w, L, th = self.tip, self.tip * 1.5, self.tip * .07
        pts = []
        for al, hw in ((-.12, .13), (.35, .30), (.80, .50), (1.0, .46), (1.06, .30)):
            for sg in (-1, 1):
                for zz in (-1, 1):
                    pts.append(e + ax * (al * L) + wd * (sg * hw * w) + nrm * (zz * th * (1.3 - al)))
        plates = np.stack(pts, 1).reshape(-1, 3)
        if st.get("wall"):
            plates[:, 1] = np.minimum(plates[:, 1], -.003)
            body[:, 1] = np.minimum(body[:, 1], -.003)
        return body, plates

    def faces(self):
        a, b, c = self.n
        s, q = self.sides
        out, off = [], 0
        for n, k, sd in ((1, 40, s), (a, 8, q), (a * b, 8, q), (a * b * c, 8, q)):
            out.append(tube_faces(n, k, sd) + off)
            off += n * k * sd
        f = []
        for r in range(4):
            o = r * 4
            f += [(o, o + 4, o + 6, o + 2), (o + 1, o + 3, o + 7, o + 5), (o, o + 1, o + 5, o + 4), (o + 2, o + 6, o + 7, o + 3)]
        f += [(0, 2, 3, 1), (16, 17, 19, 18)]
        pl = (np.array(f)[None] + np.arange(self.N)[:, None, None] * 20).reshape(-1, 4)
        return np.concatenate(out), pl

    def build(self, S, state, mat, tipmat, animate=True):
        b, p = self.verts(state(0))
        fb, fp = self.faces()
        self.body, self.plates = np_mesh(self.name, b, fb, mat), np_mesh(self.name + "Tips", p, fp, tipmat)
        if animate:
            cache(self.body, lambda t: self.verts(state(t))[0], S), cache(self.plates, lambda t: self.verts(state(t))[1], S)
        return self


def keratin(name="Keratin", color=(.20, .085, .13), light=(.42, .20, .20), scale=1.0):
    return B.mat(name, color, .36, coat=.3, sss=.25, sss_radius=(1, .45, .35), sss_scale=.07 * scale, fast_sss=True, sheen=.3, noise=(2.2 / scale, light, .7), bump=(9 / scale, .12))


def micro_light(target=(0, -1, 0), r=10.0, k=1.0):
    """Warm key from the front left, cold fill, hard rims behind: reads hairs as glowing edges on dark."""
    t = Vector(target)
    k *= r * r
    quiet(B.area("Key", t + Vector((.75, -.35, .65)) * r, t, 26 * k, r * .35, (1, .80, .62)),
          B.area("Fill", t + Vector((.7, .5, -.5)) * r, t, 6 * k, r * .7, (.5, .72, 1)),
          B.area("Rim", t + Vector((-.75, -.5, .5)) * r, t, 46 * k, r * .12, (1, .74, .5), size_y=r * .9),
          B.area("Rim2", t + Vector((-.75, .5, -.2)) * r, t, 30 * k, r * .12, (.45, .72, 1), size_y=r * .9))


def grip_mat(name, base, eps, strength):
    """A copy of `base` that glows gold where it touches the glass."""
    import gecko
    m = base.copy()
    m.name = name
    return m, gecko.contact_glow(m, B.bsdf(m).outputs[0], eps, strength)


def slab(x=2.5, t=.8, far=60, gloss=.06, edge=(.10, .42, .46), k=1.0):
    """Glass seen from the side: a clear pane whose cut edge faces the camera and glows faint sea green, so the eye finds it."""
    g = glass_mat("Slab", gloss=gloss)
    e = bpy.data.materials.new("CutEdge")
    e.use_nodes = True
    nt = e.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc, sp, cr, em, tr, gl, m1, ad, o = (N(q) for q in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeBsdfTransparent",
                                                       "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
    el = cr.color_ramp.elements
    el[0].position, el[0].color = 0, (*[c * 2.6 + .05 for c in edge], 1)                 # bright line at the gripping face
    el[1].position, el[1].color = 1, (*[c * .5 for c in edge], 1)
    q = el.new(.06)
    q.color = (*[c * .8 for c in edge], 1)
    q = el.new(.5)
    q.color = (*[c * .28 for c in edge], 1)
    L(tc.outputs["Generated"], sp.inputs[0]), L(sp.outputs["Y"], cr.inputs[0]), L(cr.outputs[0], em.inputs[0])
    em.inputs[1].default_value = .26 * k
    tr.inputs[0].default_value = (.55, .75, .78, 1)
    gl.inputs["Roughness"].default_value, m1.inputs[0].default_value = .15, .08
    L(tr.outputs[0], m1.inputs[1]), L(gl.outputs[0], m1.inputs[2]), L(m1.outputs[0], ad.inputs[0]), L(em.outputs[0], ad.inputs[1]), L(ad.outputs[0], o.inputs[0])
    B.mesh("SlabFace", [(-far, 0, -far), (x, 0, -far), (x, 0, far), (-far, 0, far)], [(0, 1, 2, 3)], g)
    B.mesh("SlabBack", [(-far, t, -far), (x, t, -far), (x, t, far), (-far, t, far)], [(0, 1, 2, 3)], g)
    c = B.mesh("SlabEdge", [(x, 0, -far), (x, t, -far), (x, t, far), (x, 0, far)], [(0, 1, 2, 3)], e)
    c.visible_shadow = False
    return c


# ---------- thousands of hairs ----------
def scatter(name, P, rot, scale, objs, pick=None, front=None, slide=None, bend=0):
    """Instances of objs on points P with per-point euler rot and scale. front: animated wave; each instance gets `lit` 0..1.
    Returns {"front": socket} so that a shot can drive it."""
    n = len(P)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n)
    me.vertices.foreach_set("co", np.asarray(P, "f4").ravel())
    for nm, ty, v in (("rot", "FLOAT_VECTOR", rot), ("sc", "FLOAT", scale), ("q", "FLOAT", front if front is not None else np.zeros(n))):
        a = me.attributes.new(nm, ty, "POINT")
        a.data.foreach_set("vector" if ty == "FLOAT_VECTOR" else "value", np.asarray(v, "f4").ravel())
    a = me.attributes.new("pick", "INT", "POINT")
    a.data.foreach_set("value", np.asarray(pick if pick is not None else np.random.default_rng(0).integers(0, len(objs), n), "i4"))
    ob = B.link(bpy.data.objects.new(name, me))
    col = bpy.data.collections.new(name + "Src")
    for i, o in enumerate(objs):
        o.name = f"{i:02d}_{o.name}"
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes.new, ng.links.new
    gi, go, m2p, iop, ci = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeMeshToPoints"), N("GeometryNodeInstanceOnPoints"), N("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = col
    ci.inputs["Separate Children"].default_value = ci.inputs["Reset Children"].default_value = True

    def attr(nm, ty):
        a = N("GeometryNodeInputNamedAttribute")
        a.data_type = ty
        a.inputs["Name"].default_value = nm
        return a.outputs["Attribute"]
    L(gi.outputs[0], m2p.inputs[0])
    fv = N("ShaderNodeValue")
    sub, mr = N("ShaderNodeMath"), N("ShaderNodeMapRange")
    sub.operation = "SUBTRACT"
    L(fv.outputs[0], sub.inputs[0]), L(attr("q", "FLOAT"), sub.inputs[1])
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0, .12
    L(sub.outputs[0], mr.inputs["Value"])
    L(m2p.outputs[0], iop.inputs["Points"]), L(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True
    L(attr("pick", "INT"), iop.inputs["Instance Index"])
    e2r = N("FunctionNodeEulerToRotation")
    L(attr("rot", "FLOAT_VECTOR"), e2r.inputs[0]), L(e2r.outputs[0], iop.inputs["Rotation"]), L(attr("sc", "FLOAT"), iop.inputs["Scale"])
    src = iop.outputs[0]
    if slide:
        tr, vm = N("GeometryNodeTranslateInstances"), N("ShaderNodeVectorMath")
        vm.operation = "SCALE"
        vm.inputs[0].default_value = slide
        L(mr.outputs["Result"], vm.inputs["Scale"]), L(src, tr.inputs[0]), L(vm.outputs[0], tr.inputs["Translation"])
        tr.inputs["Local Space"].default_value = False
        src = tr.outputs[0]
    if bend:      # degrees about x at the root, with the wave
        ro, cx, ml = N("GeometryNodeRotateInstances"), N("ShaderNodeCombineXYZ"), N("ShaderNodeMath")
        ml.operation, ml.inputs[1].default_value = "MULTIPLY", math.radians(bend)
        L(mr.outputs["Result"], ml.inputs[0]), L(ml.outputs[0], cx.inputs[0]), L(src, ro.inputs[0]), L(cx.outputs[0], ro.inputs["Rotation"])
        ro.inputs["Local Space"].default_value = False
        src = ro.outputs[0]
    st = N("GeometryNodeStoreNamedAttribute")
    st.data_type, st.domain = "FLOAT", "INSTANCE"
    st.inputs["Name"].default_value = "lit"
    L(src, st.inputs["Geometry"]), L(mr.outputs["Result"], st.inputs["Value"]), L(st.outputs[0], go.inputs[0])
    ob.modifiers.new("Scatter", "NODES").node_group = ng
    fv.outputs[0].default_value = -9
    return {"front": fv.outputs[0], "ob": ob}


def lit_mat(name, base, strength, color=GOLD):
    """base plus gold light driven by the instance's `lit`."""
    m = base.copy()
    m.name = name
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new
    at, mu, em, ad = N("ShaderNodeAttribute"), N("ShaderNodeMath"), N("ShaderNodeEmission"), N("ShaderNodeAddShader")
    at.attribute_type, at.attribute_name = "INSTANCER", "lit"
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = strength
    em.inputs[0].default_value = (*color, 1)
    L(at.outputs["Fac"], mu.inputs[0]), L(mu.outputs[0], em.inputs[1])
    L(B.bsdf(m).outputs[0], ad.inputs[0]), L(em.outputs[0], ad.inputs[1])
    L(ad.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    return m


def small_hairs(S, k, tm, count=4, n=(7, 4, 3), lean=.25, spread=1.7, tip=.24, contact=0.0):
    """A few joined hair variants along +z, 13 units long, for instancing."""
    obs = []
    for i in range(count):
        h = Hair(f"Var{i}", n=n, seed=40 + i, spread=spread, length=3.2, sides=(8, 4), tip=tip)
        h.build(S, lambda t: dict(base=(0, 0, 0), d0=(0, -lean, 1), crown=(0, .2 + .1 * i, 9.8 + .25 * i), d1=(.05 * (i - 1), lean, 1)), k, tm, False)
        with bpy.context.temp_override(active_object=h.body, selected_editable_objects=[h.body, h.plates], selected_objects=[h.body, h.plates], object=h.body):
            bpy.ops.object.join()
        obs.append(h.body)
    return obs


# ---------- the hero toe, sole towards +y, tip up (1 unit = 1 mm) ----------
ROWS, TL = 17, 11.0


def toe_height(x, z):
    """Outward height of the sole: a soft dome cut into overlapping shingles that arch across the toe."""
    v = (z + TL / 2) / TL
    w = toe_half(v)
    u = np.clip(x / w, -1, 1)
    q = v * ROWS - .9 * (1 - u * u) + .5
    ph = q - np.floor(q)
    saw = np.where(ph < .88, ph / .88, (1 - ph) / .12)
    dome = 1.25 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) ** .8 * np.clip(np.sin(np.pi * np.clip(v * .97 + .02, 0, 1)), 0, 1) ** .35
    return dome + .24 * saw * (1 - u ** 4) * np.clip(v * 8, 0, 1) * np.clip((1 - v) * 10, 0, 1), ph, u


def toe_half(v):
    v = np.clip(v, 1e-4, 1 - 1e-4)
    w = 3.0 * (np.sin(np.pi * v ** .85) ** .5) * (.72 + .34 * v) + .02
    return np.where(v < .5, np.maximum(w, 1.5), w)


def hero_toe(mat):
    nu, nv = 220, 17 * 34
    U, V = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv))
    X = toe_half(V) * np.sin(U * np.pi / 2)
    Z = V * TL - TL / 2
    Y, _, _ = toe_height(X, Z)
    a = np.arange(nu * nv).reshape(nv, nu)
    F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    return np_mesh("HeroToe", np.stack([X, Y, Z], -1).reshape(-1, 3), F, mat)


def toe_hairs(n, cx, cz, rx, rz, seed=0, lo=.30, hi=.86):
    """Random-jittered grid points on the hairy band of every ridge inside a box. Returns points and rotations."""
    rg = np.random.default_rng(seed)
    g = math.sqrt(4 * rx * rz / n)
    gx, gz = np.meshgrid(np.arange(cx - rx, cx + rx, g), np.arange(cz - rz, cz + rz, g))
    x = gx.ravel() + rg.normal(0, g * .16, gx.size)
    z = gz.ravel() + (np.round((gx.ravel() - cx) / g) % 2) * g * .5 + rg.normal(0, g * .16, gx.size)
    y, ph, u = toe_height(x, z)
    v = (z + TL / 2) / TL
    ok = (ph > lo) & (ph < hi) & (np.abs(x) < toe_half(v) * .94) & (v > .03) & (v < .97)
    P = np.stack([x, y, z], -1)[ok]
    m = len(P)
    rot = np.stack([np.radians(-62 + rg.normal(0, 4, m)), rg.normal(0, .07, m), rg.normal(0, .12, m)], -1)
    return P, rot, 1 + rg.normal(0, .06, m)


# ---------- a toe from the side that can curl back off the glass ----------
class SideToe:
    """Toe along z from 0 to L, pad hairs touching y = 0. roll(t): the point on the toe beyond which it curls away."""
    def __init__(self, L=10.0, rows=13, across=46, R=3.3, hair=.85, seed=3):
        rg = np.random.default_rng(seed)
        self.L, self.R, self.rows, self.hair = L, R, rows, hair
        nu, nv = 40, 120                                                      # body
        a, s = np.meshgrid(np.linspace(0, TAU, nu, endpoint=False), np.linspace(-6, L + .25, nv))
        e = np.sqrt(np.clip(1 - (np.clip(s - (L - 3.2), 0, None) / 3.46) ** 2, 0, 1))
        w, th = 1.75 * e + .02, (.55 + .5 * np.clip((5 - s) / 10, 0, 1)) * e + .01
        self.bx, self.bh, self.bs = (np.cos(a) * w).ravel(), (-hair - th + np.sin(a) * th * np.where(np.sin(a) > 0, .9, 1.15)).ravel(), s.ravel()
        i = np.arange(nu * nv).reshape(nv, nu)
        j = np.roll(i, -1, 1)
        self.bf = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
        P, F, o = [], [], 0                                                   # ridges: thin tilted plates
        self.rs = np.linspace(.4, L - .9, rows)
        for r in self.rs:
            ww = 1.62 * min(1, ((L + .25 - r) / 2.6)) ** .5
            xs = np.linspace(-1, 1, 25)
            arch = -.35 * xs ** 2
            for h, ds in ((-hair - .45, -.30), (-hair + .02, .16), (-hair + .06, .24), (-hair - .02, .28), (-hair - .5, .06)):
                P.append(np.stack([xs * ww, np.full(25, h), r + ds + arch], -1))
            for k in range(4):
                b = o + k * 25 + np.arange(24)
                F.append(np.stack([b, b + 1, b + 26, b + 25], -1))
            o += 125
        self.rp, self.rf = np.concatenate(P), np.concatenate(F)
        H = []                                                                # hairs: thin curved bristles with a flat end
        for r in self.rs:
            ww = 1.5 * min(1, ((L + .25 - r) / 2.6)) ** .5
            m = max(8, int(across * ww / 1.5))
            for q in range(5):
                x = np.linspace(-ww, ww, m) + rg.normal(0, .02, m) + (q % 2) * ww / m
                H.append(np.stack([x, r - .04 + q * .07 - .35 * (x / ww) ** 2 + rg.normal(0, .075, m), rg.random(m)], -1))
        self.h = np.concatenate(H)
        self.n = len(self.h)

    def bend(self, x, h, s, sc):
        R = self.R
        ph = np.clip((s - sc) / R, 0, 4.2)
        y = np.where(s > sc, -R + (R + h) * np.cos(ph), h)
        z = np.where(s > sc, sc + (R + h) * np.sin(ph), s)
        return np.stack([x, y, z], -1)

    def hairs(self, sc, dy=0.0, dz=0.0, press=1.0):
        """Hairs reach the glass where the toe is flat; a rolled-back part leaves them free. press 0..1: lie along the glass."""
        u = np.linspace(0, 1, 6)[None]
        x, s, j = (self.h[:, k:k + 1] for k in range(3))
        free = np.clip((s - sc) / .35, 0, 1)
        g = press * (1 - free)
        lean = (.25 + 1.40 * g + .34 * (j - .5))                      # gripping hairs lie under 30 degrees to the glass
        hh = -self.hair + self.hair * (u - .02) * np.where(free > 0, .93, 1) - (1 - g) * .05 * u
        ss = s + lean * u ** 1.5
        P = self.bend(np.broadcast_to(x, ss.shape), hh, ss, sc)
        P = P + np.array([0, dy, dz])
        P[..., 1] = np.minimum(P[..., 1], -.004)
        rad = np.broadcast_to(.019 * (1 - .35 * u) * (1 + 1.3 * np.clip((u - .78) / .2, 0, 1)), (self.n, 6))
        return tubes(P, rad, 5)

    def build(self, S, roll, skin, ridge, hair, dy=lambda t: 0, dz=lambda t: 0, press=lambda t: 1):
        sh = lambda t: np.array([0, dy(t), dz(t)])
        bd = lambda t: self.bend(self.bx, self.bh, self.bs, roll(t)) + sh(t)
        rd = lambda t: self.bend(self.rp[:, 0], self.rp[:, 1], self.rp[:, 2], roll(t)) + sh(t)
        hd = lambda t: self.hairs(roll(t), dy(t), dz(t), press(t))
        self.body, self.ridge = np_mesh("SideBody", bd(0), self.bf, skin), np_mesh("SideRidge", rd(0), self.rf, ridge)
        self.bristle = np_mesh("SideHairs", hd(0), tube_faces(self.n, 6, 5), hair)
        for o, f in ((self.body, bd), (self.ridge, rd), (self.bristle, hd)):
            cache(o, f, S)
        so = self.ridge.modifiers.new("Solid", "SOLIDIFY")
        so.thickness = .05
        return self


# ---------- props ----------
def lathe(name, prof, mat, seg=72, axis="Z"):
    """prof: [(r, z), ...] turned about z (or y)."""
    pr = np.array(prof, float)
    a = np.arange(seg) / seg * TAU
    V = np.stack([pr[:, 0][:, None] * np.cos(a), pr[:, 0][:, None] * np.sin(a), np.broadcast_to(pr[:, 1][:, None], (len(pr), seg))], -1)
    if axis == "Y":
        V = V[..., [0, 2, 1]]
    i = np.arange(len(pr) * seg).reshape(len(pr), seg)
    j = np.roll(i, -1, 1)
    F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    if axis == "Y":
        F = F[:, ::-1]
    return np_mesh(name, V.reshape(-1, 3), F, mat)


def arc(name, pts, r, mat):
    P = np.asarray(pts, float)[None]
    k = P.shape[1]
    return np_mesh(name, tubes(P, np.full((1, k), r), 10), tube_faces(1, k, 10), mat)


def shift(cam, sx=0.0, sy=0.0):
    cam.data.shift_x, cam.data.shift_y = sx, sy
    return cam


def edge_halo(name, loc, r, strength):
    """halo() turned to face a side camera."""
    k, ob = halo(name, loc, r, strength)
    ob.rotation_euler = (0, 0, math.pi / 2)
    return k, ob


def cross(S, at, loc, size=1.0, face="+y"):
    """The red 'no' mark: two rounded bars that slam in at `at` seconds."""
    m = B.mat("No", (.75, .03, .03), .35, coat=.5, emit=(.9, .04, .03), emit_strength=.55)
    e = B.empty("Cross", loc)
    for a in (45, -45):
        ob = B.prim("cube", "Bar", m, (0, 0, 0), smooth_shade=False, size=1)
        ob.scale = (.36, .22, 2.6)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        B.bevel(ob, .1, 5)
        ob.rotation_euler = (0, math.radians(a), 0)
        ob.parent = e
        ob.visible_glossy = ob.visible_shadow = False
    k = lambda t: size * (0.001 if t < at else 1 + 1.1 * (1 - B.out(t, at, at + .16)) - .10 * math.sin(min(1, max(0, (t - at - .16) / .2)) * math.pi))
    for i in range(3):
        B.track(e, "scale", k, S, index=i)
    return e


def backdrop(y, a, b, r=60, strength=1.0):
    """A far soft gradient a (low) to b (high) on the plane y."""
    m = bpy.data.materials.new("Backdrop")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    tc, sp, cr, e, o = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    el = cr.color_ramp.elements
    el[0].position, el[0].color, el[1].position, el[1].color = .3, (*a, 1), .7, (*b, 1)
    e.inputs[1].default_value = strength
    L(tc.outputs["Generated"], sp.inputs[0]), L(sp.outputs["Z"], cr.inputs[0]), L(cr.outputs[0], e.inputs[0]), L(e.outputs[0], o.inputs[0])
    ob = B.mesh("Backdrop", [(-r, y, -r), (r, y, -r), (r, y, r), (-r, y, r), (-r, y + .1, -r)], [(0, 1, 2, 3)], m)
    ob.visible_glossy = False
    return ob


def bokeh(n, y, colors, box, rad=(.1, .2), seed=1):
    rnd = random.Random(seed)
    for i in range(n):
        c, st = rnd.choice(colors)
        B.prim("ico_sphere", "Bokeh", B.emission("Bk", c, st * rnd.uniform(.5, 1.2)), (rnd.uniform(box[0], box[1]), y + rnd.uniform(-4, 4), rnd.uniform(box[2], box[3])), subdivisions=2, radius=rnd.uniform(*rad))


def cup(mat):
    """A rubber suction cup whose mouth is on y = 0, stem towards -y."""
    return lathe("Cup", [(1.25, -.0), (1.3, -.03), (1.22, -.10), (.95, -.26), (.62, -.48), (.42, -.66), (.36, -.80), (.42, -.92), (.56, -1.0), (.58, -1.16), (.46, -1.28), (.01, -1.31)], mat, axis="Y")


def slab_pane(gloss=.07):
    return B.mesh("Pane", [(-40, 0, -40), (40, 0, -40), (40, 0, 40), (-40, 0, 40)], [(0, 1, 2, 3)], glass_mat(gloss=gloss))


def gecko_skin(name="GSkin"):
    """Pale blue grey with orange spots, like the scanned animal."""
    m = B.mat(name, (.40, .45, .50), .45, coat=.15, sss=.2, sss_scale=.12, fast_sss=True, noise=(2.6, (.72, .22, .02), 1), bump=(16, .9))
    mr = next(n for n in m.node_tree.nodes if n.type == "MAP_RANGE")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .57, .61
    next(n for n in m.node_tree.nodes if n.type == "TEX_NOISE").inputs["Detail"].default_value = 0
    return m


def pane_edges(x0, x1, z0, z1, w=.05):
    """Bright cut edges, so that a pane seen from the front is clearly a sheet of glass."""
    ed = B.mat("PaneEdge", (.1, .5, .55), .1, emit=(.1, .5, .55), emit_strength=.5)
    for c, d in ((((x0 + x1) / 2, 0, z1), (x1 - x0 + w, .06, w)), (((x0 + x1) / 2, 0, z0), (x1 - x0 + w, .06, w)),
                 ((x0, 0, (z0 + z1) / 2), (w, .06, z1 - z0)), ((x1, 0, (z0 + z1) / 2), (w, .06, z1 - z0))):
        o = B.prim("cube", "Edge", ed, c, smooth_shade=False, size=1)
        o.scale = d


def glint(y, strips, strength=.05, color=(.75, .9, 1)):
    """Faint diagonal streaks on a pane: strips = [(x, width), ...]."""
    m = bpy.data.materials.new("Glint")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    e, tr, a, o = N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeAddShader"), N("ShaderNodeOutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = (*color, 1), strength
    L(e.outputs[0], a.inputs[0]), L(tr.outputs[0], a.inputs[1]), L(a.outputs[0], o.inputs[0])
    for x, w in strips:
        ob = B.mesh("Glint", [(x - 45, y, -60), (x - 45 + w, y, -60), (x + 45 + w, y, 60), (x + 45, y, 60)], [(0, 1, 2, 3)], m)
        ob.visible_shadow = ob.visible_glossy = ob.visible_diffuse = False


RUBBER = dict(color=(.75, .03, .02), rough=.12, coat=1, trans=.55, ior=1.25, sss=.2, sss_scale=.1, fast_sss=True)


def rim_glass(name, color=(.45, .85, .9), strength=1.2):
    """A bell jar's glass: clear face on, a bright line where it turns away."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    lw, pw, e, tr, a, o = (N(q) for q in ("ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeAddShader", "ShaderNodeOutputMaterial"))
    pw.operation, pw.inputs[1].default_value = "POWER", 7
    mu = N("ShaderNodeMath")
    mu.operation, mu.inputs[1].default_value = "MULTIPLY", strength
    e.inputs[0].default_value = (*color, 1)
    L(lw.outputs["Facing"], pw.inputs[0]), L(pw.outputs[0], mu.inputs[0]), L(mu.outputs[0], e.inputs[1])
    L(e.outputs[0], a.inputs[0]), L(tr.outputs[0], a.inputs[1]), L(a.outputs[0], o.inputs[0])
    return m
