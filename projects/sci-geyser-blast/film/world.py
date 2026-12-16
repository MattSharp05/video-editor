"""The geyser diorama. 1 unit = 10 m above ground; the pipe's width is exaggerated so it reads on a phone.

A block of Yellowstone-like ground, cut on the plane y = 0 through the pipe. The back half stays; the front half slides
away ("opened in place"). Camera in front at -y, z up, the pool's rim near z = .36.

Colour language: blue = water, orange = water hotter than boiling, white = steam, pale cream = the pipe's sinter lining.
"""
import bisect
import math
import os
import random
import sys

import bpy
from mathutils import Quaternion, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../lab/blender-science-run"))
import bsci as B  # noqa: E402

sin, cos, pi = math.sin, math.cos, math.pi
BLUE, HOT, STEAM = (.012, .20, .62), (1.0, .20, .008), (.93, .96, 1.0)
X, YB, YF, ZB = 2.15, 3.0, -1.7, -3.45          # block half width, back, front, bottom
RIM = .36                                        # height of the cone's lip
WATER = .30                                      # quiet water level

# half width of the pipe by height: pool bowl, throat, tight spot, deep chamber, round end
PIPE = [(-2.72, .0), (-2.70, .09), (-2.62, .17), (-2.45, .215), (-2.2, .20), (-1.95, .165), (-1.7, .18), (-1.45, .20),
        (-1.2, .17), (-1.0, .125), (-.82, .085), (-.70, .072), (-.58, .085), (-.38, .12), (-.15, .14), (.05, .165), (.2, .235),
        (.30, .31), (.36, .37)]


def pipe_w(z):
    """Half width of the pipe at height z: a cubic through the keys, closed by a round end."""
    if z <= PIPE[0][0]:
        return 0.0
    if z >= PIPE[-1][0]:
        return PIPE[-1][1]
    if z < -2.45:
        return .215 * math.sqrt(max(0, 1 - ((-2.45 - z) / .27) ** 2))
    i = min(bisect.bisect_right([p[0] for p in PIPE], z) - 1, len(PIPE) - 2)
    (z0, w0), (z1, w1) = PIPE[i], PIPE[i + 1]

    def slope(n):
        if z0 <= -2.45 and n == i:
            return 0.0
        a, b = PIPE[max(0, n - 1)], PIPE[min(len(PIPE) - 1, n + 1)]
        return (b[1] - a[1]) / (b[0] - a[0])
    h = z1 - z0
    k = (z - z0) / h
    return ((2 * k ** 3 - 3 * k * k + 1) * w0 + (k ** 3 - 2 * k * k + k) * h * slope(i)
            + (3 * k * k - 2 * k ** 3) * w1 + (k ** 3 - k * k) * h * slope(i + 1))


def ground(x, y):
    """Height of the land: a broad pale cone with terraces, then a gently rolling basin."""
    r = math.hypot(x, y)
    n = noise.noise(Vector((x * 1.7, y * 1.7, 0))) * .05 + noise.noise(Vector((x * 6, y * 6, 3))) * .012
    cone = RIM * math.exp(-(max(0, r - .37) / .62) ** 1.35)
    t = cone * 13 + noise.noise(Vector((x * 4, y * 4, 8))) * .7
    cone = (math.floor(t) + B.smooth(t % 1, .35, 1)) / 13 if cone < RIM * .97 and cone > .02 else cone
    return cone + n * B.smooth(r, .35, 1.4)


# ---------- node helpers ----------
def nodes(m):
    return m.node_tree.nodes.new, m.node_tree.links.new


def ramp(m, fac, stops, interp="LINEAR"):
    N, L = nodes(m)
    r = N("ShaderNodeValToRGB")
    r.color_ramp.interpolation = interp
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for q, (p, c) in zip(e, stops):
        q.position, q.color = p, (*c, 1)
    L(fac, r.inputs[0])
    return r.outputs[0]


def math_(m, op, a, b=None, clamp=False):
    N, L = nodes(m)
    n = N("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L(v, n.inputs[i])
    return n.outputs[0]


def step_(m, v, lo, hi):
    """smoothstep of v from lo to hi (sockets or numbers)."""
    N, L = nodes(m)
    n = N("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHSTEP"
    L(v, n.inputs["Value"])
    for k, q in (("From Min", lo), ("From Max", hi)):
        if isinstance(q, (int, float)):
            n.inputs[k].default_value = q
        else:
            L(q, n.inputs[k])
    return n.outputs[0]


def mix_(m, f, a, b):
    N, L = nodes(m)
    n = N("ShaderNodeMix")
    n.data_type = "RGBA"
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, (int, float)):
            n.inputs[k].default_value = v
        elif isinstance(v, tuple):
            n.inputs[k].default_value = (*v[:3], 1)
        else:
            L(v, n.inputs[k])
    return n.outputs[2]


def value(m, v=0.0):
    n = m.node_tree.nodes.new("ShaderNodeValue")
    n.outputs[0].default_value = v
    return n.outputs[0]


def tex(m, scale, detail=5, vec=None, kind="Noise"):
    N, L = nodes(m)
    t = N(f"ShaderNodeTex{kind}")
    t.inputs["Scale"].default_value = scale
    if kind == "Noise":
        t.inputs["Detail"].default_value = detail
    if vec is not None:
        L(vec, t.inputs["Vector"])
    return t


def world_pos(m):
    N, L = nodes(m)
    g, s = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ")
    L(g.outputs["Position"], s.inputs[0])
    return g.outputs["Position"], s.outputs


# ---------- materials ----------
def rock_mat(S=None, heat=None):
    """Layered ground by height, glowing cracks at the bottom. heat(t): strength of the hot rock's glow."""
    m = B.mat("Rock", (.5, .4, .3), .82)
    N, L = nodes(m)
    tc = N("ShaderNodeTexCoord").outputs["Object"]
    sp = N("ShaderNodeSeparateXYZ")
    L(tc, sp.inputs[0])
    z = sp.outputs[2]
    warp = math_(m, "MULTIPLY", math_(m, "SUBTRACT", tex(m, .9, 4, tc).outputs[0], .5), .62)
    zz = math_(m, "ADD", z, warp)
    f = math_(m, "DIVIDE", math_(m, "ADD", zz, 3.5), 3.9)
    col = ramp(m, f, [(.0, (.045, .024, .020)), (.17, (.075, .038, .030)), (.25, (.20, .085, .045)), (.36, (.235, .105, .062)),
                      (.46, (.40, .205, .098)), (.56, (.30, .165, .105)), (.66, (.50, .315, .175)), (.76, (.40, .27, .17)),
                      (.86, (.62, .47, .31)), (.93, (.72, .62, .48))], "EASE")
    band = tex(m, 1, 4)
    mp = N("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (.6, .6, 15)
    L(tc, mp.inputs[0])
    L(mp.outputs[0], band.inputs["Vector"])
    col = mix_(m, math_(m, "MULTIPLY", step_(m, band.outputs[0], .42, .62), .42), col, (.10, .055, .035))
    grain = tex(m, 26, 8, tc)
    col = mix_(m, math_(m, "MULTIPLY", step_(m, grain.outputs[0], .55, .75), .05), col, (.60, .42, .28))
    b = B.bsdf(m)
    L(col, b.inputs["Base Color"])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .55, .05
    L(math_(m, "ADD", band.outputs[0], math_(m, "MULTIPLY", grain.outputs[0], .5)), bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    # hot rock: cracks that glow, strongest at the bottom
    vo = N("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 3.1
    vw = N("ShaderNodeVectorMath")
    nz = tex(m, 2.6, 4, tc)
    vs = N("ShaderNodeVectorMath")
    vs.operation = "SCALE"
    vs.inputs["Scale"].default_value = .35
    L(nz.outputs["Color"], vs.inputs[0])
    L(tc, vw.inputs[0])
    L(vs.outputs[0], vw.inputs[1])
    L(vw.outputs[0], vo.inputs["Vector"])
    crack = math_(m, "SUBTRACT", 1, step_(m, vo.outputs["Distance"], .0, .075))
    low = math_(m, "SUBTRACT", 1, step_(m, math_(m, "ADD", z, math_(m, "MULTIPLY", warp, .35)), -3.40, -2.86))
    em = math_(m, "MULTIPLY", low, math_(m, "ADD", math_(m, "MULTIPLY", step_(m, nz.outputs[0], .30, .75), .42), .10))
    h = value(m, 1.0)
    if S and heat:
        B.track(h, "default_value", heat, S)
    em = math_(m, "MULTIPLY", em, h)
    L(ramp(m, low, [(0, (.45, .012, .0)), (1, (.85, .045, .0))]), b.inputs["Emission Color"])
    L(em, b.inputs["Emission Strength"])
    return m


def top_mat():
    """Pale sinter near the vent, rust and gold rings where the runoff cools, then dry meadow."""
    m = B.mat("Top", (.8, .7, .55), .8)
    N, L = nodes(m)
    p, (x, y, z) = world_pos(m)
    r = math_(m, "SQRT", math_(m, "ADD", math_(m, "MULTIPLY", x, x), math_(m, "MULTIPLY", y, y)))
    wob = math_(m, "MULTIPLY", math_(m, "SUBTRACT", tex(m, 2.3, 6, p).outputs[0], .5), 1.1)
    rr = math_(m, "DIVIDE", math_(m, "ADD", r, wob), 3.4)
    col = ramp(m, rr, [(0, (.80, .74, .64)), (.16, (.74, .66, .54)), (.24, (.66, .40, .16)), (.30, (.50, .21, .07)), (.36, (.66, .52, .36)),
                       (.48, (.46, .42, .22)), (.62, (.22, .28, .09)), (.9, (.13, .21, .06))])
    g = tex(m, 30, 8, p)
    col = mix_(m, math_(m, "MULTIPLY", step_(m, g.outputs[0], .5, .75), .10), col, (.95, .9, .8))
    b = B.bsdf(m)
    L(col, b.inputs["Base Color"])
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .6, .03
    L(g.outputs[0], bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    return m


def sinter_mat():
    return B.mat("Sinter", (.86, .76, .60), .55, noise=(9, (.68, .50, .33), .8), bump=(22, .6), coat=.15)


class Water:
    """The water in the pipe. Every control is a function of time, sampled to keys:
    level (z of the surface), hot (z below which it is orange), flash (z above which it has boiled to foam), glow."""

    def __init__(self, S, level=None, hot=None, flash=None, glow=None, name="Water", surface=True, full=False):
        m = self.mat = B.mat(name, BLUE, .10, coat=1.0)
        N, L = nodes(m)
        tc = N("ShaderNodeTexCoord").outputs["Object"]
        sp = N("ShaderNodeSeparateXYZ")
        L(tc, sp.inputs[0])
        z = sp.outputs[2]
        self.level, self.hot, self.flash, self.glow = (value(m, v) for v in (WATER, -1.35, 9, 1))
        for sock, fn in ((self.level, level), (self.hot, hot), (self.flash, flash), (self.glow, glow)):
            if fn:
                B.track(sock, "default_value", fn, S)
        mp = N("ShaderNodeMapping")
        L(tc, mp.inputs[0])
        B.track(mp.inputs["Location"], "default_value", lambda t: (0, 0, -.55 * t), S)
        swirl = tex(m, 4.2, 3, mp.outputs[0]).outputs[0]
        zz = math_(m, "ADD", z, math_(m, "MULTIPLY", math_(m, "SUBTRACT", swirl, .5), .55))
        h = step_(m, math_(m, "SUBTRACT", zz, self.hot), .50, -.50)      # 1 = hot
        col = ramp(m, h, [(0, (.006, .13, .52)), (.28, (.02, .30, .62)), (.50, (.45, .34, .30)), (.66, (1, .40, .01)), (1, (1, .285, .0))])
        streak = step_(m, swirl, .50, .72)
        col = mix_(m, math_(m, "MULTIPLY", streak, .45), col, mix_(m, h, (.05, .42, .85), (1, .58, .05)))
        # boiled part: packed white bubbles
        vo = N("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 15
        mp2 = N("ShaderNodeMapping")
        L(tc, mp2.inputs[0])
        B.track(mp2.inputs["Location"], "default_value", lambda t: (0, 0, -3.2 * t), S)
        L(mp2.outputs[0], vo.inputs["Vector"])
        foam = mix_(m, step_(m, vo.outputs["Distance"], .12, .62), (1, 1, 1), (.50, .66, .84))
        fl = step_(m, math_(m, "SUBTRACT", zz, self.flash), -.10, .10)
        col = mix_(m, fl, col, foam)
        b = B.bsdf(m)
        L(col, b.inputs["Base Color"])
        L(col, b.inputs["Emission Color"])
        e = math_(m, "ADD", math_(m, "MULTIPLY", h, .16), .22)
        L(math_(m, "MULTIPLY", e, self.glow), b.inputs["Emission Strength"])
        # clip above the level
        o = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
        tr, mx = N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader")
        L(math_(m, "GREATER_THAN", z, self.level), mx.inputs[0])
        L(b.outputs[0], mx.inputs[1])
        L(tr.outputs[0], mx.inputs[2])
        L(mx.outputs[0], o.inputs["Surface"])
        n, zs = 10, [ZB + (RIM - ZB) * i / 190 for i in range(191)]
        zs = [q for q in zs if q > PIPE[0][0]]
        vs, fs = [], []
        for q in zs:
            w = pipe_w(q) * .985
            for j in range(n + 1):              # gently domed front, so it catches a highlight
                u = -1 + 2 * j / n
                vs.append((w * u, .012 - .05 * w / .2 * (1 - u * u), q))
        for i in range(len(zs) - 1):
            for j in range(n):
                a = i * (n + 1) + j
                fs.append((a, a + 1, a + n + 2, a + n + 1))
        self.ob = B.mesh(name, vs, fs, m)
        self.surf = None
        if surface:                             # the pool's surface: a half disc behind the cut, a whole one when closed
            sm = B.mat(name + "Top", (.02, .30, .50), .04, coat=1, bump=(7, .25), emit=(.02, .28, .46), emit_strength=.25)
            vs, fs = [(0, 0, 0)], []
            k = 48
            for j in range(k + 1):
                a = (2 if full else 1) * pi * j / k          # full: the whole disc in one piece, so no seam shows
                vs.append((cos(a), sin(a), 0))
            fs = [(0, j + 1, j + 2) for j in range(k)]
            self.surf = B.mesh(name + "Surf", vs, fs, sm, False)
            self.surf_mat = sm
            lv = level or (lambda t: WATER)
            B.track(self.surf, "location", lambda t: (0, .004, lv(t) + .006 + .003 * sin(t * 5)), S)
            B.track(self.surf, "scale", lambda t: (max(.02, pipe_w(lv(t))) * .99,) * 2 + (1,), S)


# ---------- the block ----------
def half_block(name, front, rock, top, sinter):
    """One half of the ground. front=False: the back half, with the cut face toward the camera."""
    root = B.empty(name)
    sy = -1 if front else 1
    depth = -YF if front else YB
    # top surface: polar near the vent, so the rim is round
    vs, fs = [], []
    nr, na = 74, 72
    for i in range(nr + 1):
        r = pipe_w(RIM) + (i / nr) ** 1.7 * 4.2
        for j in range(na + 1):
            a = pi * j / na
            x, y = r * cos(a), r * sin(a)
            k = min(1, X / max(1e-6, abs(x)), depth / max(1e-6, y))      # pull the outside in to the block's edge
            x, y = x * k, y * k * sy
            vs.append((x, y, ground(x, y)))
    for i in range(nr):
        for j in range(na):
            a = i * (na + 1) + j
            q = (a, a + 1, a + na + 2, a + na + 1)
            fs.append(q if front else q[::-1])
    t = B.mesh(name + "Top", vs, fs, top)
    t.parent = root
    # cut face on y = 0, left and right of the pipe, with a little carved relief away from the pipe
    nz, nx = 150, 44
    zs = [ZB + i / nz * (1 - 0) for i in range(nz + 1)]
    for s in (-1, 1):
        vs, fs = [], []
        for i in range(nz + 1):
            u = i / nz
            for j in range(nx + 1):
                v = j / nx
                zt = ground(s * X, 0)
                z = ZB + (RIM - ZB) * u
                w = pipe_w(z) + (.004 if pipe_w(z) > 0 else 0)
                x = w + (X - w) * v
                top_z = ground(x, 0)
                z2 = min(z, top_z) if z > -.4 else z
                y = (.05 * noise.noise(Vector((s * x * 2.2, 0, z * 5))) + .022 * noise.noise(Vector((s * x * 7, 3, z * 14)))) * B.smooth(v, .02, .18)
                vs.append((s * x, y if not front else -.002, z2))
        for i in range(nz):
            for j in range(nx):
                a = i * (nx + 1) + j
                q = (a, a + 1, a + nx + 2, a + nx + 1)
                fs.append(q if (s > 0) != front else q[::-1])
        f = B.mesh(f"{name}Face{s}", vs, fs, rock)
        f.parent = root
    # outer sides and bottom
    n = 60
    for s in (-1, 1):
        vs = [(s * X, sy * depth * j / n, ZB + (ground(s * X, sy * depth * j / n) - ZB) * i / 40) for i in range(41) for j in range(n + 1)]
        fs = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(40) for j in range(n)]
        f = B.mesh(f"{name}Side{s}", vs, fs, rock)
        f.parent = root
    vs = [(-X + 2 * X * j / n, sy * depth, ZB + (ground(-X + 2 * X * j / n, sy * depth) - ZB) * i / 40) for i in range(41) for j in range(n + 1)]
    fs = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(40) for j in range(n)]
    f = B.mesh(name + "End", vs, fs, rock)
    f.parent = root
    f = B.mesh(name + "Bot", [(-X, 0, ZB), (X, 0, ZB), (X, sy * depth, ZB), (-X, sy * depth, ZB)], [(0, 1, 2, 3)], rock)
    f.parent = root
    # the pipe's wall: half round, lined with pale sinter, plus a raised lip along the cut edge
    n, zs = 20, [PIPE[0][0] + (RIM - PIPE[0][0]) * (i / 170) for i in range(171)]
    vs = [(pipe_w(z) * cos(pi * j / n), sy * pipe_w(z) * sin(pi * j / n), z) for z in zs for j in range(n + 1)]
    fs = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(170) for j in range(n)]
    w = B.mesh(name + "Wall", vs, fs, sinter)
    w.parent = root
    if not front:
        cu = bpy.data.curves.new("Lip", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .020, 4
        for s in (-1, 1):
            sp = cu.splines.new("POLY")
            pts = [(s * (pipe_w(z) + .010 * min(1, pipe_w(z) / .06)), -.004, z) for z in zs]
            sp.points.add(len(pts) - 1)
            for q, p in zip(sp.points, pts):
                q.co = (*p, 1)
                q.radius = .75 + .5 * noise.noise(Vector((p[0] * 9, s, p[2] * 7)))
        cu.materials.append(sinter)
        o = B.link(bpy.data.objects.new("Lip", cu))
        o.parent = root
    return root


# ---------- dressing ----------
def pine_mesh():
    if "pine" in B.CACHE:
        return B.CACHE["pine"]
    r = random.Random(5)
    vs, fs, mi = [], [], []
    for k in range(6):                      # trunk
        a = k / 6 * 2 * pi
        vs += [(.022 * cos(a), .022 * sin(a), 0), (.014 * cos(a), .014 * sin(a), .25)]
    for k in range(6):
        fs.append((2 * k, 2 * ((k + 1) % 6), 2 * ((k + 1) % 6) + 1, 2 * k + 1))
        mi.append(1)
    for tier in range(7):                   # jagged skirts
        z0, R, hh, n = .10 + tier * .115, .205 * (1 - tier / 7.6), .21, 22
        b = len(vs)
        vs.append((0, 0, z0 + hh))
        for j in range(n):
            a = 2 * pi * j / n + tier
            q = R * (1.0 if j % 2 else .68) * r.uniform(.88, 1.1)
            vs.append((q * cos(a), q * sin(a), z0 - (.025 if j % 2 else -.02)))
        for j in range(n):
            fs.append((b, b + 1 + j, b + 1 + (j + 1) % n))
            mi.append(0)
    me = bpy.data.meshes.new("Pine")
    me.from_pydata(vs, [], fs)
    me.materials.append(B.mat("Needles", (.025, .105, .045), .75, noise=(14, (.07, .20, .06), .8)))
    me.materials.append(B.mat("Trunk", (.16, .08, .04), .8))
    me.polygons.foreach_set("material_index", mi)
    me.update()
    B.CACHE["pine"] = me
    return me


def pines(n=70, seed=2):
    r = random.Random(seed)
    for i in range(n):
        for _ in range(60):
            x, y = r.uniform(-X + .12, X - .12), r.uniform(1.0, YB - .12)
            if y > 2.05 + .35 * sin(x * 1.7) or (abs(x) > 1.75 and y > 1.2):
                break
        s = r.uniform(.55, 1.05)
        o = B.link(bpy.data.objects.new("Pine", pine_mesh()))
        o.location, o.rotation_euler, o.scale = (x, y, ground(x, y) - .02), (r.uniform(-.04, .04), r.uniform(-.04, .04), r.uniform(0, 6)), (s, s, s * r.uniform(.9, 1.2))


JACKETS = [(.85, .05, .03), (.95, .52, .02), (.02, .30, .60), (.55, .06, .35), (.04, .45, .30), (.90, .80, .12)]


def person(S, loc, face, i, look=None, arm=None, jump=None, scale=1.0):
    """A little toy visitor, .19 units tall (a touch over life size). look(t): head tilt back; arm(t): 0 down .. 1 up."""
    root = B.empty(f"P{i}", loc)
    root.rotation_euler = (0, 0, face)
    root.scale = (scale,) * 3
    jk = B.mat(f"Jk{i}", JACKETS[i % 6], .55)
    pants = B.mat(f"Pn{i}", [(.03, .05, .10), (.16, .12, .08), (.05, .05, .055)][i % 3], .7)
    skin = B.mat(f"Sk{i}", [(.72, .42, .27), (.30, .15, .08), (.85, .58, .42), (.48, .26, .15)][i % 4], .5)
    hat = B.mat(f"Ht{i}", JACKETS[(i * 2 + 3) % 6], .6)

    def part(kind, m, at, sc, parent=root, **kw):
        o = B.prim(kind, f"P{i}p", m, at, **kw)
        o.scale = sc
        o.parent = parent
        return o
    for s in (-1, 1):
        part("cylinder", pants, (s * .014, 0, .036), (.012, .013, .036), radius=1, depth=2, vertices=20)
        part("uv_sphere", pants, (s * .014, -.006, .006), (.013, .021, .009), radius=1, segments=16, ring_count=10)
    part("uv_sphere", jk, (0, 0, .098), (.031, .023, .040), radius=1, segments=24, ring_count=16)
    hd = B.empty(f"P{i}h", (0, 0, .138))
    hd.parent = root
    part("uv_sphere", skin, (0, 0, .020), (.023, .023, .024), hd, radius=1, segments=24, ring_count=16)
    part("uv_sphere", hat, (0, .002, .029), (.0245, .0245, .019), hd, radius=1, segments=24, ring_count=16)
    for s in (-1, 1):
        sh = B.empty(f"P{i}a{s}", (s * .031, 0, .122))
        sh.parent = root
        part("cylinder", jk, (0, 0, -.026), (.009, .009, .028), sh, radius=1, depth=2, vertices=16)
        part("uv_sphere", skin, (0, 0, -.056), (.010, .010, .010), sh, radius=1, segments=14, ring_count=10)
        fn = arm if (arm and s == (1 if i % 2 else -1)) else (lambda t, i=i: .06 + .04 * sin(t * 1.7 + i))
        B.track(sh, "rotation_euler", lambda t, s=s, fn=fn: (-2.5 * fn(t), s * -.18, 0), S)
    lk = look or (lambda t: .0)
    B.track(hd, "rotation_euler", lambda t, i=i: (-lk(t), 0, .12 * sin(t * 1.3 + i * 2)), S)
    if jump:
        B.track(root, "location", lambda t: (loc[0], loc[1], loc[2] + .05 * abs(sin(t * 8 + i)) * jump(t)), S)
    return root


def boardwalk(S, people=7, look=None, arm=None, jump=None, seed=3):
    """A curved plank walk behind and to the right of the cone, with visitors leaning on the rail."""
    wood = B.mat("Plank", (.42, .27, .15), .7, noise=(18, (.25, .15, .08), .8))
    c, R = Vector((0, .1, 0)), 1.28
    a0, a1 = .12, 1.18
    pos = lambda a, d=0: Vector((c.x + (R + d) * cos(a), c.y + (R + d) * sin(a), 0))
    deck = .16
    n = 40
    for side in (1,):
        for k in range(n):
            a = a0 + (a1 - a0) * k / (n - 1)
            p = pos(a)
            o = B.prim("cube", "Pl", wood, (p.x, p.y, deck), size=1)
            o.scale, o.rotation_euler = (.30, .030, .018), (0, 0, a)
        for d in (-.14, .14):
            for k in range(8):
                a = a0 + (a1 - a0) * k / 7
                p = pos(a, d)
                top = deck + (.085 if d < 0 else .0)
                o = B.prim("cube", "Post", wood, (p.x, p.y, top / 2), size=1)
                o.scale, o.rotation_euler = (.018, .018, top + .02), (0, 0, a)
        for k in range(7):
            p, q = pos(a0 + (a1 - a0) * k / 7, -.14), pos(a0 + (a1 - a0) * (k + 1) / 7, -.14)
            o = B.prim("cube", "Rail", wood, ((p.x + q.x) / 2, (p.y + q.y) / 2, deck + .088), size=1)
            o.scale = ((q - p).length * 1.03, .016, .014)
            o.rotation_euler = (0, 0, math.atan2(q.y - p.y, q.x - p.x))
    r = random.Random(seed)
    ps = []
    for i in range(people):
        a = a0 + .08 + (a1 - a0 - .16) * (i + r.uniform(-.2, .2)) / max(1, people - 1)
        p = pos(a, r.uniform(-.07, .05))
        ps.append(person(S, (p.x, p.y, deck + .009), a - pi / 2, i, look, arm, jump, r.uniform(.82, 1.12)))
    return ps


def stones(n=46, seed=8):
    r = random.Random(seed)
    m = B.mat("Stone", (.46, .42, .37), .85, noise=(7, (.28, .24, .20), .9), bump=(16, .6))
    for i in range(n):
        x, y = r.uniform(-X + .1, X - .1), r.uniform(.08, 2.4)
        if math.hypot(x, y) < .9:
            continue
        o = B.prim("ico_sphere", "St", m, (0, 0, 0), subdivisions=3, radius=1)
        for v in o.data.vertices:
            v.co *= 1 + .35 * noise.noise(v.co * 1.4 + Vector((i, 0, 0)))
        s = r.uniform(.015, .055)
        o.location, o.scale, o.rotation_euler = (x, y, ground(x, y) + s * .15), (s, s * r.uniform(.7, 1), s * .6), (0, 0, r.uniform(0, 6))


def light(S, sun=4.2, sky=1.0, warm=(1.0, .86, .66), dusk=0.0):
    """Late sun from front left, cool sky fill, a narrow warm rim."""
    B.world((.34, .58, .88), .95 * sky, (.015, .105, .42))
    B.sun("Sun", (.62, .80, -.62), sun, 1.2, warm)
    r = B.area("Rim", (3.4, 5.6, 5.2), (0, 0, .4), 900, .9, (1, .92, .8), 4)
    r.visible_glossy = False


class Land:
    """The whole diorama. openk(t): 0 = whole block, 1 = front half gone (None = open from the start)."""

    def __init__(self, S, openk=None, people=7, look=None, arm=None, jump=None, heat=None, trees=70, water=True, **wk):
        self.rock, self.top, self.sinter = rock_mat(S, heat), top_mat(), sinter_mat()
        self.back = half_block("Back", False, self.rock, self.top, self.sinter)
        if openk:
            self.front = half_block("Front", True, self.rock, self.top, self.sinter)
            B.track(self.front, "location", lambda t: (-7.5 * openk(t), -.25 * B.smooth(openk(t), 0, .15), 0), S)
            for o in self.front.children:
                o.visible_shadow = False
            shut = openk(0) == 0 and openk(S.dur) == 0
            if shut:                            # surface shots: no cut faces or lip to poke through the join
                for q in (self.back, self.front):
                    for o in q.children:
                        o.hide_render = "Face" in o.name or o.name.startswith("Lip")
            if water and shut:
                self.w = Water(S, full=True, **wk)
            elif water:                         # the other half of the pool, gone with the front
                k = 48
                me = [(0, 0, 0)] + [(cos(pi * j / k), -sin(pi * j / k), 0) for j in range(k + 1)]
                self.w = Water(S, **wk)
                q = B.mesh("SurfF", me, [(0, j + 2, j + 1) for j in range(k)], self.w.surf_mat, False)
                q.location, q.scale = (0, .006, WATER + .006), (pipe_w(WATER) * .99,) * 2 + (1,)
                q.parent = self.front
        elif water:
            self.w = Water(S, **wk)
        if trees:
            pines(trees)
        stones()
        if people:
            boardwalk(S, people, look, arm, jump)


# ---------- steam and spray ----------
def steam_mat(name="Steam", dens=26, lift=.10, cx=0.0):
    """White steam for the Mantaflow grids. lift: a touch of its own light, so the shaded side stays white, not grey.
    The density fades out near the top of the simulated box, where the cloud would end in a flat cut."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    v, o = N("ShaderNodeVolumePrincipled"), N("ShaderNodeOutputMaterial")
    v.inputs["Color"].default_value, v.inputs["Anisotropy"].default_value = (1, 1, 1, 1), .25
    v.inputs["Density Attribute"].default_value = ""
    at = N("ShaderNodeAttribute")
    at.attribute_name = "density"
    tc, sp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sp.inputs[0])
    fade = math_(m, "MULTIPLY", math_(m, "SUBTRACT", 1, step_(m, sp.outputs[2], 5.2, 7.4)),
                 math_(m, "SUBTRACT", 1, step_(m, math_(m, "ABSOLUTE", math_(m, "SUBTRACT", sp.outputs[0], cx)), 2.1, 2.9)))
    k = value(m, dens)
    d = math_(m, "MULTIPLY", math_(m, "MULTIPLY", at.outputs["Fac"], fade), k)
    L(d, v.inputs["Density"])
    if lift:
        v.inputs["Emission Color"].default_value = (.80, .88, 1, 1)
        L(math_(m, "MULTIPLY", d, lift), v.inputs["Emission Strength"])
    L(v.outputs[0], o.inputs["Volume"])
    return m, k


SIM = os.path.join(HERE, "out", "sim", "column1", "data")


def column(S, start, loc=(0, .02, .26), scale=1.0, dens=30, rate=1.0, lift=.085, dens_fn=None, mirror=False, blur=False):
    """The baked eruption. start: simulation frame shown at the shot's first frame (1 = before the launch)."""
    v = bpy.data.volumes.new("Column")
    v.filepath = os.path.join(SIM, "fluid_data_0001.vdb")
    v.is_sequence = True
    v.frame_duration, v.frame_start, v.frame_offset, v.sequence_mode = 330, 1, 0, "CLIP"
    ob = B.link(bpy.data.objects.new("Column", v))
    sx = -scale if mirror else scale            # Mantaflow's VDB grids start at the domain's corner, not its centre
    ob.location, ob.scale = (loc[0] - 3.0 * sx, loc[1] - 1.9 * scale, loc[2]), (sx, scale, scale)
    m, k = steam_mat("ColumnSteam", dens, lift, 3.0)
    v.materials.append(m)
    if dens_fn:
        B.track(k, "default_value", lambda t: dens * dens_fn(t), S)
    # the sequence runs with the scene frame: shift it so shot frame 0 shows `start`
    v.frame_start = round(1 - (start - 1))
    v.velocity_grid = "none"                    # motion blur on the volume tripled the render time and barely showed
    S.after_engine = getattr(S, "after_engine", []) + [vol_settings]
    if not blur:                                # camera blur through a volume triples the render time; longer drops stand in for it
        S.after_engine.append(no_blur)
        S.drop_stretch = 1.9
    return ob


def no_blur(s, engine):
    s.render.use_motion_blur = False


def vol_settings(s, engine):
    if engine == "cycles":
        s.cycles.volume_bounces = 2
        s.cycles.volume_biased = True
        s.cycles.volume_step_rate = 5.0


def spray(S, n=2600, seed=1, height=3.9, g=2.7, spread=.065, life=3.2, size=(.004, .011), t0=-5, t1=99, origin=(0, 0, .30), power=None,
          lean=(0, 0), stretch=None, floor=.05, name="Spray", mat=None, gust=.35):
    """Geometry-nodes droplets on closed-form ballistic paths: position = v t - g t^2 / 2, so any frame can be rendered
    alone and nothing needs baking. Drops are born between t0 and t1 and each repeats every `life` seconds."""
    stretch = stretch or getattr(S, "drop_stretch", .9)
    r = random.Random(seed)
    v0, birth, rad = [], [], []
    vm = math.sqrt(2 * g * height)
    for i in range(n):
        b = r.uniform(0, life)
        a, d = r.uniform(0, 2 * pi), abs(r.gauss(0, 1)) * spread
        k = r.betavariate(3.2, 1.5) * (1 - gust * .5 + gust * .5 * sin(b * 9)) * 1.02
        vz = vm * max(.12, k)
        v0.append((vz * d * cos(a) + lean[0], vz * d * sin(a) + lean[1], vz))
        birth.append(b)
        rad.append(r.uniform(*size) * (1.3 if r.random() < .08 else 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata([(0, 0, 0)] * n, [], [])
    for nm, ty, dat in (("v0", "FLOAT_VECTOR", v0), ("birth", "FLOAT", birth), ("rad", "FLOAT", rad)):
        at = me.attributes.new(nm, ty, "POINT")
        if ty == "FLOAT":
            at.data.foreach_set("value", dat)
        else:
            at.data.foreach_set("vector", [c for q in dat for c in q])
    ob = B.link(bpy.data.objects.new(name, me))
    ob.location = origin
    ob.visible_shadow = False
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    sT = ng.interface.new_socket("T", in_out="INPUT", socket_type="NodeSocketFloat")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes.new, ng.links.new
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")

    def M(op, *a):
        q = N("ShaderNodeMath")
        q.operation = op
        for i, v in enumerate(a):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                L(v, q.inputs[i])
        return q.outputs[0]

    def V(op, a, b=None, s=None):
        q = N("ShaderNodeVectorMath")
        q.operation = op
        L(a, q.inputs[0])
        if b is not None:
            L(b, q.inputs[1])
        if s is not None:
            L(s, q.inputs["Scale"])
        return q.outputs["Value"] if op == "LENGTH" else q.outputs[0]

    def A(nm, ty="FLOAT"):
        q = N("GeometryNodeInputNamedAttribute")
        q.data_type = ty
        q.inputs["Name"].default_value = nm
        return next(o for o in q.outputs if o.enabled)
    T = gi.outputs["T"]
    since = M("SUBTRACT", M("SUBTRACT", T, t0), A("birth"))
    age = M("FLOORED_MODULO", since, life)
    born = M("SUBTRACT", T, age)                # when this drop last left the vent
    ok = M("MULTIPLY", M("GREATER_THAN", since, 0), M("LESS_THAN", born, t1))
    vv = A("v0", "FLOAT_VECTOR")
    down = N("ShaderNodeCombineXYZ")
    L(M("MULTIPLY", M("MULTIPLY", age, age), -g / 2), down.inputs[2])
    pos = V("ADD", V("SCALE", vv, s=age), down.outputs[0])
    dv = N("ShaderNodeCombineXYZ")
    L(M("MULTIPLY", age, -g), dv.inputs[2])
    vel = V("ADD", vv, dv.outputs[0])
    sx = N("ShaderNodeSeparateXYZ")
    L(pos, sx.inputs[0])
    ok = M("MULTIPLY", ok, M("GREATER_THAN", sx.outputs[2], floor - origin[2]))
    sp = N("GeometryNodeSetPosition")
    L(gi.outputs["Geometry"], sp.inputs["Geometry"])
    L(pos, sp.inputs["Position"])
    m2p = N("GeometryNodeMeshToPoints")
    L(sp.outputs[0], m2p.inputs["Mesh"])
    ico = N("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value, ico.inputs["Subdivisions"].default_value = 1, 2
    ss = N("GeometryNodeSetShadeSmooth")
    L(ico.outputs[0], ss.inputs[0])
    sm = N("GeometryNodeSetMaterial")
    L(ss.outputs[0], sm.inputs[0])
    sm.inputs["Material"].default_value = mat or drop_mat()
    al = N("FunctionNodeAlignRotationToVector")
    al.axis = "Z"
    L(vel, al.inputs["Vector"])
    rd = M("MULTIPLY", A("rad"), ok)
    # drops swell as they slow and break up into mist near the top
    sc = N("ShaderNodeCombineXYZ")
    L(rd, sc.inputs[0])
    L(rd, sc.inputs[1])
    L(M("MULTIPLY", rd, M("ADD", 1, M("MULTIPLY", V("LENGTH", vel), stretch))), sc.inputs[2])
    iop = N("GeometryNodeInstanceOnPoints")
    L(m2p.outputs[0], iop.inputs["Points"])
    L(sm.outputs[0], iop.inputs["Instance"])
    L(al.outputs[0], iop.inputs["Rotation"])
    L(sc.outputs[0], iop.inputs["Scale"])
    L(iop.outputs[0], go.inputs[0])
    md = ob.modifiers.new("Spray", "NODES")
    md.node_group = ng
    B.track(getattr(md.properties.inputs, sT.identifier), "value", lambda t: t, S)
    return ob


def drop_mat(name="Drops", emit=.45):
    return B.mat(name, (.86, .93, 1), .12, coat=.6, emit=(.75, .88, 1), emit_strength=emit)


def bubble_mat(name="Bubble", tint=(.95, .98, 1), strength=.35):
    """A steam bubble: bright rim, clear middle, so the water shows through."""
    m = B.mat(name, tint, .06, coat=1, emit=tint, emit_strength=strength)
    N, L = nodes(m)
    o = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    lw, tr, mx = N("ShaderNodeLayerWeight"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader")
    lw.inputs["Blend"].default_value = .42
    L(math_(m, "ADD", math_(m, "MULTIPLY", lw.outputs["Facing"], 1.15), .12, True), mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(B.bsdf(m).outputs[0], mx.inputs[2])
    L(mx.outputs[0], o.inputs["Surface"])
    return m


# ---------- camera ----------
UP = -.06


def cam(S, fn, lens=50, fstop=None, focus=None, win=0.0, wout=0.0, shift=UP, shake=0.0):
    """B.camera plus the kit's whips: win / wout = radians swept in the first / last 0.11 s."""
    def f(t):
        r = fn(t)
        loc, tgt = Vector(r[0]), Vector(r[1])
        a = 0
        if win:
            a += .4 * win * (1 - B.out(t, 0, .13, 2))
        if wout:
            k = B.clamp((t - (S.dur - .11)) / .11)
            a += .4 * wout * k * k
        v = Quaternion((0, 0, 1), a) @ (tgt - loc)
        return (loc, loc + v) + tuple(r[2:])
    c = B.camera(f, S, lens, fstop, focus, shake)
    c.data.shift_y = shift
    return c


def orbit(c, r, a, el):
    """Point at radius r, azimuth a degrees (0 = in front, -y), elevation el degrees around c."""
    a, el = math.radians(a), math.radians(el)
    return (c[0] + r * sin(a) * cos(el), c[1] - r * cos(a) * cos(el), c[2] + r * sin(el))
